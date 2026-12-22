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

This REPLACES the 2026-12-06 rule (no row flagged `awaiting_founder`, every awaiting bank read in full, 4,623 reads). The `awaiting_founder` flag is still written by the build as information; the gate no longer
reads it. "Cannot evaluate" is exit 2, never a pass (R26). Run it from the training pre-flight (.claude/skills/training-preflight)."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit_dataset as AD  # noqa: E402
import founder_sample as FS  # noqa: E402

REPO = AD.REPO


def check(dataset_dir=None, sample_path=None):
    """-> (ok, report). Raises FileNotFoundError when a dataset file is missing (the caller turns that into exit 2)."""
    d = dataset_dir or AD.OUTDIR
    sample_path = sample_path or FS.JSON_PATH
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
        if s.get("dataset_sha256") != sha:
            problems.append("sample: drawn from a different dataset (a rebuild voids it: draw again)")
        else:
            rows = AD.load_rows(d)
            want = [i for i, _ in FS.draw(rows, sha, s.get("n", FS.N))]
            if [p.get("id") for p in picks] != want or len(want) != FS.N:
                problems.append("sample: the ids are not the reproducible draw for this dataset's hash")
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
