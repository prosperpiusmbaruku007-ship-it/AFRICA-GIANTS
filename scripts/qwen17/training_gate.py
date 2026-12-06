# -*- coding: utf-8 -*-
"""THE TRAINING GATE (founder, 2026-12-06): TRAINING REFUSES while any row from a bank marked "awaiting founder" is in the dataset.

    python scripts/qwen17/training_gate.py            # exit 0 = cleared, exit 1 = REFUSED (names what is awaited), exit 2 = could not evaluate

The founder's reading of the phrase banks moved to the END of the dataset campaign (one pack, in priority order: every SF row, then the naturalness samples per register, then anything else flagged for the founder). Banks
with the advisor's approval enter the BUILD now, their rows carrying `awaiting_founder: true`; this gate is the hard stop BEFORE TRAINING, not before building. Two limbs, both must hold:
  1. no row of datasets/qwen17/{train,valid}.jsonl carries `awaiting_founder: true`   (a row built before the founder's read must be REBUILT after it: a stale flag is refused, never ignored);
  2. no bank that currently enters the build is awaiting a training review in approvals.json (so a dataset built without the flag cannot slip through).
"Cannot evaluate" is exit 2, never a pass (R26: cannot evaluate is not passed). Run it from the training pre-flight (.claude/skills/training-preflight)."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import phrase_banks as PB  # noqa: E402

REPO = PB.REPO


def check(dataset_dir=None, files=("train.jsonl", "valid.jsonl")):
    """-> (ok, report). Raises FileNotFoundError when a dataset file is missing (the caller turns that into exit 2)."""
    d = dataset_dir or os.path.join(REPO, "datasets", "qwen17")
    flagged, total, by_bank = 0, 0, {}
    for fn in files:
        p = os.path.join(d, fn)
        if not os.path.exists(p):
            raise FileNotFoundError(p)
        with io.open(p, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                total += 1
                r = json.loads(line)
                if r.get("awaiting_founder"):
                    flagged += 1
                    by_bank[r.get("bank_file", "?")] = by_bank.get(r.get("bank_file", "?"), 0) + 1
    awaiting_banks = [(f, aw) for f, data, aw in PB.approved_banks() + PB.approved_answer_banks() if aw]
    ok = flagged == 0 and not awaiting_banks
    return ok, {"rows_checked": total, "rows_awaiting_founder": flagged, "rows_by_bank": by_bank, "banks_awaiting": awaiting_banks}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    try:
        ok, rep = check()
    except Exception as e:                                           # noqa: BLE001
        print(f"TRAINING GATE: COULD NOT EVALUATE ({type(e).__name__}: {e}). This is NOT a pass.")
        return 2
    if ok:
        print(f"TRAINING GATE: CLEARED ({rep['rows_checked']} rows, none awaiting the founder).")
        return 0
    print(f"TRAINING GATE: REFUSED. {rep['rows_awaiting_founder']} row(s) await the founder's recorded read: {rep['rows_by_bank']}")
    for f, aw in rep["banks_awaiting"]:
        print(f"  bank {f} is awaiting: {', '.join(aw)}")
    print("Record the founder's read (docs/qwen17_phrase_banks/approvals.json, pinned to the bank's sha256), then REBUILD the dataset so the rows are no longer flagged.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
