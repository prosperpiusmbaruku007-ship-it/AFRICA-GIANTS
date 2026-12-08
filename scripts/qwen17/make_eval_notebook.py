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

C1 = r'''# CELL 1 - SETTINGS. STAGE 2 of the post-training eval: the FULL eval on the ONE serving stack the founder approved after stage 1. NOTHING here deploys anything.
STACK            = ""            # REQUIRED: one of hf_nf4 | vllm_awq | vllm_nf4  (vllm_fp8 cannot run on a T4). Set ONLY to the stack the founder approved from the stage-1 serving smoke.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"     # the PRIVATE adapter repo (final adapter at the root; a checkpoint is checkpoints/latest)
ADAPTER_SUBDIR   = ""                                               # "" = the final adapter
LABEL            = "qwen17_final"                                   # the per-system label: each hold-out is scored ONCE per label (a second run refuses)
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.10.1.1"                                       # the version stage 1 ran with (chike-core declares 0.10.1.1; its image tag is v0.33.0: keep stage 1 and 2 identical)
# the same stack on BOTH GPUs (data-parallel: each GPU loads it and takes a share of the suites), so the wall time is the longer share
SUITES_GPU0 = ["valid_split", "holdout_v1", "holdout_v2", "oos", "gate_routing_400"]
SUITES_GPU1 = ["conversation_v2", "conversation_v1", "gate400_answers"]
VALID_LIMIT      = 0                                                # 0 = all 1,520 valid rows; a number = the first N (a dry run)
GATE_LIMIT       = 0                                                # 0 = all 400 questions
SESSION_LIMIT_HOURS = 8.0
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

C4 = r'''# CELL 4 - THE STACK AND THE PLAN. A vLLM stack goes in its OWN venv (it replaces torch). Prints the projection before anything long starts.
assert STACK in ("hf_nf4", "vllm_awq", "vllm_nf4"), "set STACK in cell 1 to the stack the founder approved after stage 1"
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import eval_suites as SU
print("registry problems:", SU.check_registry()); print("STACK", STACK, "|", SU.MODES[STACK][:140])
print("calls GPU0:", SU.total_calls(SUITES_GPU0), "| calls GPU1:", SU.total_calls(SUITES_GPU1))
VENV = WORK + "/venv_vllm"; VPY = VENV + "/bin/python"
if STACK.startswith("vllm"):
    assert subprocess.run([sys.executable, "-m", "venv", VENV]).returncode == 0
    p = subprocess.run([VPY, "-m", "pip", "install", "-q", "vllm==" + VLLM_VERSION, "peft", "sentence-transformers", "numpy"], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-500:]
'''

C5 = r'''# CELL 5 - RUN THE TWO SHARES IN PARALLEL (one subprocess per GPU, results written after every suite). Short log tails only.
procs = {}
for gpu, suites in enumerate([SUITES_GPU0, SUITES_GPU1]):
    cfg = {"mode": STACK, "label": LABEL + "_" + STACK, "adapter_dir": ADAPTER_DIR, "adapter_name": ADAPTER_REPO + ("/" + ADAPTER_SUBDIR if ADAPTER_SUBDIR else ""), "repo_dir": REPO_DIR,
           "out_dir": WORK + "/eval_out_gpu%d" % gpu, "suites": suites, "valid_path": VALID, "valid_limit": VALID_LIMIT or None, "gate_limit": GATE_LIMIT or None, "device": 0}
    path = WORK + "/eval_cfg_gpu%d.json" % gpu; json.dump(cfg, open(path, "w"), indent=1)
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false", CORE_V2_ADAPTER_PROMPTS="1", CORE_V2_FRAME_V2="1")
    logf = open(WORK + "/arm_gpu%d.log" % gpu, "w")
    procs[gpu] = subprocess.Popen([VPY if STACK.startswith("vllm") else sys.executable, REPO_DIR + "/scripts/qwen17/eval_worker.py", path], stdout=logf, stderr=subprocess.STDOUT, env=env, cwd=WORK)
    print("started", STACK, "on GPU", gpu, suites)
while any(p.poll() is None for p in procs.values()):
    time.sleep(120)
    for gpu in procs:
        tail = open(WORK + "/arm_gpu%d.log" % gpu, errors="replace").read().splitlines()[-2:]
        print("[%5.1f h] gpu%d %s" % ((time.time() - T0) / 3600, gpu, " | ".join(t[:110] for t in tail)))
    if (time.time() - T0) / 3600 > SESSION_LIMIT_HOURS + 1.5:
        print("SESSION LIMIT: stopping (results written so far are kept)"); [p.terminate() for p in procs.values()]; break
print("exit codes:", {g: p.returncode for g, p in procs.items()})
'''

C6 = r'''# CELL 6 - THE REPORT: every suite's result beside the recorded LIVE baseline pointer. Never netted. Saved to /kaggle/working/eval_report.json.
REP = {}
for gpu in procs:
    f = WORK + "/eval_out_gpu%d/report_%s.json" % (gpu, STACK)
    REP[gpu] = json.load(open(f)) if os.path.exists(f) else {"missing": True}
for gpu, rep in REP.items():
    print("== GPU", gpu, "suites:", {s: (r.get("status") if isinstance(r, dict) and "status" in r else "scored") for s, r in (rep.get("suites") or {}).items()})
    for s, ptr in (rep.get("baseline_pointers") or {}).items():
        if ptr.get("baseline"): print("   %-18s live baseline: %s  (%s)" % (s, ptr["baseline"], ptr.get("note")))
    v = (rep.get("suites") or {}).get("valid_split")
    if v:
        print("   valid_split frame fields below 0.90:", {k: x["rate"] for k, x in v["frame_field_accuracy"].items() if (x["rate"] or 0) < 0.90}, "| covers", v["covers_accuracy"]["rate"], "| abstain", v["abstain"]["rate"])
        print("   under-covered rules (n<20):", v["under_covered_rules_n_lt_20"])
json.dump({"stack": STACK, "label": LABEL, "adapter": ADAPTER_REPO, "repo_head": HEAD, "arms": REP, "wall_hours": round((time.time() - T0) / 3600, 2)}, open(WORK + "/eval_report.json", "w"), indent=1)
print("wall hours:", round((time.time() - T0) / 3600, 2), "| download eval_report.json and eval_out_gpu*/ -> commit under eval/results/; score gate400_*.json with the judge tooling OFF Kaggle")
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
