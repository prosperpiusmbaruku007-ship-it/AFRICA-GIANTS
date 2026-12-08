# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/eval_qwen17.ipynb: the post-training eval (2026-12-09). Parent cells import no torch / transformers / vllm and never touch CUDA; each arm is a subprocess (one per GPU).
The notebook clones the repo (the harnesses, chike/, the index and the sealed sets are in it) and refuses to run unless the five eval files match the sha256 pins written here. Reads the sealed sets only; writes into /kaggle/working only.
    python scripts/qwen17/make_eval_notebook.py"""
import hashlib
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "qwen17_kaggle", "eval_qwen17.ipynb")
PINNED = ["scripts/qwen17/eval_worker.py", "scripts/qwen17/eval_local.py", "scripts/qwen17/eval_scoring.py", "scripts/qwen17/eval_suites.py", "scripts/qwen17/eval_gate400.py"]

C1 = r'''# CELL 1 - SETTINGS (change only what the run sheet says). Post-training eval of the v17 adapter. NOTHING here deploys anything.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"     # the PRIVATE adapter repo (final adapter at the root; a checkpoint is checkpoints/latest)
ADAPTER_SUBDIR   = ""                                               # "" = the final adapter; "checkpoints/latest" = the newest mirrored checkpoint (for a mid-run look)
LABEL            = "qwen17_final"                                   # the per-system label: each hold-out is scored ONCE per label (a second run refuses). A new label only for a new system.
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.10.1.1"                                       # chike-core/modal_core.py VLLM_VERSION; the image tag there is v0.33.0: confirm which is live from chike-core /health before trusting the parity gap
ARM_GPU0 = {"mode": "nf4",      "suites": ["valid_split", "holdout_v1", "holdout_v2", "oos"]}            # the TRAINING stack
ARM_GPU1 = {"mode": "awq_vllm", "suites": ["valid_split", "holdout_v1", "holdout_v2", "conversation_v2", "conversation_v1", "gate_routing_400", "oos", "gate400_answers"]}   # the PRODUCTION stack
PARITY_FALLBACK = "awq_hf"                                          # used for GPU1 ONLY if vLLM cannot be installed / started (the report says so)
VALID_LIMIT      = 0                                                # 0 = all 1,520 valid rows; a number = the first N (a dry run)
GATE_LIMIT       = 0                                                # 0 = all 400 questions
SESSION_LIMIT_HOURS = 8.0                                           # the arms stop starting new suites after this (the weekly quota is the limit)
'''

C2 = r'''# CELL 2 - ENVIRONMENT: GPUs (nvidia-smi, no CUDA in this process), the repo clone, the pinned eval files.
import hashlib, json, os, subprocess, sys, time
T0 = time.time()
WORK = "/kaggle/working"; os.makedirs(WORK, exist_ok=True)
smi = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip().splitlines()
print("GPUs:", smi); assert len(smi) >= 2, "this notebook needs T4 x2 (one arm per GPU)"
for pkg in ["peft", "bitsandbytes", "sentence-transformers", "huggingface_hub"]:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=False)
REPO_DIR = WORK + "/AFRICA-GIANTS"
if not os.path.isdir(REPO_DIR):
    subprocess.run(["git", "clone", "--depth", "1", GIT_URL, REPO_DIR], check=True)
HEAD = subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
print("repo HEAD", HEAD)
PINS = __PINS__
bad = []
for rel, want in PINS.items():
    got = hashlib.sha256(open(os.path.join(REPO_DIR, rel), "rb").read()).hexdigest()
    if got != want: bad.append((rel, got[:12], want[:12]))
assert not bad, ("the eval files in the clone differ from this notebook's pins (a stale or newer clone): %s" % bad)
print("eval files match the pins:", len(PINS))
'''

C3 = r'''# CELL 3 - THE ADAPTER AND THE BUNDLE. The token is read from the Kaggle secret HF_TOKEN, then AFRICA_GIANTS (the NAME found is printed, never the value).
import glob, shutil
from kaggle_secrets import UserSecretsClient
_us, TOKEN, FOUND = UserSecretsClient(), None, None
for name in ("HF_TOKEN", "AFRICA_GIANTS"):
    try:
        TOKEN, FOUND = _us.get_secret(name), name; break
    except Exception: pass
assert TOKEN, "no Kaggle secret named HF_TOKEN or AFRICA_GIANTS is attached to this notebook"
print("Hugging Face token found in the Kaggle secret named:", FOUND)
os.environ["HF_TOKEN"] = TOKEN
from huggingface_hub import snapshot_download
ADAPTER_DIR = snapshot_download(ADAPTER_REPO, token=TOKEN, local_dir=WORK + "/adapter", allow_patterns=(ADAPTER_SUBDIR + "/*" if ADAPTER_SUBDIR else "*"))
if ADAPTER_SUBDIR: ADAPTER_DIR = os.path.join(ADAPTER_DIR, ADAPTER_SUBDIR)
need = {"adapter_config.json", "adapter_model.safetensors"}
assert need <= set(os.listdir(ADAPTER_DIR)), ("the adapter folder lacks %s; it holds %s" % (need - set(os.listdir(ADAPTER_DIR)), sorted(os.listdir(ADAPTER_DIR))[:12]))
acfg = json.load(open(ADAPTER_DIR + "/adapter_config.json"))
print("adapter r =", acfg.get("r"), "alpha =", acfg.get("lora_alpha"), "base =", acfg.get("base_model_name_or_path"))
assert acfg.get("r") == 32 and acfg.get("lora_alpha") == 64, "this is not the approved rank 32 / alpha 64 adapter"
VALID = (glob.glob("/kaggle/input/*qwen17*/valid.jsonl") or [None])[0]
assert VALID, "attach the private dataset qwen17-full (valid.jsonl): it is read for the valid-split scoring only"
vh = hashlib.sha256(open(VALID, "rb").read()).hexdigest()
man = os.path.join(ADAPTER_DIR, "training_manifest.json")
rec = json.load(open(os.path.dirname(VALID) + "/training_receipt.json"))
assert rec["training_gate"] == "CLEARED", "the attached bundle is not the cleared one"
if os.path.exists(man):
    mh = json.load(open(man))["dataset_sha256"]
    assert mh == rec["dataset_sha256"], ("the adapter was trained on dataset %s but the attached bundle is %s: valid-split scores would be about different rows" % (mh[:12], rec["dataset_sha256"][:12]))
    print("dataset sha256 matches the training manifest:", mh[:12])
else:
    print("NO training_manifest.json in this folder (a mid-run checkpoint): the dataset match could not be checked; bundle sha256", rec["dataset_sha256"][:12])
print("valid rows:", sum(1 for _ in open(VALID, encoding="utf-8")))
'''

C4 = r'''# CELL 4 - PREFLIGHT AND THE PLAN. vLLM goes in its OWN venv (it replaces torch; the NF4 arm needs the Kaggle torch). Prints the GPU-hour projection before anything long starts.
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import eval_suites as SU
print("registry problems:", SU.check_registry())
for arm in (ARM_GPU0, ARM_GPU1):
    print("ARM", arm["mode"], "|", SU.MODES[arm["mode"]][:110]); print("   calls", SU.total_calls(arm["suites"]), "| suites", arm["suites"])
VENV = WORK + "/venv_vllm"; VPY = VENV + "/bin/python"; GPU1_MODE = ARM_GPU1["mode"]; PREFLIGHT = None
if GPU1_MODE == "awq_vllm":
    r = subprocess.run([sys.executable, "-m", "venv", VENV], capture_output=True, text=True)
    ok = r.returncode == 0
    if ok:
        p = subprocess.run([VPY, "-m", "pip", "install", "-q", "vllm==" + VLLM_VERSION, "peft", "sentence-transformers", "numpy"], capture_output=True, text=True)
        ok = p.returncode == 0; print("vllm install:", "ok" if ok else p.stderr[-400:])
    if ok:
        q = subprocess.run([VPY, REPO_DIR + "/scripts/qwen17/eval_worker.py", "preflight_vllm"], capture_output=True, text=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES="1"))
        PREFLIGHT = q.stdout.strip().splitlines()[-1] if q.stdout.strip() else q.stderr[-300:]
        print("vLLM preflight:", PREFLIGHT); ok = '"verdict": "OK' in (PREFLIGHT or "")
    if not ok:
        GPU1_MODE = PARITY_FALLBACK; print("!! vLLM unusable here -> GPU1 arm falls back to", GPU1_MODE, "(the report will say so; this isolates the quantisation gap only)")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "autoawq"], check=False)
'''

C5 = r'''# CELL 5 - RUN THE TWO ARMS IN PARALLEL (one subprocess per GPU, results written after every suite). Short log tails only.
def arm_config(arm, mode, gpu):
    cfg = {"mode": mode, "label": LABEL + "_" + mode, "adapter_dir": ADAPTER_DIR, "adapter_name": ADAPTER_REPO + ("/" + ADAPTER_SUBDIR if ADAPTER_SUBDIR else ""), "repo_dir": REPO_DIR,
           "out_dir": WORK + "/eval_out_" + mode, "suites": arm["suites"], "valid_path": VALID, "valid_limit": VALID_LIMIT or None, "gate_limit": GATE_LIMIT or None, "device": 0}
    path = WORK + "/eval_cfg_%s.json" % mode; json.dump(cfg, open(path, "w"), indent=1); return path, cfg
procs = {}
for gpu, (arm, mode) in enumerate([(ARM_GPU0, ARM_GPU0["mode"]), (ARM_GPU1, GPU1_MODE)]):
    path, cfg = arm_config(arm, mode, gpu)
    py = VPY if mode == "awq_vllm" else sys.executable
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    logf = open(WORK + "/arm_%s.log" % mode, "w")
    procs[mode] = (subprocess.Popen([py, REPO_DIR + "/scripts/qwen17/eval_worker.py", path], stdout=logf, stderr=subprocess.STDOUT, env=env, cwd=WORK), logf, cfg)
    print("started arm", mode, "on GPU", gpu)
while any(p.poll() is None for p, _, _ in procs.values()):
    time.sleep(120)
    for mode, (p, lf, cfg) in procs.items():
        tail = open(WORK + "/arm_%s.log" % mode, errors="replace").read().splitlines()[-2:]
        print("[%5.1f h] %-9s %s" % ((time.time() - T0) / 3600, mode, " | ".join(t[:110] for t in tail)))
    if (time.time() - T0) / 3600 > SESSION_LIMIT_HOURS + 1.5:
        print("SESSION LIMIT: stopping the arms (results written so far are kept)"); [p.terminate() for p, _, _ in procs.values()]; break
print("exit codes:", {m: p.returncode for m, (p, _, _) in procs.items()})
'''

C6 = r'''# CELL 6 - THE REPORT: new numbers beside the recorded LIVE baseline pointers, and the NF4-vs-production gap on the SAME items. Never netted. Saved to /kaggle/working/eval_report.json.
REP = {}
for mode in procs:
    f = WORK + "/eval_out_%s/report_%s.json" % (mode, mode)
    REP[mode] = json.load(open(f)) if os.path.exists(f) else {"missing": True}
a, b = REP.get("nf4", {}), REP.get(GPU1_MODE, {})
va, vb = (a.get("suites") or {}).get("valid_split"), (b.get("suites") or {}).get("valid_split")
if va and vb:
    print("VALID SPLIT, frame fields, NF4 vs %s (absolute, per field; a gap > 0.02 is a finding):" % GPU1_MODE)
    for k, v in va["frame_field_accuracy"].items():
        w = vb["frame_field_accuracy"].get(k, {})
        print("  %-24s nf4 %.3f   %s %s" % (k, v["rate"] or 0, GPU1_MODE, w.get("rate")))
    for k in ("covers_accuracy", "abstain"):
        print("  %-24s nf4 %s   %s %s" % (k, va[k]["rate"], GPU1_MODE, vb[k]["rate"]))
    print("  JSON valid (understand/answer) nf4:", va["valid_json"], GPU1_MODE + ":", vb["valid_json"])
for mode, rep in REP.items():
    print("== ARM", mode, "== suites:", {s: (r.get("status") if isinstance(r, dict) else r) for s, r in (rep.get("suites") or {}).items()})
    for s, ptr in (rep.get("baseline_pointers") or {}).items():
        if ptr.get("baseline"): print("   %-18s live baseline: %s  (%s)" % (s, ptr["baseline"], ptr.get("note")))
json.dump({"label": LABEL, "adapter": ADAPTER_REPO, "adapter_subdir": ADAPTER_SUBDIR, "repo_head": HEAD, "gpu1_mode": GPU1_MODE, "vllm_preflight": PREFLIGHT, "arms": REP, "wall_hours": round((time.time() - T0) / 3600, 2)}, open(WORK + "/eval_report.json", "w"), indent=1)
print("wall hours:", round((time.time() - T0) / 3600, 2), "| files to download: eval_report.json, eval_out_*/ (harness_artifacts, valid_predictions, gate400_*.json) -> commit them under eval/results/ and score gate400 with the judge tooling OFF Kaggle")
'''

CELLS = [C1, C2, C3, C4, C5, C6]


def pins():
    return {rel: hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() for rel in PINNED}


def build():
    cells = []
    for src in CELLS:
        src = src.replace("__PINS__", json.dumps(pins(), indent=1))
        lines = src.split("\n")
        cells.append({"cell_type": "code", "metadata": {}, "source": [l + "\n" for l in lines[:-1]] + [lines[-1]], "outputs": [], "execution_count": None})
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


if __name__ == "__main__":
    print("wrote", OUT, "|", len(build()["cells"]), "cells")
