# -*- coding: utf-8 -*-
"""THE TRAINING GATE, R50 AS CHANGED BY THE FOUNDER ON 2026-12-08 (docs/decisions/2026-12-08_r50_sample_gate.md). TRAINING REFUSES UNLESS BOTH LIMBS HOLD:

    python scripts/qwen17/training_gate.py                              # exit 0 = cleared, exit 1 = REFUSED (names what is missing), exit 2 = could not evaluate
    python scripts/qwen17/training_gate.py --data datasets/qwen17_v20   # the same two limbs over another dataset directory (default: datasets/qwen17, unchanged)

  (a) THE ADVISOR'S AUTOMATED AUDIT PASSES OVER ALL ROWS OF THIS DATASET: datasets/qwen17/audit_report.json exists, its `dataset_sha256` equals the sha256 of the CURRENT train+valid bytes, and its
      `failures` is 0. (An audit of an older dataset cannot clear a newer one; the audit runs in every build: scripts/qwen17/audit_dataset.py.)
  (b) THE FOUNDER APPROVED A RANDOM 30-ROW SAMPLE DRAWN AFTER THE FINAL REBUILD: docs/founder_sample_30.json records the seed, the 30 row ids and the founder's verdict per row, and
        - its `dataset_sha256` equals the current dataset's (a rebuild voids the sample),
        - its ids are EXACTLY the draw recomputed here from that hash (`founder_sample.draw`): a hand-picked or stale list is refused,
        - every verdict is "approve", recorded by "founder" with a date (a pending verdict, a reject, or anyone else's record is refused).

  v21 AND v22 (founder, 2026-12-30, as ruled for the pilot on 2026-12-27): datasets/qwen17_v21 takes its 30 rows from TRAIN.JSONL ALONE, because its valid.jsonl is v20's file byte for byte and was read in the v20
  round. The seed is fixed by rule before any row is seen (the first 8 hex digits of train.jsonl's sha256); the record (docs/founder_sample_v21_30.json) names the train sha256 and v20's valid sha256, and this gate
  recomputes both and the draw. Which datasets may do this is the table TRAIN_ONLY below, never the record's own word.

This REPLACES the 2026-12-06 rule (no row flagged `awaiting_founder`, every awaiting bank read in full, 4,623 reads). The `awaiting_founder` flag is still written by the build as information; the gate no longer
reads it. "Cannot evaluate" is exit 2, never a pass (R26). Run it from the training pre-flight (.claude/skills/training-preflight)."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit_dataset as AD  # noqa: E402
import founder_sample as FS  # noqa: E402

REPO = AD.REPO
V20_VALID_SHA256 = "178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf"
TRAIN_ONLY = {n: {"sample": os.path.join(REPO, "docs", "founder_sample_%s_30.json" % n[-3:]), "valid_sha256": V20_VALID_SHA256} for n in ("qwen17_v21", "qwen17_v22")}      # v22 carries the same v20 valid.jsonl, byte for byte


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def draw_problems(d, s, sha, only):
    """does the record belong to THIS dataset, and are its ids the draw recomputed here? `only` is the dataset's TRAIN_ONLY entry, or None for the ordinary rule (train and valid together)."""
    ids, n = [p.get("id") for p in s.get("picks") or []], s.get("n", FS.N)
    if only is None:
        if s.get("dataset_sha256") != sha:
            return ["sample: drawn from a different dataset (a rebuild voids it: draw again)"]
        seed_sha, rows = sha, AD.load_rows(d)
    else:
        seed_sha = file_sha256(os.path.join(d, "train.jsonl"))
        if s.get("train_sha256") != seed_sha:
            return ["sample: drawn from a different train file (a rebuild voids it: draw again)"]
        if not (s.get("valid_sha256") == only["valid_sha256"] == file_sha256(os.path.join(d, "valid.jsonl"))):
            return ["sample: a train-only draw needs v20's valid file, byte for byte"]
        if s.get("seed") != FS.seed_of(seed_sha):
            return ["sample: the seed is not the one the rule fixes for this train file"]
        rows = [r for r in AD.load_rows(d) if r["_file"] == "train.jsonl"]
    want = [i for i, _ in FS.draw(rows, seed_sha, n)]
    return ["sample: the ids are not the reproducible draw for this dataset's hash"] if ids != want or len(want) != FS.N else []


def check(dataset_dir=None, sample_path=None):
    """-> (ok, report). Raises FileNotFoundError when a dataset file is missing (the caller turns that into exit 2)."""
    d = dataset_dir or AD.OUTDIR
    only = TRAIN_ONLY.get(os.path.basename(os.path.normpath(d)))
    sample_path = sample_path or (only["sample"] if only else FS.JSON_PATH)
    sha = AD.dataset_sha256(d)
    problems = []
    rep = {"dataset_sha256": sha}
    # (a) the audit
    ap = os.path.join(d, "audit_report.json")
    if not os.path.exists(ap):
        problems.append("audit: no audit_report.json (run scripts/qwen17/audit_dataset.py)")
    else:
        a = json.load(io.open(ap, encoding="utf-8"))
        rep["audit_failures"] = a.get("failures")
        if a.get("dataset_sha256") != sha:
            problems.append("audit: the report is for a different dataset (rebuild or re-run the audit)")
        elif a.get("failures") != 0:
            problems.append(f"audit: {a.get('failures')} failure(s)")
    # (b) the founder's sample
    if not os.path.exists(sample_path):
        problems.append("sample: no founder sample drawn (python scripts/qwen17/founder_sample.py draw)")
    else:
        s = json.load(io.open(sample_path, encoding="utf-8"))
        picks = s.get("picks") or []
        rep["sample_rows"] = len(picks)
        mine = draw_problems(d, s, sha, only)
        problems += mine
        if not any("different" in p for p in mine):
            verdicts = [p.get("verdict") for p in picks]
            pending = sum(1 for v in verdicts if v is None)
            rejected = [p["id"] for p in picks if p.get("verdict") not in (None, "approve")]
            if pending:
                problems.append(f"sample: {pending} of {len(picks)} verdicts still awaiting the founder")
            if rejected:
                problems.append("sample: rejected by the founder: " + ", ".join(rejected))
            if not pending and not rejected and (s.get("recorded_by") != "founder" or not s.get("recorded_date")):
                problems.append("sample: the verdicts are not recorded as the founder's, with a date")
    rep["problems"] = problems
    return (not problems), rep


def parse_data_arg(argv):
    """`--data DIR` (or `--data=DIR`) -> an absolute dataset directory, else None (the default dataset). A repo-relative DIR is resolved against the repo root, not the cwd.
    Anything else on the command line is refused: a typo'd flag must not silently gate the DEFAULT dataset instead of the one the caller meant."""
    d, i = None, 0
    while i < len(argv):
        a = argv[i]
        if a == "--data" and i + 1 < len(argv):
            d, i = argv[i + 1], i + 2
        elif a.startswith("--data="):
            d, i = a.split("=", 1)[1], i + 1
        else:
            raise ValueError("unknown argument %r (usage: training_gate.py [--data DIR])" % a)
    if d is None:
        return None
    return d if os.path.isabs(d) else os.path.normpath(os.path.join(REPO, d))


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    try:
        ok, rep = check(parse_data_arg(argv))
    except Exception as e:                                           # noqa: BLE001
        print(f"TRAINING GATE: COULD NOT EVALUATE ({type(e).__name__}: {e}). This is NOT a pass.")
        return 2
    if ok:
        print(f"TRAINING GATE: CLEARED (audit clean over this dataset, founder sample of {rep['sample_rows']} approved; sha256 {rep['dataset_sha256'][:12]}).")
        return 0
    print("TRAINING GATE: REFUSED.")
    for p in rep["problems"]:
        print("  - " + p)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
