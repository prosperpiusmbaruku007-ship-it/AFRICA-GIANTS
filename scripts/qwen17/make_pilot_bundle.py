# -*- coding: utf-8 -*-
"""Builds the private Kaggle data bundle of a v21 PILOT arm: train.jsonl, valid.jsonl and training_receipt.json. REFUSES unless the PILOT GATE is cleared (pilot_gate.check: audit, the founder's 30-row sample of THIS arm,
provenance, DEV overlap, balance, FUTA) and the FUTA deletion check passes on the files it copies (R49).
    python scripts/qwen17/make_pilot_bundle.py --arm A [outdir]      # default scratch/kaggle_bundle_pilot_A; upload as the PRIVATE Kaggle dataset `qwen17-pilot-v21p-a`
    python scripts/qwen17/make_pilot_bundle.py --arm B [outdir]      # ... `qwen17-pilot-v21p-b`
Only the two dataset files and the receipt are written; no eval file is ever copied."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import make_kaggle_bundle as MK  # noqa: E402
import pilot_gate as PG  # noqa: E402


def build(arm, outdir=None):
    d = os.path.join(REPO, "datasets", "qwen17_pilot_v21p_" + arm)
    ok, rep = PG.check(d)
    if not ok:
        raise SystemExit("REFUSED: the pilot gate is not cleared: " + "; ".join(rep["problems"]))
    r = MK.build(outdir or os.path.join(REPO, "scratch", "kaggle_bundle_pilot_" + arm), d, PG.sample_path(arm), checker=PG.check)
    return r


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) < 2 or argv[0] != "--arm" or argv[1] not in ("A", "B"):
        print(__doc__)
        return 2
    r = build(argv[1], argv[2] if len(argv) > 2 else None)
    print("pilot bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
