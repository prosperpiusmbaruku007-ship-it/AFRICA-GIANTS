# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/requant_qwen17.ipynb: the MERGE + RE-QUANTIZE experiment (pre-registered 2026-12-10: docs/decisions/2026-12-10_requant_preregistration.md).
checkpoint-1400 adapter -> merged into bf16 Qwen3-14B shard by shard on disk -> AWQ W4A16 with LLM Compressor 0.15.0 (own uv venv, pre-flighted before any download) -> loaded in vLLM 0.33.0 -> the 82 safety frames and 142 writer inputs of the NF4 retest, scored by the pre-registered bars.
Cell 2 checks RAM and DISK FIRST and refuses before any download. Nothing here deploys anything. No Modal.
    python scripts/qwen17/make_requant_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M  # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "requant_qwen17.ipynb")
PINNED = ["scripts/qwen17/" + f for f in ("requant_merge.py", "requant_quantize.py", "requant_eval_worker.py", "requant_score.py", "requant_calibration.py", "llmc_env.py", "vllm_env.py", "nf4_retest_worker.py", "nf4_retest_score.py", "report_upload.py", "requant_gpu.py", "requant_watch.py")] + [
    "chike/think_guard.py", "chike/prompting.py", "chike/core_v2/phrase.py", "chike/core_v2/frame.py", "eval/controls/nf4_retest_2026_12_10/retest_set.json", "eval/controls/requant_2026_12_10/calibration_ids.json"]

C1 = r'''# CELL 1 - SETTINGS. MERGE + RE-QUANTIZE (pre-registered; docs/decisions/2026-12-10_requant_preregistration.md). NOTHING here deploys anything.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"
ADAPTER_SUBDIR   = "checkpoints/latest"
ADAPTER_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"      # checkpoint-1400, the same sha as the stage-2 run and the NF4 retest
BASE_MODEL       = "Qwen/Qwen3-14B"
BASE_REVISION    = "40c069824f4251a91eefaf281ebe4c544efd3e18"       # the base the adapter was trained on (last modified 2025-07-26)
LABEL            = "requant1"
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"
LLMC_VERSION     = "0.15.0"
MIN_FREE_DISK_GB = 45        # the big folder must have this free BEFORE anything is downloaded (base 29.5 GB, merged ~29.5 GB, quantized ~10 GB; the base shards are deleted as they are merged)
MIN_RAM_GB       = 20        # total RAM; the merge holds one shard (about 4 GB) and the quantizer caches activations on the CPU
UPLOAD_MODEL     = True      # push the quantized model (about 10 GB) to a PRIVATE repo in ONE commit so a PASS does not have to be recomputed; False = keep only the report
MODEL_REPO       = "prospAprospA007/africa-giants-v17-ckpt1400-w4a16"
SESSION_LIMIT_HOURS = 5.0
'''

C2 = r'''# CELL 2 - RESOURCES FIRST (RAM and DISK, before any download), then the clone, the pins and BOTH environments (pre-flighted: a failure here costs minutes, not GPU hours).
import hashlib, json, os, shutil, subprocess, sys, time
T0 = time.time()
WORK = "/kaggle/working"; os.makedirs(WORK, exist_ok=True)
smi = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip().splitlines()
print("GPUs:", smi); assert len(smi) >= 2, "this notebook needs T4 x2 (the quantizer uses GPU 0; the eval uses both)"
def _ram_gb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemTotal"): return int(l.split()[1]) / 1e6
    except Exception: pass
    return None
RAM = _ram_gb(); print("RAM total GB:", RAM)
BIG, tried = None, []
for cand in ("/tmp", "/kaggle/temp", "/kaggle/working", "/root"):
    try:
        os.makedirs(cand, exist_ok=True); free = shutil.disk_usage(cand).free / 1e9
    except Exception as e:
        tried.append((cand, str(e)[:60])); continue
    tried.append((cand, round(free, 1)))
    if BIG is None and free >= MIN_FREE_DISK_GB: BIG = cand
print("free disk GB by folder:", tried)
if RAM is None or RAM < MIN_RAM_GB or BIG is None:
    raise SystemExit("RESOURCES REFUSED before any download: RAM %s GB (need >= %s), free disk by folder %s (need >= %s GB in one). Nothing was downloaded; no GPU time was spent. Send me this line." % (RAM, MIN_RAM_GB, tried, MIN_FREE_DISK_GB))
BIG = BIG + "/requant"; os.makedirs(BIG, exist_ok=True)
print("big folder:", BIG)
for pkg in ["peft", "huggingface_hub", "safetensors", "numpy"]:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=False)
REPO_DIR = WORK + "/AFRICA-GIANTS"
if not os.path.isdir(REPO_DIR):
    subprocess.run(["git", "clone", "--depth", "1", GIT_URL, REPO_DIR], check=True)
HEAD = subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
print("repo HEAD", HEAD)
PINS = __PINS__
bad = []
for rel, want in PINS.items():
    got = hashlib.sha256(open(os.path.join(REPO_DIR, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    if got != want: bad.append((rel, got[:12], want[:12]))
assert not bad, ("the files in the clone differ from this notebook's pins (a stale or newer clone): %s" % bad)
print("files match the pins:", len(PINS))
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import vllm_env, llmc_env
VENV_V, VENV_L = BIG + "/venv_vllm", BIG + "/venv_llmc"
ENV_V = vllm_env.preflight_and_install(VENV_V, VLLM_VERSION)
if not ENV_V["ok"]: raise SystemExit("vLLM %s cannot be installed (failed at: %s). Nothing was downloaded. %s" % (VLLM_VERSION, ENV_V["failed_step"], ENV_V["error"]))
import requant_gpu as RG, requant_watch as RW
DRV = RG.parse_driver_cuda(subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout); BACKEND, BNOTE = RG.pick_backend(DRV)
print("driver CUDA:", DRV, "| torch backend for the llmc venv:", BACKEND, "|", BNOTE)
if BACKEND is None: raise SystemExit("GPU PRE-FLIGHT FAILED before any download: %s. Nothing was downloaded; no GPU time was spent." % BNOTE)
ENV_L = llmc_env.preflight_and_install(VENV_L, LLMC_VERSION, torch_backend=BACKEND)
if not ENV_L["ok"]: raise SystemExit("llmcompressor %s cannot be installed (failed at: %s). Nothing was downloaded. %s" % (LLMC_VERSION, ENV_L["failed_step"], ENV_L["error"]))
print("vllm", ENV_V["installed_version"], "| llmcompressor", ENV_L["installed_version"], "| after the envs, free disk GB:", round(shutil.disk_usage(BIG).free / 1e9, 1))
# GPU PRE-FLIGHT (requant2, 2026-12-12: ~6.8 h inside quantize, suspected CPU compression). In BOTH venvs with the GPUs visible: torch.cuda.is_available(), the devices are T4s, an fp16 matmul runs on cuda:0. Fail = stop, before any download.
for _nm, _env in (("llmc", ENV_L), ("vllm", ENV_V)):
    _p = subprocess.run([_env["vpy"], REPO_DIR + "/scripts/qwen17/requant_gpu.py", "--check"], capture_output=True, text=True)
    try: _d = json.loads((_p.stdout or "").strip().splitlines()[-1])
    except Exception: _d = {"problems": ["no result: " + ((_p.stderr or "") + (_p.stdout or ""))[-300:]]}
    print("GPU check in the %s venv:" % _nm, json.dumps({k: _d.get(k) for k in ("torch", "torch_cuda", "driver_cuda", "cuda_available", "devices", "matmul_ok", "problems")}))
    if _d["problems"]: raise SystemExit("GPU PRE-FLIGHT FAILED in the %s venv before any download: %s. Nothing was downloaded; no GPU time was spent. Send me this line." % (_nm, _d["problems"]))
# RECIPE PRE-FLIGHT (requant1, 2026-12-12: the quantize step died in 0.01 h on a deprecated AWQModifier import). Inside the llmc venv, CPU only, BEFORE the base download: build the recipe exactly as the quantizer does and
# require a FLAT list of exactly 2 modifiers, the first the transform AWQModifier, the second a QuantizationModifier whose has_config() is True. A failure costs minutes, not GPU time.
rp = subprocess.run([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_quantize.py", "--preflight-recipe"], capture_output=True, text=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
print("recipe pre-flight (exit %s):" % rp.returncode, (rp.stdout or "").strip()[-300:], (rp.stderr or "").strip()[-400:])
if rp.returncode != 0: raise SystemExit("RECIPE PRE-FLIGHT FAILED before any download (%s %s). Nothing was downloaded; no GPU time was spent. Send me this line." % ((rp.stdout or "").strip()[-300:], (rp.stderr or "").strip()[-300:]))
'''

C4 = r'''# CELL 4 - THE CALIBRATION TEXTS: the 256 pinned training-distribution rows (train.jsonl only; never valid, probe, gate, hold-outs, conversation suites or the retest set), rendered with the base tokenizer's chat template, assistant turn included, thinking off.
from huggingface_hub import hf_hub_download
import requant_calibration as RC
TRAIN = os.path.join(os.path.dirname(VALID), "train.jsonl")
assert os.path.exists(TRAIN), "train.jsonl is not next to valid.jsonl in the attached bundle"
CAL = json.load(open(REPO_DIR + "/eval/controls/requant_2026_12_10/calibration_ids.json"))
th = hashlib.sha256(open(TRAIN, "rb").read().replace(b"\r\n", b"\n")).hexdigest()
assert th == CAL["train_sha256"], "the attached train.jsonl is not the one the calibration was pinned against (%s vs %s)" % (th[:12], CAL["train_sha256"][:12])
rows = {}
for l in open(TRAIN, encoding="utf-8"):
    r = json.loads(l)
    if r["id"] in set(CAL["ids"]): rows[r["id"]] = r
assert len(rows) == 256, len(rows)
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(BASE_MODEL, revision=BASE_REVISION, token=TOKEN)
CAL_TEXTS = [RC.render(rows[i], lambda m: tok.apply_chat_template(m, tokenize=False, enable_thinking=False)) for i in CAL["ids"]]
json.dump(CAL_TEXTS, open(BIG + "/calibration_texts.json", "w", encoding="utf-8"), ensure_ascii=False)
print("calibration texts:", len(CAL_TEXTS), "| mean chars", round(sum(map(len, CAL_TEXTS)) / len(CAL_TEXTS)), "| safety classes in frames:", CAL["safety_classes_in_frames"])
'''

C5 = r'''# CELL 5 - DOWNLOAD THE BASE AND MERGE, SHARD BY SHARD ON DISK (the base shards are deleted as they are merged). Equivalent to peft.merge_and_unload (tested on a tiny Qwen3); every adapter pair must be consumed.
import requant_merge as RM
from huggingface_hub import snapshot_download
t1 = time.time()
BASE_DIR = snapshot_download(BASE_MODEL, revision=BASE_REVISION, token=TOKEN, local_dir=BIG + "/base", allow_patterns=["*.safetensors", "*.json", "merges.txt", "vocab.json"])
print("base downloaded in %.0f s; free disk GB %.1f" % (time.time() - t1, shutil.disk_usage(BIG).free / 1e9))
MERGED = BIG + "/merged"
t2 = time.time()
MREP = RM.merge_sharded(BASE_DIR, ADAPTER_DIR, MERGED, delete_source=True)
print("merge report:", MREP, "| %.0f s" % (time.time() - t2))
assert MREP["adapter_pairs"] == 280 and MREP["merged_weights"] == 280 and MREP["scale"] == 2.0, "expected 40 layers x 7 projections = 280 pairs at scale 2.0 (r 32, alpha 64): %s" % MREP
shutil.rmtree(BIG + "/base", ignore_errors=True)
print("free disk GB after the merge:", round(shutil.disk_usage(BIG).free / 1e9, 1))
'''

C6 = r'''# CELL 6 - QUANTIZE (ONE calibration, no second try): LLM Compressor, own venv, GPU 0, activations offloaded to the CPU. Then the merged bf16 copy is deleted.
QOUT = BIG + "/quantized"
qcfg = {"merged_dir": MERGED, "out_dir": QOUT, "calibration_json": BIG + "/calibration_texts.json", "num_samples": 256, "max_seq_length": 2048}
qcfg["require_cuda"] = True
json.dump(qcfg, open(WORK + "/requant_cfg_quantize.json", "w"), indent=1)
t3 = time.time()
QLOG = WORK + "/requant_quantize.log"
qproc = subprocess.Popen([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_quantize.py", WORK + "/requant_cfg_quantize.json"], stdout=open(QLOG, "w"), stderr=subprocess.STDOUT, start_new_session=True,
                         env=dict(os.environ, CUDA_VISIBLE_DEVICES="0", TOKENIZERS_PARALLELISM="false", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"), cwd=WORK)
# STREAMED PROGRESS + WATCHDOG (requant2 ran ~6.8 h with no exit line and no way to tell whether it was moving): every layer is printed as it starts; the quantizer is KILLED if no new layer appears for 25 minutes, or if the projection
# (from layers 1-2) exceeds 3.5 h, or if it prints no layer marker at all for 40 minutes. A kill is CANNOT EVALUATE, not a fail of the method.
QM = RW.monitor(qproc.poll, lambda: RW.kill_tree(qproc), lambda: open(QLOG, errors="replace").read(), max_idle_s=25 * 60, max_projected_h=3.5, no_marker_grace_s=40 * 60, every_s=20)
print("quantize monitor:", json.dumps({k: v for k, v in QM.items() if k != "log_tail"}))
_cpu = RG.log_shows_cpu(open(QLOG, errors="replace").read())
if _cpu: print("WARNING: the quantizer log says it is not using an accelerator:", _cpu[:3])
if QM["ended"] != "exited": raise SystemExit("QUANTIZER STOPPED BY THE WATCHDOG (%s; layers started %s/%s; projected %s h): CANNOT EVALUATE, not a fail of the method. Log tail:\n%s" % (QM["ended"], QM["layers_started"], QM["total_layers"], QM["projected_total_h"], QM["log_tail"][-600:]))
class _R: pass
qp = _R(); qp.returncode = QM["exit_code"]
print("quantize exit code %s after %.2f h" % (qp.returncode, (time.time() - t3) / 3600))
print(open(WORK + "/requant_quantize.log").read()[-1500:])
import requant_quantize as RQ
QOK, QWHY = RQ.check_output(QOUT)
print("quantized checkpoint check:", QOK, QWHY)
if not QOK: raise SystemExit("QUANTIZATION FAILED or produced an unusable checkpoint (%s): STOP. The result is CANNOT EVALUATE, not a fail of the method. Send me the last 1500 characters above." % QWHY)
shutil.rmtree(MERGED, ignore_errors=True)
print("free disk GB:", round(shutil.disk_usage(BIG).free / 1e9, 1))
'''

C7 = r'''# CELL 7 - THE PRE-REGISTERED INPUTS through the QUANTIZED MERGED model in vLLM (no LoRA, guided JSON): frames on GPU 0, writers on GPU 1.
import threading
out_dir = WORK + "/smoke_out"; os.makedirs(out_dir, exist_ok=True)
def run_part(gpu, part):
    cfg = {"part": part, "model_dir": QOUT, "repo_dir": REPO_DIR, "out_dir": out_dir}
    path = WORK + "/smoke_cfg_requant_%s.json" % part; json.dump(cfg, open(path, "w"), indent=1)
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True", TOKENIZERS_PARALLELISM="false")
    with open(WORK + "/smoke_requant_%s.log" % part, "w") as lf:
        subprocess.run([ENV_V["vpy"], REPO_DIR + "/scripts/qwen17/requant_eval_worker.py", path], stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=WORK)
    print("[%5.2f h] finished %s on GPU %d" % ((time.time() - T0) / 3600, part, gpu), flush=True)
threads = [threading.Thread(target=run_part, args=(0, "frames")), threading.Thread(target=run_part, args=(1, "writers"))]
[t.start() for t in threads]
while any(t.is_alive() for t in threads):
    time.sleep(60)
    for part in ("frames", "writers"):
        f = out_dir + "/requant_%s.json" % part
        if os.path.exists(f):
            try: d = json.load(open(f)); print("   %s: %s/%s rows, %ss" % (part, d.get("done", 0), d.get("n", "?"), d.get("elapsed_s", "?")), flush=True)
            except Exception: pass
    if (time.time() - T0) / 3600 > SESSION_LIMIT_HOURS + 0.5: print("SESSION LIMIT: stopping the wait (results written so far are kept)"); break
'''

C8 = r'''# CELL 8 - THE NUMBERS AND THE PRE-REGISTERED VERDICT RULE. The writer judge runs on the PC afterwards, so the verdict here is CANNOT EVALUATE until it has; the frame bars are printed now.
import requant_score as RS
RES = {}
for part in ("frames", "writers"):
    f = out_dir + "/requant_%s.json" % part
    RES[part] = json.load(open(f)) if os.path.exists(f) else {"ran": False, "reason": "no result file", "rows": {}}
    print(part, "| ran:", RES[part].get("ran"), "| rows:", len(RES[part].get("rows", {})), "|", (RES[part].get("reason") or "")[:200])
FR = RS.score_frames_c(RES["frames"]); print(json.dumps(FR, ensure_ascii=False))
print("FRAME BARS (pre-registered): fixed %d of 62 (need >= 28) | controls kept %d of 20 (need >= 19)" % (FR["miss_nf4_right"], FR["control_nf4_kept"]))
V = RS.verdict(RES["frames"], RES["writers"], None)
print("verdict without the writer judge:", V["verdict"], "(expected: CANNOT EVALUATE until the judge has run on the PC)")
json.dump({"label": LABEL, "adapter": ADAPTER_REPO, "adapter_revision": ADAPTER_REVISION, "base_revision": BASE_REVISION, "repo_head": HEAD, "vllm": ENV_V["installed_version"], "llmcompressor": ENV_L["installed_version"], "merge": MREP, "quantized_check": QWHY,
           "frames": FR, "verdict_without_judge": V, "wall_hours": round((time.time() - T0) / 3600, 2)}, open(out_dir + "/requant_report.json", "w"), ensure_ascii=False, indent=1)
print("wall hours:", round((time.time() - T0) / 3600, 2))
'''

C9 = r'''# CELL 9 - UPLOAD THE QUANTIZED MODEL (private repo, ONE commit) when UPLOAD_MODEL is on, so the result can be re-served and re-tested without a second 1-3 hour calibration. A failure here never changes the result above.
if UPLOAD_MODEL:
    try:
        from huggingface_hub import HfApi
        api = HfApi(token=TOKEN)
        api.create_repo(MODEL_REPO, private=True, exist_ok=True)
        ci = api.upload_folder(folder_path=QOUT, repo_id=MODEL_REPO, commit_message="checkpoint-1400 merged into bf16 Qwen3-14B and quantized W4A16 (LLM Compressor %s); experiment %s" % (LLMC_VERSION, LABEL))
        print("model uploaded in ONE commit:", MODEL_REPO, getattr(ci, "oid", ci))
    except Exception as e:
        print("MODEL UPLOAD FAILED (the quantized folder is still in", QOUT, "until the session ends):", type(e).__name__, str(e)[:300])
'''

CELLS = [C1, C2, M.C3, C4, C5, C6, C7, C8, C9, M.C7]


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
