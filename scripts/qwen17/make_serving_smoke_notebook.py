# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/serving_smoke_qwen17.ipynb: STAGE 1 of the post-training eval, the SERVING SMOKE that picks the production stack (<= 2 GPU hours). ~60 fixed items, the production short prompts for every setup.
Setups: GPU0 = hf_nf4 (the training stack, chike-inference's) then vllm_fp8 (cannot run on a T4: recorded as untested + estimated); GPU1 = vllm_awq then vllm_nf4. Parent imports no CUDA library. Cells 2 and 3 are the stage-2 cells.
    python scripts/qwen17/make_serving_smoke_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M  # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "serving_smoke_qwen17.ipynb")
PINNED = ["scripts/qwen17/" + f for f in ("eval_worker.py", "eval_local.py", "eval_scoring.py", "eval_suites.py", "serving_smoke_worker.py", "serving_smoke_set.py", "serving_smoke_report.py", "decision_rules.py")]

C1 = r'''# CELL 1 - SETTINGS. STAGE 1: SERVING SMOKE (pick the production stack). About 60 fixed items; the PRODUCTION short prompts for every setup. NOTHING here deploys anything. Target: at most 2 GPU hours.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"     # the PRIVATE adapter repo (final adapter at the root)
ADAPTER_SUBDIR   = ""                                               # "" = the final adapter; "checkpoints/latest" = a mirrored checkpoint AT THE REVISION BELOW
ADAPTER_REVISION = ""            # REQUIRED: the 40-hex Hugging Face commit sha chosen by docs/decisions/2026-12-09_checkpoint_choice_rule.md (python scripts/qwen17/choose_checkpoint.py prints it). Unpinned/empty is REFUSED.
LABEL            = "smoke1"
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.10.1.1"                                       # chike-core/modal_core.py declares 0.10.1.1; its image tag is v0.33.0: confirm the live one from chike-core /health and set it here
CHAIN_GPU0       = ["hf_nf4", "vllm_fp8"]                           # vllm_fp8 only records "cannot run on a T4" and the L4 estimate (seconds)
CHAIN_GPU1       = ["vllm_awq", "vllm_nf4"]
SESSION_LIMIT_HOURS = 2.0
'''

C4 = r'''# CELL 4 - vLLM in its OWN venv (it replaces torch; the NF4 setup keeps Kaggle's). If the install fails, the vLLM setups are recorded as "cannot run" with the pip error and the smoke continues with hf_nf4.
import threading
VENV = WORK + "/venv_vllm"; VPY = VENV + "/bin/python"; VLLM_OK = False; VLLM_ERR = None
r = subprocess.run([sys.executable, "-m", "venv", VENV], capture_output=True, text=True)
if r.returncode == 0:
    p = subprocess.run([VPY, "-m", "pip", "install", "-q", "vllm==" + VLLM_VERSION, "peft", "sentence-transformers", "numpy"], capture_output=True, text=True)
    VLLM_OK, VLLM_ERR = p.returncode == 0, p.stderr[-600:]
else:
    VLLM_ERR = r.stderr[-300:]
print("vllm install:", "ok" if VLLM_OK else "FAILED: " + str(VLLM_ERR))
'''

C5 = r'''# CELL 5 - RUN THE SETUPS: one chain per GPU, one subprocess per setup (a setup that cannot run writes its exact reason and the chain goes on).
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
def run_chain(gpu, chain):
    for mode in chain:
        out_dir = WORK + "/smoke_out"; os.makedirs(out_dir, exist_ok=True)
        cfg = {"mode": mode, "adapter_dir": ADAPTER_DIR, "repo_dir": REPO_DIR, "valid_path": VALID, "out_dir": out_dir, "gpu_index": gpu}
        path = WORK + "/smoke_cfg_%s.json" % mode; json.dump(cfg, open(path, "w"), indent=1)
        if mode.startswith("vllm") and mode != "vllm_fp8" and not VLLM_OK:
            json.dump({"setup": mode, "ran": False, "reason": "vLLM could not be installed here: " + str(VLLM_ERR)}, open(out_dir + "/smoke_%s.json" % mode, "w")); continue
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
        py = VPY if mode.startswith("vllm") and VLLM_OK else sys.executable
        with open(WORK + "/smoke_%s.log" % mode, "w") as lf:
            subprocess.run([py, REPO_DIR + "/scripts/qwen17/serving_smoke_worker.py", path], stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=WORK)
        print("[%5.2f h] finished %s on GPU %d" % ((time.time() - T0) / 3600, mode, gpu), flush=True)
threads = [threading.Thread(target=run_chain, args=(0, CHAIN_GPU0)), threading.Thread(target=run_chain, args=(1, CHAIN_GPU1))]
[t.start() for t in threads]
while any(t.is_alive() for t in threads):
    time.sleep(60)
    if (time.time() - T0) / 3600 > SESSION_LIMIT_HOURS + 0.5: print("SESSION LIMIT: stopping the wait (results written so far are kept)"); break
'''

C6 = r'''# CELL 6 - THE COMPARISON AND THE DECISION BY THE PRE-WRITTEN STAGE-1 RULES (docs/decisions/2026-12-09_post_training_rules.md). Saved to /kaggle/working/serving_smoke_report.json.
import serving_smoke_report as SR, decision_rules as DR
RES = []
for mode in CHAIN_GPU0 + CHAIN_GPU1:
    f = WORK + "/smoke_out/smoke_%s.json" % mode
    RES.append(json.load(open(f)) if os.path.exists(f) else {"setup": mode, "ran": False, "reason": "no result file (the setup did not finish)"})
print("%-10s %-4s %7s %7s %7s %6s %7s %7s %8s %7s" % ("setup", "ran", "frame", "covers", "json", "safe-", "pipe", "VRAM", "lat med", "fits"))
for r in RES:
    if r.get("ran"):
        print("%-10s %-4s %7s %7s %7s %6s %7s %6sG %7ss %7s" % (r["setup"], "yes", r["frame_field_mean"], r["covers_accuracy"], r["json_valid"], "%d/%d" % (r["safety_misses"], r["safety_items"]), r["pipeline_indicative_pass"], r["vram_peak_gb"], r["latency_median_s"], r["l4_fit"]["fits"]))
    else:
        print("%-10s %-4s %s" % (r["setup"], "NO", (r.get("reason") or "")[:230]))
fp8 = [r for r in RES if r.get("untested")]
if fp8: print("FP8 (UNTESTED, estimate):", json.dumps(fp8[0]["estimate"])[:400])
sets = {r["setup"]: r["set"]["sha256"][:12] for r in RES if r.get("set")}
print("same item set for every setup:", len(set(sets.values())) == 1, sets)
DEC = DR.stage1_decision(RES)
for name, p in DEC["per_setup"].items():
    print("  %-10s %s %s" % (name, "ELIGIBLE" if p["eligible"] else "out", "; ".join(p["fails"])[:200]))
print("STAGE 1 DECISION: %s  stack = %s  | %s" % (DEC["decision"], DEC["stack"], DEC["why"]))
print("(the founder confirms the stack before stage 2 starts; NO_STACK = nothing is chosen and the live system stays)")
json.dump({"label": LABEL, "adapter": ADAPTER_REPO, "adapter_revision": ADAPTER_REVISION, "adapter_subdir": ADAPTER_SUBDIR, "repo_head": HEAD, "vllm_version": VLLM_VERSION, "results": RES, "decision": DEC, "wall_hours": round((time.time() - T0) / 3600, 2)}, open(WORK + "/serving_smoke_report.json", "w"), indent=1, default=str)
print("wall hours:", round((time.time() - T0) / 3600, 2), "| download serving_smoke_report.json; every stored reply is for a PERSON to read (R38)")
'''

CELLS = [C1, M.C2, M.C3, C4, C5, C6]


def pins():
    return {rel: hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() for rel in PINNED}


def build():
    cells = []
    for src in CELLS:
        src = src.replace("__PINS__", json.dumps(pins(), indent=1))
        lines = src.split("\n")
        cells.append({"cell_type": "code", "metadata": {}, "source": [l + "\n" for l in lines[:-1]] + [lines[-1]], "outputs": [], "execution_count": None})
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


if __name__ == "__main__":
    print("wrote", OUT, "|", len(build()["cells"]), "cells")
