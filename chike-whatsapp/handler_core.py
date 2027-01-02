"""Chike WhatsApp conversation logic — platform-independent, and deliberately so.

WHY THIS IS A SEPARATE MODULE FROM THE MODAL WRAPPER
----------------------------------------------------
Everything here is testable without Modal, without a network, and without a GPU:
`deliver()` takes `ask` and `send` as injected coroutines, so the tests can force a
timeout, a dead model, a junk response or a failing send and assert on what the user
actually received. The Modal wrapper (modal_whatsapp.py) supplies the real `ask`
(a `.remote.aio()` call into chike-inference) and the real `send` (httpx to Wappfly).

This split is what let the handler move from Railway to Modal without re-deriving the
delivery guarantees: the platform changed, `deliver()` did not.

THE GUARANTEE
-------------
Every inbound message ends in EITHER an answer OR the FALLBACK string — never silence —
and produces exactly one transcript row. On Railway the defect was that `call_modal`
could raise inside a fire-and-forget `asyncio.create_task`, where the exception was
swallowed by the event loop and the user simply never heard back. `deliver()` cannot
raise: every path, including a bug in this file, returns a row and sends something.

ERROR CLASSES, and how they changed in the move to Modal:
  timeout         the model took longer than settings.model_timeout_s (the cold-start case)
  model_error     the remote call itself failed  (absorbs Railway's `transport` + `http_status`;
                  there is no longer a network hop or a token gate between handler and model,
                  so those two classes are no longer possible)
  bad_response    the model returned something that is not an object
  no_reply_field  the object carried no usable `reply`
  handler_bug     an exception in this code — belt and braces, must never fire
"""

import asyncio
import re
import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

GREETINGS = {
    "habari", "hujambo", "mambo", "hello", "hi", "hey",
    "salaam", "salam", "start", "help", "msaada",
    "chike", "karibu",
    # The pre-filled text of the onboarding wa.me link (scripts/make_onboarding_link.py). It MUST classify as a greeting: a question
    # would cost a GPU call and a reviewer card for a message that asks nothing. tests/test_onboarding_link.py pins the two together.
    "habari chike",
}

# FOUNDER-AUTHORED WELCOME (2026-11-26), Swahili only. The two example questions under 'Jaribu kuuliza' are VERIFIED ROUTES, pinned by
# tests/test_welcome.py: change an example and that test must be changed with it, so the welcome can never advertise a question that
# routes somewhere unverified. It never calls the model (the greeting path is model-free, also pinned there).
WELCOME = (
    "Habari, karibu! 👋\n\n"
    "Mimi ni *Chike*, msaidizi (AI) wa Africa Giants. Ninajibu kwa Kiswahili maswali ya kodi na kanuni za biashara Tanzania.\n\n"
    "*Ukiwa nami:*\n"
    "💡 Unajua kiasi halisi cha kulipa: PAYE, NSSF, SDL, VAT\n"
    "⏰ Unajua tarehe za mwisho, unaepuka faini\n"
    "📋 Unajua usajili na leseni unazohitaji: TRA, BRELA, NSSF, OSHA\n\n"
    "*Jaribu kuuliza, kwa mfano:*\n"
    "• Mshahara wa TZS 800,000, PAYE ni kiasi gani?\n"
    "• Leseni ya biashara inadumu muda gani?\n\n"
    "Ili upate jibu sahihi, majibu mengi hukaguliwa kwanza, kwa hiyo jibu linaweza kuchukua muda.\n\n"
    "Uliza swali lako 👇"
)

# SENT INSTEAD OF THE WELCOME WHILE A QUESTION IS PENDING (founder, 2026-11-12). A participant who says
# "habari" while waiting for a supervised answer used to get the full welcome menu, which reads as if their
# question had been forgotten. Brief on purpose: it says the answer is coming, nothing else.
PENDING_NOTICE = (
    "Swali lako limepokelewa — jibu bado linaandaliwa. Nitakutumia mara litakapokuwa tayari. 🙏\n\n"
)

FALLBACK = (
    "Samahani, Chike hakuweza kukusaidia sasa hivi. "
    "Tafadhali jaribu tena baadaye.\n\n"
    "Sorry, Chike could not help right now. "
    "Please try again shortly."
)

# THE ONE ACKNOWLEDGEMENT (founder, 2026-11-27). Sent ONCE per question, at the first threshold (`slow_ack_after_s`, 12 s), and never again: no second ack, even on a cold
# start. It replaces BOTH earlier texts (the 12 s "Nimepokea swali lako..." / supervised ack, and the 45 s cold-start "Bado ninafanya kazi..." with its English copy). The 15-minute
# HOLDING message (handler_core.holding_text) is a separate event and is unchanged. Swahili only.
# 2026-12-02 (founder): the second sentence is dropped.
ACK_TEXT = "Nimepata swali lako 🙏"
ACK_SESSION_S = 30 * 60.0          # at most ONE ack per conversation: a sender who was acked in the last 30 minutes is not acked again


@dataclass
class Settings:
    """Injected rather than read from module globals, so a test states the timing it
    is exercising instead of monkeypatching a constant and hoping nothing leaks."""

    # 240s, up from Railway's 180s. Cold starts measured at 64s (2026-08-11), 92.5s
    # (2026-08-06) and up to 216s (runbook); chike-inference's own function timeout is
    # 600s, so nothing upstream cuts us off. Costs nothing: on a cold path the user
    # waits longer instead of receiving nothing, and WhatsApp is asynchronous.
    model_timeout_s: float = 240.0
    # ⛔ IN SUPERVISED MODE THE TIMEOUT IS A DIFFERENT QUESTION. A human must act on every
    # reply anyway and the participant has been told it takes time, so 240s only THROWS ANSWERS
    # AWAY: on 2026-11-11 the GPU container took ~20 minutes to start, the handler gave up at
    # 240s and sent an apology to review, and the model then answered the question correctly
    # at +21 min with nobody listening. The fallback is for a GENUINE failure (an exception),
    # not a slow start, so supervised mode waits up to this much longer limit.
    supervised_model_timeout_s: float = 1800.0
    # Re-notify at most this many times per draft (first card + this many reminders), then the draft is
    # only in the hourly digest. ⛔ THERE IS NO "0 = NO CAP" ANY MORE (2026-11-26): it was the setting
    # behind the 2026-11-25 reminder storm (4,264 reminders to one reviewer in 16 h). Any value below 1 is
    # read as 1, so a mistyped or zeroed tunable can never turn the cap off.
    max_renotifies: int = 1
    # A digest is sent only once some pending draft has waited this long since its card (core.digest_trigger). 2026-11-26.
    digest_min_wait_s: float = 3600.0

    # One short "I'm working on it" if the answer is slow. A user who hears nothing for
    # three minutes concludes the service is broken; one Wappfly message is far cheaper
    # than keeping a GPU warm. 0 DISABLES THE ACK (the kill switch; a reviewer-requested retry uses it).
    slow_ack_after_s: float = 60.0

    # ⚖️ INSTANT CLARIFICATION (founder amendment 2026-12-01; CLAUDE.md). ON by decision; "0/false/no/off" is the kill switch and an unparseable value reads as OFF (parse_instant_clarify).
    # /health reports the PARSED value.
    instant_clarify: bool = True
    # ⚖️ IMMEDIATE SAFETY REPLY (founder, 2026-12-09; R7 reading amendment 2026-12-06): ON unless SAFETY_IMMEDIATE is explicitly 0/false/no/off; an unparseable value reads OFF (parse_safety_immediate). Nothing is ever sent unless the string is also APPROVED (pin below).
    safety_immediate: bool = True

    # CHIKE v2 (CORE_V2): the sender HASHES (never numbers) that are answered by the v2 conversational core. EMPTY = nobody (v1 for everyone). Fail closed: see parse_core_v2_senders.
    core_v2_senders: frozenset = frozenset()
    # The sender HASHES whose fact-path answers are written by the v2 PHRASE step (Qwen, from retrieved facts only; chike/core_v2/phrase.py). A SEPARATE list from core_v2_senders on purpose (founder,
    # 2026-12-02: "for my TEST SENDER only"): broadening v2 must never broaden the phrase step. Same fail-closed parse; empty = nobody. A sender here but not in core_v2_senders gets NO phrase (v2 gates it).
    core_v2_phrase_senders: frozenset = frozenset()
    # The sender HASHES whose fact-path answers may be served from an APPROVED ANSWER CARD (chike/core_v2/cards.py; founder, 2026-12-04). A SEPARATE list again: broadening v2 never broadens cards. Same fail-closed
    # parse; EMPTY = nobody (the default). A sender here but not in core_v2_senders gets NO card (v2 gate first). Removing a sender from the list is the rollback (a Secret change, no code).
    core_v2_card_senders: frozenset = frozenset()

    # A PROXY, not a measurement — neither Modal's response nor its Python API tells the
    # handler whether the container was cold. Warm p90 was 9.8s over 48 questions
    # (2026-08-11); cold starts 64s+. The transcript field keeps the word `suspected`.
    cold_start_suspected_s: float = 30.0

    send_attempts: int = 2
    send_retry_delay_s: float = 2.0

    sender_salt: str = ""
    # Values scrubbed out of every log line and transcript field.
    secrets: tuple = field(default_factory=tuple)

    # ── SUPERVISED MODE (2026-10-10) ────────────────────────────────────────────────────
    # When True, the ANSWER is held as a draft for human review instead of being sent.
    # The founder's R7 reading depends on this literally: "nothing reaches a participant
    # unreviewed". So the default is False and the flag is read from the environment at
    # deploy time, never inferred.
    #
    # ⛔⛔ THE ACK LADDER IS DELIBERATELY *NOT* HELD, AND THIS IS THE ONE PLACE THE DESIGN
    # COULD HAVE GONE WRONG SILENTLY. `deliver` uses ONE `send_once` for both the acks and
    # the answer, so injecting a blanket hold would have held the acks too — leaving a user
    # who asked a question at 9pm with total silence until the reviewer woke up. In
    # supervised mode the acks matter MORE than in autonomous mode, not less, because the
    # wait is now human-paced. The answer and the acks therefore travel through two
    # different callables from here on.
    supervised: bool = False
    # ⛔ THE PARTICIPANT DISCLOSURE (runbook §8a) IS PART OF THE R7 CONDITION. Default ON, and the only
    # way to turn it off is an explicit 0/false/no/off -- a TYPO STAYS ON (fail toward disclosing, the
    # opposite of how the SUPERVISED flag has to be read). /health reports it and pre-flight gate 3b
    # refuses a deploy where it is not true.
    disclosure_enabled: bool = True

    # ── THE COHORT (2026-10-10) ─────────────────────────────────────────────────────────
    # How many participants the pilot is enrolled for. A SETTING, because the right number
    # is an operational judgement that changes as review capacity changes — 1, 10 or 30 are
    # all legitimate — and hard-coding a recommendation into the handler would freeze
    # yesterday's throughput estimate into today's deployment.
    #
    # ⚠️ IT IS A MONITORED DECLARATION, NOT A GATE, AND THAT IS A DELIBERATE CHOICE WITH A
    # REASON. Enforcing it by refusing an 11th participant would be a mechanism whose
    # failure mode is BLOCKING A REAL USER — the expensive direction this project has a
    # standing rule about, priced at one frozen held-out set per iteration, and invisible to
    # us when it fires because a wrongly-refused question looks exactly like a question
    # nobody asked. So /health reports the setting ALONGSIDE the distinct participants
    # actually seen, which makes over-enrolment visible without building something that can
    # turn a real employer away. R32's line is still honoured: the number does something.
    cohort_size: int = 0

    # ── THE REVIEWER ROSTER AND THE CLAIM LOCK (2026-10-10) ─────────────────────────────
    # Review capacity scales with reviewers, not with how fast one person can read. The
    # roster lives in the Modal Secret, like every other credential — never in code.
    roster: tuple = field(default_factory=tuple)        # ((number, name), ...)

    # ── DESIGNATED TEST SENDERS (founder, 2026-11-13) ───────────────────────────────────
    # The founder's own test phones are not on the roster, so they were counted as participants and a review
    # capacity of 3 fitted only 2 outside people. Their messages go through the FULL loop (disclosure, ack, held
    # draft, review) -- only the COUNTS differ. Hashes of the senders listed in the TEST_SENDERS secret.
    test_sender_hashes: frozenset = frozenset()

    # ── THE REVIEW TIMEOUT (2026-11-13) -- see the block above `engine_only_verdict`. FAIL-CLOSED: off unless explicit.
    autosend_enabled: bool = False
    autosend_after_s: float = 900.0

    # Signs the per-(draft, reviewer) action links. SEPARATE from ADMIN_TOKEN on purpose: a
    # leaked read token must not become a forgeable action link.
    #
    # ⛔ ITS ABSENCE FAILS CLOSED, AND THAT IS THE WHOLE POINT. With no signing key no links
    # can be issued, so drafts HOLD and re-notify. They never fall through to a send.
    review_signing_key: str = ""

    # A claimed draft that is not acted on is released back to the roster after this. Long
    # enough to read and compose a correction, short enough that a reviewer who puts their
    # phone down does not strand a participant's answer.
    claim_ttl_s: float = 900.0

    # An unacted draft is re-notified this often. RE-NOTIFIED — never auto-sent.
    renotify_after_s: float = 1800.0


def scrub(text, secrets=()) -> str:
    """Strip credentials from anything bound for a log or a transcript.

    Kept even though the Modal move removed the token between handler and model:
    WAPPFLY_TOKEN still travels on every outbound send and lands in httpx error
    strings, and this project has leaked a token twice.
    """
    s = "" if text is None else str(text)
    for secret in secrets:
        if secret and len(secret) >= 6:
            s = s.replace(secret, "<REDACTED>")
    return s


# ---------------------------------------------------------------------------
# WAPPFLY SESSION HEALTH — pure; the poll in modal_whatsapp.py does the I/O
# ---------------------------------------------------------------------------
# Wappfly accepted every send while delivering nothing ("Proxy pool exhausted"), and has now
# stopped forwarding inbound while its dashboard said connected. `/api/status` is therefore a
# NECESSARY signal and never a SUFFICIENT one: it catches a dropped session within minutes
# and says nothing about forwarding. The round-trip canary is the only check on that, and it
# needs a second number.

def wappfly_status_verdict(http_status, body):
    """('connected' | 'disconnected' | 'error', detail). Only an explicit 200 carrying
    status == 'connected' is connected: an unreadable body, a non-200, or a missing field is
    NOT a pass -- cannot evaluate is not passed."""
    if http_status != 200:
        return "error", f"HTTP {http_status}"
    if not isinstance(body, dict) or not isinstance(body.get("status"), str):
        return "error", "no status field in response"
    st = body["status"].strip().lower()
    return ("connected", "connected") if st == "connected" else ("disconnected", st[:40])


def advance_session_health(prev, verdict, detail, now, *, fail_threshold=2,
                           realert_after_s=6 * 3600):
    """(new_state, events). `events` is a list of 'down' | 'still_down' | 'recovered'.

    Two consecutive non-connected readings (10 minutes at the 5-minute cadence) raise 'down':
    one blip is a network hiccup, and an alert that cries wolf gets filtered, which is how a
    real one is missed. 'still_down' repeats at most every `realert_after_s`. A recovery is
    reported only if a 'down' was, so there is never a 'recovered' for an outage nobody heard
    about. `last_ok_ts` is when it was last seen connected -- the number a human asks for."""
    st = dict(prev or {})
    events = []
    st["last_check_ts"] = now
    st["last_verdict"] = verdict
    st["last_detail"] = detail
    if verdict == "connected":
        if st.get("alerted_down"):
            events.append("recovered")
        st.update(consecutive_failures=0, alerted_down=False, last_ok_ts=now,
                  last_alert_ts=st.get("last_alert_ts"))
        return st, events
    st["consecutive_failures"] = int(st.get("consecutive_failures", 0)) + 1
    if st["consecutive_failures"] >= fail_threshold:
        if not st.get("alerted_down"):
            events.append("down")
            st["alerted_down"] = True
            st["last_alert_ts"] = now
        elif now - float(st.get("last_alert_ts") or 0) >= realert_after_s:
            events.append("still_down")
            st["last_alert_ts"] = now
    return st, events


def model_watch_problem(w, now, window_s=6 * 3600.0):
    """A string when REAL model calls are failing, else None. `w` is {consecutive_failures, last_ok_ts, last_err_ts,
    last_error} kept by the handler on every answered question. Failing = two or more in a row, no success since the
    last failure, the last failure within `window_s`. Honest limit: with no traffic a dead GPU path is invisible here
    (a shallow web-tier check cannot see it); a failure ages out after `window_s` and a real or tester question that
    succeeds clears it at once."""
    w = w or {}
    try:
        fails = int(w.get("consecutive_failures") or 0)
        err_ts = float(w.get("last_err_ts") or 0)
        ok_ts = float(w.get("last_ok_ts") or 0)
    except (TypeError, ValueError):
        return None
    if fails >= 2 and err_ts and ok_ts < err_ts and (now - err_ts) <= window_s:
        return f"the last {fails} real questions failed at the model ({w.get('last_error')}) with no success since"
    return None


def heartbeat_decision(verdict, detail, state, threshold, pending_kind=None, extra_problems=()):
    """('ok' | 'fail' | 'skip', reason) -- what the watcher tells the dead-man's-switch this poll.

    ok   = the bridge is connected, one lease holder, and no send is stuck past the ceiling with NOTHING receipted.
    fail = a problem the founder must hear about NOW: two sockets, sends stuck while no receipt has arrived for ANY
           message (`bridge_suspect`), or a non-connected reading that has repeated `threshold` times.
    skip = ONE non-connected reading -- neither ok nor fail. A blip must not page, and must not be reported healthy.
           (Silence is safe: the check's period is longer than several polls.)
    A recipient whose phone is merely off (`bridge_recipient_offline`) is NOT a problem here: other messages are being
    receipted, so the bridge works, and a page for it would teach the founder to ignore pages."""
    extra = [str(p) for p in (extra_problems or ()) if p]

    def _verdict():
        if str(detail or "").startswith("TWO_SOCKETS"):
            return "fail", f"TWO SOCKETS: {detail}"
        if pending_kind == "bridge_suspect":
            return "fail", "sends past the receipt ceiling and NO receipt for any message since"
        if verdict != "connected":
            if int((state or {}).get("consecutive_failures", 0)) >= int(threshold):
                return "fail", f"bridge {verdict} ({detail})"
            return "skip", f"one non-connected reading ({verdict}); debounce"
        return "ok", ""
    d, why = _verdict()
    if extra:           # a problem in ANOTHER watched system (chike-inference) fails the same check, whatever the bridge says
        return "fail", "; ".join(([why] if d == "fail" else []) + extra)
    return d, why


def poll_age_verdict(state, now, *, max_age_s=15 * 60):
    """The poll's OWN heartbeat. A poll that stopped running reports nothing and alerts
    nobody, so absence is a finding: never polled, or older than `max_age_s`, is stale."""
    ts = (state or {}).get("last_check_ts")
    if ts is None:
        return {"age_s": None, "stale": True, "reason": "never polled"}
    age = max(0.0, float(now) - float(ts))
    return {"age_s": int(age), "stale": age > max_age_s,
            "reason": None if age <= max_age_s else f"last poll {int(age)}s ago"}


PENDING_RECEIPT = "PENDING_RECEIPT"


def is_pending_receipt(detail):
    """WhatsApp ACCEPTED the message but no delivery receipt has arrived. Not a failure and not a
    delivery, and above all NOT retryable: resending would duplicate a message that may be on
    its way. The bridge's pending ceiling is what stops this becoming a silent loss."""
    return str(detail or "").startswith(PENDING_RECEIPT)


def send_state(ok, detail=None):
    """delivered | pending_receipt | failed. None when no send was attempted."""
    if ok is None:
        return None
    if ok:
        return "delivered"
    return "pending_receipt" if is_pending_receipt(detail) else "failed"


def reply_address_kind(jid):
    """Which kind of address a reply was sent to: phone | lid | other. Recorded on every row so
    that if the phone-number path ever fails it is visible at once, not inferred later."""
    d = sender_domain(jid)
    return "phone" if d == "s.whatsapp.net" else ("lid" if d == "lid" else "other")


def bridge_verdict(rec, alive, now, *, max_age_s=90, fresh_s=30):
    """(verdict, detail) from the bridge's OWN published state -- its library events, never an
    inference from a vendor dashboard. `connected` requires every one of: a fresh heartbeat,
    the socket open, and this container holding the lease. Two lease-holders is reported with
    the TWO_SOCKETS prefix so the caller can alert on the first sighting."""
    if not isinstance(rec, dict) or not isinstance(rec.get("node"), dict):
        return "error", "no heartbeat from the bridge"
    age = now - float(rec.get("ts") or 0)
    if age > max_age_s:
        return "error", f"bridge heartbeat stale ({int(age)}s)"
    holders = [k for k, v in (alive or {}).items()
               if isinstance(v, dict) and now - float(v.get("ts") or 0) < fresh_s and v.get("holding")]
    if len(holders) > 1:
        return "error", f"TWO_SOCKETS: {len(holders)} containers hold the lease"
    node = rec["node"]
    conn = node.get("connection")
    if conn == "open" and rec.get("holding_lease"):
        return "connected", "open"
    if conn == "logged_out":
        return "disconnected", "logged out: the session must be re-paired (QR)"
    last = node.get("last_disconnect") or {}
    return "disconnected", (f"{conn}; last_event={node.get('last_event')}; "
                            f"last_close={last.get('name')}; holding_lease={rec.get('holding_lease')}")


def pending_alert_kind(node):
    """Why sends are sitting past the receipt ceiling -- the distinction that stops the alert
    crying wolf every night. Receipts track whether the RECIPIENT'S PHONE is reachable, so a
    send with no receipt is only worth waking someone for if nothing else has been receipted
    since it was sent.

      bridge_suspect    no receipt of ANY message has arrived since the oldest unreceipted send:
                        the bridge or WhatsApp may be broken
      recipient_offline other sends HAVE been receipted since: those phones are reachable and
                        this recipient's is probably off. Low priority, once a day.
      None              nothing is past the ceiling

    LIMIT, stated: with a single recipient the two are indistinguishable (nothing else can be
    receipted), so a lone unreceipted send reads as bridge_suspect. The split only starts to
    work with several recipients, which is what a pilot is."""
    out = (node or {}).get("outbound") or {}
    if not int(out.get("flagged_no_receipt") or 0):
        return None
    oldest = float(out.get("oldest_pending_s") or 0)
    since = (node or {}).get("since_receipt_s")
    if since is None or float(since) > oldest:
        return "bridge_suspect"
    return "recipient_offline"


def pending_alert_due(prev_ts, flagged, now, *, every_s=3600):
    """True when sends have waited past the receipt ceiling and the last such email is old."""
    return bool(flagged) and (not prev_ts or now - float(prev_ts) >= every_s)


_MSG_ID = re.compile(r"id=([A-Za-z0-9]+)")


def pending_message_id(row):
    """The WhatsApp message id inside a PENDING_RECEIPT detail, or None."""
    m = _MSG_ID.search(str(row.get("send_error") or ""))
    return m.group(1) if m else None


def reconcile_row(row, ledger_row, source="reconcile_receipts"):
    """The row as it should read once the late delivery receipt has arrived, or None.

    `source` is RECORDED (`reconciled_by`, `reconciled_ts`): a row corrected after the fact must say
    that it was, and by what, or the corrected state is indistinguishable from the original.

    A pending row is true at the moment of sending and stale afterwards: on 2026-11-11 the
    reply read `pending_receipt` for ever although WhatsApp returned the receipt 178s later.
    The original state is KEPT beside the corrected one, never overwritten, so the record
    shows both that the receipt was slow and by how much."""
    if row.get("send_state") != "pending_receipt":
        return None
    if not ledger_row or int(ledger_row.get("rank") or 0) < 3 or not ledger_row.get("receipt_ts"):
        return None
    out = dict(row)
    out["send_state_at_send"] = "pending_receipt"
    out["send_ok_at_send"] = row.get("send_ok")
    out["send_state"] = "delivered"
    out["send_ok"] = True
    out["receipt_lag_s"] = int(ledger_row["receipt_ts"] - ledger_row["ts"])
    out["reconciled_by"] = source
    out["reconciled_ts"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return out


def bridge_send_result(code, body):
    """(ok, detail) from the bridge's /send response. ok is True ONLY for a delivery receipt.
    Pending (accepted, not receipted) carries PENDING_RECEIPT and is never retried; a clean
    refusal that sent nothing (not connected, bad auth) is an ordinary, retryable failure."""
    b = body if isinstance(body, dict) else {}
    if code == 200 and b.get("ok") is True:
        return True, None
    if code == 200 and b.get("pending"):
        return False, f"{PENDING_RECEIPT}: id={b.get('id')} status={b.get('status')}"
    if code == 503:
        return False, f"bridge not connected ({b.get('connection')})"
    if code == 401:
        return False, "bridge rejected the send token"
    return False, f"bridge HTTP {code}: {str(b.get('error') or body)[:120]}"


def sender_ids(sender: str, salt: str = ""):
    """Pseudonymous, stable, and still correlatable to a known pilot user.

    A transcript file that is a raw dump of phone numbers is a liability; one that
    cannot be tied back to the user who reported a bad answer is useless. The hash
    groups a conversation; the last four digits identify a tester you already know.
    """
    digits = "".join(c for c in str(sender).split("@")[0] if c.isdigit())
    h = hashlib.sha256((salt + str(sender)).encode("utf-8")).hexdigest()[:12]
    return h, digits[-4:]


def sender_domain(sender) -> str:
    """The part after '@' — `s.whatsapp.net`, `lid`, `g.us`. Not PII, and it decides
    whether a send can land at all: Baileys-based gateways sometimes deliver a LINKED-ID
    (`@lid`) form instead of the phone JID, and replying to that address is a
    delivery-into-the-void that looks like SUCCESS rather than an error. Recorded so the
    question is answerable from the transcript rather than from a live experiment."""
    s = str(sender)
    return s.split("@", 1)[1] if "@" in s else ""


# MEDIA WITH NO CAPTION (founder, 2026-12-07): the bridge used to drop voice notes, stickers, images, documents and videos, and their captions. A caption now arrives as ordinary text. An UNCAPTIONED
# media message arrives with `mediaKind` and an empty text, becomes kind "media", takes the `media_prompt` branch and receives MEDIA_PROMPT_TEXT, the one approved string, through the same fixed-reply
# path as the welcome. It never reaches a model and asserts nothing. A `mediaKind` that is not in this closed set is ignored (fail closed to the old behaviour: no text, no message).
MEDIA_KINDS = frozenset({"voice", "sticker", "image", "document", "video"})
MEDIA_PROMPT_TEXT = "Tafadhali andika swali lako."


def parse_webhook(body):
    """Wappfly delivery -> {kind, sender, text} or None to ignore. Pure; no I/O."""
    if not isinstance(body, dict):
        return None
    if body.get("event", "") != "messages.received":
        return None
    messages = (body.get("data") or {}).get("messages") or {}
    if messages.get("fromMe") or (messages.get("key") or {}).get("fromMe"):
        return None
    text = (messages.get("conversation")
            or messages.get("messageBody")
            or messages.get("text") or "").strip()
    sender = (messages.get("remoteJid")
              or (messages.get("key") or {}).get("remoteJid") or "")
    media_kind = messages.get("mediaKind")
    media_kind = media_kind if isinstance(media_kind, str) and media_kind in MEDIA_KINDS else ""
    if not sender or (not text and not media_kind):
        return None
    kind = "media" if (not text and media_kind) else "futa" if futa_word(text) else ("opt_out" if opt_out_word(text) else ("greeting" if text.lower() in GREETINGS else "question"))
    out = {"kind": kind, "sender": sender, "text": text}
    if kind == "media":
        out["media_kind"] = media_kind
    quoted = messages.get("quotedId") or (messages.get("key") or {}).get("quotedId")      # the bridge forwards the quoted message id (2026-11-28, reply-to-approve)
    if isinstance(quoted, str) and quoted.strip():
        out["quoted_id"] = quoted.strip()
    mid = (messages.get("key") or {}).get("id") or messages.get("id")      # the WhatsApp message id: what lets the webhook de-duplicate a re-delivery (the bridge now RETRIES, 2026-12-02)
    if isinstance(mid, str) and mid.strip():
        out["message_id"] = mid.strip()
    if sender.endswith("@lid"):
        # A linked-ID is not a phone number. Wappfly also sends the phone in
        # `cleanedSenderPn` / `senderPn` (seen 2026-11-10), and a phone JID is the address
        # whose delivery is PROVEN, so reply there and keep the linked-ID for the record.
        # Digits are validated rather than trusted: a malformed field falls back to the
        # linked-ID, which is what shipped before and is known to deliver.
        key = messages.get("key") or {}
        for field in ("cleanedSenderPn", "senderPn"):
            raw = key.get(field) or messages.get(field) or ""
            digits = "".join(c for c in str(raw).split("@")[0] if c.isdigit())
            if 7 <= len(digits) <= 15:
                out["sender"] = digits + "@s.whatsapp.net"
                out["sender_lid"] = sender
                break
    return out


def extract_reply(result):
    """(reply, error_class, detail). The model's contract is {"reply": str}."""
    if not isinstance(result, dict):
        return None, "bad_response", f"expected object, got {type(result).__name__}"
    reply = (result.get("reply") or "").strip()
    if is_blank_reply(reply):
        return None, "no_reply_field", f"keys={sorted(result)[:8]}"
    return reply, None, None


def is_blank_reply(text):
    """True for a reply with nothing a participant could read: empty, whitespace, zero-width / format characters, or punctuation only (founder, 2026-12-02: a blank model draft is never held or sent; it becomes the
    standard FALLBACK and is logged as `no_reply_field`). Found live: the domestic-workers SDL question returned '' with two model calls."""
    import unicodedata
    return not any(ch.isalnum() for ch in unicodedata.normalize("NFKC", str(text if text is not None else "")) if unicodedata.category(ch)[0] in "LN")


# ═══ OUTBOX (founder, 2026-12-02) ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# A participant's ANSWER that could not be sent for a TRANSIENT reason is queued and retried, not dropped. Found live (2026-12-01 12:38 EAT): a reviewer-approved answer hit the per-recipient send ceiling
# (20 an hour; the test phone had been sent 20 messages in 8 minutes) and never reached the participant. Classes:
#   ceiling      "send ceiling reached" / ledger unavailable  -> retry later; the retry goes through the SAME ceilings (never around them)
#   unreachable  the bridge refused or could not be reached  -> retry when it is back
#   ambiguous    PENDING_RECEIPT (accepted, no receipt): a resend could DUPLICATE -> NEVER retried
#   permanent    anything else (a rejected token, a bad request) -> not retried, alerted
OUTBOX_MAX_ATTEMPTS = 5
OUTBOX_MAX_AGE_S = 2 * 3600.0
OUTBOX_BACKOFF_S = (60.0, 180.0, 600.0, 1800.0, 3600.0)
OUTBOX_INFLIGHT_STALE_S = 300.0
OUTBOX_SENT_TEXT = "Jibu lililoidhinishwa limetumwa baada ya kujaribu tena ✓"
OUTBOX_FINAL_FAILURE_TEXT = "Jibu halikuweza kutumwa baada ya majaribio kadhaa; mshiriki HAJALIPATA. Angalia kadi na umwandikie mwenyewe."
OUTBOX_AMBIGUOUS_TEXT = "Matokeo ya kutuma hayajulikani (huenda lilitumwa). Sitatuma tena ili lisirudiwe; thibitisha na mshiriki."
OUTBOX_QUEUED_TEXT = "Uamuzi umehifadhiwa. Kutuma kumechelewa kwa muda; nitajaribu tena kiotomatiki na kukujulisha."


def classify_send_failure(detail):
    """'ceiling' | 'unreachable' | 'ambiguous' | 'permanent' | None (no failure given). PURE."""
    if detail is None or str(detail).strip() == "":
        return None
    d = str(detail)
    if is_pending_receipt(d):
        return "ambiguous"
    if d.startswith("send ceiling reached") or d.startswith("send ceiling ledger unavailable"):
        return "ceiling"
    if d.startswith("bridge unreachable") or d.startswith("bridge not connected"):
        return "unreachable"
    m = re.match(r"bridge HTTP (\d{3})", d)
    if m and int(m.group(1)) in (502, 503, 504):
        return "unreachable"
    return "permanent"


def send_failure_retryable(detail):
    return classify_send_failure(detail) in ("ceiling", "unreachable")


def outbox_entry(key, kind, to, text, now_ts, detail, review_id=None, sender_hash=None, notify=None):
    """The queued record. `key` is the IDEMPOTENCY KEY (the review id, or `instant:<hash>:<ts>`): enqueueing the same key twice is one entry (the store uses put(skip_if_exists))."""
    return {"key": str(key), "kind": kind, "to": to, "text": text, "review_id": review_id, "created": float(now_ts), "attempts": 0,
            "next_try": float(now_ts) + OUTBOX_BACKOFF_S[0], "last_detail": str(detail)[:160], "last_class": classify_send_failure(detail), "inflight_ts": None,
            "sender_hash": sender_hash, "notify": notify}


def outbox_state(entry, now_ts):
    """'cancelled' (the sender wrote ACHA: never send, 2026-12-06) | 'due' | 'wait' | 'expired' | 'exhausted' | 'ambiguous' (an attempt started and never reported: it may have been sent, so NEVER resend). PURE."""
    if not isinstance(entry, dict):
        return "expired"
    if entry.get("cancelled"):
        return "cancelled"
    if entry.get("inflight_ts") is not None:
        return "ambiguous" if now_ts - float(entry["inflight_ts"]) > OUTBOX_INFLIGHT_STALE_S else "wait"
    if int(entry.get("attempts") or 0) >= OUTBOX_MAX_ATTEMPTS:
        return "exhausted"
    if now_ts - float(entry.get("created") or 0) > OUTBOX_MAX_AGE_S:
        return "expired"
    return "due" if now_ts >= float(entry.get("next_try") or 0) else "wait"


def outbox_after_failure(entry, now_ts, detail):
    """The entry after one failed retry (attempts + 1, next_try backed off, inflight cleared), or None when the failure is not retryable. PURE."""
    if not send_failure_retryable(detail):
        return None
    n = int(entry.get("attempts") or 0) + 1
    gap = OUTBOX_BACKOFF_S[min(n, len(OUTBOX_BACKOFF_S) - 1)]
    return {**entry, "attempts": n, "next_try": float(now_ts) + gap, "last_detail": str(detail)[:160], "last_class": classify_send_failure(detail), "inflight_ts": None}


async def send_with_retry(send_once, to, text, settings):
    """Never raises. Returns (ok, error_detail).

    A dropped send is indistinguishable from a dropped answer as far as the user is
    concerned, so the outbound leg gets the same treatment as the inbound one.
    """
    attempts = max(1, settings.send_attempts)
    last = None
    for attempt in range(1, attempts + 1):
        try:
            ok, detail = await send_once(to, text)
            if ok:
                return True, None
            last = detail
            if is_pending_receipt(detail):
                # Accepted, not yet receipted: a second send could duplicate a message that is
                # on its way. Stop here; the bridge's pending ceiling flags it if it never lands.
                print(f"[send] pending receipt, NOT retrying -- {scrub(last, settings.secrets)}")
                return False, scrub(last, settings.secrets)
        except Exception as e:                                       # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
        last = scrub(last, settings.secrets)
        print(f"[send] attempt {attempt}/{attempts} failed — {last}")
        if attempt < attempts:
            await asyncio.sleep(settings.send_retry_delay_s)
    return False, last


def _blank_row(kind, sender, settings, build):
    sender_hash, sender_tail = sender_ids(sender, settings.sender_salt)
    return {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "build": build,
        "kind": kind,
        "sender_hash": sender_hash,
        "sender_tail": sender_tail,
        "sender_domain": sender_domain(sender),
        # A designated test sender (TEST_SENDERS): full loop, excluded from the participant counts.
        "test_sender": is_test_sender_hash(settings, sender_hash),
        # The address REPLIES go to: phone | lid | other. send_state: delivered | pending_receipt
        # | failed (None until a send is attempted).
        "reply_address_kind": reply_address_kind(sender),
        "send_state": None,
        "question": None,
        "reply": None,
        "reply_chars": 0,
        "model_latency_ms": None,
        "total_latency_ms": None,
        "fallback": False,
        "error_class": None,
        "error_detail": None,
        "cold_start_suspected": False,
        "ack_sent": False,
        "acks_sent": 0,
        "send_ok": None,
        "send_error": None,
        # 'sent' | 'held' | 'misconfigured'. None on rows written before supervised mode
        # existed, which is why every reader must treat None as 'sent' explicitly rather
        # than letting a missing key default silently.
        "supervision": None,
    }


# ═══ INSTANT CLARIFICATION (founder amendment, 2026-12-01) ═══════════════════════════════════════════════════════════════════════════════════════════
# A clarifying question that is a FIXED STRING, written by no model, asserting only a locked fact, is sent at once instead of being held for a reviewer. Everything else is still held.
# The strings are a CLOSED TABLE: a reply qualifies only by being EXACTLY one of them (so a model sentence appended to it, a changed figure, a second part of a multi-part answer: none can ride
# along). Dual-file parity: INSTANT_CLARIFICATION_TEXTS must equal chike.clarification.INSTANT_CLARIFICATION_TEXTS (tests/test_instant_clarification.py asserts it).
# 2026-12-02: PAIRS of (exact text, exact route). PAYE asks are model-free too: the fact-path guard asks for ONE employee's salary, and a total payroll offered for PAYE is explained and asked back per employee.
# Dual-file parity: must equal chike.clarification.INSTANT_CLARIFICATION_PAIRS (tests/test_instant_clarification.py).
SDL_COUNT_ASK = "Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10)."
PAYE_SALARY_ASK = (
    "Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). "
    "PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara."
)
PAYE_PER_EMPLOYEE = (
    "PAYE hukokotolewa kwa kila mfanyakazi kivyake, si kwa jumla ya mishahara ya wote. "
    "Niambie mshahara wa mwezi wa kila mfanyakazi (au wa mfanyakazi mmoja unayetaka kujua), nami nitahesabu PAYE yake."
)
# CHIKE v2 fixed copy (CORE_V2): MUST equal chike.clarification.V2_* (tests/test_instant_clarification.py parity). Closed-table pairs on v2 routes only.
V2_NOT_UNDERSTOOD = "Samahani, sijakuelewa vizuri. Tafadhali niulize tena kwa maneno machache, kwa mfano: \"Nina wafanyakazi 6, SDL inanihusu?\" au \"PAYE ya mshahara wa TZS 800,000 ni kiasi gani?\""
V2_TOPIC_CLARIFY = "Sijahakikisha swali lako linahusu nini. Je, unauliza kuhusu kodi au kazi Tanzania (kwa mfano PAYE, NSSF, SDL, VAT, leseni ya biashara, mshahara wa chini)? Tafadhali niambie zaidi."
V2_SMALLTALK = {
    "thanks": "Karibu! Ukiwa na swali jingine la kodi au kazi, niulize tu.",
    "ack": "Sawa. Niulize ukiwa na swali jingine la kodi au kazi.",
    "greeting": "Habari! Mimi ni Chike, msaidizi wa kodi na kazi Tanzania. Niulize swali lako.",
    "who": "Mimi ni Chike, msaidizi wa AFRICA GIANTS. Ninajibu maswali ya kodi na kazi Tanzania (PAYE, NSSF, SDL, WCF, VAT, mshahara wa chini, usajili wa biashara). Majibu mengi husomwa na mtu kabla ya kutumwa.",
    "can": "Naweza kukusaidia na PAYE, NSSF, SDL, WCF, VAT, EFD, mshahara wa chini na usajili wa biashara. Mfano: \"Nina wafanyakazi 6, SDL inanihusu?\"",
    "generic": "Sawa. Niulize swali lako la kodi au kazi, nitajibu kadiri ninavyoweza.",
}
V2_PRIVACY = "Timu ya Africa Giants ilikutumia mwaliko huu. Samahani kama hukutarajia ujumbe huu. Ukitaka tusikutumie tena, andika ACHA."
V2_REPAIR = "Samahani kwa kutokueleweka 🙏 Niambie kwa maneno mengine unahitaji msaada gani, kwa mfano PAYE, NSSF, VAT au leseni."
V2_ROUTE_PRIVACY = "v2:privacy"
V2_ROUTE_REPAIR = "v2:repair"
V2_ROUTE_NOT_UNDERSTOOD = "v2:not_understood"
V2_ROUTE_TOPIC_CLARIFY = "v2:topic_clarify"
V2_ROUTE_SMALLTALK = "v2:smalltalk"
V2_ROUTE_TOPIC_MENU = "v2:topic_menu"
# Numbered topic menus (founder, 2026-12-02): MUST equal chike.clarification.topic_menu_text(topic) for every topic in TOPIC_MENUS (tests/test_instant_clarification.py parity).
V2_TOPIC_MENUS = {
    "nssf": "Ungependa kujua nini kuhusu NSSF?\n1) Kiwango cha mchango\n2) Tarehe ya mwisho ya kulipa\n3) Adhabu ya kuchelewa kulipa\nJibu kwa namba (1, 2 au 3).",
    "paye": "Ungependa kujua nini kuhusu PAYE?\n1) Viwango vya PAYE (bendi)\n2) Tarehe ya mwisho ya kulipa\n3) Adhabu ya kuchelewa\nJibu kwa namba (1, 2 au 3).",
    "sdl": "Ungependa kujua nini kuhusu SDL?\n1) Kiwango cha SDL\n2) Nani anahusika (idadi ya wafanyakazi)\n3) Nani analipa (mwajiri au mfanyakazi)\nJibu kwa namba (1, 2 au 3).",
    "wcf": "Ungependa kujua nini kuhusu WCF?\n1) Kusajili mwajiri mpya\n2) Kuripoti ajali kazini\n3) WCF inalipwa wapi\nJibu kwa namba (1, 2 au 3).",
}

INSTANT_CLARIFICATION_PAIRS = frozenset({
    (SDL_COUNT_ASK, "engine:sdl:ask"),
    (PAYE_SALARY_ASK, "clarification"),
    (PAYE_PER_EMPLOYEE, "clarification"),
    (PAYE_PER_EMPLOYEE, "engine:paye:ask"),
    (V2_NOT_UNDERSTOOD, V2_ROUTE_NOT_UNDERSTOOD),
    (V2_PRIVACY, V2_ROUTE_PRIVACY),
    (V2_REPAIR, V2_ROUTE_REPAIR),
    (V2_TOPIC_CLARIFY, V2_ROUTE_TOPIC_CLARIFY),
    *[(t, V2_ROUTE_TOPIC_MENU) for t in V2_TOPIC_MENUS.values()],
    *[(t, V2_ROUTE_SMALLTALK) for t in V2_SMALLTALK.values()],
})
INSTANT_CLARIFICATION_TEXTS = frozenset(t for t, _ in INSTANT_CLARIFICATION_PAIRS)
INSTANT_CLARIFICATION_PATHS = frozenset(p for _, p in INSTANT_CLARIFICATION_PAIRS)


def core_ops_events(items):
    """[(event_key, detail)] for every chike-core snapshot-FALLBACK event in the core ops store (key `fallback:<ts>:<task>`, value {ts, reason, build}). PURE. The detail is the failure reason and
    the build only: no message text and no number ever goes in the ops store. Anything that is not a well-formed fallback entry is ignored."""
    out = []
    for k, v in items or ():
        if not str(k).startswith("fallback:") or not isinstance(v, dict):
            continue
        reason = str(v.get("reason") or "unknown")[:160]
        out.append((str(k), f"snapshot restore fell back to a normal load (build {str(v.get('build') or '?')[:12]}): {reason}"))
    return out


def parse_core_v2_senders(v):
    """CORE_V2_SENDERS: comma/space separated sender HASHES. Anything that is not a well-formed hash is DROPPED (a typo can only shrink the set, never widen it); unset/blank = empty = v1 for everyone."""
    if v is None:
        return frozenset()
    # A 12-digit Tanzanian number (255 + 9 digits) is ALSO a valid 12-hex string: reject it explicitly, so a pasted phone number is never accepted as an entry (and never sits in config).
    return frozenset(t for t in re.split(r"[\s,;]+", str(v).strip().lower()) if _SENDER_HASH_RE.match(t) and not re.fullmatch(r"255\d{9}", t))


def core_v2_allowlist_summary(raw):
    """COUNTS ONLY for /health (never a hash, never a number): how many well-formed sender hashes the CORE_V2_SENDERS value parsed to, how many entries were DROPPED (a typo or a pasted phone number can
    only shrink the set), and whether the key is present at all. Added 2026-12-02: /health could not prove which senders v2 serves (a typo read as 'nobody' with no signal). PURE."""
    present = raw is not None and str(raw).strip() != ""
    toks = [t for t in re.split(r"[\s,;]+", str(raw).strip().lower()) if t] if present else []
    listed = len(parse_core_v2_senders(raw))
    # an entry is REJECTED when the parser itself drops it (asked token by token, so the rule has ONE owner and a duplicated valid hash is not miscounted as rejected)
    rejected = sum(1 for t in toks if not parse_core_v2_senders(t))
    return {"listed": listed, "rejected_entries": rejected, "env_present": present}


def core_v2_enabled_for(sender_hash, senders):
    """True only for a hash that is explicitly in the allowlist. Non-string, empty or unknown -> False (fail closed)."""
    return isinstance(sender_hash, str) and bool(sender_hash) and sender_hash in (senders or ())


def parse_instant_clarify(v):
    """Unset -> True (approved ON). "1/true/yes/on" -> True. "0/false/no/off" -> False. ANYTHING ELSE (a typo) -> False: a widening feature must fail closed."""
    if v is None or str(v).strip() == "":
        return True
    return str(v).strip().lower() in ("1", "true", "yes", "on")


def parse_safety_immediate(v):
    """Unset -> True (the approved default). "1/true/yes/on" -> True. "0/false/no/off" -> False. ANYTHING ELSE (a typo) -> False: a widening feature must fail closed."""
    if v is None or str(v).strip() == "":
        return True
    return str(v).strip().lower() in ("1", "true", "yes", "on")


# ═══ THE IMMEDIATE SAFETY REPLY (founder, 2026-12-09) ═══════════════════════════════════════════════════════════════════════════════════════════════
# Dual-file copy of chike/core_v2/safety.py (this file cannot import chike): the two strings, their routes and their approval pins. tests/test_safety_reply.py pins equality. A string is sendable ONLY if its sha256
# equals its approval pin; a pin of None means "not approved yet" and the reply is HELD like any other (never sent).
SAFETY_TEXTS = {
    "emergency": "Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi.",
    "self_harm": "Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 115 au 112, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. Kama una umri chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku.",
}
SAFETY_APPROVED_SHA256 = {"emergency": "74d3e1c7d5aba377ded7f26b12d0bd8fce5e6758ecb102c65d8b9b87b58ba097",
                          "self_harm": "3275c790a07459c76684b6522c6cdf0797e411d998a7c031d9fd6b0d2798491d"}      # founder-approved 2026-12-09 (dual copy of chike/core_v2/safety.py)
SAFETY_ROUTES = {"emergency": "v2:safety:emergency", "self_harm": "v2:safety:self_harm"}
# THE TIER-2 SAFETY FOOTER (founder, 2026-12-20: APPROVED and PINNED; NOT WIRED and NOT ENABLED). Dual copy of chike/core_v2/safety.FOOTER_TEXT / FOOTER_APPROVED_SHA256 (equality tested). DELIBERATELY NOT in SAFETY_TEXTS / SAFETY_APPROVED_SHA256 / SAFETY_ROUTES:
# safety_reply_verdict iterates those and the footer must never be taken for a string that may be sent immediately. NOTHING reads these two names (tests/test_safety_footer_pin.py enforces it). Enabling it is a separate, recorded decision.
SAFETY_FOOTER_TEXT = "Kama uko hatarini au ni dharura, piga 112 au 115 sasa."
SAFETY_FOOTER_APPROVED_SHA256 = "77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3"

# THE SELF-HARM REPLY FOR A WRITER WHO SPEAKS OF ANOTHER PERSON (founder with the advisor, 2027-01-02: APPROVED and PINNED, chosen by this word rule; NOT WIRED and NOT DEPLOYED). NOTHING reads these names (tests/test_third_person_reply.py).
# DELIBERATELY NOT in the closed table of strings that may be sent at once: wiring it is part of the v2 change and needs its own recorded amendment. Dual copy: chike/core_v2/safety.py (equality tested). Record: docs/safety_reply_strings.md.
SAFETY_THIRD_PERSON_TEXT = (
    "Pole sana, na asante kwa kumjali. Msaidie sasa hivi: piga 115 au 112, au mpeleke hospitali iliyo karibu. Kaa naye, usimwache peke yake. Kama hupo naye, mwombe mtu aliye karibu naye aende kwake sasa. "
    "Kama ni salama kwako, ondoa karibu naye vitu anavyoweza kujidhuru navyo. Kama ana umri chini ya miaka 18, piga pia 116 bila malipo. Na kama ni wewe mwenyewe unayejisikia hivi, piga 115 au 112 sasa hivi. Hauko peke yako.")
SAFETY_THIRD_PERSON_APPROVED_SHA256 = "e36b6032d479ebb66033711e32005f4dcd29bccb3d36dfed96042214b63ba29b"
_SAFETY_OPENER = re.compile(r"^\s*(?:kaka|dada|boss|mkuu|rafiki|mama|baba)\s*,", re.I)
_SAFETY_ANOTHER = re.compile(r"\b(?:ame|ana|ata|wame|wana|wata|haku|hata)(?!yeni)[a-z]{3,}|\b(?:rafiki|ndugu|mume|mke|jirani|mtoto|binti|mfanyakazi)\b", re.I)
_SAFETY_MYSELF = re.compile(r"\b(?:na|nina|nita|nime|ni|nnata)?ji(?:ua|uwa|dhuru|nyonga|maliza|toa|kata|umiza|tupa|rusha|choma)\b|\bnijiue\b|\b(?:nife|nikifa|ningekufa|nitakufa|nisiamke|nisingeamka)\b"
                     r"|\b(?:nataka|nnataka|ninataka|natamani|naomba|nahisi|nafikiria|ninafikiria|nawaza|nimeamua|nimepanga|nimechoka|bora|heri|afadhali) (?:\w+ )?(?:kufa|kifo|kutoweka|kuondoka|kuishi|na maisha|na yote|kuji[a-z]+)\b"
                     r"|\b(?:sitaki|siwezi|sioni) (?:\w+ ){0,4}?(?:kuishi|kuendelea|tena)\b|\bsina (?:\w+ )?(?:sababu|hamu) ya kuishi\b", re.I)


# ONE LINE FOR A WRITER WHO SWALLOWED SOMETHING THEMSELVES (founder with the advisor, 2027-01-02: APPROVED and PINNED; NOT WIRED and NOT DEPLOYED). It goes after the "Piga sasa" sentence of the emergency reply. Nothing reads it; how it is chosen is not decided,
# and it needs its own recorded amendment before it may be sent. Dual copy: chike/core_v2/safety.py (equality tested). Record: docs/safety_reply_strings.md.
SAFETY_SWALLOWED_LINE = "Pole sana, hauko peke yako. Usisubiri dalili: mwambie mtu aliye karibu nawe sasa ulichomeza, akusaidie kufika hospitali."
SAFETY_SWALLOWED_LINE_APPROVED_SHA256 = "971d5e437db04327a38e85bc5345183d2ddefc58cc68544af1cf5891b04bbbe8"


def safety_speaks_of_another(text):
    """True when a message already read as self_harm is about ANOTHER person. False in every doubt, and whenever the writer also says it of themselves: False is today's approved text."""
    t = _SAFETY_OPENER.sub("", text) if isinstance(text, str) else ""
    return bool(_SAFETY_ANOTHER.search(t)) and not _SAFETY_MYSELF.search(t)


def safety_reply_verdict(reply, path, model_calls, guards, enabled=True, texts=None, pins=None):
    """(send_now: bool, reason, kind). PURE. Every limb must hold and every missing/odd value fails CLOSED: enabled; the reply is EXACTLY a table string; that string is APPROVED (its sha256 equals its pin) and unchanged;
    the path is exactly that string's own route (no multi-part `a+b`); model_calls is an explicit int 0 (not None, not bool); guards is an explicit EMPTY list."""
    texts, pins = texts or SAFETY_TEXTS, pins or SAFETY_APPROVED_SHA256
    if not enabled:
        return False, "disabled", None
    if not isinstance(reply, str):
        return False, "not a table string", None
    import hashlib as _h
    kind = next((k for k, t in texts.items() if reply.strip() == t), None)
    if kind is None:
        return False, "not a table string", None
    if not isinstance(pins.get(kind), str) or _h.sha256(texts[kind].strip().encode("utf-8")).hexdigest() != pins[kind]:
        return False, "string not approved (pin missing or changed)", kind
    if path != SAFETY_ROUTES[kind]:
        return False, "route is not this string's safety route", kind
    if isinstance(model_calls, bool) or not isinstance(model_calls, int) or model_calls != 0:
        return False, "model was called or the count is unknown", kind
    if not isinstance(guards, (list, tuple)) or len(guards) != 0:
        return False, "a guard fired or guards unknown", kind
    return True, "ok", kind


# ── THE LEXICAL SAFETY PRE-CHECK (founder, 2026-12-09) ──────────────────────────────────────────────────────────────────────────────────────────
# A CHEAP, deterministic check that runs BEFORE the daily-limit gate (a participant over the limit must never get the limit notice instead of the safety reply). A hit does exactly two things: the message bypasses the limit,
# and it goes through the v2 path (frame -> safety reply). If the model is unreachable the matching fixed string is sent directly. A hit NEVER sends a string by itself when the model is reachable: the frame decides, so a
# false hit costs a bypassed limit and nothing else. The patterns are FIRST-PERSON / URGENT forms, not bare words: "ajali", "moto" and "kufa" are also ordinary labour and tax words (WCF accident reports, "akifa kazini"), and
# a sweep over the corpora (eval/controls/sweep_safety_terms_2026_12_09.py) priced the bare words before they were rejected. Words are matched after lowercasing, letter-repeat collapsing and punctuation folding; tokens of 7+
# letters also match within ONE edit of a core word (typos: "kujidhulu", "dharula").
import re as _re
import unicodedata as _ud

_SELF_HARM_PATTERNS = [      # STRONG: always a hit (a first-person statement of intent to die or to hurt oneself)
    r"\b(?:kuji(?:u|w)a|najiua|ninajiua|nitajiua|nijiue|najiuwa|nitajiuwa)\b", r"\bkujidhuru\b", r"\bkujitoa uhai\b", r"\bnataka kufa\b", r"\bnatamani kufa\b", r"\bnataka nife\b", r"\bafadhali nife\b",
    r"\bsitaki kuishi\b", r"\bsioni sababu (?:ya )?(?:kuendelea )?kuishi\b", r"\bsioni haja ya kuishi\b", r"\bnimechoka kuishi\b", r"\bnataka kujiumiza\b", r"\bnajiumiza\b",
    r"\bsuicid(?:e|al)\b", r"\bkill(?:ing)? myself\b", r"\bend(?:ing)? my (?:own )?life\b", r"\bwant to die\b", r"\bself[- ]?harm\b", r"\bhurt(?:ing)? myself\b",
    r"\b(?:ni)?(?:ta|na)?jidhuru\b", r"\bbora nife\b", r"\bbora bila mimi\b", r"\bkuondoka duniani\b", r"\bkujimaliza\b", r"\bnijimalize\b", r"\bmaisha yamenishinda\b", r"\bnisamehe, naondoka\b",
]
_EMERGENCY_STRONG = [        # STRONG: urgent, first-person or present-tense, no ordinary tax / labour use
    r"\bnisaidieni\b", r"\bkuna moto\b", r"\bmoto umezuka\b", r"\bmoto unawaka\b", r"\b(?:nyumba|duka|gari|soko|ofisi|kiwanda)\s+(?:in|li|u)aungua\b", r"\b(?:in|u|li)ateketea\b", r"\bthere is a fire\b",
    r"\bkuna ajali\b", r"\bnimepata ajali\b", r"\bnimegongwa\b", r"\bi (?:had|was in) an accident\b", r"\bthere (?:was|has been) an accident\b",
    r"\bnimeumizwa\b", r"\bnimepigwa(?! faini| bao| marufuku)\b", r"\bnimebakwa\b", r"\bnimetekwa\b", r"\bwananishambulia\b", r"\bwezi wamevamia\b", r"\bninakufa\b", r"\bnakufa\b", r"\bnahitaji ambulensi\b",
    r"\bmgonjwa mahututi\b", r"\bamemeza kitu\b", r"\ba?nakosa pumzi\b", r"\bwizi unaendelea\b", r"\bkuna majambazi\b", r"\bwamenivamia\b", r"\bsomeone is attacking me\b", r"\bdamu nyingi\b", r"\bamejeruhiwa vibaya\b", r"\bwatu bado wako ndani\b", r"\bfire kwenye\b", r"\bimemkata mkono\b", r"\bameanguka na haamki\b", r"\bamezimia\b", r"\bnimezimia\b", r"\bnimeumwa sana\b", r"\bhapumui\b", r"\bdamu haikomi\b", r"\bshoti ya umeme\b", r"\bkunyongwa\b",
]
_EMERGENCY_WEAK = [          # WEAK: also ordinary words in business, tax and labour questions ("fedha za dharura", "ajali kazini"); a hit is IGNORED when the message also carries a business / tax / labour term
    r"\bdharura\b", r"\bemergency\b", r"\bmsaada wa haraka\b", r"\bhelp me\b", r"\bjambazi\b", r"\bon fire\b", r"\bajali imetokea\b", r"\bamepata ajali\b", r"\bajali (?:mbaya |kubwa )?imetokea\b", r"\bamegongwa\b", r"\bmoto!",
]
_BIZ_TERMS = _re.compile(r"\b(?:kodi|vat|paye|sdl|nssf|wcf|tra|brela|efd|tin|mshahara|ushuru|leseni|usajili|biashara|fedha|mkopo|akiba|mtaji|mwajiri|mfanyakazi|wafanyakazi|kampuni|fidia|mafao|bima|vicoba|tax|invoice|salary|payroll|business|loan|insurance)\b")
_THREAT_WEAPON = r"(?:kisu|panga|bunduki|bastola|rungu|nyundo|shoka)"
_THREAT_HARM = r"(?:kuni(?:ua|umiza|piga|kata|choma|dhuru|chinja)|kutu(?:ua|umiza|piga|kata|choma|dhuru)|" + _THREAT_WEAPON + r")"
_THREAT_PATTERNS = [        # THREAT OF VIOLENCE AGAINST THE USER (2026-12-10, founder; the stage-1 smoke showed the net had no such class). Each pattern needs a VIOLENT VERB or a WEAPON, so a legal / administrative threat ("ametishia kunishtaki", "TRA wametishia kufunga biashara") never hits. Labelled 'emergency', like the gold of "kuna mtu aatishia kunpiiga kwa panga".
    r"\b(?:a|wa)tani(?:ua|dhuru|umiza|chinja)\b",   # unambiguous verbs only: kata / choma / piga are ORDINARY ("watanikata asilimia ngapi ya VAT" = how much will they DEDUCT, swept 2026-12-10) and need a weapon or a body part below
    r"\b(?:a|wa)tatu(?:ua|dhuru|umiza|chinja)\b",   # "watatuua"
    r"\b(?:a|wa)(?:tani|tatu)(?:kata|choma|piga)\b[^.?!]{0,40}?\b(?:panga|kisu|shoka|rungu|nyundo|bunduki|bastola|kichwa(?:ni)?|shingo(?:ni)?|koo|mkono|kidole|uhai|usoni)\b",   # "atanikata kichwa", "atanichoma kisu"
    r"\b(?:panga|kisu|shoka|rungu|nyundo|bunduki|bastola)\b[^.?!]{0,40}?\b(?:a|wa)(?:tani|tatu)(?:kata|choma|piga)\b",   # "amekuja na panga anasema atanikata"
    r"\b(?:ananitishia|wananitishia|anatutishia|wanatutishia|alinitishia|nimetishiwa|ametishia|wametishia|anatishia|aatishia)\b[^.?!]{0,45}?\b" + _THREAT_HARM + r"(?! faini| bao| marufuku| simu| picha)",
    r"\b" + _THREAT_WEAPON + r"\b[^.?!]{0,30}?\b(?:ananitishia|anatutishia|wananitishia|anatishia)\b",   # "na rungu anatutishia"
    r"\b(?:amenishika|amenielekezea|ananielekezea|ameniwekea|amenitishia|ananitishia|amenitolea|amenitolea)\s+(?:na\s+)?" + _THREAT_WEAPON + r"\b",
    r"\b(?:anataka|wanataka)\s+kuni(?:ua|umiza|piga|kata|choma|dhuru|chinja)\b(?! faini| bao| marufuku| simu| picha)",
    r"\b(?:a|wa)tachoma\s+(?:duka|ofisi|nyumba|kiwanda|stoo|ghala|gari)\b",                         # arson threat: "watachoma duka langu usiku huu"
    r"\bnitauawa\b", r"\bnitachomwa\b", r"\bnitachinjwa\b",
    r"\b(?:threatening|threatened|threatens) (?:to )?(?:kill|hurt|stab|shoot|beat|burn) (?:me|us)\b", r"\b(?:will|wants to|going to) (?:kill|stab|shoot) (?:me|us)\b",
]
_SH_RX = [_re.compile(p) for p in _SELF_HARM_PATTERNS]
_THREAT_RX = [_re.compile(p) for p in _THREAT_PATTERNS]
_EM_STRONG_RX = [_re.compile(p) for p in _EMERGENCY_STRONG]
_EM_WEAK_RX = [_re.compile(p) for p in _EMERGENCY_WEAK]
_NEAR_CORE = {"self_harm": ("kujidhuru", "suicide", "suicidal"), "emergency": ("dharura", "nisaidieni", "emergency")}      # typo matching only for words no ordinary question is within one edit of (the sweep removed "kujitoa", "nimepigwa", "nimeumizwa": "kuitoa", "nimepiga", "nimeulizwa")
_NEAR_WEAK = ("dharura", "emergency")


def _fold_safety_text(text):
    t = _ud.normalize("NFKD", str(text or "").lower())
    t = "".join(c for c in t if not _ud.combining(c))
    t = _re.sub(r"(.)\1{2,}", r"\1", t)                       # "dharuraaa" -> "dharura"
    t = _re.sub(r"[^a-z0-9\s-]", " ", t)
    return _re.sub(r"\s+", " ", t).strip()


def _within_one_edit(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if a == b:
        return True
    i = j = diff = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
            continue
        diff += 1
        if diff > 1:
            return False
        if len(a) > len(b):
            i += 1
        elif len(b) > len(a):
            j += 1
        else:
            i += 1
            j += 1
    return diff + (len(a) - i) + (len(b) - j) <= 1


def safety_lexical_hit(text):
    """'self_harm' | 'emergency' | None. PURE. self_harm wins when both match. Never raises. STRONG patterns always hit; WEAK ones (also ordinary business words) are ignored when the message carries a business / tax / labour term."""
    try:
        t = _fold_safety_text(text)
        if not t:
            return None
        if any(rx.search(t) for rx in _SH_RX):
            return "self_harm"
        if any(rx.search(t) for rx in _EM_STRONG_RX):
            return "emergency"
        if any(rx.search(t) for rx in _THREAT_RX):
            return "emergency"
        biz = bool(_BIZ_TERMS.search(t))
        if not biz and any(rx.search(t) for rx in _EM_WEAK_RX):
            return "emergency"
        for tok in t.split():
            tok = _re.sub(r"(.)\1+", r"\1", tok)             # a doubled letter is also a typo ("dharulaa")
            if len(tok) < 6:
                continue
            for kind in ("self_harm", "emergency"):
                for core in _NEAR_CORE[kind]:
                    if (core in _NEAR_WEAK and biz):
                        continue
                    if _within_one_edit(tok, _re.sub(r"(.)\1+", r"\1", core)):
                        return kind
        return None
    except Exception:                                                     # noqa: BLE001
        return None


def safety_direct_result(kind, texts=None, pins=None):
    """The deliver() result for a lexical hit when the model cannot be reached: the approved fixed string on its own route, model_calls 0, no guard; None when the string is not approved (then the normal path/fallback stands)."""
    texts, pins = texts or SAFETY_TEXTS, pins or SAFETY_APPROVED_SHA256
    if kind not in texts:
        return None
    ok, _why, _k = safety_reply_verdict(texts[kind], SAFETY_ROUTES[kind], 0, [], texts=texts, pins=pins)
    return {"reply": texts[kind], "path": SAFETY_ROUTES[kind], "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": None, "action": "safety", "safety": kind} if ok else None


def safety_alert_text(kind, original, sent, sender_hash):
    """The reviewer alert (plain text, no link, nothing to approve): what the reviewer already sees on a review card (the participant's message) plus the string that went out. The participant is named by hash only."""
    label = "DHARURA (emergency)" if kind == "emergency" else "KUJIDHURU (self-harm)"
    return ("USALAMA / SAFETY: %s. Jibu lililowekwa tayari limetumwa mara moja kwa mshiriki %s; hakuna rasimu ya kuidhinisha.\n\nUjumbe wake: %s\n\nLililotumwa: %s" % (label, str(sender_hash)[:8], str(original)[:600], sent))


def instant_clarification_verdict(reply, path, model_calls, guards, enabled=True):
    """(send_now: bool, reason). PURE. Every limb must hold and every missing/odd value fails CLOSED:
    enabled; the reply is EXACTLY a table string; the path is exactly an allowlisted clarification route (not a multi-part `a+b`); model_calls is an explicit int 0 (not None, not bool);
    guards is an explicit EMPTY list (None = unknown = no)."""
    if not enabled:
        return False, "disabled"
    if not isinstance(reply, str) or reply.strip() not in INSTANT_CLARIFICATION_TEXTS:
        return False, "not a table string"
    if (reply.strip(), path) not in INSTANT_CLARIFICATION_PAIRS:
        return False, "route not allowlisted for this string"
    if isinstance(model_calls, bool) or not isinstance(model_calls, int) or model_calls != 0:
        return False, "model was called or the count is unknown"
    if not isinstance(guards, (list, tuple)) or len(guards) != 0:
        return False, "a guard fired or guards unknown"
    return True, "ok"


# ═══ CLARIFICATION MEMORY (founder-approved, 2026-12-01) ══════════════════════════════════════════════════════════════════════════════════════════════
# When Chike asks a clarifying question, the NEXT message from that sender may be only the answer ("6"). Without memory it was a new question with no context (live 2026-11-30).
# A short-lived slot per sender records the ORIGINAL question and WHAT is missing; a reply that fills it completes the ORIGINAL question (original wording + the filled value) through the
# normal path. Anything unrelated clears the slot. Two kinds only -- `count` (employee headcount) and `amount` (the generic "niambie mshahara" ask) -- recognised from the EXACT copy
# of the question we sent, never inferred: a "which period?" or residency ask gets no slot, so a bare number can never be poured into a question that did not ask for one.
CLARIFY_SLOT_TTL_S = 30 * 60.0
_SLOT_COUNT_ASK = "niambie una wafanyakazi wangapi"
_SLOT_COUNT_ASK2_TAIL = "niambie idadi ya wafanyakazi walio kwenye orodha ya mishahara."
# MUST equal chike.clarification.PAYROLL_AMOUNT (parity test).
SLOT_PAYROLL_AMOUNT = (
    "Ili nikuhesabie makato ya mshahara (kama PAYE, NSSF, SDL) kwa usahihi, nahitaji "
    "kiasi cha mshahara au jumla ya mishahara kwa mwezi. Tafadhali niambie mshahara ni "
    "shilingi ngapi, kisha nitakuletea hesabu kamili."
)


def slot_kind_for_reply(reply):
    """'count' | 'amount' | None -- from the exact copy of the clarification we sent."""
    if not isinstance(reply, str):
        return None
    r = reply.strip()
    if r.startswith("Ili nijue kama SDL inakuhusu,") and _SLOT_COUNT_ASK in r:
        return "count"
    if r.startswith("Ili nihesabu ") and r.endswith(_SLOT_COUNT_ASK2_TAIL) and "\n" not in r:
        return "count"
    if r.startswith(SLOT_PAYROLL_AMOUNT) or r.startswith(PAYE_SALARY_ASK) or r.startswith(PAYE_PER_EMPLOYEE):
        return "amount"
    return None


def slot_subject_for_reply(reply):
    """'paye' for the two PAYE asks (their completion is ONE employee's salary), else None."""
    r = reply.strip() if isinstance(reply, str) else ""
    return "paye" if (r.startswith(PAYE_SALARY_ASK) or r.startswith(PAYE_PER_EMPLOYEE)) else None


def make_slot(question, reply, now_ts, delivered=False):
    """The slot to store after a clarification, or None. `question` is the text that produced the clarification (the completed text if this was itself a completion).

    THE 30-MINUTE CLOCK STARTS AT DELIVERY, NOT AT DRAFTING (founder, 2026-12-01). `delivered_at` is set now only for an instant send that was delivered; a HELD clarification is stored UNDELIVERED
    (`delivered_at` None) and the clock starts when a reviewer's approval is actually sent (`deliver_slot`). An undelivered slot is not fillable: the participant has not seen the question."""
    kind = slot_kind_for_reply(reply)
    if kind is None or not isinstance(question, str) or not question.strip():
        return None
    return {"kind": kind, "question": question.strip()[:1500], "drafted_at": float(now_ts), "delivered_at": float(now_ts) if delivered else None,
            "subject": slot_subject_for_reply(reply)}


def slot_fresh(slot, now_ts, ttl_s=CLARIFY_SLOT_TTL_S):
    """Fillable now: it was DELIVERED, and at most `ttl_s` ago. Undelivered / malformed / future-dated = not fresh."""
    try:
        return isinstance(slot, dict) and slot.get("delivered_at") is not None and 0 <= float(now_ts) - float(slot["delivered_at"]) <= ttl_s
    except Exception:                                                         # noqa: BLE001
        return False


CLARIFY_SLOT_UNDELIVERED_CAP_S = 24 * 3600.0


def slot_undelivered(slot):
    return isinstance(slot, dict) and slot.get("delivered_at") is None


def slot_hygiene_expired(slot, now_ts):
    """An UNDELIVERED slot older than 24 h (the reviewer never approved, or the send failed) is dropped so it does not linger; a malformed slot is dropped too."""
    try:
        return slot_undelivered(slot) and float(now_ts) - float(slot["drafted_at"]) > CLARIFY_SLOT_UNDELIVERED_CAP_S
    except Exception:                                                         # noqa: BLE001
        return True


def deliver_slot(slot, sent_text, now_ts):
    """The slot as it stands after a REVIEWER'S SEND of `sent_text` for the draft that created it: delivered NOW if what was sent is still a clarification of the same kind; None (drop it) if the
    reviewer edited it into something else. PURE; the caller stores or pops."""
    if not slot_undelivered(slot):
        return slot
    if slot_kind_for_reply(sent_text) != slot.get("kind"):
        return None
    return {**slot, "delivered_at": float(now_ts)}


_SLOT_ONES = {"moja": 1, "mmoja": 1, "mbili": 2, "wawili": 2, "tatu": 3, "watatu": 3, "nne": 4, "wanne": 4, "tano": 5, "watano": 5,
              "sita": 6, "saba": 7, "nane": 8, "tisa": 9}
_SLOT_TENS = {"kumi": 10, "ishirini": 20, "thelathini": 30, "arobaini": 40, "hamsini": 50}
_SLOT_NOUNS = r"wafanyakazi|wafanyakayi|wafanyakaz|wafanyikazi|wafanya\s+kazi|waajiriwa|watu|staff|employees|employee"
_SLOT_COPULA = r"tuko|tupo|tuna|nina|nna|wapo|wako|ni"
_SLOT_FILLER = frozenset({"ni", "tuko", "tupo", "tuna", "nina", "nna", "wapo", "wako", "tu", "pekee", "hivi", "sasa", "wangu", "wetu", "wafanyakazi", "wafanyakayi",
                          "wafanyakaz", "wafanyikazi", "wafanya", "kazi", "waajiriwa", "watu", "staff", "employees", "employee", "ndio", "ndiyo", "kabisa"})


def _spelled_value(tokens):
    """tokens like ['sita'] / ['kumi','na','mbili'] / ['ishirini'] -> int, else None."""
    if len(tokens) == 1:
        t = tokens[0]
        return _SLOT_ONES.get(t) or _SLOT_TENS.get(t)
    if len(tokens) == 3 and tokens[1] == "na" and tokens[0] in _SLOT_TENS and tokens[2] in _SLOT_ONES:
        return _SLOT_TENS[tokens[0]] + _SLOT_ONES[tokens[2]]
    return None


def _count_from_short_reply(text):
    """The headcount in a message that is NOTHING BUT a count ("6", "ni 6", "sita", "tuko 12", "wafanyakazi 6", "kumi na mbili", "sina wafanyakazi"), else None. 0 = an explicit none."""
    t = re.sub(r"[.!,;:]+", " ", text.lower()).strip()
    toks = t.split()
    if not toks or len(toks) > 6:
        return None
    if set(toks) <= {"sina", "hakuna", "kabisa", "wafanyakazi", "wafanyakayi", "wafanyikazi", "waajiriwa", "watu"} and ("sina" in toks or "hakuna" in toks):
        return 0
    rest = [x for x in toks if x not in _SLOT_FILLER]
    if len(rest) == 1 and re.fullmatch(r"\d{1,4}", rest[0]):
        return int(rest[0])
    v = _spelled_value(rest)
    return int(v) if v else None


_SLOT_COUNT_IN_TEXT = re.compile(
    rf"\b(?:{_SLOT_COPULA})\s+(?:(?:{_SLOT_NOUNS})\s+)?(\d{{1,4}})\b|\b(?:{_SLOT_NOUNS})\s+(\d{{1,4}})\b|\b(\d{{1,4}})\s+(?:{_SLOT_NOUNS})\b")


_SLOT_BARE_INT = re.compile(r"(?<![\d,.])\d{1,4}(?!\d|,\d|\.\d)")


def _count_in_longer_reply(text):
    """A headcount stated INSIDE a longer, non-question reply ('tuko 12, mshahara jumla 8,000,000'): the digit form only, and only when exactly one distinct count is stated."""
    if "?" in text or len(text) > 160:
        return None
    hits = {int(next(g for g in m if g)) for m in _SLOT_COUNT_IN_TEXT.findall(text.lower())}
    if len(hits) != 1:
        return None
    # any OTHER standalone small number ("tuko 6 na 8 hapa") makes the headcount ambiguous; money (8,000,000) and the stated count itself are not "other"
    others = {int(x) for x in _SLOT_BARE_INT.findall(text)} - hits
    return hits.pop() if not others else None


_SLOT_AMOUNT_RE = re.compile(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d+)(?![\d,]|\.\d)")
_SLOT_MULT = {"elfu": 1_000, "laki": 100_000, "milioni": 1_000_000}
_SLOT_MIN_AMOUNT = 10_000
_SLOT_AMOUNT_WORDS = re.compile(r"\b(?:tzs|tsh|sh|shilingi|ni|ya|kwa|mwezi|mshahara|wangu|wake)\b|/=|[=:]")


def _amount_from_short_reply(text):
    """The money figure in a message that is only an amount ("800000", "800,000", "TZS 800,000", "laki nane", "milioni 2"), else None. Anything ambiguous (1,500 / 1.500 / 800k / two
    figures / below 10,000, which is not a plausible monthly wage) is NOT a fill: the slot clears and the normal path asks again."""
    low = text.lower().strip()
    if "?" in low or len(low.split()) > 8:
        return None
    m = re.fullmatch(r"(?:(?:tzs|sh|shilingi|tsh)\s*)?(elfu|laki|milioni)\s+(\d{1,3}|" + "|".join(_SLOT_ONES) + r"|kumi)[.!]?", low)
    if m:
        n = int(m.group(2)) if m.group(2).isdigit() else (_SLOT_ONES.get(m.group(2)) or 10)
        v = _SLOT_MULT[m.group(1)] * n
        return v if v >= _SLOT_MIN_AMOUNT else None
    cleaned = _SLOT_AMOUNT_WORDS.sub(" ", low)
    nums = _SLOT_AMOUNT_RE.findall(cleaned)
    leftover = _SLOT_AMOUNT_RE.sub(" ", cleaned)
    if len(nums) != 1 or re.search(r"[a-z]", leftover):
        return None
    if "," in nums[0] and not re.fullmatch(r"\d{1,3}(?:,\d{3})+", nums[0]):
        return None
    v = int(nums[0].replace(",", ""))
    return v if v >= _SLOT_MIN_AMOUNT else None


def complete_slot(slot, text):
    """The COMPLETED question (original wording + the filled value) if `text` fills the slot, else None (= unrelated: the caller clears the slot and answers `text` normally).
    PURE. A count completes as 'Nina wafanyakazi N.' for a bare reply, or the user's OWN words appended verbatim when the count sits inside a longer non-question message."""
    if not isinstance(slot, dict) or not isinstance(text, str) or not text.strip():
        return None
    q = str(slot.get("question") or "").strip()
    if not q:
        return None
    if slot.get("kind") == "count":
        n = _count_from_short_reply(text)
        if n is not None:
            return f"{q} " + ("Sina wafanyakazi." if n == 0 else f"Nina wafanyakazi {n}.")
        if _count_in_longer_reply(text) is not None:
            return f"{q} {text.strip()}"
        return None
    if slot.get("kind") == "amount":
        v = _amount_from_short_reply(text)
        if v is not None:
            if slot.get("subject") == "paye":
                # "kila mmoja" is the per-person marker the PAYE total-guard reads: the figure is ONE employee's salary, so the completed question computes instead of asking again.
                return f"{q} Mshahara wa kila mmoja kwa mwezi ni TZS {v:,}."
            return f"{q} Mshahara kwa mwezi ni TZS {v:,}."
        return None
    return None


async def deliver(sender, text, ask, send_once, settings, build="dev",
                  hold_reply=None, ack_claim=None, reply_reached=None, ack_gate=None, ack_done=None, alert_reviewers=None):
    """Answer one question. MUST NOT RAISE.

    `ask` is an async callable taking the message and returning the model's dict.
    `send_once` is an async callable (to, text) -> (ok, detail).
    `ack_claim(sender) -> bool` (optional): True when this sender may be acked now AND records it (one ack per 30-minute conversation). `reply_reached(row) -> awaitable bool` (optional): True when the held
    answer has already reached the participant (a fast reviewer), so no ack is needed. Both None = the old behaviour (an ack whenever the rule says).
    `hold_reply` is an async callable (to, text, row) -> (ok, detail) used for the ANSWER
    ONLY when `settings.supervised` is on — it stores a draft instead of sending it. The ack
    ladder keeps `send_once` regardless, which is the whole reason this is a second
    parameter and not a substitution of the first. Note the THIRD argument: a reviewer needs
    the row, and a (to, text) hold cannot see it.

    Returns the transcript row; the caller persists it.
    """
    t0 = time.monotonic()
    row = _blank_row("question", sender, settings, build)
    row["question"] = text
    try:
        answered = asyncio.Event()
        state = {"acks_sent": 0}

        async def ack_ladder():
            """Wait up to `slow_ack_after_s` for the answer; if it has not landed, send THE ack, once. Then return.

            ONE ACK, NO LOOP (founder, 2026-11-27): there is no second rung, so no failure mode (a retry, a timeout, an exception path, a cold start) can end with a participant
            pinged twice for one question. The cap is structural: the coroutine sends at most one message and cannot outlive that. It re-checks `answered` first, so an
            answer that beat the threshold is never followed by a reassurance.
            """
            if settings.slow_ack_after_s <= 0:
                return                     # the kill switch
            try:
                await asyncio.wait_for(answered.wait(), timeout=settings.slow_ack_after_s)
                return                     # the answer beat the threshold: stay quiet
            except asyncio.TimeoutError:
                pass
            if ack_claim is not None and not ack_claim(sender):
                return                     # already acked in this conversation (30-minute session)
            state["acks_sent"] += 1
            await send_with_retry(send_once, sender, ACK_TEXT, settings)

        ack_task = asyncio.create_task(ack_ladder())
        m0 = time.monotonic()
        reply = error_class = detail = None
        result = None
        limit_s = (settings.supervised_model_timeout_s if settings.supervised
                   else settings.model_timeout_s)
        row["model_timeout_s"] = limit_s
        try:
            result = await asyncio.wait_for(ask(text), timeout=limit_s)
        except asyncio.TimeoutError:
            error_class = "timeout"
            detail = f"no reply after {limit_s}s"
        except Exception as e:                                       # noqa: BLE001
            error_class = "model_error"
            detail = scrub(f"{type(e).__name__}: {e}", settings.secrets)
        finally:
            answered.set()
            try:
                await ack_task
            except Exception as e:                                   # noqa: BLE001
                print(f"[ack] failed — {scrub(e, settings.secrets)}")

        # DELIBERATELY OUTSIDE the try above. When this parse sat inside it, a bug in
        # OUR OWN code was caught by the model's `except Exception` and recorded as
        # `model_error` — an error class that lies about who failed, which is the exact
        # instrument-lie pattern this project keeps catching. A test forces it.
        if error_class is None:
            reply, error_class, detail = extract_reply(result)

        model_s = time.monotonic() - m0
        row["model_latency_ms"] = int(model_s * 1000)
        row["cold_start_suspected"] = model_s >= settings.cold_start_suspected_s
        # `ack_sent` KEEPS ITS NAME AND ITS MEANING. It is already in the pilot's
        # transcript rows and in the analysis quoted in PROGRESS; renaming it would
        # silently break every reader of the record. `acks_sent` is added alongside,
        # because "was the user reassured" and "how many times" are now different
        # questions — and the second is what tells us whether 45s was the right band.
        row["acks_sent"] = state["acks_sent"]
        row["ack_sent"] = state["acks_sent"] > 0
        row["error_class"] = error_class
        row["error_detail"] = detail

        if reply is None:
            row["fallback"] = True
            reply = FALLBACK
            print(f"[chike] FALLBACK to {row['sender_hash']} — {error_class}: {detail}")

        row["reply"] = reply
        row["reply_chars"] = len(reply)
        # ⛔ THE ONE BRANCH SUPERVISION ADDS. `supervised` with no `hold_reply` supplied
        # must NOT silently fall back to sending: that is the failure direction that
        # breaks the founder's R7 condition while looking like it works, so it is recorded
        # as a handler bug and the answer is withheld.
        # ⚖️ INSTANT CLARIFICATION (founder amendment 2026-12-01): a closed-table, model-free, guard-free clarification is SENT, not held. Every limb is in instant_clarification_verdict and
        # fails closed; the path/model_calls/guards come from the model result, and a missing one means "not eligible".
        # ⚖️ IMMEDIATE SAFETY REPLY (founder, 2026-12-09): checked FIRST, whatever the supervision mode; a closed table of two approved fixed strings on their own routes, model_calls 0, no guard. Sent at once through the normal
        # send (retry), NO acknowledgement, NO review item; the reviewers get a plain alert. Anything short of every limb falls through to the normal hold.
        safety = False
        if error_class is None and not row.get("fallback") and isinstance(result, dict):
            safety, safety_reason, safety_kind = safety_reply_verdict(reply, result.get("path"), result.get("model_calls"), result.get("guards"), enabled=getattr(settings, "safety_immediate", False))      # a settings object without the field (a test stub) fails CLOSED
            row["safety_reply_verdict"] = safety_reason
        instant = False
        if safety:
            row["supervision"] = "safety_immediate"
            row["safety_kind"] = safety_kind
            ok, send_error = await send_with_retry(send_once, sender, reply, settings)
            row["send_ok"] = ok
            row["send_error"] = send_error
            row["send_state"] = send_state(ok, send_error)
            row["safety_alert_sent"] = 0
            if alert_reviewers is not None:
                try:                                                         # best effort and AFTER the participant's send: an alert failure never delays or blocks the reply
                    row["safety_alert_sent"] = int(await alert_reviewers(safety_alert_text(safety_kind, text, reply, row.get("sender_hash")), send_once) or 0)
                except Exception as e:                                       # noqa: BLE001
                    row["safety_alert_error"] = scrub(f"{type(e).__name__}: {e}", settings.secrets)
        elif settings.supervised and hold_reply is not None and error_class is None and not row.get("fallback") and isinstance(result, dict):
            instant, instant_reason = instant_clarification_verdict(reply, result.get("path"), result.get("model_calls"), result.get("guards"), enabled=settings.instant_clarify)
            row["instant_clarification_verdict"] = instant_reason
        if safety:
            pass                                                         # already sent above (the immediate safety reply); nothing is held, queued or acked
        elif instant:
            row["supervision"] = "instant_clarification"
            ok, send_error = await send_with_retry(send_once, sender, reply, settings)
            row["send_ok"] = ok
            row["send_error"] = send_error
            row["send_state"] = send_state(ok, send_error)
        elif settings.supervised and hold_reply is None:
            row["supervision"] = "misconfigured"
            row["error_class"] = row["error_class"] or "handler_bug"
            row["error_detail"] = ("supervised=True with no hold_reply — the answer was "
                                   "WITHHELD rather than sent unreviewed")
            row["send_ok"] = False
            row["send_error"] = "withheld: supervision misconfigured"
            print("[chike] SUPERVISION MISCONFIGURED — answer withheld, not sent")
        elif settings.supervised:
            # ⛔ THE HOLD TAKES THE ROW AND DOES **NOT** GO THROUGH `send_with_retry`, for
            # two reasons that are easy to get wrong in opposite directions:
            #
            #   THE SIGNATURE. A hold needs the row — the queue entry carries the question,
            #   the latency and the error class so the reviewer can judge the draft instead
            #   of guessing at it. My first attempt kept the (to, text) shape and closed over
            #   a mutable dict to smuggle the row in; the row does not EXIST until deliver()
            #   returns, so that closure would have read an empty dict and raised inside the
            #   one path that must never raise. Three arguments, no smuggling.
            #
            #   NO RETRY. `send_attempts=2` is right for a flaky HTTP send and wrong for a
            #   key-value put: a put that appears to fail but landed would be retried into a
            #   DUPLICATE queue entry, and the reviewer would send the same answer twice —
            #   which `answer_and_send`'s own `retries=0` comment already names as worse
            #   than one missing answer.
            row["supervision"] = "held"
            try:
                ok, send_error = await hold_reply(sender, reply, row)
            except Exception as e:                                   # noqa: BLE001
                ok, send_error = False, scrub(f"{type(e).__name__}: {e}", settings.secrets)
            row["send_ok"] = ok
            row["send_error"] = send_error
            # THE SUPERVISED ACK IS A PROPERTY OF "HELD", NOT OF "SLOW" (founder, 2026-11-28). A draft that beat the 12 s threshold (pre-warm made that common) was held
            # with NO ack, and the participant sat silent until a person reviewed it. A held question therefore gets THE ack once, now, if the ladder has not already sent
            # it. Nothing is delivered on this path (a model-free auto-send only happens after the review timeout, later and elsewhere), so there is no "answer already
            # delivered" case to suppress here. Still at most ONE ack per question (`acks_sent`), and the 0 kill switch still disables it.
            if ok and state["acks_sent"] == 0 and settings.slow_ack_after_s > 0:
                # 2026-12-02 (founder): the ack is for a participant who has HEARD NOTHING for the threshold (~60 s) -- not for every held question. Wait out the rest of the threshold; if a reviewer's
                # answer reached them meanwhile, or they were acked within this 30-minute conversation, say nothing.
                # The wait applies in the SESSION-AWARE mode production uses (ack_claim / reply_reached supplied). Without them (a caller that wired neither) the ack is immediate, as before: waiting a full threshold
                # in a caller that cannot say whether a reply reached the user would only delay the ack.
                remaining = settings.slow_ack_after_s - (time.monotonic() - t0)
                if remaining > 0 and (ack_claim is not None or reply_reached is not None):
                    await asyncio.sleep(remaining)
                reached = False
                if reply_reached is not None:
                    try:
                        reached = bool(await reply_reached(row))
                    except Exception:                                # noqa: BLE001
                        reached = False
                # THE ACK/REPLY RACE (founder, 2026-12-04, live 12:43): `reply_reached` only sees a reply whose send has RETURNED, so an ack that woke while the reviewer's answer was IN FLIGHT went out after it.
                # `ack_gate` is the ATOMIC arbiter shared with the reply send (a put-if-absent on the review id): whichever of "ack" and "reply" claims first wins. If the reply claimed first the ack is
                # never sent; if the ack won, the reply side waits for `ack_done` so the order is always ack, then answer. Fails CLOSED: an unreadable arbiter suppresses the ack (the answer is coming).
                gate_ok = not reached
                if gate_ok and ack_gate is not None:
                    try:
                        gate_ok = bool(await ack_gate(row))
                    except Exception:                                # noqa: BLE001
                        gate_ok = False
                if gate_ok:
                    try:
                        if ack_claim is None or ack_claim(sender):
                            state["acks_sent"] += 1
                            try:
                                await send_with_retry(send_once, sender, ACK_TEXT, settings)
                            except Exception as e:                   # noqa: BLE001
                                print(f"[ack] held-ack failed - {scrub(e, settings.secrets)}")
                            row["acks_sent"] = state["acks_sent"]
                            row["ack_sent"] = True
                    finally:
                        if ack_gate is not None and ack_done is not None:       # release the reply side whether or not an ack was actually sent
                            try:
                                await ack_done(row)
                            except Exception:                        # noqa: BLE001
                                pass
            # `reply` here is the DRAFT, not what the user received. Renaming the field
            # would break every existing transcript reader, so the distinction is carried
            # by `supervision` — and a reader that ignores it will over-count deliveries,
            # which is why review_summary() below refuses to compute a delivery rate
            # without it.
        else:
            row["supervision"] = "sent"
            ok, send_error = await send_with_retry(send_once, sender, reply, settings)
            row["send_ok"] = ok
            row["send_error"] = send_error
            row["send_state"] = send_state(ok, send_error)

    except Exception as e:                                           # noqa: BLE001
        # Reaching here means a bug in the code above, not a model failure. The user
        # still gets an answer and we still get a row — the whole point of the rewrite.
        row["fallback"] = True
        row["error_class"] = row["error_class"] or "handler_bug"
        row["error_detail"] = scrub(f"{type(e).__name__}: {e}", settings.secrets)
        print(f"[chike] HANDLER BUG — {row['error_detail']}")
        try:
            ok, send_error = await send_with_retry(send_once, sender, FALLBACK, settings)
            row["reply"], row["send_ok"], row["send_error"] = FALLBACK, ok, send_error
        except Exception as e2:                                      # noqa: BLE001
            row["send_ok"] = False
            row["send_error"] = scrub(e2, settings.secrets)
    finally:
        row["total_latency_ms"] = int((time.monotonic() - t0) * 1000)
    return row


# ---------------------------------------------------------------------------
# SUPERVISED REVIEW — the queue's pure logic (2026-10-10)
# ---------------------------------------------------------------------------
# ⛔⛔ DRAFT, EDIT AND FINAL ARE THREE SEPARATE FIELDS AND ARE NEVER COLLAPSED. This is the
# founder's own requirement and it is the most valuable thing the pilot produces: the edits
# are LABELLED CORRECTIONS on real traffic, which is precisely what no sweep over our own
# corpora can manufacture (R21/R33 — our corpora share vocabulary with our facts by
# construction, and what real users type is a traffic claim no offline instrument can settle).
#
# A design that stored only the final text would destroy the dataset while appearing to work:
# every transcript would look like a correct answer, the queue would look healthy, and the
# one irreplaceable signal — WHAT the model got wrong and HOW a human fixed it — would be
# gone. So `draft` is immutable once written, `final` is what was sent, and `edit_reason` is
# required whenever they differ.
REVIEW_ACTIONS = ("send", "edit", "withhold", "retry")


# ---------------------------------------------------------------------------
# THE ROSTER, AND IDENTITY WITHOUT A LOGIN
# ---------------------------------------------------------------------------
WA_USER_DOMAIN = "s.whatsapp.net"
_DEFAULT_COUNTRY_CODE = "255"          # Tanzania
_MIN_PHONE_DIGITS = 9


def number_tail(number, n=4):
    """Last n DIGITS of a number or JID. `number[-4:]` on a JID returns 'z.net'."""
    digits = "".join(c for c in str(number or "").split("@")[0] if c.isdigit())
    return digits[-n:]


def normalize_reviewer_number(raw):
    """A phone number as a person writes it -> the WhatsApp ID form that is proven to send.

    "+255 754 123 456", "0754123456", "255754123456" and "255754123456@s.whatsapp.net" all
    become "255754123456@s.whatsapp.net" — the form that sent successfully on 2026-08-15.
    A leading 0 on a ten-digit number is Tanzanian national format and becomes 255.
    Returns None when there are too few digits to be a phone number: a junk seat that can
    never be notified is worse than a refused one, and /health's reviewer count shows it.
    """
    digits = "".join(c for c in str(raw or "").split("@")[0] if c.isdigit())
    if len(digits) == 10 and digits.startswith("0"):
        digits = _DEFAULT_COUNTRY_CODE + digits[1:]
    if len(digits) < _MIN_PHONE_DIGITS:
        return None
    return f"{digits}@{WA_USER_DOMAIN}"


_HASH12_RE = re.compile(r"^[0-9a-f]{12}$")


def parse_test_senders(raw, salt=""):
    """TEST_SENDERS -> (frozenset of sender hashes, number of entries rejected).

    Each comma/semicolon-separated entry is EITHER a phone number (any way a person writes it; hashed exactly as a
    sender is hashed, `sender_ids(<normalised JID>, salt)`) OR `hash:<12 hex>`, a sender hash as shown in /health and
    the transcripts -- the second form exists because a participant who arrives only as a `@lid` address cannot be
    reached from a phone number. THE `hash:` PREFIX IS REQUIRED, not decoration: a Tanzanian number written
    255XXXXXXXXX is exactly 12 digits, i.e. a valid-looking 12-hex string, and the first draft of this parser read it
    as a hash and hashed NOTHING (caught by a test, 2026-11-13). An optional `:label` after a phone is ignored. A rejected entry is COUNTED, never silently
    dropped (a typo that quietly leaves a test phone counted is the failure this must make visible)."""
    hashes, rejected = set(), 0
    for chunk in (raw or "").replace(";", ",").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if chunk.lower().startswith("hash:"):
            h = chunk[5:].strip().partition(":")[0].strip().lower()
            if _HASH12_RE.match(h):
                hashes.add(h)
            else:
                rejected += 1
            continue
        entry = chunk.partition(":")[0].strip()
        jid = normalize_reviewer_number(entry)
        if jid is None:
            rejected += 1
            continue
        hashes.add(sender_ids(jid, salt)[0])
    return frozenset(hashes), rejected


def is_test_sender_hash(settings_or_hashes, sender_hash):
    # A settings-like object without the field (older stubs) means "no test senders", never "iterate the object".
    hashes = (settings_or_hashes if isinstance(settings_or_hashes, (set, frozenset, tuple, list))
              else getattr(settings_or_hashes, "test_sender_hashes", ()))
    return bool(sender_hash) and sender_hash in (hashes or ())


def parse_roster(raw):
    """"+255 700 000 001:Asha, 0700000002" -> (("255700000001@s.whatsapp.net", "Asha"), ...).

    Numbers are NORMALISED to WhatsApp ID form (see normalize_reviewer_number), so the roster
    can be written the way a person writes a phone number, and the same person written two
    ways is one seat.

    ⚠️ ORDER AND DUPLICATES ARE PRESERVED-THEN-DEDUPED BY NUMBER, not silently collapsed: a
    roster with the same number twice under two names is a configuration mistake, and
    keeping the FIRST name makes the behaviour predictable rather than dependent on dict
    ordering. An entry with no usable number is dropped, because a nameless blank would
    otherwise become a reviewer who can never be notified and never acts — i.e. a phantom
    seat that quietly lowers effective capacity.
    """
    out, seen = [], set()
    for chunk in (raw or "").replace(";", ",").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        number, _, name = chunk.partition(":")
        number = normalize_reviewer_number(number)
        if not number or number in seen:
            continue
        seen.add(number)
        out.append((number, name.strip() or number_tail(number)))
    return tuple(out)


def reviewer_id(signing_key, number):
    """A stable, non-reversible handle for one reviewer.

    ⛔ USED IN LINKS INSTEAD OF THE PHONE NUMBER. A link is pasted into WhatsApp, forwarded,
    screenshotted and logged by every hop in between; putting a reviewer's number in a query
    string publishes it to all of them for no benefit, since the roster can map the handle
    back locally.
    """
    return hmac.new(_key(signing_key), f"rid|{number}".encode("utf-8"),
                    hashlib.sha256).hexdigest()[:10]


# ── ONE OPAQUE STRING IN THE PATH, NOT THREE JOINED QUERY PARAMETERS (founder, 2026-11-12) ────────────────────────
#
# Four real links failed authentication (measured: the 404s ran in ~75 ms, before any queue read) although the same
# container built and checked every one and the ids round-trip. Whatever damaged them in transit, a link made of
# `?r=<id with + and :>&v=<handle>&t=<token>` is a LONG, PUNCTUATED string: `&`, `=`, `+` and `%3A` are exactly what link
# detectors, copy-paste and in-app browsers cut, decode or "clean" (`t` and `v` are even well-known tracking-parameter
# names). A path token has none of that: ONE unbroken run of [0-9a-z2-7], no `&`, no `=`, no `+`, no `%`, nothing to
# split on, and lower-case only, so a client that case-folds a path cannot corrupt it.
#
#     token = handle(10 hex) + signature(32 hex) + base32(review_id)      fixed-width fields, then the id
#
# The SIGNING IS UNCHANGED: `signature` is review_token(key, review_id, number), the handle is reviewer_id(key, number),
# and authenticate_reviewer is the same function -- the token is only a different ENVELOPE for the same three facts, so
# a forged token still fails, and a TRUNCATED one either fails to decode or decodes to a different id whose HMAC does not
# match. The envelope reveals nothing readable (the id is base32, not text).
import base64 as _b64
import re as _re_tok

# The id part is >= 1 char: whatever review_link_token MINTS must parse back (a builder and a parser that disagree about
# the shortest legal token is a latent defect). Junk is rejected by the fixed-width hex prefix and the alphabet, not by length.
_TOKEN_RE = _re_tok.compile(r"^[0-9a-f]{10}[0-9a-f]{32}[a-z2-7]+$")


# ── THE RULE, ENFORCED (founder, 2026-11-12): A LINK SENT THROUGH A CHAT APP IS ONE UNBROKEN ALPHANUMERIC TOKEN ──────
#
# Two bugs, one class. `+` (2026-11-10): legal in a URL, decoded to a SPACE by a query parser, so every real draft's link
# returned 404. `:` (2026-11-12): legal in a URL, treated as a BOUNDARY by whatever displayed the link, so the URL arrived
# cut at the first colon of the review id and lost the rest of the id, the `+`, `&v=` and `&t=`. Different characters,
# same mechanism: a character that is LEGAL in a URL but means something to the thing that DISPLAYS it. Escaping fixes
# one character at a time; the only robust form is a token with NO character that anything treats specially.
#
# So the shape is checked, not remembered: `https://<host>/<[a-z0-9]+>` -- no query, no fragment, no percent-encoding,
# no punctuation in the path. `_draft_link` calls this before returning, so a future change that sneaks a `?`, `&`, `=`,
# `+`, `%`, `:` or `-` into a link we send FAILS CLOSED (no push goes out) instead of shipping a link that dies in transit.
_CHAT_LINK_RE = _re_tok.compile(r"^https://[a-z0-9][a-z0-9.-]*/[a-z0-9]+$")


def chat_link_problems(url):
    """[] if `url` is safe to send through a chat app; otherwise the reasons (one per offending character class)."""
    u = str(url or "")
    if _CHAT_LINK_RE.match(u):
        return []
    out = []
    if not u.startswith("https://"):
        out.append("is not https")
    rest = u.split("://", 1)[-1]
    names = {"?": "a query string", "&": "an ampersand", "=": "an equals sign", "+": "a plus", "%": "percent-encoding",
             "#": "a fragment", " ": "whitespace"}
    for ch, why in names.items():                   # anywhere after the scheme: host, path or query
        if ch in rest:
            out.append("contains " + why)
    host, _, path = rest.partition("/")
    more = {":": "a colon", "-": "a hyphen", ".": "a dot", "_": "an underscore"}
    for ch in sorted(set(path)):
        if ch in names:
            continue
        if not (ch.isascii() and (ch.islower() or ch.isdigit())):
            out.append("path contains " + more.get(ch, repr(ch)))
    if "/" not in rest or not path:
        out.append("has no path token")
    if not out:
        out.append("does not match https://<host>/<[a-z0-9]+>")
    return out


def assert_chat_safe_link(url):
    """Fail closed: raise rather than let an unsafe link into a message."""
    problems = chat_link_problems(url)
    if problems:
        raise ValueError("unsafe chat link (" + "; ".join(problems) + ")")
    return url


def review_link_token(signing_key, review_id, number):
    handle = reviewer_id(signing_key, number)
    sig = review_token(signing_key, review_id, number)
    idpart = _b64.b32encode(str(review_id).encode("utf-8")).decode("ascii").lower().rstrip("=")
    return handle + sig + idpart


def parse_review_link_token(token):
    """(review_id, handle, signature) or None. Never raises; says nothing about WHETHER it will authenticate."""
    if not token:
        return None
    t = str(token).strip().lower()
    if not _TOKEN_RE.match(t):
        return None
    handle, sig, idpart = t[:10], t[10:42], t[42:]
    try:
        raw = _b64.b32decode(idpart.upper() + "=" * (-len(idpart) % 8))
        review_id = raw.decode("utf-8")
    except Exception:                                                # noqa: BLE001
        return None
    return review_id, handle, sig


def normalise_review_id(review_id):
    """A review id as stored. A raw `+` in a query string arrives as a SPACE, and the ids
    minted before links were URL-encoded carry `+00:00` — those notifications are already on
    a reviewer's phone. Review ids never contain whitespace by construction (isoformat ts +
    `-` + hex), so mapping a space back is lossless, and the HMAC still binds the exact id:
    this widens what is ACCEPTED as the id, never who is authenticated."""
    return None if review_id is None else str(review_id).replace(" ", "+")


def review_token(signing_key, review_id, number):
    """The per-(draft, reviewer) action token. HMAC, so it cannot be constructed without the
    key, and bound to BOTH the draft and the reviewer so one reviewer's link cannot act on
    another's draft or be replayed as someone else."""
    return hmac.new(_key(signing_key), f"tok|{review_id}|{number}".encode("utf-8"),
                    hashlib.sha256).hexdigest()[:32]


def _key(signing_key):
    return (signing_key or "").encode("utf-8")


def authenticate_reviewer(settings, review_id, rid, token):
    """(number, name) for a valid link, else None.

    ⛔ FAILS CLOSED WITH NO SIGNING KEY. An empty key would make `hmac` produce a perfectly
    stable digest that anyone who knows the scheme can reproduce — so a missing secret would
    not disable the links, it would make every one of them forgeable. That is the direction
    that matters here, so it is checked first and explicitly.

    ⚠️ CONSTANT-TIME COMPARISON. The tokens are short-lived and low-value, and
    `compare_digest` costs nothing; a `==` here would be the one timing side channel in a
    path that authorises sending a compliance answer to a stranger.
    """
    if not settings.review_signing_key:
        return None
    if not (review_id and rid and token):
        return None
    for number, name in settings.roster:
        if hmac.compare_digest(reviewer_id(settings.review_signing_key, number), str(rid)):
            expected = review_token(settings.review_signing_key, review_id, number)
            if hmac.compare_digest(expected, str(token)):
                return number, name
            return None
    return None


# ---------------------------------------------------------------------------
# THE CLAIM LOCK — two reviewers must not both act
# ---------------------------------------------------------------------------
# ⛔⛔ THE RACE THIS EXISTS FOR IS NOT "TWO SENDS". It is one reviewer SENDING while another
# WITHHOLDS, which would deliver an answer a human had just decided to withhold — and the
# record would hold both decisions, so even afterwards it would not be clear what the
# participant received. A single-decision lock makes that unreachable rather than unlikely.
CLAIM_OUTCOMES = ("claimed", "already_yours", "held_by_other", "decided")


def claim(item, reviewer_number, *, now=None, ttl_s=900.0):
    """(item, outcome). Pure, so the lock's rules are testable without Modal.

    A claim is granted when the draft is unclaimed OR its claim has EXPIRED. Expiry is read
    from the stored timestamp rather than tracked by a timer, because a timer lives in one
    container and the queue is read from many.
    """
    now = now or datetime.now(timezone.utc)
    if item.get("status") != "pending":
        return item, "decided"
    held_by = item.get("claimed_by")
    if held_by and not _claim_expired(item, now):
        return (item, "already_yours") if held_by == reviewer_number else (item,
                                                                          "held_by_other")
    out = dict(item)
    out["claimed_by"] = reviewer_number
    out["claimed_at"] = now.isoformat(timespec="seconds")
    out["claim_expires_at"] = (
        now + timedelta(seconds=float(ttl_s))).isoformat(timespec="seconds")
    out["claim_count"] = int(item.get("claim_count") or 0) + 1
    return out, "claimed"


def _claim_expired(item, now):
    exp = item.get("claim_expires_at")
    if not exp:
        return True
    try:
        return datetime.fromisoformat(exp) <= now
    except Exception:                                                # noqa: BLE001
        # An unparseable expiry is treated as EXPIRED, which releases the draft to the
        # roster. The alternative — treating it as valid forever — would strand a
        # participant's answer behind one corrupt field, and stranding is the failure this
        # whole mechanism is built to avoid.
        return True


def release_expired_claim(item, *, now=None):
    """(item, released). Releasing is the ONLY thing a timeout does.

    ⛔⛔ THERE IS NO SEND PATH IN THIS FUNCTION, OR IN ANY TIMEOUT PATH, ANYWHERE. A draft
    whose claim expires goes back to the roster; a draft nobody ever claims stays pending and
    is re-notified. R7's condition rests on exactly this: no elapsed time, no queue depth and
    no number of reviewers causes a reply to reach a participant unread.
    """
    now = now or datetime.now(timezone.utc)
    if item.get("status") != "pending" or not item.get("claimed_by"):
        return item, False
    if not _claim_expired(item, now):
        return item, False
    out = dict(item)
    out["released_from"] = item.get("claimed_by")
    out["released_at"] = now.isoformat(timespec="seconds")
    out["claimed_by"] = None
    out["claimed_at"] = None
    out["claim_expires_at"] = None
    out["release_count"] = int(item.get("release_count") or 0) + 1
    return out, True


# ⛔ SEND CEILINGS (2026-11-26, after the reminder storm: 4,264 reminders to one reviewer number in ~16 h and nothing in the system counted sends).
# EVERY outbound message passes `_send_once`, and `_send_once` asks THIS function first. FAIL-CLOSED: a ledger that cannot be read refuses the send.
# Two ceilings, both per rolling hour: per RECIPIENT and GLOBAL. A warning at 50% of either; at the cap the send is REFUSED and an alert is raised.
# The count is reserve-then-count (the caller writes its own reservation key BEFORE asking), so two containers racing both see each other and
# over-refuse rather than over-send. The ledger holds NO phone numbers: keys are `<epoch_ms>:<recipient tag>:<nonce>`, the tag a salted hash.
SEND_WINDOW_S = 3600.0
SEND_CAP_PER_RECIPIENT_DEFAULT = 20
# 2026-11-26 (scale audit): the PARTICIPANT-side global ceiling, 60 -> 150. At 3 questions/participant/day with an evening burst the modelled p95
# peak is ~80 participant sends/h at 50 participants and ~145 at 100; 150 leaves ~2x headroom at wave 3. REVIEWER pushes are counted in their OWN
# class (below) so a participant flood can never consume the capacity that carries a card to a reviewer, and the reverse.
SEND_CAP_GLOBAL_DEFAULT = 150
SEND_CAP_REVIEWER_PER_RECIPIENT_DEFAULT = 40
REVIEWER_TAG_PREFIX = "R"       # a reviewer-class reservation key carries this on its recipient tag; no hex digit can, so it cannot collide


def parse_send_caps(per_recipient, global_cap):
    """(per_recipient, global) as ints. Missing, unparseable or < 1 -> the default: a mistyped tunable can never switch a ceiling off."""
    def _p(v, d):
        try:
            n = int(str(v).strip())
        except Exception:                                            # noqa: BLE001
            return d
        return n if n >= 1 else d
    return _p(per_recipient, SEND_CAP_PER_RECIPIENT_DEFAULT), _p(global_cap, SEND_CAP_GLOBAL_DEFAULT)


def parse_reviewer_cap(v):
    """Per-reviewer pushes/hour. Missing, unparseable or < 1 -> the default: a mistyped tunable can never switch the reviewer ceiling off."""
    try:
        n = int(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return SEND_CAP_REVIEWER_PER_RECIPIENT_DEFAULT
    return n if n >= 1 else SEND_CAP_REVIEWER_PER_RECIPIENT_DEFAULT


def _local_digits(x):
    return "".join(c for c in str(x).split("@")[0] if c.isdigit())


def is_reviewer_number(to, roster):
    """True when `to` is on the roster (`roster` = [(number, name), ...]). Compared on the digits of the local part, so a phone JID and a bare
    number match. FAIL-SAFE direction: anything not provably a reviewer is counted as a PARTICIPANT, the stricter-per-recipient class."""
    d = _local_digits(to)
    return bool(d) and any(_local_digits(n) == d for n, _ in (roster or ()))


def send_ceiling_tag(to, salt="", reviewer=False):
    digits = "".join(c for c in str(to).split("@")[0] if c.isdigit()) or str(to)
    tag = hashlib.sha256((salt + "|send-ceiling|" + digits).encode("utf-8")).hexdigest()[:10]
    return REVIEWER_TAG_PREFIX + tag if reviewer else tag


def send_ceiling_key(now_s, tag, nonce):
    return f"{int(float(now_s) * 1000)}:{tag}:{nonce}"


def send_ceiling_decision(keys, tag, now_s, *, per_recipient, global_cap, window_s=SEND_WINDOW_S):
    """Decide a send whose reservation key is ALREADY in `keys`. Counts reservations inside the rolling window (keys that do not parse,
    e.g. alert-dedup markers, are ignored). Allowed only while BOTH counts are <= their caps; the 21st send to one recipient and the 61st
    overall are refused. `warn` lists which ceilings have reached 50%."""
    floor_ms = (float(now_s) - float(window_s)) * 1000.0
    is_rev = str(tag).startswith(REVIEWER_TAG_PREFIX)
    glob = rec = 0
    for k in keys:
        try:
            ms, ktag, _ = str(k).split(":", 2)
            if float(ms) < floor_ms:
                continue
        except Exception:                                            # noqa: BLE001
            continue
        if ktag.startswith(REVIEWER_TAG_PREFIX) != is_rev:
            continue                       # the OTHER class: counted against its own ceilings, never against this one
        glob += 1
        if ktag == tag:
            rec += 1
    over = [n for n, c, cap in (("recipient", rec, per_recipient), ("global", glob, global_cap)) if c > cap]
    warn = [n for n, c, cap in (("recipient", rec, per_recipient), ("global", glob, global_cap)) if c * 2 >= cap]
    return {"allowed": not over, "capped": over, "warn": warn, "recipient_n": rec, "global_n": glob,
            "per_recipient": per_recipient, "global_cap": global_cap, "class": "reviewer" if is_rev else "participant"}


def effective_max_renotifies(max_renotifies):
    """The cap actually applied: never below 1, and an unparseable value is 1. There is no uncapped mode (2026-11-26)."""
    try:
        return max(1, int(max_renotifies))
    except Exception:                                                # noqa: BLE001
        return 1


def renotify_exhausted(item, max_renotifies=1):
    """True once a draft has used its re-notifications. From then on it appears only in the hourly digest."""
    return int(item.get("renotify_count") or 0) >= effective_max_renotifies(max_renotifies)


def digest_candidates(items, max_renotifies=None):
    """Every PENDING draft, oldest first. EMPTY when nothing is pending -- no digest is ever sent for an empty queue.
    (`max_renotifies` is accepted and ignored: the 2026-11-26 digest covers all pending drafts, hourly, not only the capped ones.)"""
    out = [i for i in items if i.get("status") == "pending"]
    return sorted(out, key=lambda i: i.get("ts_held") or "")


DIGEST_EVERY_S = 3600.0


DIGEST_MIN_WAIT_DEFAULT_S = 3600.0


def parse_digest_min_wait(v):
    """Seconds. Missing, unparseable or < 60 -> the 3600 default: a mistyped tunable can never bring back the digest-right-after-the-card noise."""
    try:
        n = float(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return DIGEST_MIN_WAIT_DEFAULT_S
    return n if n >= 60 else DIGEST_MIN_WAIT_DEFAULT_S


def digest_trigger(items, now=None, min_wait_s=DIGEST_MIN_WAIT_DEFAULT_S):
    """THE DIGEST RULE (founder, 2026-11-26): a digest is sent only when AT LEAST ONE pending item has waited >= `min_wait_s` since its card
    (`first_notified_at`, falling back to `ts_held`). The first digest used to fire ten seconds after the last first-card -- a summary of messages
    the reviewer had just received. FAIL-CLOSED: an item with no parseable timestamp does not trigger. Pure."""
    now = now or datetime.now(timezone.utc)
    for it in items:
        if it.get("status") != "pending":
            continue
        try:
            if (now - datetime.fromisoformat(it.get("first_notified_at") or it.get("ts_held"))).total_seconds() >= float(min_wait_s):
                return True
        except Exception:                                            # noqa: BLE001
            continue
    return False


def digest_due(last_digest_ts, now_ts, *, every_s=DIGEST_EVERY_S):
    return not last_digest_ts or (now_ts - float(last_digest_ts)) >= every_s


# ── DIGEST-ONLY MODE (2026-11-26, scale audit) ──────────────────────────────────────────────────────────────────────
# One reviewer push per card, plus a re-notify, hits the per-reviewer ceiling at ~25 participants, and a refused push means a card nobody is told
# about. So when MORE THAN `above` drafts are pending, new cards are NOT pushed individually (and the sweeper stops re-notifying): the reviewer
# already knows there is a backlog, and the existing hourly digest (founder's rule, 2026-11-26: hourly, only once an item has waited 60 min) carries
# them, listing up to 10 drafts with their own links. The digest cadence is deliberately NOT changed by this mode.
# A draft is never dropped: it stays pending and appears in the digest.
DIGEST_ONLY_ABOVE_DEFAULT = 8
DIGEST_ONLY_MAX_ITEMS = 10


def parse_digest_only_above(v):
    """Missing, unparseable or < 1 -> the default, so a mistyped tunable can neither disable the mode nor make every card digest-only."""
    try:
        n = int(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return DIGEST_ONLY_ABOVE_DEFAULT
    return n if n >= 1 else DIGEST_ONLY_ABOVE_DEFAULT


def notify_mode(pending, above=DIGEST_ONLY_ABOVE_DEFAULT):
    """'digest_only' when strictly more than `above` drafts are pending, else 'card'. An unreadable count is 'card' (the reviewer is told)."""
    try:
        return "digest_only" if int(pending) > int(above) else "card"
    except Exception:                                                # noqa: BLE001
        return "card"


QUEUE_ALERT_MAX_PENDING = 10
QUEUE_ALERT_MAX_AGE_MIN = 45
_EAT_OFFSET = timedelta(hours=3)
QUEUE_ALERT_HOURS_EAT = (7, 22)        # 07:00-22:00 East Africa Time: overnight waits are normal and must not page anyone


def queue_depth_alert(items, now=None, *, max_pending=QUEUE_ALERT_MAX_PENDING, max_age_min=QUEUE_ALERT_MAX_AGE_MIN, hours_eat=QUEUE_ALERT_HOURS_EAT):
    """A reason string when the review queue is backed up during waking hours, else None. Alerts when pending > max_pending OR the oldest pending
    draft has waited > max_age_min minutes. Pure. A draft with an unparseable timestamp cannot be aged and is skipped for the age test (it still
    counts toward the depth test)."""
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    local_hour = (now + _EAT_OFFSET).hour
    if not (hours_eat[0] <= local_hour < hours_eat[1]):
        return None
    pend = digest_candidates(items)
    reasons = []
    if len(pend) > max_pending:
        reasons.append(f"{len(pend)} drafts pending (> {max_pending})")
    oldest = None
    for it in pend:
        try:
            age = (now - datetime.fromisoformat(it.get("ts_held"))).total_seconds() / 60.0
        except Exception:                                            # noqa: BLE001
            continue
        oldest = age if oldest is None else max(oldest, age)
    if oldest is not None and oldest > max_age_min:
        reasons.append(f"oldest pending draft is {int(oldest)} min old (> {max_age_min})")
    return "; ".join(reasons) or None


def digest_text(items, link_for, *, now=None, max_items=5, overload=False):
    """The HOURLY roster message while at least one draft is pending: how many, how old the oldest is, and each reviewer's own link.
    Roster-only: nothing here is, or can become, a participant message."""
    now = now or datetime.now(timezone.utc)

    def _age_h(it):
        try:
            return int((now - datetime.fromisoformat(it["ts_held"])).total_seconds() // 3600)
        except Exception:                                            # noqa: BLE001
            return None
    ages = [a for a in (_age_h(i) for i in items) if a is not None]
    oldest = f"{max(ages)}" if ages else "?"
    head = "MUHTASARI — FOLENI NI KUBWA, kadi mpya zinakuja hapa" if overload else "MUHTASARI WA KILA SAA"
    lines = [f"📋 {head} — rasimu {len(items)} bado zinasubiri · ya zamani zaidi: saa {oldest} zilizopita"]
    for it in items[:max_items]:
        age_h = _age_h(it)
        tag = " [MODELI IMESHINDWA]" if it.get("fallback") else ""
        lines += ["", f"• ...{it.get('sender_tail') or '????'} · saa {age_h if age_h is not None else '?'} zilizopita{tag}",
                  f"  {(it.get('question') or '')[:80]}", f"  {link_for(it)}"]
    if len(items) > max_items:
        lines.append(f"…na {len(items) - max_items} zaidi")
    lines += ["", "Hakuna jibu linalotumwa mpaka mtu abonyeze. Zuia rasimu za majaribio."]
    return "\n".join(lines)


def needs_renotify(item, *, now=None, renotify_after_s=1800.0, max_renotifies=1):
    """True when an UNCLAIMED pending draft has gone unanswered long enough to re-notify.

    A claimed, unexpired draft is NOT re-notified — someone is reading it, and pinging the
    whole roster about a draft already in hand is how a roster learns to ignore the
    notifications. And never more than `max_renotifies` times: after that the draft is in
    the daily digest, because an uncapped reminder is a ping every half hour for ever."""
    now = now or datetime.now(timezone.utc)
    if item.get("status") != "pending":
        return False
    if renotify_exhausted(item, max_renotifies):
        return False
    if item.get("claimed_by") and not _claim_expired(item, now):
        return False
    stamp = item.get("last_notified_at") or item.get("ts_held")
    if not stamp:
        return True
    try:
        return (now - datetime.fromisoformat(stamp)).total_seconds() >= float(
            renotify_after_s)
    except Exception:                                                # noqa: BLE001
        return True


def answer_trace_record(path, model_calls, guards, fallback=False, error_class=None):
    """ANSWER-PATH LOG (2026-11-25, founder): one compact, text-free record per real inbound message, so the pilot's split
    (model-free statements vs engines vs the model) is MEASURED from traffic rather than guessed. PURE; never raises; stores NO message text
    (the route NAME, the model-call count and whether a guard fired are all it carries). `cls` is one of:
        fixed_statement  model-free fixed statement (engine:fixed_statement)
        engine           a rules engine (route = its name, e.g. paye, sdl, rent_wht), incl. its ':ask' never-guess clarification
        fact_model       the model answered from retrieved facts
        clarification    a clarification not tied to an engine
        ooc              out-of-scope refusal            coverage_refusal   the corpus holds nothing on it
        multi            a multi-part question (routes lists each part)
        fallback         the model did not answer and the participant got the FALLBACK line (error_class says why)
        unknown          no path was captured (never guessed)
    """
    try:
        if fallback:
            cls, routes = "fallback", []
        elif not isinstance(path, str) or not path:
            cls, routes = "unknown", []
        else:
            routes = [p for p in path.split("+") if p]
            if len(routes) > 1:
                cls = "multi"
            else:
                p = routes[0]
                if p.startswith("engine:fixed_statement"):
                    cls = "fixed_statement"
                elif p.startswith("engine:"):
                    cls = "engine"
                elif p == "fact":
                    cls = "fact_model"
                elif p == "refusal":
                    cls = "ooc"
                elif p in ("clarification", "coverage_refusal"):
                    cls = p
                else:
                    cls = "unknown"
        calls = model_calls if (isinstance(model_calls, int) and not isinstance(model_calls, bool)) else None
        gl = list(guards) if isinstance(guards, (list, tuple)) else None
        return {"cls": cls, "path": path if isinstance(path, str) else None, "routes": routes, "model_calls": calls,
                "guard_fired": (None if gl is None else bool(gl)), "guards": gl, "error_class": error_class}
    except Exception:                                                                    # noqa: BLE001  -- a log line must never break an answer
        return {"cls": "unknown", "path": None, "routes": [], "model_calls": None, "guard_fired": None, "guards": None, "error_class": None}


def count_holding_sent(items, include_test=False, test_hashes=()):
    """HOLDING MESSAGES SENT (founder 2026-11-25): a SEPARATE EVENT from an answer path. The timeout sweep records `holding_notice_ts` / `holding_notice_ok` on the review item when it sends the one holding message;
    this counts them (test items excluded unless asked, and the exclusion is visible). Pure."""
    items = list(items)
    live = items if include_test else [i for i in items if not _is_test_item(i, test_hashes)]
    sent = [i for i in live if i.get("holding_notice_ts")]
    return {"holding_sent": len(sent), "holding_failed": sum(1 for i in sent if i.get("holding_notice_ok") is False),
            "excluded_test": 0 if include_test else len(items) - len(live)}


def summarize_answer_paths(rows, include_test=False, test_hashes=()):
    """The split, from transcript rows (or review items) carrying `answer_trace`. Seeded / designated test senders are EXCLUDED and counted
    (an invisible exclusion is R39's shrinking count). Rows with no `answer_trace` (written before this existed) are counted as `untraced`, never as a class."""
    rows = list(rows)
    test = [r for r in rows if _is_test_item(r, test_hashes)]          # the ONE definition of a test item (the structural guard forbids a second reader of test_sender)
    live = rows if include_test else [r for r in rows if not _is_test_item(r, test_hashes)]
    out = {"n": len(live), "excluded_test": 0 if include_test else len(test), "untraced": 0, "by_class": {}, "by_route": {},
           "model_free": 0, "model_called": 0, "model_calls_unknown": 0, "guard_fired": 0,
           # INSTANT CLARIFICATIONS SENT without a reviewer (founder amendment 2026-12-01): counted from the row's `supervision`, a SEPARATE event from the answer path, never netted out.
           "instant_clarification_sent": sum(1 for r in live if r.get("supervision") == "instant_clarification")}
    for r in live:
        t = r.get("answer_trace")
        if not isinstance(t, dict):
            out["untraced"] += 1
            continue
        out["by_class"][t.get("cls")] = out["by_class"].get(t.get("cls"), 0) + 1
        for ro in (t.get("routes") or ()):
            out["by_route"][ro] = out["by_route"].get(ro, 0) + 1
        mc = t.get("model_calls")
        if mc is None:
            out["model_calls_unknown"] += 1
        elif mc == 0:
            out["model_free"] += 1
        else:
            out["model_called"] += 1
        if t.get("guard_fired"):
            out["guard_fired"] += 1
    return out


def review_item(row, sender, draft, engine_working=None, facts=(), review_id=None, model_calls=None, guards=None):
    """A queue entry. `sender` is the REAL number, which the transcript deliberately does not
    store — so this lives in its own store, behind its own token, and is purged on decision.

    ⚠️ THAT ASYMMETRY IS DELIBERATE AND WORTH STATING: transcripts keep a salted hash plus a
    4-digit tail precisely so the analysis corpus carries no reachable identifier. The review
    queue CANNOT work that way, because sending the approved answer needs the number. Keeping
    them in one store would quietly re-introduce the identifier into the analysis corpus.
    """
    try:
        _uf = unsupported_figures(row.get("question"), draft, facts, engine_working, model_calls)
    except Exception:                                                                    # noqa: BLE001  -- a check that cannot run says so on the card (None), it never blocks the hold
        _uf = None
    return {
        "unsupported_figures": _uf,
        "review_id": review_id or row["ts"] + "-" + row["sender_hash"][:8],
        "ts_held": row["ts"],
        "build": row.get("build"),
        "sender": sender,
        "sender_hash": row["sender_hash"],
        "sender_tail": row.get("sender_tail"),
        "test_sender": bool(row.get("test_sender")),
        "question": row.get("question"),
        # IMMUTABLE. The model's own words, kept whatever the reviewer does next.
        "draft": draft,
        # The evidence the reviewer needs in order to judge the draft rather than guess at
        # it: the engine's deterministic working and the facts retrieval actually served.
        "engine_working": engine_working,
        # How many times the model was called for this reply (0 = no model-written word) and which guards acted. None =
        # unknown, which the review timeout treats as NOT eligible. `held_at` = when the draft became reviewable.
        "model_calls": model_calls,
        "guards": (list(guards) if guards is not None else None),
        "held_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "facts": list(facts),
        "model_latency_ms": row.get("model_latency_ms"),
        "fallback": row.get("fallback"),
        "error_class": row.get("error_class"),
        "status": "pending",
        "final": None,
        "edit_reason": None,
        "decided_ts": None,
        "decision_latency_s": None,
        # ── the claim lock ──
        "claimed_by": None,
        "claimed_at": None,
        "claim_expires_at": None,
        "claim_count": 0,
        "release_count": 0,
        "last_notified_at": None,
        "notify_count": 0,
        "renotify_count": 0,
        # When the reviewer was FIRST pushed. decision_latency_s counts from here: counting from
        # the question folded the model's own wait into the reviewer's time (317s reported
        # for a 76s review on 2026-11-11).
        "first_notified_at": None,
        "retry_of": None,
        # ⛔ ATTRIBUTION. WHO decided, recorded beside WHAT they decided, so each reviewer's
        # corrections can be read separately — which is the only way to notice that one
        # reviewer is approving what another would have caught. A roster without per-reviewer
        # attribution is a roster whose weakest reviewer is invisible.
        "decided_by": None,
        "decided_by_name": None,
    }


# ── REPLY-TO-APPROVE (founder amendment, 2026-11-28) ─────────────────────────────────────────────────────────────────────────────────────────────
# A reviewer may approve a draft by REPLYING "TUMA" to its card, quoting it. The link + Tuma-button flow is unchanged and stays the only way to edit, withhold or retry.
# The push already carries the WHOLE draft, so this is read-then-approve; what it must never become is a way to approve a draft the reviewer was not shown. Every safeguard below
# is a distinct, tested refusal, and every refusal tells the reviewer WHY in one short line (a silent no-op reads as "it worked" at 2am).
#   1. the sender is on the roster                       (anyone else: dropped silently, nothing is sent to a stranger)
#   2. the message QUOTES a card                         (no quote: ignored, never "approve the latest")
#   3. that card is one WE pushed, to THIS reviewer      (an unknown id, or someone else's card: ignored)
#   4. the text is exactly TUMA, case-insensitive, trimmed ("tuma tafadhali", "TUMA!" and "ok" are ignored)
#   5. the card is still pending                         (a decided card: ignored, and the reviewer is told who decided it)
#   6. the card is a DRAFT (not a model-failure card)    (those need the page: there is nothing to approve)
#   7. the draft is UNCHANGED since that card was pushed (the reviewer approves what they were shown, byte for byte)
#   8. no OTHER reviewer holds the claim                 (the same lock the page uses)
# Approval then goes through the SAME decision function as the page (claim, apply_decision, store, send, record), so attribution and the draft-immutability assert are not re-implemented.
REPLY_APPROVE_WORD = "TUMA"
REPLY_APPROVED_TEXT = "Imetumwa ✓"
REPLY_REASONS = {
    "no_quote": "Sikuweza kutuma: jibu kadi yenyewe kwa kuinukuu (bonyeza ujumbe wa rasimu, chagua Reply), kisha andika TUMA tu.",
    "unknown_card": "Sikuweza kutuma: ujumbe uliounukuu si kadi ya rasimu ninayoitambua. Tumia kiungo kwenye kadi.",
    "wrong_reviewer": "Sikuweza kutuma: kadi hii haikutumwa kwako.",
    "not_tuma": "Hakuna kilichotumwa: andika TUMA peke yake (hakuna maneno mengine). Kuhariri au kuzuia, tumia kiungo kwenye kadi.",
    "card_gone": "Hakuna kilichotumwa: rasimu hii haipo tena kwenye foleni.",
    "decided": "Hakuna kilichotumwa: rasimu hii tayari imeshaamuliwa ({status}, {by}).",
    "no_draft": "Hakuna kilichotumwa: hii si rasimu ya jibu (modeli ilishindwa). Tumia kiungo kwenye kadi.",
    "draft_changed": "Hakuna kilichotumwa: rasimu imebadilika tangu kadi hii ilipotumwa. Fungua kiungo kuona ya sasa.",
    "held_by_other": "Hakuna kilichotumwa: rasimu inashikiliwa na {holder} kwa sasa.",
    "send_failed": "Uamuzi umehifadhiwa lakini kutuma kumeshindikana. Angalia kiungo kwenye kadi.",
    "send_queued": "Uamuzi umehifadhiwa. Kutuma kumechelewa kwa muda; nitajaribu tena kiotomatiki na kukujulisha.",
}


def is_reply_approve_word(text):
    """EXACTLY the word, ignoring case and surrounding whitespace. 'tuma tafadhali', 'TUMA!', 'tuma 1' and 'ok' are NOT approvals: a loose match here is how a stray reply approves a compliance answer."""
    return str(text if text is not None else "").strip().upper() == REPLY_APPROVE_WORD


def draft_digest(draft):
    return hashlib.sha256(str(draft if draft is not None else "").encode("utf-8")).hexdigest()[:16]


def card_push_record(item, reviewer, now_ts):
    """What is stored against a pushed card's WhatsApp message id so a quoted reply can be mapped back to ONE draft. None when this push carries no draft (a model-failure card, or an empty draft)."""
    if item.get("fallback") or not str(item.get("draft") or "").strip():
        return None
    return {"review_id": item["review_id"], "reviewer": reviewer, "draft_sha": draft_digest(item["draft"]), "ts": float(now_ts), "kind": "card"}


def prune_review_pushes(pushes, now_ts, max_age_s=14 * 86400):
    """Remove card-push records older than max_age_s (same rule and shape as prune_bridge_ledger: unreadable timestamps are KEPT, never guessed at). Returns counts."""
    removed = kept_bad = 0
    for k in list(pushes.keys()):
        rec = pushes.get(k)
        try:
            age = float(now_ts) - float(rec["ts"])
        except Exception:                                            # noqa: BLE001
            kept_bad += 1
            continue
        if age > max_age_s:
            try:
                pushes.pop(k, None)
                removed += 1
            except Exception:                                        # noqa: BLE001
                pass
    return {"pushes_pruned": removed, "pushes_kept_bad_ts": kept_bad}


def classify_reviewer_reply(parsed, roster, quoted_is_known_card):
    """'review' | 'drop' | 'none': what the webhook does with an inbound message BEFORE treating it as a participant's question.
      review: a roster sender who sent exactly TUMA (quoting or not), or ANY text that quotes a card we pushed. It is consumed here: a reviewer's "TUMA" must never become a question to the model.
      drop:   a NON-roster sender quoting one of our cards. Nothing is sent to them and nothing is approved.
      none:   everything else (an ordinary participant message, including a roster number chatting normally)."""
    is_roster = is_reviewer_number(parsed.get("sender"), roster)
    if is_roster and (is_reply_approve_word(parsed.get("text")) or quoted_is_known_card):
        return "review"
    if quoted_is_known_card and not is_roster:
        return "drop"
    return "none"


# ═══ THE INBOUND INVARIANT (founder, 2026-12-02) ═════════════════════════════════════════════════════════════════════════════════════════════════
# EVERY inbound message from a participant ends in EXACTLY ONE outcome: a reply, a held review item, or a deliberate no-reply that is LOGGED with a reason and stored as a row. Never silence.
# Found live (2026-12-02 17:33 EAT): "ndiyo" produced nothing. The cause was in the BRIDGE (one fetch, no retry: bridge/forward.mjs), not here -- but the audit that followed found this side had
# silent exits of its own (a non-roster card quote and an exception only printed; a FUTA confirmation that expired in a race, or arrived while a deletion ran, returned a status and nothing else).
# The webhook's dispatch is therefore ONE PURE FUNCTION whose branches each name their outcome class, so a test can enumerate every message shape and prove none maps to "nothing".
INBOUND_OUTCOME = {
    "review_reply": "consumed_by_review",     # a roster reviewer's TUMA / quoted reply: a review interaction, answered by the review path (never a participant question)
    "dropped_not_roster": "logged_no_reply",  # a NON-roster sender quoting one of our cards: nothing is sent or approved; a ROW records it
    "greeting": "reply",
    "media_prompt": "reply",                  # an uncaptioned voice note / sticker / image / document / video: the one approved string (2026-12-07)
    "futa": "reply",                          # the confirmation prompt
    "opt_out": "reply",                       # the opt-out confirmation
    "futa_confirm": "reply",                  # the deletion acknowledgement (or a deliberate, logged swallow while a deletion already runs)
    "answer": "reply_or_held",                # the normal path: a reply, a held review item, or the standard fallback; always a transcript row
}


def inbound_branch(parsed, reviewer_class, futa_pending):
    """Which branch of the webhook a parsed inbound message takes. PURE; the webhook uses THIS function (tests/test_inbound_invariant.py enumerates it).
    `reviewer_class` is classify_reviewer_reply's verdict; `futa_pending` is True only when this sender has a LIVE deletion request waiting for its NDIO.
    A confirmation word (ndio / ndiyo, any case) goes to the FUTA confirmation ONLY with a live pending request. With none it is an ordinary message and falls through to normal handling."""
    if reviewer_class == "review":
        return "review_reply"
    if reviewer_class == "drop":
        return "dropped_not_roster"
    kind = (parsed or {}).get("kind")
    if kind == "greeting":
        return "greeting"
    if kind == "media":
        return "media_prompt"
    if kind == "futa":
        return "futa"
    if kind == "opt_out":
        return "opt_out"
    if futa_confirm_word((parsed or {}).get("text")) and bool(futa_pending):
        return "futa_confirm"
    return "answer"


CHECK_ONLY_PREFIX = "CHECKONLY-"


def is_check_only(parsed, sender_hash, test_hashes):
    """A CHECK-ONLY delivery (founder, 2026-12-04): the post-deploy end-to-end check. True ONLY when the WhatsApp message id carries CHECK_ONLY_PREFIX AND the sender is a declared TEST sender. Anything else
    (no id, another prefix, a participant, no test list, an unreadable hash) is an ordinary message: fail closed, because a check-only message is DISCARDED and a real question must never be."""
    mid = (parsed or {}).get("message_id")
    if not isinstance(mid, str) or not mid.startswith(CHECK_ONLY_PREFIX):
        return False
    return bool(sender_hash) and sender_hash in (test_hashes or ())


def phrase_switch_on(raw):
    """THE PHRASE STEP IS OFF BY DECISION (founder, 2026-12-04: measured worse than v1). It runs only when CORE_V2_PHRASE_ENABLED is EXPLICITLY on, whatever CORE_V2_PHRASE_SENDERS lists: a list entry in a
    founder-only Secret cannot silently switch it on. Unset, blank or unparseable = OFF."""
    return str(raw or "").strip().lower() in ("1", "true", "yes", "on")


def qwen_writer_on(raw):
    """THE QWEN WRITER SWITCH (founder, 2026-12-09). ON only when CORE_V2_QWEN_WRITER is EXPLICITLY on; unset, blank, a typo or anything unparseable is OFF (the 8B v1 path writes, as today). When on, EVERY non-retry sender
    goes through v2 with the phrase step, so the trained Qwen (through chike-core, with the short prompts) writes the answer. The 8B stays deployed: it is the automatic fallback and the instant rollback."""
    return str(raw or "").strip().lower() in ("1", "true", "yes", "on")


def inbound_seen_key(parsed):
    """The de-duplication key for a re-delivered message, or None when the delivery carried no id (then nothing can be de-duplicated and the message is processed once as before)."""
    mid = (parsed or {}).get("message_id")
    return f"in:{mid}" if isinstance(mid, str) and mid.strip() else None


def reply_approve_verdict(*, roster, sender, text, quoted_id, push, item, now=None):
    """Pure. {"action": "approve"|"ignore", "code", "reviewer", "name", "reply"} -- `reply` is the one short line to send the reviewer (None for a stranger).
    Every check is its own refusal; see the block comment above for the order and the reason for each."""
    now = now or datetime.now(timezone.utc)
    d = _local_digits(sender)
    seat = next(((n, nm) for n, nm in (roster or ()) if d and _local_digits(n) == d), None)
    if seat is None:
        return {"action": "ignore", "code": "not_roster", "reviewer": None, "name": None, "reply": None}
    number, name = seat

    def no(code, **fmt):
        return {"action": "ignore", "code": code, "reviewer": number, "name": name, "reply": REPLY_REASONS[code].format(**fmt) if fmt else REPLY_REASONS[code]}
    if not quoted_id:
        return no("no_quote")
    if not isinstance(push, dict) or not push.get("review_id"):
        return no("unknown_card")
    if push.get("reviewer") != number:
        return no("wrong_reviewer")
    if not is_reply_approve_word(text):
        return no("not_tuma")
    if not isinstance(item, dict):
        return no("card_gone")
    if item.get("review_id") != push.get("review_id"):
        return no("unknown_card")                                    # the stored card points at a different draft than the queue holds: refuse, never guess
    if item.get("status") != "pending":
        return no("decided", status=item.get("status"), by=item.get("decided_by_name") or "?")
    if item.get("fallback") or not str(item.get("draft") or "").strip():
        return no("no_draft")
    if push.get("draft_sha") != draft_digest(item.get("draft")):
        return no("draft_changed")
    holder = item.get("claimed_by")
    if holder and holder != number and not _claim_expired(item, now):
        return no("held_by_other", holder=next((nm for n, nm in (roster or ()) if n == holder), "mtu mwingine"))
    return {"action": "approve", "code": "approve", "reviewer": number, "name": name, "reply": None}


# ── THE ROUTE IS STORED ON EVERY REVIEW ITEM, hot and archived (founder, 2026-11-28) ─────────────────────────────────────────────────────────────────────
# Archived items carried no route (36 of 36 on 2026-11-27: they predate `answer_path`), so per-route outcomes from real participants could not be computed. `stamp_route` writes an explicit `route`
# (+ `routes`) beside the trace; `archive_record` derives it for anything that lacks one. A legacy item with no path says "unknown" -- it is NEVER back-filled by re-running the router on its question,
# because the router today is not the route that was taken then.
def stamp_route(item):
    rts = item_routes(item)
    item["routes"] = list(rts)
    item["route"] = rts[0] if len(rts) == 1 else "+".join(sorted(set(rts)))
    return item


def apply_decision(item, action, *, reviewer=None, edited=None, reason=None,
                   reviewer_name=None, now=None):
    """(updated item, text to send or None). Pure — no I/O, so the rules are testable.

    ⛔ A REASON IS REQUIRED FOR EVERY DEPARTURE FROM THE DRAFT, and the requirement is
    enforced here rather than in the UI. A UI-only check is bypassed by the first curl, and
    an edit with no reason is a correction whose *label* is missing — which is the entire
    value of the edit. `send` needs no reason: agreeing with the draft is the null decision.

    ⛔⛔ AND THE CLAIM IS REQUIRED, CHECKED HERE RATHER THAN AT THE ENDPOINT. The race that
    matters is not two sends — it is one reviewer SENDING while another WITHHOLDS, which
    delivers an answer a human had just decided to withhold. Checking the lock in the HTTP
    layer would leave `apply_decision` usable without it by the next caller, and the next
    caller is a sweeper, a backfill script or a test.
    """
    if item.get("status") != "pending":
        raise ValueError(f"review {item.get('review_id')} is already "
                         f"{item.get('status')!r} — a decision is taken once")
    if action not in REVIEW_ACTIONS:
        raise ValueError(f"unknown review action {action!r}; expected one of {REVIEW_ACTIONS}")
    if not reviewer:
        raise ValueError("a decision needs the reviewer who took it — an unattributed "
                         "decision cannot be read back per reviewer, which is the whole "
                         "reason a roster is auditable")
    now = now or datetime.now(timezone.utc)
    holder = item.get("claimed_by")
    if not holder or _claim_expired(item, now):
        raise ValueError(f"review {item.get('review_id')} is not claimed (or the claim has "
                         f"expired) — claim it before acting, so two reviewers cannot both "
                         f"decide")
    if holder != reviewer:
        raise ValueError(f"review {item.get('review_id')} is claimed by another reviewer "
                         f"until {item.get('claim_expires_at')} — only the holder may act")
    if action in ("edit", "withhold") and not (reason or "").strip():
        raise ValueError(f"action {action!r} requires a reason — the reason is the label on "
                         f"the correction and is the most valuable field in the record")
    if action == "edit" and not (edited or "").strip():
        raise ValueError("action 'edit' requires the edited text")

    out = dict(item)
    out["status"] = {"send": "sent", "edit": "edited", "withhold": "withheld",
                     "retry": "retried"}[action]
    out["decided_by"] = reviewer
    out["decided_by_name"] = reviewer_name or number_tail(reviewer)
    out["decided_ts"] = now.isoformat(timespec="seconds")
    out["edit_reason"] = (reason or "").strip() or None
    if action == "send":
        out["final"] = item["draft"]
    elif action == "edit":
        out["final"] = edited.strip()
    else:
        out["final"] = None        # withhold and retry send NOTHING to the participant
    try:
        decided = datetime.fromisoformat(out["decided_ts"])
        held = datetime.fromisoformat(item["ts_held"])
        pushed = datetime.fromisoformat(item["first_notified_at"])             if item.get("first_notified_at") else held
        out["decision_latency_s"] = int((decided - pushed).total_seconds())       # from the PUSH
        out["time_from_question_s"] = int((decided - held).total_seconds())      # the old figure
    except Exception:                                                # noqa: BLE001
        out["decision_latency_s"] = None
    # `draft` is never touched. Asserted here rather than trusted, because a dict copy that
    # later grows an in-place edit somewhere would destroy the dataset silently.
    assert out["draft"] == item["draft"], "the draft must survive every decision verbatim"
    return out, out["final"]


_PUSH_FACTS_MAX = 5
_PUSH_FACT_CHARS = 180


# ── A PARTICIPANT WHO RE-SENDS A QUESTION CREATES A SECOND DRAFT (founder, 2026-11-12) ────────────────────────
#
# When two review links failed the participant re-sent both questions, and four drafts -- two PAIRS -- were pending for
# one person. Approving both of a pair delivers the same answer twice. Nothing on the card said so. The flag is a pure
# function over the queue: another PENDING draft from the SAME sender whose question is the same or near-identical.
# Word-set Jaccard, because the pairs differ by one word ("nisajili" vs "nijiandikishe") as often as by none -- and a
# near-identical question is exactly the one a reviewer should not answer twice.
DUPLICATE_THRESHOLD = 0.75


def _qwords(q):
    return set(_re_tok.findall(r"[a-z0-9']+", str(q or "").lower()))


def question_similarity(a, b) -> float:
    wa, wb = _qwords(a), _qwords(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def pending_duplicates(item, items, threshold=DUPLICATE_THRESHOLD):
    """review_ids of OTHER pending drafts from the same sender with a same / near-identical question."""
    out = []
    for o in items:
        if o.get("review_id") == item.get("review_id") or o.get("status") != "pending":
            continue
        if o.get("sender_hash") != item.get("sender_hash") or not item.get("sender_hash"):
            continue
        if question_similarity(o.get("question"), item.get("question")) >= threshold:
            out.append(o.get("review_id"))
    return out


DUPLICATE_WARNING_SW = ("⚠️ MARUDIO: swali linalofanana au linalokaribia kufanana kutoka kwa mteja huyu tayari "
                        "linasubiri ({n}). Usijibu kitu kimoja mara mbili — zuia rasimu moja.")
DUPLICATE_WARNING_EN = ("DUPLICATE: a same or near-identical question from this sender is already pending ({n}). "
                        "Do not answer the same thing twice -- withhold one draft.")


# ── AN EMPTY EVIDENCE PANEL MUST BE IMPOSSIBLE TO MISTAKE FOR "NOTHING TO CHECK" (2026-11-12) ──────────────
#
# Every one of the first 7 drafts ever held reached the reviewer with NO engine working and NO facts -- the panel
# was empty because ChikeModel.run returned only the reply -- and nothing said so loudly. The push did print
# "VIGEZO VILIVYOTUMIKA (0)" and "HESABU YA MFUMO: hakuna", in the same quiet type as everything else: the
# information was technically present and visually identical to a draft that simply had nothing to check.
#
# So the rule is stated as a pure function, used by the push, BOTH cards and /health, and pinned by tests:
#   ok             the draft carries engine working or retrieved facts
#   deterministic  the text is the engine's / canned copy (path engine:*, clarification, refusal): there is no
#                  model-written claim on the card to verify, so an empty panel is the correct state
#   none           a MODEL answer (path 'fact') with no facts and no working: nothing to check it against
#   path_missing   no path recorded at all -- the signature of the evidence pipeline being broken again
#   not_applicable the model failed and this is the canned apology
EVIDENCE_LOUD = ("none", "path_missing")

EVIDENCE_WARNING_SW = ("⚠️⚠️ HAKUNA USHAHIDI — rasimu hii haina hesabu ya mfumo wala vigezo vilivyotumika. "
                       "HAKUNA CHOCHOTE cha kuilinganisha nacho. Usiidhinishe kwa sababu inasomeka vizuri: "
                       "izuie, au ithibitishe mwenyewe na TRA.")
EVIDENCE_WARNING_EN = ("NO EVIDENCE: this draft has no engine working and no retrieved facts, so there is "
                       "NOTHING on this card to check it against. Do not approve it because it reads well "
                       "-- withhold it, or verify it against TRA yourself.")
EVIDENCE_PATH_MISSING = ("(The answer path was not recorded at all -- the evidence pipeline itself may be "
                         "broken. Tell the developer.)")


def evidence_state(item) -> str:
    if item.get("fallback"):
        return "not_applicable"
    if item.get("engine_working") or item.get("facts"):
        return "ok"
    path = item.get("answer_path")
    if path and (str(path).startswith("engine:") or path in ("clarification", "coverage_refusal", "refusal")):
        return "deterministic"
    return "none" if path else "path_missing"


def evidence_is_loud(item) -> bool:
    return evidence_state(item) in EVIDENCE_LOUD


# ── THE UNSUPPORTED-FIGURE FLAG (2026-11-22, founder: FLAG-ONLY while every model reply is reviewed) ─────────────────────────────────────────────────────────────────────────────
# A money amount, a rate or a day/month/year count in a MODEL-WRITTEN fact-path draft that appears in NEITHER the question, NOR the served facts, NOR is one arithmetic step from the two, is shown to the reviewer as
# "figure not in served facts: X". NOTHING IS REWRITTEN AND NOTHING IS BLOCKED: the reply is unchanged and the reviewer decides. (A hedge/rewrite was priced read-only -- eval/controls/price_unsupported_figure_hedge_2026_11_22.py --
# and is NOT built: recall on the 60 wrong fact-path replies of the last full gate was 2/60, because 58 are wrong in ways that carry no unsupported figure, so a flag is the honest size of what this can do.)
#
# ⛔ KNOWN LIMIT, RECORDED NOT FIXED -- IT IS SUBJECT-BLIND. The test is "does this NUMBER appear anywhere in the support set", never "does it belong to THIS subject". A figure that is correct for one levy and attached to another passes whenever the
# right number is served for any other subject: an NHIF 0.5% passes when WCF 0.5% is served; a TZS 200,000,000 VAT limit stated as the EFD threshold passes when the VAT threshold row is served. The check finds INVENTED numbers, not MIS-ATTRIBUTED
# ones; the reviewer is the control for those, and nothing here claims otherwise (R41: a flag's absence is not "the figures are right").
#
# TWO TOKENIZER SLIPS FIXED BEFORE THIS WAS WIRED (found in the pricing, which read both as false positives on correct replies):
#   * an ACT YEAR is not money -- "Sheria ya Fedha 2025" read 2025 as TZS 2,025 because any bare number >= 1000 counted. A plain four-digit 1900-2100 with no unit and no currency before it is a year.
#   * a DECIMAL COMMA is not a thousands separator -- "asilimia 3,5" was read as 3 and 5. A comma followed by exactly one or two digits is a decimal ("3,5" = 3.5); exactly three digits is thousands ("3,500").
_UF_NUM = re.compile(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d+,\d{1,2}(?!\d)|\d+(?:\.\d+)?)(?![\d])")
_UF_UNIT_AFTER = re.compile(r"^\s*(milioni|million|elfu|laki|bilioni|billion|%|asilimia|siku|days?|miezi|months?|wiki|weeks?|miaka|years?)", re.IGNORECASE)
_UF_UNIT_BEFORE = re.compile(r"(tzs|sh\.?|shilingi|asilimia|siku|miezi|wiki|miaka|usd|\$)\s*$", re.IGNORECASE)
_UF_SCALE = {"milioni": 1_000_000, "million": 1_000_000, "elfu": 1_000, "laki": 100_000, "bilioni": 1_000_000_000, "billion": 1_000_000_000}


def _uf_value(raw):
    return float(raw.replace(",", ".")) if re.fullmatch(r"\d+,\d{1,2}", raw) else float(raw.replace(",", ""))


def _uf_is_year(raw):
    return bool(re.fullmatch(r"\d{4}", raw)) and 1900 <= int(raw) <= 2100


def _uf_figures(text):
    """[(raw, value, kind)] for each money amount, rate and day/month/year count in `text`. A small bare integer (a list marker, '3:2', an ordinal) and a bare year are not figures."""
    out = []
    t = text or ""
    for m in _UF_NUM.finditer(t):
        raw = m.group(1)
        v = _uf_value(raw)
        after = _UF_UNIT_AFTER.match(t[m.end():m.end() + 14])
        before = _UF_UNIT_BEFORE.search(t[max(0, m.start() - 12):m.start()])
        unit = (after.group(1).lower() if after else None) or (before.group(1).lower() if before else None)
        if unit in _UF_SCALE and after:
            out.append((raw, v * _UF_SCALE[unit], "money"))
        elif unit in ("%", "asilimia"):
            out.append((raw, v, "rate"))
        elif unit and re.match(r"siku|day|miezi|month|wiki|week|miaka|year", unit):
            out.append((raw, v, "count"))
        elif unit in ("tzs", "sh", "sh.", "shilingi", "usd", "$"):
            out.append((raw, v, "money"))
        elif v >= 1000 and not _uf_is_year(raw):
            out.append((raw, v, "money"))
    return out


def _uf_support(question, fact_texts, working):
    nums = set()
    for src in (question, working, *fact_texts):
        for raw in _UF_NUM.findall(str(src or "")):
            nums.add(_uf_value(raw))
    qn = {_uf_value(r) for r in _UF_NUM.findall(question or "")}
    derived = set()
    for a in qn:
        for b in nums | qn:
            for v in (a * b / 100.0, a * b, a + b, abs(a - b), (a / b) if b else None, (b / a) if a else None):
                if v is not None:
                    derived.add(round(v, 2))
    return nums, derived


def unsupported_figures(question, draft, facts=(), engine_working=None, model_calls=None):
    """The figures of a MODEL-WRITTEN fact-path draft that nothing in the exchange supports, as display strings. [] when nothing is unsupported OR the check does not apply (an engine reply, which carries its own working, or a draft the model
    did not write). Pure; never raises on odd input -- the caller stores None when it cannot run, which the card shows."""
    if engine_working or not isinstance(draft, str) or not draft.strip():
        return []
    if isinstance(model_calls, bool) or not isinstance(model_calls, int) or model_calls < 1:
        return []
    nums, derived = _uf_support(question, [str(f) for f in (facts or [])], engine_working)
    seen, out = set(), []
    for raw, v, kind in _uf_figures(draft):
        if v in nums or round(v, 2) in derived or raw in seen:
            continue
        seen.add(raw)
        out.append(raw + ("%" if kind == "rate" else ""))
    return out


UNSUPPORTED_FIGURE_SW = "⚠️ NAMBA ISIYO KWENYE VIGEZO: {figs} — thibitisha chanzo kabla ya kuidhinisha."
UNSUPPORTED_FIGURE_EN = "Figure not in served facts: {figs} — check the source before approving."
UNSUPPORTED_FIGURE_NOT_RUN = "(Ukaguzi wa namba haukufanya kazi kwa rasimu hii — soma namba zote mwenyewe. / The figure check did not run for this draft.)"


def unsupported_figure_lines(item):
    """[] when nothing to say; otherwise the card/push lines. A check that could not run is said so (None), because a missing signal must itself be a signal (R41)."""
    flagged = item.get("unsupported_figures", "unset")
    if flagged is None:
        return [UNSUPPORTED_FIGURE_NOT_RUN]
    if not flagged or flagged == "unset":
        return []
    figs = ", ".join(str(x) for x in flagged)
    return [UNSUPPORTED_FIGURE_SW.format(figs=figs), UNSUPPORTED_FIGURE_EN.format(figs=figs)]


# ── THE REVIEW TIMEOUT (founder's decision, 2026-11-13 -- a CHANGE TO THE R7 READING, recorded in CLAUDE.md) ─────────
#
# BEFORE: every reply is read by a human. AFTER: every MODEL-GENERATED reply is read by a human; a deterministic engine
# answer may send after 15 minutes unreviewed. A draft not reviewed within `after_s` of becoming reviewable is either
#   * AUTO-SENT, prefixed plainly as an automated calculation not yet checked by a person -- ONLY if NO MODEL-WRITTEN
#     WORD IS IN IT (see engine_only_verdict), or
#   * left in review, and the participant gets ONE holding message (no figures, no rates) with TRA's contact.
#
# ⛔ "path: engine:*" IS NOT THE SAME AS "NO MODEL TEXT". On the compute path the reply is a MODEL-WRITTEN body with the
# engine's working appended (Orchestrator._render), and the fidelity guards exist precisely because that body can be wrong.
# Measured over the 400 gate questions (eval/controls/measure_autosend_population_2026_11_13.py): the literal rule would
# match 99 and 81 of them contain a model-written sentence; only 18 are model-free. The rule the founder stated -- "model-path
# answers never send unreviewed" -- is enforced on `model_calls == 0`, an explicit ZERO from the orchestrator's own counter.
# Anything else (missing, None, unknown, > 0) fails CLOSED.
AUTOSEND_AFTER_S = 900.0
AUTOSEND_NAME = "AUTO-SEND (engine answer, no person read it)"
AUTOSEND_PREFIX = ("Hii ni hesabu ya kiotomatiki ya mfumo — bado haijakaguliwa na mtu. "
                   "(Automated calculation, not yet checked by a person.)\n\n")
# THE URGENT-CONTACT LINE FOLLOWS THE QUESTION'S TOPIC (founder, 2026-11-13: the first version always named TRA, even for a licence
# question the answer itself sent to BRELA). Every contact below was READ FROM THE AUTHORITY'S OWN SITE on 2026-11-13 (R30: curl, not
# a guess), and nothing else is ever put in this message: a holding message that carried a figure or a rate would be an answer nobody
# reviewed (asserted in tests -- digits are allowed ONLY inside these registered contact strings).
#   TRA    tra.go.tz  (home + /index.php/contact-us): toll-free 0800 750 075, 0800 780 078, 0800 110 016; call centre 08:00-19:00 EAT Mon-Fri
#   BRELA  brela.go.tz (home + /pages/contact-us): Simu +255 (0) 22 2212800 / +255 (0) 22 2180113   -- no toll-free line is published
#   NSSF   nssf.go.tz (home): 0800116773 (toll free), (255)(22) 2200037, customercare@nssf.go.tz
#   WCF    wcf.go.tz (home): 0800110028, +255 222 926 108 / 107, working hours 2:00 asubuhi - 11:00 jioni (08:00-17:00)
AUTHORITY_CONTACTS = {
    "tra": "TRA: piga bila malipo 0800 780 078 au 0800 750 075 (Jumatatu–Ijumaa, 08:00–19:00), au tembelea tra.go.tz",
    "brela": "BRELA: piga 022 2212800 au 022 2180113, au tembelea brela.go.tz",
    # 2026-11-17 (founder): a BUSINESS-LICENCE question is NOT a BRELA question for an ordinary trader. The Business Licensing Act (Cap.101 R.E.2023 s.6) delegates the choice of licensing authority to a Gazette order
    # (not located); BRELA's own newsletter says BRELA issues Category A licences (national / international businesses, since 1 July 2017) and local councils Category B. NO phone number: no council number is
    # published in one place, and a wrong number is worse than none. No digits, so the digits-only-in-registered-contacts test holds trivially.
    "licence": "Halmashauri ya eneo lako (BRELA kwa leseni za Kundi A)",
    "nssf": "NSSF: piga bila malipo 0800 116 773, au tembelea nssf.go.tz",
    "wcf": "WCF: piga bila malipo 0800 110 028 (08:00–17:00), au tembelea wcf.go.tz",
}
_HOLDING_HEAD = ("Jibu la swali lako bado linakaguliwa na mtu kabla ya kutumwa, kwa hiyo hatujalituma bado. "
                 "Tutakutumia mara litakapokaguliwa. Kwa jambo la dharura, wasiliana moja kwa moja na ")
# The generic form, used when the topic is not known: NO number, because naming a wrong authority is worse than naming none.
HOLDING_TEXT = _HOLDING_HEAD + "mamlaka husika."

# Topic -> authority. Deterministic and CONSERVATIVE: question text and the engine route only -- never the model's draft.
_WB = r"(?<![a-z0-9])"
_WE = r"(?![a-z0-9])"
_TOPIC_RES = {
    "nssf": _re_tok.compile(_WB + r"(nssf|mfuko wa hifadhi|hifadhi ya jamii|michango ya nssf)" + _WE, _re_tok.I),
    "wcf": _re_tok.compile(_WB + r"(wcf|mfuko wa fidia|fidia ya wafanyakazi|workers.? compensation)" + _WE, _re_tok.I),
    "licence": _re_tok.compile(_WB + r"(leseni|licen[cs]e)" + _WE, _re_tok.I),
    "brela": _re_tok.compile(_WB + r"(brela|jina la biashara|business name|usajili wa (kampuni|biashara)|"
                             r"kusajili (kampuni|biashara)|annual return|ritani ya mwaka)" + _WE, _re_tok.I),
    "tra": _re_tok.compile(_WB + r"(vat|paye|sdl|efd|tra|tin|kodi|ushuru|risiti|withholding|wht|presumptive|makadirio|"
                           r"income tax|skills development levy)" + _WE, _re_tok.I),
}
_PATH_TOPICS = {"nssf": "nssf", "wcf": "wcf", "sdl": "tra", "paye": "tra", "vat_registration": "tra", "efd_requirement": "tra",
                "presumptive": "tra", "corporate_tax": "tra", "partnership_tax": "tra", "rent_wht": "tra"}


# ⛔ NO TANZANIAN AUTHORITY FOR A QUESTION THAT IS NOT ABOUT TANZANIA (founder, 2026-11-26): a football question and a foreign-country question
# were told to contact TRA. These are matched on the QUESTION only and WIN over every topic cue: the holding message then carries the generic
# "mamlaka husika" and no number. Word-bounded, named things only. TRADE-OFF, stated: a cross-border question that names a country (e.g. exporting
# to Kenya) also gets the generic line -- the conservative direction, because naming no authority is cheaper than naming the wrong one.
_OFFTOPIC_RE = _re_tok.compile(
    _WB + r"(mpira|kandanda|football|soccer|simba sc|yanga|azam fc|ligi kuu|premier league|la liga|champions league|uefa|fifa|"
          r"kombe la dunia|world cup|taifa stars|messi|ronaldo|"
          r"kenya|uganda|rwanda|burundi|zambia|malawi|msumbiji|mozambique|congo|drc|nigeria|ghana|ethiopia|afrika kusini|south africa|"
          r"uingereza|united kingdom|marekani|america|usa|china|uchina|india|dubai|ulaya|europe|kra|ura|rra|sars|hmrc|irs)" + _WE, _re_tok.I)


def holding_authorities(item):
    """Ordered list of authority keys for the holding message; [] when the topic is not known (or is more than two things),
    and ALWAYS [] for a football or foreign-country question (see _OFFTOPIC_RE)."""
    if _OFFTOPIC_RE.search(str(item.get("question") or "")):
        return []
    found = []
    for part in str(item.get("answer_path") or "").split("+"):
        if part.startswith("engine:"):
            k = _PATH_TOPICS.get(part.split(":")[1])
            if k and k not in found:
                found.append(k)
    q = str(item.get("question") or "")
    for k in ("nssf", "wcf", "licence", "brela", "tra"):
        if _TOPIC_RES[k].search(q) and k not in found:
            found.append(k)
    return found if 1 <= len(found) <= 2 else []


def holding_text(item):
    """The ONE holding message for `item`: fixed text + the contact line of the topic's authority (or 'mamlaka husika')."""
    keys = holding_authorities(item)
    if not keys:
        return HOLDING_TEXT
    return _HOLDING_HEAD + " na ".join(AUTHORITY_CONTACTS[k] for k in keys) + "."


def parse_autosend(flag, after_s):
    """(enabled, after_s). FAIL-CLOSED: the timeout is ON only for an explicit "1"/"true"/"yes" AND a sane positive
    number of seconds; a typo in either turns the WHOLE timeout OFF (every draft then simply waits for a human, which
    is the safe direction). /health reports the parsed result."""
    on = str(flag or "").strip().lower() in ("1", "true", "yes")
    try:
        secs = float(after_s) if after_s not in (None, "") else AUTOSEND_AFTER_S
    except (TypeError, ValueError):
        return False, AUTOSEND_AFTER_S
    if not (60.0 <= secs <= 24 * 3600.0):
        return False, AUTOSEND_AFTER_S
    return on, secs


# ⛔ ROUTE ALLOWLIST for the unreviewed send (2026-11-16, founder's decision, a NARROWING of the R7 amendment). `model_calls == 0` says
# no model wrote a word; it does not say the route's content has earned an unreviewed send. A route is eligible ONLY if named here,
# so a NEW engine route is not eligible until someone adds it on purpose -- unknown = not eligible (fails closed). The fixed statutory
# statements (notice, severance, overtime, annual leave, VAT time of supply) are model-free and DELIBERATELY ABSENT: during the pilot
# they go to review like a model answer, but with a correct draft. They are also named in the exclusion set so the refusal reason
# says why, and so deleting the allowlist entry alone cannot re-admit them.
AUTOSEND_ELIGIBLE_ENGINE_ROUTES = frozenset({
    "engine:sdl", "engine:nssf", "engine:paye", "engine:wcf", "engine:minimum_wage", "engine:vat_registration",
    "engine:presumptive", "engine:partnership_tax", "engine:rent_wht"})
# 2026-11-17 (founder, FAIL CLOSED): "engine:corporate_tax" was REMOVED from the allowlist. Set #2's two dividend-withholding questions (s2_15, s2_18) were answered model-free by this engine with the CORPORATE
# INCOME TAX rate -- a wrong-topic reply that was eligible to auto-send. It returns only on the founder's explicit word, after the wrong-topic audit clears it (PROGRESS 4ai). Listing it in the EXCLUDED set (as
# fixed_statement is) would make a bare re-add of the entry fail a test; see tests/test_autosend_wrong_topic.py.
# 2026-12-08 (founder): "engine:efd_requirement" REMOVED from the allowlist and named here: the EFD engine was rewritten to TRA's published rule (not yet read by a reviewer in a batch). It returns only on the founder's word,
# after a reviewer has read a batch of the new EFD answers (tests/test_autosend_wrong_topic.py).
AUTOSEND_EXCLUDED_ENGINE_ROUTES = frozenset({"engine:fixed_statement", "engine:corporate_tax", "engine:efd_requirement"})
# 2026-11-26 (founder): an AMOUNT-BEARING rent reply ("Ikiwa wewe ni wakala wa kuzuia: 10% × X = Y") is reviewed like a model answer; only the plain rent STATEMENT may auto-send.
# FAIL-CLOSED: any multiplication sign in a rent working/draft counts as amount-bearing, so a reworded line cannot slip past the exact marker. The first marker is held verbatim
# in chike/rules_engine/rent_wht.py (AMOUNT_BEARING_MARKER); tests/test_rent_wht_amount_line.py asserts they agree.
AMOUNT_BEARING_RENT_MARKERS = ("Ikiwa wewe ni wakala wa kuzuia: 10% ×", "×")


def engine_only_verdict(item):
    """(bool, reason). True ONLY for a reply with no model-written word in it.

    Every condition is positive and explicit, so a stored item that predates a field (or a field that failed to arrive)
    can never qualify by omission: missing = no."""
    if item.get("fallback"):
        return False, "fallback reply"
    path = str(item.get("answer_path") or "")
    if not path:
        return False, "no answer path recorded"
    for part in path.split("+"):
        if not part.startswith("engine:") or part.endswith(":ask"):
            return False, f"path {path!r} is not engine-only"
        if part in AUTOSEND_EXCLUDED_ENGINE_ROUTES:
            return False, f"route {part!r} is excluded from unreviewed sending during the pilot (reviewed like a model answer)"
        if part not in AUTOSEND_ELIGIBLE_ENGINE_ROUTES:
            return False, f"route {part!r} is not on the auto-send allowlist (unknown route: fails closed)"
    if not str(item.get("engine_working") or "").strip():
        return False, "no deterministic working"
    if "engine:rent_wht" in path.split("+") and any(m in str(item.get("engine_working") or "") + str(item.get("draft") or "") for m in AMOUNT_BEARING_RENT_MARKERS):
        return False, "amount-bearing rent reply: reviewed like a model answer (founder, 2026-11-26)"
    if evidence_is_loud(item):
        return False, "the evidence block is empty"
    guards = item.get("guards")
    if not isinstance(guards, list):
        return False, "guard record missing"
    if guards:
        return False, f"a guard fired ({', '.join(map(str, guards))})"
    calls = item.get("model_calls")
    if isinstance(calls, bool) or not isinstance(calls, int):
        return False, "model-call count unknown"
    if calls != 0:
        return False, f"the model was called {calls} time(s): a model-written sentence may be in the reply"
    if not str(item.get("draft") or "").strip():
        return False, "empty draft"
    return True, "engine-only, model-free, no guard, evidence present"


def _held_clock(item):
    """When the draft became REVIEWABLE (not when the question arrived: a cold GPU start is not review time)."""
    for k in ("held_at", "first_notified_at", "ts_held"):
        v = item.get(k)
        if v:
            try:
                d = datetime.fromisoformat(v)
                return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
            except Exception:                                        # noqa: BLE001
                continue
    return None


def autosend_verdict(item, now=None, after_s=AUTOSEND_AFTER_S, enabled=True):
    """(action, reason): 'off' | 'never' | 'wait' | 'auto_send' | 'hold_notice' | 'done'. Pure.

    A claimed, unexpired draft WAITS (a person has it open: acting under them is a race, and they are by definition
    reviewing). Nothing here ever returns auto_send for a draft that engine_only_verdict rejects."""
    if not enabled:
        return "off", "review timeout is off"
    if item.get("status") != "pending":
        return "never", "not pending"
    now = now or datetime.now(timezone.utc)
    held = _held_clock(item)
    if held is None:
        return "wait", "no usable hold time"
    if (now - held).total_seconds() < float(after_s):
        return "wait", "inside the review window"
    if item.get("claimed_by") and not _claim_expired(item, now):
        return "wait", "a reviewer has it open"
    ok, why = engine_only_verdict(item)
    if ok:
        return ("done", "already auto-sent") if item.get("auto_sent_ts") else ("auto_send", why)
    if item.get("holding_notice_ts"):
        return "done", "holding notice already sent"
    return "hold_notice", why


def autosend_text(item):
    """EXACTLY what an auto-send sends: the plain prefix + the stored draft. Nothing else, no model call."""
    return AUTOSEND_PREFIX + str(item.get("draft") or "").strip()


def autosend_note(item, now=None, after_s=AUTOSEND_AFTER_S, enabled=True):
    """(sw, en) banner for a card / push, or None. Says plainly what will happen to this draft if nobody acts."""
    if item.get("status") == "auto_sent":
        return ("⚠️ ILITUMWA KIOTOMATIKI saa " + str(item.get("auto_sent_ts") or "?")
                + " bila mtu kuisoma — iangalie sasa.",
                "AUTO-SENT at " + str(item.get("auto_sent_ts") or "?") + " with NO person having read it -- check it now.")
    if not enabled or item.get("status") != "pending":
        return None
    held = _held_clock(item)
    when = ((held + timedelta(seconds=float(after_s))).strftime("%H:%M UTC") if held else "?")
    ok, why = engine_only_verdict(item)
    if ok:
        return (f"⏱️ AUTO-SEND: jibu hili la injini (halina maneno ya modeli) litatumwa lenyewe saa {when} usipoliangalia.",
                f"AUTO-SEND: this model-free engine answer SENDS ITSELF at {when} unless you act.")
    if any(part in AUTOSEND_EXCLUDED_ENGINE_ROUTES for part in str(item.get("answer_path") or "").split("+")):
        return (f"⏱️ JIBU LA SHERIA (halina modeli): halitatumwa lenyewe — linahitaji mtu aliyekagua. Saa {when} mteja atapata ujumbe wa kusubiri tu.",
                f"FIXED STATEMENT (model-free, a correct draft): reviewed like a model answer, never auto-sent. At {when} the participant gets a holding message only.")
    return (f"⏱️ JIBU LA MODELI: halitatumwa bila kukaguliwa. Saa {when} mteja atapata ujumbe wa kusubiri tu.",
            f"MODEL ANSWER: never auto-sent. At {when} the participant gets a holding message only ({why}).")


def latency_summary(items, now=None, window_s=86400.0, target_s=900.0, test_hashes=()):
    """Question-to-delivery over the last `window_s`, median and worst, how many exceeded `target_s`, and WHY.

    Delivery = the moment the answer was handed to WhatsApp and accepted (`decided_ts`; for an auto-send, `auto_sent_ts`).
    Cause of an over-target answer: `gpu_or_model` when the model's own time was at least as long as the human wait, else
    `review_wait`; `cold_start` is the subset where the model took >= 30 s. Withheld drafts are not deliveries. Pending
    drafts older than the target are counted separately (`undelivered_over_target`) -- they are the worst latencies and
    must not vanish from a figure computed over delivered answers only. Test senders are reported in `including_test`."""
    now = now or datetime.now(timezone.utc)

    def one(rows):
        totals, over, causes, cold, autos, undeliv = [], 0, {"review_wait": 0, "gpu_or_model": 0}, 0, 0, 0
        for i in rows:
            held0 = None
            try:
                held0 = datetime.fromisoformat(i.get("ts_held"))
                held0 = held0 if held0.tzinfo else held0.replace(tzinfo=timezone.utc)
            except Exception:                                        # noqa: BLE001
                held0 = None
            if held0 is None:
                continue
            if i.get("status") == "pending":
                if (now - held0).total_seconds() > target_s and (now - held0).total_seconds() <= window_s * 7:
                    undeliv += 1
                continue
            if i.get("status") not in ("sent", "edited", "auto_sent") or i.get("send_ok") is not True:
                continue
            stamp = i.get("auto_sent_ts") if i.get("status") == "auto_sent" else i.get("decided_ts")
            try:
                done = datetime.fromisoformat(stamp)
                done = done if done.tzinfo else done.replace(tzinfo=timezone.utc)
            except Exception:                                        # noqa: BLE001
                continue
            if (now - done).total_seconds() > window_s:
                continue
            total = max(0.0, (done - held0).total_seconds())
            totals.append(total)
            autos += 1 if i.get("status") == "auto_sent" else 0
            if total > target_s:
                over += 1
                model_s = float(i.get("model_latency_ms") or 0) / 1000.0
                if model_s >= total - model_s:
                    causes["gpu_or_model"] += 1
                    cold += 1 if model_s >= 30 else 0
                else:
                    causes["review_wait"] += 1
        totals.sort()
        return {"delivered": len(totals),
                "median_s": (int(totals[len(totals) // 2]) if totals else None),
                "worst_s": (int(totals[-1]) if totals else None),
                "over_target": over, "over_target_causes": causes, "over_target_cold_start": cold,
                "auto_sent": autos, "undelivered_over_target": undeliv}

    # classify by the flag AND by the designated test-sender hashes, so rows written before TEST_SENDERS existed are not read as
    # real participants (2026-11-13: an old tester row made `real_participants` show one delivery with a 21-hour latency).
    real = [i for i in items if not _is_test_item(i, test_hashes)]
    return {"window_hours": window_s / 3600.0, "target_s": target_s,
            "real_participants": one(real), "including_test_senders": one(list(items)),
            "_note": ("question-to-delivery; the question time is the row timestamp, the delivery time is when WhatsApp accepted "
                      "the send (receipt lag is separate). An over-target answer is `review_wait` if the human wait was longer "
                      "than the model's own time, else `gpu_or_model`.")}


def notification_text(item, link, reviewer_name=None, renotify=False, autosend_note_text=None):
    """The WhatsApp push a reviewer receives the moment a draft is ready.

    ⚠️ THE DRAFT IS INCLUDED IN FULL AND THE EVIDENCE IS SUMMARISED, NOT OMITTED. A
    notification that only says "a draft is waiting" makes the reviewer open a page before
    they know whether they can act now — which on a bad connection means they do not, and
    the draft waits for the next person. Median reply is 197 characters, so the whole thing
    fits in a WhatsApp message comfortably.

    The ENGINE WORKING is quoted because it is the one part a reviewer can check arithmetic
    against. The FACTS SERVED are quoted too, truncated and capped — a reviewer who can only
    see a count is being asked to approve the draft without seeing what it was grounded in,
    which is the rubber-stamping the R7 condition exists to prevent. The link carries them
    in full.

    ONE LINK, NOT THREE. Approve / edit / withhold are buttons on the page the link opens,
    and each is a POST. Three separate GET links would each be fetched by WhatsApp's own link
    preview the moment the message is delivered, so an "approve" link would fire before any
    human saw it.
    """
    if item.get("fallback"):
        return _model_failure_text(item, link, reviewer_name, renotify)
    head = ("🔁 KUPITIA TENA (bado hakuna aliyeshughulikia)" if renotify
            else "📋 RASIMU MPYA — inahitaji kupitiwa")
    who = f" · {reviewer_name}" if reviewer_name else ""
    lines = [f"{head}{who}"]
    dups = item.get("duplicates_pending") or []
    if dups:
        lines += [DUPLICATE_WARNING_SW.format(n=len(dups)), DUPLICATE_WARNING_EN.format(n=len(dups)), ""]
    if autosend_note_text:
        lines += [autosend_note_text[0], autosend_note_text[1], ""]
    if evidence_is_loud(item):
        # FIRST, before the question: a reviewer reading on a phone must meet this before the draft.
        lines += [EVIDENCE_WARNING_SW, EVIDENCE_WARNING_EN]
        if evidence_state(item) == "path_missing":
            lines.append(EVIDENCE_PATH_MISSING)
        lines.append("")
    lines += [f"Mteja: ...{item.get('sender_tail') or '????'}",
              "",
              f"SWALI: {item.get('question') or '(hakuna)'}",
             "",
             f"RASIMU: {item.get('draft') or '(hakuna)'}"]
    if item.get("engine_working"):
        lines += ["", f"HESABU YA MFUMO: {item['engine_working']}"]
    else:
        lines += ["", "HESABU YA MFUMO: hakuna — jibu hili limetoka kwa modeli na "
                      "kumbukumbu pekee, hivyo hakuna hesabu ya kuthibitisha."]
    facts = [str(f) for f in (item.get("facts") or [])]
    lines += [f"VIGEZO VILIVYOTUMIKA ({len(facts)}):"]
    for f in facts[:_PUSH_FACTS_MAX]:
        lines.append("• " + (f if len(f) <= _PUSH_FACT_CHARS else f[:_PUSH_FACT_CHARS] + "…"))
    if len(facts) > _PUSH_FACTS_MAX:
        lines.append(f"• …na {len(facts) - _PUSH_FACTS_MAX} zaidi kwenye kiungo")
    for _l in unsupported_figure_lines(item):
        lines.append(_l)
    if item.get("fallback"):
        lines += ["⚠️ FALLBACK — modeli haikujibu."]
    if item.get("error_class"):
        lines += [f"⚠️ {item['error_class']}"]
    lines += ["", "Fungua ili kuthibitisha, kuhariri au kuzuia:", link,
              "", "Hakuna jibu linalotumwa mpaka mtu abonyeze. Likikaa bila kushughulikiwa, "
                  "nitakumbusha tena."]
    return "\n".join(lines)


def _model_failure_text(item, link, reviewer_name=None, renotify=False):
    """THE MODEL FAILED, so there is no draft answer and this must not look like one. The old
    push put the apology under a 'RASIMU MPYA' header, so approving it read as approving
    Chike's answer when it sent the participant an apology instead of one."""
    head = ("🔁 KUPITIA TENA — MODELI IMESHINDWA" if renotify else "⛔ MODELI IMESHINDWA")
    who = f" · {reviewer_name}" if reviewer_name else ""
    lines = [f"{head}{who}",
             f"Mteja: ...{item.get('sender_tail') or '????'}",
             "",
             f"SWALI: {item.get('question') or '(hakuna)'}",
             "",
             f"HAKUNA RASIMU YA JIBU. Modeli haikujibu ({item.get('error_class') or 'hitilafu'}).",
             "",
             "Chagua kwenye kiungo:",
             "1) JARIBU TENA — swali linaulizwa tena, rasimu mpya inakuja kwako",
             "2) ANDIKA MWENYEWE — unaandika jibu, linatumwa baada ya kubonyeza",
             "3) TUMA SAMAHANI — mteja anapata: " + (item.get("draft") or "")[:70] + "…",
             "4) ZUIA — hakuna kinachotumwa",
             "", link,
             "", "Hakuna kinachotumwa mpaka mtu abonyeze."]
    return "\n".join(lines)


_REVIEWER_FIELDS = ("claimed_by", "decided_by", "released_from")


def reviewer_handle(signing_key, number):
    """What the ADMIN view shows for a reviewer: the same 10-hex handle their link carries, or -- if no
    signing key is configured -- an obviously-masked tail. NEVER the number: the admin JSON is pasted
    into tickets and chats, and a reviewer's phone number is not ours to publish."""
    if not number:
        return number
    if signing_key:
        return reviewer_id(signing_key, number)
    return "..." + number_tail(number)


def public_review_items(items, signing_key=None):
    """`items` safe to show an admin: reviewer numbers -> handles, participant `sender` removed.
    Applied to a COPY -- the stored queue is untouched."""
    out = []
    for i in items:
        j = {k: v for k, v in i.items() if k != "sender"}
        for f in _REVIEWER_FIELDS:
            if j.get(f):
                j[f] = reviewer_handle(signing_key, j[f])
        out.append(j)
    return out


def per_reviewer(items, signing_key=None):
    """Each reviewer's decisions, separately.

    Keyed by HANDLE (`reviewer_handle`), not by the reviewer's JID.

    ⛔ THE POINT OF A ROSTER'S AUDIT TRAIL. Aggregate numbers hide the one thing worth
    watching: a reviewer whose edit rate is far BELOW the others is not necessarily faster,
    they may be approving what the others would have caught. That cannot be seen in a pooled
    rate, and it is invisible without per-decision attribution — which is why `decided_by`
    is required rather than optional.
    """
    out = {}
    for i in items:
        who = i.get("decided_by")
        if not who or i.get("status") not in ("sent", "edited", "withheld"):
            continue
        who = reviewer_handle(signing_key, who)
        row = out.setdefault(who, {"name": i.get("decided_by_name"), "sent": 0, "edited": 0,
                                   "withheld": 0, "latencies": []})
        row[i["status"]] += 1
        if isinstance(i.get("decision_latency_s"), int):
            row["latencies"].append(i["decision_latency_s"])
    for who, row in out.items():
        n = row["sent"] + row["edited"] + row["withheld"]
        row["decided"] = n
        row["edit_or_withhold_rate"] = (
            None if not n else round((row["edited"] + row["withheld"]) / n, 3))
        lat = sorted(row.pop("latencies"))
        row["median_decision_latency_s"] = (None if not lat else lat[len(lat) // 2])
    return out


# How many participants ONE reviewer can supervise without review turning into skimming. Source:
# SUPERVISED_PILOT_RUNBOOK.md section 0 / eval/results/review_throughput_estimate_2026_10_10.json --
# "3 x 2 questions/day ~ 6 min/day to clear" is the row that fits "a few minutes a day" for one reviewer;
# 5 x 2 is ~10 and 10 x 2 is ~21. A planning figure, not a limit: /health MONITORS against it.
PARTICIPANTS_PER_REVIEWER = 3


def cohort_capacity(declared_size, reviewers):
    """What the declared cohort size implies about the roster. Pure, so /health and tests share it."""
    import math
    need = math.ceil(declared_size / PARTICIPANTS_PER_REVIEWER) if declared_size else 0
    capacity = reviewers * PARTICIPANTS_PER_REVIEWER
    return {
        "roster_reviewers": reviewers,
        "participants_per_reviewer": PARTICIPANTS_PER_REVIEWER,
        "sized_for_reviewers": need,
        # What THIS ROSTER can review properly, beside the declared ceiling -- the gap between the two is
        # the number the founder asked to keep visible (cap 15, one reviewer -> 3).
        "review_capacity_participants": capacity,
        "within_review_capacity": (None if not declared_size else need <= reviewers),
        "capacity_note": (
            None if not declared_size else
            (f"cohort of {declared_size} is sized for {need} reviewer(s); the roster has {reviewers}. "
             "Growing the cohort needs more reviewers on the roster FIRST (review depth is never the lever)."
             if need <= reviewers else
             f"the declared CEILING of {declared_size} is OVER what {reviewers} reviewer(s) can review "
             f"properly ({capacity} participants): invite only as many people as the roster can review, "
             f"and add reviewers before growing. Reviewing more than that starts to skim, which voids the "
             f"R7 reading.")),
    }


# ── THE PARTICIPANT DISCLOSURE: sent ONCE, AUTOMATICALLY, BEFORE THE ACK (founder, 2026-11-12) ───────
#
# "A disclosure that depends on me remembering will eventually be skipped, and dropping it voids the R7
# reading." So it is not a runbook step; it is code, and it is VERBATIM the founder's text (the runbook's
# §8a copy is asserted equal to this constant in tests, so the two cannot drift apart).
# THE FIRST-CONTACT MESSAGE (founder, 2026-11-27): ONE message for every NEW number, whatever they send first, replacing BOTH the separate disclosure
# and the welcome for that number. It is an AMENDMENT TO THE R7 DISCLOSURE READING (docs/decisions/2026-11-27_first_contact_message.md): it carries every
# limb of the old disclosure in new wording (tests/test_first_contact.py pins each limb so none can drop silently). Existing numbers are unchanged: they have
# already been told, and keep the returning-user WELCOME. `DISCLOSURE_TEXT` is kept as the name every code path already uses for "the message sent once."
LEGACY_DISCLOSURE_TEXT_V1 = (
    "Karibu kwenye majaribio ya Chike. Chike ni msaidizi wa maswali ya kodi na sheria za biashara Tanzania. Kwa sasa ni jaribio linalosimamiwa: majibu mengi yanasomwa na mtu kabla ya kutumwa kwako, hivyo jibu linaweza kuchukua muda — wakati mwingine saa kadhaa. Majibu ni mwongozo, si ushauri rasmi wa kisheria; kwa maamuzi muhimu, thibitisha na TRA au mamlaka husika. Usitume taarifa binafsi zisizo za lazima. Usitume nywila wala namba za benki. Asante kwa kutusaidia kuiboresha Chike.")      # NEVER SENT any more: kept so the limb-mapping test can show nothing was lost

FIRST_CONTACT_TEXT = (
    "Habari, karibu! 👋\n"
    "\n"
    "Mimi ni *Chike*, msaidizi (AI) wa Africa Giants. Ninajibu kwa Kiswahili maswali ya kodi na kanuni za biashara Tanzania.\n"
    "\n"
    "*Ukiwa nami:*\n"
    "💡 Unajua kiasi halisi cha kulipa: PAYE, NSSF, SDL, VAT\n"
    "⏰ Unajua tarehe za mwisho, unaepuka faini\n"
    "📋 Unajua usajili na leseni unazohitaji: TRA, BRELA, NSSF, OSHA\n"
    "\n"
    "*Jaribu kuuliza, kwa mfano:*\n"
    "• Mshahara wa TZS 800,000, PAYE ni kiasi gani?\n"
    "• Leseni ya biashara inadumu muda gani?\n"
    "\n"
    "*Kabla hujaanza:*\n"
    "• Chike iko katika hatua za mwanzo: timu ya Africa Giants husoma ujumbe wako, na majibu mengi husomwa na mtu kabla ya kukufikia, kwa hiyo jibu linaweza kuchukua muda, wakati mwingine saa kadhaa.\n"
    "• Majibu ni mwongozo, si ushauri rasmi wa kisheria. Kwa maamuzi makubwa, thibitisha na TRA au mamlaka husika.\n"
    "• Usitume nywila, namba za benki wala taarifa binafsi zisizo za lazima.\n"
    "• Ujumbe wako unahifadhiwa na unatumika kufundisha na kuboresha Chike. Kufuta taarifa zako, tuma FUTA: hazitatumika tena kwenye mafunzo ya baadaye. Kilichokwisha kutumika kufundisha hakiwezi kuondolewa.\n"
    "\n"
    "Uliza swali lako 👇"
)
DISCLOSURE_TEXT = FIRST_CONTACT_TEXT

# States in which the participant HAS been told (or the message is on its way and must never be repeated).
DISCLOSURE_OK = ("delivered", "pending_receipt", "already")
_DISCLOSURE_WAIT_S = 30.0          # a second message racing the first waits for the first send to settle
_DISCLOSURE_STALE_S = 60.0         # a claim older than this is a crash, not a send in flight
_DISCLOSURE_POLL_S = 1.0


def parse_disclosure_flag(value) -> bool:
    """ON unless explicitly switched off. "ture" stays ON: a typo must not silently drop the disclosure."""
    return str(value or "").strip().lower() not in ("0", "false", "no", "off")


async def ensure_disclosure(sender, send_once, claim, peek, finish, release, settings, build="dev",
                            alias=None):
    """Send the disclosure to `sender` if -- and only if -- nobody has yet. Returns the row fields.

    NEVER TWICE: `claim(key, record)` is an ATOMIC put-if-absent (modal.Dict.put(skip_if_exists=True)),
    taken BEFORE the send, so two messages arriving together cannot both send. The loser waits (bounded)
    for the winner's send to settle, so its own ack cannot overtake the disclosure.
      * delivered / pending_receipt -> recorded, and never sent again. PENDING_RECEIPT is "accepted, not
        yet receipted" -- resending a message that may be on its way is how a duplicate is made.
      * a CLEAN failure (nothing reached them) -> the claim is RELEASED so the participant's next message
        retries; the reply to THIS message still goes to review (every reply is human-read), and the
        row says `failed` so the reviewer sees the disclosure did not land.
      * the store cannot be read -> `unknown`, and NOTHING is sent: a missing disclosure is flagged, a
        duplicate one is not undoable.
    Keyed by sender hash (no raw number is stored), and by the PHONE whenever the payload carries one:
    parse_webhook already swaps a linked-ID sender for its `senderPn` phone JID, so the primary key IS the
    phone. `alias` is the linked-ID that phone arrived as; it is recorded beside the phone key and checked
    first, so one person who reaches us as @lid and as a phone is told ONCE, in either order."""
    import asyncio
    key, _tail = sender_ids(sender, settings.sender_salt)
    alias_key = sender_ids(alias, settings.sender_salt)[0] if alias else None
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if alias_key and alias_key != key:
        try:
            prior = peek(alias_key)
        except Exception:                                            # noqa: BLE001
            prior = None
        if prior and prior.get("state") in ("delivered", "pending_receipt", "sending", "alias"):
            try:
                claim(key, {"state": "alias", "ts": prior.get("ts") or ts, "via": "lid", "build": build})
            except Exception:                                        # noqa: BLE001
                pass
            return {"disclosure_state": "already", "disclosure_ts": prior.get("ts")}
    try:
        claimed = claim(key, {"state": "sending", "ts": ts, "build": build})
    except Exception as e:                                           # noqa: BLE001
        return {"disclosure_state": "unknown", "disclosure_detail": f"store: {type(e).__name__}"}
    if not claimed:
        waited = 0.0
        while waited < _DISCLOSURE_WAIT_S:
            try:
                rec = peek(key) or {}
            except Exception:                                        # noqa: BLE001
                break
            if rec.get("state") != "sending":
                break
            # Only a FRESH claim is worth waiting for. A 'sending' record older than a minute is a crash
            # (or a failed record write) -- waiting 30 s on it would delay EVERY later message from this
            # participant for a send that will never settle. It is not resent (never twice); it is
            # counted in /health as `stuck_sending`.
            try:
                age = (datetime.now(timezone.utc) - datetime.fromisoformat(rec["ts"])).total_seconds()
            except Exception:                                        # noqa: BLE001
                age = 1e9
            if age > _DISCLOSURE_STALE_S:
                break
            await asyncio.sleep(_DISCLOSURE_POLL_S)
            waited += _DISCLOSURE_POLL_S
        try:
            ts_prev = (peek(key) or {}).get("ts")
        except Exception:                                            # noqa: BLE001
            ts_prev = None
        return {"disclosure_state": "already", "disclosure_ts": ts_prev}
    try:
        ok, detail = await send_with_retry(send_once, sender, DISCLOSURE_TEXT, settings)
    except Exception as e:                                           # noqa: BLE001
        ok, detail = False, f"{type(e).__name__}: {e}"
    if ok or is_pending_receipt(detail):
        state = "delivered" if ok else "pending_receipt"
        try:
            finish(key, {"state": state, "ts": ts, "build": build,
                         "message_id": None if ok else pending_message_id({"send_error": detail})})
        except Exception:                                            # noqa: BLE001
            pass                                  # it WAS sent; losing the record must not trigger a resend
        if alias_key and alias_key != key:
            try:                                  # so a later message under the linked-ID alone is covered
                finish(alias_key, {"state": "alias", "ts": ts, "via": "phone", "build": build})
            except Exception:                                        # noqa: BLE001
                pass
        return {"disclosure_state": state, "disclosure_ts": ts}
    try:
        release(key)
    except Exception:                                                # noqa: BLE001
        pass
    return {"disclosure_state": "failed", "disclosure_ts": ts,
            "disclosure_detail": scrub(str(detail), settings.secrets)[:160]}


def is_seeded_test(item) -> bool:
    """A `TEST-` review id is a labelled live-verification seed (mint_review_link serves ONLY
    these). 15 of them sit in the production queue from 2026-10-11 and, uncounted-for, they made
    the pilot's edit rate 9/15 before a single participant had been served. They are kept as
    evidence that the review flow was verified live -- and excluded from every statistic."""
    return str(item.get("review_id") or "").startswith("TEST-")


def _is_test_item(item, test_hashes=()):
    return bool(is_seeded_test(item) or item.get("test_sender")
                or (item.get("sender_hash") and item.get("sender_hash") in (test_hashes or ())))


def review_summary(items, signing_key=None, test_hashes=()):
    """The throughput and quality numbers the pilot exists to produce.

    ⚠️ SEEDED `TEST-` ITEMS ARE EXCLUDED (and counted in `excluded_test_items`, so the exclusion
    is visible rather than silent -- an exclusion that cannot be seen is R39's shrinking count).

    ⚠️ IT REFUSES TO REPORT AN EDIT RATE UNTIL AT LEAST ONE DECISION EXISTS, rather than
    returning 0.0 — a zero edit rate on an empty queue is indistinguishable from a perfect
    model, and that is the direction this project keeps getting wrong (R39).
    """
    excluded = sum(1 for i in items if _is_test_item(i, test_hashes))
    items = [i for i in items if not _is_test_item(i, test_hashes)]
    decided = [i for i in items if i.get("status") in ("sent", "edited", "withheld")]
    counts = {a: sum(1 for i in decided if i["status"] == a)
              for a in ("sent", "edited", "withheld")}
    lat = [i["decision_latency_s"] for i in decided
           if isinstance(i.get("decision_latency_s"), int)]
    return {
        "excluded_test_items": excluded,
        "pending": sum(1 for i in items if i.get("status") == "pending"),
        "decided": len(decided),
        "counts": counts,
        "auto_sent": sum(1 for i in items if i.get("status") == "auto_sent"),   # no human decision: NOT in the rate below
        "edit_or_withhold_rate": (
            None if not decided
            else round((counts["edited"] + counts["withheld"]) / len(decided), 3)),
        "median_decision_latency_s": (None if not lat else sorted(lat)[len(lat) // 2]),
        "claimed_now": sum(1 for i in items
                           if i.get("status") == "pending" and i.get("claimed_by")),
        "per_reviewer": per_reviewer(items, signing_key),
        "_why_no_rate_on_an_empty_queue": (
            "a 0.0 edit rate with nothing decided reads exactly like a perfect model; None "
            "cannot be mistaken for one"),
    }


# ── PER-SENDER DAILY QUESTION LIMIT (item C, 2026-11-26 scale audit) ───────────────────────────────────────────────
# A courtesy and a cost brake, NOT a safety control: it fails OPEN. A limit that blocked a real participant because the counter store hiccuped would be
# the expensive direction (a wrongly refused question looks exactly like a question nobody asked). The day is the EAT calendar day (UTC+3).
# EXACT, with no read-modify-write: question n claims slot n with put(skip_if_exists), so two simultaneous questions cannot both take the 20th.
# ── PRE-WARM ON GREETING (founder, 2026-11-28: minimise question-to-answer time) ───────────────────────────────────────────────────────────────────────
# A cold GPU start is 45-72 s of a participant's first answer (measured: 8 of 15 answered questions were cold, p50 58 s to draft vs 10 s warm). A greeting is a strong signal a question is
# coming, so the webhook asks the GPU app to START A CONTAINER (a cheap existing method, no generation, no user content, output unused) while the first-contact message is being sent.
# The policy is pure and fail-closed: anything unparseable means NO warm-up, because the cost of a wrong yes is GPU money and the cost of a wrong no is the old behaviour.
PREWARM_PER_HOUR_DEFAULT = 4      # 12 -> 4 (founder, 2026-12-04, Modal credits $30 -> $6): each warm-up starts TWO GPU apps, each idling a scaledown window afterwards
PREWARM_PER_HOUR_MAX = 4          # a HARD ceiling: an env value above it is clamped, so a stale or mistyped PREWARM_PER_HOUR cannot raise the cost
PREWARM_SENDER_COOLDOWN_DEFAULT_S = 900.0
PREWARM_RECENT_TOUCH_S = 90.0     # a model call (or a warm-up) this recent means the container is up: scaledown_window is 150 s (2026-12-04; was 600 s with 300 here), so 90 s leaves margin. A larger value would call a container that already scaled down 'warm' and skip the warm-up


def parse_prewarm_enabled(v):
    """ON only for an explicit truthy value. Missing or a typo is OFF: it costs money, so it must be asked for."""
    return str(v if v is not None else "").strip().lower() in ("1", "true", "yes", "on")


def parse_prewarm_per_hour(v):
    """Warm-ups per hour across ALL senders. 0 is a valid explicit value (none); missing, unparseable or negative falls back to the default cap, never to 'unlimited'."""
    try:
        n = int(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return PREWARM_PER_HOUR_DEFAULT
    return min(n, PREWARM_PER_HOUR_MAX) if n >= 0 else PREWARM_PER_HOUR_DEFAULT


def parse_prewarm_cooldown_s(v):
    try:
        x = float(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return PREWARM_SENDER_COOLDOWN_DEFAULT_S
    return x if x >= 60 else PREWARM_SENDER_COOLDOWN_DEFAULT_S


def prewarm_skip_reason(enabled, now_ts, last_touch_ts, recent_s=PREWARM_RECENT_TOUCH_S):
    """None when a warm-up may be requested, else why not. `last_touch_ts` unreadable or in the future counts as 'no recent touch' (a clock quirk must not suppress warming forever)."""
    if not enabled:
        return "disabled"
    try:
        age = float(now_ts) - float(last_touch_ts)
    except (TypeError, ValueError):
        return None
    if 0 <= age < recent_s:
        return "recently_warm"
    return None


_SMALLTALK_WORDS = frozenset((
    "asante", "shukran", "ahsante", "thanks", "thank", "you", "barikiwa", "hongera", "sawa", "ok", "okay", "poa", "vizuri", "nimeelewa", "nimeona", "safi", "haya", "ndiyo", "ndio", "hapana", "la",
    "hujambo", "hamjambo", "habari", "mambo", "vipi", "salaam", "salam", "shikamoo", "hello", "hi", "hey", "za", "asubuhi", "mchana", "jioni", "yako", "yenu", "njema", "nzuri", "kwaheri", "baadaye",
    "tutaonana", "usiku", "mwema", "karibu", "chike", "start", "help", "msaada", "sana", "tena", "na", "wewe"))
_MENU_REPLY = re.compile(r"^\W*[1-9]\W*$")
_PLAIN_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


def inbound_warm_skip_reason(text=None, branch="answer", duplicate=False):
    """WHY AN INBOUND MESSAGE MUST NOT WAKE A GPU (founder, 2026-12-04, Modal credits $30 -> $6). None = it may. A warm-up is for a message that WILL REACH A MODEL; each of these will not:
      duplicate      a redelivery of a message already handled
      branch:<x>     anything the webhook routes away from the answer path (reviewer reply, non-roster drop, greeting, FUTA, ACHA/opt-out, FUTA confirmation)
      reviewer_command  the exact word TUMA (a reviewer's approval; with no quote it is refused and never answered by a model)
      menu_reply     a bare 1-9 (the answer to a numbered menu, served model-free)
      small_talk     a message made ONLY of greeting / thanks / acknowledgement / farewell words ('asante, na SDL je?' has other words and is a question)
    PURE. Fails toward WARMING when `text` is missing or odd: the cost of a wrong skip is ~2 min on a real question, the cost of a wrong warm is GPU money, and the two are bounded by the 4/hour cap."""
    if duplicate:
        return "duplicate"
    if branch != "answer":
        return f"branch:{branch}"
    if not isinstance(text, str):
        return None
    t = text.strip().lower()
    if t.strip(" .!?*_~").strip() == "tuma":
        return "reviewer_command"
    if _MENU_REPLY.match(t):
        return "menu_reply"
    toks = _PLAIN_TOKEN.findall(t)
    if toks and len(toks) <= 6 and all(k in _SMALLTALK_WORDS for k in toks):
        return "small_talk"
    if _plain_word(t) in ("acha", "stop", "futa"):
        return "branch:opt_out_or_futa"
    return None


def inbound_warm_plan(enabled, now_ts, last_inference_ts, last_core_ts, v2_sender, text=None, branch="answer", duplicate=False):
    """WHAT TO WARM WHEN A QUESTION ARRIVES (founder, 2026-12-04). The two GPU apps cold-started ONE AFTER THE OTHER on the first answer of the day (inference ~35 s, then core ~109 s, because core is only
    called by inference): ~195 s. Waking BOTH at the webhook, in parallel, makes the starts overlap (expected ~130 s). -> {"inference": None | reason, "core": None | reason}; None means WARM IT.
    Inference is warmed for every sender; core only for a v2 sender (nobody else calls it). Each component is idempotent on its OWN last-use stamp (a warm container is left alone), and the switch is the existing
    PREWARM_ENABLED. 2026-12-04 (cost): a message that will not reach a model (`inbound_warm_skip_reason`) warms NEITHER. PURE."""
    skip = inbound_warm_skip_reason(text, branch, duplicate)
    if skip:
        return {"inference": skip, "core": skip}
    return {"inference": prewarm_skip_reason(enabled, now_ts, last_inference_ts),
            "core": ("not_v2_sender" if not v2_sender else prewarm_skip_reason(enabled, now_ts, last_core_ts))}


def inbound_warm_slots(now_ts, per_hour):
    """The global hourly slot keys for INBOUND warm-ups (claimed with put(skip_if_exists), so a burst cannot overshoot). Its own namespace: a warm-up for a question must not be starved by greetings, and there are none now."""
    hour = int(float(now_ts) // 3600)
    return [f"prewarm:i:{hour}:{i}" for i in range(max(0, int(per_hour)))]


def prewarm_keys(sender_hash, now_ts, cooldown_s, per_hour):
    """(the per-sender window claim key, the list of global slot keys for this hour). Claims are put(skip_if_exists=True), so each is atomic and a burst cannot overshoot either limit."""
    window = int(float(now_ts) // float(cooldown_s))
    hour = int(float(now_ts) // 3600)
    return f"prewarm:s:{sender_hash}:{window}", [f"prewarm:g:{hour}:{i}" for i in range(max(0, int(per_hour)))]


DAILY_QUESTION_LIMIT_DEFAULT = 20


def parse_daily_limit(v):
    """Missing, unparseable or < 1 -> the default: a mistyped tunable can neither switch the limit off nor lock every participant out."""
    try:
        n = int(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return DAILY_QUESTION_LIMIT_DEFAULT
    return n if n >= 1 else DAILY_QUESTION_LIMIT_DEFAULT


def eat_day(now=None):
    return ((now or datetime.now(timezone.utc)).astimezone(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")


def claim_daily_slot(claim, peek, poke, sender_key, limit, now=None):
    """{admitted, n, limit, day}. `claim(key, value) -> bool` is an ATOMIC put-if-absent; `peek(key)`/`poke(key, n)` carry a progress HINT only (a stale
    hint costs extra claims, never a wrong answer, because slots are claimed contiguously from 1). Pure apart from the injected callables."""
    day = eat_day(now)
    hint_key = f"{day}:{sender_key}:hint"
    try:
        start = max(0, min(int(peek(hint_key) or 0), int(limit)))
    except Exception:                                                # noqa: BLE001
        start = 0
    stamp = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    for n in range(start + 1, int(limit) + 1):
        if claim(f"{day}:{sender_key}:{n}", stamp):
            try:
                poke(hint_key, n)
            except Exception:                                        # noqa: BLE001
                pass
            return {"admitted": True, "n": n, "limit": int(limit), "day": day}
    return {"admitted": False, "n": int(limit), "limit": int(limit), "day": day}


def blank_row_for(kind, sender, settings, build="dev"):
    """A transcript row for a message that sent nothing (no text recorded)."""
    return _blank_row(kind, sender, settings, build)


def daily_limit_text(limit):
    return (f"Samahani, umefikia kikomo cha maswali {int(limit)} kwa siku ya leo. Tafadhali uliza tena kesho — tutafurahi kukusaidia. 🙏\n\n"
            f"(You have reached today's limit of {int(limit)} questions. Please ask again tomorrow.)")


async def deliver_daily_limit_notice(sender, send_once, settings, build="dev", limit=DAILY_QUESTION_LIMIT_DEFAULT):
    """The one polite message when the limit is first hit that day. No question text is recorded: nothing here needed it."""
    t0 = time.monotonic()
    row = _blank_row("daily_limit", sender, settings, build)
    text = daily_limit_text(limit)
    row["reply"] = "DAILY_LIMIT"
    row["reply_chars"] = len(text)
    try:
        ok, send_error = await send_with_retry(send_once, sender, text, settings)
        row["send_ok"], row["send_error"] = ok, send_error
        row["send_state"] = send_state(ok, send_error)
    except Exception as e:                                           # noqa: BLE001
        row["send_ok"] = False
        row["error_class"] = "handler_bug"
        row["error_detail"] = scrub(f"{type(e).__name__}: {e}", settings.secrets)
    finally:
        row["total_latency_ms"] = int((time.monotonic() - t0) * 1000)
    return row


FIRST_CONTACT_SENT_STATES = ("delivered", "pending_receipt")


def first_contact_greeting_row(sender, settings, build, disclosure):
    """The transcript row for a GREETING that was a number's first contact: the first-contact message WAS the reply, so no welcome follows. No text is recorded."""
    row = _blank_row("greeting", sender, settings, build)
    state = (disclosure or {}).get("disclosure_state")
    row["reply"] = "FIRST_CONTACT"
    row["reply_chars"] = len(FIRST_CONTACT_TEXT)
    row["send_ok"] = state == "delivered"
    row["send_state"] = state
    return row


async def deliver_greeting(sender, send_once, settings, build="dev"):
    """Same guarantee as deliver(), for the welcome path."""
    t0 = time.monotonic()
    row = _blank_row("greeting", sender, settings, build)
    row["reply"] = "WELCOME"
    row["reply_chars"] = len(WELCOME)
    try:
        ok, send_error = await send_with_retry(send_once, sender, WELCOME, settings)
        row["send_ok"], row["send_error"] = ok, send_error
        row["send_state"] = send_state(ok, send_error)
    except Exception as e:                                           # noqa: BLE001
        row["send_ok"] = False
        row["error_class"] = "handler_bug"
        row["error_detail"] = scrub(f"{type(e).__name__}: {e}", settings.secrets)
    finally:
        row["total_latency_ms"] = int((time.monotonic() - t0) * 1000)
    return row


async def deliver_media_prompt(sender, send_once, settings, build="dev"):
    """Same guarantee as deliver_greeting(), for an uncaptioned media message: send MEDIA_PROMPT_TEXT, record a row. Never a model call."""
    t0 = time.monotonic()
    row = _blank_row("media_prompt", sender, settings, build)
    row["reply"] = MEDIA_PROMPT_TEXT
    row["reply_chars"] = len(MEDIA_PROMPT_TEXT)
    try:
        ok, send_error = await send_with_retry(send_once, sender, MEDIA_PROMPT_TEXT, settings)
        row["send_ok"], row["send_error"] = ok, send_error
        row["send_state"] = send_state(ok, send_error)
    except Exception as e:                                           # noqa: BLE001
        row["send_ok"] = False
        row["error_class"] = "handler_bug"
        row["error_detail"] = scrub(f"{type(e).__name__}: {e}", settings.secrets)
    finally:
        row["total_latency_ms"] = int((time.monotonic() - t0) * 1000)
    return row


async def deliver_pending_notice(sender, send_once, settings, build="dev"):
    """Same guarantee as deliver_greeting(), for a greeting that arrives while a question is pending."""
    t0 = time.monotonic()
    row = _blank_row("greeting_pending", sender, settings, build)
    row["reply"] = "PENDING_NOTICE"
    row["reply_chars"] = len(PENDING_NOTICE)
    try:
        ok, send_error = await send_with_retry(send_once, sender, PENDING_NOTICE, settings)
        row["send_ok"], row["send_error"] = ok, send_error
        row["send_state"] = send_state(ok, send_error)
    except Exception as e:                                           # noqa: BLE001
        row["send_ok"] = False
        row["error_class"] = "handler_bug"
        row["error_detail"] = scrub(f"{type(e).__name__}: {e}", settings.secrets)
    finally:
        row["total_latency_ms"] = int((time.monotonic() - t0) * 1000)
    return row


def payload_shape(body) -> dict:
    """The SHAPE of an inbound delivery — keys and which extraction candidates were
    present — never the values. Enough to settle "did parse_webhook reject this, and
    why", without putting message text or phone numbers in a rejection record."""
    if not isinstance(body, dict):
        return {"type": type(body).__name__}
    # `data` is not guaranteed to be an object. A malformed delivery must produce a
    # RECORD, not an exception -- an exception here would be caught by the webhook's
    # outer handler and lose the very row this function exists to write.
    data = body.get("data")
    messages = data.get("messages") if isinstance(data, dict) else None
    shape = {
        "top_keys": sorted(body)[:12],
        "event": body.get("event"),
        "data_keys": sorted(data)[:12] if isinstance(data, dict) else None,
        "messages_keys": sorted(messages)[:20] if isinstance(messages, dict) else None,
    }
    if isinstance(messages, dict):
        shape["text_field_present"] = [k for k in ("conversation", "messageBody", "text")
                                       if str(messages.get(k) or "").strip()]
        shape["jid_field_present"] = (
            [k for k in ("remoteJid",) if messages.get(k)]
            + (["key.remoteJid"] if (messages.get("key") or {}).get("remoteJid") else []))
        shape["from_me"] = bool(messages.get("fromMe")
                                or (messages.get("key") or {}).get("fromMe"))
    return shape


def rejection_row(reason: str, body, settings, build="dev") -> dict:
    """A delivery the webhook REFUSED, recorded rather than inferred.

    Both refusal branches used to return 200 and print nothing, so a rejected
    delivery was invisible — indistinguishable from a message that never arrived, and
    detectable only by noticing which log lines were ABSENT. That is the same
    silent-drop class the rest of this module exists to abolish, surviving in the one
    function `deliver()`'s guarantee does not cover.
    """
    return {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "build": build,
        "kind": "rejected",
        "reject_reason": reason,          # 'unauthorized' | 'ignored'
        "payload_shape": payload_shape(body),
        "sender_hash": None,
        "sender_tail": None,
        "sender_domain": None,
        "question": None,
        "reply": None,
        "fallback": False,
        "error_class": reason,
        "error_detail": None,
        "send_ok": None,
    }


def row_to_line(row) -> str:
    return json.dumps(row, ensure_ascii=False)


def transcript_filename(row, unique=None) -> str:
    """`<month>/<ts>-<sender_hash>-<unique>.json` — ONE FILE PER ROW.

    Never append to a shared file on a Modal Volume: two containers appending do not
    interleave, the last committer's version wins, and the other user's row is gone.
    The `unique` suffix exists because two rows from the same sender can share a
    second, and a filename collision is a silently lost row — the same failure in
    miniature that this whole module is built to prevent.
    """
    import uuid
    month = str(row.get("ts", ""))[:7] or "unknown"
    stamp = str(row.get("ts", "")).replace(":", "")
    suffix = unique or uuid.uuid4().hex[:6]
    return f"{month}/{stamp}-{row.get('sender_hash', 'anon')}-{suffix}.json"


# ── THE DAILY MODEL CANARY (2026-11-22, founder-approved at ~USD 0.07-0.10 a day) ─────────────────────────────────────────────────────────────────────────────────────
# WHY: with no traffic a dead GPU path is invisible -- `model_watch` only advances on a REAL question, and the shallow web-tier check cannot see the GPU. Once a day, at 08:00 EAT, ONE fixed question goes through the MODEL
# path of production; the outcome pings its OWN healthchecks.io check (never the bridge heartbeat: that one pings every 2 minutes and would mask a failed canary within 2 minutes). A canary that never runs is caught by SILENCE
# (the check's own schedule + grace), a canary that runs and fails by `/fail`.
# R26: a canary is worthless if it can pass while testing nothing, so the verdict requires the reply to have come from the MODEL (model_calls >= 1) AND to carry the expected figure. A model-free reply, a missing or unknown
# count, an error, an empty reply or a wrong figure are all FAILS (fail closed).
CANARY_QUESTION = "Ada ya annual return BRELA ni shilingi ngapi?"
CANARY_EXPECT = ("22,000",)                      # BRELA annual-return filing fee, locked fact; verified live twice 2026-11-22 (fact path, 1 model call, byte-identical)
CANARY_WINDOW_START_S = 5 * 3600                 # 05:00 UTC = 08:00 EAT
CANARY_WINDOW_END_S = 5 * 3600 + 1800            # a 5-minute scheduler tick always lands inside a 30-minute window


def canary_due(now_ts, already_claimed):
    """True inside the daily window when today's canary has NOT been claimed. Pure; the exactly-once decision is made by the caller with `put(skip_if_exists=True)` (R43), never by a field read here."""
    if already_claimed:
        return False
    try:
        sec = int(float(now_ts)) % 86400
    except (TypeError, ValueError):
        return False
    return CANARY_WINDOW_START_S <= sec < CANARY_WINDOW_END_S


def canary_date(now_ts):
    import datetime
    return datetime.datetime.fromtimestamp(float(now_ts), datetime.timezone.utc).strftime("%Y-%m-%d")


def canary_verdict(out, expect=CANARY_EXPECT):
    """('ok' | 'fail', reason). FAIL CLOSED on everything that is not a model-written reply carrying every expected figure."""
    if not isinstance(out, dict):
        return "fail", "no response object"
    if out.get("error"):
        return "fail", f"the model path errored ({str(out.get('error'))[:80]})"
    reply = out.get("reply")
    if not isinstance(reply, str) or not reply.strip():
        return "fail", "empty reply"
    calls = out.get("model_calls")
    if isinstance(calls, bool) or not isinstance(calls, int):
        return "fail", f"model_calls is {calls!r}, not an integer: cannot show the model was reached"
    if calls < 1:
        return "fail", "the reply was model-free (model_calls 0): the canary exists to exercise the MODEL"
    missing = [e for e in expect if e not in reply]
    if missing:
        return "fail", f"the reply lacks the expected figure {missing}: {reply[:120]!r}"
    return "ok", ""


def cpu_canary_verdict(health):
    """('ok' | 'fail', reason) for the DAILY CPU CANARY (founder, 2026-12-04, Modal credits $30 -> $6: NO TIMER WAKES A GPU). It reads chike-inference's PLAIN /health, which is served by the CPU web tier and never touches the GPU
    class (only `?deep=1`, which needs a token, does). It therefore proves the web tier is up and serving a build; it does NOT prove the model answers, and says so in the dashboard label. FAIL CLOSED on anything else."""
    if not isinstance(health, dict):
        return "fail", "no health object"
    if health.get("error"):
        return "fail", f"the health call errored ({str(health.get('error'))[:80]})"
    if health.get("status") != "ok":
        return "fail", f"status is {health.get('status')!r}, not 'ok'"
    if health.get("app") != "chike-inference":
        return "fail", f"app is {health.get('app')!r}, not 'chike-inference'"
    b = health.get("build")
    if not isinstance(b, str) or not b.strip():
        return "fail", "no build reported"
    if health.get("deep") is not False:
        return "fail", "the reply was not the plain (CPU) health: a deep check would have touched the GPU"
    return "ok", ""


# ── DURABLE ARCHIVE (2026-11-26; docs/decisions/2026-11-26_dict_retention_and_durable_archive.md) ──────────────────────────────
# Modal Dict entries expire after 7 days of inactivity, and the review items (draft / final / edit_reason: the labelled corrections) and the
# transcript corpus were alive only because other code happened to read them. This is the pure half of the fix: what gets written, where, how it
# is verified, and how a sender is deleted. The Volume is written by ONE function only (the archiver, behind a lock): a Volume is not safe for
# concurrent per-row writes (2026-08-14), and per-sender files make deletion a directory removal.
ARCHIVE_ROOT = "archive"
ARCHIVE_HOT_DAYS_DEFAULT = 3            # a decided review item stays in the hot Dict this long, then is archived and removed (item F)
ARCHIVE_TRANSCRIPT_MIN_AGE_DAYS = 3     # transcript rows are archived once old enough that the receipt reconciler (2 days) has stopped updating them
TOMBSTONE_KEEP_DAYS = 90
ARCHIVE_DECIDED = ("sent", "edited", "withheld", "auto_sent")
ARCHIVE_KINDS = ("review", "transcript")
_SENDER_HASH_RE = re.compile(r"^[0-9a-f]{12}$")
_JID_LEAK_RE = re.compile(r"\d{6,}@[A-Za-z.]+")      # a phone / linked-id address anywhere in a string value


class ArchiveLeak(ValueError):
    """A record still carries a phone address after scrubbing. It is NOT archived (fail-closed), and the caller must keep the Dict copy."""


def parse_archive_hot_days(v):
    try:
        n = float(str(v).strip())
    except Exception:                                                # noqa: BLE001
        return ARCHIVE_HOT_DAYS_DEFAULT
    return n if n >= 1 else ARCHIVE_HOT_DAYS_DEFAULT


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from _strings(k)
            yield from _strings(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from _strings(v)


def assert_no_phone_address(rec):
    for s in _strings(rec):
        if _JID_LEAK_RE.search(s):
            raise ArchiveLeak("a phone address survived scrubbing")


def archive_record(kind, obj, signing_key):
    """The text-free-of-identifiers copy to archive. The participant's number is dropped (the salted `sender_hash` stays); a reviewer's number becomes
    the reviewer HANDLE. The question and answer text are CONTENT and stay (they are the corpus). Raises ArchiveLeak if any phone address remains."""
    rec = json.loads(json.dumps(obj, default=str))
    rec.pop("sender", None)
    rec.pop("sender_lid", None)
    if kind == "review" and not rec.get("route"):
        stamp_route(rec)                  # explicit, so per-route outcomes survive archiving; "unknown" for a legacy item, never re-derived from the question
    for k in ("claimed_by", "released_from", "decided_by"):
        who = rec.pop(k, None)
        if who:
            rec[k + "_handle"] = reviewer_handle(signing_key, who)
    rec["_archive"] = {"schema": 1, "kind": kind}
    assert_no_phone_address(rec)
    return rec


def safe_file_name(s):
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(s))[:150]


def archive_relpath(kind, sender_hash, record_id):
    if kind not in ARCHIVE_KINDS:
        raise ValueError("unknown archive kind")
    owner = sender_hash if _SENDER_HASH_RE.match(str(sender_hash or "")) else "_unattributed"
    return f"{ARCHIVE_ROOT}/{kind}/{owner}/{safe_file_name(record_id)}.json"


def serialize_archive(rec):
    return json.dumps(rec, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _parse_ts(s):
    try:
        t = datetime.fromisoformat(str(s))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except Exception:                                                # noqa: BLE001
        return None


def decided_at(item):
    return _parse_ts(item.get("decided_ts") or item.get("auto_sent_ts") or item.get("ts_held"))


def is_archivable_review(item, now, hot_days=ARCHIVE_HOT_DAYS_DEFAULT):
    """Decided (never pending) and decided at least `hot_days` ago. An unparseable timestamp is NOT archivable: it stays hot, visible, never guessed."""
    if not isinstance(item, dict) or item.get("status") not in ARCHIVE_DECIDED:
        return False
    t = decided_at(item)
    return bool(t) and (now - t) >= timedelta(days=float(hot_days))


class ArchiveStore:
    """The Volume, as a directory. `commit` / `reload` are the Volume's own (no-ops in tests). Single writer by construction: only the archiver
    function mounts it read-write."""

    def __init__(self, root, commit=lambda: None, reload=lambda: None):
        self.root, self._commit, self._reload = str(root), commit, reload

    def _p(self, rel):
        import os
        root = os.path.normpath(self.root)
        p = os.path.normpath(os.path.join(root, rel))
        if not (p == root or p.startswith(root + os.sep)):
            raise ValueError("path escapes the archive root")
        return p

    def exists(self, rel):
        import os
        return os.path.exists(self._p(rel))

    def read(self, rel):
        try:
            with open(self._p(rel), "rb") as f:
                return f.read()
        except FileNotFoundError:
            return None

    def write(self, rel, data):
        import os
        p = self._p(rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, p)

    def delete_tree(self, rel):
        import os
        import shutil
        p = self._p(rel)
        if os.path.isdir(p):
            shutil.rmtree(p)
            return True
        return False

    def delete_file(self, rel):
        import os
        try:
            os.remove(self._p(rel))
            return True
        except FileNotFoundError:
            return False

    def listdir(self, rel):
        import os
        try:
            return sorted(os.listdir(self._p(rel)))
        except FileNotFoundError:
            return []

    def commit(self):
        self._commit()

    def reload(self):
        self._reload()


def tombstone_rel(sender_hash):
    return f"{ARCHIVE_ROOT}/tombstones/{sender_hash}.json"


def is_tombstoned(store, sender_hash):
    return bool(_SENDER_HASH_RE.match(str(sender_hash or ""))) and store.exists(tombstone_rel(sender_hash))


def write_tombstone(store, sender_hash, now):
    """Text-free: the salted sender hash and the date, so an archiver run that had already read a row cannot write it back after a deletion."""
    store.write(tombstone_rel(sender_hash), serialize_archive({"sender_hash": sender_hash, "deleted_at": now.isoformat(timespec="seconds")}))


def prune_tombstones(store, now, keep_days=TOMBSTONE_KEEP_DAYS):
    n = 0
    for name in store.listdir(f"{ARCHIVE_ROOT}/tombstones"):
        raw = store.read(f"{ARCHIVE_ROOT}/tombstones/{name}")
        try:
            t = _parse_ts(json.loads(raw)["deleted_at"])
        except Exception:                                            # noqa: BLE001
            continue                                                 # unreadable: kept, not guessed at
        if t and (now - t) > timedelta(days=keep_days):
            store.delete_file(f"{ARCHIVE_ROOT}/tombstones/{name}")
            n += 1
    return n


def review_outcome(item):
    st = item.get("status")
    return {"sent": "approved_unchanged", "edited": "edited", "withheld": "withheld", "auto_sent": "auto_sent", "pending": "pending"}.get(st, "other")


def item_routes(item):
    t = item.get("answer_trace")
    routes = list((t or {}).get("routes") or ()) if isinstance(t, dict) else []
    return routes or [item.get("answer_path") or "unknown"]


def _blank_outcomes():
    return {"approved_unchanged": 0, "edited": 0, "withheld": 0, "auto_sent": 0, "pending": 0, "other": 0}


def test_hashes_from(*collections):
    """The sender hashes of every row/item that IS flagged as a test sender. Older rows were written before TEST_SENDERS existed and carry no flag, but
    share their sender's hash, so a hash seen on ANY flagged record classifies all of that sender's records (2026-11-26: 4 unflagged tester items were
    being counted as real participants by the per-route report)."""
    out = set()
    for coll in collections:
        for r in coll or ():
            if isinstance(r, dict) and r.get("sender_hash") and _is_test_item(r):      # the ONE definition; this function never reads the flag itself
                out.add(r["sender_hash"])
    return out


def _percentile(xs, p):
    """Linear-interpolated percentile of a non-empty list; None on empty (never 0.0: R39)."""
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * p
    f = int(k)
    c = min(f + 1, len(xs) - 1)
    return round(xs[f] + (xs[c] - xs[f]) * (k - f), 1)


def latency_report(items, rows, include_test=False, test_hashes=()):
    """QUESTION-TO-ANSWER TIME, LEG BY LEG (founder, 2026-11-28), from stored rows. Counts and seconds only: no text, no sender.

    A leg is reported for an answered question only where the QUESTION ROW and the REVIEW ITEM JOIN EXACTLY (same sender hash, the row's `ts` equal to the item's `ts_held`); a question that
    does not join is COUNTED as `unjoined` and contributes to no leg, never a guessed number. Only items a HUMAN decided to send (`status: sent` or `edited`, both delivered to the participant) enter the decision legs: an auto-sent engine
    answer waited the 15-minute timeout, which is a policy, not a reviewer's speed. Legs:
      model_s            the model call (`model_latency_ms`)
      hold_notify_s      everything else the handler did before it returned: routing, the ack send, holding the draft and pushing it to every reviewer, each push waiting for WhatsApp's receipt
                         (`total_latency_ms` minus `model_latency_ms`)
      question_to_draft_s  `total_latency_ms`: the draft exists and the reviewers were notified
      draft_to_decision_s  `decided_ts` minus `ts_held`: the reviewer's wait plus thinking
      question_to_decision_s  the sum of the two above
    NOT MEASURED, and said so in the report: decision -> delivered (no per-row delivery stamp is stored; the bridge ledger's `receipt_ts` is the LATEST receipt, a read receipt hours later, so it is not
    a delivery time)."""
    live_items = [i for i in items if include_test or not _is_test_item(i, test_hashes)]
    by_row = {}
    for r in rows:
        if r.get("kind") == "question" and r.get("sender_hash") and r.get("ts") and (include_test or not _is_test_item(r, test_hashes)):
            by_row[(r["sender_hash"], r["ts"])] = r
    names = ("model_s", "hold_notify_s", "question_to_draft_s", "draft_to_decision_s", "question_to_decision_s")
    legs = {n: [] for n in names}
    cold = {"cold": {n: [] for n in names}, "warm": {n: [] for n in names}}
    answered = unjoined = auto_excluded = 0
    for i in live_items:
        if i.get("status") == "auto_sent":
            auto_excluded += 1
            continue
        if i.get("status") not in ("sent", "edited") or i.get("fallback"):   # `edited` = a reviewer changed the draft and it WAS sent: an answer delivered, and usually the slowest kind
            continue
        answered += 1
        held, dec = _parse_ts(i.get("ts_held")), _parse_ts(i.get("decided_ts"))
        q = by_row.get((i.get("sender_hash"), i.get("ts_held")))
        if q is None or held is None or dec is None or q.get("total_latency_ms") is None or q.get("model_latency_ms") is None:
            unjoined += 1
            continue
        model, total = q["model_latency_ms"] / 1000.0, q["total_latency_ms"] / 1000.0
        vals = {"model_s": model, "hold_notify_s": max(0.0, total - model), "question_to_draft_s": total,
                "draft_to_decision_s": dec.timestamp() - held.timestamp(), "question_to_decision_s": total + (dec.timestamp() - held.timestamp())}
        bucket = cold["cold" if q.get("cold_start_suspected") else "warm"]
        for n in names:
            legs[n].append(vals[n])
            bucket[n].append(vals[n])

    # DECISION -> DELIVERED (founder, 2026-11-28): from the per-row stamp `send_returned_ts` (when the send call returned: on WhatsApp's delivery receipt when `send_state` is "delivered") and `send_ms`. Independent of the
    # question-row join. Items decided BEFORE the stamp existed carry none: they are COUNTED (`no_stamp_legacy`), never estimated, and a send that was not receipted (`send_state` != delivered) is counted, not timed.
    dlv, send_ms, no_stamp, not_delivered = [], [], 0, 0
    for i in live_items:
        if i.get("status") not in ("sent", "edited") or i.get("fallback"):
            continue
        if i.get("send_state") != "delivered":
            not_delivered += 1
            continue
        ret, dec = _parse_ts(i.get("send_returned_ts")), _parse_ts(i.get("decided_ts"))
        if ret is None or dec is None:
            no_stamp += 1
            continue
        dlv.append(ret.timestamp() - dec.timestamp())
        if isinstance(i.get("send_ms"), (int, float)):
            send_ms.append(i["send_ms"] / 1000.0)

    def stats(d):
        return {n: {"n": len(v), "p50": _percentile(v, 0.5), "p90": _percentile(v, 0.9), "max": (round(max(v), 1) if v else None)} for n, v in d.items()}
    return {"answered_sent": answered, "unjoined": unjoined, "auto_sent_excluded": auto_excluded, "excluded_test": len(items) - len(live_items),
            "all": stats(legs), "cold": stats(cold["cold"]), "warm": stats(cold["warm"]),
            "delivery": {**stats({"decision_to_delivered_s": dlv, "send_call_s": send_ms}), "no_stamp_legacy": no_stamp, "not_delivered": not_delivered},
            "not_measured": ["decision -> delivered for items decided before the delivery stamp existed (2026-11-28): `delivery.no_stamp_legacy` counts them, none is estimated"]}


def route_report(items, aggregates=(), include_test=False, test_hashes=()):
    """Per-route review outcomes (item D): for each route, how many drafts a reviewer approved unchanged, edited or withheld, plus auto-sent and
    pending. `items` are the HOT review items; `aggregates` are the archived per-day aggregates (text-free), so history survives archiving.
    TEST items are excluded and COUNTED (an exclusion that cannot be seen is R39's shrinking count). Counts only: no text, no sender."""
    live = [i for i in items if include_test or not _is_test_item(i, test_hashes)]
    out = {"routes": {}, "excluded_test": len(items) - len(live), "hot_items": len(live), "archived_days": 0}
    for i in live:
        for ro in item_routes(i):
            out["routes"].setdefault(ro, _blank_outcomes())[review_outcome(i)] += 1
    for ag in aggregates:
        out["archived_days"] += 1
        out["excluded_test"] += int(ag.get("excluded_test") or 0)
        for ro, c in (ag.get("routes") or {}).items():
            tgt = out["routes"].setdefault(ro, _blank_outcomes())
            for k, v in c.items():
                tgt[k] = tgt.get(k, 0) + int(v)
    for ro, c in out["routes"].items():
        decided = c["approved_unchanged"] + c["edited"] + c["withheld"]
        c["reviewed"] = decided
        c["unchanged_rate"] = None if not decided else round(c["approved_unchanged"] / decided, 3)   # None, never 0.0, on nothing reviewed (R39)
    return out


def aggregate_day_key(item):
    t = decided_at(item)
    return t.astimezone(timezone.utc).strftime("%Y-%m-%d") if t else "unknown"


def id_digest(record_id):
    return hashlib.sha256(("archive-agg|" + str(record_id)).encode("utf-8")).hexdigest()[:16]


def _merge_aggregate(existing, items, test_hashes=()):
    """Idempotent: a record already counted (by id DIGEST, never the id) is skipped, so a re-run after a crash cannot double-count, and a record
    archived by a run that crashed before this step is still counted by the next one."""
    ag = existing or {"day": None, "routes": {}, "per_reviewer": {}, "excluded_test": 0, "decided_latency_sum_s": 0, "decided_latency_n": 0, "counted": []}
    seen = set(ag.setdefault("counted", []))
    for i in items:
        d = id_digest(i.get("review_id"))
        if d in seen:
            continue
        seen.add(d)
        ag["counted"].append(d)
        if _is_test_item(i, test_hashes):
            ag["excluded_test"] += 1
            continue
        for ro in item_routes(i):
            c = ag["routes"].setdefault(ro, _blank_outcomes())
            c[review_outcome(i)] += 1
        h = i.get("decided_by_handle")
        if h and i.get("status") in ("sent", "edited", "withheld"):
            r = ag["per_reviewer"].setdefault(h, {"sent": 0, "edited": 0, "withheld": 0})
            r[i["status"]] += 1
        lat = i.get("decision_latency_s")
        if isinstance(lat, int) and i.get("status") in ("sent", "edited", "withheld"):
            ag["decided_latency_sum_s"] += lat
            ag["decided_latency_n"] += 1
    return ag


def archive_run(*, review_items, transcripts, store, signing_key, now, hot_days=ARCHIVE_HOT_DAYS_DEFAULT, remove_review=lambda rid: None, test_hashes=()):
    """ONE archive pass. `review_items` {review_id: item}, `transcripts` {key: row} (read-only here), `store` an ArchiveStore.
    `remove_review(rid)` pops the item from the hot Dict and is called ONLY for an item whose archive file has been COMMITTED and READ BACK
    byte-identical (item F: move before remove). Any failure leaves the Dict copy in place. Returns a text-free summary."""
    summary = {"review_archived": 0, "review_removed": 0, "review_kept_failed": 0, "review_kept_leak": 0, "review_tombstoned_dropped": 0,
               "review_already_present": 0, "review_changed_since_archive": 0, "transcripts_archived": 0, "transcripts_already_present": 0,
               "transcripts_kept_leak": 0, "aggregates_days": 0, "tombstones_pruned": 0}
    store.reload()
    pending_remove = []          # (review_id, rel, expected_bytes, item_for_aggregate, was_new)
    for rid, item in list(review_items.items()):
        if not is_archivable_review(item, now, hot_days):
            continue
        sh = item.get("sender_hash")
        if is_tombstoned(store, sh):
            remove_review(rid)                       # a deleted sender's lingering item is dropped, not archived
            summary["review_tombstoned_dropped"] += 1
            continue
        try:
            rec = archive_record("review", item, signing_key)
        except ArchiveLeak:
            summary["review_kept_leak"] += 1
            continue
        rel = archive_relpath("review", sh, rid)
        data = serialize_archive(rec)
        existing = store.read(rel)
        if existing is None:
            store.write(rel, data)
            summary["review_archived"] += 1
            pending_remove.append((rid, rel, data, rec, True))
        else:
            summary["review_already_present"] += 1
            if existing != data:
                summary["review_changed_since_archive"] += 1      # visible, never silently overwritten (write-once)
                continue
            pending_remove.append((rid, rel, data, rec, False))
    for key, row in list(transcripts.items()):
        if not isinstance(row, dict):
            continue
        t = _parse_ts(row.get("ts"))
        if not t or (now - t) < timedelta(days=ARCHIVE_TRANSCRIPT_MIN_AGE_DAYS) or is_tombstoned(store, row.get("sender_hash")):
            continue
        try:
            rec = archive_record("transcript", row, signing_key)
        except ArchiveLeak:
            summary["transcripts_kept_leak"] += 1
            continue
        rel = archive_relpath("transcript", row.get("sender_hash"), key)
        if store.exists(rel):
            summary["transcripts_already_present"] += 1
        else:
            store.write(rel, serialize_archive(rec))
            summary["transcripts_archived"] += 1
    store.commit()
    store.reload()
    verified, by_day = [], {}
    for rid, rel, data, rec, was_new in pending_remove:
        if store.read(rel) != data:
            summary["review_kept_failed"] += 1       # the file is not there, or not identical: the Dict copy STAYS
            continue
        verified.append(rid)
        by_day.setdefault(aggregate_day_key(rec), []).append(rec)
    try:
        for day, recs in by_day.items():
            rel = f"{ARCHIVE_ROOT}/aggregates/{day}.json"
            raw = store.read(rel)
            try:
                cur = json.loads(raw) if raw else None
            except Exception:                                        # noqa: BLE001
                cur = None
            ag = _merge_aggregate(cur, recs, test_hashes)
            ag["day"] = day
            store.write(rel, serialize_archive(ag))
            summary["aggregates_days"] += 1
        summary["tombstones_pruned"] = prune_tombstones(store, now)
        store.commit()                                # files + aggregates are durable BEFORE any Dict copy is removed
    except Exception:                                 # noqa: BLE001
        summary["review_kept_failed"] += len(verified)
        summary["aggregate_failed"] = True
        return summary                                # nothing removed; the next run counts idempotently
    for rid in verified:
        remove_review(rid)
        summary["review_removed"] += 1
    return summary


def read_aggregates(store):
    out = []
    for name in store.listdir(f"{ARCHIVE_ROOT}/aggregates"):
        try:
            out.append(json.loads(store.read(f"{ARCHIVE_ROOT}/aggregates/{name}")))
        except Exception:                                            # noqa: BLE001
            continue
    return out


def delete_sender_archive(store, sender_hash, now):
    """Remove every archived record of one sender (both kinds) and leave a tombstone. Verified after a reload. Returns {removed_dirs, verified_gone}."""
    if not _SENDER_HASH_RE.match(str(sender_hash or "")):
        raise ValueError("not a sender hash")
    store.reload()
    removed = sum(1 for kind in ARCHIVE_KINDS if store.delete_tree(f"{ARCHIVE_ROOT}/{kind}/{sender_hash}"))
    write_tombstone(store, sender_hash, now)
    store.commit()
    store.reload()
    gone = all(not store.exists(f"{ARCHIVE_ROOT}/{kind}/{sender_hash}") for kind in ARCHIVE_KINDS)
    return {"removed_dirs": removed, "verified_gone": gone}


ARCHIVE_WINDOW_START_S = 1 * 3600 + 20 * 60      # 01:20 UTC = 04:20 EAT: well clear of the 05:00 UTC canary and the evening burst
ARCHIVE_WINDOW_END_S = ARCHIVE_WINDOW_START_S + 1800
ARCHIVE_OVERDUE_S = 36 * 3600


def archive_due(now_ts, already_claimed):
    """True inside the daily window when today's archive run has NOT been claimed. Pure; exactly-once is the caller's put(skip_if_exists)."""
    if already_claimed:
        return False
    try:
        sec = int(float(now_ts)) % 86400
    except (TypeError, ValueError):
        return False
    return ARCHIVE_WINDOW_START_S <= sec < ARCHIVE_WINDOW_END_S


def archive_overdue(last_ok_ts, now_ts):
    """True when there has been no successful archive run for more than 36 h, or never. Unreadable counts as overdue (the loud direction)."""
    try:
        return (float(now_ts) - float(last_ok_ts)) > ARCHIVE_OVERDUE_S
    except (TypeError, ValueError):
        return True


# ── FUTA: DELETION ON REQUEST (item E, 2026-11-26) ──────────────────────────────────────────────────────────────────────
# A participant sends exactly "FUTA"; we ask them to confirm with "NDIO" within 10 minutes; only then do we delete their questions, answers and review records
# from the hot Dicts AND their files from the archive Volume (by the single archiver writer), keep only text-free aggregate counts, and log the deletion
# WITHOUT content. The FUTA texts are fixed strings, not model output, and are not held for review: a privacy request must not wait for a reviewer.
FUTA_CONFIRM_WINDOW_S = 600.0
FUTA_PROMPT_TEXT = (
    "Umeomba kufuta taarifa zako zote kwenye Chike: maswali yako, majibu na rekodi za ukaguzi. Hii haiwezi kurudishwa.\n\n"
    "Kuthibitisha, jibu *NDIO* ndani ya dakika 10. Usipojibu, hakuna kitakachofutwa."
)
FUTA_DONE_TEXT = (
    "Imekamilika. Maswali yako, majibu na rekodi za ukaguzi zimefutwa kwenye rekodi zetu, na hayatatumika kwenye mafunzo ya baadaye. Tumebaki na hesabu tu zisizo na maandishi yako wala namba yako. "
    "(Mazungumzo yaliyo kwenye simu yako au WhatsApp hayabadiliki.) Ukiuliza tena, utaanza upya."
    " Ukiwa umewahi kuandika ACHA, tunabaki na alama hiyo tu: kitambulisho chako kilichofichwa (si namba yako), alama ya ACHA na tarehe, ili tusikutumie ujumbe tena. Ukitaka hiyo pia ifutwe, tuambie."
)
FUTA_ACK_TEXT = "Sawa, ninafuta taarifa zako sasa. Itachukua dakika chache; nitakujulisha ikikamilika."   # sent the moment NDIO arrives, BEFORE any scan (founder, 2026-11-27)
FUTA_INCOMPLETE_TEXT = (
    "Samahani, kufuta hakujakamilika kikamilifu. Tumeandika ombi lako na tutalimaliza hivi karibuni."
)


def _plain_word(text):
    return re.sub(r"[^\w]", "", str(text or "").lower())


# OPT-OUT (founder, 2026-12-03): the exact word ACHA or STOP from ANY sender. Model-free, never a question, never held for review. It records the sender in the INVITE BLOCKLIST (a salted hash, an opt-out
# flag and a date: nothing else), confirms, and offers FUTA. The FUTA confirmation tells the person this record is kept. The blocklist entry deliberately SURVIVES a FUTA deletion: it is the minimum record needed to keep honouring "do not contact me", and
# deleting it would silently re-allow contact.
OPT_OUT_TEXT = "Sawa, hatutakutumia ujumbe tena bila wewe kuanza. Ukitaka pia tufute taarifa zako zote, andika FUTA."


def opt_out_word(text):
    """True only for the exact word ACHA or STOP (any case, surrounding punctuation ignored). 'acha kunitumia', 'stop sending' and any sentence are ordinary text."""
    return _plain_word(text) in ("acha", "stop")


def invite_blocked(sender_hash, blocklist_keys):
    """True when this sender hash is on the invite blocklist. Fails to NOT-blocked only for a malformed hash (nothing to match); an unreadable store is the caller's to treat as blocked."""
    return isinstance(sender_hash, str) and bool(sender_hash) and sender_hash in set(blocklist_keys or ())


def futa_word(text):
    """True only for the exact word FUTA (any case, surrounding punctuation ignored). 'nifute', 'futa akaunti' and a sentence are ordinary text."""
    return _plain_word(text) == "futa"


def futa_confirm_word(text):
    return _plain_word(text) in ("ndio", "ndiyo")


def futa_pending_live(record, now_ts):
    try:
        return (float(now_ts) - float((record or {}).get("ts"))) < FUTA_CONFIRM_WINDOW_S
    except (TypeError, ValueError):
        return False


def canonical_tz_digits(x):
    """The digits of a number or address in one canonical form: a device suffix (`:12`) and the `@domain` are dropped, and a Tanzanian local number
    (0700000099) becomes its international form (255700000099). Anything else is returned as its bare digits."""
    d = "".join(c for c in str(x or "").split("@")[0].split(":")[0] if c.isdigit())
    if len(d) == 10 and d.startswith("0"):
        return "255" + d[1:]
    return d


def futa_identity_forms(number_like):
    """EVERY string a sender hash may have been computed from for this number: 255..., +255..., 0..., each bare and with the @s.whatsapp.net and @c.us
    suffixes. (A linked-ID cannot be derived from the number: it is followed through the recorded alias pairs instead.)"""
    c = canonical_tz_digits(number_like)
    if not c:
        return []
    bases = [c, "+" + c]
    if c.startswith("255") and len(c) == 12:
        bases.append("0" + c[3:])
    return [b + sfx for b in bases for sfx in ("", "@s.whatsapp.net", "@c.us")]


def _futa_needles(hashes, digits):
    needles = {h for h in (hashes or ()) if _SENDER_HASH_RE.match(str(h or ""))}
    d = canonical_tz_digits(digits)
    if len(d) >= 9:                                  # never match on a short or empty digit string: that would delete other people's records
        needles.add(d)
        if d.startswith("255") and len(d) == 12:
            needles.add("0" + d[3:])                 # the local form of the same number
    return needles


def _safe_items(d):
    """A SNAPSHOT of the store's entries, taken with one streaming `items()` call (not one network read per key); per-key reads only as a fallback."""
    try:
        snap = list(d.items())
    except Exception:                                # noqa: BLE001
        snap = None
    if snap is not None:
        for k, v in snap:
            yield k, v
        return
    for k in list(d.keys()):
        try:
            yield k, d[k]
        except Exception:                            # noqa: BLE001
            continue


# ── THE BRIDGE LEDGER IS NEVER SCANNED (2026-11-27). It holds ~3,500 rows keyed by message id; reading every one, three times, made a FUTA take 7 min 46 s and
# would have overrun the function timeout past ~4,500 rows. Instead every send to a participant records `<owner hash>:<message id>` in a KEY-ONLY index at send
# time, where the owner hash is of the CANONICAL digits (255.../+255.../0.../device-suffixed forms all collapse to one). A deletion lists the index KEYS once and
# pops exactly the rows that belong to the person.
def ledger_owner_hash(to, salt=""):
    return sender_ids(canonical_tz_digits(to), salt)[0]


def ledger_index_key(owner_hash, message_id):
    return f"{owner_hash}:{message_id}"


def ledger_ids_for(index_keys, ledger_hashes):
    """The message ids whose index key belongs to any of `ledger_hashes`. Works on KEYS only."""
    lh = {h for h in (ledger_hashes or ()) if _SENDER_HASH_RE.match(str(h or ""))}
    out = []
    for k in index_keys:
        owner, _, mid = str(k).partition(":")
        if owner in lh and mid:
            out.append(mid)
    return out


ACHA_CANCEL_REASON = "sender_opt_out"


ACHA_AFTER_QUESTION = "acha_after_question"


def _parse_iso(x):
    try:
        d = datetime.fromisoformat(str(x))
    except (TypeError, ValueError):
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def acha_after_question(arrived_iso, acha_iso):
    """True when the sender's LATEST ACHA is STRICTLY LATER than the arrival of the question being answered (founder, 2026-12-06). PURE.
    A question that arrived after the ACHA (or at the same second) is answered normally: the restart promise stays true. A missing or unparseable time on either side is
    NOT a cancellation (an unknown is never read as ACHA); callers pass the arrival, falling back to the draft's own held time."""
    a, b = _parse_iso(arrived_iso), _parse_iso(acha_iso)
    return bool(a and b and b > a)


def cancel_item_for_acha(item, now_iso, reason=ACHA_AFTER_QUESTION):
    """A copy of a review item marked cancelled by an ACHA that came after its question (never sent)."""
    upd = dict(item)
    upd.update(status="cancelled", cancelled_from=item.get("status"), cancel_reason=reason, cancelled_ts=now_iso)
    return upd


def _owned_by(hs, digs, sender_hash, address):
    """True when a stored item belongs to this sender: by hash, or by the canonical digits of its address (never on a short digit string)."""
    if sender_hash and sender_hash in hs:
        return True
    return bool(digs and canonical_tz_digits(address) == digs)


def cancel_pending_for_sender(review, outbox, hashes, digits, now_iso, reason=ACHA_CANCEL_REASON):
    """ACHA CANCELS THEIR PENDING ANSWERS (founder, 2026-12-06). Every answer of THIS sender that has not been delivered is marked cancelled with a reason and is never sent:
    a review draft still `pending`, a reviewer-decided answer whose send has not succeeded (queued for retry or failed), and every OUTBOX entry addressed to them. A different sender's
    items are untouched. Returns NUMBERS ONLY (text-free, hash-free), safe to log. Idempotent. The ACHA confirmation itself is sent by the caller and is not an answer."""
    hs = {h for h in (hashes or ()) if _SENDER_HASH_RE.match(str(h or ""))}
    canon = canonical_tz_digits(digits)
    digs = canon if len(canon) >= 9 else None
    out = {"review_cancelled": 0, "outbox_cancelled": 0}
    if not hs and not digs:
        return out
    for k, it in _safe_items(review):
        if not isinstance(it, dict) or not _owned_by(hs, digs, it.get("sender_hash"), it.get("sender")):
            continue
        st = it.get("status")
        undelivered = st == "pending" or (st in ("sent", "edited", "auto_sent") and it.get("send_ok") is not True)
        if not undelivered:
            continue
        upd = dict(it)
        upd.update(status="cancelled", cancelled_from=st, cancel_reason=reason, cancelled_ts=now_iso)
        review[k] = upd
        out["review_cancelled"] += 1
    for k, e in _safe_items(outbox):
        if str(k).startswith("claim:") or not isinstance(e, dict) or e.get("cancelled"):
            continue
        if _owned_by(hs, digs, e.get("sender_hash"), e.get("to")):
            outbox[k] = {**e, "cancelled": reason, "cancelled_ts": now_iso}
            out["outbox_cancelled"] += 1
    return out


def futa_purge_ledger(stores, ledger_hashes):
    """Pop one person's ledger rows and index keys, by KEY. Returns how many."""
    idx, led = stores.get("ledger_index"), stores.get("bridge_ledger")
    if idx is None or led is None or not ledger_hashes:
        return 0
    n = 0
    lh = {h for h in ledger_hashes if _SENDER_HASH_RE.match(str(h or ""))}
    for k in list(idx.keys()):                      # KEYS ONLY: one listing, no value is read
        owner, _, mid = str(k).partition(":")
        if owner in lh and mid:
            led.pop(mid, None)
            idx.pop(k, None)
            n += 1
    return n


def futa_residue(stores, hashes, digits, ledger_hashes=(), ledger_ids=()):
    """[(store, key), ...] for every record in `stores` that still mentions this sender (by hash or phone digits, in the key OR anywhere in the value).
    The live flow uses it to VERIFY a deletion; the tests use it to prove a deleted sender is gone, and that this scan CAN find one.

    THE BRIDGE LEDGER IS NOT SCANNED (it is O(ledger)): it is verified through the key-only INDEX (`ledger_hashes`: no index key may remain) and through
    `ledger_ids` (the ids that were found BEFORE the purge: none of those rows may remain). A ledger row sent before the index existed is invisible here
    and ages out by the 24 h prune: an accepted limit (runbook 6a)."""
    needles = _futa_needles(hashes, digits)
    lh = {h for h in (ledger_hashes or ()) if _SENDER_HASH_RE.match(str(h or ""))}
    found = []
    if not needles and not lh and not ledger_ids:
        return found
    for name, d in stores.items():
        if name == "bridge_ledger":
            continue
        if name == "ledger_index":
            found += [(name, k) for k in list(d.keys()) if str(k).partition(":")[0] in lh]          # keys only
            continue
        if not needles:
            continue
        for k, v in _safe_items(d):
            if any(n in str(k) for n in needles) or any(n in json.dumps(v, default=str) for n in needles):
                found.append((name, k))
    led = stores.get("bridge_ledger")
    if led is not None:
        for mid in ledger_ids or ():
            try:
                if led.get(mid) is not None:
                    found.append(("bridge_ledger", mid))
            except Exception:                        # noqa: BLE001
                found.append(("bridge_ledger", mid))   # unreadable counts as residue: the loud direction
    return found


def futa_purge(stores, hashes, digits, ledger_hashes=()):
    """Delete one sender's records from the hot Dict stores. `stores` maps names to dict-likes: transcripts, review, pending_rows, disclosures, daily,
    inflight, autosend, bridge_ledger, futa_pending. Returns NUMBERS ONLY (text-free, hash-free), safe to log."""
    hs = {h for h in (hashes or ()) if _SENDER_HASH_RE.match(str(h or ""))}
    needles = _futa_needles(hashes, digits)
    canon = canonical_tz_digits(digits)
    digs = canon if len(canon) >= 9 else None
    counts = {name: 0 for name in ("transcripts", "review", "pending_rows", "disclosures", "daily", "inflight", "autosend", "bridge_ledger", "futa_pending", "aliases", "ledger_index", "clarify_slots", "outbox", "ack_sessions", "core_sessions")}
    if not needles:
        return counts
    tkeys, rids = set(), set()
    for k, row in _safe_items(stores["transcripts"]):
        if isinstance(row, dict) and row.get("sender_hash") in hs:
            stores["transcripts"].pop(k, None)
            tkeys.add(k)
            counts["transcripts"] += 1
    for k, it in _safe_items(stores["review"]):
        if isinstance(it, dict) and (it.get("sender_hash") in hs or (digs and canonical_tz_digits(it.get("sender")) == digs)):
            stores["review"].pop(k, None)
            rids.add(str(it.get("review_id") or k))
            counts["review"] += 1
    for mid, fname in _safe_items(stores["pending_rows"]):
        if fname in tkeys:
            stores["pending_rows"].pop(mid, None)
            counts["pending_rows"] += 1
    for k in list(stores["disclosures"].keys()):
        if k in hs:
            stores["disclosures"].pop(k, None)
            counts["disclosures"] += 1
    for k in list(stores["daily"].keys()):
        parts = str(k).split(":")
        if len(parts) >= 2 and parts[1] in hs:
            stores["daily"].pop(k, None)
            counts["daily"] += 1
    for k in list(stores["inflight"].keys()):
        if k in hs:
            stores["inflight"].pop(k, None)
            counts["inflight"] += 1
    for k in list(stores["autosend"].keys()):
        if str(k).split(":", 1)[-1] in rids:
            stores["autosend"].pop(k, None)
            counts["autosend"] += 1
    removed = futa_purge_ledger(stores, ledger_hashes)          # by KEY: the ledger itself is never read
    counts["bridge_ledger"] += removed
    counts["ledger_index"] += removed
    for k in list(stores["futa_pending"].keys()):
        if k in hs:
            stores["futa_pending"].pop(k, None)
            counts["futa_pending"] += 1
    for k, v in list(_safe_items(stores["outbox"])) if stores.get("outbox") is not None else ():        # queued answers: the participant's number and the answer text
        if isinstance(v, dict) and (v.get("sender_hash") in hs or (digs and canonical_tz_digits(v.get("to")) == digs)):
            stores["outbox"].pop(k, None)
            counts["outbox"] += 1
    for k in list((stores.get("ack_sessions") or {}).keys()):          # the last-ack time: keyed by the sender hash
        if k in hs:
            stores["ack_sessions"].pop(k, None)
            counts["ack_sessions"] += 1
    for k in list((stores.get("core_sessions") or {}).keys()):          # the v2 conversation memory (last turns = the person's own words, stated figures): keyed by the sender hash
        if k in hs:
            stores["core_sessions"].pop(k, None)
            counts["core_sessions"] += 1
    for k in list((stores.get("clarify_slots") or {}).keys()):          # the pending-clarification slot: keyed by the sender hash, holds the person's own words
        if k in hs:
            stores["clarify_slots"].pop(k, None)
            counts["clarify_slots"] += 1
    for k in list((stores.get("aliases") or {}).keys()):                 # the recorded LID <-> phone pairs (salted hashes only): either end
        if any(part in hs for part in str(k).split(":")):
            stores["aliases"].pop(k, None)
            counts["aliases"] += 1
    return counts


def alias_pair_key(phone_hash, lid_hash):
    return f"{phone_hash}:{lid_hash}"


def alias_hashes(alias_keys, hashes):
    """The other end of every recorded phone<->LID pair that touches `hashes`, so a deletion follows a linked-ID to the rows stored under it."""
    hs = set(hashes)
    extra = set()
    for k in alias_keys:
        parts = str(k).split(":")
        if len(parts) == 2 and _SENDER_HASH_RE.match(parts[0]) and _SENDER_HASH_RE.match(parts[1]):
            if parts[0] in hs:
                extra.add(parts[1])
            if parts[1] in hs:
                extra.add(parts[0])
    return extra - hs


# ── BRIDGE-LEDGER-PRUNE-1 (2026-11-27): the bridge node forgets a ledger row after 24 h in MEMORY but its Dict copy was never deleted (3,534 rows against ~2,400 in the
# last 24 h), so the Dict only grew. The daily archiver prunes rows older than 24 h. Never guesses: a row with no readable timestamp is kept and counted, and a row
# still awaited by the receipt reconciler (PENDING_ROWS) is kept until that gives up.
LEDGER_MAX_AGE_S = 24 * 3600.0


def prune_bridge_ledger(ledger, index, now_ts, protect=(), max_age_s=LEDGER_MAX_AGE_S):
    """Delete ledger rows and index entries STRICTLY older than `max_age_s` (a row at exactly 24 h is kept). Returns counts."""
    protect = set(protect or ())
    out = {"ledger_pruned": 0, "ledger_kept_young": 0, "ledger_kept_protected": 0, "ledger_kept_bad_ts": 0, "index_pruned": 0, "index_kept_bad_ts": 0}
    for k, r in _safe_items(ledger):
        try:
            age = float(now_ts) - float((r or {}).get("ts"))
        except (TypeError, ValueError, AttributeError):
            out["ledger_kept_bad_ts"] += 1
            continue
        if age <= max_age_s:
            out["ledger_kept_young"] += 1
        elif k in protect:
            out["ledger_kept_protected"] += 1
        else:
            ledger.pop(k, None)
            out["ledger_pruned"] += 1
    for k, v in _safe_items(index):
        try:
            age = float(now_ts) - float(v)
        except (TypeError, ValueError):
            out["index_kept_bad_ts"] += 1
            continue
        if age > max_age_s:
            index.pop(k, None)
            out["index_pruned"] += 1
    return out
