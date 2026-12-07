# -*- coding: utf-8 -*-
"""Builds the private Kaggle data bundle for qwen17_kaggle/train_qwen17.ipynb: train.jsonl, valid.jsonl and training_receipt.json. REFUSES unless the R50 training gate is CLEARED
(audit clean over all rows + the founder's 30-row sample approved, both pinned to this dataset's bytes) and the FUTA deletion check passes on the files it copies (R49).
    python scripts/qwen17/make_kaggle_bundle.py [outdir]     (default: scratch/kaggle_bundle; upload that folder as a PRIVATE Kaggle dataset named qwen17-*)
Only the two dataset files and the receipt are written; no eval file is ever copied."""
import io
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
import audit_dataset as AD  # noqa: E402
import futa_deletion  # noqa: E402
import training_gate as TG  # noqa: E402


def build(outdir=None, dataset_dir=None, sample_path=None):
    src = dataset_dir or AD.OUTDIR
    ok, rep = TG.check(src, sample_path)
    if not ok:
        raise SystemExit("REFUSED: the R50 training gate is not cleared: " + "; ".join(rep["problems"]))
    out = outdir or os.path.join(REPO, "scratch", "kaggle_bundle")
    os.makedirs(out, exist_ok=True)
    for fn in AD.FILES:
        shutil.copyfile(os.path.join(src, fn), os.path.join(out, fn))
    futa_deletion.assert_files_clean([os.path.join(out, fn) for fn in AD.FILES])
    counts = {fn: sum(1 for ln in io.open(os.path.join(out, fn), encoding="utf-8") if ln.strip()) for fn in AD.FILES}
    receipt = {"dataset_sha256": rep["dataset_sha256"], "training_gate": "CLEARED", "audit_failures": rep.get("audit_failures"), "sample_rows": rep.get("sample_rows"),
               "train_rows": counts["train.jsonl"], "valid_rows": counts["valid.jsonl"], "sealed_eval_files_in_bundle": [],
               "files": sorted(os.listdir(out))}
    with io.open(os.path.join(out, "training_receipt.json"), "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=1)
    return receipt


if __name__ == "__main__":
    r = build(sys.argv[1] if len(sys.argv) > 1 else None)
    print("bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"][:12])
