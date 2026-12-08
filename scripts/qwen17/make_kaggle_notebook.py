# -*- coding: utf-8 -*-
"""Generates qwen17_kaggle/train_qwen17.ipynb (item 12, founder 2026-12-08). The notebook is the ONLY thing that trains Qwen3-14B; the cells below are its source of truth, so the notebook is re-generated, never hand-edited:

    python scripts/qwen17/make_kaggle_notebook.py

Rules it implements (each pinned in tests/test_qwen17_notebook.py):
  * PLAIN PYTHON CELLS ONLY: no line starts with '!' or '%' (installs go through subprocess).
  * QLoRA on Qwen/Qwen3-14B (NF4, fp16 compute: a T4 has no bf16), ONE writable repo: prospAprospA007/africa-giants-adapter-v17.
  * CHECKPOINT every SAVE_EVERY optimizer steps and RESUME across Kaggle sessions (12 h limit, weekly GPU quota): local dir, then a previous notebook version attached as input, then the v17 repo's checkpoints/latest.
  * SMOKE mode (about 200 rows): measures steps/sec and VRAM, exercises save + RESUME, projects full-run hours and the number of sessions, reports whether DPO would fit (DPO itself runs only with a pairs file AND memory headroom).
  * Sealed evals are never in training: the notebook reads ONLY train.jsonl / valid.jsonl from the data bundle and refuses a bundle whose receipt does not match the bytes (the receipt is written by scripts/qwen17/make_kaggle_bundle.py, which refuses unless the R50 training gate is CLEARED).
This file never runs on the GPU box; it only writes the notebook."""
import io
import json
import os

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "qwen17_kaggle", "train_qwen17.ipynb")

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md(r'''
# CHIKE qwen17: QLoRA on Qwen3-14B (Kaggle)

Plain-Python notebook. **Step 1: set `MODE = "smoke"` and run all cells** (about 200 rows: measures speed and memory, proves save + resume, projects the full run, never uploads). Read the printed `SMOKE REPORT`. **Step 2: set `MODE = "full"`** and run; if Kaggle stops the session (12 h limit or the weekly quota), attach this notebook's saved output (or rely on the v17 repo) and run again: it resumes from the newest checkpoint.

Inputs (Kaggle "Add data"): the private dataset built by `scripts/qwen17/make_kaggle_bundle.py` (train.jsonl, valid.jsonl, training_receipt.json). Kaggle secret `HF_TOKEN` (write access to the v17 repo only). Never attach any eval file.
''')

code(r'''
# CELL 1: configuration. Edit MODE only; everything else is the pinned design (docs/decisions/2026-12-05_qwen_retrain_step0_and_design.md).
import os
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")      # before torch is imported anywhere (less fragmentation)
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")                          # the DDP workers are forked: a threaded tokenizer in the parent can deadlock a child
import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

MODE = "smoke"                       # "smoke" or "full"
BASE_MODEL = "Qwen/Qwen3-14B"
ADAPTER_REPO = "prospAprospA007/africa-giants-adapter-v17"     # the ONLY repo this notebook may write to
DATA_HINT = "qwen17"                 # a /kaggle/input dataset directory whose path contains this
MAX_SEQ = 2560                       # rows longer than this are DROPPED and counted, never truncated (a cut answer teaches a cut answer)
LORA_R, LORA_ALPHA, LORA_DROPOUT = 64, 128, 0.05
LEARNING_RATE = 1e-4
EPOCHS = 2
GLOBAL_BATCH_ROWS = 16               # rows per optimizer step whatever the GPU count (two DDP ranks accumulate 8 micro-batches each)
PARALLEL = "ddp"                     # "ddp": one full NF4 copy per T4, two processes (notebook_launcher). "split": the fallback, layers spread over both T4s in ONE process. "single": one GPU
PER_DEVICE_BATCH = 1
WARMUP_RATIO = 0.03
WEIGHT_DECAY = 0.01
SAVE_EVERY = 100                     # optimizer steps between checkpoints
EVAL_EVERY = 200
EVAL_ROWS = 150                      # a FIXED slice of valid.jsonl for in-training eval (a full valid pass costs about 20 min)
SMOKE_ROWS = 192                    # the smoke bundle: the 20 LONGEST rows that fit MAX_SEQ + random rows; 192 = 12 optimizer steps = exactly one epoch, so every row (the longest too) is trained on once
SMOKE_SAVE_EVERY = 4
SESSION_LIMIT_HOURS = 11.0           # Kaggle stops a session at 12 h; stop cleanly with a saved checkpoint before that
WEEKLY_QUOTA_HOURS = 30.0            # verify on your account (Settings > Accelerator quota)
CKPT_DIR = "/kaggle/working/ckpt"
PUSH_CHECKPOINTS = True              # full mode only: mirror the newest checkpoint to ADAPTER_REPO/checkpoints/latest
RUN_DPO = False                      # only used when DPO_PAIRS exists AND the smoke report says memory allows
DPO_PAIRS = "/kaggle/input/qwen17-dpo/dpo_pairs.jsonl"
SEED = 17

assert MODE in ("smoke", "full"), MODE
assert ADAPTER_REPO == "prospAprospA007/africa-giants-adapter-v17", "the notebook may write to the v17 adapter repo only"
SESSION_START = time.time()
print("MODE", MODE, "| base", BASE_MODEL, "| repo", ADAPTER_REPO)
''')

code(r'''
# CELL 2: packages and GPU. No shell escapes: pip runs through subprocess. Qwen3 needs transformers >= 4.51.
# THIS NOTEBOOK PROCESS NEVER IMPORTS torch / transformers / peft / bitsandbytes / accelerate and never touches CUDA (smoke #4 died because it did): the GPUs are probed with nvidia-smi, and all model work runs in a
# SEPARATE process launched in cell 5 (python -m torch.distributed.run for DDP).
def ensure_packages():
    import importlib.metadata as md
    from packaging.version import Version
    need = {"transformers": "4.51.0", "peft": "0.14.0", "bitsandbytes": "0.45.0", "accelerate": "1.0.0", "huggingface_hub": "0.25.0", "sentencepiece": "0.2.0"}
    missing = []
    for pkg, minv in need.items():
        try:
            have = md.version(pkg)
        except md.PackageNotFoundError:
            have = None
        if have is None or Version(have) < Version(minv):
            missing.append(pkg + ">=" + minv)
    if missing:
        print("installing:", missing)
        subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + missing, check=True)
        print("packages installed: the training runs in a fresh process in cell 5, so no restart is needed.")


def parse_gpu_probe(text):
    """nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv,noheader,nounits  ->  [(name, total_gb, compute_capability_major)]."""
    gpus = []
    for line in text.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            continue
        gpus.append((parts[0], float(parts[1]) / 1024.0, int(float(parts[2]))))
    return gpus


def use_bf16(cc_major):
    """Native bf16 needs compute capability >= 8. torch.cuda.is_bf16_supported() returns True on a T4 (emulated, slow), so it is NOT used."""
    return cc_major >= 8


ensure_packages()
GPUS = parse_gpu_probe(subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,compute_cap", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout)
assert GPUS, "no GPU: set the notebook accelerator to GPU T4 x2"
N_GPU = len(GPUS)
GPU_NAME = GPUS[0][0]
GPU_TOTAL_GB = min(g[1] for g in GPUS)
USE_BF16 = all(use_bf16(g[2]) for g in GPUS)
if PARALLEL == "ddp" and N_GPU < 2:
    print("PARALLEL = ddp needs 2 GPUs, found", N_GPU, ": running single")
    PARALLEL = "single"
N_PROC = N_GPU if PARALLEL == "ddp" else 1
print("GPU", GPU_NAME, "x", N_GPU, "| %.1f GB each" % GPU_TOTAL_GB, "| compute capability", [g[2] for g in GPUS], "| bf16:", USE_BF16, "| PARALLEL", PARALLEL, "| processes", N_PROC)
''')

code(r'''
# CELL 3: the data bundle and its receipt. The notebook reads ONLY train.jsonl and valid.jsonl, and only if the receipt (written by make_kaggle_bundle.py after the R50 training gate cleared)
# matches their bytes. No eval file is ever opened here: sealed evals cannot reach training through this notebook.
def find_data_dir():
    hits = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/training_receipt.json", recursive=True) if DATA_HINT in p.lower()]
    assert hits, "no training_receipt.json under /kaggle/input/*" + DATA_HINT + "*: add the bundle dataset"
    return sorted(hits)[0]


DATA_DIR = find_data_dir()
RECEIPT = json.load(open(os.path.join(DATA_DIR, "training_receipt.json"), encoding="utf-8"))
h = hashlib.sha256()
for fn in ("train.jsonl", "valid.jsonl"):
    with open(os.path.join(DATA_DIR, fn), "rb") as f:
        h.update(f.read())
assert h.hexdigest() == RECEIPT["dataset_sha256"], "the bundle's bytes do not match its receipt: rebuild the bundle"
SMOKE_BUNDLE = RECEIPT.get("training_gate") == "SMOKE_ONLY_NOT_CLEARED"      # a 200-row speed/memory/resume bundle (make_kaggle_bundle.py --smoke): NOT the R50-gated dataset
if SMOKE_BUNDLE:
    assert MODE == "smoke", "this bundle is a SMOKE bundle (the R50 training gate is not cleared for it): MODE must be smoke; a full run needs the gated bundle"
    assert RECEIPT.get("full_train_rows"), "a smoke receipt must carry full_train_rows (the projection needs it)"
else:
    assert RECEIPT.get("training_gate") == "CLEARED" and RECEIPT.get("audit_failures") == 0, RECEIPT
assert RECEIPT.get("sealed_eval_files_in_bundle") == [], "a sealed eval file is in the bundle"


def read_rows(name):
    rows = []
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


TRAIN_ROWS, VALID_ROWS = read_rows("train.jsonl"), read_rows("valid.jsonl")
assert len(TRAIN_ROWS) == RECEIPT["train_rows"] and len(VALID_ROWS) == RECEIPT["valid_rows"], "row counts differ from the receipt"
for r in TRAIN_ROWS[:50] + VALID_ROWS[:50]:
    assert r["messages"][-1]["role"] == "assistant" and "eval_set" not in r, "unexpected row shape"
print("bundle OK: sha256", RECEIPT["dataset_sha256"][:12], "| train", len(TRAIN_ROWS), "| valid", len(VALID_ROWS), "| gate", RECEIPT["training_gate"])
''')

code(r'''
# CELL 4: the worker and its configuration. The worker (scripts/qwen17/train_worker.py in the repo, embedded below with its sha256) is written to /kaggle/working/train_worker.py; every setting goes to a JSON file, so the
# worker has no constants of its own to drift from this notebook. The Kaggle secret is put in the LAUNCHED process's environment only (never on disk).
WORKER_SRC = __WORKER_SRC__
WORKER_SHA256 = "__WORKER_SHA256__"
assert hashlib.sha256(WORKER_SRC.encode("utf-8")).hexdigest() == WORKER_SHA256, "the embedded worker was edited: regenerate the notebook instead of editing it"
compile(WORKER_SRC, "train_worker.py", "exec")
WORKER_PATH, CONFIG_PATH, OUT_DIR = "/kaggle/working/train_worker.py", "/kaggle/working/worker_config.json", "/kaggle/working"


def hf_token():
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        return os.environ.get("HF_TOKEN")


def newest_checkpoint(root):
    cks = [p for p in glob.glob(os.path.join(root, "checkpoint-*")) if os.path.isdir(p) and os.path.exists(os.path.join(p, "trainer_state.json"))]
    return max(cks, key=lambda p: int(p.rsplit("-", 1)[1])) if cks else None


def find_resume():
    """Newest checkpoint among: this session's CKPT_DIR, a previous notebook version attached as input (<input>/**/ckpt/checkpoint-N), the v17 repo's checkpoints/latest. Found ONCE here and handed to the worker."""
    found = []
    local = newest_checkpoint(CKPT_DIR)
    if local:
        found.append(("local", local))
    for root in glob.glob("/kaggle/input/**/ckpt", recursive=True):
        c = newest_checkpoint(root)
        if c:
            found.append(("attached input", c))
    if MODE == "full":
        try:
            from huggingface_hub import snapshot_download
            d = snapshot_download(repo_id=ADAPTER_REPO, allow_patterns=["checkpoints/latest/*"], local_dir="/kaggle/working/hf_resume", token=hf_token())
            c = os.path.join(d, "checkpoints", "latest")
            if os.path.exists(os.path.join(c, "trainer_state.json")):
                found.append(("hub", c))
        except Exception as e:                       # first run: the folder does not exist yet
            print("no hub checkpoint:", type(e).__name__)
    if not found:
        return None
    step = lambda p: json.load(open(os.path.join(p, "trainer_state.json")))["global_step"]
    best = max(found, key=lambda x: step(x[1]))
    print("RESUME from", best[0], best[1], "at step", step(best[1]))
    return best[1]


def worker_config(phase=None, resume_path=None):
    return {"mode": MODE, "phase": phase, "parallel": PARALLEL, "n_gpu": N_GPU, "use_bf16": USE_BF16, "base_model": BASE_MODEL, "adapter_repo": ADAPTER_REPO, "data_dir": DATA_DIR, "out_dir": OUT_DIR, "ckpt_dir": CKPT_DIR,
            "max_seq": MAX_SEQ, "lora_r": LORA_R, "lora_alpha": LORA_ALPHA, "lora_dropout": LORA_DROPOUT, "lr": LEARNING_RATE, "epochs": EPOCHS, "global_batch_rows": GLOBAL_BATCH_ROWS,
            "per_device_batch": PER_DEVICE_BATCH, "warmup_ratio": WARMUP_RATIO, "weight_decay": WEIGHT_DECAY, "save_every": SAVE_EVERY, "eval_every": EVAL_EVERY, "eval_rows": EVAL_ROWS,
            "smoke_rows": SMOKE_ROWS, "smoke_save_every": SMOKE_SAVE_EVERY, "session_limit_hours": SESSION_LIMIT_HOURS, "session_start": SESSION_START, "push_checkpoints": PUSH_CHECKPOINTS,
            "seed": SEED, "resume_path": resume_path, "receipt_sha256": RECEIPT["dataset_sha256"]}


def worker_command():
    if PARALLEL == "ddp" and N_PROC > 1:
        return [sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node=%d" % N_PROC, WORKER_PATH, "--config", CONFIG_PATH]
    return [sys.executable, WORKER_PATH, "--config", CONFIG_PATH]


def launch(phase=None, resume_path=None):
    """Writes the worker and its config, runs it as a separate process (plain subprocess, no shell escapes) and STREAMS its log. A non-zero exit stops the notebook with the log tail.
    Every call is a FRESH process group: the smoke resume test is a second launch, so a process never holds two models (smoke #5 died of that)."""
    with open(WORKER_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(WORKER_SRC)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(worker_config(phase, resume_path), f, indent=1)
    env = dict(os.environ)
    env["NCCL_IB_DISABLE"] = "1"                     # no InfiniBand on Kaggle
    if MODE == "full":
        tok = hf_token()
        if tok:
            env["HF_TOKEN"] = tok
    cmd = worker_command()
    print("LAUNCH:", " ".join(cmd))
    tail = []
    with open(os.path.join(OUT_DIR, "worker.log"), "a", encoding="utf-8") as log:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, env=env, cwd=OUT_DIR)
        for line in proc.stdout:
            print(line, end="", flush=True)
            log.write(line)
            tail = (tail + [line])[-40:]
        rc = proc.wait()
    assert rc == 0, "the training worker exited with code %d; last lines:\n%s" % (rc, "".join(tail))
    return rc
''')

code(r'''
# CELL 5: run. SMOKE: about 200 rows (speed, per-GPU VRAM, a real save, a real RESUME in a FRESH model, the projection of the full run, whether DPO would fit); never uploads. FULL: resumes from the newest checkpoint
# (found here, once), stops cleanly before the session limit on every rank, rank 0 uploads the final adapter to the v17 repo only.
SMOKE_REPORT = {}
if MODE == "smoke":
    shutil.rmtree(CKPT_DIR, ignore_errors=True)
    for _p in glob.glob(os.path.join(OUT_DIR, "smoke_*rank*.json")) + [os.path.join(OUT_DIR, "worker.log")]:
        if os.path.exists(_p):
            os.remove(_p)
    launch(phase="train")                                                         # PHASE A: train, save, per-GPU peaks
    parts = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(OUT_DIR, "smoke_rank*.json")))]
    assert len(parts) == N_PROC, "expected %d rank reports, found %d: a worker died" % (N_PROC, len(parts))
    ck = newest_checkpoint(CKPT_DIR)
    assert ck, "phase A wrote no checkpoint"
    launch(phase="resume", resume_path=ck)                                        # PHASE B: a FRESH launch resumes from it, exactly like a new Kaggle session
    rparts = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(OUT_DIR, "smoke_resume_rank*.json")))]
    assert len(rparts) == N_PROC, "expected %d resume reports, found %d" % (N_PROC, len(rparts))
    peak_alloc, peak_res = {}, {}
    for p in parts:
        peak_alloc.update({"gpu" + k: v for k, v in p["peak_allocated_gb"].items()})
        peak_res.update({"gpu" + k: v for k, v in p["peak_reserved_gb"].items()})
    peak_max_gb, peak_sum_gb = max(peak_alloc.values()), sum(peak_alloc.values())
    print("PHASE A VRAM peak allocated per GPU (GB):", {k: round(v, 2) for k, v in sorted(peak_alloc.items())}, "| reserved:", {k: round(v, 2) for k, v in sorted(peak_res.items())})
    r0 = [p for p in parts if p["rank"] == 0][0]
    sec_per_step, losses, SMOKE_AVG_TOKENS = r0["sec_per_step"], r0["losses"], r0["avg_tokens"]
    tok_s = GLOBAL_BATCH_ROWS * SMOKE_AVG_TOKENS / sec_per_step                    # measured throughput on the rows actually trained (the smoke rows include the longest ones)
    n_full = int(RECEIPT["full_train_rows"]) if SMOKE_BUNDLE else r0["train_encoded"]       # a smoke bundle holds 192 rows; the projection uses the real dataset size from its receipt
    full_tokens = RECEIPT.get("full_train_tokens")                                  # the full dataset's real token total (make_kaggle_bundle.py --smoke counted it with the Qwen3 tokenizer)
    steps_1 = math.ceil(n_full / GLOBAL_BATCH_ROWS)
    hours_steps = steps_1 * EPOCHS * sec_per_step / 3600.0                          # step-based: assumes the smoke rows are as long as the full set's average
    hours_full = EPOCHS * full_tokens / tok_s / 3600.0 if full_tokens else hours_steps            # token-based: the measured tokens/s times the full dataset's real tokens
    hours_1 = hours_full / EPOCHS
    sessions = math.ceil(hours_full / (SESSION_LIMIT_HOURS - 0.5))
    weeks = math.ceil(hours_full / WEEKLY_QUOTA_HOURS)
    dpo_headroom_ok = (peak_max_gb * 1.6) < GPU_TOTAL_GB
    longest = RECEIPT.get("longest_rows_tokens") or []
    SMOKE_REPORT = {
        "gpu": GPU_NAME, "n_gpu": N_GPU, "parallel": PARALLEL, "processes": N_PROC, "bf16": USE_BF16, "vram_total_gb_each": round(GPU_TOTAL_GB, 1),
        "phase_a_vram_peak_gb_per_gpu": {k: round(v, 2) for k, v in sorted(peak_alloc.items())}, "phase_a_vram_reserved_gb_per_gpu": {k: round(v, 2) for k, v in sorted(peak_res.items())},
        "vram_peak_gb_max": round(peak_max_gb, 2), "vram_peak_gb_summed": round(peak_sum_gb, 2),
        "longest_smoke_rows_tokens": longest[:5], "smoke_longest_row_tokens": r0["max_tokens"], "full_rows_over_max_seq": RECEIPT.get("full_rows_over_max_seq"), "max_seq": MAX_SEQ,
        "sec_per_optimizer_step": round(sec_per_step, 1), "tokens_per_sec": round(tok_s), "smoke_avg_tokens_per_row": round(SMOKE_AVG_TOKENS), "full_avg_tokens_per_row": RECEIPT.get("full_train_avg_tokens"),
        "p95_tokens_per_row": r0["p95_tokens"], "loss_first": round(losses[0], 3) if losses else None, "loss_last": round(losses[-1], 3) if losses else None,
        "loss_finite": bool(losses) and all(math.isfinite(x) for x in losses), "checkpoint_saved_at_step": r0["saved_step"],
        "resume_ok": all(p["resumed_ok"] for p in rparts), "resumed_from_step": rparts[0]["resumed_from_step"], "resume_peak_gb_max": round(max(max(p["peak_allocated_gb"].values()) for p in rparts), 2),
        "full_run_rows": n_full, "full_run_tokens": full_tokens, "full_run_steps_per_epoch": steps_1, "hours_1_epoch": round(hours_1, 1), "full_run_hours": round(hours_full, 1),
        "full_run_hours_step_based": round(hours_steps, 1), "epochs": EPOCHS, "sessions_needed": sessions,
        "weekly_quota_hours": WEEKLY_QUOTA_HOURS, "weeks_of_quota_needed": weeks, "fits_one_week": hours_full <= WEEKLY_QUOTA_HOURS,
        "dpo_memory_allows": bool(dpo_headroom_ok), "dpo_pairs_file_exists": os.path.exists(DPO_PAIRS), "smoke_wall_seconds": round(r0["wall"])}
    PASS = SMOKE_REPORT["loss_finite"] and SMOKE_REPORT["resume_ok"] and peak_max_gb < GPU_TOTAL_GB * 0.95
    print("SMOKE REPORT")
    for k, v in SMOKE_REPORT.items():
        print("  %-34s %s" % (k, v))
    if not SMOKE_REPORT["fits_one_week"]:
        print("  NOTE: the full run (%.1f h, %d epoch(s)) exceeds the weekly quota (%.0f h): it needs about %d week(s) of quota; lower EPOCHS (1 epoch = %.1f h) or shorten the rows, then decide before starting." % (hours_full, EPOCHS, WEEKLY_QUOTA_HOURS, weeks, hours_1))
    if peak_max_gb >= GPU_TOTAL_GB * 0.95:
        print("  WARNING: the phase-A peak is within 5 percent of the GPU memory while training the LONGEST rows: lower MAX_SEQ (full_rows_over_max_seq counts the rows that would be dropped) or split the long rows BEFORE the full run.")
    if not SMOKE_REPORT["dpo_pairs_file_exists"]:
        print("  DPO: no preference-pairs file exists (none has been authored); memory allows it: %s. Not run." % dpo_headroom_ok)
    print("SMOKE", "PASS" if PASS else "FAIL")
    json.dump(SMOKE_REPORT, open(os.path.join(OUT_DIR, "smoke_report.json"), "w"), indent=1)
else:
    RESUME_PATH = find_resume()
    launch(phase="full", resume_path=RESUME_PATH)
    print("worker finished: see the lines above for 'UPLOADED' or 'NOT FINISHED' (run this notebook again to resume).")
''')

code(r'''
# CELL 6: DPO, gated. It runs only when ALL hold: RUN_DPO is True, a preference-pairs file exists (none has been authored yet), the smoke report said memory allows it, and the SFT run finished.
# No preference data exists today, so this cell prints the reason and does nothing.
def dpo_gate():
    reasons = []
    if not RUN_DPO:
        reasons.append("RUN_DPO is False")
    if not os.path.exists(DPO_PAIRS):
        reasons.append("no preference-pairs file at " + DPO_PAIRS)
    if MODE != "full":
        reasons.append("not in full mode")
    return reasons


_why = dpo_gate()
if _why:
    print("DPO not run:", "; ".join(_why))
else:
    print("DPO gate open, but the DPO trainer is deliberately not written until preference pairs exist and are approved; stopping here.")
''')


def build():
    worker = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "train_worker.py"), encoding="utf-8", newline="").read().replace(chr(13) + chr(10), chr(10))
    import hashlib
    cells = []
    for kind, src in CELLS:
        src = src.replace("__WORKER_SRC__", repr(worker)).replace("__WORKER_SHA256__", hashlib.sha256(worker.encode("utf-8")).hexdigest())
        lines = src.split("\n")
        body = [l + "\n" for l in lines[:-1]] + [lines[-1]]
        cell = {"cell_type": kind, "metadata": {}, "source": body}
        if kind == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        cells.append(cell)
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


if __name__ == "__main__":
    nb = build()
    print("wrote", OUT, "|", len(nb["cells"]), "cells")
