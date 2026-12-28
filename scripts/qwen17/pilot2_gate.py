# -*- coding: utf-8 -*-
"""THE PILOT-2 TRAINING GATE (v21 pilot 2, design docs/decisions/2026-12-28_v21_pilot2_design.md). TRAINING REFUSES UNLESS ALL HOLD. Exit 0 cleared, 1 REFUSED (names what is missing), 2 could not evaluate (never a pass).

    python scripts/qwen17/pilot2_gate.py audit --data datasets/qwen17_pilot_v21p2_A       # runs the row audit over ALL rows (v20's audit environment) and writes the dataset's audit_report.json
    python scripts/qwen17/pilot2_gate.py draw-replay                                      # draws the 20-row replay sample for the advisor (docs/pilot2_replay_sample.json / .md; reproducible from the replay manifest)
    python scripts/qwen17/pilot2_gate.py record-replay VERDICTS.json                      # ONLY on the founder's reply: {"<row id>": "approve" | "reject: <reason>"} for the 20 ids
    python scripts/qwen17/pilot2_gate.py record-replay-frozen ORIGINAL.json REJECTS.json  # ONLY on the founder's reply: the original 20-row draw minus the rejected rows, pinned to the rebuilt replay sha256 (no redraw, 2026-12-28)
    python scripts/qwen17/pilot2_gate.py sign                                             # ONLY on the founder's reply: records the signature of the pilot-2 design AND its addendum, pinned to both files' sha256
    python scripts/qwen17/pilot2_gate.py --data datasets/qwen17_pilot_v21p2_A             # the gate

  (s) SIGNATURE: docs/pilot2_signoff.json is recorded as the founder's, with a date, and pins the sha256 of the design document and of the addendum as they are NOW (editing either voids it). Until then the gate refuses for this reason alone.
  (a) AUDIT: the audit report is for the CURRENT train + valid bytes and has 0 failures over EVERY row (arm rows and replay rows), in v20's audit environment; the dataset-level abstain ceiling is evaluated on the EXPOSURE view v20 train + arm + replay.
  (b) ARM ROWS: the arm's rows are the v21p arm rows BYTE FOR BYTE (every line of datasets/qwen17_pilot_v21p_<arm>/train.jsonl is a line of this train file), the v21p gate of that arm still clears (its 29 approved founder picks), the row count is 1,104 + 1,463.
  (c) REPLAY: the replay rows are exactly the manifest's set (docs/pilot2_replay_manifest.json, sha256 pinned), the SAME in both arms, each a v20 train row plus the three added keys; none is a do-not-carry id, an audit-flagged abstain row, an advisor-dropped base, or a row whose question
      or source is an arm row; none has a DEV r3 overlap; the writer part is shape-neutral (no 3-fact row; the exposure view keeps the abstain share within 0.19-0.21 at 1 and 2 facts for arm A).
  (d) REPLAY SAMPLE: the advisor's read of 20 random replay rows is recorded (every verdict approve), recorded as the founder's, pinned to the replay set's sha256.
  (e) valid.jsonl is v20's valid file BYTE FOR BYTE; (f) FUTA: futa_deletion.assert_files_clean over the two files (a missing deletion list refuses).
"Cannot evaluate" is exit 2, never a pass (R26)."""
import collections
import datetime
import hashlib
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import audit_dataset as AD  # noqa: E402
import build_pilot_v21p as BP  # noqa: E402
import build_pilot_v21p2 as B2  # noqa: E402
import pilot_gate as PG  # noqa: E402

DESIGN = os.path.join(REPO, "docs", "decisions", "2026-12-28_v21_pilot2_design.md")
ADDENDUM = os.path.join(REPO, "docs", "decisions", "2026-12-28_v21_pilot2_addendum_for_signature.md")
SIGNOFF = os.path.join(REPO, "docs", "pilot2_signoff.json")
REPLAY_SAMPLE = os.path.join(REPO, "docs", "pilot2_replay_sample.json")
REPLAY_SAMPLE_MD = os.path.join(REPO, "docs", "pilot2_replay_sample.md")
N_REPLAY_SAMPLE = 20
BAND = (0.19, 0.21)
EXPECTED_ROWS = 1104 + B2.N_REPLAY


def arm_of(d):
    b = os.path.basename(os.path.normpath(d))
    assert b in ("qwen17_pilot_v21p2_A", "qwen17_pilot_v21p2_B"), "not a pilot-2 dataset directory: " + b
    return b[-1]


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sha_text(p):
    """sha256 of a TEXT file with CRLF read as LF: the signature must verify on the founder's CRLF checkout (Windows) and on the LF clone Kaggle makes."""
    return hashlib.sha256(open(p, "rb").read().replace(chr(13).encode() + chr(10).encode(), chr(10).encode())).hexdigest()


def replay_rows_of(rows):
    return [r for r in rows if r.get("pilot2_replay")]


def replay_sha(replay_rows):
    rows = [{k: v for k, v in r.items() if k != "_file"} for r in replay_rows]                      # `_file` is an in-memory tag of AD.load_rows, never part of the bytes
    return hashlib.sha256(B2.file_bytes(sorted(rows, key=lambda r: BP.H("p2|" + r["id"])))).hexdigest()


# ---- the signature -------------------------------------------------------------------------------------------------------------------------------------------------------
def signoff_problems(path=None, design=None, addendum=None):
    path, design, addendum = path or SIGNOFF, design or DESIGN, addendum or ADDENDUM
    if not os.path.exists(path):
        return ["signature: the founder has not signed the pilot-2 design and its addendum (docs/pilot2_signoff.json is absent)"]
    s = json.load(io.open(path, encoding="utf-8"))
    out = []
    if s.get("signed_by") != "founder" or not s.get("signed_date"):
        out.append("signature: not recorded as the founder's, with a date")
    for key, p in (("design_sha256", design), ("addendum_sha256", addendum)):
        if not os.path.exists(p):
            out.append("signature: %s is missing" % os.path.basename(p))
        elif s.get(key) != sha_text(p):
            out.append("signature: %s no longer matches the signed text (editing it voids the signature)" % os.path.basename(p))
    return out


def cmd_sign():
    rec = {"what": "the founder's signature of the v21 pilot-2 design and of its dated addendum (the frozen prediction's carried-over wording)", "design_sha256": sha_text(DESIGN), "addendum_sha256": sha_text(ADDENDUM),
           "signed_by": "founder", "signed_date": datetime.date.today().isoformat()}
    with io.open(SIGNOFF, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, indent=1)
    print("recorded the signature:", rec["design_sha256"][:12], rec["addendum_sha256"][:12])
    return 0


# ---- the replay sample --------------------------------------------------------------------------------------------------------------------------------------------------
def draw_replay_sample(replay_rows, n=N_REPLAY_SAMPLE):
    """-> [(id, group)]: n rows of the replay set, stratified by task group (largest remainder, at least one each), seed = the first 8 hex digits of the replay set's sha256. PURE."""
    st = collections.defaultdict(list)
    for r in replay_rows:
        st[r["pilot2_group"]].append(r["id"])
    share = B2.alloc({k: len(v) for k, v in st.items()}, {k: len(v) for k, v in st.items()}, n)
    rng = random.Random(int(replay_sha(replay_rows)[:8], 16))
    out = []
    for k in sorted(st):
        out += [(i, k) for i in rng.sample(sorted(st[k]), share[k])]
    return out


FROZEN_MODE = "frozen_draw_minus_rejected"


def frozen_replay_sample_problems(replay_rows, s):
    """The FROZEN-DRAW form (advisor and founder, 2026-12-28): the advisor read 20 replay rows and rejected one; the row was removed from the replay and its slot refilled in place, so the sample is NOT redrawn: it is the original
    draw minus the rejected row, pinned to the rebuilt replay set's sha256. Refuses unless picks == original ids minus rejected, every pick is a row of the CURRENT replay, no rejected row is, every verdict is approve, and it is recorded
    as the founder's with a date."""
    out = []
    od, rej, picks = s.get("original_draw") or {}, s.get("rejected") or [], s.get("picks") or []
    oids, rids = list(od.get("ids") or []), [x.get("id") for x in rej]
    if len(oids) != N_REPLAY_SAMPLE or len(set(oids)) != N_REPLAY_SAMPLE or not od.get("replay_rows_sha256") or not od.get("seed"):
        out.append("replay sample: the original draw (20 ids, its replay sha256 and seed) is not recorded")
    if len(rids) != len(set(rids)) or not set(rids) <= set(oids) or any(not str(x.get("reason") or "").strip() or not str(x.get("verdict", "")).startswith("reject:") for x in rej):
        out.append("replay sample: every rejected row must be one of the original 20 ids with a reject verdict and a reason")
    if [p.get("id") for p in picks] != [i for i in oids if i not in set(rids)] or s.get("n") != len(picks) or len(picks) != N_REPLAY_SAMPLE - len(rids):
        out.append("replay sample: the picks are not exactly the original draw minus the rejected rows")
    in_replay = {r["id"] for r in replay_rows}
    gone = [p.get("id") for p in picks if p.get("id") not in in_replay]
    if gone:
        out.append("replay sample: %d approved picks are not rows of the current replay set (e.g. %s)" % (len(gone), gone[0]))
    back = [i for i in rids if i in in_replay]
    if back:
        out.append("replay sample: a rejected row is still in the replay set: " + ", ".join(back))
    pending = sum(1 for p in picks if p.get("verdict") is None)
    if pending:
        out.append("replay sample: %d of %d verdicts still awaiting the advisor / founder" % (pending, len(picks)))
    if any(p.get("verdict") not in (None, "approve") for p in picks):
        out.append("replay sample: a pick carries a verdict other than approve (a rejected row belongs in `rejected`)")
    if not pending and (s.get("recorded_by") != "founder" or not s.get("recorded_date")):
        out.append("replay sample: the verdicts are not recorded as the founder's, with a date")
    return out


def replay_sample_problems(replay_rows, path=None):
    path = path or REPLAY_SAMPLE
    if not os.path.exists(path):
        return ["replay sample: not drawn (python scripts/qwen17/pilot2_gate.py draw-replay)"]
    s = json.load(io.open(path, encoding="utf-8"))
    picks = s.get("picks") or []
    out = []
    if s.get("replay_rows_sha256") != replay_sha(replay_rows):
        return ["replay sample: drawn from a different replay set (a rebuild voids it: draw again)"]
    if s.get("mode") == FROZEN_MODE:
        return frozen_replay_sample_problems(replay_rows, s)
    if [p.get("id") for p in picks] != [i for i, _ in draw_replay_sample(replay_rows, s.get("n", N_REPLAY_SAMPLE))] or len(picks) != N_REPLAY_SAMPLE:
        out.append("replay sample: the ids are not the reproducible draw for this replay set's hash")
    pending = sum(1 for p in picks if p.get("verdict") is None)
    rejected = [p["id"] for p in picks if p.get("verdict") not in (None, "approve")]
    if pending:
        out.append("replay sample: %d of %d verdicts still awaiting the advisor / founder" % (pending, len(picks)))
    if rejected:
        out.append("replay sample: rejected: " + ", ".join(rejected) + " (exclude the row, rebuild, draw again)")
    if not pending and not rejected and (s.get("recorded_by") != "founder" or not s.get("recorded_date")):
        out.append("replay sample: the verdicts are not recorded as the founder's, with a date")
    return out


def cmd_draw_replay():
    rows = replay_rows_of(AD.load_rows(B2.OUT_DIRS["A"]))
    by_id = {r["id"]: r for r in rows}
    picks = draw_replay_sample(rows)
    sha = replay_sha(rows)
    rec = {"scope": "the pilot-2 replay set (the same 1,463 rows in both arms): already-approved v20 train rows, a light check", "replay_rows_sha256": sha, "seed": int(sha[:8], 16), "n": N_REPLAY_SAMPLE,
           "picks": [{"id": i, "group": g, "verdict": None} for i, g in picks], "recorded_by": None, "recorded_date": None}
    with io.open(REPLAY_SAMPLE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    L = ["# Pilot-2 replay sample: 20 random rows of the replay set (a light check; these are v20 train rows already approved in the v20 round)", "",
         "Replay set sha256 `%s`, seed %d (first 8 hex digits), stratified by task group, at least one per group. Reply per row **approve** or **reject: reason**. Nothing is recorded until you reply; a rebuild voids this sample." % (sha, int(sha[:8], 16)), ""]
    for n, (i, g) in enumerate(picks, 1):
        r = by_id[i]
        L.append("### %d. `%s` (%s, %s)" % (n, i, r["rule_id"], g))
        for role, t in r.get("history") or []:
            L.append("- history %s: %s" % (role, t))
        L.append("- **message:** " + r["question"])
        if r["kind"] == "answer":
            L.append("- facts shown: " + " | ".join(x[:160] for x in r.get("facts") or []))
            L.append("- covers: %s" % r.get("covers"))
            L.append("- **reply:** " + (r.get("answer") or "(abstains: no answer text)"))
        else:
            L.append("- **frame the model must write:** " + r["messages"][-1]["content"][:600])
        L += ["", "VERDICT: &nbsp;", ""]
    with io.open(REPLAY_SAMPLE_MD, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("drew %d replay rows over %d groups: %s" % (len(picks), len({g for _, g in picks}), REPLAY_SAMPLE_MD))
    return 0


def cmd_record_replay_frozen(original_path, rejects_path):
    """ONLY on the founder's reply: converts the sample as drawn (ORIGINAL_PATH: a copy of docs/pilot2_replay_sample.json, 20 picks) into the frozen-draw record against the REBUILT replay set. REJECTS_PATH is {"<row id>": "<reason>"};
    every other pick is recorded approve. Refuses a reject that is not in the original 20, and a replay set in which a rejected row survives or an approved pick is missing."""
    orig = json.load(io.open(original_path, encoding="utf-8"))
    rejects = json.load(io.open(rejects_path, encoding="utf-8"))
    oids = [p["id"] for p in orig["picks"]]
    if len(oids) != N_REPLAY_SAMPLE or not set(rejects) <= set(oids) or not rejects:
        print("REFUSED: the original draw must hold 20 ids and the rejects must be a non-empty subset of them.")
        return 1
    rows = replay_rows_of(AD.load_rows(B2.OUT_DIRS["A"]))
    rec = {"scope": orig.get("scope"), "mode": FROZEN_MODE, "replay_rows_sha256": replay_sha(rows), "seed": int(replay_sha(rows)[:8], 16), "n": N_REPLAY_SAMPLE - len(rejects),
           "original_draw": {"replay_rows_sha256": orig["replay_rows_sha256"], "seed": orig["seed"], "ids": oids, "drawn_from": "the replay set at the original replay_rows_sha256 (git dfe224c's predecessor 54afd59), reproducible with draw_replay_sample"},
           "rejected": [{"id": i, "verdict": "reject: " + rejects[i], "reason": rejects[i]} for i in oids if i in rejects],
           "picks": [{"id": p["id"], "group": p["group"], "verdict": "approve"} for p in orig["picks"] if p["id"] not in rejects],
           "recorded_by": "founder", "recorded_date": datetime.date.today().isoformat()}
    probs = frozen_replay_sample_problems(rows, rec)
    if probs:
        print("REFUSED: " + "; ".join(probs))
        return 1
    with io.open(REPLAY_SAMPLE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print("recorded the frozen replay sample: %d approvals, %d rejected (%s)" % (len(rec["picks"]), len(rec["rejected"]), ", ".join(r["id"] for r in rec["rejected"])))
    return 0


def cmd_record_replay(path):
    verdicts = json.load(io.open(path, encoding="utf-8"))
    rec = json.load(io.open(REPLAY_SAMPLE, encoding="utf-8"))
    ids = [p["id"] for p in rec["picks"]]
    if set(verdicts) != set(ids):
        print("REFUSED: the verdicts must cover exactly the %d drawn ids." % len(ids))
        return 1
    for p in rec["picks"]:
        v = verdicts[p["id"]]
        if not (v == "approve" or str(v).startswith("reject:")):
            print("REFUSED: verdict for %s must be 'approve' or 'reject: <reason>'." % p["id"])
            return 1
        p["verdict"] = v
    rec["recorded_by"] = "founder"
    rec["recorded_date"] = datetime.date.today().isoformat()
    with io.open(REPLAY_SAMPLE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print("recorded", sum(1 for p in rec["picks"] if p["verdict"] == "approve"), "approvals")
    return 0


# ---- the audit ---------------------------------------------------------------------------------------------------------------------------------------------------------
def exposure_view(d):
    rows = AD.load_rows(d)
    train = [r for r in rows if r["_file"] == "train.jsonl"]
    arm_rows = [r for r in train if not r.get("pilot2_replay")]
    return B2.exposure_balance(arm_rows, replay_rows_of(train)), arm_rows, replay_rows_of(train)


def audit(d, write=True):
    _ad, B = BP.audit_setup()                                                            # noqa: N806  (the audit environment v20 ran in; it chdirs to the repo)
    arm_of(d)
    rows = AD.load_rows(d)
    rep = {"rows": len(rows), "checks": {}, "failures": 0}
    for name, fn in AD.W6_CHECKS:
        bad = []
        for r in rows:
            for why in fn(r, B):
                bad.append({"id": r.get("id"), "rule": r.get("rule_id"), "why": why, "question": r["question"][:90], "answer": (r.get("answer") or "")[:140]})
        rep["checks"][name] = {"failures": len(bad), "examples": bad[:6]}
        rep["failures"] += len(bad)
    ev, _a, _r = exposure_view(d)
    tot_a = sum(v["answer_rows"] for v in ev.values())
    tot_b = sum(v["abstain_rows"] for v in ev.values())
    share = round(tot_b / tot_a, 4)
    rep["dataset_checks"] = {"exposure_view_v20_train_plus_arm_plus_replay": ev, "H14_abstain_ceiling_on_exposure_view": {"ceiling": AD.ABSTAIN_CEILING, "share": share, "ok": share <= AD.ABSTAIN_CEILING}}
    if not rep["dataset_checks"]["H14_abstain_ceiling_on_exposure_view"]["ok"]:
        rep["failures"] += 1
    rep["dataset_sha256"] = AD.dataset_sha256(d)
    if write:
        with io.open(os.path.join(d, "audit_report.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    return rep


# ---- the gate ----------------------------------------------------------------------------------------------------------------------------------------------------------
def check(d, signoff=None, replay_sample=None, manifest=None):
    """-> (ok, report). Raises on a missing file (the caller turns that into exit 2). `signoff`, `replay_sample`, `manifest` default to the committed files (tests pass copies)."""
    arm = arm_of(d)
    manifest = manifest or B2.MANIFEST
    problems = []
    rep = {}
    problems += signoff_problems(signoff)
    rows = AD.load_rows(d)
    train = [r for r in rows if r["_file"] == "train.jsonl"]
    rep["dataset_sha256"] = AD.dataset_sha256(d)
    # (a) audit
    ap = os.path.join(d, "audit_report.json")
    a = json.load(io.open(ap, encoding="utf-8")) if os.path.exists(ap) else None
    if a is None:
        problems.append("audit: no audit report (python scripts/qwen17/pilot2_gate.py audit --data ...)")
    elif a.get("dataset_sha256") != rep["dataset_sha256"]:
        problems.append("audit: the audit report is for different bytes (a rebuild voids it: run the audit again)")
    elif a.get("failures"):
        problems.append("audit: %d failures" % a["failures"])
    rep["audit_failures"] = (a or {}).get("failures")
    # (b) arm rows
    src_dir = B2.ARM_SRC[arm]
    src_lines = [l for l in io.open(os.path.join(src_dir, "train.jsonl"), encoding="utf-8") if l.strip()]
    mine = {l.rstrip("\n") for l in io.open(os.path.join(d, "train.jsonl"), encoding="utf-8") if l.strip()}
    missing = [l for l in src_lines if l.rstrip("\n") not in mine]
    if missing or len(src_lines) != BP.TOTAL:
        problems.append("arm rows: %d of the %d v21p arm-%s rows are not in this train file byte for byte" % (len(missing), BP.TOTAL, arm))
    ok_src, rep_src = PG.check(src_dir)
    if not ok_src:
        problems.append("arm rows: the v21p arm-%s gate no longer clears: %s" % (arm, "; ".join(rep_src["problems"])))
    rep["sample_rows"] = rep_src.get("sample_rows")
    if len(train) != EXPECTED_ROWS:
        problems.append("provenance: %d train rows, expected %d" % (len(train), EXPECTED_ROWS))
    if len({r["id"] for r in train}) != len(train):
        problems.append("provenance: duplicate row ids")
    # (c) the replay set
    replay = replay_rows_of(train)
    man = json.load(io.open(manifest, encoding="utf-8"))
    if len(replay) != B2.N_REPLAY:
        problems.append("replay: %d replay rows, expected %d" % (len(replay), B2.N_REPLAY))
    if sorted(r["id"] for r in replay) != man["ids"] or replay_sha(replay) != man["replay_rows_sha256"]:
        problems.append("replay: the replay rows are not exactly the manifest's set (or differ from it in bytes)")
    other = "B" if arm == "A" else "A"
    other_dir = B2.OUT_DIRS[other]
    if os.path.exists(os.path.join(other_dir, "train.jsonl")) and replay_sha(replay_rows_of(AD.load_rows(other_dir))) != replay_sha(replay):
        problems.append("replay: the two arms do not carry an identical replay set")
    v20 = {r["id"]: r for r in BP.jl(os.path.join(BP.V20, "train.jsonl"))}
    notv20 = [r["id"] for r in replay if r["id"] not in v20 or {k: v for k, v in r.items() if k not in ("pilot_kind", "pilot2_replay", "pilot2_group", "_file")} != v20[r["id"]]]
    if notv20:
        problems.append("replay: %d replay rows are not v20 train rows (plus the three added keys), e.g. %s" % (len(notv20), notv20[0]))
    dnc = set(json.load(io.open(B2.DNC, encoding="utf-8"))["do_not_carry_all_ids"])
    flagged = {x["id"] for x in json.load(io.open(B2.AUDIT_ROWS, encoding="utf-8"))["v20_train"] if x["reasons"]}
    arms_q = {BP.norm(r["question"]) for r in BP.jl(os.path.join(B2.ARM_SRC["A"], "train.jsonl")) + BP.jl(os.path.join(B2.ARM_SRC["B"], "train.jsonl"))}
    for name, bad in (("a do-not-carry id", [r["id"] for r in replay if r["id"] in dnc]), ("an audit-flagged abstain row", [r["id"] for r in replay if r["id"] in flagged]),
                      ("an advisor-dropped base row", [r["id"] for r in replay if r["id"].split("_k")[0] in B2.ADVISOR_DROPPED]), ("a row whose question is an arm row's question", [r["id"] for r in replay if BP.norm(r["question"]) in arms_q])):
        if bad:
            problems.append("replay: %d replay rows are %s (e.g. %s)" % (len(bad), name, bad[0]))
    if [r["id"] for r in replay if r["id"] in B2.REPLAY_REJECTED]:
        problems.append("replay: an advisor-rejected replay row is in the replay set: " + ", ".join(sorted(r["id"] for r in replay if r["id"] in B2.REPLAY_REJECTED)))
    if [r["id"] for r in replay if r["kind"] == "answer" and len(BP.shown(r)) >= 3]:
        problems.append("replay: a 3-fact writer row is in the replay (it would pull the 3-fact abstain share below the band)")
    dev = json.load(io.open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    ov = BP.overlap(train, dev)
    rep["dev_overlap"] = ov
    if ov["exact"] or ov["near_duplicate_jaccard_ge_0_7"] or ov["shared_8gram"]:
        problems.append("dev overlap: %s" % json.dumps(ov))
    ev, _a2, _r2 = exposure_view(d)
    rep["exposure_balance"] = ev
    if arm == "A":
        for k in ("1", "2", "3"):
            s = ev.get(k, {}).get("share")
            if s is None or not (BAND[0] <= s <= BAND[1]):
                problems.append("balance: the %s-fact abstain share on the exposure view is %s, outside %s" % (k, s, BAND))
    # (d) the replay sample
    problems += replay_sample_problems(replay, replay_sample)
    # (e) valid, (f) FUTA
    if sha_file(os.path.join(d, "valid.jsonl")) != sha_file(os.path.join(BP.V20, "valid.jsonl")):
        problems.append("provenance: valid.jsonl is not v20's valid file byte for byte")
    import futa_deletion
    futa_deletion.assert_files_clean([os.path.join(d, "train.jsonl"), os.path.join(d, "valid.jsonl")])
    rep["problems"] = problems
    return (not problems), rep


def parse(argv):
    cmd, d, extra, i = None, None, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--data" and i + 1 < len(argv):
            d, i = argv[i + 1], i + 2
        elif a.startswith("--data="):
            d, i = a.split("=", 1)[1], i + 1
        elif cmd is None and a in ("audit", "draw-replay", "record-replay", "record-replay-frozen", "sign"):
            cmd, i = a, i + 1
        elif cmd in ("record-replay", "record-replay-frozen") and not a.startswith("-"):
            extra.append(a)
            i += 1
        else:
            raise ValueError("unknown argument %r (usage: pilot2_gate.py [audit|draw-replay|record-replay|sign] --data DIR)" % a)
    if cmd in (None, "audit") and d is None:
        raise ValueError("--data DIR is required")
    return cmd, (None if d is None else (d if os.path.isabs(d) else os.path.normpath(os.path.join(REPO, d)))), extra


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    try:
        cmd, d, extra = parse(argv)
        if cmd == "audit":
            rep = audit(d)
            print("PILOT-2 AUDIT:", "PASSED" if not rep["failures"] else "FAILED (%d)" % rep["failures"], "over", rep["rows"], "rows, sha256", rep["dataset_sha256"][:12])
            return 0 if not rep["failures"] else 1
        if cmd == "draw-replay":
            return cmd_draw_replay()
        if cmd == "record-replay-frozen":
            return cmd_record_replay_frozen(extra[0], extra[1])
        if cmd == "record-replay":
            return cmd_record_replay(extra[0])
        if cmd == "sign":
            return cmd_sign()
        ok, rep = check(d)
    except Exception as e:                                           # noqa: BLE001
        print("PILOT-2 GATE: COULD NOT EVALUATE (%s: %s). This is NOT a pass." % (type(e).__name__, e))
        return 2
    if ok:
        print("PILOT-2 GATE: CLEARED (signed, audit clean, arm rows byte for byte + %d approved founder picks, replay set %d rows identical in both arms, replay sample approved, DEV overlap 0, FUTA; sha256 %s)." % (rep["sample_rows"], B2.N_REPLAY, rep["dataset_sha256"][:12]))
        return 0
    print("PILOT-2 GATE: REFUSED.")
    for p in rep["problems"]:
        print("  - " + p)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
