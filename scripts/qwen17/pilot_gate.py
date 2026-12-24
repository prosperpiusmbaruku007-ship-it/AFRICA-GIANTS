# -*- coding: utf-8 -*-
"""THE PILOT TRAINING GATE (v21 pilot, founder-approved design 2026-12-25). R50's two limbs, over a pilot dataset directory, PLUS the pilot's own checks. TRAINING REFUSES UNLESS ALL HOLD:

    python scripts/qwen17/pilot_gate.py audit --data datasets/qwen17_pilot_v21p_A     # runs the row audit over ALL rows of this dataset, writes its audit_report.json (never a pass by itself)
    python scripts/qwen17/pilot_gate.py draw  --data datasets/qwen17_pilot_v21p_A     # draws the founder's 30-row sample for THIS arm (docs/founder_sample_pilot_A.json / .md)
    python scripts/qwen17/pilot_gate.py record --data DIR VERDICTS.json               # ONLY on the founder's reply (never on the assistant's initiative)
    python scripts/qwen17/pilot_gate.py --data datasets/qwen17_pilot_v21p_A           # the gate: exit 0 cleared, 1 REFUSED (names what is missing), 2 could not evaluate (never a pass)

  (a) R50 limb (a): the audit report is for the CURRENT train+valid bytes and has 0 failures (the row checks of audit_dataset.W6_CHECKS over EVERY row; the dataset-level H14 ceiling is evaluated on the COMBINED
      training view v20 train + this arm's rows, because the pilot trains ON TOP of v20 and its 235 added abstain rows are not a dataset of their own).
  (b) R50 limb (b): the founder approved a random 30-row sample of THIS arm's dataset, drawn after the final rebuild (scripts/qwen17/training_gate.check with this arm's sample file).
  (c) PROVENANCE: every train row is one of the arm's declared kinds (A: P1 P2 P3 P4; B: B), each row's source id exists in the pinned v19 / v20 train, the row count is 1,104, valid.jsonl is v20's valid file BYTE FOR BYTE.
  (d) DEV OVERLAP: 0 exact, 0 near-duplicate (word-set Jaccard >= 0.7) and 0 shared 8-gram between any train question and any of the 210 DEV questions (recomputed here, not read from the build report).
  (e) BALANCE (arm A only; the design's stated result): on the combined view v20 train + arm A, the abstain share of the train ANSWER rows is within 0.19-0.21 for one-fact, two-fact and three-fact prompts and at most 0.20 overall.
  (f) FUTA: futa_deletion.assert_files_clean over the two files (a missing deletion list refuses).
"Cannot evaluate" is exit 2, never a pass (R26)."""
import collections
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import audit_dataset as AD  # noqa: E402
import build_pilot_v21p as BP  # noqa: E402
import founder_sample as FS  # noqa: E402
import training_gate as TG  # noqa: E402

KINDS = {"A": {"P1_v19_one_fact", "P2_one_fact_render", "P3_abstain_k2", "P4_abstain_k3"}, "B": {"B_v19_an12_two_fact"}}
BAND = (0.19, 0.21)


def arm_of(d):
    b = os.path.basename(os.path.normpath(d))
    assert b in ("qwen17_pilot_v21p_A", "qwen17_pilot_v21p_B"), "not a pilot dataset directory: " + b
    return b[-1]


def sample_path(arm):
    return os.path.join(REPO, "docs", "founder_sample_pilot_%s.json" % arm)


def sample_md(arm):
    return os.path.join(REPO, "docs", "founder_sample_pilot_%s.md" % arm)


def combined_balance(rows, arm):
    """The abstain share of the TRAIN answer rows by number of facts shown, over v20 train + this arm (arm A) or v20 train + B. PURE given the rows."""
    v20 = BP.jl(os.path.join(BP.V20, "train.jsonl"))
    by = collections.defaultdict(lambda: [0, 0])
    tot = [0, 0]
    for r in v20 + [r for r in rows if r.get("_file", "train.jsonl") != "valid.jsonl"]:
        if r.get("kind") != "answer":
            continue
        n = len(BP.shown(r))
        ab = 1 if BP.cov(r) is False else 0
        by[n][0] += 1
        by[n][1] += ab
        tot[0] += 1
        tot[1] += ab
    return {"by_n_facts": {str(k): {"answer_rows": a, "abstain_rows": b, "share": round(b / a, 4)} for k, (a, b) in sorted(by.items())}, "overall": {"answer_rows": tot[0], "abstain_rows": tot[1], "share": round(tot[1] / tot[0], 4)}}


def audit(d, write=True):
    _ad, B = BP.audit_setup()                                                           # noqa: N806  (the audit environment v20 ran in; it chdirs to the repo)
    arm = arm_of(d)
    rows = AD.load_rows(d)
    rep = {"rows": len(rows), "checks": {}, "failures": 0}
    for name, fn in AD.W6_CHECKS:
        bad = []
        for r in rows:
            for why in fn(r, B):
                bad.append({"id": r.get("id"), "rule": r.get("rule_id"), "why": why, "question": r["question"][:90], "answer": (r.get("answer") or "")[:140]})
        rep["checks"][name] = {"failures": len(bad), "examples": bad[:6]}
        rep["failures"] += len(bad)
    cb = combined_balance(rows, arm)
    rep["dataset_checks"] = {"combined_view_v20_train_plus_arm": cb, "H14_abstain_ceiling_on_combined_view": {"ceiling": AD.ABSTAIN_CEILING, "share": cb["overall"]["share"], "ok": cb["overall"]["share"] <= AD.ABSTAIN_CEILING}}
    if not rep["dataset_checks"]["H14_abstain_ceiling_on_combined_view"]["ok"]:
        rep["failures"] += 1
    rep["dataset_sha256"] = AD.dataset_sha256(d)
    if write:
        with io.open(os.path.join(d, "audit_report.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    return rep


def check(d):
    """-> (ok, report). Raises on a missing file (the caller turns that into exit 2)."""
    arm = arm_of(d)
    problems = []
    ok_r50, rep = TG.check(d, sample_path(arm))
    problems += rep["problems"]
    rows = AD.load_rows(d)
    train = [r for r in rows if r["_file"] == "train.jsonl"]
    # (c) provenance
    if len(train) != BP.TOTAL:
        problems.append("provenance: %d train rows, expected %d" % (len(train), BP.TOTAL))
    bad_kind = [r["id"] for r in train if r.get("pilot_kind") not in KINDS[arm]]
    if bad_kind:
        problems.append("provenance: %d rows have a pilot_kind outside arm %s's declared kinds (e.g. %s)" % (len(bad_kind), arm, bad_kind[0]))
    v19 = {r["id"] for r in BP.jl(os.path.join(BP.V19, "train.jsonl"))}
    v20 = {r["id"] for r in BP.jl(os.path.join(BP.V20, "train.jsonl"))}
    for r in train:
        src = r.get("pilot_src_id") or r["id"]
        if src not in (v20 if r.get("pilot_kind") in ("P3_abstain_k2", "P4_abstain_k3") else v19):
            problems.append("provenance: row %s has no source row in the pinned v19 / v20 train" % r["id"])
            break
    if len({r["id"] for r in train}) != len(train):
        problems.append("provenance: duplicate row ids")
    if BP.sha_file(os.path.join(d, "valid.jsonl")) != BP.sha_file(os.path.join(BP.V20, "valid.jsonl")):
        problems.append("provenance: valid.jsonl is not v20's valid file byte for byte")
    # (d) DEV overlap, recomputed
    dev = json.load(io.open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    ov = BP.overlap(train, dev)
    rep["dev_overlap"] = ov
    if ov["exact"] or ov["near_duplicate_jaccard_ge_0_7"] or ov["shared_8gram"]:
        problems.append("dev overlap: %s" % json.dumps(ov))
    # (e) balance (arm A)
    cb = combined_balance(rows, arm)
    rep["combined_balance"] = cb
    if arm == "A":
        for k in ("1", "2", "3"):
            s = cb["by_n_facts"].get(k, {}).get("share")
            if s is None or not (BAND[0] <= s <= BAND[1]):
                problems.append("balance: the %s-fact abstain share is %s, outside %s" % (k, s, BAND))
        if cb["overall"]["share"] > AD.ABSTAIN_CEILING:
            problems.append("balance: the overall abstain share %.4f is above the H14 ceiling" % cb["overall"]["share"])
    # (f) FUTA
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
        elif cmd is None and a in ("audit", "draw", "record"):
            cmd, i = a, i + 1
        elif cmd == "record" and not a.startswith("-"):
            extra.append(a)
            i += 1
        else:
            raise ValueError("unknown argument %r (usage: pilot_gate.py [audit|draw|record] --data DIR)" % a)
    if d is None:
        raise ValueError("--data DIR is required")
    return cmd, (d if os.path.isabs(d) else os.path.normpath(os.path.join(REPO, d))), extra


def cmd_draw(d):
    arm = arm_of(d)
    sha = AD.dataset_sha256(d)
    ap = os.path.join(d, "audit_report.json")
    a = json.load(io.open(ap, encoding="utf-8")) if os.path.exists(ap) else {}
    if a.get("dataset_sha256") != sha or a.get("failures"):
        print("REFUSED: draw the sample only after a CLEAN audit of THIS dataset (pilot_gate.py audit --data ...).")
        return 1
    rows = AD.load_rows(d)
    picks = FS.draw(rows, sha)
    by_id = {r["id"]: r for r in rows}
    rec = {"dataset_sha256": sha, "seed": FS.seed_of(sha), "n": FS.N, "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks], "recorded_by": None, "recorded_date": None}
    with io.open(sample_path(arm), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    md = FS.render_md(by_id, picks, sha, FS.seed_of(sha)).replace("# Founder sample: 30 rows drawn after the final rebuild", "# PILOT arm %s founder sample: 30 rows drawn after the final rebuild (v21 pilot; the rows are v19 / v20 train rows or re-renders of them)" % arm)
    with io.open(sample_md(arm), "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    print("drew %d rows, seed %s: %s" % (len(picks), FS.seed_of(sha), sample_md(arm)))
    return 0


def cmd_record(d, path):
    import datetime
    arm = arm_of(d)
    verdicts = json.load(io.open(path, encoding="utf-8"))
    rec = json.load(io.open(sample_path(arm), encoding="utf-8"))
    ids = [p["id"] for p in rec["picks"]]
    if set(verdicts) != set(ids):
        print("REFUSED: the verdicts must cover exactly the 30 drawn ids.")
        return 1
    for p in rec["picks"]:
        v = verdicts[p["id"]]
        if not (v == "approve" or str(v).startswith("reject:")):
            print("REFUSED: verdict for %s must be 'approve' or 'reject: <reason>'." % p["id"])
            return 1
        p["verdict"] = v
    rec["recorded_by"] = "founder"
    rec["recorded_date"] = datetime.date.today().isoformat()
    with io.open(sample_path(arm), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print("recorded", sum(1 for p in rec["picks"] if p["verdict"] == "approve"), "approvals")
    return 0


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    try:
        cmd, d, extra = parse(argv)
        if cmd == "audit":
            rep = audit(d)
            print("PILOT AUDIT:", "PASSED" if not rep["failures"] else "FAILED (%d)" % rep["failures"], "over", rep["rows"], "rows, sha256", rep["dataset_sha256"][:12])
            return 0 if not rep["failures"] else 1
        if cmd == "draw":
            return cmd_draw(d)
        if cmd == "record":
            return cmd_record(d, extra[0])
        ok, rep = check(d)
    except Exception as e:                                           # noqa: BLE001
        print("PILOT GATE: COULD NOT EVALUATE (%s: %s). This is NOT a pass." % (type(e).__name__, e))
        return 2
    if ok:
        print("PILOT GATE: CLEARED (audit clean, founder sample of %d approved, provenance, DEV overlap 0, balance, FUTA; sha256 %s)." % (rep["sample_rows"], rep["dataset_sha256"][:12]))
        return 0
    print("PILOT GATE: REFUSED.")
    for p in rep["problems"]:
        print("  - " + p)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
