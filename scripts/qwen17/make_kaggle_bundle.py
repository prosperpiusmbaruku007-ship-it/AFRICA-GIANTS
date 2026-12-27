# -*- coding: utf-8 -*-
"""Builds the private Kaggle data bundle for qwen17_kaggle/train_qwen17.ipynb: train.jsonl, valid.jsonl and training_receipt.json. REFUSES unless the R50 training gate is CLEARED
(audit clean over all rows + the founder's 30-row sample approved, both pinned to this dataset's bytes) and the FUTA deletion check passes on the files it copies (R49).
    python scripts/qwen17/make_kaggle_bundle.py --smoke [outdir]   (200-row SMOKE bundle, no R50 gate; the notebook accepts it in MODE smoke only; default scratch/kaggle_bundle_smoke)
    python scripts/qwen17/make_kaggle_bundle.py [outdir]     (default: scratch/kaggle_bundle; upload that folder as a PRIVATE Kaggle dataset named qwen17-*)
    python scripts/qwen17/make_kaggle_bundle.py --v18 [outdir]  (the v18 top-up: datasets/qwen17_v18 + docs/founder_sample_30_v18.json; default scratch/kaggle_bundle_v18; upload as the PRIVATE Kaggle dataset named qwen17-v18-full)
    python scripts/qwen17/make_kaggle_bundle.py --v19 [outdir]  (the v19 top-up: datasets/qwen17_v19 + docs/founder_sample_30_v19.json; default scratch/kaggle_bundle_v19; upload as the PRIVATE Kaggle dataset named qwen17-v19-full)
    python scripts/qwen17/make_kaggle_bundle.py --v20 [outdir]  (the v20 top-up: datasets/qwen17_v20 + docs/founder_sample_30.json; default scratch/kaggle_bundle_v20; upload as the PRIVATE Kaggle dataset named qwen17-v20-full)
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


def build(outdir=None, dataset_dir=None, sample_path=None, checker=None):
    src = dataset_dir or AD.OUTDIR
    ok, rep = checker(src) if checker else TG.check(src, sample_path)      # the pilot passes its own gate (pilot_gate.check); every other caller keeps the R50 gate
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


def qwen_token_len():
    """row -> its token count exactly as the training worker renders it (Qwen3 chat template, thinking off, reply + <|im_end|>). Needs the tokenizer (cached locally)."""
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-14B")

    def f(row):
        prompt = tok.apply_chat_template(row["messages"][:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        return len(tok(prompt + row["messages"][-1]["content"] + "<|im_end|>\n", add_special_tokens=False)["input_ids"])
    return f


def build_smoke(outdir=None, dataset_dir=None, n_train=192, n_valid=20, seed=17, longest_train=20, longest_valid=5, max_seq=2560, token_len=None):
    """SMOKE BUNDLE (founder, 2026-12-08): 192 train rows = the 20 LONGEST rows of the full dataset that survive MAX_SEQ plus random ones (192 = 12 optimizer steps = exactly one epoch, so the worst-case rows are all
    trained on and the phase-A VRAM peak is the real peak), and 20 valid rows (the 5 longest + random). The receipt says SMOKE_ONLY_NOT_CLEARED: the notebook accepts it in MODE smoke ONLY (smoke never uploads),
    and a full run refuses it. It also carries the FULL dataset's real token total and average (for the projection), the token counts of the longest rows, and how many full-dataset train rows exceed MAX_SEQ (the
    rows the full run would DROP). The FUTA deletion check still runs on the files (R49). No eval file is read. The smoke bytes are NOT the gated dataset and prove nothing about its content."""
    token_len = token_len or qwen_token_len()
    src = dataset_dir or AD.OUTDIR
    out = outdir or os.path.join(REPO, "scratch", "kaggle_bundle_smoke")
    os.makedirs(out, exist_ok=True)
    rng = random.Random(seed)
    counts, extra = {}, {}
    for fn, n, k in zip(AD.FILES, (n_train, n_valid), (longest_train, longest_valid)):
        with io.open(os.path.join(src, fn), encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        counts["full_" + fn] = len(lines)
        lens = [token_len(json.loads(ln)) for ln in lines]
        ok = [i for i, n_tok in enumerate(lens) if n_tok <= max_seq]
        top = sorted(ok, key=lambda i: -lens[i])[:k]
        rest = [i for i in ok if i not in set(top)]
        rng.shuffle(rest)
        chosen = top + rest[:max(0, n - len(top))]
        rng.shuffle(chosen)
        extra[fn] = {"tokens_total": sum(lens[i] for i in ok), "rows_over_max_seq": len(lens) - len(ok), "longest": [lens[i] for i in top], "rows_ok": len(ok)}
        with io.open(os.path.join(out, fn), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(lines[i] if lines[i].endswith("\n") else lines[i] + "\n" for i in chosen)
    futa_deletion.assert_files_clean([os.path.join(out, fn) for fn in AD.FILES])
    h = hashlib.sha256()
    for fn in AD.FILES:
        with open(os.path.join(out, fn), "rb") as f:
            h.update(f.read())
    kept = {fn: sum(1 for ln in io.open(os.path.join(out, fn), encoding="utf-8") if ln.strip()) for fn in AD.FILES}
    tr = extra["train.jsonl"]
    receipt = {"dataset_sha256": h.hexdigest(), "training_gate": "SMOKE_ONLY_NOT_CLEARED", "audit_failures": None, "sample_rows": None, "train_rows": kept["train.jsonl"], "valid_rows": kept["valid.jsonl"],
               "full_train_rows": counts["full_train.jsonl"], "full_valid_rows": counts["full_valid.jsonl"], "source_dataset_sha256": AD.dataset_sha256(src), "sealed_eval_files_in_bundle": [],
               "max_seq": max_seq, "full_train_tokens": tr["tokens_total"], "full_train_avg_tokens": round(tr["tokens_total"] / max(1, tr["rows_ok"]), 1), "full_rows_over_max_seq": tr["rows_over_max_seq"],
               "longest_rows_tokens": tr["longest"], "longest_valid_rows_tokens": extra["valid.jsonl"]["longest"],
               "files": sorted(os.listdir(out)) + ["training_receipt.json"]}
    with io.open(os.path.join(out, "training_receipt.json"), "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=1)
    return receipt


if __name__ == "__main__":
    if "--smoke" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--smoke"]
        r = build_smoke(args[0] if args else None)
        print("SMOKE bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid (full dataset", r["full_train_rows"], "train) | gate", r["training_gate"], "| sha256", r["dataset_sha256"][:12])
    elif "--v18" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--v18"]
        r = build(args[0] if args else os.path.join(REPO, "scratch", "kaggle_bundle_v18"), os.path.join(REPO, "datasets", "qwen17_v18"), os.path.join(REPO, "docs", "founder_sample_30_v18.json"))
        print("v18 bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"])
    elif "--v19" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--v19"]
        r = build(args[0] if args else os.path.join(REPO, "scratch", "kaggle_bundle_v19"), os.path.join(REPO, "datasets", "qwen17_v19"), os.path.join(REPO, "docs", "founder_sample_30_v19.json"))
        print("v19 bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"])
    elif "--v20" in sys.argv:
        args = [a for a in sys.argv[1:] if a != "--v20"]
        r = build(args[0] if args else os.path.join(REPO, "scratch", "kaggle_bundle_v20"), os.path.join(REPO, "datasets", "qwen17_v20"), os.path.join(REPO, "docs", "founder_sample_30.json"))
        print("v20 bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"])
    else:
        r = build(sys.argv[1] if len(sys.argv) > 1 else None)
        print("bundle written:", r["train_rows"], "train /", r["valid_rows"], "valid | sha256", r["dataset_sha256"][:12])
