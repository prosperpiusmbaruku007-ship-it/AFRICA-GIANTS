# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/nf4_retest_qwen17.ipynb: the hf_nf4 RE-SERVE TEST (founder, 2026-12-10): same adapter (checkpoint-1400) on the training-matched NF4 base, on the inputs the stage-2 AWQ run got wrong.
GPU0 = the 82 safety frames (62 AWQ misses + 20 controls); GPU1 = the 142 writer inputs. No vLLM, no judge key, no retrieval (the inputs are pinned). Cells 2, 3 and 7 are the stage-2 cells.
    python scripts/qwen17/make_nf4_retest_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M  # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "nf4_retest_qwen17.ipynb")
PINNED = ["scripts/qwen17/" + f for f in ("eval_worker.py", "eval_local.py", "eval_scoring.py", "eval_suites.py", "nf4_retest_worker.py", "nf4_retest_score.py", "vllm_env.py", "report_upload.py")] + [
    "chike/think_guard.py", "chike/prompting.py", "chike/core_v2/phrase.py", "eval/controls/nf4_retest_2026_12_10/retest_set.json"]

C1 = r'''# CELL 1 - SETTINGS. hf_nf4 RE-SERVE TEST: does the SAME adapter do better on the training-matched NF4 base than on AWQ? 82 safety frames + 142 writer inputs. NOTHING here deploys anything. Target: under 1 GPU hour.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"
ADAPTER_SUBDIR   = "checkpoints/latest"
ADAPTER_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"      # the SAME sha as the stage-2 run (checkpoint-1400)
LABEL            = "nf4retest1"
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"                                         # unused here (no vLLM setup); cell 2 reads it only when one is requested
SESSION_LIMIT_HOURS = 1.0
'''

C4 = r'''# CELL 4 - RUN THE TWO PARTS, one per GPU, one subprocess each (a part that fails writes its exact reason).
import subprocess, sys, threading, time
out_dir = WORK + "/smoke_out"; os.makedirs(out_dir, exist_ok=True)
def run_part(gpu, part):
    cfg = {"part": part, "adapter_dir": ADAPTER_DIR, "repo_dir": REPO_DIR, "out_dir": out_dir, "gpu_index": gpu}
    path = WORK + "/smoke_cfg_nf4_%s.json" % part; json.dump(cfg, open(path, "w"), indent=1)
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    with open(WORK + "/smoke_nf4_%s.log" % part, "w") as lf:
        subprocess.run([sys.executable, REPO_DIR + "/scripts/qwen17/nf4_retest_worker.py", path], stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=WORK)
    print("[%5.2f h] finished %s on GPU %d" % ((time.time() - T0) / 3600, part, gpu), flush=True)
threads = [threading.Thread(target=run_part, args=(0, "frames")), threading.Thread(target=run_part, args=(1, "writers"))]
[t.start() for t in threads]
while any(t.is_alive() for t in threads):
    time.sleep(60)
    for part in ("frames", "writers"):
        f = out_dir + "/nf4_retest_%s.json" % part
        if os.path.exists(f):
            try: d = json.load(open(f)); print("   %s: %s/%s rows, %ss" % (part, d.get("done", 0), d.get("n", "?"), d.get("elapsed_s", "?")), flush=True)
            except Exception: pass
    if (time.time() - T0) / 3600 > SESSION_LIMIT_HOURS + 0.5: print("SESSION LIMIT: stopping the wait (results written so far are kept)"); break
'''

C5 = r'''# CELL 5 - THE NUMBERS (no verdict: the founder reads them with the stored replies). Saved to smoke_out/nf4_retest_report.json.
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import nf4_retest_score as NS
RES = {}
for part in ("frames", "writers"):
    f = WORK + "/smoke_out/nf4_retest_%s.json" % part
    RES[part] = json.load(open(f)) if os.path.exists(f) else {"ran": False, "reason": "no result file", "rows": {}}
    print(part, "| ran:", RES[part].get("ran"), "| rows:", len(RES[part].get("rows", {})), "|", (RES[part].get("reason") or "")[:200])
FR, WR = NS.score_frames(RES["frames"]), NS.score_writers(RES["writers"])
print(json.dumps(FR, ensure_ascii=False)); print(json.dumps(WR, ensure_ascii=False))
print(NS.verdict_text(FR, WR))
json.dump({"label": LABEL, "adapter": ADAPTER_REPO, "adapter_revision": ADAPTER_REVISION, "adapter_subdir": ADAPTER_SUBDIR, "repo_head": HEAD, "frames": FR, "writers": WR, "wall_hours": round((time.time() - T0) / 3600, 2)}, open(WORK + "/smoke_out/nf4_retest_report.json", "w"), ensure_ascii=False, indent=1)
print("wall hours:", round((time.time() - T0) / 3600, 2))
'''

CELLS = [C1, M.C2, M.C3, C4, C5, M.C7]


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
