# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/topup_diag_qwen17.ipynb: the TOP-UP STOP DIAGNOSIS (founder 2026-12-12; rule docs/decisions/2026-12-12_topup_stop_diagnosis_rule.md, committed before any loss).
GPU0 = checkpoint-1400 (pinned a0923094...), GPU1 = v18 checkpoint-200 (pinned 23f7fbab...); each computes the per-row reply-token loss on the 150 stop-slice rows and 300 new v18 valid rows, NF4 base, no training, nothing written to any adapter path.
Cells 2 and 6 are the stage-2 cells (environment, one-commit report upload to the -smoke repo). HARD WATCHDOG 40 minutes. The VERDICT is applied on the PC (scripts/qwen17/topup_stop_apply_rule.py), never in the notebook.
    python scripts/qwen17/make_topup_diag_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M  # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "topup_diag_qwen17.ipynb")
PINNED = ["scripts/qwen17/" + f for f in ("topup_diag_worker.py", "topup_stop_apply_rule.py", "vllm_env.py", "report_upload.py")] + [
    "datasets/qwen17/valid.jsonl", "datasets/qwen17_v18/valid.jsonl", "chike/think_guard.py", "chike/prompting.py"]

C1 = r'''# CELL 1 - SETTINGS. TOP-UP STOP DIAGNOSIS: per-row loss of two adapters on the same rows. No training, nothing is written to any adapter path, nothing deploys. Target about 30 min; HARD WATCHDOG 40 min.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"
REV_CK1400       = "a0923094f062cf16a4f315e45b48fac5bf7f4886"      # checkpoint-1400 (the top-up's start; stop-rule reference 0.06662)
SUBDIR_CK1400    = "checkpoints/latest"
REV_V18CK200     = "23f7fbab55021ce503e8b85eeb46a6da3e01e387"      # v18 top-up checkpoint-200 (the step the stop rule fired at: 0.08805)
SUBDIR_V18CK200  = "checkpoints_v18/latest"
LABEL            = "topupdiag1"
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"                                         # unused (no vLLM setup here); cell 2 reads it only when one is requested
WATCHDOG_MINUTES = 40
'''

C3 = r'''# CELL 3 - THE TWO ADAPTERS AT THEIR PINNED SHAS, AND THE ROWS. Token from the Kaggle secret HF_TOKEN, then AFRICA_GIANTS (the NAME found is printed, never the value). No Kaggle dataset is attached: the rows come from the pinned repo clone.
import glob, re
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
ADAPTERS = {}
for label, rev, sub in (("ckpt1400", REV_CK1400, SUBDIR_CK1400), ("v18ck200", REV_V18CK200, SUBDIR_V18CK200)):
    assert re.fullmatch(r"[0-9a-f]{40}", rev or ""), "an adapter revision must be a full 40-hex commit sha: %r" % (rev,)
    d = snapshot_download(ADAPTER_REPO, revision=rev, token=TOKEN, local_dir=WORK + "/adapter_" + label, allow_patterns=[sub + "/adapter_config.json", sub + "/adapter_model.safetensors"])
    d = os.path.join(d, sub)
    assert {"adapter_config.json", "adapter_model.safetensors"} <= set(os.listdir(d)), (label, sorted(os.listdir(d)))
    acfg = json.load(open(d + "/adapter_config.json"))
    assert acfg.get("r") == 32 and acfg.get("lora_alpha") == 64, "%s is not the rank 32 / alpha 64 adapter" % label
    ADAPTERS[label] = d
    print(label, "->", d, "| revision", rev[:12], "| size MB", round(os.path.getsize(d + "/adapter_model.safetensors") / 1e6, 1))
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import topup_stop_apply_rule as T
SLICE, NEWROWS = T.select_rows(REPO_DIR)
print("rows: stop slice", len(SLICE), "(ids sha pinned) | new v18 valid rows", len(NEWROWS), "| ids sha", T.ids_sha256([r["id"] for r in NEWROWS])[:12])
'''

C4 = r'''# CELL 4 - ONE PROCESS PER GPU (GPU0 = checkpoint-1400, GPU1 = v18 checkpoint-200). HARD WATCHDOG: after WATCHDOG_MINUTES from the start of the notebook both are terminated and what is on disk is reported (the workers write every 25 rows).
import subprocess, time
out_dir = WORK + "/smoke_out"; os.makedirs(out_dir, exist_ok=True)
PROCS, LOGS = {}, []
for gpu, label in ((0, "ckpt1400"), (1, "v18ck200")):
    cfg = {"label": label, "adapter_dir": ADAPTERS[label], "repo_dir": REPO_DIR, "out_dir": out_dir, "gpu_index": gpu}
    path = WORK + "/smoke_cfg_diag_%s.json" % label; json.dump(cfg, open(path, "w"), indent=1)
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    lf = open(WORK + "/smoke_diag_%s.log" % label, "w")
    LOGS.append(lf)
    PROCS[label] = subprocess.Popen([sys.executable, REPO_DIR + "/scripts/qwen17/topup_diag_worker.py", path], stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=WORK)
WATCHDOG_FIRED = False
while any(p.poll() is None for p in PROCS.values()):
    time.sleep(30)
    for label in PROCS:
        f = out_dir + "/diag_%s.json" % label
        if os.path.exists(f):
            try: d = json.load(open(f)); print("   %s: %s rows, %ss" % (label, d.get("done", len(d.get("rows", {}))), d.get("elapsed_s", "?")), flush=True)
            except Exception: pass
    if (time.time() - T0) / 60 > WATCHDOG_MINUTES:
        WATCHDOG_FIRED = True
        print("HARD WATCHDOG: %d minutes reached; terminating both workers and reporting what is on disk" % WATCHDOG_MINUTES, flush=True)
        for p in PROCS.values():
            if p.poll() is None: p.terminate()
        time.sleep(10)
        for p in PROCS.values():
            if p.poll() is None: p.kill()
        break
for _f in LOGS: _f.close()
print("worker exit codes:", {k: p.poll() for k, p in PROCS.items()}, "| watchdog fired:", WATCHDOG_FIRED)
'''

C5 = r'''# CELL 5 - THE REPORT: per-row losses of both adapters (numbers only; the verdict is applied on the PC by scripts/qwen17/topup_stop_apply_rule.py). Saved to smoke_out/topup_diag_report.json.
AD = {}
for label in ("ckpt1400", "v18ck200"):
    f = out_dir + "/diag_%s.json" % label
    AD[label] = json.load(open(f)) if os.path.exists(f) else {"ran": False, "reason": "no result file", "rows": {}}
    print(label, "| ran:", AD[label].get("ran"), "| rows:", len(AD[label].get("rows", {})), "| dropped:", len(AD[label].get("dropped", {})), "|", (AD[label].get("reason") or "")[:300])
ids150 = [r["id"] for r in SLICE]
for label in AD:
    got = [AD[label]["rows"][i]["loss"] for i in ids150 if i in AD[label].get("rows", {})]
    print("%s: slice row-mean over %d rows = %s (recorded stop-rule number: %s)" % (label, len(got), (round(sum(got) / len(got), 5) if got else None), T.RECORDED[label]))
REPORT = {"label": LABEL, "adapter_repo": ADAPTER_REPO, "revisions": {"ckpt1400": REV_CK1400, "v18ck200": REV_V18CK200}, "repo_head": HEAD, "watchdog_fired": WATCHDOG_FIRED,
          "slice_ids_sha256": T.ids_sha256(ids150), "new_ids_sha256": T.ids_sha256([r["id"] for r in NEWROWS]), "adapters": AD, "wall_minutes": round((time.time() - T0) / 60, 1),
          "verdict": "none here: apply scripts/qwen17/topup_stop_apply_rule.py on the PC"}
json.dump(REPORT, open(WORK + "/smoke_out/topup_diag_report.json", "w"), ensure_ascii=False, indent=1)
print("wall minutes:", REPORT["wall_minutes"])
'''

CELLS = [C1, M.C2, C3, C4, C5, M.C7]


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
