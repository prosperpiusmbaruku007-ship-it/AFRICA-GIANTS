# -*- coding: utf-8 -*-
"""THE PILOT TRAINING GATE (v21 pilot, founder-approved design 2026-12-25). R50's two limbs, over a pilot dataset directory, PLUS the pilot's own checks. TRAINING REFUSES UNLESS ALL HOLD:

    python scripts/qwen17/pilot_gate.py audit --data datasets/qwen17_pilot_v21p_A     # runs the row audit over ALL rows of this dataset, writes its audit_report.json (never a pass by itself)
    python scripts/qwen17/pilot_gate.py draw  --data datasets/qwen17_pilot_v21p_A     # draws the founder's 30-row sample for THIS arm (docs/founder_sample_pilot_A.json / .md)
    python scripts/qwen17/pilot_gate.py record --data DIR VERDICTS.json               # ONLY on the founder's reply (never on the assistant's initiative)
    python scripts/qwen17/pilot_gate.py record-frozen --data DIR ORIGINAL.json REJECTS.json   # ONLY on the founder's reply: the original draw minus the rejected rows, pinned to the rebuilt train sha256 (no redraw, 2026-12-27)
    python scripts/qwen17/pilot_gate.py --data datasets/qwen17_pilot_v21p_A           # the gate: exit 0 cleared, 1 REFUSED (names what is missing), 2 could not evaluate (never a pass)

  (a) R50 limb (a): the audit report is for the CURRENT train+valid bytes and has 0 failures (the row checks of audit_dataset.W6_CHECKS over EVERY row; the dataset-level H14 ceiling is evaluated on the COMBINED
      training view v20 train + this arm's rows, because the pilot trains ON TOP of v20 and its 235 added abstain rows are not a dataset of their own).
  (b) R50 limb (b), REDEFINED 2026-12-27 (advisor): the founder approved a 30-row sample drawn from THIS ARM'S TRAIN FILE ONLY (the 1,104 new rows; the valid file is v20's byte for byte and was approved in the v20
      round), stratified over pilot_kind (arm A: P1 P2 P3 P4) or topic (arm B), seed = the first 8 hex digits of the train file's sha256; the sample records the train sha256 AND the pinned v20 valid sha256.
  (c) PROVENANCE: every train row is one of the arm's declared kinds (A: P1 P2 P3 P4; B: B), each row's source id exists in the pinned v19 / v20 train, the row count is 1,104, valid.jsonl is v20's valid file BYTE FOR BYTE.
  (d) DEV OVERLAP: 0 exact, 0 near-duplicate (word-set Jaccard >= 0.7) and 0 shared 8-gram between any train question and any of the 210 DEV questions (recomputed here, not read from the build report).
  (e) BALANCE (arm A only; the design's stated result): on the combined view v20 train + arm A, the abstain share of the train ANSWER rows is within 0.19-0.21 for one-fact, two-fact and three-fact prompts and at most 0.20 overall.
  (f) FUTA: futa_deletion.assert_files_clean over the two files (a missing deletion list refuses).
"Cannot evaluate" is exit 2, never a pass (R26)."""
import collections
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


N_SAMPLE = 30


def train_rows_of(d):
    return [r for r in AD.load_rows(d) if r["_file"] == "train.jsonl"]


def strata_of(arm, r):
    return r["pilot_kind"] if arm == "A" else r["topic"]


def draw_train(train_rows, arm, train_sha, n=N_SAMPLE):
    """-> [(id, stratum)] drawn from the arm's TRAIN rows only. Strata: pilot_kind (A) or topic (B), proportional shares by largest remainder, at least one each, ids drawn from the id-sorted list with
    random.Random(first 8 hex digits of the train file's sha256). PURE: the same rows and hash give the same 30."""
    st = collections.defaultdict(list)
    for r in train_rows:
        st[strata_of(arm, r)].append(r["id"])
    share = FS.allocate({k: len(v) for k, v in st.items()}, n)
    rng = random.Random(int(train_sha[:8], 16))
    out = []
    for k in sorted(st):
        out += [(i, k) for i in rng.sample(sorted(st[k]), share[k])]
    return out


FROZEN_MODE = "frozen_draw_minus_rejected"


def frozen_sample_problems(d, arm, s, rep):
    """R50 limb (b), the FROZEN-DRAW form (advisor and founder, 2026-12-27). The advisor read the 30 rows of an earlier draw and rejected some; the pilot is an instrument, never a candidate, and each defect rate is
    small, so the sample is NOT redrawn after the rebuild: it is the original draw minus the rejected rows. The record carries the original draw (its train sha256, seed and ids), the rejected rows with their reasons,
    and the approved picks; this refuses unless picks == original ids minus rejected ids, every pick is a row of the CURRENT train file, no rejected row is, every verdict is approve, and it is recorded as the founder's."""
    out = []
    od, rej, picks = s.get("original_draw") or {}, s.get("rejected") or [], s.get("picks") or []
    oids, rids = list(od.get("ids") or []), [x.get("id") for x in rej]
    if len(oids) != N_SAMPLE or len(set(oids)) != N_SAMPLE or not od.get("train_sha256") or not od.get("seed"):
        out.append("sample: the original draw (30 ids, its train sha256 and seed) is not recorded")
    if len(rids) != len(set(rids)) or not set(rids) <= set(oids) or any(not str(x.get("reason") or "").strip() or not str(x.get("verdict", "")).startswith("reject:") for x in rej):
        out.append("sample: every rejected row must be one of the original 30 ids with a reject verdict and a reason")
    if [p.get("id") for p in picks] != [i for i in oids if i not in set(rids)] or s.get("n") != len(picks) or len(picks) != N_SAMPLE - len(rids):
        out.append("sample: the picks are not exactly the original draw minus the rejected rows")
    in_train = {r["id"] for r in train_rows_of(d)}
    gone = [p.get("id") for p in picks if p.get("id") not in in_train]
    if gone:
        out.append("sample: %d approved picks are not rows of the current train file (e.g. %s): the rebuild moved them out" % (len(gone), gone[0]))
    back = [i for i in rids if i in in_train]
    if back:
        out.append("sample: a rejected row is still in the train file: " + ", ".join(back))
    pending = sum(1 for p in picks if p.get("verdict") is None)
    if pending:
        out.append("sample: %d of %d verdicts still awaiting the founder" % (pending, len(picks)))
    if any(p.get("verdict") not in (None, "approve") for p in picks):
        out.append("sample: a pick carries a verdict other than approve (a rejected row belongs in `rejected`)")
    if not pending and (s.get("recorded_by") != "founder" or not s.get("recorded_date")):
        out.append("sample: the verdicts are not recorded as the founder's, with a date")
    return out


def sample_problems(d, arm, rep):
    """R50 limb (b) for the pilot: the founder's approval of the train-only sample, pinned to the train sha256 and to v20's valid sha256."""
    sp = sample_path(arm)
    if not os.path.exists(sp):
        return ["sample: no founder sample drawn (python scripts/qwen17/pilot_gate.py draw --data ...)"]
    s = json.load(io.open(sp, encoding="utf-8"))
    picks = s.get("picks") or []
    rep["sample_rows"] = len(picks)
    train_sha, valid_sha, v20_valid = BP.sha_file(os.path.join(d, "train.jsonl")), BP.sha_file(os.path.join(d, "valid.jsonl")), BP.sha_file(os.path.join(BP.V20, "valid.jsonl"))
    if s.get("train_sha256") != train_sha:
        return ["sample: drawn from a different train file (a rebuild voids it: draw again)"]
    if s.get("valid_sha256") != v20_valid or valid_sha != v20_valid:
        return ["sample: the pinned valid sha256 is not v20's valid file (the pilot's valid must be v20's, byte for byte)"]
    if s.get("mode") == FROZEN_MODE:
        return frozen_sample_problems(d, arm, s, rep)
    out = []
    if [p.get("id") for p in picks] != [i for i, _ in draw_train(train_rows_of(d), arm, train_sha, s.get("n", N_SAMPLE))] or len(picks) != N_SAMPLE:
        out.append("sample: the ids are not the reproducible train-only draw for this train file's hash")
    verdicts = [p.get("verdict") for p in picks]
    pending = sum(1 for v in verdicts if v is None)
    rejected = [p["id"] for p in picks if p.get("verdict") not in (None, "approve")]
    if pending:
        out.append("sample: %d of %d verdicts still awaiting the founder" % (pending, len(picks)))
    if rejected:
        out.append("sample: rejected by the founder: " + ", ".join(rejected))
    if not pending and not rejected and (s.get("recorded_by") != "founder" or not s.get("recorded_date")):
        out.append("sample: the verdicts are not recorded as the founder's, with a date")
    return out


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
    problems += [p for p in rep["problems"] if not p.startswith("sample:")]       # the R50 sample limb is replaced by the train-only sample below
    problems += sample_problems(d, arm, rep)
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
        elif cmd is None and a in ("audit", "draw", "record", "record-frozen"):
            cmd, i = a, i + 1
        elif cmd in ("record", "record-frozen") and not a.startswith("-"):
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
    train_sha, v20_valid = BP.sha_file(os.path.join(d, "train.jsonl")), BP.sha_file(os.path.join(BP.V20, "valid.jsonl"))
    picks = draw_train(train_rows_of(d), arm, train_sha)
    by_id = {r["id"]: r for r in rows}
    seed = int(train_sha[:8], 16)
    strata = "pilot_kind (P1 / P2 / P3 / P4)" if arm == "A" else "topic"
    rec = {"scope": "this arm's TRAIN file only (the new rows); valid is v20's byte for byte, approved in the v20 round", "train_sha256": train_sha, "valid_sha256": v20_valid, "dataset_sha256": sha, "seed": seed, "n": N_SAMPLE,
           "strata": "pilot_kind" if arm == "A" else "topic", "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks], "recorded_by": None, "recorded_date": None}
    with io.open(sample_path(arm), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    lines = FS.render_md(by_id, picks, sha, seed).split("\n")
    lines[0] = "# PILOT arm %s founder sample: 30 rows drawn from the arm's TRAIN file only (v21 pilot, redrawn 2026-12-27)" % arm
    lines[2] = ("Train file sha256 `%s`; valid file = v20's, sha256 `%s` (byte for byte, already approved). Seed %d (first 8 hex digits of the train sha256). Strata: %s, proportional, at least one each. "
                "Reproducible: `python scripts/qwen17/pilot_gate.py draw --data datasets/qwen17_pilot_v21p_%s`." % (train_sha, v20_valid, seed, strata, arm))
    with io.open(sample_md(arm), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("drew %d rows, seed %d, strata %s: %s" % (len(picks), seed, collections.Counter(f for _, f in picks), sample_md(arm)))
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


def cmd_record_frozen(d, original_path, rejects_path):
    """ONLY on the founder's reply: converts the sample of the earlier draw (ORIGINAL_PATH: a copy of docs/founder_sample_pilot_<arm>.json as drawn, 30 picks) into the frozen-draw record against THIS rebuilt train file.
    REJECTS_PATH is {"<row id>": "<reason>"} for the rows the advisor rejected; every other pick is recorded approve. Refuses a reject that is not in the original 30, and a train file in which a rejected row survives
    or an approved pick is missing (the sample would then not describe this dataset)."""
    import datetime
    arm = arm_of(d)
    orig = json.load(io.open(original_path, encoding="utf-8"))
    rejects = json.load(io.open(rejects_path, encoding="utf-8"))
    oids = [p["id"] for p in orig["picks"]]
    if len(oids) != N_SAMPLE or not set(rejects) <= set(oids) or not rejects:
        print("REFUSED: the original draw must hold 30 ids and the rejects must be a non-empty subset of them.")
        return 1
    train_sha, v20_valid = BP.sha_file(os.path.join(d, "train.jsonl")), BP.sha_file(os.path.join(BP.V20, "valid.jsonl"))
    rec = {"scope": "this arm's TRAIN file only (the new rows); valid is v20's byte for byte, approved in the v20 round", "mode": FROZEN_MODE, "train_sha256": train_sha, "valid_sha256": v20_valid, "dataset_sha256": AD.dataset_sha256(d),
           "n": N_SAMPLE - len(rejects), "strata": orig.get("strata"),
           "original_draw": {"train_sha256": orig["train_sha256"], "seed": orig["seed"], "ids": oids, "strata": orig.get("strata"), "drawn_from": "the arm's train file at the original train_sha256 (git 48fbdf0), reproducible with draw_train"},
           "rejected": [{"id": i, "verdict": "reject: " + rejects[i], "reason": rejects[i]} for i in oids if i in rejects],
           "picks": [{"id": p["id"], "family": p["family"], "verdict": "approve"} for p in orig["picks"] if p["id"] not in rejects],
           "recorded_by": "founder", "recorded_date": datetime.date.today().isoformat()}
    probs = frozen_sample_problems(d, arm, rec, {})
    if probs:
        print("REFUSED: " + "; ".join(probs))
        return 1
    with io.open(sample_path(arm), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print("recorded the frozen draw: %d approvals, %d rejected (%s)" % (len(rec["picks"]), len(rec["rejected"]), ", ".join(r["id"] for r in rec["rejected"])))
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
        if cmd == "record-frozen":
            return cmd_record_frozen(d, extra[0], extra[1])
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
