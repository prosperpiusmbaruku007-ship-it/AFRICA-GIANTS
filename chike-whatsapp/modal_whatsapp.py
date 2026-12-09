"""Chike WhatsApp front door — a SEPARATE Modal app from chike-inference.

WHY A SEPARATE APP (this is not a style choice)
-----------------------------------------------
R16 REQUIRES `modal app stop chike-inference --yes` before a model redeploy, to kill
warm containers still serving old code. If the webhook lived inside that app, every
model deploy would take the WhatsApp front door down with it — and on 2026-08-10 that
window was ~2 minutes of DEAD PRODUCTION when the replacing deploy failed on a console
encoding error. Keeping the front door in its own app means a model redeploy cannot
take WhatsApp offline, and a handler redeploy cannot disturb the model. The two are
joined only by `modal.Cls.from_name`, which is a lazy lookup, not a shared lifecycle.

WHY `.spawn()` AND NOT `asyncio.create_task`
---------------------------------------------
Modal's autoscaler tracks IN-FLIGHT INPUTS. The moment the webhook function returns its
200 to Wappfly, that input is complete and the container is eligible to be frozen or
reclaimed — a background coroutine holding a 240s answer is INVISIBLE to the scheduler.
`create_task` would work most of the time, and "most of the time" is exactly the class
of silent failure this handler was rewritten to abolish.

`.spawn()` hands the job to Modal, which is then responsible for running it to
completion with its own timeout, surviving the webhook container's death entirely.
This is strictly stronger than the Railway design it replaces: the answer path is
DURABLE rather than best-effort.

WHY TRANSCRIPTS ARE A DICT AND NOT A VOLUME
--------------------------------------------
The Volume version LOST ROWS IN PRODUCTION (2026-08-14). File-per-row solved APPEND
clobbering — two containers appending to one JSONL do not interleave, and the last
committer wins — but it did NOT solve COMMIT clobbering. `volume.commit()` pushes a
container's whole filesystem view, so a container that mounted the volume BEFORE another
container's write can erase that write when it later commits. Two rejection rows were
written, committed, read back verbatim, and then vanished; only the stdout echo preserved
the diagnosis they carried.

`modal.Dict` is concurrency-safe by construction: a put is a put, with no snapshot to
clobber. This data is a key-value log, not a filesystem, and modelling it as one was the
mistake — a Volume's whole-tree commit semantics are wrong for many small independent
writes from many short-lived containers.

The transcript store is a PILOT PREREQUISITE, not an improvement: Modal's Starter plan
retains logs for ONE DAY. Without a working store, yesterday's conversations are not
merely hard to query — they are deleted.

DEPLOY (R16b — the handler is now on Modal, so R16 applies to it in full):
    python -m modal app stop chike-whatsapp --yes
    PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python -m modal deploy chike-whatsapp/modal_whatsapp.py
then GET /health and confirm `build`, then the live forced-failure check.
"""

import json
import os

import modal
from fastapi import Request     # in the image via fastapi[standard]; annotation must be real

_HERE = os.path.dirname(os.path.abspath(__file__))

app = modal.App("chike-whatsapp")


def _sched(period):
    """The schedule, except in the pre-flight's THROWAWAY build.

    Modal's plan allows 5 scheduled functions per workspace and this app has 3, so the pre-flight's
    `chike-whatsapp-preflight` copy needs 3 more while the live app still holds its 3: 6 > 5, and the
    real-build gate failed with "reached limit of 5 scheduled functions" (2026-11-12) -- which would
    have made gate 3 permanently unpassable for this app. Only the cron METADATA is dropped; the
    image, every function body and every endpoint are built exactly as in the real deploy, which is
    what gate 3 exists to prove. The real deploy never sets this variable (scripts/preflight_deploy.py
    sets it only on the subprocess that builds the throwaway name).
    """
    return None if os.environ.get("CHIKE_PREFLIGHT_NO_SCHEDULE") == "1" else period

# BUILD is baked at deploy time so /health can prove WHICH code is serving. Modal
# injects no git SHA (Railway did, via RAILWAY_GIT_COMMIT_SHA), so the deploy command
# passes it: CHIKE_BUILD=$(git rev-parse --short HEAD) modal deploy ...
BUILD = os.environ.get("CHIKE_BUILD", "") or "dev"

# ORDER MATTERS: every build step must precede `add_local_*`, or Modal refuses the
# image outright ("tried to run a build step after using image.add_local_*"). The
# first deploy failed exactly this way with .env() placed last.
# ⛔⛔ MODAL DOES NOT FORWARD THE DEPLOYING SHELL'S ENVIRONMENT. Found while preparing the
# roster's live verification, and it is a real production defect, not a test inconvenience:
# `SUPERVISED=1 modal deploy ...` would have set nothing at all inside the container, so the
# founder could have followed the runbook exactly, seen the command succeed, and had an
# UNSUPERVISED pilot — with /health the only thing that would have said so.
#
# That is the same shape as R16's warm container: the deploy reports success and the thing
# you changed is not what is running. The fix is to bake the tunables into the image at
# deploy time, exactly as CHIKE_BUILD already was — and `/health` reporting the parsed values
# is what makes it verifiable rather than assumed.
#
# ⚠️ CREDENTIALS ARE NOT IN THIS LIST. REVIEWER_ROSTER and REVIEW_SIGNING_KEY belong in the
# Modal Secret, and a Secret value OVERRIDES the image env, so a deploy-time value cannot
# silently shadow the real one. They are read here only so a THROWAWAY verification app can
# be given a test roster without writing to the production secret.
_DEPLOY_TUNABLES = ("TRANSPORT", "BRIDGE_URL", "SUPERVISED", "COHORT_SIZE", "CLAIM_TTL_S", "RENOTIFY_AFTER_S",
                    "REVIEW_D_URL", "REVIEW_CLAIM_URL", "REVIEW_ACT_URL", "MODEL_TIMEOUT_S", "SUPERVISED_MODEL_TIMEOUT_S", "MAX_RENOTIFIES", "SLOW_ACK_AFTER_S",
                    "REVIEWER_ROSTER", "REVIEW_SIGNING_KEY", "AUTOSEND_ENGINE", "AUTOSEND_AFTER_S",
                    "INFERENCE_HEALTH_URL", "SEND_CAP_PER_RECIPIENT_PER_HOUR", "SEND_CAP_GLOBAL_PER_HOUR", "DIGEST_MIN_WAIT_S",
                    "SEND_CAP_REVIEWER_PER_RECIPIENT_PER_HOUR", "DIGEST_ONLY_ABOVE", "DAILY_QUESTION_LIMIT",
                    "PREWARM_ENABLED", "PREWARM_PER_HOUR", "PREWARM_SENDER_COOLDOWN_S")

def _committed_tunables():
    """The deploy-time tunables from the COMMITTED, secret-free `deploy_tunables.json` (2026-11-16), applied whatever the deploying shell holds.

    Twice a deploy shipped the wrong settings because the values lived in the deploying shell's environment (2026-11-10 bare deploy;
    2026-11-15 exports that did not persist between shell calls). Now the deploy command CANNOT go out without them. A shell value that
    DIFFERS from the file aborts the deploy here, before anything is built, unless CHIKE_TUNABLES_OVERRIDE (a written reason) is set; the
    override makes the shell value win and scripts/preflight_deploy.py then reports the difference from the live app loudly.
    LOCAL ONLY: inside the container the values are already baked, and the sibling module is not guaranteed importable there.
    CHIKE_TUNABLES_FILE is honoured ONLY in the pre-flight's throwaway build (the same switch as _sched), so it is a test seam for planting
    a missing or changed value and can never redirect a real deploy.
    """
    if not modal.is_local():
        return {}
    import sys
    sys.path.insert(0, _HERE)
    import deploy_tunables as dt
    path = os.environ.get("CHIKE_TUNABLES_FILE") if os.environ.get("CHIKE_PREFLIGHT_NO_SCHEDULE") == "1" else None
    committed = dt.load(path)
    assert set(committed) <= set(_DEPLOY_TUNABLES), "deploy_tunables.json names a key modal_whatsapp does not bake"
    conflicts = dt.env_conflicts(committed, os.environ)
    if conflicts and not os.environ.get("CHIKE_TUNABLES_OVERRIDE"):
        raise RuntimeError(
            "DEPLOY REFUSED: the shell sets tunables that differ from the committed deploy_tunables.json: "
            + "; ".join(f"{k}: shell {a!r} != committed {b!r}" for k, (a, b) in sorted(conflicts.items()))
            + ". Edit and commit the file, or set CHIKE_TUNABLES_OVERRIDE to a written reason.")
    return {**committed, **{k: a for k, (a, _b) in conflicts.items()}}


_TUNABLES = _committed_tunables()

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("fastapi[standard]", "httpx")
    .env({"CHIKE_BUILD": BUILD,
          **{k: os.environ[k] for k in _DEPLOY_TUNABLES if os.environ.get(k)},
          **_TUNABLES})
    .add_local_dir(_HERE, "/root/chike_whatsapp")
)

# TRANSCRIPTS LIVE IN A DICT, NOT A VOLUME — and the Volume version lost two rows before
# this was written (2026-08-14).
#
# File-per-row solved APPEND clobbering: two containers appending to one JSONL do not
# interleave, and the last committer wins. It did NOT solve COMMIT clobbering.
# `volume.commit()` pushes a container's whole filesystem view, so a container that
# mounted the volume BEFORE another container's write can erase that write when it later
# commits. With a 1200s webhook scaledown window and repeated deploys, that is the normal
# case rather than a rare race. Two rejection rows were written, committed, read back
# verbatim — and then vanished. Only the stdout echo preserved the diagnosis they carried.
#
# `modal.Dict` is concurrency-safe by construction: a put is a put, with no snapshot to
# clobber. This data is a key-value log, not a filesystem, and modelling it as one was the
# mistake. The old Volume rows remain readable via `modal volume get chike-transcripts`.
# NAME IT IN CAPS. A module-level `transcripts` was SHADOWED by the
# `transcripts` web function below, so every write went to a Function object,
# raised AttributeError, and was swallowed by _write_row's except -- a store
# that deployed cleanly and recorded nothing. Caught by a round-trip test, not
# by the deploy.
TRANSCRIPTS = modal.Dict.from_name("chike-transcripts-kv", create_if_missing=True)

# ⛔⛔ A SEPARATE STORE FROM TRANSCRIPTS, AND THE REASON IS PII, NOT TIDINESS.
#
# A transcript row carries a SALTED HASH plus a 4-digit tail and deliberately no reachable
# identifier — that is what makes the analysis corpus safe to read, export and quote. The
# review queue CANNOT work that way: sending an approved answer needs the real number. Keeping
# both in `chike-transcripts-kv` would quietly re-introduce reachable phone numbers into the
# corpus every analysis pass reads, and nothing would announce it.
#
# So: its own Dict, behind the same ADMIN_TOKEN gate, and `/review/purge` drops the `sender`
# from decided items so the number's lifetime is the decision's lifetime and not the pilot's.
REVIEW_QUEUE = modal.Dict.from_name("chike-review-queue-kv", create_if_missing=True)

# Lazy cross-app handle — resolved on first use, so a chike-inference redeploy does not
# require a chike-whatsapp redeploy.
ChikeModel = modal.Cls.from_name("chike-inference", "ChikeModel")

SECRET = modal.Secret.from_name("chike-whatsapp")

# The exact key names this app reads from that secret. /health reports which are
# PRESENT (never their values), so a misspelling is caught by name rather than
# diagnosed later from a failure that looks identical to a wrong value.
# REVIEWER_ROSTER and REVIEW_SIGNING_KEY joined on 2026-10-10. Both are credentials in the
# sense that matters: the roster decides WHO may approve a compliance answer, and the signing
# key is what makes an approval link unforgeable. Neither belongs in code.
EXPECTED_KEYS = ("WAPPFLY_TOKEN", "WEBHOOK_TOKEN", "ADMIN_TOKEN", "SENDER_SALT",
                 "REVIEWER_ROSTER", "REVIEW_SIGNING_KEY", "BRIDGE_SEND_TOKEN",
                 "CHECK_TEST_SENDER")      # the test phone for the post-deploy check (2026-12-04): a Secret key so it never sits in the repo; its absence makes the check say NOT RUN, nothing else

# THE THREE REVIEW URLS. Modal serves every web endpoint on its OWN hostname
# (`<ws>--chike-whatsapp-<function>.modal.run`), so there is no single "base" a `/d` path
# can hang off -- the first design assumed one and every approval link would have 404'd.
# Modal does not tell a function its own URL, so they are deploy-time settings taken from
# the deploy output. Until all three are set no link is issued and drafts HOLD.
REVIEW_D_URL = os.environ.get("REVIEW_D_URL", "").rstrip("/")
REVIEW_CLAIM_URL = os.environ.get("REVIEW_CLAIM_URL", "").rstrip("/")
REVIEW_ACT_URL = os.environ.get("REVIEW_ACT_URL", "").rstrip("/")


def _review_urls_set():
    return bool(REVIEW_D_URL and REVIEW_CLAIM_URL and REVIEW_ACT_URL)

WAPPFLY_SEND_URL = os.environ.get("WAPPFLY_SEND_URL",
                                  "https://wappfly.com/api/messages/send")
# THE TRANSPORT. "bridge" is our own Baileys bridge (the chike-bridge app); "wappfly" is the old
# vendor path, kept configured but unused until the bridge is verified, then removed.
TRANSPORT = os.environ.get("TRANSPORT", "bridge")
BRIDGE_URL = os.environ.get(
    "BRIDGE_URL", "https://prosperpiusmbaruku007--chike-bridge-bridge.us-east.modal.run").rstrip("/")
# The bridge publishes its own library-event state here; this app only READS it. The watcher's
# bookkeeping (last check, alert times) lives in its own Dict: not PII, and unrelated to
# transcripts or the review queue.
BRIDGE_OPS = modal.Dict.from_name("chike-bridge-ops-kv", create_if_missing=True)
BRIDGE_WATCH = modal.Dict.from_name("chike-bridge-watch-kv", create_if_missing=True)
_WATCH_KEY = "session"
# message id -> transcript key, for rows written while a send had no delivery receipt yet; the
# reconcile job rewrites them when the late receipt arrives. The bridge's send ledger is READ.
PENDING_ROWS = modal.Dict.from_name("chike-pending-rows-kv", create_if_missing=True)
# Who has been sent the participant disclosure (runbook 8a). Keyed by sender HASH, never a number.
DISCLOSURES = modal.Dict.from_name("chike-disclosures-kv", create_if_missing=True)
# Exactly-once claims for the review timeout: `auto:<review_id>` and `hold:<review_id>` (put-if-absent), so two overlapping
# sweeps can never send an auto-answer or a holding message twice.
AUTOSEND = modal.Dict.from_name("chike-autosend-kv", create_if_missing=True)
# A question that is being answered RIGHT NOW (before a draft exists to be 'pending' in the review queue).
# Keyed by sender hash; stamped at the start of answer_and_send, cleared when it ends, ignored once stale.
INFLIGHT = modal.Dict.from_name("chike-inflight-kv", create_if_missing=True)
# WhatsApp message ids already accepted by the webhook (`in:<id>` -> {ts}, put-if-absent): the bridge RETRIES a forward that fails (2026-12-02), so a message that WAS processed but whose response was lost
# must be a no-op the second time, never a second answer. Holds ids and timestamps only: no text, no sender, nothing for FUTA to purge. Modal expires Dict entries on its own.
INBOUND_SEEN = modal.Dict.from_name("chike-inbound-seen-kv", create_if_missing=True)
BRIDGE_LEDGER = modal.Dict.from_name("chike-bridge-ledger-kv", create_if_missing=True)
# Rolling-hour send counts (no phone numbers: `<epoch_ms>:<salted recipient tag>:<nonce>` keys) -- see _send_once / core.send_ceiling_decision.
SEND_CEILING = modal.Dict.from_name("chike-send-ceiling-kv", create_if_missing=True)
# Per-sender daily question slots (item C). One key per (EAT day, sender hash, n): no phone number, no text. Entries age out on their own.
DAILY_LIMIT = modal.Dict.from_name("chike-daily-limit-kv", create_if_missing=True)
# The DURABLE ARCHIVE (docs/decisions/2026-11-26_dict_retention_and_durable_archive.md). The Volume is written by ONE function (run_archive, behind a lock):
# a Volume is not safe for concurrent per-row writes (the 2026-08-14 incident). ARCHIVE_STATE holds that lock and the last-run record.
ARCHIVE_VOL = modal.Volume.from_name("chike-archive", create_if_missing=True)
ARCHIVE_STATE = modal.Dict.from_name("chike-archive-state-kv", create_if_missing=True)
# The bridge's WhatsApp login. READ here only (a daily touch): Dict entries expire after 7 days of inactivity and a long bridge outage must not cost the login.
BRIDGE_AUTH = modal.Dict.from_name("chike-bridge-auth-kv", create_if_missing=True)
# Pending FUTA (deletion-on-request) confirmations: one key per sender hash, valid for 10 minutes. Holds a timestamp only.
FUTA_PENDING = modal.Dict.from_name("chike-futa-pending-kv", create_if_missing=True)
# Phone <-> linked-ID pairs, recorded when one inbound carries both. KEYS ONLY, as `<phone hash>:<lid hash>` (salted hashes, no number): a deletion on
# request follows a participant's linked-ID to the rows stored under it. put(skip_if_exists), so there is no read-modify-write. FUTA deletes the pairs too.
IDENTITY_ALIASES = modal.Dict.from_name("chike-identity-aliases-kv", create_if_missing=True)
# KEY-ONLY index of bridge sends to PARTICIPANTS: `<owner hash>:<message id>` -> send time. Written at send time so a deletion on request can find a person's ledger
# rows by KEY instead of reading the whole ledger (which made a FUTA take 7 min 46 s). The owner hash is of the CANONICAL digits. Pruned with the ledger (24 h).
LEDGER_INDEX = modal.Dict.from_name("chike-ledger-index-kv", create_if_missing=True)
# REPLY-TO-APPROVE (founder amendment, 2026-11-28): WhatsApp message id of every reviewer CARD we push -> {review_id, reviewer, draft_sha, ts}. A quoted "TUMA" is mapped back to ONE draft through this and nothing else;
# an id not in here is "unknown card" and approves nothing. Holds reviewer numbers (roster, not participants) and review ids only; pruned after 14 days by the archive run.
REVIEW_PUSHES = modal.Dict.from_name("chike-review-pushes-kv", create_if_missing=True)
# CLARIFICATION MEMORY (founder-approved 2026-12-01): one key per sender hash -> {kind, question, drafted_at, delivered_at}. Holds the person's own question text, so FUTA deletes it (futa_purge `clarify_slots`).
# Never appended to: a single put/pop per sender, no read-modify-write across an await.
CLARIFY_SLOTS = modal.Dict.from_name("chike-clarify-slots-kv", create_if_missing=True)
# CHIKE v2 conversation memory per sender hash (last 6 turns + stated figures, 30 min). FUTA deletes it (futa_purge "core_sessions").
CORE_SESSIONS = modal.Dict.from_name("chike-core-sessions-kv", create_if_missing=True)
# INVITE BLOCKLIST: senders who wrote ACHA / STOP. A salted hash, an opt-out flag and a date only. NOT in _futa_stores on purpose: a FUTA deletion must not re-allow contact (handler_core.OPT_OUT_TEXT).
INVITE_BLOCKLIST = modal.Dict.from_name("chike-invite-blocklist-kv", create_if_missing=True)
# The sender's LATEST ACHA time (hash -> iso, overwritten on every ACHA; founder, 2026-12-06). Read ONLY by the send-time guard and the hold, to cancel an answer whose question came BEFORE the ACHA.
# The inbound webhook never reads it to decide whether to answer (a question that arrives after an ACHA is answered: the restart promise).
ACHA_TS = modal.Dict.from_name("chike-acha-ts-kv", create_if_missing=True)
# FUTA DELETION LIST (founder, 2026-12-06): every sender hash a FUTA deletion covered, with the date and NOTHING else (like the ACHA blocklist). It is NOT in _futa_stores on purpose: it must SURVIVE the deletion, because it is
# what keeps a deleted participant out of local backups (scripts/futa_sync.py) and out of training data (scripts/futa_deletion.filter_rows).
FUTA_DELETIONS = modal.Dict.from_name("chike-futa-deletions-kv", create_if_missing=True)
# chike-core's operational events (a GPU-snapshot restore that fell back to a normal load). Read by the one-minute sweep below; contains reasons and builds only.
CORE_OPS = modal.Dict.from_name("chike-core-ops-kv", create_if_missing=True)
# OUTBOX (founder, 2026-12-02): an answer that could not be SENT for a transient reason (send ceiling, bridge down) is queued here and retried by the one-minute sweep. Key = the idempotency key (the review id,
# or a hash for an instant send); put(skip_if_exists) makes a second enqueue a no-op. Values hold the participant's number and the answer text, so FUTA deletes them (futa_purge `outbox`).
OUTBOX = modal.Dict.from_name("chike-outbox-kv", create_if_missing=True)
# ACK SESSIONS (founder, 2026-12-02): sender hash -> time of the last "Nimepata swali lako" ack. At most ONE ack per 30-minute conversation. Hash and a timestamp only.
ACK_SESSIONS = modal.Dict.from_name("chike-ack-sessions-kv", create_if_missing=True)
# THE ACK/REPLY ARBITER (founder, 2026-12-04): one key per review id, claimed with put(skip_if_exists=True) by whichever of the 60 s ack and the reviewer's answer send gets there first. Values: "ack" (an ack
# holds the slot), "ack_done" (it finished), "reply" (the answer claimed first, so no ack may follow). No participant data in it (a review id and a word).
ACK_RACE = modal.Dict.from_name("chike-ack-race-kv", create_if_missing=True)
# BRIDGE_SEND_TOKEN is the only key used from it; attached here so no one has to copy a token
# between secrets by hand.
BRIDGE_SECRET = modal.Secret.from_name("chike-bridge")
SECRETS = [SECRET, BRIDGE_SECRET]


def _settings():
    """Built inside the container, from the secret + env."""
    import sys
    sys.path.insert(0, "/root")
    from chike_whatsapp.handler_core import Settings

    return Settings(
        model_timeout_s=float(os.environ.get("MODEL_TIMEOUT_S", "240")),
        supervised_model_timeout_s=float(os.environ.get("SUPERVISED_MODEL_TIMEOUT_S", "1800")),
        max_renotifies=int(os.environ.get("MAX_RENOTIFIES", "1") or 1),
        digest_min_wait_s=_core().parse_digest_min_wait(os.environ.get("DIGEST_MIN_WAIT_S")),
        slow_ack_after_s=float(os.environ.get("SLOW_ACK_AFTER_S", "60")),
        instant_clarify=_core().parse_instant_clarify(os.environ.get("INSTANT_CLARIFY")),
        safety_immediate=_core().parse_safety_immediate(os.environ.get("SAFETY_IMMEDIATE")),       # the immediate safety reply: ON by decision, explicit 0/false/no/off is the kill switch, a typo reads OFF
        core_v2_senders=_core().parse_core_v2_senders(os.environ.get("CORE_V2_SENDERS")),
        core_v2_phrase_senders=_core().parse_core_v2_senders(os.environ.get("CORE_V2_PHRASE_SENDERS")),      # a SEPARATE list: the phrase step never rides on v2 broadening
        core_v2_card_senders=_core().parse_core_v2_senders(os.environ.get("CORE_V2_CARD_SENDERS")),          # a SEPARATE list: answer cards never ride on v2 broadening (founder, 2026-12-04); empty = nobody
        cold_start_suspected_s=float(os.environ.get("COLD_START_SUSPECTED_S", "30")),
        send_attempts=int(os.environ.get("SEND_ATTEMPTS", "2")),
        sender_salt=os.environ.get("SENDER_SALT", ""),
        disclosure_enabled=_core().parse_disclosure_flag(os.environ.get("DISCLOSURE")),
        secrets=(os.environ.get("WAPPFLY_TOKEN", ""),
                 os.environ.get("WEBHOOK_TOKEN", ""),
                 os.environ.get("ADMIN_TOKEN", ""),
                 os.environ.get("BRIDGE_SEND_TOKEN", "")),
        # ⛔⛔ OFF BY DEFAULT, AND THE DANGEROUS DIRECTION IS THE ONE A DEFAULT CANNOT FIX.
        # A typo in SUPERVISED does not fail safe: it silently DISABLES supervision while
        # the reviewer believes every reply is being read, which is exactly the condition
        # the founder's R7 reading rests on. Defaulting to True is not the answer either —
        # that would hold every reply in the autonomous deployment and look like an outage.
        #
        # So the flag is not trusted on its own. Three things make the state checkable
        # instead of assumed, and they are the R16 pattern applied to a config-only change:
        #   1. STRICT PARSING — "1"/"true"/"yes" and nothing else; "ture" is False, loudly.
        #   2. /health REPORTS IT, so the deploy can be verified rather than hoped at.
        #   3. handler_core WITHHOLDS the answer if supervised is on and no hold_reply was
        #      wired, instead of falling through to a send.
        # The one remaining hole is a reviewer who never checks /health — which is why the
        # pilot runbook makes that the first step, not the last.
        supervised=os.environ.get("SUPERVISED", "").strip().lower() in ("1", "true", "yes"),
        # A SETTING, not a fixed number — 1, 10 or 30 are all legitimate, and the right one
        # is an operational judgement about review capacity that changes as the roster does.
        cohort_size=int(os.environ.get("COHORT_SIZE", "0") or 0),
        roster=parse_roster_env(),
        test_sender_hashes=_test_sender_parse()[0],
        autosend_enabled=_autosend_cfg()[0], autosend_after_s=_autosend_cfg()[1],
        review_signing_key=os.environ.get("REVIEW_SIGNING_KEY", ""),
        claim_ttl_s=float(os.environ.get("CLAIM_TTL_S", "900")),
        renotify_after_s=float(os.environ.get("RENOTIFY_AFTER_S", "1800")),
    )


def _autosend_cfg():
    """(enabled, after_s) for the review timeout, FAIL-CLOSED (see core.parse_autosend)."""
    try:
        return _core().parse_autosend(os.environ.get("AUTOSEND_ENGINE"), os.environ.get("AUTOSEND_AFTER_S"))
    except Exception:                                                # noqa: BLE001
        return False, 900.0


def _record_model_outcome(row):
    """Feeds the dead-model watch: one real question's model outcome. Never raises."""
    import time as _t
    try:
        w = dict(BRIDGE_WATCH.get("model_watch") or {})
        if row.get("fallback") or row.get("error_class"):
            w["consecutive_failures"] = int(w.get("consecutive_failures") or 0) + 1
            w["last_err_ts"] = _t.time()
            w["last_error"] = str(row.get("error_class") or "fallback")[:40]
        else:
            w.update(consecutive_failures=0, last_ok_ts=_t.time())
        BRIDGE_WATCH["model_watch"] = w
    except Exception as e:                                           # noqa: BLE001
        print(f"[model-watch] not recorded: {type(e).__name__}", flush=True)


def _test_sender_parse():
    """(hashes, rejected) from TEST_SENDERS in the secret. Never raises: an unreadable list means NO exclusions,
    i.e. the safe direction (a test phone is counted as a participant, over- not under-counting)."""
    try:
        return _core().parse_test_senders(os.environ.get("TEST_SENDERS", ""),
                                          os.environ.get("SENDER_SALT", ""))
    except Exception as e:                                           # noqa: BLE001
        print(f"[test-senders] parse failed ({type(e).__name__}) -- no exclusions")
        return frozenset(), 0


def parse_roster_env():
    """The roster, from the secret. Parsed by handler_core so the rule has one owner."""
    try:
        return _core().parse_roster(os.environ.get("REVIEWER_ROSTER", ""))
    except Exception as e:                                           # noqa: BLE001
        print(f"[roster] parse failed ({type(e).__name__}: {e}) — treating as EMPTY, which "
              f"means no links are issued and every draft HOLDS")
        return ()


def _core():
    import sys
    sys.path.insert(0, "/root")
    from chike_whatsapp import handler_core
    return handler_core


# ---------------------------------------------------------------------------
# transcripts — modal.Dict, one entry per row (see the module docstring)
# ---------------------------------------------------------------------------

def _write_row(row):
    """Never raises. Always reaches stdout, so a store failure degrades the record rather
    than losing it — though stdout itself is deleted after 1 day on Starter, which is why
    the store has to actually work."""
    core = _core()
    line = core.row_to_line(row)
    # ONE FILENAME, COMPUTED ONCE. transcript_filename() draws a RANDOM suffix on every call, and
    # this function used to call it twice -- once to store the row, once to register it for late-
    # receipt reconciliation. The registry therefore named a file that did not exist, so every
    # pending row stayed `pending_receipt` forever (seen 2026-11-12: ledger said `read`, row said
    # pending, the two names differing only in their last six characters).
    fname = core.transcript_filename(row)
    try:
        TRANSCRIPTS[fname] = row
    except Exception as e:                                           # noqa: BLE001
        print(f"[transcript] WRITE FAILED ({type(e).__name__}: {e})")
    try:
        if row.get("send_state") == "pending_receipt" and core.pending_message_id(row):
            PENDING_ROWS[core.pending_message_id(row)] = fname
    except Exception as e:                                           # noqa: BLE001
        print(f"[transcript] pending row not registered ({type(e).__name__})")
    print("[transcript] " + line, flush=True)


# ---------------------------------------------------------------------------
# the spawned jobs — Modal owns these, they survive the webhook container
# ---------------------------------------------------------------------------

@app.function(image=image, secrets=SECRETS,
              timeout=2400, retries=0)
async def answer_and_send(sender: str, text: str, retry_of: str = None, sender_lid: str = None, check_only: bool = False, arrived_at: str = None):
    """One question, end to end. timeout=2400 leaves headroom over the 1800s supervised model
    wait (240s unsupervised) plus the acks and two send attempts.

    `retry_of` marks a reviewer-requested RETRY of a failed question: no new acks (the
    participant was already acked), and the new draft is held like any other -- nothing is
    sent to the participant by the retry itself.

    retries=0 is deliberate: a retry would re-run the GPU call and could deliver the
    user a SECOND answer to the same question. Duplicate compliance answers are worse
    than one missing one, and the transcript records the failure either way.
    """
    core = _core()
    settings = _settings()
    from datetime import datetime as _dt0, timezone as _tz0
    arrived_at = arrived_at or _dt0.now(_tz0.utc).isoformat(timespec="seconds")     # when the QUESTION arrived (the webhook passes it); a job that starts late must not look like a later question
    # THE LEXICAL SAFETY PRE-CHECK (founder, 2026-12-09): BEFORE the daily-limit gate, so a participant over the limit never gets the limit notice instead of the safety reply. A hit bypasses the limit and sends the message
    # through the v2 path (frame -> safety reply); if the model cannot be reached the matching fixed string is sent directly (handler_core.safety_direct_result). Never for a retry or a check-only run; off with SAFETY_IMMEDIATE=0.
    _safety_hint = None
    if not retry_of and not check_only and settings.safety_immediate:
        try:
            _safety_hint = core.safety_lexical_hit(text)
        except Exception:                                            # noqa: BLE001
            _safety_hint = None
    if retry_of:
        import dataclasses
        settings = dataclasses.replace(settings, slow_ack_after_s=0)    # 0 = the ack kill switch
    elif not check_only and not _safety_hint and await _daily_limit_gate(sender, settings):                     # item C: a reviewer-requested retry never counts against the participant
        return {"fallback": False, "error_class": None, "supervision": None, "daily_limit": True}

    # CLARIFICATION MEMORY: a reply that fills the pending slot is answered AS the original question plus the filled value. The stored row keeps what the person actually typed.
    import time as _time
    _sh = core.sender_ids(sender, settings.sender_salt)[0]
    _sess_key = _sh + ("|check" if check_only else "")      # a CHECK-ONLY run never touches the sender's real conversation memory
    _completed = {"text": None, "kind": None, "cleared": False}
    # CHIKE v2 (CORE_V2): only a sender whose HASH is in CORE_V2_SENDERS, and never a reviewer-requested retry. v2 keeps its own conversation memory, so the v1 clarification slot is bypassed for it.
    try:
        _v2_on = bool((not retry_of) and core.core_v2_enabled_for(_sh, settings.core_v2_senders))
    except Exception:                                                    # noqa: BLE001
        _v2_on = False                                                   # fail closed: v1
    try:
        _phrase_on = bool(_v2_on and core.core_v2_enabled_for(_sh, settings.core_v2_phrase_senders))      # the PHRASE step: v2 AND on its own list
        _phrase_on = bool(_phrase_on and core.phrase_switch_on(os.environ.get("CORE_V2_PHRASE_ENABLED")))      # ...AND its switch explicitly on: OFF by decision (founder, 2026-12-04), whatever the list holds
    except Exception:                                                    # noqa: BLE001
        _phrase_on = False                                               # fail closed: the existing v1-written answer
    # THE QWEN WRITER (founder, 2026-12-09): ONE flag moves answer writing from the 8B v1 path to the trained Qwen: every non-retry sender goes through v2 with the phrase step. OFF unless explicitly on.
    # A reviewer-requested retry stays on v1. The 8B stays deployed: it answers whenever v2 falls back (core unreachable, or the adapter/prompt guard in chike.core_v2.client refuses), so it is the instant rollback.
    try:
        _writer = bool((not retry_of) and core.qwen_writer_on(os.environ.get("CORE_V2_QWEN_WRITER")))
    except Exception:                                                    # noqa: BLE001
        _writer = False                                                  # fail closed: the 8B writes
    if _writer:
        _v2_on, _phrase_on = True, True
    if _safety_hint:
        _v2_on = True                                                # a distress message is always UNDERSTOOD by the frame (v1 has no safety_intent), whoever the sender is
    # THE COVERS GATE (founder, 2026-12-03, decision 1): in front of the v1 fact path, for a v2 sender ONLY (never a v1 sender). ON unless CORE_V2_COVERS is explicitly 0/false/no/off: a rollback needs
    # no code change. A failed gate falls to v1 inside the pipeline; it never blocks a question.
    _covers_on = bool(_v2_on and os.environ.get("CORE_V2_COVERS", "1").strip().lower() not in ("0", "false", "no", "off"))
    # THE CARD STEP (founder, 2026-12-04): a v2 sender AND on its OWN list. Fails closed to NO cards on any doubt; the list is EMPTY by default.
    try:
        _cards_on = bool(_v2_on and core.core_v2_enabled_for(_sh, settings.core_v2_card_senders))
    except Exception:                                                # noqa: BLE001
        _cards_on = False
    if not retry_of and not _v2_on:
        try:
            _slot = CLARIFY_SLOTS.get(_sh)
            if _slot is not None and core.slot_undelivered(_slot):
                # NOT DELIVERED YET (a held clarification still in review): the participant has not seen the question, so this message cannot be its answer and must NOT consume the slot.
                if core.slot_hygiene_expired(_slot, _time.time()):
                    CLARIFY_SLOTS.pop(_sh, None)
            elif _slot is not None:
                CLARIFY_SLOTS.pop(_sh, None)                              # consumed OR cleared either way: one slot, used once
                if core.slot_fresh(_slot, _time.time()):
                    _completed["text"] = core.complete_slot(_slot, text)
                    _completed["kind"] = _slot.get("kind") if _completed["text"] else None
                _completed["cleared"] = _completed["text"] is None
        except Exception as e:                                           # noqa: BLE001
            print(f"[slot] read failed ({type(e).__name__}); answering the message as a new question")

    async def ask(message):
        if _v2_on:
            try:
                _raw_session = CORE_SESSIONS.get(_sess_key)
            except Exception:                                            # noqa: BLE001
                _raw_session = None                                      # an unreadable memory is a fresh conversation
            try:
                out = await ChikeModel().run_v2.remote.aio(message, _raw_session, _phrase_on, None, False, _covers_on, _cards_on)
            except Exception:                                        # noqa: BLE001
                _direct = core.safety_direct_result(_safety_hint) if _safety_hint else None
                if _direct is None:
                    raise
                captured["v2_fallback"] = "inference unreachable: lexical safety string sent directly"
                return _direct
            if isinstance(out, dict) and isinstance(out.get("session"), dict):
                try:
                    CORE_SESSIONS.put(_sess_key, out["session"])
                except Exception as e:                                   # noqa: BLE001
                    print(f"[core_v2] session write failed ({type(e).__name__})")
            if isinstance(out, dict) and out.get("fallback_v1"):         # the core was unreachable: answer with v1, never silence
                captured["v2_fallback"] = str(out.get("error") or "core error")[:120]
                _direct = core.safety_direct_result(_safety_hint) if _safety_hint else None
                out = _direct if _direct is not None else await ChikeModel().run.remote.aio(message)       # a lexical safety hit gets the fixed string, never a tax answer from the 8B
            _note_model_touch()
            if isinstance(out, dict) and (out.get("served_by") or {}).get("core"):
                _note_core_touch()                                   # a v2 turn that really called core: it is warm now
            return out
        out = await ChikeModel().run.remote.aio(message)
        _note_model_touch()                      # the container was just used: a greeting in the next 5 minutes needs no warm-up
        return out

    # ⛔ THE ANSWER AND THE ACKS TRAVEL THROUGH DIFFERENT CALLABLES IN SUPERVISED MODE.
    # `_send_once` still carries the ack ladder — a user who asks at 9pm must not sit in
    # total silence until the reviewer wakes up, and in supervised mode the wait is
    # human-paced, so the acks matter MORE than in autonomous mode. The ANSWER goes to
    # `_hold_for_review`, which writes a draft and sends nothing.
    captured = {}

    async def ask_capturing(message):
        """The reviewer must be able to judge the draft rather than guess at it, so the
        engine's deterministic working and the facts retrieval actually served are captured
        here and stored beside it. Only wired in supervised mode — in autonomous mode this
        is pure overhead on the hot path."""
        result = await ask(message)
        if isinstance(result, dict):
            captured["working"] = (result.get("working")
                                   or result.get("computation_working"))
            facts = (result.get("facts") or result.get("retrieved_facts") or ())
            captured["facts"] = list(facts) if isinstance(facts, (list, tuple)) else []
            captured["path"] = result.get("path")
            captured["frame"] = result.get("frame")                    # v2: what Chike understood (shown on the reviewer card); None on v1
            captured["v2"] = result.get("v2")
            captured["served_by"] = result.get("served_by")
            captured["card"] = result.get("card")                       # v2 card step: the card id that answered, else None
            captured["model_calls"] = result.get("model_calls")      # None when absent: NOT eligible for auto-send
            g = result.get("guards")
            captured["guards"] = list(g) if isinstance(g, (list, tuple)) else None
        return result

    def _ack_claim(to):
        """True when this sender may be acked now; records it. One ack per 30-minute conversation (founder, 2026-12-02). Fails OPEN to 'ack' only if the store cannot be read: a missing ack is the lesser harm."""
        try:
            h = core.sender_ids(to, settings.sender_salt)[0]
            last = ACK_SESSIONS.get(h)
            now_t = _time.time()
            if last is not None and 0 <= now_t - float(last) < core.ACK_SESSION_S:
                return False
            ACK_SESSIONS.put(h, now_t)
            return True
        except Exception:                                            # noqa: BLE001
            return True

    async def _reply_reached(_row):
        """Has the HELD answer already reached the participant (a fast reviewer)? Then no ack is needed."""
        rid = captured.get("rid")
        if not rid:
            return False
        try:
            it = REVIEW_QUEUE.get(rid)
            return bool(isinstance(it, dict) and it.get("send_ok") is True)
        except Exception:                                            # noqa: BLE001
            return False

    async def _ack_gate(_row):
        """Claim the ack slot for this held draft, atomically against the reply send. False when the reply already claimed it (or the arbiter cannot be read: fail closed)."""
        rid = captured.get("rid")
        if not rid:
            return True                                              # nothing held, so no reply can race it
        try:
            return bool(ACK_RACE.put(rid, "ack", skip_if_exists=True))
        except Exception:                                            # noqa: BLE001
            return False

    async def _ack_done(_row):
        rid = captured.get("rid")
        if rid:
            try:
                ACK_RACE[rid] = "ack_done"
            except Exception:                                        # noqa: BLE001
                pass

    async def _hold_for_review(to, reply_text, row):
        item = core.review_item(row=row, sender=to, draft=reply_text,
                                engine_working=captured.get("working"),
                                facts=captured.get("facts", ()),
                                model_calls=captured.get("model_calls"), guards=captured.get("guards"))
        item["retry_of"] = retry_of
        item["question_arrived_at"] = arrived_at
        captured["rid"] = item.get("review_id")
        item["disclosure_state"] = disclosure.get("disclosure_state")     # the card warns if it failed
        item["answer_path"] = captured.get("path")                         # engine vs model, on the card
        if captured.get("frame") is not None:
            item["frame"] = captured.get("frame")                          # v2: the interpreted frame, beside the original message and the reply (founder's plan, step 8)
            item["v2"] = captured.get("v2")
        item["answer_trace"] = core.answer_trace_record(captured.get("path"), captured.get("model_calls"), captured.get("guards"), row.get("fallback"), row.get("error_class"))
        core.stamp_route(item)                                             # an explicit `route` on EVERY item, so per-route outcomes survive archiving (founder, 2026-11-28)
        try:    # ANOTHER pending draft from this sender with the same / near-identical question (in the PUSH)
            item["duplicates_pending"] = core.pending_duplicates(item, _queue_items())
        except Exception:                                            # noqa: BLE001
            item["duplicates_pending"] = []
        try:    # DIGEST-ONLY MODE (scale audit): past the threshold a new card is not pushed on its own, it is listed in the 15-minute digest
            _pending_now = len(core.digest_candidates(_queue_items()))
            item["notify_mode"] = core.notify_mode(_pending_now + 1, _digest_only_above())
        except Exception:                                            # noqa: BLE001
            item["notify_mode"] = "card"                             # unreadable queue: the reviewer is told
        if _acha_after(item):                                        # ACHA arrived while the model was answering: store the draft as CANCELLED, push nothing (founder, 2026-12-06)
            try:
                REVIEW_QUEUE[item["review_id"]] = core.cancel_item_for_acha(item, _dt0.now(_tz0.utc).isoformat(timespec="seconds"))
            except Exception as e:                                   # noqa: BLE001
                return False, f"review store failed ({type(e).__name__}: {e})"
            print(f"[review] {item['review_id']} CANCELLED at hold: the sender wrote ACHA after this question", flush=True)
            return True, None
        try:
            REVIEW_QUEUE[item["review_id"]] = item
        except Exception as e:                                       # noqa: BLE001
            # ⚠️ A HOLD THAT CANNOT BE STORED MUST NOT REPORT SUCCESS. The answer would be
            # neither sent nor reviewable, and `send_ok: true` in the transcript would say
            # it reached the user. That is the instrument-lie shape this handler was
            # rewritten to abolish.
            return False, f"review store failed ({type(e).__name__}: {e})"
        print(f"[review] HELD {item['review_id']} from ...{item['sender_tail']} "
              f"({len(reply_text)} chars)", flush=True)
        # ⛔ PUSHED IMMEDIATELY, WHICH IS THE WHOLE POINT OF REAL-TIME REVIEW. The
        # queue-checking model made the reviewer the polling loop, and a reviewer who has to
        # remember to look IS the latency. Notifying inside the hold means the draft reaches
        # a phone within seconds of being ready.
        #
        # ⚠️ A FAILED NOTIFICATION DOES NOT FAIL THE HOLD. The draft is already stored, so
        # the sweeper will re-notify; returning False here would mark the answer as
        # undelivered when in fact it is safely pending. Two different failures, two
        # different records.
        if item.get("notify_mode") == "digest_only":
            print(f"[review] DIGEST-ONLY: {item['review_id']} held, no card pushed (more than {_digest_only_above()} pending); it is in the next digest", flush=True)
            return True, None
        try:
            sent = await _notify_reviewers(item)
            _mark_notified(item, sent)
        except Exception as e:                                       # noqa: BLE001
            print(f"[review] notify raised for {item['review_id']}: "
                  f"{type(e).__name__}: {e} — the draft HOLDS and will be re-notified")
        return True, None

    # ⛔ THE DISCLOSURE GOES FIRST -- before core.deliver, which is what sends the acks. Skipped for a
    # reviewer-requested RETRY (the participant is long past their first message).
    # CHECK-ONLY (founder, 2026-12-04): nothing is sent, queued, pushed or acked. The sink stands in for the transport (acks and any send "succeed" into nothing) and the hold discards the draft.
    async def _check_sink(to, text_):
        return True, None

    async def _discard_check_draft(to, reply_text, row):
        captured["rid"] = None
        return True, None

    if not check_only:
        _mark_inflight(sender, settings)
    disclosure = {}
    if settings.disclosure_enabled and not retry_of and not check_only:
        disclosure = await _ensure_disclosure(sender, settings, alias=sender_lid)
    async def _alert_reviewers(alert_text, transport):
        """The reviewer alert for an immediate safety reply: one plain WhatsApp text to EVERY reviewer on the roster (no link, nothing to approve). Returns how many were accepted; a failure for one never stops the others."""
        n = 0
        for number, _name in list(settings.roster):
            try:
                ok, _detail = await transport(number, alert_text)            # the SAME transport deliver was given (the check-only sink in a check run), never the real one directly
                n += int(bool(ok))
            except Exception as e:                                   # noqa: BLE001
                print(f"[safety] alert to a reviewer failed ({type(e).__name__})", flush=True)
        return n

    row = await core.deliver(
        sender, (_completed["text"] or text), ask_capturing,      # the COMPLETED question when a slot was filled, so the reviewer card shows the context, not a bare "6"      # ALWAYS capturing (2026-11-25): the answer-path log needs path / model_calls / guards in every mode
        (_check_sink if check_only else _send_once), settings, BUILD,
        hold_reply=(_discard_check_draft if check_only else (_hold_for_review if settings.supervised else None)),
        ack_claim=None if retry_of else _ack_claim, reply_reached=_reply_reached,
        ack_gate=None if (retry_of or check_only) else _ack_gate, ack_done=None if (retry_of or check_only) else _ack_done,
        alert_reviewers=None if (retry_of or check_only) else _alert_reviewers)
    if retry_of:
        row["retry_of"] = retry_of
    if _safety_hint:
        row["safety_lexical_hint"] = _safety_hint                    # which net caught it (the frame's own decision is in `safety_kind` / `supervision`)
    row.update(disclosure)
    if _completed["text"]:
        row["typed"] = text                                              # what the person actually sent (the row's `question` is the completed text)
    if (row.get("supervision") in ("instant_clarification", "safety_immediate") and row.get("send_ok") is False and core.send_failure_retryable(row.get("send_error"))):
        try:                                                              # an instant question that could not be sent (ceiling / bridge down) is queued, not dropped
            import hashlib as _hl
            _k = "instant:" + _hl.sha256(f"{_sh}:{row.get('ts')}:{row.get('reply')}".encode("utf-8")).hexdigest()[:20]
            if _outbox_put(core.outbox_entry(_k, "instant", sender, row.get("reply"), _time.time(), row.get("send_error"), sender_hash=_sh)):
                row["send_queued"] = True
        except Exception as e:                                           # noqa: BLE001
            print(f"[outbox] instant enqueue failed ({type(e).__name__})")
    row["slot_completed"] = _completed["kind"]                          # 'count' | 'amount' | None: the kind only, never the text
    row["slot_cleared"] = _completed["cleared"]
    row["core_v2"] = {"on": _v2_on, "covers_gate": _covers_on, "phrase_on": _phrase_on, "qwen_writer": _writer, "cards_on": _cards_on, "card": captured.get("card"), "served_by": {**(captured.get("served_by") or {}), "whatsapp": BUILD}, "fallback_to_v1": captured.get("v2_fallback"), "policy": (captured.get("v2") or {}).get("policy"),
                      "pending_used": (captured.get("v2") or {}).get("pending_used"), "violations": (captured.get("v2") or {}).get("violations")}    # no text, no figures: what v2 DID
    if not retry_of and not _v2_on and not row.get("fallback") and row.get("error_class") is None:
        try:                                                              # a clarification we just asked may be answered by the next message (30 min)
            # delivered NOW only for an instant send that went out; a held draft is stored UNDELIVERED and the clock starts when its approval is sent (_slot_after_review_send)
            _new_slot = core.make_slot(_completed["text"] or text, row.get("reply"), _time.time(),
                                       delivered=(row.get("supervision") == "instant_clarification" and row.get("send_ok") is True))
            if _new_slot is not None and not check_only:
                CLARIFY_SLOTS.put(_sh, _new_slot)
                row["slot_set"] = _new_slot["kind"]
        except Exception as e:                                           # noqa: BLE001
            print(f"[slot] write failed ({type(e).__name__})")
    row["answer_path"] = captured.get("path")
    row["answer_trace"] = core.answer_trace_record(captured.get("path"), captured.get("model_calls"), captured.get("guards"), row.get("fallback"), row.get("error_class"))
    if check_only:
        row["check_only"] = True                                         # marked on the stored row so no analysis counts it as a participant exchange
        row["supervision"] = "check_only_discarded"
        row["rid"] = None
        _write_row(row)
        return {"fallback": row["fallback"], "error_class": row["error_class"], "supervision": "check_only_discarded"}
    _record_model_outcome(row)
    _write_row(row)
    _clear_inflight(sender, settings)
    return {"fallback": row["fallback"], "error_class": row["error_class"],
            "supervision": row.get("supervision")}


# ── POST-DEPLOY END-TO-END WEBHOOK CHECK (founder, 2026-12-04; R45) ─────────────────────────────────────────────────────────────────────────────
# Runs INSIDE Modal with the Secret attached, so WEBHOOK_TOKEN and the test sender (CHECK_TEST_SENDER, a Secret key) never leave Modal and are never printed. It posts the permanent pair through the REAL
# webhook URL, as the bridge does, with a CHECK-ONLY message id (handler_core.is_check_only: honoured only for a declared TEST sender): the handler runs the whole pipeline with that sender's real flags and
# DISCARDS the draft (no queue, no push, no ack, no send), on a separate check session. Returns verdicts and scrubbed stored-row fields only. Call it on the DEPLOYED app:
#     python scripts/post_deploy_webhook_check.py
@app.function(image=image, secrets=SECRETS, timeout=900)
def post_deploy_check(head: str) -> dict:
    import json as _json
    import sys as _sys
    import time as _t
    import urllib.parse as _up
    import urllib.request as _ur
    _sys.path.insert(0, "/root")
    from chike_whatsapp import webhook_check_core as W
    core = _core()
    settings = _settings()
    token = os.environ.get("WEBHOOK_TOKEN", "")
    jid = core.normalize_reviewer_number(os.environ.get("CHECK_TEST_SENDER", ""))      # the SAME normalizer TEST_SENDERS uses
    if not token:
        return {"verdict": "NOT RUN", "reason": "the Secret needs WEBHOOK_TOKEN. This is NOT a pass."}      # CHECK_TEST_SENDER is now OPTIONAL: a missing one falls back to the latest stored test-sender draft
    _hash_of = lambda j: core.sender_ids(j, settings.sender_salt)[0]      # noqa: E731
    recent = []
    try:                                                  # newest stored drafts first; only the `sender` field is read, and it never leaves this function
        for k_ in sorted(REVIEW_QUEUE.keys(), reverse=True)[:200]:
            it_ = REVIEW_QUEUE[k_]
            if isinstance(it_, dict) and it_.get("sender"):
                recent.append({"sender": it_["sender"]})
    except Exception:                                    # noqa: BLE001
        recent = []
    picked, sender_source = W.pick_check_sender(jid, settings.test_sender_hashes, recent, _hash_of)
    if picked is not None:
        jid = picked
    sh = _hash_of(jid) if jid else None
    if picked is None:
        tails = set()
        try:
            for k_ in sorted(TRANSCRIPTS.keys(), reverse=True)[:300]:
                r_ = TRANSCRIPTS[k_]
                if r_.get("test_sender") and r_.get("sender_tail"):
                    tails.add(r_["sender_tail"])
        except Exception:                                # noqa: BLE001
            pass
        return {"verdict": "NOT RUN", "diag": dict(W.number_diag(jid, tails), test_senders_declared=len(settings.test_sender_hashes or ())),
                "reason": "CHECK_TEST_SENDER is not a declared TEST sender (TEST_SENDERS): a check-only message is honoured only for one. This is NOT a pass."}
    try:
        CORE_SESSIONS.pop(sh + "|check")                  # a fresh check conversation
    except Exception:                                    # noqa: BLE001
        pass
    url = "https://prosperpiusmbaruku007--chike-whatsapp-webhook.modal.run"
    steps, rows = [], []
    for q in (W.Q1, W.Q2):
        since = _t.strftime("%Y-%m-%dT%H:%M:%S", _t.gmtime())
        body = _json.dumps(W.payload(jid, q, core.CHECK_ONLY_PREFIX + str(int(_t.time() * 1000)))).encode()
        req = _ur.Request(url + "?token=" + _up.quote(token, safe=""), data=body, headers={"Content-Type": "application/json"}, method="POST")
        with _ur.urlopen(req, timeout=120) as r:
            status = _json.loads(r.read().decode("utf-8", "replace")).get("status")
        row, t0 = None, _t.time()
        while row is None and _t.time() - t0 < 600:
            _t.sleep(5)
            for k in sorted(TRANSCRIPTS.keys(), reverse=True)[:60]:
                r_ = TRANSCRIPTS[k]
                if r_.get("check_only") is True and r_.get("question") == q and (r_.get("ts") or "") >= since:
                    row = r_
                    break
        rows.append(row)
        steps.append({"q": q, "webhook_status": status, "waited_s": round(_t.time() - t0), "row": W.scrub(row) if row else None})
    fails = W.verdict(rows[0], rows[1], head)
    return {"verdict": "PASS" if not fails else "FAIL", "failures": fails, "head": head, "sender_source": sender_source, "steps": steps}


# ── PRE-WARM ON GREETING (founder, 2026-11-28) ──────────────────────────────────────────────────────────────────────────────────────────────────────
# Policy lives in handler_core (pure). This is the wiring: a THREAD (the Dict and spawn calls are blocking, and running them on the event loop would delay the very greeting this exists to
# precede) that asks the GPU app to start a container by SPAWNING a cheap existing method. No user content is sent, no output is used, and every failure is swallowed: a warm-up can never
# cost a participant their greeting. The model-touch stamp (written after every real model call and at every warm-up) is what makes it idempotent: a container used in the last 5 minutes is warm.
_PREWARM_TOUCH_KEY = "prewarm:last_touch"
_PREWARM_CORE_KEY = "prewarm:last_touch_core"      # the chike-core container's own last-use stamp (a v2 call or a warm-up)
CORE_QWEN = modal.Cls.from_name("chike-core", "CoreQwen")      # lazy lookup, like ChikeModel: not a shared lifecycle


def _phrase_switch_for_health():
    """The parsed phrase switch, or None when it cannot be determined (the same rule as the supervised flag: False and 'could not tell' are different values)."""
    try:
        return bool(_core().phrase_switch_on(os.environ.get("CORE_V2_PHRASE_ENABLED")))
    except Exception:                                                # noqa: BLE001
        return None


def _health_core_v2():
    """COUNTS of the v2 allowlist, PARSED by the handler's own rule (no hash, no number is ever reported); `listed: None` when it cannot be determined, which is different from 0 (= nobody on v2)."""
    try:
        out = dict(_core().core_v2_allowlist_summary(os.environ.get("CORE_V2_SENDERS")))
        out["qwen_writer"] = bool(_core().qwen_writer_on(os.environ.get("CORE_V2_QWEN_WRITER")))             # the PARSED writer flag (a typo reads False here AND in the handler)
        out["phrase"] = _core().core_v2_allowlist_summary(os.environ.get("CORE_V2_PHRASE_SENDERS"))        # the PHRASE step's own list, counts only
        out["cards"] = _core().core_v2_allowlist_summary(os.environ.get("CORE_V2_CARD_SENDERS"))            # the CARD step's own list, counts only (the card inventory and expiry are in the inference deep /health)
        return out
    except Exception as e:                                           # noqa: BLE001
        return {"listed": None, "rejected_entries": None, "env_present": bool(os.environ.get("CORE_V2_SENDERS", "").strip()), "phrase": {"listed": None, "rejected_entries": None, "env_present": bool(os.environ.get("CORE_V2_PHRASE_SENDERS", "").strip())}, "error": f"{type(e).__name__}: {e}"}


def _health_safety_immediate():
    """The PARSED flag and whether each safety string is APPROVED (pin set), never the strings' hashes or any message. `None` = cannot tell; False and None are different."""
    raw = os.environ.get("SAFETY_IMMEDIATE")
    try:
        c = _core()
        return {"safety_immediate": _settings().safety_immediate, "raw_env": raw, "approved": {k: isinstance(v, str) for k, v in c.SAFETY_APPROVED_SHA256.items()}}
    except Exception as e:                                           # noqa: BLE001
        return {"safety_immediate": None, "raw_env": raw, "error": f"{type(e).__name__}: {e}"}


def _health_instant_clarify():
    """The PARSED flag (never the raw env) plus the raw value, or None when it cannot be determined. A typo reads as OFF (fail closed) and is visible here as raw != parsed."""
    raw = os.environ.get("INSTANT_CLARIFY")
    try:
        return {"instant_clarify": _settings().instant_clarify, "raw_env": raw}
    except Exception as e:                                           # noqa: BLE001
        return {"instant_clarify": None, "raw_env": raw, "error": f"{type(e).__name__}: {e}"}


def _health_prewarm():
    """The PARSED settings (never the raw env), plus how long ago the container was last known used. Read-only, never raises."""
    import time as _t
    try:
        enabled, per_hour, cooldown = _prewarm_config()
        try:
            last = BRIDGE_WATCH.get(_PREWARM_TOUCH_KEY)
            age = round(_t.time() - float(last), 1) if last is not None else None
        except Exception:                                            # noqa: BLE001
            age = None
        return {"enabled": enabled, "per_hour": per_hour, "sender_cooldown_s": cooldown, "last_touch_age_s": age}
    except Exception:                                                # noqa: BLE001
        return None


def _prewarm_config():
    core = _core()
    return (core.parse_prewarm_enabled(os.environ.get("PREWARM_ENABLED")),
            core.parse_prewarm_per_hour(os.environ.get("PREWARM_PER_HOUR")),
            core.parse_prewarm_cooldown_s(os.environ.get("PREWARM_SENDER_COOLDOWN_S")))


def _note_model_touch(now=None):
    try:
        import time as _t
        BRIDGE_WATCH[_PREWARM_TOUCH_KEY] = float(now if now is not None else _t.time())
    except Exception:                                                # noqa: BLE001
        pass                                                         # a missing stamp only means one extra (capped) warm-up


def _note_core_touch(now=None):
    try:
        import time as _t
        BRIDGE_WATCH[_PREWARM_CORE_KEY] = float(now if now is not None else _t.time())
    except Exception:                                                # noqa: BLE001
        pass


def _inbound_warm(sender, settings, text=None, branch="answer", duplicate=False):
    """PARALLEL WARM-UP ON INBOUND (founder, 2026-12-04). Called from the webhook BEFORE the question is handed to answer_and_send. Issues both `.spawn()` calls back to back, so chike-inference and chike-core
    start TOGETHER instead of one after the other. Synchronous on purpose: two quick RPCs, and a detached thread could be frozen with the container once the webhook returns (see the .spawn() note at the top).
    No user content is sent, no output is read, every failure is swallowed: a warm-up can never cost a participant their answer. Returns {component: None-if-warmed | reason}."""
    import time as _t
    core = _core()
    try:
        enabled, _per_hour, _cooldown = _prewarm_config()
        now = _t.time()
        try:
            last_i = BRIDGE_WATCH.get(_PREWARM_TOUCH_KEY)
        except Exception:                                            # noqa: BLE001
            last_i = None
        try:
            last_c = BRIDGE_WATCH.get(_PREWARM_CORE_KEY)
        except Exception:                                            # noqa: BLE001
            last_c = None
        try:
            v2 = bool(core.core_v2_enabled_for(core.sender_ids(sender, settings.sender_salt)[0], settings.core_v2_senders))
        except Exception:                                            # noqa: BLE001
            v2 = False
        plan = core.inbound_warm_plan(enabled, now, last_i, last_c, v2, text=text, branch=branch, duplicate=duplicate)
        if plan["inference"] is None or plan["core"] is None:
            # THE HOURLY CAP (founder, 2026-12-04: 4/hour, a hard ceiling in parse_prewarm_per_hour). One slot per warm-up EVENT, claimed atomically (put skip_if_exists) so a burst cannot overshoot; a store
            # that cannot be read fails CLOSED here (no warm-up): the cap exists to save money, and a missed warm-up costs one slow first answer.
            try:
                _slots = core.inbound_warm_slots(now, _per_hour)
                _got = any(BRIDGE_WATCH.put(k, now, skip_if_exists=True) for k in _slots)
            except Exception:                                        # noqa: BLE001
                _got = False
            if not _got:
                plan = {"inference": "hourly_cap" if plan["inference"] is None else plan["inference"], "core": "hourly_cap" if plan["core"] is None else plan["core"]}
        if plan["inference"] is None:
            _note_model_touch(now)                                   # BEFORE the spawn: a second message seconds later must see a warm-up already in flight
            ChikeModel().served_index_identity.spawn()
        if plan["core"] is None:
            _note_core_touch(now)
            CORE_QWEN().health.spawn()
        print(f"[prewarm] inbound plan={plan}", flush=True)
        return plan
    except Exception as e:                                           # noqa: BLE001
        print(f"[prewarm] inbound failed ({type(e).__name__}) -- the question is unaffected", flush=True)
        return {"inference": f"error:{type(e).__name__}", "core": f"error:{type(e).__name__}"}


def _prewarm_sync(sender, settings):
    """Blocking; run in a thread. Returns a reason string and NEVER raises."""
    import time as _t
    core = _core()
    try:
        enabled, per_hour, cooldown = _prewarm_config()
        now = _t.time()
        try:
            last = BRIDGE_WATCH.get(_PREWARM_TOUCH_KEY)
        except Exception:                                            # noqa: BLE001
            last = None
        reason = core.prewarm_skip_reason(enabled, now, last)
        if reason:
            return reason
        sender_key, slots = core.prewarm_keys(_sender_key(sender, settings), now, cooldown, per_hour)
        if not slots:
            return "no_budget"
        if not BRIDGE_WATCH.put(sender_key, now, skip_if_exists=True):
            return "sender_cooldown"
        if not any(BRIDGE_WATCH.put(k, now, skip_if_exists=True) for k in slots):
            return "hourly_cap"
        _note_model_touch(now)                                       # BEFORE the spawn: a second greeting seconds later must see a warm-up already in flight
        ChikeModel().served_index_identity.spawn()                   # starts a container (runs load_model); the result is never read
        print("[prewarm] spawned", flush=True)
        return "spawned"
    except Exception as e:                                           # noqa: BLE001
        print(f"[prewarm] failed ({type(e).__name__}) -- the greeting is unaffected", flush=True)
        return f"error:{type(e).__name__}"


async def _settle_prewarm(task):
    """Wait (bounded) for the warm-up thread so the function does not return with it still running; never raises."""
    import asyncio
    try:
        await asyncio.wait_for(task, timeout=8)
    except Exception:                                                # noqa: BLE001
        pass


@app.function(image=image, secrets=SECRETS,
              timeout=300, retries=0)
async def greet_and_send(sender: str, sender_lid: str = None):
    import asyncio
    core = _core()
    settings = _settings()
    # Started BEFORE the first-contact send and run in a thread, so it neither waits for nor delays the greeting (see the pre-warm block above).
    # NO PRE-WARM ON A GREETING (founder, 2026-12-04, Modal credits $30 -> $6; reverses the 2026-11-28 rule): a greeting never reaches a model, and each warm-up starts two GPU apps. The participant's QUESTION
    # warms them (`_inbound_warm`, capped 4/hour). `_prewarm_sync` is kept only so its tests can show it is no longer called from here.
    prewarm = asyncio.ensure_future(asyncio.sleep(0))
    try:
        disclosure = ((await _ensure_disclosure(sender, settings, alias=sender_lid))
                      if settings.disclosure_enabled else {})
        if disclosure.get("disclosure_state") in core.FIRST_CONTACT_SENT_STATES and not _has_pending_question(sender, settings):
            # A NEW number's first contact was a greeting: the single first-contact message (which contains everything the welcome says) was just sent, and it IS the reply.
            # (If a question is already pending, the "your answer is still being prepared" notice carries separate information and still follows, as before.)
            row = core.first_contact_greeting_row(sender, settings, BUILD, disclosure)
            row.update(disclosure)
            _write_row(row)
            return {"send_ok": row["send_ok"]}
        # A greeting while a question is PENDING must not get the welcome menu (it reads as "your question was
        # forgotten"); it gets one brief line saying the answer is still being prepared.
        if _has_pending_question(sender, settings):
            row = await core.deliver_pending_notice(sender, _send_once, settings, BUILD)
        else:
            row = await core.deliver_greeting(sender, _send_once, settings, BUILD)
        row.update(disclosure)
        _write_row(row)
        return {"send_ok": row["send_ok"]}
    finally:
        await _settle_prewarm(prewarm)


@app.function(image=image, secrets=SECRETS,
              timeout=300, retries=0)
async def media_prompt_and_send(sender: str, sender_lid: str = None):
    """An UNCAPTIONED voice note / sticker / image / document / video (founder, 2026-12-07; the bridge used to drop them in silence). A NEW number first gets the single first-contact message (as for
    any first message), then, always, the one approved string `handler_core.MEDIA_PROMPT_TEXT`. Never a model call, never a held item: a fixed string that asserts nothing, on the greeting's path.
    NOT DEPLOYED: on the pre-participant deploy list with FUTA and ACHA (docs/regen_pending.md, R48)."""
    core = _core()
    settings = _settings()
    disclosure = ((await _ensure_disclosure(sender, settings, alias=sender_lid))
                  if settings.disclosure_enabled else {})
    row = await core.deliver_media_prompt(sender, _send_once, settings, BUILD)
    row.update(disclosure)
    _write_row(row)
    return {"send_ok": row["send_ok"]}


async def _ensure_disclosure(sender, settings, alias=None):
    """Wires handler_core.ensure_disclosure to the Modal Dict. put(skip_if_exists=True) is the ATOMIC
    claim that makes "never twice" hold when two messages arrive together."""
    core = _core()
    return await core.ensure_disclosure(
        sender, _send_once,
        claim=lambda k, v: DISCLOSURES.put(k, v, skip_if_exists=True),
        peek=lambda k: DISCLOSURES.get(k),
        finish=lambda k, v: DISCLOSURES.__setitem__(k, v),
        release=lambda k: DISCLOSURES.pop(k, None),
        settings=settings, build=BUILD, alias=alias)


_INFLIGHT_STALE_S = 45 * 60          # longer than the 30-min supervised model wait + margin; older is a crash


def _sender_key(sender, settings):
    return _core().sender_ids(sender, settings.sender_salt)[0]


def _mark_inflight(sender, settings):
    try:
        import time as _t
        INFLIGHT[_sender_key(sender, settings)] = {"ts": _t.time()}
    except Exception:                                                # noqa: BLE001
        pass                                    # a missing marker only costs the brief-reply nicety


def _clear_inflight(sender, settings):
    try:
        INFLIGHT.pop(_sender_key(sender, settings), None)
    except Exception:                                                # noqa: BLE001
        pass


def _has_pending_question(sender, settings) -> bool:
    """True if this sender has a question being answered now OR a draft waiting in the review queue.
    Errs toward False: a failed lookup sends the ordinary welcome, which is the old behaviour."""
    key = _sender_key(sender, settings)
    try:
        import time as _t
        rec = INFLIGHT.get(key)
        if rec and _t.time() - float(rec.get("ts") or 0) < _INFLIGHT_STALE_S:
            return True
    except Exception:                                                # noqa: BLE001
        pass
    try:
        return any(i.get("sender_hash") == key and i.get("status") == "pending" for i in _queue_items())
    except Exception:                                                # noqa: BLE001
        return False


# ── "NOT FOUND" MUST NEVER BE SAID ABOUT A DRAFT THAT EXISTS (founder, 2026-11-12) ──────────────────────────
#
# Two reviewer links (and their re-sends) answered a bare {"status":"not found"} while their drafts sat in the queue,
# stored, un-superseded and notified. The page had TWO different failures behind ONE sentence: an authentication
# failure (the r / v / t that arrived did not match what the server computes) and a failed queue read. A reviewer
# cannot tell a missing draft from a damaged link, and told "not found" they conclude the draft is gone.
#
# So: an AUTH failure says the LINK is invalid or damaged -- and says explicitly that this does NOT mean the draft is
# lost (pending drafts are never lost; they are re-notified with a fresh link). It still reveals nothing about
# whether any draft exists (the original no-enumeration property is kept: status 404, same text for a wrong token
# and an unknown id). A store ERROR says it is temporary. Only an AUTHENTICATED request for an id the store
# genuinely does not hold may say the draft is missing.
_LINK_PAGE_HEAD = ("<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'>"
                   "<title>Chike &mdash; kiungo</title><body style='font:16px/1.5 system-ui,sans-serif;"
                   "background:#111;color:#eee;margin:0;padding:18px'>")


def _link_page(title, sw, en):
    return (_LINK_PAGE_HEAD + "<h2 style='margin:0 0 10px'>" + _esc(title) + "</h2><p>" + _esc(sw) + "</p>"
            "<p style='color:#9a9a9f'>" + _esc(en) + "</p></body>")


_INVALID_LINK_SW = ("Kiungo hiki hakifanyi kazi — si sahihi, au kimeharibika njiani (kwa mfano kimekatwa au "
                    "kubadilishwa wakati wa kunakili). HII HAIMAANISHI rasimu imepotea: rasimu zinazosubiri "
                    "hazipotei, na hukumbushwa upya na kiungo kipya. Fungua kiungo kutoka kwenye ujumbe wa "
                    "'RASIMU MPYA' (kiungo chote, hadi mwisho), au subiri ukumbusho.")
_INVALID_LINK_EN = ("This link does not work -- it is invalid or was damaged in transit (cut short or altered when "
                    "copied). THIS DOES NOT MEAN THE DRAFT IS LOST: pending drafts are never lost and are "
                    "re-notified with a fresh link. Open the link from the 'RASIMU MPYA' message (the whole link, "
                    "to the end), or wait for the reminder.")


def _link_failure_shape(core, settings, r_raw, v_raw, t_raw):
    """WHY a link failed, as SHAPES only -- never the values (a token is a credential). This is the evidence the
    server could not give when two real links failed: which of r / v / t differed from what was built."""
    import re as _re
    r = core.normalise_review_id(r_raw)
    try:
        handles = {core.reviewer_id(settings.review_signing_key, n) for n, _ in settings.roster} \
            if settings.review_signing_key else set()
    except Exception:                                                # noqa: BLE001
        handles = set()
    try:
        r_known = bool(r) and r in REVIEW_QUEUE
    except Exception:                                                # noqa: BLE001
        r_known = None
    return {
        "r_present": bool(r_raw), "r_len": len(r_raw or ""), "r_had_space": " " in (r_raw or ""),
        "r_known_to_store": r_known,
        "v_present": bool(v_raw), "v_len": len(v_raw or ""), "v_is_hex": bool(_re.fullmatch(r"[0-9a-f]+", v_raw or "")),
        "v_is_a_roster_handle": (v_raw in handles) if v_raw else False,
        "t_present": bool(t_raw), "t_len": len(t_raw or ""), "t_is_hex": bool(_re.fullmatch(r"[0-9a-f]+", t_raw or "")),
        "signing_key_set": bool(settings.review_signing_key), "roster_size": len(settings.roster),
    }


def _autosend_banner(it):
    """What will happen (or already happened) to this draft without a person: sends itself, never auto-sends, or WAS auto-sent."""
    try:
        s = _settings()
        note = _core().autosend_note(it, after_s=s.autosend_after_s, enabled=s.autosend_enabled)
    except Exception:                                                # noqa: BLE001
        return ""
    if not note:
        return ""
    sent = it.get("status") == "auto_sent"
    css = ("background:#4a1010;border:2px solid #ff4d4d;color:#ffd6d6" if sent
           else "background:#10304a;border:1px solid #4da3ff;color:#d6ebff")
    return ("<div style='" + css + ";border-radius:8px;padding:10px;margin-bottom:8px;font-weight:700'>"
            + _esc(note[0]) + "<br>" + _esc(note[1]) + "</div>")


def _evidence_banner(it):
    """LOUD red block when a draft reaches review with neither engine working nor facts. An empty panel must
    never be readable as 'nothing to check' -- for the first 7 drafts ever held it was exactly that."""
    core = _core()
    if not core.evidence_is_loud(it):
        return ""
    extra = ("<br><i>" + _esc(core.EVIDENCE_PATH_MISSING) + "</i>"
             if core.evidence_state(it) == "path_missing" else "")
    return ("<div style='background:#4a1010;border:2px solid #ff4d4d;color:#ffd6d6;border-radius:8px;"
            "padding:10px;margin-bottom:8px;font-weight:700'>"
            + _esc(core.EVIDENCE_WARNING_SW) + "<br>" + _esc(core.EVIDENCE_WARNING_EN) + extra + "</div>")


def _duplicate_banner(it, items):
    """Amber block: a same / near-identical question from this sender is ALREADY pending. A re-sent question makes a
    second draft; approving both delivers the same answer twice. Evaluated LIVE against the queue, so it reflects what
    is pending now rather than what was pending when the push went out."""
    core = _core()
    try:
        dups = core.pending_duplicates(it, items)
    except Exception:                                                # noqa: BLE001
        dups = []
    if not dups or it.get("status") != "pending":
        return ""
    return ("<div style='background:#4a3a10;border:2px solid #e0a800;color:#ffe9a8;border-radius:8px;padding:10px;"
            "margin-bottom:8px;font-weight:700'>" + _esc(core.DUPLICATE_WARNING_SW.format(n=len(dups))) + "<br>"
            + _esc(core.DUPLICATE_WARNING_EN.format(n=len(dups))) + "</div>")


def _path_html(it):
    """Which SOURCE answered: the one fact that tells the reviewer whether any arithmetic was checked."""
    p = it.get("answer_path")
    if not p:
        return ""
    hint = ("" if p.startswith("engine:") and not p.endswith(":ask") else
            " &mdash; the MODEL answered from retrieved facts; NO engine, no arithmetic was checked"
            if p == "fact" else "")
    return "<div class=o>path: <b>" + _esc(p) + "</b>" + hint + "</div>"


def _disclosure_banner(it):
    """A red line on the review card when the participant's disclosure did NOT land, so the reviewer
    knows to tell them before approving. Silent when delivered/already/unrecorded (older items)."""
    if it.get("disclosure_state") in ("failed", "unknown"):
        return ("<div class=w style='color:#ff6b6b'><b>DISCLOSURE NOT DELIVERED</b> &mdash; this "
                "participant has not been told it is a supervised test. It will be re-sent with their "
                "next message; consider telling them before you approve.</div>")
    return ""


def _health_max_renotifies():
    """The cap actually applied (>= 1, no uncapped mode). Same rule as core.effective_max_renotifies, kept local so /health never depends on the package import."""
    try:
        return max(1, int(os.environ.get("MAX_RENOTIFIES", "1")))
    except Exception:                                                # noqa: BLE001
        return 1


def _health_digest_min_wait():
    """Same rule as core.parse_digest_min_wait, local so /health never depends on the package import."""
    try:
        n = float(str(os.environ.get("DIGEST_MIN_WAIT_S", "3600")).strip())
        return n if n >= 60 else 3600.0
    except Exception:                                                # noqa: BLE001
        return 3600.0


def _health_queue_depth():
    """Pending count, oldest age, the current notify mode and whether the queue alert would fire now. None when the queue cannot be read."""
    try:
        core = _core()
        items = _queue_items()
        pend = core.digest_candidates(items)
        return {"pending": len(pend), "notify_mode": core.notify_mode(len(pend), _digest_only_above()),
                "digest_only_above": _digest_only_above(), "alert_now": core.queue_depth_alert(items)}
    except Exception:                                                # noqa: BLE001
        return None


def _health_send_ceiling():
    try:
        d = dict(zip(("per_recipient_per_hour", "global_per_hour"), _send_caps()), window_s=3600.0)    # the PARTICIPANT class (keys unchanged)
        d["reviewer_per_recipient_per_hour"] = _reviewer_cap()
        d["digest_only_above"] = _digest_only_above()
        return d
    except Exception:                                                # noqa: BLE001
        return None                                                  # reported as unreadable: the tunables gate treats None as a mismatch


def _send_caps():
    """(participant per-recipient, participant global). Reviewer pushes are a SEPARATE class with their own ceiling (_reviewer_cap)."""
    return _core().parse_send_caps(os.environ.get("SEND_CAP_PER_RECIPIENT_PER_HOUR"), os.environ.get("SEND_CAP_GLOBAL_PER_HOUR"))


def _reviewer_cap():
    return _core().parse_reviewer_cap(os.environ.get("SEND_CAP_REVIEWER_PER_RECIPIENT_PER_HOUR"))


def _health_daily_limit():
    """Same rule as core.parse_daily_limit, kept local so /health never depends on the package import."""
    try:
        n = int(str(os.environ.get("DAILY_QUESTION_LIMIT", "20")).strip())
        return n if n >= 1 else 20
    except Exception:                                                # noqa: BLE001
        return 20


def _daily_limit():
    return _core().parse_daily_limit(os.environ.get("DAILY_QUESTION_LIMIT"))


async def _daily_limit_gate(sender, settings):
    """True when this question must NOT be answered because the sender is over today's limit (the notice, once a day, is sent here).
    Test senders are exempt. FAILS OPEN: a counter-store error admits the question (a courtesy limit must never block a real user)."""
    core = _core()
    try:
        key = _sender_key(sender, settings)
        if core.is_test_sender_hash(settings, key):
            return False
        limit = _daily_limit()
        r = core.claim_daily_slot(lambda k, v: DAILY_LIMIT.put(k, v, skip_if_exists=True), lambda k: DAILY_LIMIT.get(k),
                                  lambda k, v: DAILY_LIMIT.__setitem__(k, v), key, limit)
        if r["admitted"]:
            return False
        first_today = DAILY_LIMIT.put(f"{r['day']}:{key}:notice", "1", skip_if_exists=True)
    except Exception as e:                                           # noqa: BLE001
        print(f"[daily-limit] counter unavailable ({type(e).__name__}) -- question ADMITTED (fail-open)", flush=True)
        return False
    print(f"[daily-limit] ...{core.number_tail(sender)} is over {limit}/day -- not answered" + ("; notice sent" if first_today else "; no second notice today"), flush=True)
    row = (await core.deliver_daily_limit_notice(sender, _send_once, settings, BUILD, limit=limit)) if first_today else core.blank_row_for("daily_limit", sender, settings, BUILD)
    row["notice_sent"] = bool(first_today)
    _write_row(row)
    return True


def _digest_only_above():
    return _core().parse_digest_only_above(os.environ.get("DIGEST_ONLY_ABOVE"))


async def _ceiling_alert(kind, detail, label="SEND CEILING"):
    """healthchecks.io /fail ping, at most once per hour per kind (atomic put(skip_if_exists), R43). The body carries counts, never a number."""
    import asyncio
    import time as _t
    try:
        bucket = int(_t.time() // _core().SEND_WINDOW_S)
        if not SEND_CEILING.put(f"alert:{kind}:{bucket}", _t.time(), skip_if_exists=True):
            return
        await asyncio.to_thread(_ping_healthcheck, "fail", f"chike-whatsapp {label} {kind}: {detail}"[:900])
    except Exception as e:                                           # noqa: BLE001
        print(f"[ceiling] alert not sent ({type(e).__name__})", flush=True)


async def _ceiling_gate(to):
    """(allowed, detail). EVERY outbound message goes through here. FAIL-CLOSED: if the ledger cannot be written or read, nothing is sent.
    Reserve first, then count: a racing container sees our reservation and both over-refuse rather than over-send. A refused reservation is
    deleted, so a stuck retry loop cannot keep the window pinned full."""
    import time as _t
    import uuid
    core = _core()
    per_rcpt, glob = _send_caps()
    try:
        roster = _settings().roster
    except Exception:                                                # noqa: BLE001
        roster = []                                                  # unknown roster: everyone is a PARTICIPANT (fail-safe class)
    is_rev = core.is_reviewer_number(to, roster)
    if is_rev:
        per_rcpt = _reviewer_cap()
        glob = per_rcpt * max(1, len(roster))                        # the reviewer class's own hard brake: every reviewer at their cap, no more
    now = _t.time()
    tag = core.send_ceiling_tag(to, os.environ.get("SENDER_SALT", ""), reviewer=is_rev)
    key = core.send_ceiling_key(now, tag, uuid.uuid4().hex[:8])
    try:
        SEND_CEILING[key] = 1
        keys = list(SEND_CEILING.keys())
    except Exception as e:                                           # noqa: BLE001
        print(f"[ceiling] ledger unavailable ({type(e).__name__}) -- send REFUSED (fail-closed)", flush=True)
        return False, "send ceiling ledger unavailable: refused (fail-closed)"
    d = core.send_ceiling_decision(keys, tag, now, per_recipient=per_rcpt, global_cap=glob)
    for k in keys:                                                   # best-effort prune of reservations older than the window
        try:
            if float(str(k).split(":", 1)[0]) < (now - core.SEND_WINDOW_S) * 1000.0:
                SEND_CEILING.pop(k, None)
        except Exception:                                            # noqa: BLE001
            continue
    if not d["allowed"]:
        try:
            SEND_CEILING.pop(key, None)
        except Exception:                                            # noqa: BLE001
            pass
        print(f"[ceiling] SEND REFUSED: {d['capped']} ceiling reached (recipient {d['recipient_n'] - 1}/{per_rcpt}, "
              f"global {d['global_n'] - 1}/{glob} in the last hour)", flush=True)
        await _ceiling_alert("CAP", f"{d['class']} {'/'.join(d['capped'])} ceiling reached -- sending STOPPED (recipient {per_rcpt}/h, class total {glob}/h)")
        return False, f"send ceiling reached ({'/'.join(d['capped'])}): refused"
    if d["warn"]:
        await _ceiling_alert("WARNING", f"{d['class']} {'/'.join(d['warn'])} at 50% or more (recipient {d['recipient_n']}/{per_rcpt}, class total {d['global_n']}/{glob} per hour)")
    return True, None


import contextvars as _cv
# Per-TASK (each reviewer push runs in its own task), so concurrent pushes cannot read each other's id. Set by _send_once_bridge, read by the push coroutine that awaited it.
_LAST_SEND_ID = _cv.ContextVar("chike_last_send_id", default=None)
_NO_RECEIPT_WAIT = _cv.ContextVar("chike_no_receipt_wait", default=False)


async def _send_once(to: str, text: str):
    """(ok, detail). The retry policy lives in handler_core, where it is tested. Every outbound passes the send ceilings first."""
    allowed, why = await _ceiling_gate(to)
    if not allowed:
        return False, why
    if TRANSPORT == "bridge":
        return await _send_once_bridge(to, text)
    return await _send_once_wappfly(to, text)


def _index_ledger_send(to, body):
    """Record `<owner hash>:<message id>` for a send to a PARTICIPANT (reviewers are not indexed). Best effort and never raises: a lost index entry only means a
    deletion on request cannot find that one ledger row, which the 24 h prune removes anyway."""
    try:
        mid = body.get("id") if isinstance(body, dict) else None
        if not mid:
            return
        import time as _t
        core = _core()
        settings = _settings()
        if core.is_reviewer_number(to, settings.roster):
            return
        LEDGER_INDEX.put(core.ledger_index_key(core.ledger_owner_hash(to, settings.sender_salt), str(mid)), _t.time(), skip_if_exists=True)
    except Exception:                                                # noqa: BLE001
        pass


async def _send_once_bridge(to: str, text: str):
    """ok is True ONLY on WhatsApp's delivery receipt, relayed by the bridge. Accepted-but-not-
    receipted comes back as a PENDING_RECEIPT detail, which the retry layer never retries (a
    resend could duplicate). Only a request that never reached the bridge is retryable."""
    import httpx
    core = _core()
    token = os.environ.get("BRIDGE_SEND_TOKEN", "")
    if not token:
        return False, "BRIDGE_SEND_TOKEN unset"
    try:
        async with httpx.AsyncClient(
                timeout=float(os.environ.get("BRIDGE_TIMEOUT_S", "35"))) as client:
            r = await client.post(f"{BRIDGE_URL}/send",
                                  headers={"authorization": f"Bearer {token}"},
                                  json=({"to": to, "text": text, "wait_receipt": False} if _NO_RECEIPT_WAIT.get() else {"to": to, "text": text}))
        try:
            body = r.json()
        except Exception:                                            # noqa: BLE001
            body = None
        _LAST_SEND_ID.set(body.get("id") if isinstance(body, dict) else None)
        _index_ledger_send(to, body)
        return core.bridge_send_result(r.status_code, body)
    except (httpx.ConnectError, httpx.ConnectTimeout) as e:
        return False, f"bridge unreachable: {type(e).__name__}"      # never reached it: retryable
    except Exception as e:                                           # noqa: BLE001
        # The request may have reached the bridge and been sent: AMBIGUOUS, so never retried.
        return False, f"{core.PENDING_RECEIPT}: no response from the bridge ({type(e).__name__})"


async def _send_once_wappfly(to: str, text: str):
    """The old vendor path. Kept configured but unused until the bridge is verified."""
    import httpx
    timeout = float(os.environ.get("WAPPFLY_TIMEOUT_S", "15"))
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            r = await client.post(
                WAPPFLY_SEND_URL,
                headers={"X-API-Token": os.environ.get("WAPPFLY_TOKEN", ""),
                         "Content-Type": "application/json"},
                json={"to": to, "text": text},
            )
        if r.status_code < 400:
            return True, None
        return False, f"HTTP {r.status_code}: {r.text[:200]}"
    except Exception as e:                                           # noqa: BLE001
        return False, f"{type(e).__name__}: {e}"


def _bridge_status_now():
    """(verdict, detail, rec, alive) from the bridge's OWN published state. Read-only; never
    raises and never sends. An unreadable store is 'error', never 'connected'."""
    import time
    try:
        rec = BRIDGE_OPS.get("state")
        alive = {k: BRIDGE_OPS[k] for k in BRIDGE_OPS.keys() if k.startswith("alive:")}
        verdict, detail = _core().bridge_verdict(rec, alive, time.time())
        return verdict, detail, rec, alive
    except Exception as e:                                           # noqa: BLE001
        return "error", f"{type(e).__name__}", None, {}


# ALERTING IS A DEAD-MAN'S SWITCH (founder, 2026-11-13): healthchecks.io. The watcher pings HEALTHCHECK_PING_URL on every
# healthy poll and `<url>/fail` when it detects a problem; the service emails the founder on a fail ping AND when pings
# STOP -- which also covers Modal's scheduler dying, the one failure an emailing watcher cannot report. The URL is a
# credential (anyone holding it can mark the check healthy): it is never logged, never returned, never in /health.
# ⛔ THE SMTP PATH BELOW IS DEAD CODE (marked 2026-11-22, founder's decision): NOTHING CALLS IT and it can never send (ALERT_SMTP_* / ALERT_TO are not configured). healthchecks.io is the ONLY alert path. The stored
# `last_alert_email_ok` / `last_alert_email_error` fields in the session record are STALE leftovers from before 2026-11-13, not evidence of an attempt. Kept, not deleted, only because tests reference it; do not read its
# presence as a working channel (an alert path never seen to deliver is an inert control, R26).
_ALERT_KEYS = ("HEALTHCHECK_PING_URL",)
_SMTP_KEYS = ("ALERT_SMTP_HOST", "ALERT_SMTP_USER", "ALERT_SMTP_PASS", "ALERT_TO")


def _alerting_configured():
    return all(os.environ.get(k, "") for k in _ALERT_KEYS)


def _smtp_configured():
    return all(os.environ.get(k, "") for k in _SMTP_KEYS)


def _ping_healthcheck(kind, body="", url_env="HEALTHCHECK_PING_URL", user_agent="chike-bridge-watch"):
    """(ok, error). kind 'ok' -> the check's ping URL; 'fail' -> `<url>/fail`. Three attempts (the service's own advice),
    each 10 s. The error is a CLASS or an HTTP status -- never the URL, which is the credential.

    `user_agent` is the label healthchecks.io shows beside each ping. It DEFAULTS to the original "chike-bridge-watch" so the bridge watcher, the canary and the
    alert pings are unchanged; the archiver passes its own ("chike-archive"), because its pings were showing up on its own check labelled as the bridge watcher."""
    import time
    import urllib.error
    import urllib.request
    url = os.environ.get(url_env, "").strip()
    if not url:
        return False, "not configured"
    if not url.startswith("https://"):
        return False, "not https"
    target = url.rstrip("/") + ("/fail" if kind == "fail" else "")
    data = (body or "").encode("utf-8")[:10000]
    last = "unknown"
    for attempt in range(3):
        try:
            req = urllib.request.Request(target, data=data, method="POST",
                                         headers={"User-Agent": str(user_agent)})
            with urllib.request.urlopen(req, timeout=10) as r:
                if 200 <= int(r.status) < 300:
                    return True, None
                last = f"HTTP {r.status}"
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
        except Exception as e:                                       # noqa: BLE001
            last = type(e).__name__
        if attempt < 2:
            time.sleep(1)
    return False, last


def _send_alert_email(subject, body):
    """DEAD CODE -- NOTHING CALLS THIS and it cannot send (SMTP unconfigured); healthchecks.io is the ONLY alert path (2026-11-22). (ok, detail). UNUSED since 2026-11-13 (the poll pings healthchecks.io instead); kept, with its own SMTP_* keys,
    so a second channel can be switched back on without rewriting it. EMAIL TO THE FOUNDER, NOT WHATSAPP: the channel
    being watched is the one that failed. This is not a participant send path."""
    import smtplib
    from email.message import EmailMessage
    if not _smtp_configured():
        return False, "alerting not configured (ALERT_SMTP_* / ALERT_TO missing)"
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = os.environ.get("ALERT_FROM") or os.environ["ALERT_SMTP_USER"]
        msg["To"] = os.environ["ALERT_TO"]
        msg.set_content(body)
        with smtplib.SMTP(os.environ["ALERT_SMTP_HOST"],
                          int(os.environ.get("ALERT_SMTP_PORT", "587")), timeout=30) as smtp:
            smtp.starttls()
            smtp.login(os.environ["ALERT_SMTP_USER"], os.environ["ALERT_SMTP_PASS"])
            smtp.send_message(msg)
        return True, None
    except Exception as e:                                           # noqa: BLE001
        return False, f"{type(e).__name__}"


def _inference_web_status():
    """(ok, error). A SHALLOW check of the chike-inference web tier: its /health answers 200 with status ok. It does NOT
    wake the GPU (that would cost a cold start every poll). Never raises; the error is a class name."""
    import json as _json
    import urllib.request
    url = os.environ.get("INFERENCE_HEALTH_URL", "https://prosperpiusmbaruku007--chike-inference-health.us-east.modal.run")
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            body = _json.loads(r.read().decode("utf-8"))
            if int(r.status) == 200 and body.get("status") == "ok":
                return True, None
            return False, f"status {body.get('status')!r}"
    except Exception as e:                                           # noqa: BLE001
        return False, type(e).__name__


def _model_watch():
    try:
        return dict(BRIDGE_WATCH.get("model_watch") or {})
    except Exception:                                                # noqa: BLE001
        return {}


def _session_state():
    try:
        return dict(BRIDGE_WATCH.get(_WATCH_KEY) or {})
    except Exception:                                                # noqa: BLE001
        return {}


# READ-ONLY WATCHER. It reads the bridge's published state and may send ONE kind of message: a ping to
# HEALTHCHECK_PING_URL (ok, or /fail). It has no WhatsApp send path, no queue access and no model call, and
# tests/test_wappfly_poll.py parses this function's AST to keep it that way -- the same
# structural guarantee the review sweeper carries, for the same reason. Every 2 minutes with a
# two-reading debounce, so a dropped connection is emailed in about 4 minutes; two lease-holders
# are emailed on the FIRST sighting, because two sockets is the failure this design exists to
# prevent.
@app.function(image=image, secrets=SECRETS, timeout=120,
              schedule=_sched(modal.Period(minutes=2)))
def poll_bridge_status():
    import time
    core = _core()
    now = time.time()
    verdict, detail, rec, alive = _bridge_status_now()
    prev = _session_state()
    threshold = 1 if str(detail).startswith("TWO_SOCKETS") else 2
    state, events = core.advance_session_health(prev, verdict, detail, now,
                                                fail_threshold=threshold)
    outbound = ((rec or {}).get("node") or {}).get("outbound") or {}
    flagged = int(outbound.get("flagged_no_receipt") or 0)
    # An unreceipted send is two different things: the bridge may be broken (page, hourly), or
    # that recipient's phone is off (low priority, daily). See core.pending_alert_kind.
    kind = core.pending_alert_kind((rec or {}).get("node"))
    if kind and core.pending_alert_due(
            prev.get("last_pending_alert_ts"), flagged, now,
            every_s=3600 if kind == "bridge_suspect" else 86400):
        events.append("pending_" + kind)
        state["last_pending_alert_ts"] = now
    sent = []
    notes = []
    for ev in events:
        last_ok = state.get("last_ok_ts")
        since = (f"last seen connected {int((now - last_ok) / 60)} min ago"
                 if last_ok else "never seen connected by this poll")
        if ev == "recovered":
            subj = "CHIKE bridge RECOVERED"
            body = "The WhatsApp bridge reports connected again, socket open, one lease holder."
        elif ev == "pending_bridge_suspect":
            subj = "CHIKE bridge: sends WITHOUT a receipt and NOTHING receipted since"
            body = (f"{flagged} message(s) were accepted by WhatsApp but no delivery receipt of "
                    f"ANY message has arrived since the oldest was sent "
                    f"({int(outbound.get('oldest_pending_s') or 0)}s ago). They were NOT resent. "
                    "The bridge or WhatsApp may be broken: check GET /health -> bridge.")
        elif ev == "pending_recipient_offline":
            subj = "CHIKE bridge (low priority): a recipient's phone looks offline"
            body = (f"{flagged} message(s) have no delivery receipt after the ceiling, but other "
                    "messages HAVE been receipted since, so the bridge is working and that "
                    "recipient's phone is probably off. They were NOT resent. Sent at most once "
                    "a day.")
        else:
            two = str(detail).startswith("TWO_SOCKETS")
            subj = ("CHIKE bridge: TWO SOCKETS" if two else
                    "CHIKE bridge DOWN" if ev == "down" else "CHIKE bridge STILL DOWN")
            body = (f"Bridge status: {verdict} ({detail}); {since}.\n"
                    "Inbound and replies may not be flowing. Check GET /health -> bridge and "
                    "the chike-bridge app logs. A logged-out session needs a new QR scan.")
        notes.append(f"{subj}: {body}")
        sent.append({"event": ev})
        print(f"[bridge-poll] EVENT {ev}", flush=True)
    # chike-inference is on the same switch (2026-11-13): a dead model must not look like "slow drafts". TWO signals, because
    # each is blind to the other's failure: a SHALLOW web-tier check every poll (does not wake the GPU) catches a stopped or
    # crashed app; the outcome of REAL questions catches a GPU path that fails while the web tier is up.
    inf_ok, inf_err = _inference_web_status()
    state["inference_failures"] = 0 if inf_ok else int(state.get("inference_failures") or 0) + 1
    state["inference_last_error"] = inf_err
    problems = []
    if state["inference_failures"] >= 2:
        problems.append(f"chike-inference web tier not answering ({inf_err}) for {state['inference_failures']} polls")
    mw_problem = core.model_watch_problem(_model_watch(), now)
    if mw_problem:
        problems.append(mw_problem)
    # THE HEARTBEAT. Sent on EVERY poll, before the state write, so a failing write cannot silence it; a poll that
    # never runs sends nothing, and that silence is itself the alarm.
    decision, reason = core.heartbeat_decision(verdict, detail, state, threshold, kind, extra_problems=problems)
    ping = None
    if decision != "skip":
        text = (f"{reason}\n" + "\n".join(notes))[:2000] if decision == "fail" else ""
        p_ok, p_err = _ping_healthcheck(decision, text)
        ping = {"kind": decision, "ok": p_ok}
        state.update(last_ping_kind=decision, last_ping_ok=p_ok, last_ping_error=p_err, last_ping_ts=now)
        print(f"[bridge-poll] heartbeat {decision} ok={p_ok}{'' if p_ok else ' error=' + str(p_err)}", flush=True)
    else:
        print(f"[bridge-poll] heartbeat skipped: {reason}", flush=True)
    try:
        BRIDGE_WATCH[_WATCH_KEY] = state
    except Exception as e:                                           # noqa: BLE001
        print(f"[bridge-poll] state not stored: {type(e).__name__}", flush=True)
    print(f"[bridge-poll] {verdict} ({detail}) failures={state.get('consecutive_failures')} "
          f"pending_flagged={flagged}", flush=True)
    return {"verdict": verdict, "events": sent, "ping": ping}


def _fire_test_ping(kind):
    """ONE ping on demand, so the founder can see the alert path DELIVER (an alert path never seen to deliver is
    the same mistake as trusting 'accepted'). `fail` sends /fail with a body saying it is a test; `ok` sends a
    normal ping so the check shows healthy again. Never returns or logs the URL. Not a participant send path."""
    import time
    if kind not in ("fail", "ok"):
        return {"ok": False, "error": "kind must be 'fail' or 'ok'"}
    body = ("TEST FAILURE fired from the admin endpoint -- NOT a real outage. A normal ping follows."
            if kind == "fail" else "")
    p_ok, p_err = _ping_healthcheck(kind, body)
    rec = {"ts": time.time(), "kind": kind, "ok": p_ok, "error": p_err}
    try:
        BRIDGE_WATCH["alert_test"] = rec
    except Exception as e:                                           # noqa: BLE001
        print(f"[alert-test] not recorded: {type(e).__name__}", flush=True)
    print(f"[alert-test] {kind} ok={p_ok}{'' if p_ok else ' error=' + str(p_err)}", flush=True)
    return {"kind": kind, "ok": p_ok, "error": p_err}


@app.function(image=image, secrets=SECRETS)
@modal.fastapi_endpoint(method="POST")
def alert_test(token: str = None, kind: str = "fail"):
    """ADMIN-ONLY. POST ?token=<ADMIN_TOKEN>&kind=fail|ok. A POST, never a GET, because a link preview fetches GETs."""
    if not _admin_ok(token):
        return _cors({"ok": False, "detail": "not found"}, 404)
    return _cors(_fire_test_ping(kind))


@app.function(image=image, secrets=SECRETS)
def alert_test_remote(kind: str = "fail"):
    """The same ping, callable only with workspace credentials (`modal.Function.from_name(...).remote(kind)`)."""
    return _fire_test_ping(kind)


# ---------------------------------------------------------------------------
# the front door
# ---------------------------------------------------------------------------

# min_containers=0 and a long scaledown: a CPU container is ~$0.10/mo used this way
# against ~$5.68/mo always-warm, and the GPU's own cold start dwarfs the webhook's.
# Buy warmth only if the transcripts show Wappfly retrying on slow delivery — the same
# discipline as holding the GPU scaledown at 600 (300 until 2026-11-26).
@app.function(image=image, secrets=SECRETS,
              min_containers=0, scaledown_window=1200)
@modal.fastapi_endpoint(method="POST")
def webhook(item: dict, token: str = None):
    """Always returns 200. Wappfly must never see an error it might redeliver — there
    was no dedupe on redelivery (until 2026-12-02), so a retry meant a duplicate answer. NOW the bridge retries a failed forward and this endpoint de-duplicates by WhatsApp message id
    (INBOUND_SEEN), and EVERY exit records an outcome: a spawned reply, a held item, or a ROW saying why nothing was sent (duplicate / ignored / unauthorized / dropped_not_roster / error)."""
    seen_key = None           # set once this delivery is claimed in INBOUND_SEEN; released if the dispatch fails, so the bridge's retry is not mistaken for a duplicate
    try:
        core = _core()
        expected = os.environ.get("WEBHOOK_TOKEN", "")
        if expected:
            if token != expected:
                # WAS SILENT. A rejected delivery returned 200 and printed nothing, so it
                # was detectable only by noticing which log lines were ABSENT — which is
                # how 2026-08-14's fourth failed send had to be diagnosed. Record it.
                #
                # THE RECEIVED-TOKEN FINGERPRINT is the point of this block. Both ends
                # hashed to 15d40b19 and the endpoint still rejected, so the value is
                # altered in transit — but nothing could SEE the arriving value, and
                # neither party may print it. Fingerprinting what arrived turns
                # "the tokens look the same but don't match" into a comparison.
                # It goes in the ROW, not only the log: Modal Starter deletes logs after
                # one day, and this is the evidence for a vendor conversation.
                row = core.rejection_row("unauthorized", item, _settings(), BUILD)
                row["supplied_token_fingerprint"] = _fp(token)
                row["supplied_token_len"] = len(token or "")
                row["expected_token_fingerprint"] = _fp(expected)
                row["expected_token_len"] = len(expected)
                print("[webhook] REJECTED: token mismatch "
                      f"(supplied={'yes' if token else 'none'} "
                      f"fp={row['supplied_token_fingerprint']} "
                      f"len={row['supplied_token_len']} vs "
                      f"expected fp={row['expected_token_fingerprint']} "
                      f"len={row['expected_token_len']})")
                _write_row(row)
                return {"status": "unauthorized"}
        else:
            # Opt-in hardening. Unset preserves the Railway behaviour (an open webhook)
            # so switching Wappfly over cannot lock the pilot out on day one — but an
            # open webhook lets anyone who guesses the URL burn GPU. Set it.
            print("[webhook] WARNING: WEBHOOK_TOKEN unset — this endpoint is OPEN")

        parsed = core.parse_webhook(item)
        if not parsed:
            # WAS SILENT for the same reason. The recorded payload_shape (keys only, never
            # values) says WHY the parse declined — wrong event, fromMe, missing text or
            # missing JID — which settles next time what took three log-reads this time.
            print("[webhook] IGNORED: parse_webhook declined the payload")
            _write_row(core.rejection_row("ignored", item, _settings(), BUILD))
            return {"status": "ignored"}

        # The reply address is now a phone JID for @lid senders, so log the tail and domain
        # only: a full phone number does not belong in a log that outlives the request.
        _h, _tail = core.sender_ids(parsed["sender"])
        print(f"[chike] From: ...{_tail}@{core.sender_domain(parsed['sender'])}"
              f"{' (phone resolved from lid)' if parsed.get('sender_lid') else ''}"
              f" — {parsed['text'][:80]}")
        if parsed["sender"].endswith("@lid"):
            # KEY NAMES ONLY, never values. A `@lid` sender is a linked-ID, not the phone
            # number, and whether Wappfly also sends the phone JID in some field decides
            # whether a reply can be addressed to a number we KNOW delivers (2026-11-10).
            _m = (item.get("data") or {}).get("messages") or {}
            print(f"[chike] LID sender; messages keys = {sorted(_m)[:30]}; "
                  f"key keys = {sorted(_m.get('key') or {})[:15]}")
        # A reviewer's reply to a CARD is a review interaction, never a participant question (founder amendment, 2026-11-28). Consumed here, before anything else sees it.
        _quoted = parsed.get("quoted_id")
        try:
            _known_card = bool(_quoted) and REVIEW_PUSHES.get(_quoted) is not None
        except Exception:                                            # noqa: BLE001
            _known_card = False
        _reply_class = core.classify_reviewer_reply(parsed, _settings().roster, _known_card)
        # DE-DUPLICATE by WhatsApp message id (put-if-absent: the exactly-once decision, R43). The bridge RETRIES a forward that failed or whose response was lost, so a message that WAS processed must be
        # a no-op the second time. A delivery with no id, or an unreadable store, is processed once as before (a duplicate answer is the lesser harm than a lost message).
        _sk = core.inbound_seen_key(parsed)
        if _sk:
            import time as _t
            try:
                _first = INBOUND_SEEN.put(_sk, {"ts": _t.time()}, skip_if_exists=True)
            except Exception as _e:                                  # noqa: BLE001
                _first = True
                print(f"[webhook] dedupe store unreadable ({type(_e).__name__}): processing without it", flush=True)
            if not _first:
                print("[webhook] duplicate delivery of a message already handled: no second answer (deliberate)", flush=True)
                _write_row(core.rejection_row("duplicate", item, _settings(), BUILD))
                return {"status": "duplicate"}
            seen_key = _sk
        _futa_pending = _futa_is_pending(parsed["sender"]) if core.futa_confirm_word(parsed["text"]) else False       # a confirmation word with NO live request is an ordinary message
        branch = core.inbound_branch(parsed, _reply_class, _futa_pending)
        if branch == "review_reply":
            review_reply_and_act.spawn(parsed["sender"], parsed["text"], _quoted, sender_lid=parsed.get("sender_lid"))
            return {"status": "ok"}
        if branch == "dropped_not_roster":
            print("[review/reply] not_roster (a non-roster sender quoted a card; dropped)", flush=True)
            _write_row(core.rejection_row("dropped_not_roster", item, _settings(), BUILD))      # a ROW, not only a log line: the invariant is no silent no-reply
            return {"status": "ignored"}
        _record_alias(parsed["sender"], parsed.get("sender_lid"))
        if branch == "greeting":
            greet_and_send.spawn(parsed["sender"], sender_lid=parsed.get("sender_lid"))
        elif branch == "media_prompt":
            media_prompt_and_send.spawn(parsed["sender"], sender_lid=parsed.get("sender_lid"))
        elif branch == "futa":
            futa_request.spawn(parsed["sender"], sender_lid=parsed.get("sender_lid"))
        elif branch == "opt_out":
            opt_out_request.spawn(parsed["sender"], sender_lid=parsed.get("sender_lid"))
        elif branch == "futa_confirm":
            futa_confirm.spawn(parsed["sender"], sender_lid=parsed.get("sender_lid"), text=parsed["text"])
        else:
            try:
                _inbound_warm(parsed["sender"], _settings(), text=parsed["text"])          # wake chike-inference AND chike-core together, only for a message that will reach a model
            except Exception:                                        # noqa: BLE001
                pass
            _chk = False
            try:
                _st = _settings()
                _chk = core.is_check_only(parsed, core.sender_ids(parsed["sender"], _st.sender_salt)[0], _st.test_sender_hashes)
            except Exception:                                        # noqa: BLE001
                _chk = False                                         # fail closed: an ordinary message
            from datetime import datetime as _dta, timezone as _tza
            answer_and_send.spawn(parsed["sender"], parsed["text"],
                                  sender_lid=parsed.get("sender_lid"), check_only=_chk,
                                  arrived_at=_dta.now(_tza.utc).isoformat(timespec="seconds"))
        return {"status": "ok"}

    except Exception as e:                                           # noqa: BLE001
        print(f"[webhook] Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        try:
            if seen_key:
                INBOUND_SEEN.pop(seen_key, None)                     # release the claim: the bridge's retry must be PROCESSED, not dismissed as a duplicate
            _write_row(core.rejection_row("error", item, _settings(), BUILD))          # was print-only: an exception here lost the message without a trace
        except Exception:                                            # noqa: BLE001
            pass
        return {"status": "error"}


# ---------------------------------------------------------------------------
# SUPERVISED REVIEW — the queue the founder clears from a phone
# ---------------------------------------------------------------------------
# ⚠️ DESIGNED FOR ONE THUMB AND A BAD CONNECTION, because that is where it will be used. No
# framework, no external asset, no JS beyond one fetch — a review queue that needs a good
# connection is a review queue that gets skipped, and this one runs over the same Tanzanian
# link that has dropped three measurement runs this month.
#
# ⛔ AND IT SHOWS THE EVIDENCE, NOT JUST THE DRAFT. The engine's deterministic working and the
# facts retrieval served sit under the reply, because a reviewer shown only the Swahili prose
# is being asked to judge it against memory — which is exactly how two of my own adjudications
# went wrong this week by reading the gold instead of the served index.


def _admin_ok(token):
    expected = os.environ.get("ADMIN_TOKEN", "")
    return bool(expected) and token == expected


def _queue_items():
    out = []
    try:
        for k in REVIEW_QUEUE.keys():
            try:
                out.append(REVIEW_QUEUE[k])
            except Exception:                                        # noqa: BLE001
                continue
    except Exception as e:                                           # noqa: BLE001
        print(f"[review] queue read failed ({type(e).__name__}: {e})")
    return sorted(out, key=lambda i: i.get("ts_held") or "")


def _esc(x):
    return str(x or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _draft_link(settings, item, number):
    """The per-(draft, reviewer) link. No phone number in the URL — a reviewer handle."""
    core = _core()
    # ⛔ ONE OPAQUE STRING IN THE PATH (2026-11-12): `<d host>/<token>`, token = handle + signature + base32(id) -- no
    # `&`, no `=`, no `+`, no `%`, all lower-case. The three-parameter query it replaces
    # (`?r=<id with + and :>&v=…&t=…`) is what link detection, copy-paste and in-app browsers cut or "clean"; four
    # real links failed authentication on 2026-11-12. Same signing, same authenticate_reviewer: a different envelope.
    # (The OLD query form is still ACCEPTED by `d`, so links already on a reviewer's phone keep working.)
    # FAILS CLOSED: a link with any character a chat app might treat specially is refused, not sent.
    return core.assert_chat_safe_link(
        f"{REVIEW_D_URL}/{core.review_link_token(settings.review_signing_key, item['review_id'], number)}")


_NOTIFY_PARALLEL_MAX = 4


async def _push_card(core, settings, item, number, name, renotify):
    """One reviewer's card push. Returns (ok, detail). Never waits for the delivery receipt (the bridge returns on acceptance; a stall is flagged by the bridge watch and the sweeper re-notifies), and records
    the WhatsApp message id of the card so a quoted reply can be mapped back to this draft. Runs in its own task, so the two context variables cannot leak into a sibling push."""
    import time as _t
    text = core.notification_text(
        item, _draft_link(settings, item, number), reviewer_name=name,
        renotify=renotify,
        autosend_note_text=core.autosend_note(item, after_s=settings.autosend_after_s,
                                              enabled=settings.autosend_enabled))
    _LAST_SEND_ID.set(None)
    _NO_RECEIPT_WAIT.set(True)
    try:
        ok, detail = await _send_once(number, text)
        mid = _LAST_SEND_ID.get()
    finally:
        _NO_RECEIPT_WAIT.set(False)
    if mid:
        rec = core.card_push_record(item, number, _t.time())
        if rec:                                                      # a model-failure card has no draft: nothing to approve by reply
            try:
                REVIEW_PUSHES[str(mid)] = rec
            except Exception as e:                                   # noqa: BLE001
                print(f"[review] card id not recorded ({type(e).__name__}): reply-to-approve is unavailable for this card; the link still works", flush=True)
    return ok, detail


async def _notify_reviewers(item, *, renotify=False):
    """Push one draft to every reviewer on the roster, each with their own link.

    ⛔⛔ IF THE ROSTER IS EMPTY OR THE SIGNING KEY IS MISSING, NOTHING IS SENT AND THE DRAFT
    HOLDS. It is never auto-approved, never auto-sent and never discarded — it stays pending
    and the sweeper keeps re-notifying. A misconfigured roster must cost a delay, never an
    unreviewed answer.

    ⚠️ IT NOTIFIES EVERY REVIEWER RATHER THAN ONE, AND THE CLAIM LOCK IS WHAT MAKES THAT
    SAFE. Round-robin would be cheaper on notifications and far worse in practice: a
    reviewer who is asleep, driving or out of signal silently becomes a queue of one. The
    lock means whoever opens first owns it, so capacity is whoever is actually awake.
    """
    core = _core()
    settings = _settings()
    if not settings.roster or not settings.review_signing_key:
        print(f"[review] NOT NOTIFIED {item['review_id']} — "
              f"roster={len(settings.roster)} signing_key="
              f"{bool(settings.review_signing_key)}. The draft HOLDS.", flush=True)
        return 0
    if not _review_urls_set():
        print(f"[review] NOT NOTIFIED {item['review_id']} — REVIEW_D_URL / REVIEW_CLAIM_URL / "
              f"REVIEW_ACT_URL are not all set, so any link would be unusable inside "
              f"WhatsApp. The draft HOLDS.", flush=True)
        return 0
    # DUPLICATES ARE COMPUTED NOW, NOT TAKEN FROM WHAT WAS STORED AT HOLD TIME. A draft held before the duplicate flag existed
    # has no stored field, and a re-notification must still warn about its near-identical sibling (the two pairs that sat
    # pending for one participant were exactly such drafts). Live against the queue, so a decided sibling stops flagging.
    try:
        item = {**item, "duplicates_pending": core.pending_duplicates(item, _queue_items())}
    except Exception:                                                # noqa: BLE001
        pass
    import asyncio
    ok_count = 0
    raised = None
    reviewers = list(settings.roster)
    # PARALLEL, in batches (founder, 2026-11-28): the pushes used to go one reviewer at a time, each waiting for WhatsApp's delivery receipt, so N reviewers cost N receipt waits. The bridge's pacer still
    # spaces the sends (~2 s apart) and refuses one queued longer than ~10 s, so batches of _NOTIFY_PARALLEL_MAX stay inside that bound.
    for i in range(0, len(reviewers), _NOTIFY_PARALLEL_MAX):
        batch = reviewers[i:i + _NOTIFY_PARALLEL_MAX]
        results = await asyncio.gather(*[_push_card(core, settings, item, number, name, renotify) for number, name in batch], return_exceptions=True)
        for (number, name), res in zip(batch, results):
            if isinstance(res, BaseException):
                print(f"[review] notify RAISED to ...{core.number_tail(number)} for {item['review_id']}: {type(res).__name__}", flush=True)
                raised = raised or res                    # re-raised below, once the whole batch has been attempted: the hold's handler keeps the draft pending, as before
                continue
            ok, detail = res
            if ok or core.is_pending_receipt(detail):      # accepted by WhatsApp; the ceiling flags a stall
                ok_count += 1
            else:
                print(f"[review] notify FAILED to ...{core.number_tail(number)} for "
                      f"{item['review_id']}: {detail}", flush=True)
    if raised is not None:
        raise raised
    return ok_count


def _fresh_item(item):
    """The CURRENT stored copy of a queue item (the caller's copy may be seconds old: a sweep holds one across network awaits).

    Returns **None when the item NO LONGER EXISTS** (archived or removed while the caller held its copy): the caller must then write
    NOTHING. Writing the stale copy back would RESURRECT a deleted draft (seen live 2026-11-13: two probe drafts archived out of the
    queue were re-created by an in-flight re-notify sweep and went on pinging the reviewer). Falls back to the caller's copy only
    when the store cannot be READ (not when the key is simply absent)."""
    try:
        return dict(REVIEW_QUEUE[item["review_id"]])
    except KeyError:
        return None
    except Exception:                                                # noqa: BLE001
        return item


def _stamp_renotify_claim(item):
    """ATOMIC CLAIM + STAMP-BEFORE-SEND for one reminder (2026-11-26, the reminder storm). Returns the fresh stored item, or None when this
    reminder must NOT be sent: the item is gone, or another sweep already claimed reminder number N for it.

    The claim is `put(skip_if_exists=True)` on a per-(item, reminder number) key -- never a read-then-write (R43) -- so however many sweeps overlap,
    reminder N of an item is sent by at most one of them. `last_notified_at` and `renotify_count` are written BEFORE the send, so a sweep that
    starts while this one is still awaiting the network already sees the item as notified (the old code stamped AFTER the send, and a slow send
    made every overlapping sweep think the item was still due). Only this sweep's own fields are changed on a fresh re-read."""
    from datetime import datetime, timezone
    fresh = _fresh_item(item)
    if fresh is None or fresh.get("status") != "pending":
        return None
    n = int(fresh.get("renotify_count") or 0) + 1
    try:
        if not BRIDGE_WATCH.put(f"rn:{fresh['review_id']}:{n}", datetime.now(timezone.utc).isoformat(), skip_if_exists=True):
            return None
    except Exception as e:                                           # noqa: BLE001
        print(f"[sweep] reminder claim unavailable ({type(e).__name__}) -- NOT sending (fail-closed)", flush=True)
        return None
    fields = {"last_notified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "renotify_count": n}
    fresh.update(fields)
    try:
        REVIEW_QUEUE[fresh["review_id"]] = fresh
    except Exception as e:                                           # noqa: BLE001
        print(f"[sweep] could not stamp {fresh['review_id']} before sending ({e}) -- NOT sending (fail-closed)", flush=True)
        return None
    item.update(fields)
    return fresh


def _sweep_lock_acquire(token, ttl_s=300.0):
    """One re-notify sweep at a time. put(skip_if_exists) is the atomic acquire; a lock older than `ttl_s` (a sweep that died holding it) is
    stolen. FAIL-CLOSED: if the lock store cannot be used the sweep does not run -- a skipped sweep costs a minute, an overlapping one cost 4,264 pings."""
    import time as _t
    try:
        if BRIDGE_WATCH.put("sweep_lock", {"token": token, "ts": _t.time()}, skip_if_exists=True):
            return True
        cur = BRIDGE_WATCH.get("sweep_lock") or {}
        if _t.time() - float((cur or {}).get("ts") or 0) > ttl_s:
            BRIDGE_WATCH.pop("sweep_lock", None)
            return bool(BRIDGE_WATCH.put("sweep_lock", {"token": token, "ts": _t.time()}, skip_if_exists=True))
    except Exception as e:                                           # noqa: BLE001
        print(f"[sweep] lock unavailable ({type(e).__name__}) -- sweep skipped (fail-closed)", flush=True)
    return False


def _sweep_lock_release(token):
    try:
        cur = BRIDGE_WATCH.get("sweep_lock") or {}
        if (cur or {}).get("token") == token:
            BRIDGE_WATCH.pop("sweep_lock", None)
    except Exception:                                                # noqa: BLE001
        pass


def _mark_notified(item, sent_count, *, renotify=False, prestamped=False):
    """Record a notification WITHOUT clobbering anything written since the caller read the item.

    ⛔ LOST-UPDATE BUG, FOUND LIVE 2026-11-13: this used to write the caller's (stale) copy back whole. A re-notify sweep that
    had read a draft before the timeout sweep sent its holding message therefore OVERWROTE the stored item and erased
    `holding_notice_ts` -- and, for an auto-send, would have put a SENT draft back to `pending`. It now re-reads, changes only the
    notification fields, and mirrors them onto the caller's copy."""
    from datetime import datetime, timezone
    fresh = _fresh_item(item)
    if fresh is None:
        print(f"[review] {item.get('review_id')} no longer exists -- notification NOT recorded (not resurrecting it)", flush=True)
        return
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fields = {"notify_count": int(fresh.get("notify_count") or 0) + 1,
              "first_notified_at": fresh.get("first_notified_at") or stamp,    # decision latency counts from here
              "last_notify_recipients": sent_count}
    if not prestamped:                       # a pre-stamped reminder (_stamp_renotify_claim) already wrote these BEFORE sending
        fields["last_notified_at"] = stamp
        if renotify:
            fields["renotify_count"] = int(fresh.get("renotify_count") or 0) + 1
    fresh.update(fields)
    item.update(fields)
    try:
        REVIEW_QUEUE[item["review_id"]] = fresh
    except Exception as e:                                           # noqa: BLE001
        print(f"[review] could not record notification for {item['review_id']}: {e}")


def _participants_split():
    """(real, test) distinct senders in the transcript store. Reviewer notifications are not transcript rows, so they
    cannot inflate this. A sender is a TEST sender if TEST_SENDERS lists it (by hash, so older rows are classified
    too) or the row was stamped `test_sender` when written. Both numbers are reported: an exclusion that cannot be
    seen is R39's shrinking count."""
    hashes = _test_sender_parse()[0]
    try:
        real, test = set(), set()
        for k in TRANSCRIPTS.keys():
            try:
                row = TRANSCRIPTS[k]
            except Exception:                                        # noqa: BLE001
                continue
            if isinstance(row, dict) and row.get("kind") in ("question", "greeting"):
                h = row.get("sender_hash")
                if h:
                    (test if (row.get("test_sender") or h in hashes) else real).add(h)
        test |= {h for h in real if h in hashes}
        real -= test
        return len(real), len(test)
    except Exception:                                                # noqa: BLE001
        return None, None


def _participants_seen():
    """REAL participants only (the number the cohort SETTING is monitored against)."""
    return _participants_split()[0]


def _cohort_health():
    size = int(os.environ.get("COHORT_SIZE", "0") or 0)
    seen, test_seen = _participants_split()
    n_test_listed, n_test_rejected = len(_test_sender_parse()[0]), _test_sender_parse()[1]
    try:
        reviewers = len(_settings().roster)
    except Exception:                                                # noqa: BLE001
        reviewers = None
    cap = (_core().cohort_capacity(size, reviewers) if reviewers is not None
           else {"roster_reviewers": None, "within_review_capacity": None,
                 "capacity_note": "roster could not be read"})
    capacity = cap.get("review_capacity_participants")
    return {"declared_size": size, "participants_seen": seen,
            # TEST SENDERS (TEST_SENDERS in the secret): full review loop, not counted above or in any limit below.
            "test_senders": {"listed": n_test_listed, "rejected_entries": n_test_rejected, "seen": test_seen,
                             "excluded_from": "participants_seen, over_capacity, seen_exceeds_review_capacity",
                             "unit": "sender IDENTITIES, not people: one phone seen as both a number and a linked ID counts as 2",
                             # presence only, never the value: tells "the key never reached the app" from "it parsed to nothing"
                             "env_present": bool(os.environ.get("TEST_SENDERS", "").strip())},
            "over_capacity": (None if (seen is None or not size) else seen > size),
            # The ceiling can be higher than the roster can review; THIS is the monitor for the gap that
            # actually matters -- participants served vs participants one roster can review properly.
            "seen_exceeds_review_capacity": (None if (seen is None or capacity is None)
                                             else seen > capacity),
            **cap,
            "_note": "a MONITOR, not a gate — see the comment at the call site"}


def _disclosure_health():
    """Reported from the SAME parse the handler uses, plus how many participants have been told. A
    'sending' record older than 10 minutes is a crash between claim and send: it is counted, never
    auto-resent (never twice), so it is visible instead of silent."""
    try:
        enabled = _settings().disclosure_enabled
    except Exception:                                                # noqa: BLE001
        enabled = None
    try:
        import time as _t
        from datetime import datetime as _dt
        counts, stuck = {}, 0
        for k in DISCLOSURES.keys():
            rec = DISCLOSURES.get(k) or {}
            st = rec.get("state")
            counts[st] = counts.get(st, 0) + 1
            if st == "sending":
                try:
                    if _t.time() - _dt.fromisoformat(rec["ts"]).timestamp() > 600:
                        stuck += 1
                except Exception:                                    # noqa: BLE001
                    stuck += 1
        return {"enabled": enabled, "participants_told": counts.get("delivered", 0) + counts.get("pending_receipt", 0),
                "by_state": counts, "stuck_sending": stuck}
    except Exception as e:                                           # noqa: BLE001
        return {"enabled": enabled, "ok": False, "error": f"{type(e).__name__}"}


def _roster_health():
    try:
        settings = _settings()
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
    core = _core()
    key = settings.review_signing_key
    return {
        "ok": True,
        "reviewers": len(settings.roster),
        # Handles, not numbers. Lets a reviewer confirm their own link belongs to them
        # without publishing anyone's phone number.
        "reviewer_ids": [core.reviewer_id(key, n) for n, _name in settings.roster] if key
                        else [],
        "names": [name for _n, name in settings.roster],
        "signing_key_set": bool(key),
        "claim_ttl_s": settings.claim_ttl_s,
        "renotify_after_s": settings.renotify_after_s,
        "review_urls_set": _review_urls_set(),
        # ⛔ THE ONE LINE THAT SAYS WHETHER REVIEW CAN HAPPEN AT ALL. Any of these three
        # missing means no links are issued, which means drafts HOLD — safe, and silent
        # unless something reports it.
        "can_issue_links": bool(settings.roster and key and _review_urls_set()),
    }


def _supervision_health():
    """{supervised, supervised_raw_env} — or supervised=None when it cannot be determined.

    Calls `_settings()` so the parse rule has ONE owner: a /health that re-parsed SUPERVISED
    itself could agree with itself while disagreeing with the handler, which is the dual-file
    divergence CLAUDE.md warns about arriving in the one endpoint built to detect it.
    """
    raw = os.environ.get("SUPERVISED", "")
    try:
        return {"supervised": _settings().supervised, "supervised_raw_env": raw}
    except Exception as e:                                           # noqa: BLE001
        return {"supervised": None, "supervised_raw_env": raw,
                "supervised_error": f"{type(e).__name__}: {e}"}


def _review_timeout_health():
    enabled, after_s = _autosend_cfg()
    return {"enabled": enabled, "after_s": after_s,
            "rule": ("after the window a MODEL-FREE engine answer (model_calls == 0, no guard, working and evidence present) "
                     "sends prefixed as an unchecked automated calculation; anything else stays in review and the participant "
                     "gets ONE holding message. A model-written word is never sent unreviewed."),
            "raw_flag": os.environ.get("AUTOSEND_ENGINE"), "raw_after_s": os.environ.get("AUTOSEND_AFTER_S")}


def _latency_section(items):
    """A failing latency computation degrades THIS field to an error, never the whole /health."""
    try:
        return _core().latency_summary(items, test_hashes=_test_sender_parse()[0])
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "error": f"{type(e).__name__}"}


def _review_queue_health():
    """Queue depth for /health. A supervised pilot's one operational risk is a queue nobody
    is clearing, and a pending count that nothing reports is a queue nobody is watching."""
    try:
        items = _queue_items()
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
    pending = [i for i in items if i.get("status") == "pending"]
    oldest = min((i.get("ts_held") or "" for i in pending), default=None)
    return {"ok": True, "total": len(items), "pending": len(pending),
            "oldest_pending_ts": oldest,
            # Drafts waiting for a human that carry NOTHING to check them against. Should be 0; a non-zero
            # value is the evidence pipeline failing again, visible without opening a single card.
            "pending_without_evidence": sum(1 for i in pending if _core().evidence_is_loud(i)),
            # The review timeout's footprint (2026-11-13): answers that went out with no person having read them, and
            # participants who got a holding message instead of an answer.
            "auto_sent": sum(1 for i in items if i.get("status") == "auto_sent"),
            "holding_notices_sent": sum(1 for i in items if i.get("holding_notice_ts")),
            "latency_24h": _latency_section(items)}


@app.function(image=image, secrets=SECRETS)
@modal.fastapi_endpoint(method="GET")
def review(token: str = None):
    """The queue, as a phone-sized page. Disabled entirely when ADMIN_TOKEN is unset."""
    from fastapi.responses import HTMLResponse, JSONResponse
    if not _admin_ok(token):
        return JSONResponse({"status": "not found"}, status_code=404)
    core = _core()
    items = _queue_items()
    pending = [i for i in items if i.get("status") == "pending"]
    summary = core.review_summary(items, test_hashes=_test_sender_parse()[0])
    cards = []
    for it in pending:
        rid = _esc(it["review_id"])
        facts_html = "".join(
            "<li>" + _esc(f)[:400] + "</li>" for f in (it.get("facts") or []))
        working = it.get("engine_working")
        work_html = (
            "<div class=w><b>Engine working</b><br>" + _esc(working) + "</div>" if working
            else "<div class=w><i>no deterministic working &mdash; this answer came from "
                 "the model and the index alone, so it carries no arithmetic to check "
                 "against</i></div>")
        flags = ""
        if it.get("fallback"):
            flags += " &middot; <b>FALLBACK</b>"
        if it.get("error_class"):
            flags += " &middot; <b>" + _esc(it.get("error_class")) + "</b>"
        cards.append(
            "<div class=c>"
            "<div class=m>..." + _esc(it.get("sender_tail")) + " &middot; "
            + _esc(it.get("ts_held")) + " &middot; "
            + _esc(it.get("model_latency_ms")) + "ms" + flags + "</div>"
            + _autosend_banner(it)
            + _evidence_banner(it)                 # FIRST: before the question and before the draft
            + _duplicate_banner(it, items)
            + "<div class=q>" + _esc(it.get("question")) + "</div>"
            + '<textarea id="t-' + rid + '" rows=9>' + _esc(it.get("draft")) + "</textarea>"
            + _disclosure_banner(it)
            + _path_html(it)
            + work_html
            + ("<div class=f><b>Facts served</b><ul>" + facts_html + "</ul></div>"
               if facts_html else "")
            + ("<div class=o>claimed by " + _esc(it.get("claimed_by") and "a reviewer")
               + " until " + _esc(it.get("claim_expires_at")) + "</div>"
               if it.get("claimed_by") else "<div class=o>unclaimed</div>")
            + "<div class=o>notified " + str(it.get("notify_count") or 0) + "x</div>"
            "</div>")
    auto_items = [i for i in items if i.get("status") == "auto_sent"][-30:]
    auto_html = ("" if not auto_items else
                 "<h1>AUTO-SENT without a person reading them (" + str(len(auto_items)) + ")</h1>" + "".join(
                     "<div class=c>" + _autosend_banner(i) + "<div class=m>..." + _esc(i.get("sender_tail")) + " &middot; "
                     + _esc(i.get("auto_sent_ts")) + " &middot; send " + _esc(i.get("send_state")) + "</div>"
                     "<div class=q>" + _esc(i.get("question")) + "</div>"
                     "<div class=w>" + _esc(i.get("auto_sent_text") or i.get("draft")) + "</div>"
                     "<div class=w><b>Engine working</b><br>" + _esc(i.get("engine_working")) + "</div></div>"
                     for i in reversed(auto_items)))
    body = ("".join(cards) or "<p class=z>Queue empty.</p>") + auto_html
    head = (
        "<!doctype html><meta name=viewport "
        'content="width=device-width,initial-scale=1">'
        "<title>Chike review (" + str(len(pending)) + ")</title><style>"
        "body{font:16px/1.45 system-ui,sans-serif;margin:0;padding:10px;background:#111;"
        "color:#eee}"
        "h1{font-size:17px;margin:4px 0 8px}"
        ".c{background:#1c1c1e;border-radius:12px;padding:12px;margin:0 0 14px}"
        ".m{font-size:12px;color:#9a9a9f;margin-bottom:6px}"
        ".q{font-weight:600;margin-bottom:8px}"
        "textarea,input{width:100%;box-sizing:border-box;font:15px/1.4 inherit;"
        "background:#2a2a2d;color:#eee;border:1px solid #3a3a3d;border-radius:8px;"
        "padding:8px;margin-bottom:8px}"
        ".w,.f{font-size:13px;color:#b9b9be;background:#17171a;border-radius:8px;"
        "padding:8px;margin-bottom:8px;white-space:pre-wrap}"
        ".f ul{margin:4px 0 0 16px;padding:0}"
        ".b{display:flex;gap:8px}"
        "button{flex:1;padding:14px 0;font-size:15px;font-weight:600;border:0;"
        "border-radius:10px;color:#fff}"
        ".s{background:#1f7a3a}.e{background:#8a5a00}.x{background:#7a1f1f}"
        ".o{font-size:13px;margin-top:8px;color:#9ad}.z{color:#9a9a9f}"
        ".t{font-size:12px;color:#9a9a9f;margin-bottom:12px}"
        "</style>")
    stats = ("<h1>Chike review &mdash; " + str(len(pending)) + " pending</h1>"
             "<div class=t>decided " + str(summary["decided"])
             + " &middot; edit/withhold rate " + str(summary["edit_or_withhold_rate"])
             + " &middot; median decision "
             + str(summary["median_decision_latency_s"]) + "s</div>")
    # ⛔ READ-ONLY. There are no action buttons here any more, and that is the design:
    # `apply_decision` refuses an unattributed decision, so an ADMIN_TOKEN holder acting
    # from this page would either be impossible or would have to be given a fake reviewer
    # identity — and a fake identity in the attribution column is worse than no column.
    # Decisions happen on /d, from a reviewer's own signed link. This page is the overview:
    # what is waiting, who holds what, how often it has been notified.
    script = ("<div class=t>Read-only. Decisions are taken from a reviewer's own link "
              "(/d), so every decision carries a reviewer.</div>")
    return HTMLResponse(head + stats + body + script)


def _d_page(r, v, t, via="query"):
    """One draft, opened from a WhatsApp link. GET is READ-ONLY by design.

    ⛔⛔ NOTHING ON THIS PAGE ACTS ON A GET, AND THE REASON IS WHATSAPP'S OWN LINK PREVIEW.
    WhatsApp fetches the URL to render a preview card the moment the notification is
    delivered. A GET that claimed, sent or withheld would therefore fire before any human
    saw it — and "approve by tapping a link" is exactly the design that invites it. The
    claim is a POST issued by this page's JavaScript on load, and the three actions are
    POSTs from buttons; a preview crawler executes neither.
    """
    from fastapi.responses import HTMLResponse, JSONResponse
    core = _core()
    settings = _settings()
    r_raw, v_raw, t_raw = r, v, t
    r = core.normalise_review_id(r)
    who = core.authenticate_reviewer(settings, r, v, t)
    if not who:
        # STILL a 404 with the same text whether the token is wrong or the id is unknown -- the page must not be an
        # oracle for which drafts exist. But it no longer says "not found": it says the LINK is bad, and that the
        # draft is not lost. The SHAPE of what arrived is logged (never the values) so the next failure explains itself.
        print("[review/d] 404 reason=auth_failed via=" + via + " " + json.dumps(
            _link_failure_shape(core, settings, r_raw, v_raw, t_raw)), flush=True)
        return HTMLResponse(_link_page("Kiungo hiki hakifanyi kazi", _INVALID_LINK_SW, _INVALID_LINK_EN),
                            status_code=404)
    _number, name = who
    try:
        it = REVIEW_QUEUE[r]
    except KeyError:
        # AUTHENTICATED, and the store genuinely does not hold this id: the only case that may say so.
        print(f"[review/d] 404 reason=authenticated_but_no_such_draft r_len={len(r or '')}", flush=True)
        return HTMLResponse(_link_page(
            "Rasimu haipatikani",
            "Kiungo ni sahihi, lakini rasimu hii haipo kwenye foleni (huenda ilishaondolewa baada ya uamuzi).",
            "The link is valid, but this draft is not in the queue (it may have been cleared after a decision)."),
            status_code=404)
    except Exception as e:                                           # noqa: BLE001
        # The store could not be READ. That is not "not found" and must not read like it.
        print(f"[review/d] 503 reason=store_error {type(e).__name__}", flush=True)
        return HTMLResponse(_link_page(
            "Tatizo la muda",
            "Kiungo ni sahihi, lakini foleni haikuweza kusomwa sasa hivi. Rasimu HAIJAPOTEA — jaribu tena baada ya "
            "sekunde chache.",
            "The link is valid, but the queue could not be read just now. The draft is NOT lost -- try again in a "
            "few seconds."), status_code=503)

    facts_html = "".join("<li>" + _esc(f)[:600] + "</li>" for f in (it.get("facts") or []))
    working = it.get("engine_working")
    work_html = ("<div class=w><b>Hesabu ya mfumo</b><br>" + _esc(working) + "</div>"
                 if working else
                 "<div class=w><i>Hakuna hesabu ya mfumo — jibu hili limetoka kwa modeli "
                 "na kumbukumbu pekee, hivyo hakuna hesabu ya kuthibitisha.</i></div>")
    uf_lines = _core().unsupported_figure_lines(it)
    if uf_lines:
        work_html = ("<div style='background:#4a3a10;border:2px solid #ffb84d;color:#ffe9c2;border-radius:8px;padding:10px;margin-bottom:8px;font-weight:700'>"
                     + "<br>".join(_esc(x) for x in uf_lines) + "</div>") + work_html
    decided = it.get("status") != "pending"
    banner = ""
    if decided:
        banner = ("<div class=dec><b>Imeshaamuliwa:</b> " + _esc(it.get("status"))
                  + " &middot; " + _esc(it.get("decided_by_name"))
                  + " &middot; " + _esc(it.get("decided_ts")) + "</div>")
    head = (
        "<!doctype html><meta name=viewport "
        'content="width=device-width,initial-scale=1">'
        "<title>Chike &mdash; rasimu</title><style>"
        "body{font:16px/1.45 system-ui,sans-serif;margin:0;padding:12px;background:#111;"
        "color:#eee}"
        ".m{font-size:12px;color:#9a9a9f;margin-bottom:6px}"
        ".q{font-weight:600;margin-bottom:10px}"
        "textarea,input{width:100%;box-sizing:border-box;font:15px/1.45 inherit;"
        "background:#2a2a2d;color:#eee;border:1px solid #3a3a3d;border-radius:8px;"
        "padding:9px;margin-bottom:10px}"
        ".w,.f{font-size:13px;color:#b9b9be;background:#17171a;border-radius:8px;"
        "padding:9px;margin-bottom:10px;white-space:pre-wrap}"
        ".f ul{margin:4px 0 0 16px;padding:0}"
        ".b{display:flex;gap:8px}"
        "button{flex:1;padding:16px 0;font-size:15px;font-weight:600;border:0;"
        "border-radius:10px;color:#fff}"
        "button:disabled{opacity:.45}"
        ".s{background:#1f7a3a}.e{background:#8a5a00}.x{background:#7a1f1f}"
        ".o{font-size:14px;margin-top:10px;color:#9ad;min-height:1.4em}"
        ".lock{font-size:13px;padding:9px;border-radius:8px;margin-bottom:10px;"
        "background:#2a2320;color:#e8c89a}"
        ".dec{font-size:13px;padding:9px;border-radius:8px;margin-bottom:10px;"
        "background:#20262a;color:#9ad}"
        "</style>")
    body = (
        "<div class=m>" + _esc(name) + " &middot; mteja ...“"
        + _esc(it.get("sender_tail")) + "” &middot; " + _esc(it.get("ts_held")) + "</div>"
        + banner
        + _autosend_banner(it)
        + _evidence_banner(it)                     # FIRST: before the question and before the draft
        + _duplicate_banner(it, _queue_items())
        + '<div class=lock id=lock>Inashikiliwa&hellip;</div>'
        "<div class=q>" + _esc(it.get("question")) + "</div>"
        + ('<div class=lock style="background:#3a1f1f;color:#f0b4b4"><b>MODELI IMESHINDWA'
           '</b> &mdash; hakuna rasimu ya jibu. Samahani iliyo chini ndiyo ingetumwa kama '
           'hakuna anayeandika jibu.</div>'
           '<div class=w><b>Samahani (kwa &ldquo;Tuma samahani&rdquo;)</b><br>'
           + _esc(it.get("draft")) + "</div>" if it.get("fallback") else "")
        + '<textarea id=t rows=10 placeholder="'
        + ("andika jibu lako hapa..." if it.get("fallback") else "")
        + '" ' + ("disabled" if decided else "") + ">"
        + ("" if it.get("fallback") else _esc(it.get("draft"))) + "</textarea>"
        + _disclosure_banner(it)
        + _path_html(it)
        + work_html
        + ("<div class=f><b>Vigezo vilivyotumika (" + str(len(it.get("facts") or []))
           + ")</b><ul>" + facts_html + "</ul></div>" if facts_html else "")
        + '<input id=reason placeholder="sababu (lazima kwa kuhariri au kuzuia)" '
        + ("disabled" if decided else "") + ">"
        "<div class=b>"
        + ('<button class=s id=bs onclick="act(\'send\')" disabled>Tuma samahani</button>'
           '<button class=e id=be onclick="act(\'edit\')" disabled>Tuma nilichoandika</button>'
           '<button class=e id=br onclick="act(\'retry\')" disabled>Jaribu tena</button>'
           '<button class=x id=bx onclick="act(\'withhold\')" disabled>Zuia</button>'
           if it.get("fallback") else
           '<button class=s id=bs onclick="act(\'send\')" disabled>Tuma</button>'
           '<button class=e id=be onclick="act(\'edit\')" disabled>Tuma iliyohaririwa</button>'
           '<button class=x id=bx onclick="act(\'withhold\')" disabled>Zuia</button>')
        +
        "</div><div class=o id=o></div>")
    script = (
        "<script>"
        "var CU=" + json.dumps(REVIEW_CLAIM_URL) + ",AU=" + json.dumps(REVIEW_ACT_URL) + ";"
        # The credentials come from the SERVER-RENDERED, already-authenticated link -- not from location.search, because
        # the link is now a path token and there is no query to read.
        "var B=" + json.dumps({"review_id": r, "v": v, "t": t}).replace("<", "\\u003c") + ";"
        "function en(on){['bs','be','bx','br'].forEach(function(i){"
        "var e=document.getElementById(i);if(e)e.disabled=!on;});}"
        # ⛔ THE CLAIM IS POSTED FROM JS ON LOAD. A link preview crawler never reaches here,
        # so WhatsApp's own prefetch cannot lock a draft to a reviewer who has not read it.
        "async function claim(){"
        "try{var r=await fetch(CU,{method:'POST',"
        "headers:{'Content-Type':'text/plain'},body:JSON.stringify(B)});"
        "var j=await r.json();var L=document.getElementById('lock');"
        "if(j.outcome==='decided'){L.textContent='Imeshaamuliwa.';en(false);}"
        "else if(j.ok){L.textContent='Umeishikilia hadi '+(j.claim_expires_at||'')"
        "+' — wewe tu unaweza kuamua.';en(true);}"
        "else{L.textContent='Inashikiliwa na '+(j.held_by||'mtu mwingine')"
        "+' hadi '+(j.claim_expires_at||'')+'. Hauwezi kuamua sasa.';en(false);}"
        "}catch(e){document.getElementById('lock').textContent='Imeshindikana: '+e;}}"
        "async function act(a){var o=document.getElementById('o');"
        "o.textContent='inatuma...';en(false);"
        "var b=Object.assign({},B,{action:a,"
        "edited:document.getElementById('t').value,"
        "reason:document.getElementById('reason').value});"
        "try{var r=await fetch(AU,{method:'POST',"
        "headers:{'Content-Type':'text/plain'},body:JSON.stringify(b)});"
        "var j=await r.json();"
        "if(j.ok){o.textContent=j.status.toUpperCase()+(j.send_state==='pending_receipt'?"
        "' — imetumwa, inasubiri uthibitisho wa kuwasilishwa (HAITATUMWA TENA)':"
        "(j.send_ok===false?"
        "' LAKINI KUTUMA KUMESHINDIKANA: '+(j.send_error||''):' — imekamilika'));}"
        "else{o.textContent='HITILAFU: '+(j.detail||r.status);en(true);}"
        "}catch(e){o.textContent='HITILAFU: '+e;en(true);}}"
        + ("" if decided else "claim();")
        + "</script>")
    return HTMLResponse(head + body + script)


@app.function(image=image, secrets=SECRETS)
@modal.asgi_app()
def d():
    """The reviewer's page, served at the SAME host as before so every pushed link keeps its origin.

      GET /<token>             the new link: ONE opaque path segment (see core.review_link_token)
      GET /?r=…&v=…&t=…        the OLD query form, still accepted so links already on a phone keep working

    `@modal.fastapi_endpoint` can serve only the root path, which is why this is an ASGI app. Both routes end in the
    SAME `_d_page` and the SAME authenticate_reviewer. NOTHING here acts on a GET (the claim is a JS POST)."""
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse
    web = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @web.get("/")
    def legacy(r: str = None, v: str = None, t: str = None):
        return _d_page(r, v, t, via="query")

    @web.get("/{token}")
    def by_token(token: str):
        core = _core()
        parsed = core.parse_review_link_token(token)
        if parsed is None:
            # Not a well-formed token: the SAME invalid-link page as a failed signature (no oracle), logged by shape
            # only. Short segments (favicon.ico, robots.txt) are crawler noise and are not logged as failures.
            if len(token or "") >= 20:
                import re as _re
                print("[review/d] 404 reason=malformed_token via=path " + json.dumps({
                    "token_len": len(token), "charset_ok": bool(_re.fullmatch(r"[0-9a-z2-7]+", token.lower())),
                    "has_non_token_char": bool(_re.search(r"[^0-9A-Za-z]", token))}), flush=True)
            return HTMLResponse(_link_page("Kiungo hiki hakifanyi kazi", _INVALID_LINK_SW, _INVALID_LINK_EN),
                                status_code=404)
        review_id, handle, sig = parsed
        return _d_page(review_id, handle, sig, via="path")

    return web


def _d_origin():
    from urllib.parse import urlsplit
    u = urlsplit(REVIEW_D_URL)
    return f"{u.scheme}://{u.netloc}" if u.scheme and u.netloc else ""


def _cors(payload, status=200):
    """JSON response the review page (a DIFFERENT Modal hostname) is allowed to read.

    THE PAGE POSTS `text/plain`, NOT `application/json`, so the request is a CORS "simple
    request" and no preflight is needed (a web endpoint is one method, and an OPTIONS handler
    per function would be extra surface). The origin allowed is exactly the /d host. Nothing
    here relies on the origin for authority: every call carries the reviewer's HMAC token.
    """
    from fastapi.responses import JSONResponse
    h = {"Access-Control-Allow-Origin": _d_origin()} if _d_origin() else {}
    return JSONResponse(payload, status_code=status, headers=h)


async def _read_json(request):
    """Body as a dict regardless of Content-Type (the page sends text/plain)."""
    try:
        v = json.loads((await request.body()) or b"{}")
        return v if isinstance(v, dict) else {}
    except Exception:                                                # noqa: BLE001
        return {}


@app.function(image=image, secrets=SECRETS, timeout=60)
@modal.fastapi_endpoint(method="POST")
async def review_claim(request: Request):
    """Lock one draft to the reviewer whose link this is.

    ⛔⛔ CLAIMING IS A **POST**, FIRED BY THE PAGE'S JAVASCRIPT ON LOAD — AND THAT IS NOT A
    STYLE CHOICE, IT IS THE DEFENCE AGAINST WHATSAPP ITSELF. WhatsApp fetches a link to
    render its preview card. A GET that claimed would therefore be triggered the instant the
    notification was DELIVERED, locking every draft to whichever reviewer's client previewed
    it first — someone who has not read a word of it — and the draft would then sit until the
    claim timed out. Crawlers do not execute JavaScript; a human opening the page does.

    This is the same hazard class as a side effect on import (R40): the action runs regardless
    of whether anyone asked for it, because something other than the user triggered the path.
    """
    item = await _read_json(request)
    core = _core()
    settings = _settings()
    rid = core.normalise_review_id(item.get("review_id"))
    who = core.authenticate_reviewer(settings, rid, item.get("v"), item.get("t"))
    if not who:
        return _cors({"ok": False, "detail": "not found"}, 404)
    number, name = who
    try:
        existing = REVIEW_QUEUE[rid]
    except Exception:                                                # noqa: BLE001
        return _cors({"ok": False, "detail": "unknown draft"}, 404)
    # Release first, so a stale claim does not block a reviewer who is here now.
    existing, released = core.release_expired_claim(existing)
    updated, outcome = core.claim(existing, number, ttl_s=settings.claim_ttl_s)
    if outcome in ("claimed", "already_yours") or released:
        try:
            REVIEW_QUEUE[rid] = updated
        except Exception as e:                                       # noqa: BLE001
            return _cors({"ok": False, "detail": f"store failed: {e}"}, 500)
    holder_name = None
    if outcome == "held_by_other":
        holder = updated.get("claimed_by")
        holder_name = next((n for num, n in settings.roster if num == holder), "mtu mwingine")
    print(f"[review] CLAIM {outcome} {rid} by ...{core.number_tail(number)} ({name})"
          f"{' (released a stale claim)' if released else ''}", flush=True)
    return _cors({"ok": outcome in ("claimed", "already_yours"), "outcome": outcome,
                  "reviewer": name, "held_by": holder_name,
                  "claim_expires_at": updated.get("claim_expires_at"),
                  "status": updated.get("status")})


def _slot_after_review_send(updated, existing, sent_text):
    """A reviewer's send DELIVERED a clarification: if a pending (undelivered) slot belongs to THIS draft, start its 30-minute clock now; if the reviewer edited the text into something that no longer asks the
    same thing, drop the slot. Never raises (a lost slot costs the participant one re-ask, never a decision)."""
    try:
        import time as _t
        sh = updated.get("sender_hash")
        slot = CLARIFY_SLOTS.get(sh) if sh else None
        if slot is None or not _core().slot_undelivered(slot):
            return
        if str(slot.get("question") or "") != str(existing.get("question") or "").strip()[:1500]:
            return                                                       # a slot from a different, later question: not this draft's
        new = _core().deliver_slot(slot, sent_text, _t.time())
        if new is None:
            CLARIFY_SLOTS.pop(sh, None)
        else:
            CLARIFY_SLOTS.put(sh, new)
    except Exception as e:                                               # noqa: BLE001
        print(f"[slot] delivery stamp failed ({type(e).__name__})")


async def _claim_reply_slot(rid):
    """THE REPLY SIDE OF THE ACK/REPLY ARBITER (founder, 2026-12-04). Called BEFORE an answer is sent for a held draft. Claims "reply" (put-if-absent): if it wins, a pending ack can never be sent. If an ack already
    holds the slot, wait (bounded, 10 s) for it to finish so the ack is delivered BEFORE the answer, never after. Never raises and never blocks the answer for longer than the bound. Returns the outcome."""
    import asyncio as _a
    import time as _tm
    try:
        if ACK_RACE.put(rid, "reply", skip_if_exists=True):
            return "reply_first"
        if ACK_RACE.get(rid) != "ack":
            return "reply_already"                                   # a later send of the same answer (a retry): nothing to wait for
        t0 = _tm.monotonic()
        while _tm.monotonic() - t0 < 10:
            if ACK_RACE.get(rid) == "ack_done":
                return "ack_first_done"
            await _a.sleep(0.25)
        return "ack_first_timeout"
    except Exception:                                                # noqa: BLE001
        return "arbiter_error"


async def _decide_and_send(rid, existing, number, name, action, edited, reason, via="page"):
    """THE ONE PLACE A DECISION IS STORED, SENT AND RECORDED (shared by the review page and a WhatsApp reply, 2026-11-28). Returns (payload, http status). Everything that makes a decision safe lives
    in core.apply_decision (claim held by THIS reviewer, reason for a departure, the draft kept verbatim) and in the order below (store the decision BEFORE sending); a reply-to-approve gets all of it
    by calling this, not by re-implementing it."""
    core = _core()
    existing, _released = core.release_expired_claim(existing)
    try:
        updated, to_send = core.apply_decision(
            existing, action, reviewer=number, reviewer_name=name,
            edited=edited, reason=reason)
    except ValueError as e:
        return {"ok": False, "detail": str(e)}, 409

    updated["decided_via"] = via                                     # "page" or "whatsapp_reply": attribution of HOW it was decided, beside WHO
    # ⚠️ STORE THE DECISION BEFORE SENDING. A stored decision with send_ok=false is
    # recoverable; a successful send with no stored decision is a message the user has and
    # the record does not — and the same answer can then be sent twice, which this app's own
    # `retries=0` comment already names as worse than one missing answer.
    send_ok, send_error = None, None
    try:
        REVIEW_QUEUE[rid] = updated
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "detail": f"store failed: {e}"}, 500
    if updated.get("status") == "retried":
        # RETRY sends NOTHING to the participant: it re-asks the model and holds the NEW draft
        # for review like any other (answer_and_send with retry_of: no new acks). If the job
        # cannot be started the decision is put back, so the question is never left decided
        # and unanswered.
        try:
            answer_and_send.spawn(existing["sender"], existing.get("question") or "", rid, arrived_at=existing.get("question_arrived_at"))
        except Exception as e:                                       # noqa: BLE001
            try:
                REVIEW_QUEUE[rid] = existing
            except Exception:                                        # noqa: BLE001
                pass
            return {"ok": False,
                    "detail": f"retry could not be started ({type(e).__name__}); "
                              f"the draft is still pending"}, 500
        print(f"[review] RETRY of {rid} started by {name}", flush=True)
    if to_send:
        import time as _t
        from datetime import datetime as _dt, timezone as _tz
        if _cancelled_now(rid):                                      # ACHA arrived after the decision was stored: never send (founder, 2026-12-06)
            return {"ok": False, "detail": "the sender opted out (ACHA): nothing was sent"}, 409
        updated["ack_race"] = await _claim_reply_slot(rid)           # the ack can never follow this answer (see _claim_reply_slot)
        _t0 = _t.monotonic()
        send_ok, send_error = await _send_once(existing["sender"], to_send)
        if send_ok:
            _slot_after_review_send(updated, existing, to_send)           # the clarification-memory clock starts HERE (founder, 2026-12-01)
        updated["send_ok"], updated["send_error"] = send_ok, send_error
        updated["send_state"] = core.send_state(send_ok, send_error)
        if (not send_ok) and core.send_failure_retryable(send_error):
            # OUTBOX (founder, 2026-12-02): a transient failure (send ceiling, bridge down) must not lose a reviewed answer. Queue it under the review id (the idempotency key), bounded attempts, same ceilings.
            if _outbox_put(core.outbox_entry(rid, "review", existing["sender"], to_send, _t.time(), send_error, review_id=rid, sender_hash=updated.get("sender_hash"),
                                             notify=number)):
                updated["send_queued"] = True
        # THE DELIVERY STAMP (founder, 2026-11-28): when the send call RETURNED (on WhatsApp's delivery receipt when send_state is "delivered") and how long it took, so decision -> delivered is measurable per row.
        updated["send_returned_ts"] = _dt.now(_tz.utc).isoformat(timespec="seconds")
        updated["send_ms"] = int((_t.monotonic() - _t0) * 1000)
        updated["reply_address_kind"] = core.reply_address_kind(existing["sender"])
        try:
            REVIEW_QUEUE[rid] = updated
        except Exception as e:                                       # noqa: BLE001
            print(f"[review] send result recorded only in logs ({e})")

    # The decided item also lands in the TRANSCRIPT store, so the analysis corpus holds
    # draft / final / edit_reason as three separate fields without a manual export.
    _write_row({
        "ts": updated["decided_ts"], "build": updated.get("build"), "kind": "review",
        "sender_hash": updated["sender_hash"], "sender_tail": updated.get("sender_tail"),
        "sender_domain": core.sender_domain(existing["sender"]),
        "reply_address_kind": core.reply_address_kind(existing["sender"]),
        "send_state": updated.get("send_state"), "send_returned_ts": updated.get("send_returned_ts"), "send_ms": updated.get("send_ms"), "decided_via": via,
        "route": updated.get("route"), "question": updated.get("question"),
        "reply": updated.get("final"), "reply_chars": len(updated.get("final") or ""),
        "model_latency_ms": updated.get("model_latency_ms"), "total_latency_ms": None,
        "fallback": updated.get("fallback"), "error_class": updated.get("error_class"),
        "error_detail": None, "cold_start_suspected": False, "ack_sent": False,
        "acks_sent": 0, "send_ok": send_ok, "send_error": send_error,
        "supervision": updated["status"],
        "draft": updated["draft"], "final": updated.get("final"),
        "edit_reason": updated.get("edit_reason"),
        "decision_latency_s": updated.get("decision_latency_s"),
        # ⛔ WHO decided, in the analysis corpus too — not only in the queue, which gets
        # purged. Per-reviewer corrections are the signal that shows one reviewer approving
        # what another would have caught, and it cannot be recovered later.
        "decided_by_name": updated.get("decided_by_name"),
        "test_sender": bool(updated.get("test_sender")),
        "claim_count": updated.get("claim_count"),
        "release_count": updated.get("release_count"),
        "notify_count": updated.get("notify_count"),
    })
    print(f"[review] {updated['status'].upper()} {rid} by {name} "
          f"latency={updated.get('decision_latency_s')}s "
          f"reason={updated.get('edit_reason')!r}", flush=True)
    return {"ok": True, "status": updated["status"], "by": name, "send_ok": send_ok, "queued": bool(updated.get("send_queued")),
            "send_error": send_error, "send_state": updated.get("send_state")}, 200


@app.function(image=image, secrets=SECRETS, timeout=120)
@modal.fastapi_endpoint(method="POST")
async def review_act(request: Request):
    """Take one decision. The rules live in handler_core.apply_decision — pure, and tested
    without Modal — so this function only does I/O.

    ⛔ AUTHENTICATED BY THE REVIEWER'S OWN LINK TOKEN, NOT BY ADMIN_TOKEN. There is no longer
    any way to decide without being a named reviewer on the roster: `apply_decision` refuses
    an unattributed decision outright, because a roster whose weakest reviewer is invisible
    is not an auditable roster. The admin page is read-only for the same reason.

    ⛔ THE REASON AND THE CLAIM ARE BOTH ENFORCED IN apply_decision, NOT HERE. A check in the
    HTTP layer is bypassed by the first curl and leaves the pure function usable without it
    by the next caller — and the next caller is a sweeper or a backfill script."""
    item = await _read_json(request)
    core = _core()
    settings = _settings()
    rid = core.normalise_review_id(item.get("review_id"))
    who = core.authenticate_reviewer(settings, rid, item.get("v"), item.get("t"))
    if not who:
        return _cors({"ok": False, "detail": "not found"}, 404)
    number, name = who
    try:
        existing = REVIEW_QUEUE[rid]
    except Exception:                                                # noqa: BLE001
        return _cors({"ok": False, "detail": f"unknown review_id {rid!r}"}, 404)
    body, code = await _decide_and_send(rid, existing, number, name, item.get("action"), item.get("edited"), item.get("reason"), "page")
    return _cors(body, code)


@app.function(image=image, secrets=SECRETS, timeout=120, retries=0)
async def review_reply_and_act(sender: str, text: str, quoted_id: str = None, sender_lid: str = None):
    """A roster reviewer's WhatsApp reply to a card (founder amendment, 2026-11-28). Spawned by the webhook, which has already decided this message is a review interaction (core.classify_reviewer_reply).

    The verdict is PURE (core.reply_approve_verdict: eight distinct refusals, each with a one-line reason to the reviewer); an approval then claims for THIS reviewer and goes through the same
    _decide_and_send as the page. LOGS CARRY THE VERDICT CODE ONLY, never the text or the draft. A stranger gets nothing. A failure to tell the reviewer never undoes or repeats a decision."""
    core = _core()
    settings = _settings()
    try:
        push = REVIEW_PUSHES.get(quoted_id) if quoted_id else None
    except Exception:                                                # noqa: BLE001
        push = None
    item = None
    if isinstance(push, dict) and push.get("review_id"):
        try:
            item = REVIEW_QUEUE[push["review_id"]]
        except Exception:                                            # noqa: BLE001
            item = None
    verdict = core.reply_approve_verdict(roster=settings.roster, sender=sender, text=text, quoted_id=quoted_id, push=push, item=item)
    print(f"[review/reply] {verdict['code']}", flush=True)

    async def tell(number, line):
        try:
            await _send_once(number, line)
        except Exception as e:                                       # noqa: BLE001
            print(f"[review/reply] could not tell the reviewer ({type(e).__name__})", flush=True)

    if verdict["action"] != "approve":
        if verdict.get("reply") and verdict.get("reviewer"):
            await tell(verdict["reviewer"], verdict["reply"])
        return {"approved": False, "code": verdict["code"]}
    number, name, rid = verdict["reviewer"], verdict["name"], item["review_id"]
    try:
        fresh = REVIEW_QUEUE[rid]
    except Exception:                                                # noqa: BLE001
        await tell(number, core.REPLY_REASONS["card_gone"])
        return {"approved": False, "code": "card_gone"}
    fresh, _released = core.release_expired_claim(fresh)
    claimed, outcome = core.claim(fresh, number, ttl_s=settings.claim_ttl_s)
    if outcome not in ("claimed", "already_yours"):
        code = "decided" if outcome == "decided" else "held_by_other"
        holder = next((n for num, n in settings.roster if num == claimed.get("claimed_by")), "mtu mwingine")
        await tell(number, core.REPLY_REASONS[code].format(status=claimed.get("status"), by=claimed.get("decided_by_name") or "?", holder=holder))
        return {"approved": False, "code": code}
    try:
        REVIEW_QUEUE[rid] = claimed
    except Exception as e:                                           # noqa: BLE001
        print(f"[review/reply] claim not stored ({type(e).__name__}) -- NOT approving", flush=True)
        await tell(number, core.REPLY_REASONS["send_failed"])
        return {"approved": False, "code": "claim_store_failed"}
    body, status = await _decide_and_send(rid, claimed, number, name, "send", None, None, "whatsapp_reply")
    if body.get("ok") and (body.get("send_ok") or core.is_pending_receipt(body.get("send_error"))):
        await tell(number, core.REPLY_APPROVED_TEXT)
        return {"approved": True, "code": "approve"}
    if body.get("ok") and body.get("queued"):
        await tell(number, core.REPLY_REASONS["send_queued"])
        return {"approved": True, "code": "send_queued"}
    await tell(number, core.REPLY_REASONS["send_failed"] if body.get("ok") else core.REPLY_REASONS["decided"].format(status="?", by="?"))
    return {"approved": bool(body.get("ok")), "code": "send_failed" if body.get("ok") else "decide_refused"}


@app.function(image=image, secrets=SECRETS)
@modal.fastapi_endpoint(method="GET")
def review_queue(token: str = None, include_sender: bool = False):
    """The queue as JSON, for analysis. `sender` is withheld unless explicitly requested, so
    the default export carries no reachable identifier — matching the transcript store."""
    if not _admin_ok(token):
        return {"status": "not found"}
    core = _core()
    key = _settings().review_signing_key
    items = _queue_items()
    # Reviewer numbers become HANDLES here whatever `include_sender` says: include_sender is about the
    # PARTICIPANT, and nothing about analysis needs a reviewer's phone number.
    shown = core.public_review_items(items, key)
    if include_sender:
        by_id = {i.get("review_id"): i.get("sender") for i in items}
        for j in shown:
            j["sender"] = by_id.get(j.get("review_id"))
    return {"count": len(shown), "summary": core.review_summary(items, key, _test_sender_parse()[0]), "items": shown}


# ⛔⛔ THE SWEEPER, AND THE ONE PROPERTY THAT MATTERS ABOUT IT: IT HAS NO SEND PATH.
#
# Grep this function for `_send_once` on a participant. It appears exactly nowhere — it can
# only RELEASE an expired claim and RE-NOTIFY the roster. No elapsed time, no queue depth and
# no number of reviewers causes a reply to reach a participant unread, and that is not a
# policy written in a comment: there is no line of code here that could do it.
#
# This is the line R7's condition rests on. A "send after N minutes if nobody objects"
# fallback is the single change that would void the founder's reading, and it is exactly the
# change that looks reasonable at 2am when a queue has backed up — so it is ruled out
# structurally rather than left to judgement.
# Rewrites a transcript row whose send was pending when it was written, once WhatsApp's late
# delivery receipt has landed. Touches only `send_*` / receipt fields of rows this app wrote, and
# has no send path: it reads the bridge ledger and writes the record.
# THE DAILY MODEL CANARY -- see handler_core.CANARY_*. It does NOT take a scheduled-function slot (the workspace limit is 5 and tests/test_review_timeout.py holds this app to 4): the existing 5-minute
# `reconcile_receipts` tick checks the daily window and `.spawn()`s this UNSCHEDULED function, which has its own 30-minute timeout (a GPU scarcity start has taken ~20 minutes). `.spawn()` and not a detached coroutine:
# Modal tracks a spawned call to completion (R16b). The once-a-day decision is `put(skip_if_exists=True)` on a per-date key (R43: never a read-then-write).
# STRUCTURAL LIMITS, asserted by AST in tests/test_model_canary.py: no WhatsApp send, no queue / transcript / review access, one model call, one ping.
def _archive_lock_acquire(token, ttl_s=1800.0):
    """One archiver (or deletion) at a time: the Volume has exactly one writer. put(skip_if_exists) is the atomic acquire; a lock older than ttl is stolen.
    FAIL-CLOSED: a lock store that cannot be used means nothing writes the Volume."""
    import time as _t
    try:
        if ARCHIVE_STATE.put("lock", {"token": token, "ts": _t.time()}, skip_if_exists=True):
            return True
        cur = ARCHIVE_STATE.get("lock") or {}
        if _t.time() - float((cur or {}).get("ts") or 0) > ttl_s:
            ARCHIVE_STATE.pop("lock", None)
            return bool(ARCHIVE_STATE.put("lock", {"token": token, "ts": _t.time()}, skip_if_exists=True))
    except Exception as e:                                           # noqa: BLE001
        print(f"[archive] lock unavailable ({type(e).__name__}) -- nothing written (fail-closed)", flush=True)
    return False


def _archive_lock_release(token):
    try:
        cur = ARCHIVE_STATE.get("lock") or {}
        if (cur or {}).get("token") == token:
            ARCHIVE_STATE.pop("lock", None)
    except Exception:                                                # noqa: BLE001
        pass


def _archive_store():
    return _core().ArchiveStore("/archive", commit=ARCHIVE_VOL.commit, reload=ARCHIVE_VOL.reload)


def _scan_dict(d):
    out = {}
    for k in list(d.keys()):
        try:
            out[k] = d[k]
        except Exception:                                            # noqa: BLE001
            continue
    return out


def _touch_dict(d):
    n = 0
    for k in list(d.keys()):
        try:
            d.get(k)
            n += 1
        except Exception:                                            # noqa: BLE001
            continue
    return n


def _touch_auth_keys():
    """Read every key of the bridge's auth Dict: a read resets the 7-day inactivity clock (Modal Dict docs). Returns the number touched."""
    n = 0
    for k in list(BRIDGE_AUTH.keys()):
        try:
            BRIDGE_AUTH.get(k)
            n += 1
        except Exception:                                            # noqa: BLE001
            continue
    return n


def _archive_pass(store=None):
    """ONE archive pass (the caller holds the lock). Reading every review item and transcript row also keeps them alive."""
    from datetime import datetime, timezone
    core = _core()
    settings = _settings()
    summary = core.archive_run(
        review_items=_scan_dict(REVIEW_QUEUE), transcripts=_scan_dict(TRANSCRIPTS), store=store or _archive_store(),
        signing_key=settings.review_signing_key, now=datetime.now(timezone.utc), hot_days=core.ARCHIVE_HOT_DAYS_DEFAULT,
        remove_review=lambda rid: REVIEW_QUEUE.pop(rid, None), test_hashes=_test_sender_parse()[0])
    summary["auth_keys_touched"] = _touch_auth_keys()
    summary["alias_keys_touched"] = _touch_dict(IDENTITY_ALIASES)
    try:    # BRIDGE-LEDGER-PRUNE-1: rows older than 24 h (never a row still awaited by the receipt reconciler, never one with an unreadable timestamp)
        import time as _t
        summary.update(core.prune_bridge_ledger(BRIDGE_LEDGER, LEDGER_INDEX, _t.time(), protect=set(PENDING_ROWS.keys())))
    except Exception as e:                                           # noqa: BLE001
        summary["ledger_prune_error"] = type(e).__name__               # visible in /health's last_summary; never fails the archive
    try:    # card-push records older than 14 days (reply-to-approve map)
        import time as _t3
        summary.update(core.prune_review_pushes(REVIEW_PUSHES, _t3.time()))
    except Exception as e:                                           # noqa: BLE001
        summary["pushes_prune_error"] = type(e).__name__
    return summary


@app.function(image=image, secrets=SECRETS, timeout=1800, volumes={"/archive": ARCHIVE_VOL})
def run_archive():
    """THE SINGLE VOLUME WRITER, daily, spawned from the reconcile tick. No WhatsApp send. Ping the dead-man check on success, /fail on error."""
    import time as _t
    import uuid
    token = uuid.uuid4().hex
    if not _archive_lock_acquire(token):
        print("[archive] another archiver (or a deletion) holds the lock -- skipped", flush=True)
        return {"skipped": "locked"}
    try:
        retries = _process_futa_retries(_archive_store())
        summary = _archive_pass()
        summary["futa_retries_done"] = retries
        ARCHIVE_STATE["last"] = {"ts": _t.time(), "ok": True, "summary": summary}
        ok, err = _ping_healthcheck("ok", f"archive ok: {summary}"[:900], url_env="HEALTHCHECK_ARCHIVE_URL", user_agent="chike-archive")
        print(f"[archive] done {summary}; dead-man ping {'ok' if ok else err}", flush=True)
        return summary
    except Exception as e:                                           # noqa: BLE001
        ARCHIVE_STATE["last_error"] = {"ts": _t.time(), "error_class": type(e).__name__}
        _ping_healthcheck("fail", f"archive FAILED: {type(e).__name__}", url_env="HEALTHCHECK_ARCHIVE_URL", user_agent="chike-archive")
        print(f"[archive] FAILED {type(e).__name__}: {e}", flush=True)
        raise
    finally:
        _archive_lock_release(token)


def _futa_stores():
    """Every hot store that can hold a participant's records, by the names handler_core.futa_purge expects."""
    return {"transcripts": TRANSCRIPTS, "review": REVIEW_QUEUE, "pending_rows": PENDING_ROWS, "disclosures": DISCLOSURES, "daily": DAILY_LIMIT,
            "inflight": INFLIGHT, "autosend": AUTOSEND, "bridge_ledger": BRIDGE_LEDGER, "futa_pending": FUTA_PENDING, "aliases": IDENTITY_ALIASES, "ledger_index": LEDGER_INDEX,
            "clarify_slots": CLARIFY_SLOTS, "outbox": OUTBOX, "ack_sessions": ACK_SESSIONS, "core_sessions": CORE_SESSIONS}


def _record_alias(sender, sender_lid):
    """When an inbound carries both the phone and a linked-ID, remember the pair (hashes only). Never raises; a lost pair only narrows what a deletion can follow."""
    if not sender_lid:
        return False
    try:
        core = _core()
        salt = _settings().sender_salt
        ph, lh = core.sender_ids(sender, salt)[0], core.sender_ids(sender_lid, salt)[0]
        if ph == lh:
            return False
        IDENTITY_ALIASES.put(core.alias_pair_key(ph, lh), "1", skip_if_exists=True)
        return True
    except Exception:                                                # noqa: BLE001
        return False


def _futa_hashes(sender, sender_lid, settings):
    """Every sender hash this person may be stored under: the request's own (first: it is the FUTA_PENDING key), every string FORM of the number
    (255..., +255..., 0..., with and without @s.whatsapp.net / @c.us), the request's linked-ID, and every linked-ID recorded for any of them."""
    core = _core()
    salt = settings.sender_salt
    hs = [core.sender_ids(sender, salt)[0]]
    extra = [core.sender_ids(f, salt)[0] for f in core.futa_identity_forms(sender)]
    if sender_lid:
        extra.append(core.sender_ids(sender_lid, salt)[0])
    for h in extra:
        if h not in hs:
            hs.append(h)
    try:
        for h in sorted(core.alias_hashes(list(IDENTITY_ALIASES.keys()), hs)):
            hs.append(h)
    except Exception:                                                # noqa: BLE001
        pass
    return hs


def _futa_ledger_hashes(sender, sender_lid, settings):
    """The owner hash(es) the ledger index is keyed by: of the CANONICAL digits, so 255.../+255.../0.../device-suffixed forms are ONE hash (plus the linked-ID's)."""
    core = _core()
    hs = [core.ledger_owner_hash(sender, settings.sender_salt)]
    if sender_lid:
        h = core.ledger_owner_hash(sender_lid, settings.sender_salt)
        if h not in hs:
            hs.append(h)
    return hs


def _futa_is_pending(sender):
    import time as _t
    try:
        core = _core()
        return core.futa_pending_live(FUTA_PENDING.get(_sender_key(sender, _settings())), _t.time())
    except Exception:                                                # noqa: BLE001
        return False                                                 # unreadable: the word is treated as an ordinary message, nothing is deleted


async def _futa_volume_delete(hashes):
    """The archive half of a deletion. The Volume has ONE writer, so this never writes it from here: it asks the archiver function to."""
    return await archive_delete_senders.remote.aio(list(hashes))


@app.function(image=image, secrets=SECRETS, timeout=600, volumes={"/archive": ARCHIVE_VOL})
def archive_delete_senders(sender_hashes):
    """Delete these senders' files from the archive Volume and leave tombstones. Takes the SAME lock as the daily archiver (waits up to 2 minutes), so the
    Volume still has exactly one writer. Returns {ok, removed_dirs}."""
    import time as _t
    import uuid
    from datetime import datetime, timezone
    core = _core()
    token = uuid.uuid4().hex
    deadline = _t.time() + 120
    while not _archive_lock_acquire(token):
        if _t.time() > deadline:
            return {"ok": False, "error": "archiver busy"}
        _t.sleep(3)
    try:
        store = _archive_store()
        now = datetime.now(timezone.utc)
        res = [core.delete_sender_archive(store, h, now) for h in sender_hashes]
        return {"ok": all(r["verified_gone"] for r in res), "removed_dirs": sum(r["removed_dirs"] for r in res)}
    except Exception as e:                                           # noqa: BLE001
        print(f"[futa] archive deletion failed ({type(e).__name__})", flush=True)
        return {"ok": False, "error": type(e).__name__}
    finally:
        _archive_lock_release(token)


def _process_futa_retries(store):
    """A deletion whose archive half failed is queued as `futa_retry:<hash>`; the daily archiver finishes it (it already holds the lock)."""
    from datetime import datetime, timezone
    core = _core()
    done = 0
    for k in list(ARCHIVE_STATE.keys()):
        if not str(k).startswith("futa_retry:"):
            continue
        try:
            r = core.delete_sender_archive(store, str(k).split(":", 1)[1], datetime.now(timezone.utc))
        except ValueError:
            ARCHIVE_STATE.pop(k, None)
            continue
        if r["verified_gone"]:
            ARCHIVE_STATE.pop(k, None)
            done += 1
    return done


@app.function(image=image, secrets=SECRETS, timeout=120)
async def futa_request(sender: str, sender_lid: str = None):
    """Step 1 of deletion on request: ask for confirmation. NOTHING is deleted here, and no transcript row is written."""
    import time as _t
    core = _core()
    settings = _settings()
    FUTA_PENDING[_sender_key(sender, settings)] = {"ts": _t.time()}
    await core.send_with_retry(_send_once, sender, core.FUTA_PROMPT_TEXT, settings)
    return {"status": "asked"}


@app.function(image=image, secrets=SECRETS, timeout=300, retries=0)
async def opt_out_request(sender: str, sender_lid: str = None):
    """ACHA / STOP: record the sender on the invite blocklist (hash + timestamp), confirm in one fixed message that offers FUTA. No model, no review, no transcript row. Idempotent. The log says
    a count only, never a hash or a number."""
    import time as _t
    core = _core()
    settings = _settings()
    for h in {_sender_key(sender, settings), *(([core.sender_ids(sender_lid, settings.sender_salt)[0]]) if sender_lid else [])}:
        INVITE_BLOCKLIST.put(h, {"opt_out": True, "date": _t.strftime("%Y-%m-%d", _t.gmtime())}, skip_if_exists=True)
    try:
        print(f"[opt-out] recorded ({len(INVITE_BLOCKLIST)} on the blocklist)", flush=True)
    except Exception:                                                # noqa: BLE001
        print("[opt-out] recorded", flush=True)
    # ACHA CANCELS THEIR PENDING ANSWERS (founder, 2026-12-06): every answer of this sender still in review or in the outbox is marked cancelled and never sent; only the confirmation goes.
    cancelled = {"review_cancelled": 0, "outbox_cancelled": 0}
    try:
        from datetime import datetime as _dt, timezone as _tz
        hashes = {_sender_key(sender, settings), *(([core.sender_ids(sender_lid, settings.sender_salt)[0]]) if sender_lid else [])}
        _now_iso = _dt.now(_tz.utc).isoformat(timespec="seconds")
        for _h in hashes:
            ACHA_TS[_h] = _now_iso                                   # the LATEST ACHA time, overwritten each time: read by the send-time guard and the hold
        cancelled = core.cancel_pending_for_sender(REVIEW_QUEUE, OUTBOX, hashes, sender, _now_iso)
        print(f"[opt-out] cancelled {cancelled['review_cancelled']} review item(s) and {cancelled['outbox_cancelled']} outbox entr(ies)", flush=True)
    except Exception as e:                                           # noqa: BLE001
        print(f"[opt-out] CANCEL FAILED ({type(e).__name__}): pending answers were NOT cancelled", flush=True)
    await core.send_with_retry(_send_once, sender, core.OPT_OUT_TEXT, settings)
    return {"status": "opted_out", **cancelled}


@app.function(image=image, secrets=SECRETS)
def invite_check_remote(numbers: list):
    """For the INVITE PROCESS: which of these numbers have opted out? Callable only with workspace credentials (no HTTP surface). Returns a list of booleans (True = DO NOT CONTACT), in order. The numbers
    are hashed here with the server-side salt and are never logged or stored. An unreadable blocklist returns True for everyone (fail closed)."""
    core = _core()
    settings = _settings()
    try:
        keys = set(INVITE_BLOCKLIST.keys())
    except Exception:                                                # noqa: BLE001
        return [True for _ in numbers]
    out = []
    for n in numbers:                                                # every STRING FORM of the number (255..., +255..., 0..., @s.whatsapp.net, @c.us): the webhook records the form it was delivered, which is not the form an invite list holds
        forms = {str(n), *core.futa_identity_forms(str(n))}
        out.append(any(core.invite_blocked(core.sender_ids(f, settings.sender_salt)[0], keys) for f in forms))
    return out


@app.function(image=image, secrets=SECRETS, timeout=1800)
async def futa_confirm(sender: str, sender_lid: str = None, text: str = "NDIO"):
    """Step 2: ACKNOWLEDGE AT ONCE (before any scan), then delete the sender's records from the hot Dicts (the bridge ledger BY KEY, never scanned), then (through the single
    archiver writer) from the archive Volume, then VERIFY, then say "Imekamilika". The log records numbers and a verdict only: no text, no hash, no number. No transcript row
    is written for any of it. Idempotent: a second NDIO while this runs is swallowed (`already_running`) and never becomes a question for the model. Timeout 1800 s is a
    safety net, not the plan: with the ledger off the slow path the whole thing is a handful of reads."""
    import time as _t
    import uuid
    core = _core()
    settings = _settings()
    hashes = _futa_hashes(sender, sender_lid, settings)
    if not core.futa_pending_live(FUTA_PENDING.get(hashes[0]), _t.time()):
        # The request was live when the webhook dispatched this and is gone now (a race at the 10-minute edge). The word is then an ORDINARY message, not a confirmation: hand it to normal handling
        # (v2: the fixed NOT_UNDERSTOOD text) instead of returning a status and saying nothing. Nothing is deleted.
        print("[futa] confirmation arrived after the request expired: handled as an ordinary message (nothing deleted)", flush=True)
        await answer_and_send.spawn.aio(sender, text, sender_lid=sender_lid)        # `.aio`: this is an async function (Modal's own warning on the blocking form)
        return {"status": "expired_handled_as_message"}
    run_key = f"futa_running:{hashes[0]}"
    now = _t.time()
    if not ARCHIVE_STATE.put(run_key, {"ts": now}, skip_if_exists=True):
        cur = ARCHIVE_STATE.get(run_key) or {}
        if now - float((cur or {}).get("ts") or 0) < 1800:
            print("[futa] second confirmation while a deletion already runs: deliberately NOT answered (the acknowledgement was already sent)", flush=True)     # logged with its reason: never a silent no-reply
            return {"status": "already_running"}
        ARCHIVE_STATE[run_key] = {"ts": now}                    # a run that died holding the key more than 30 minutes ago: take over
    try:
        # 1. THE ACKNOWLEDGEMENT GOES FIRST: a participant must hear something within seconds, whatever the scans cost afterwards. A failed ack never stops the deletion.
        await core.send_with_retry(_send_once, sender, core.FUTA_ACK_TEXT, settings)
        digits = core._local_digits(sender)
        lhashes = _futa_ledger_hashes(sender, sender_lid, settings)
        stores = _futa_stores()
        ledger_ids = core.ledger_ids_for(list(LEDGER_INDEX.keys()), lhashes)      # KEYS ONLY: no ledger row is read
        try:                                                     # BEFORE the purge: a crash mid-deletion must still leave the person on the list
            _day = _t.strftime("%Y-%m-%d", _t.gmtime())
            for _h in hashes:
                FUTA_DELETIONS.put(_h, {"date": _day}, skip_if_exists=True)
        except Exception as e:                                   # noqa: BLE001
            print(f"[futa] deletion-list write failed ({type(e).__name__}): the purge continues, the list must be completed by hand", flush=True)
        counts = core.futa_purge(stores, hashes, digits, lhashes)
        try:
            vol = await _futa_volume_delete(hashes)
        except Exception as e:                                   # noqa: BLE001
            vol = {"ok": False, "error": type(e).__name__}
        if not vol.get("ok"):
            ARCHIVE_STATE[f"futa_retry:{hashes[0]}"] = {"ts": _t.time()}            # the daily archiver finishes it
        residue = core.futa_residue(stores, hashes, digits, lhashes, ledger_ids=ledger_ids)
        ok = bool(vol.get("ok")) and not residue
        ARCHIVE_STATE[f"futa:{int(_t.time())}:{uuid.uuid4().hex[:6]}"] = {
            "ts": _t.time(), "counts": counts, "archive_removed_dirs": vol.get("removed_dirs"), "verified": ok,
            "residue_stores": sorted({n for n, _ in residue})}
        await core.send_with_retry(_send_once, sender, core.FUTA_DONE_TEXT if ok else core.FUTA_INCOMPLETE_TEXT, settings)
        core.futa_purge_ledger(stores, lhashes)                  # the ack and the final message are participant sends too: remove their ledger rows, by key
        print(f"[futa] {'done' if ok else 'INCOMPLETE'} counts={counts}", flush=True)
        return {"status": "done" if ok else "incomplete", "counts": counts}
    finally:
        try:
            ARCHIVE_STATE.pop(run_key, None)
        except Exception:                                        # noqa: BLE001
            pass


def _archive_health():
    """Never raises, never imports the package. last_ok_age_s None = never ran. `overdue` is the same 36 h rule the dead-man check uses."""
    import time as _t
    try:
        last = ARCHIVE_STATE.get("last") or {}
        ts = last.get("ts")
        age = None if ts is None else round(_t.time() - float(ts))
        return {"last_ok_age_s": age, "overdue": age is None or age > 36 * 3600, "last_summary": last.get("summary"),
                "last_error": ARCHIVE_STATE.get("last_error"), "hot_days": 3,
                "dead_man_configured": bool(os.environ.get("HEALTHCHECK_ARCHIVE_URL", "").strip())}
    except Exception:                                                # noqa: BLE001
        return None


def _maybe_spawn_archive(now):
    """Once a day, from the reconcile tick: claim today's run (put skip_if_exists, R43) and spawn the single-writer archiver. Takes no cron slot."""
    core = _core()
    if not core.archive_due(now, False):
        return None
    day = core.canary_date(now)
    if not ARCHIVE_STATE.put(f"claim_{day}", now, skip_if_exists=True):
        return None
    run_archive.spawn()
    print(f"[archive] spawned for {day}", flush=True)
    return day


def _maybe_spawn_canary(now):
    core = _core()
    if not core.canary_due(now, False):
        return None
    day = core.canary_date(now)
    if not BRIDGE_WATCH.put(f"canary_claim_{day}", now, skip_if_exists=True):
        return None                                                  # another tick already claimed today's canary
    run_cpu_canary.spawn()                                           # 2026-12-04 (cost): the daily check is CPU-only. The GPU canary `run_model_canary` stays, UNSCHEDULED, for when the founder asks.
    print(f"[canary] spawned for {day}", flush=True)
    return day


@app.function(image=image, secrets=SECRETS, timeout=300)
def run_cpu_canary():
    """THE DAILY CANARY, CPU ONLY (founder, 2026-12-04: no timer ever wakes a GPU). One plain GET of chike-inference's /health (CPU web tier; `deep` is never sent) and one ping. It records its state under the same
    key as the GPU canary, with path 'cpu_health' and model_calls None so a reader cannot mistake it for a model check."""
    import json as _json
    import time
    import urllib.request
    core = _core()
    t0 = time.time()
    url = "https://prosperpiusmbaruku007--chike-inference-health.modal.run"        # the PLAIN health (no ?deep): CPU web tier only; a constant, not an env key (the secret-keys test pins the set)
    try:
        with urllib.request.urlopen(url, timeout=90) as r:
            out = _json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:                                           # noqa: BLE001
        out = {"error": type(e).__name__}
    kind, reason = core.cpu_canary_verdict(out)
    latency = round(time.time() - t0, 1)
    configured = bool(os.environ.get("HEALTHCHECK_CANARY_URL", "").strip())
    ping_ok, ping_err = (_ping_healthcheck(kind, ("CPU canary (the web tier only, NOT the model): " + (reason or ""))[:1000], url_env="HEALTHCHECK_CANARY_URL") if configured else (False, "not configured"))
    state = {"last_run_ts": time.time(), "verdict": kind, "reason": reason, "latency_s": latency, "ping_ok": ping_ok, "ping_error": ping_err, "path": "cpu_health", "model_calls": None}
    try:
        BRIDGE_WATCH["model_canary"] = state
    except Exception as e:                                           # noqa: BLE001
        print(f"[canary] state not stored: {type(e).__name__}", flush=True)
    print(f"[canary] cpu {kind} latency={latency}s ping_ok={ping_ok} {reason}", flush=True)
    return {"verdict": kind, "reason": reason, "latency_s": latency}


@app.function(image=image, secrets=SECRETS, timeout=1800)
def run_model_canary():
    import time
    core = _core()
    t0 = time.time()
    try:
        out = ChikeModel().run.remote(core.CANARY_QUESTION)
    except Exception as e:                                           # noqa: BLE001
        out = {"error": type(e).__name__}
    kind, reason = core.canary_verdict(out)
    latency = round(time.time() - t0, 1)
    configured = bool(os.environ.get("HEALTHCHECK_CANARY_URL", "").strip())
    ping_ok, ping_err = (_ping_healthcheck(kind, (reason or "")[:1000], url_env="HEALTHCHECK_CANARY_URL") if configured else (False, "not configured"))
    state = {"last_run_ts": time.time(), "verdict": kind, "reason": reason, "latency_s": latency, "ping_ok": ping_ok, "ping_error": ping_err,
             "path": (out or {}).get("answer_path") or (out or {}).get("path"), "model_calls": (out or {}).get("model_calls")}
    try:
        BRIDGE_WATCH["model_canary"] = state
    except Exception as e:                                           # noqa: BLE001
        print(f"[canary] state not stored: {type(e).__name__}", flush=True)
    print(f"[canary] {kind} latency={latency}s ping_ok={ping_ok}{'' if ping_ok else ' ping_error=' + str(ping_err)} {reason}", flush=True)
    return {"verdict": kind, "reason": reason, "latency_s": latency}


def _model_canary_health():
    try:
        last = dict(BRIDGE_WATCH.get("model_canary") or {})
    except Exception:                                                # noqa: BLE001
        last = {}
    import time
    return {"configured": bool(os.environ.get("HEALTHCHECK_CANARY_URL", "").strip()),
            "daily_at": "05:00 UTC (08:00 EAT), spawned by the 5-minute reconcile tick",
            "last": {**{k: last.get(k) for k in ("verdict", "reason", "latency_s", "ping_ok", "path", "model_calls")},
                     "age_s": (int(time.time() - float(last["last_run_ts"])) if last.get("last_run_ts") else None)}}


@app.function(image=image, secrets=SECRETS, timeout=300, schedule=_sched(modal.Period(minutes=5)))
def reconcile_receipts():
    import time
    core = _core()
    done = dropped = left = orphaned = 0
    now = time.time()
    try:
        try:
            _maybe_spawn_archive(now)         # never allowed to break the reconcile loop; a missed run is caught by the dead-man check
        except Exception as e:                                       # noqa: BLE001
            print(f"[archive] spawn failed ({type(e).__name__})", flush=True)
        _maybe_spawn_canary(now)           # never allowed to break the reconcile loop; a canary that is lost is caught by the SILENCE of its own check
    except Exception as e:                                           # noqa: BLE001
        print(f"[canary] not spawned: {type(e).__name__}", flush=True)
    for mid in list(PENDING_ROWS.keys()):
        try:
            key = PENDING_ROWS[mid]
            try:
                led = BRIDGE_LEDGER[mid]
            except KeyError:
                led = None
            try:
                row = TRANSCRIPTS[key]
            except KeyError:
                # AN ORPHAN: the registry names a row that was never stored (the pre-e86b4cd bug registered a
                # filename different from the one it stored under). It used to raise here on EVERY run, for ever.
                PENDING_ROWS.pop(mid)
                orphaned += 1
                print(f"[reconcile] {mid[:8]}: orphaned registry entry dropped (no such transcript row)", flush=True)
                continue
            new = core.reconcile_row(row, led)
            if new:
                TRANSCRIPTS[key] = new
                PENDING_ROWS.pop(mid)
                done += 1
            elif led and now - float(led.get("ts") or now) > 172800:
                PENDING_ROWS.pop(mid)         # two days with no receipt: leave it pending, stop
                dropped += 1
            else:
                left += 1
        except Exception as e:                                       # noqa: BLE001
            print(f"[reconcile] {mid[:8]}: {type(e).__name__}", flush=True)
    print(f"[reconcile] reconciled={done} gave_up={dropped} waiting={left} orphaned={orphaned}", flush=True)
    return {"reconciled": done, "gave_up": dropped, "waiting": left, "orphaned": orphaned}


async def _send_digest(items, overload=False):
    """The HOURLY roster message while any draft is pending. Roster
    only: it reaches reviewers, never a participant, and lives outside the sweeper so the
    sweeper's AST test (no direct send, no reading `sender`) still holds."""
    core = _core()
    settings = _settings()
    if not settings.roster or not settings.review_signing_key or not _review_urls_set():
        return 0
    n = 0
    for number, name in settings.roster:
        text = core.digest_text(items, lambda it, number=number: _draft_link(settings, it, number),
                                max_items=core.DIGEST_ONLY_MAX_ITEMS if overload else 5, overload=overload)
        ok, detail = await _send_once(number, text)
        if ok or core.is_pending_receipt(detail):
            n += 1
    return n


@app.function(image=image, secrets=SECRETS, timeout=600,
              schedule=_sched(modal.Period(minutes=1)))
async def sweep_review_queue():
    """Release expired claims; re-notify unclaimed drafts. Never sends to a participant.

    ⛔ OVERLAP-SAFE (2026-11-26): one sweep at a time (lock), and each reminder is claimed atomically and stamped BEFORE it is sent."""
    import uuid
    token = uuid.uuid4().hex
    if not _sweep_lock_acquire(token):
        print("[sweep] another sweep holds the lock -- skipped", flush=True)
        return {"pending": 0, "released": 0, "renotified": 0, "skipped": "overlap", "sent_to_participants": 0}
    try:
        return await _sweep_review_queue_locked()
    finally:
        _sweep_lock_release(token)


async def _sweep_review_queue_locked():
    core = _core()
    settings = _settings()
    released, renotified, pending = 0, 0, 0
    all_items = _queue_items()
    digest_only = core.notify_mode(len(core.digest_candidates(all_items)), _digest_only_above()) == "digest_only"
    for it in all_items:
        it = _fresh_item(it)                     # the queue snapshot is old by the time we reach this item
        if it is None or it.get("status") != "pending":
            continue
        pending += 1
        it, was_released = core.release_expired_claim(it)
        if was_released:
            released += 1
            try:
                REVIEW_QUEUE[it["review_id"]] = it
            except Exception as e:                                   # noqa: BLE001
                print(f"[sweep] release not stored for {it['review_id']}: {e}")
            print(f"[sweep] RELEASED {it['review_id']} from "
                  f"...{_core().number_tail(it.get('released_from'))} — back to the roster, "
                  f"NOT sent", flush=True)
        it = _fresh_item(it)                     # a timeout send may have decided it while we released/scanned
        if it is not None and not digest_only and it.get("status") == "pending" and core.needs_renotify(
                it, renotify_after_s=settings.renotify_after_s, max_renotifies=settings.max_renotifies):
            it = _stamp_renotify_claim(it)       # atomic claim + stamp BEFORE the send; None = someone else has it / cannot record
            if it is None:
                continue
            sent = await _notify_reviewers(it, renotify=True)
            _mark_notified(it, sent, renotify=True, prestamped=True)
            renotified += 1
            print(f"[sweep] RENOTIFIED {it['review_id']} to {sent} reviewer(s) — "
                  f"still pending, still unsent", flush=True)
    digest_sent = 0
    try:
        import time as _t
        waiting = core.digest_candidates(all_items)          # [] when nothing is pending: no digest for an empty queue
        last = BRIDGE_WATCH.get("digest_ts")
        now_t = _t.time()
        # ATOMIC per hour: put(skip_if_exists) on an hour-bucket key, never a read-then-write (R43), so two overlapping sweeps send one digest.
        if waiting and core.digest_trigger(waiting, min_wait_s=settings.digest_min_wait_s) and core.digest_due(last, now_t) and BRIDGE_WATCH.put(f"digest_claim_{int(now_t // core.DIGEST_EVERY_S)}", now_t,
                                                                          skip_if_exists=True):
            digest_sent = await _send_digest(waiting, overload=digest_only)
            if digest_sent:
                BRIDGE_WATCH["digest_ts"] = _t.time()
                print(f"[sweep] HOURLY DIGEST of {len(waiting)} pending draft(s) to "
                      f"{digest_sent} reviewer(s)", flush=True)
    except Exception as e:                                           # noqa: BLE001
        print(f"[sweep] digest failed: {type(e).__name__}", flush=True)
    try:    # QUEUE-DEPTH ALERT: healthchecks /fail, at most once an hour (shared dedup with the ceiling alerts), waking hours only
        reason = core.queue_depth_alert(all_items)
        if reason:
            await _ceiling_alert("DEPTH", reason, label="REVIEW QUEUE")
    except Exception as e:                                           # noqa: BLE001
        print(f"[sweep] queue alert failed: {type(e).__name__}", flush=True)
    if pending or released or renotified:
        print(f"[sweep] pending={pending} released={released} renotified={renotified}",
              flush=True)
    return {"pending": pending, "released": released, "renotified": renotified,
            "sent_to_participants": 0}


# ⛔⛔ THE REVIEW TIMEOUT -- THE ONE FUNCTION THAT CAN SEND A DRAFT NOBODY APPROVED, AND IT IS DELIBERATELY NOT THE SWEEPER.
#
# `sweep_review_queue` above still has NO send path (asserted by AST). The founder changed the R7 reading on 2026-11-13: a
# deterministic engine answer may send after 15 minutes unreviewed; a model-written one never does. That authority lives
# HERE, in a function of its own, so the guarantee on the sweeper is not diluted and so this one can be held to its own
# structural rule (tests/test_review_timeout.py): it sends ONLY `core.autosend_text(item)` and ONLY after
# `core.autosend_verdict` returned `auto_send` for that very item, which requires `engine_only_verdict` -- an explicit
# model_calls == 0, no guard, working + evidence present. Everything else gets ONE holding message and stays in review.
def _acha_after(item):
    """True when this sender's latest ACHA is LATER than the arrival of the question this item answers (a question that arrived after the ACHA is answered normally). An unreadable store or a
    missing time is NOT a cancellation."""
    core = _core()
    if not isinstance(item, dict):
        return False
    arrived = item.get("question_arrived_at") or item.get("held_at") or item.get("ts_held")
    try:
        settings = _settings()
        keys = {item.get("sender_hash"), _sender_key(item.get("sender") or "", settings) if item.get("sender") else None} - {None, ""}
        return any(core.acha_after_question(arrived, ACHA_TS.get(k)) for k in keys)
    except Exception:                                                # noqa: BLE001
        return False


def _cancelled_now(rid):
    """Re-read the stored review item IMMEDIATELY before a send: True when ACHA cancelled it, OR when the sender's latest ACHA is later than the question's arrival (then the item is stored as cancelled,
    reason acha_after_question, changing only its own fields: R43). A stale copy in hand must never send. An unreadable store is NOT a cancellation."""
    try:
        cur = REVIEW_QUEUE.get(rid)
    except Exception:                                                # noqa: BLE001
        return False
    if not isinstance(cur, dict):
        return False
    if cur.get("status") == "cancelled":
        return True
    if _acha_after(cur):
        try:
            from datetime import datetime as _dtc, timezone as _tzc
            fresh = REVIEW_QUEUE.get(rid)
            if isinstance(fresh, dict) and fresh.get("status") != "cancelled":
                REVIEW_QUEUE[rid] = _core().cancel_item_for_acha(fresh, _dtc.now(_tzc.utc).isoformat(timespec="seconds"))
        except Exception:                                            # noqa: BLE001
            pass
        return True
    return False


async def _do_auto_send(it, settings):
    from datetime import datetime, timezone
    core = _core()
    rid = it["review_id"]
    try:
        if not AUTOSEND.put("auto:" + rid, datetime.now(timezone.utc).isoformat(), skip_if_exists=True):
            return False                                   # another sweep has it: exactly once
    except Exception as e:                                           # noqa: BLE001
        print(f"[autosend] claim failed for {rid}: {type(e).__name__} -- NOT sent", flush=True)
        return False
    try:
        cur = REVIEW_QUEUE[rid]                            # re-read AFTER claiming: a reviewer may have acted meanwhile
    except Exception:                                                # noqa: BLE001
        return False
    action, _why = core.autosend_verdict(cur, after_s=settings.autosend_after_s, enabled=settings.autosend_enabled)
    if action != "auto_send" or not cur.get("sender"):
        try:
            AUTOSEND.pop("auto:" + rid)                    # not ours to send: release the claim so a human path is unaffected
        except Exception:                                            # noqa: BLE001
            pass
        return False
    now = datetime.now(timezone.utc)
    text = core.autosend_text(cur)
    upd = dict(cur)
    upd.update(status="auto_sent", auto_sent_ts=now.isoformat(timespec="seconds"), auto_sent_text=text,
               decided_by_name=core.AUTOSEND_NAME, decided_by=None, decided_ts=now.isoformat(timespec="seconds"),
               final=None, edit_reason=None)
    held = core._held_clock(cur)
    upd["decision_latency_s"] = int((now - held).total_seconds()) if held else None
    try:
        REVIEW_QUEUE[rid] = upd                            # STORE BEFORE SENDING (as review_act does)
    except Exception as e:                                           # noqa: BLE001
        print(f"[autosend] store failed for {rid}: {type(e).__name__} -- NOT sent", flush=True)
        return False
    import time as _t
    if _cancelled_now(rid):                                          # ACHA arrived after the claim: never send (founder, 2026-12-06)
        return False
    upd["ack_race"] = await _claim_reply_slot(rid)                   # an auto-sent answer obeys the same arbiter
    _t0 = _t.monotonic()
    send_ok, send_error = await _send_once(cur["sender"], text)
    _stamp = {"send_returned_ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "send_ms": int((_t.monotonic() - _t0) * 1000)}
    fresh = _fresh_item(upd)
    if fresh is None:
        print(f"[autosend] {rid} was removed during the send -- result NOT written (not resurrecting it)", flush=True)
        return True
    fresh.update(send_ok=send_ok, send_error=send_error, send_state=core.send_state(send_ok, send_error),
                 reply_address_kind=core.reply_address_kind(cur["sender"]), status="auto_sent",
                 auto_sent_ts=upd["auto_sent_ts"], auto_sent_text=text, **_stamp)
    upd.update({k: fresh[k] for k in ("send_ok", "send_error", "send_state", "reply_address_kind", "send_returned_ts", "send_ms")})
    try:
        REVIEW_QUEUE[rid] = fresh
    except Exception as e:                                           # noqa: BLE001
        print(f"[autosend] send result recorded only in logs ({e})", flush=True)
    _write_row({
        "ts": upd["decided_ts"], "build": upd.get("build"), "kind": "review",
        "sender_hash": upd["sender_hash"], "sender_tail": upd.get("sender_tail"),
        "sender_domain": core.sender_domain(cur["sender"]), "reply_address_kind": upd["reply_address_kind"],
        "send_state": upd["send_state"], "question": upd.get("question"), "reply": text, "reply_chars": len(text),
        "model_latency_ms": upd.get("model_latency_ms"), "total_latency_ms": None, "fallback": upd.get("fallback"),
        "error_class": upd.get("error_class"), "error_detail": None, "cold_start_suspected": False, "ack_sent": False,
        "acks_sent": 0, "send_ok": send_ok, "send_error": send_error, "supervision": "auto_sent",
        "draft": upd["draft"], "final": None, "edit_reason": None, "decision_latency_s": upd["decision_latency_s"],
        "decided_by_name": core.AUTOSEND_NAME, "auto_sent": True, "test_sender": bool(upd.get("test_sender")),
        "notify_count": upd.get("notify_count"),
    })
    print(f"[autosend] AUTO-SENT {rid} after {upd['decision_latency_s']}s send_ok={send_ok} (NO person read it)", flush=True)
    return True


async def _do_holding_notice(it, settings):
    from datetime import datetime, timezone
    core = _core()
    rid = it["review_id"]
    try:
        if not AUTOSEND.put("hold:" + rid, datetime.now(timezone.utc).isoformat(), skip_if_exists=True):
            return False
    except Exception as e:                                           # noqa: BLE001
        print(f"[autosend] holding claim failed for {rid}: {type(e).__name__}", flush=True)
        return False
    try:
        cur = REVIEW_QUEUE[rid]
    except Exception:                                                # noqa: BLE001
        return False
    action, _why = core.autosend_verdict(cur, after_s=settings.autosend_after_s, enabled=settings.autosend_enabled)
    if action != "hold_notice" or not cur.get("sender"):
        try:
            AUTOSEND.pop("hold:" + rid)
        except Exception:                                            # noqa: BLE001
            pass
        return False
    keys = core.holding_authorities(cur)
    if _cancelled_now(rid):
        return False
    ok, err = await _send_once(cur["sender"], core.holding_text(cur))
    cur = _fresh_item(cur)                     # the send took seconds: write onto what is stored NOW, not what we read before it
    if cur is None:
        print(f"[autosend] {rid} was removed during the send -- holding record NOT written (not resurrecting it)", flush=True)
        return True                            # the message WAS sent; the record is gone with the item
    cur["holding_notice_authority"] = keys or None          # which contact line the participant was given (None = generic)
    cur["holding_notice_ts"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cur["holding_notice_ok"] = bool(ok or core.is_pending_receipt(err))
    cur["holding_notice_error"] = None if cur["holding_notice_ok"] else str(err)[:120]
    try:
        REVIEW_QUEUE[rid] = cur
    except Exception as e:                                           # noqa: BLE001
        print(f"[autosend] holding result recorded only in logs ({e})", flush=True)
    print(f"[autosend] HOLDING NOTICE for {rid}: ok={cur['holding_notice_ok']} (answer stays in review)", flush=True)
    return True


async def _core_ops_alert():
    """Raise the existing healthchecks /fail alert ONCE per chike-core snapshot-fallback event (the event stays in the store; a put(skip_if_exists) marker makes the alert exactly-once). Never raises."""
    import time as _t
    try:
        core = _core()
        for key, detail in core.core_ops_events(list(CORE_OPS.items())):
            if SEND_CEILING.put(f"coreops:{key}", _t.time(), skip_if_exists=True):
                await _ceiling_alert(f"core_fallback_{key[-12:]}", detail, label="CHIKE-CORE")
    except Exception as e:                                           # noqa: BLE001
        print(f"[core-ops] alert check failed ({type(e).__name__})", flush=True)


@app.function(image=image, secrets=SECRETS, timeout=300, schedule=_sched(modal.Period(minutes=1)))
async def review_timeout_sweep():
    await _core_ops_alert()
    await _outbox_sweep()
    return await _review_timeout_sweep_inner()


def _outbox_put(entry):
    """Queue one entry under its idempotency key. True if it is now queued (new, or already there). Never raises."""
    try:
        OUTBOX.put(entry["key"], entry, skip_if_exists=True)
        return True
    except Exception as e:                                           # noqa: BLE001
        print(f"[outbox] not queued ({type(e).__name__})", flush=True)
        return False


async def _outbox_notify(entry, text):
    """Tell the deciding reviewer (or the roster if unknown). Best effort; a failure to tell never undoes anything."""
    core = _core()
    settings = _settings()
    targets = [entry["notify"]] if entry.get("notify") else [n for n, _ in settings.roster]
    for n in targets:
        try:
            await _send_once(n, text)
        except Exception as e:                                       # noqa: BLE001
            print(f"[outbox] reviewer notice failed ({type(e).__name__})", flush=True)


async def _outbox_final(key, entry, why):
    """The retry budget is spent (or the failure is permanent / ambiguous): remove the entry, record it on the review item, tell the reviewer, and fail-ping healthchecks (at most hourly)."""
    core = _core()
    ambiguous = why == "ambiguous"
    try:
        OUTBOX.pop(key, None)
    except Exception:                                                # noqa: BLE001
        pass
    if entry.get("review_id"):
        try:
            it = REVIEW_QUEUE.get(entry["review_id"])
            if isinstance(it, dict):
                it["send_final_failure"] = why
                REVIEW_QUEUE[entry["review_id"]] = it
        except Exception:                                            # noqa: BLE001
            pass
    await _outbox_notify(entry, core.OUTBOX_AMBIGUOUS_TEXT if ambiguous else core.OUTBOX_FINAL_FAILURE_TEXT)
    await _ceiling_alert("outbox_final", f"answer not delivered ({why}) after {entry.get('attempts')} attempts", label="OUTBOX")
    print(f"[outbox] FINAL {why} key-class={entry.get('kind')} attempts={entry.get('attempts')}", flush=True)


async def _outbox_sweep():
    """Once a minute (inside review_timeout_sweep: the workspace is at its scheduled-function limit). Retries due entries THROUGH THE SAME CEILINGS; bounded attempts and age; an attempt is marked inflight BEFORE
    the send, so a crash mid-send leaves an entry that is reported as AMBIGUOUS and never resent (at-most-once beats a duplicate answer)."""
    import time as _t
    core = _core()
    out = {"seen": 0, "sent": 0, "retried": 0, "final": 0}
    try:
        items = list(OUTBOX.items())
    except Exception as e:                                           # noqa: BLE001
        print(f"[outbox] unreadable ({type(e).__name__})", flush=True)
        return out
    for key, entry in items[:25]:
        if not isinstance(entry, dict) or str(key).startswith("claim:"):
            continue
        out["seen"] += 1
        now_t = _t.time()
        st = core.outbox_state(entry, now_t)
        if st == "wait":
            continue
        if st == "cancelled":                                        # ACHA: never sent; the entry is dropped (the review item records the reason)
            OUTBOX.pop(key, None)
            continue
        if st in ("expired", "exhausted", "ambiguous"):
            await _outbox_final(key, entry, st)
            out["final"] += 1
            continue
        # st == "due": claim THIS attempt (one container proceeds), mark inflight, send, record the outcome
        try:
            if not OUTBOX.put(f"claim:{key}:{int(entry.get('attempts') or 0)}", now_t, skip_if_exists=True):
                continue
            entry = {**entry, "inflight_ts": now_t}
            OUTBOX[key] = entry
        except Exception:                                            # noqa: BLE001
            continue
        if (entry.get("review_id") and _cancelled_now(entry["review_id"])) or (OUTBOX.get(key) or {}).get("cancelled"):
            OUTBOX.pop(key, None)                                    # ACHA arrived between the claim and the send
            continue
        ok, detail = await _send_once(entry["to"], entry["text"])
        if ok:
            OUTBOX.pop(key, None)
            out["sent"] += 1
            if entry.get("review_id"):
                try:
                    it = REVIEW_QUEUE.get(entry["review_id"])
                    if isinstance(it, dict):
                        it.update(send_ok=True, send_error=None, send_state="delivered", sent_after_retry=True, retry_attempts=int(entry.get("attempts") or 0) + 1)
                        REVIEW_QUEUE[entry["review_id"]] = it
                except Exception:                                    # noqa: BLE001
                    pass
            if entry.get("kind") == "review":
                await _outbox_notify(entry, core.OUTBOX_SENT_TEXT)
            continue
        if core.classify_send_failure(detail) == "ambiguous":
            await _outbox_final(key, entry, "ambiguous")
            out["final"] += 1
            continue
        nxt = core.outbox_after_failure(entry, _t.time(), detail)
        if nxt is None:
            await _outbox_final(key, entry, "permanent")
            out["final"] += 1
        else:
            OUTBOX[key] = nxt
            out["retried"] += 1
    return out


async def _review_timeout_sweep_inner():
    """Once a minute: for each pending draft past the window, auto-send a model-free engine answer, or send ONE holding
    message for anything else. A no-op unless AUTOSEND_ENGINE is explicitly on (fail-closed)."""
    core = _core()
    settings = _settings()
    if not settings.autosend_enabled:
        return {"enabled": False}
    out = {"enabled": True, "auto_sent": 0, "holding_notices": 0}
    for it in _queue_items():
        action, _why = core.autosend_verdict(it, after_s=settings.autosend_after_s, enabled=True)
        if action == "auto_send":
            out["auto_sent"] += 1 if await _do_auto_send(it, settings) else 0
        elif action == "hold_notice":
            out["holding_notices"] += 1 if await _do_holding_notice(it, settings) else 0
    return out


@app.function(image=image, secrets=SECRETS, timeout=120)
def dump_queue():
    """The queue, over the CLI, with the phone numbers stripped.

    ⛔ WHY NOT JUST CALL /review_queue? Because that needs ADMIN_TOKEN, and the verification
    harness has no business holding it — nor do I: it lives in a Secret whose values are not
    readable from here, and a harness that needed it would have pushed someone towards
    printing a production credential to a console. This function is reachable only with Modal
    CLI credentials, the same gate as the seeder, and it returns the SAME shape /review_queue
    returns so the two cannot drift into disagreeing about what the queue holds.
    """
    core = _core()
    key = _settings().review_signing_key
    raw_items = _queue_items()
    items = core.public_review_items(raw_items, key)
    out = {"count": len(items), "summary": core.review_summary(raw_items, key, _test_sender_parse()[0]), "items": items}
    # `modal run` prints the return value as a Python repr (single quotes), which no JSON
    # parser reads -- the first live run found every queue read returning nothing. A marked
    # JSON line is parseable by the caller.
    print("QUEUE " + json.dumps(out, default=str), flush=True)
    return out


@app.function(image=image, secrets=SECRETS, timeout=120)
async def seed_timeout_probe(kind: str = "engine", age_min: int = 20):
    """LIVE VERIFICATION OF THE REVIEW TIMEOUT (2026-11-13). Seeds ONE `TEST-` draft addressed to the FIRST REVIEWER'S OWN phone,
    already `age_min` minutes old, so `review_timeout_sweep` can be exercised end to end without waiting 15 minutes and without
    any participant. `kind='engine'` = a model-free engine answer (model_calls 0, no guard, working present): the sweep must
    AUTO-SEND it, prefixed. `kind='model'` = a model-path answer: the sweep must send ONLY the holding message. Not a web
    endpoint (CLI credentials only, like seed_test_draft); sends nothing itself and notifies no one."""
    from datetime import datetime, timedelta, timezone
    if kind not in ("engine", "model"):
        raise ValueError("kind must be 'engine' or 'model'")
    core = _core()
    settings = _settings()
    if not settings.roster:
        raise RuntimeError("needs a roster")
    sender = settings.roster[0][0]                 # the reviewer's own phone: never a participant
    now = datetime.now(timezone.utc)
    held = (now - timedelta(minutes=int(age_min))).isoformat(timespec="seconds")
    sender_hash, sender_tail = core.sender_ids(sender, settings.sender_salt)
    label = f"timeout-{kind}-{now.strftime('%H%M%S')}"
    row = {"ts": held, "build": BUILD, "kind": "question", "sender_hash": sender_hash, "sender_tail": sender_tail,
           "question": f"[MTIHANI {label}] kipimo cha muda", "model_latency_ms": 0, "fallback": False, "error_class": None,
           "test_sender": True}
    engine = kind == "engine"
    item = core.review_item(
        row=row, sender=sender,
        draft=(f"[MTIHANI {label}] Jibu la injini: hesabu ya mfano, hakuna maneno ya modeli." if engine
               else f"[MTIHANI {label}] Jibu la modeli: HALIPASWI kutumwa bila kukaguliwa."),
        engine_working=("MFANO: hesabu ya injini = 0" if engine else None),
        facts=([] if engine else ["mfano: ukweli ulioletwa"]),
        review_id=f"TEST-{label}", model_calls=(0 if engine else 1), guards=[])
    item["answer_path"] = "engine:vat_registration" if engine else "fact"
    item["held_at"] = held
    REVIEW_QUEUE[item["review_id"]] = item
    print(f"SEEDED {item['review_id']} aged {age_min} min (kind={kind})", flush=True)
    return item["review_id"]


@app.function(image=image, secrets=SECRETS, timeout=120)
async def seed_test_draft(label: str = "seed", to_reviewer: bool = False, flag: bool = False):
    """Put ONE synthetic draft in the queue, for verifying the roster mechanics live.

    ⛔⛔ A MODAL FUNCTION, NOT A WEB ENDPOINT, AND THAT IS THE SECURITY PROPERTY. Reaching
    this requires Modal CLI credentials (`modal run ...::seed_test_draft`); there is NO public
    route that can place a draft in the review queue. A `/review_seed?token=` endpoint would
    have been easier to call from a test script and would also have been a way to make a
    reviewer approve text that no participant ever asked for.

    ⚠️ THE SENDER IS A DOCUMENTED UNROUTABLE TEST NUMBER. Even a successful send cannot reach
    a person — but the verification asserts the send was never ATTEMPTED, which is the
    stronger claim and the one R7's condition actually needs.
    """
    from datetime import datetime, timezone
    core = _core()
    settings = _settings()
    now = datetime.now(timezone.utc)
    sender = "+255700000000"          # reserved test number, routes nowhere
    if to_reviewer:
        # An approved/edited draft is then DELIVERED to the first reviewer's own phone, which
        # proves the send leg end to end without any participant being involved.
        if not settings.roster:
            raise RuntimeError("to_reviewer needs a roster")
        sender = settings.roster[0][0]
    sender_hash, sender_tail = core.sender_ids(sender, settings.sender_salt)
    row = {
        "ts": now.isoformat(timespec="seconds") + f"-{label}",
        "build": BUILD, "kind": "question",
        "sender_hash": sender_hash, "sender_tail": sender_tail,
        "question": f"[MTIHANI {label}] Nina wafanyakazi 15 — je SDL inanihusu?",
        "model_latency_ms": 0, "fallback": False, "error_class": None,
    }
    if flag:
        # 2026-11-22: a FACT-PATH draft carrying an invented figure, to show the unsupported-figure flag on the real card. Same CLI-only security property as the default seed; the figure is a documented test value, not a claim.
        item = core.review_item(
            row=row, sender=sender,
            draft=f"[MTIHANI {label}] Kizingiti cha EFD ni mauzo ya TZS 11,000,000 kwa mwaka.",
            engine_working=None, facts=["efd_default: EFD inahitajika kwa kila mfanyabiashara bila kujali mauzo."],
            review_id=f"TEST-{label}", model_calls=1, guards=[])
        item["answer_path"] = "fact"
    else:
        item = core.review_item(
            row=row, sender=sender,
            draft=f"[MTIHANI {label}] Ndiyo. Una wafanyakazi 15 (10 au zaidi), hivyo SDL "
                  f"inatozwa — asilimia 3.5 ya jumla ya mishahara.",
            engine_working="Ndiyo. Una wafanyakazi 15 (10 au zaidi), hivyo SDL inatozwa.",
            facts=["sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara."],
            review_id=f"TEST-{label}")
    REVIEW_QUEUE[item["review_id"]] = item
    sent = await _notify_reviewers(item)
    _mark_notified(item, sent)
    print(f"SEEDED {item['review_id']}", flush=True)
    return item["review_id"]


@app.function(image=image, secrets=SECRETS, timeout=60)
async def send_probe():
    """ONE real send to the FIRST REVIEWER'S OWN number, over the CLI. Reports Wappfly's answer.

    For confirming delivery works after a plan or token change, before anything depends on
    it. It can only ever address roster[0] -- never a participant -- and takes no text.
    """
    settings = _settings()
    if not settings.roster:
        raise RuntimeError("no roster")
    number, _name = settings.roster[0]
    ok, detail = await _send_once(
        number, "[MTIHANI] Chike: ujumbe wa kujaribu uwasilishaji. Hakuna hatua inayohitajika.")
    print("PROBE " + json.dumps({"ok": ok, "detail": detail,
                                  "to_tail": _core().number_tail(number)}), flush=True)
    return {"ok": ok, "detail": detail}


@app.function(image=image, secrets=SECRETS, timeout=60)
def mint_review_link(review_id: str):
    """The first reviewer's link credentials for ONE SEEDED TEST DRAFT, over the CLI.

    The signing key never leaves the container: the live verification needs a valid token to
    exercise claim/act, and the alternative is handing the key to a script (and so to a
    transcript). ONLY `TEST-` drafts are accepted -- minting a token for a real participant's
    draft from the CLI would be a way to approve a reply without being the reviewer.
    """
    if not str(review_id).startswith("TEST-"):
        raise ValueError("mint_review_link only serves seeded TEST- drafts")
    core = _core()
    settings = _settings()
    if not settings.roster or not settings.review_signing_key:
        raise RuntimeError("no roster or no signing key")
    number, _name = settings.roster[0]
    out = {"review_id": review_id,
           "v": core.reviewer_id(settings.review_signing_key, number),
           "t": core.review_token(settings.review_signing_key, review_id, number)}
    print("MINTED " + json.dumps(out), flush=True)
    return out


@app.function(image=image, secrets=SECRETS)
@modal.fastapi_endpoint(method="POST")
def review_purge(token: str = None):
    """Drop the real number from every DECIDED item, keeping everything else.

    The number's lifetime should be the decision's lifetime, not the pilot's. Pending items
    are untouched — purging one would make its answer undeliverable."""
    if not _admin_ok(token):
        return {"status": "not found"}
    purged = 0
    for it in _queue_items():
        if it.get("status") != "pending" and it.get("sender"):
            it["sender"] = None
            it["sender_purged"] = True
            try:
                REVIEW_QUEUE[it["review_id"]] = it
                purged += 1
            except Exception as e:                                   # noqa: BLE001
                print(f"[review] purge failed for {it['review_id']}: {e}")
    return {"purged": purged}


def _bridge_health():
    """The bridge's own library-event state beside the watcher's record. `session_status` is
    what the pre-flight refuses on. A broken section degrades to 'error', never to 'connected'."""
    try:
        return _bridge_health_inner()
    except Exception as e:                                           # noqa: BLE001
        return {"session_status": "error", "session_detail": f"health section failed: "
                f"{type(e).__name__}", "alerting": {"configured": _alerting_configured(),
                "missing": [k for k in _ALERT_KEYS if not os.environ.get(k, "")]}}


def _bridge_health_inner():
    import time
    core = _core()
    now = time.time()
    live, detail, rec, alive = _bridge_status_now()
    st = _session_state()
    node = (rec or {}).get("node") or {}
    fresh = {k: v for k, v in alive.items()
             if isinstance(v, dict) and now - float(v.get("ts") or 0) < 30}
    return {
        "transport": TRANSPORT,
        "session_status": live, "session_detail": detail,
        "bridge_build": (rec or {}).get("build"),
        # the library's own events, never inferred
        "connection": node.get("connection"), "last_event": node.get("last_event"),
        "last_event_age_s": node.get("last_event_age_s"),
        "last_disconnect": node.get("last_disconnect"),
        "disconnects_24h": node.get("disconnects_24h"),
        "connected_for_s": node.get("connected_for_s"),
        "since_inbound_s": node.get("since_inbound_s"),
        "since_outbound_s": node.get("since_outbound_s"),
        "since_receipt_s": node.get("since_receipt_s"),
        # the single-socket lease
        "lease_holder": ((rec or {}).get("lease") or {}).get("holder"),
        "containers_alive": len(fresh),
        "lease_holders": sum(1 for v in fresh.values() if v.get("holding")),
        # sends accepted but not yet receipted, and how many passed the ceiling
        "pending": node.get("outbound") or {},
        "poll": core.poll_age_verdict(st, now, max_age_s=300),
        "last_connected_ts": st.get("last_ok_ts"),
        "consecutive_failures": st.get("consecutive_failures", 0),
        "alerting": {"configured": _alerting_configured(),
                     "missing": [k for k in _ALERT_KEYS if not os.environ.get(k, "")],
                     "mechanism": "healthchecks.io dead-man's switch",
                     "last_ping": {"kind": st.get("last_ping_kind"), "ok": st.get("last_ping_ok"),
                                   "error": st.get("last_ping_error"),
                                   "age_s": (int(now - float(st["last_ping_ts"]))
                                             if st.get("last_ping_ts") else None)}},
        "canary": {"round_trip": "not_configured",
                   "note": "state comes from the bridge's own library events"},
    }


@app.function(image=image, secrets=SECRETS)
@modal.fastapi_endpoint(method="GET")
def health():
    """The deploy check. `build` is the git SHA baked at deploy time — Modal can serve
    a warm container running OLD code (R16), so confirming this against the commit you
    just pushed is the only proof the deploy took."""
    try:
        keys = list(TRANSCRIPTS.keys())
        store = {"ok": True, "backend": "modal.Dict", "rows": len(keys),
                 "months": sorted({str(k).split("/")[0] for k in keys})}
    except Exception as e:                                           # noqa: BLE001
        store = {"ok": False, "backend": "modal.Dict",
                 "error": f"{type(e).__name__}: {e}"}
    return {
        "status": "ok",
        "product": "Chike by Africa Giants",
        "tagline": "Fahamu Biashara Yako, Maarifa Yako",
        "build": os.environ.get("CHIKE_BUILD", "dev"),
        "app": "chike-whatsapp",
        "model_timeout_s": float(os.environ.get("MODEL_TIMEOUT_S", "240")),
        "supervised_model_timeout_s": float(os.environ.get("SUPERVISED_MODEL_TIMEOUT_S", "1800")),
        "max_renotifies": _health_max_renotifies(),
        "send_ceiling": _health_send_ceiling(),
        "queue_depth": _health_queue_depth(),
        "archive": _archive_health(),
        "daily_question_limit": _health_daily_limit(),
        "digest_min_wait_s": _health_digest_min_wait(),
        "review_timeout": _review_timeout_health(),
        "slow_ack_after_s": float(os.environ.get("SLOW_ACK_AFTER_S", "60")),
        "prewarm": _health_prewarm(),
        "instant_clarify": _health_instant_clarify(),
        "safety_immediate": _health_safety_immediate(),
        "core_v2": _health_core_v2(),
        "core_v2_phrase_switch_on": _phrase_switch_for_health(),      # the phrase step runs only when this is True: OFF by decision (founder, 2026-12-04), whatever the sender list holds
        # Reported so the live check can prove WHICH ack timing is serving. R16: a
        # config-only change has no code diff to remind you a deploy happened, and a
        # warm container will happily keep the old value.
        "webhook_token_set": bool(os.environ.get("WEBHOOK_TOKEN", "")),
        "transcripts_endpoint": bool(os.environ.get("ADMIN_TOKEN", "")),
        "transcript_store": store,
        # ⛔⛔ THE SUPERVISION STATE, REPORTED FROM THE SAME FUNCTION THE HANDLER USES.
        #
        # This is the field the founder's R7 reading rests on: "nothing reaches a
        # participant unreviewed". A typo in SUPERVISED does not fail safe — it silently
        # turns supervision OFF while the reviewer believes every reply is being read — so
        # the state has to be CHECKABLE rather than assumed, and the pilot runbook makes
        # reading this the first step after any deploy, not the last.
        #
        # ⚠️ IT CALLS `_settings().supervised` RATHER THAN RE-READING THE ENV VAR. Re-parsing
        # it here would be a second copy of the parse rule, and a /health that agreed with
        # itself while disagreeing with the handler is the dual-file divergence CLAUDE.md
        # warns about, in the one place built to detect divergence.
        # ⚠️ AND IF IT CANNOT BE DETERMINED, /health SAYS SO RATHER THAN GUESSING. `None` is
        # not `False`: reporting False on a failed lookup would read as "supervision is off"
        # when the truth is "this endpoint could not tell", and the whole point of the field
        # is that the reviewer can trust what it says. /health is the diagnostic of last
        # resort, so it must degrade rather than raise — a 500 here tells you nothing about
        # anything. (It broke two tests the moment it could raise, which is how this was
        # caught rather than discovered live.)
        **_supervision_health(),
        "disclosure": _disclosure_health(),
        "review_endpoint": bool(os.environ.get("ADMIN_TOKEN", "")),
        "review_queue": _review_queue_health(),
        # ── THE COHORT, REPORTED BESIDE THE SUPERVISION FLAG (asked for explicitly) ──
        # `cohort_size` is the declared enrolment; `participants_seen` is how many distinct
        # people have actually messaged. Reporting both is what stops the setting being
        # decoration (R32: a number the code never compares to anything is not a rule).
        # It MONITORS rather than gates, because refusing an 11th participant is a mechanism
        # whose failure lands on a real user and is invisible to us when it fires.
        "cohort": _cohort_health(),
        # Roster SIZE and reviewer HANDLES, never the numbers. A /health that printed the
        # roster would publish the reviewers' phone numbers to anyone who can read it, and
        # the handles are what the links carry anyway.
        "roster": _roster_health(),
        # PRESENCE BY NAME, never values. A misnamed key in the secret and a wrong
        # value produce identical failures at the endpoint — that ambiguity cost hours
        # on `modal-api-token`. This makes "is the key even there, spelled that way?"
        # answerable from outside, before anyone starts debugging a value.
        "secret_keys_present": {k: bool(os.environ.get(k, "")) for k in EXPECTED_KEYS},
        "secret_keys_missing": [k for k in EXPECTED_KEYS if not os.environ.get(k, "")],
        # THE CHECK WE NEVER HAD. Three Wappfly 401s and two token rotations failed to
        # converge because nothing could compare the secret's VALUE against the token
        # proven to work — and neither party may print it. A truncated SHA-256 is
        # comparable without being reversible; the length and whitespace flags catch a
        # trailing newline on paste, which Wappfly would see as a different string.
        # EVERY credential, not just the one in dispute. WAPPFLY_TOKEN's mismatch cost
        # three days; WEBHOOK_TOKEN's is suspected of costing the next send, one
        # credential over and within days -- "present is not correct" twice, with
        # nothing able to see either. A credential failure during a pilot is
        # indistinguishable from a product failure without this.
        "credentials": {k: _token_fingerprint(k) for k in EXPECTED_KEYS},
        # Kept flat as well: the WAPPFLY_TOKEN comparison that settled 2026-08-14 was
        # quoted from these key names, and a diagnostic people have used should not
        # move out from under them.
        **_token_fingerprint_flat("WAPPFLY_TOKEN"),
        "bridge": _bridge_health(),
        "model_canary": _model_canary_health(),
    }


def _fp(value) -> str:
    """sha256[:8] of a value we must never print. Same construction as the credential
    fingerprints, applied to a string in hand rather than one read from the environment."""
    import hashlib
    if not value:
        return None
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:8]


def _token_fingerprint(key: str) -> dict:
    """Comparable, never reversible, and it never returns the value.

    Truncated SHA-256 is safe to publish and safe to paste into a support ticket, which
    is what makes a credential checkable by two parties who must both never print it.
    `length` catches truncation and stray wrapping characters (WAPPFLY_TOKEN was stored
    at 66 chars against a real 64); `has_whitespace` catches a trailing newline on paste,
    which the far end sees as a different string.
    """
    import hashlib
    raw = os.environ.get(key, "")
    return {
        "fingerprint": hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8] if raw else None,
        "len": len(raw),
        "has_whitespace": raw != raw.strip(),
    }


def _token_fingerprint_flat(key: str) -> dict:
    fp = _token_fingerprint(key)
    return {f"{key.lower()}_fingerprint": fp["fingerprint"],
            f"{key.lower()}_len": fp["len"],
            f"{key.lower()}_has_whitespace": fp["has_whitespace"]}


@app.function(image=image, secrets=SECRETS)
@modal.fastapi_endpoint(method="GET")
def transcripts(token: str = None, n: int = 50):
    """Read the pilot's record. Disabled entirely when ADMIN_TOKEN is unset — an open
    endpoint here would publish every user's questions."""
    expected = os.environ.get("ADMIN_TOKEN", "")
    if not expected or token != expected:
        return {"status": "not found"}
    try:
        keys = sorted(TRANSCRIPTS.keys())
    except Exception as e:                                           # noqa: BLE001
        return {"status": "error", "detail": f"{type(e).__name__}: {e}"}
    keys = keys[-max(1, min(int(n), 500)):]
    rows = []
    for k in keys:
        try:
            rows.append(TRANSCRIPTS[k])
        except Exception as e:                                       # noqa: BLE001
            rows.append({"unreadable": str(k), "error": f"{type(e).__name__}: {e}"})
    return {"count": len(rows), "backend": "modal.Dict", "rows": rows}
