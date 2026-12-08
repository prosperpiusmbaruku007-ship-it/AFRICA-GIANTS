# -*- coding: utf-8 -*-
"""Builds the private Kaggle data bundle for qwen17_kaggle/train_qwen17.ipynb: train.jsonl, valid.jsonl and training_receipt.json. REFUSES unless the R50 training gate is CLEARED
(audit clean over all rows + the founder's 30-row sample approved, both pinned to this dataset's bytes) and the FUTA deletion check passes on the files it copies (R49).
    python scripts/qwen17/make_kaggle_bundle.py --smoke [outdir]   (200-row SMOKE bundle, no R50 gate; the notebook accepts it in MODE smoke only; default scratch/kaggle_bundle_smoke)
    python scripts/qwen17/make_kaggle_bundle.py [outdir]     (default: scratch/kaggle_bundle; upload that folder as a PRIVATE Kaggle dataset named qwen17-*)
Only the two dataset files and the receipt are written; no eval file is ever copied."""
import hashlib
import io
import json
import os
import random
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


def build_smoke(outdir=None, dataset_dir=None, n_train=200, n_valid=20, seed=17):
    """SMOKE BUNDLE (founder, 2026-12-08): about 200 rows sampled (seeded) from the current dataset, so the Kaggle notebook can measure speed, VRAM, save + RESUME and project the full run BEFORE the R50 gate clears.
    The receipt says SMOKE_ONLY_NOT_CLEARED: the notebook accepts it in MODE smoke ONLY (smoke never uploads), and a full run refuses it. The FUTA deletion check still runs on the files (R49). No eval file is copied.
    The smoke bytes are NOT the gated dataset and prove nothing about its content; they carry `full_train_rows` so the projection uses the real size."""
    src = dataset_dir or AD.OUTDIR
    out = outdir or os.path.join(REPO, "scratch", "kaggle_bundle_smoke")
    os.makedirs(out, exist_ok=True)
    rng = random.Random(seed)
    counts = {}
    for fn, n in zip(AD.FILES, (n_train, n_valid)):
        with io.open(os.path.join(src, fn), encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        counts["full_" + fn] = len(lines)
        rng.shuffle(lines)
        with io.open(os.path.join(out, fn), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(ln if ln.endswith("\n") else ln + "\n" for ln in lines[:n])
    futa_deletion.assert_files_clean([os.path.join(out, fn) for fn in AD.FILES])
    h = hashlib.sha256()
    for fn in AD.FILES:
        with open(os.path.join(out, fn), "rb") as f:
            h.update(f.read())
    kept = {fn: sum(1 for ln in io.open(os.path.join(out, fn), encoding="utf-8") if ln.strip()) for fn in AD.FILES}
    receipt = {"dataset_sha256": h.hexdigest(), "training_gate": "SMOKE_ONLY_NOT_CLEARED", "audit_failures": None, "sample_rows": None, "train_rows": kept["train.jsonl"], "valid_rows": kept["valid.jsonl"],
               "full_train_rows": counts["full_train.jsonl"], "full_valid_rows": counts["full_valid.jsonl"], "source_dataset_sha256": AD.dataset_sha256(src), "sealed_eval_files_in_bundle": [],
               "files": sorted(os.listdir(out)) + ["training_receipt.json"]}
    with io.open(os.path.join(out, "training_receipt.json"), "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=1)
    return receipt


if __name__ == "__main__":
    if "--smoke" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--smoke"]
        r = build_smoke(args[0] if args else None)
        print("SMOKE bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid (full dataset", r["full_train_rows"], "train) | gate", r["training_gate"], "| sha256", r["dataset_sha256"][:12])
    else:
        r = build(sys.argv[1] if len(sys.argv) > 1 else None)
        print("bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"][:12])
