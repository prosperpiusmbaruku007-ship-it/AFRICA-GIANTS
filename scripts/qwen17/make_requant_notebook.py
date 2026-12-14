# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/requant_qwen17.ipynb: PLAN STEP 3, the MERGE + RE-QUANTIZE of the v18 adapter (founder, 2026-12-12; the ckpt-1400 diagnostic was dropped, its eval cells are gone). Nothing here deploys anything. No Modal.
The v18 adapter (the checkpoint the checkpoint rule chose, a pinned 40-hex revision) is merged into bf16 Qwen3-14B shard by shard on disk (written as float16), then quantized W4A16 with LLM Compressor 0.15.0 using EXACTLY the settings of variant b of the second pipeline check
(requant_check2, report 20261212T132316Z: AWQ, fp16, activations offloaded to cuda, 256 calibration texts of 2048 tokens, sequential pipeline; measured 166.5 s per layer, 1.85 h projected), watched by the 25-minute / 3.5-hour watchdog and a per-layer inf / nan check.
The PRE-REGISTERED FALLBACK (docs/decisions/2026-12-12_requant_step3_preregistration.md, written before any run): an overflow or a watchdog kill reruns ONCE with variant c (GPTQ fp16 cuda, 0.78 h); if that also fails the notebook STOPS and reports.
The quantized model goes to a PRIVATE repo in ONE commit, with `requant_provenance.json`; the stage-2 notebook (`STACK = "vllm_merged"`) refuses a model whose provenance does not match.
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
CANDIDATE = os.path.join(REPO, "docs", "decisions", "2026-12-14_v18_candidate.json")


def candidate():
    c = json.load(io.open(CANDIDATE, encoding="utf-8"))
    assert len(c["adapter_revision"]) == 40 and c["adapter_subdir"] == "adapter_v18", "the candidate record is not a 40-hex adapter_v18 revision"
    return c
PINNED = ["scripts/qwen17/" + f for f in ("requant_merge.py", "requant_quantize.py", "requant_variant.py", "requant_step3.py", "requant_timing.py", "requant_calibration.py", "requant_gpu.py", "requant_watch.py", "llmc_env.py", "vllm_env.py", "report_upload.py")]

C1 = r'''# CELL 1 - SETTINGS. STEP 3: MERGE the v18 adapter into bf16 Qwen3-14B and QUANTIZE it W4A16 (pre-registered: docs/decisions/2026-12-12_requant_step3_preregistration.md). NOTHING here deploys anything.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"     # the PRIVATE adapter repo: v17 files stay at the root and under checkpoints/; the v18 top-up writes ONLY under checkpoints_v18/ and adapter_v18/
ADAPTER_SUBDIR   = "adapter_v18"                                    # the final top-up adapter (the candidate)
ADAPTER_REVISION = "__ADAPTER_REVISION__"            # PINNED 2026-12-14 to the v18 candidate (docs/decisions/2026-12-14_v18_candidate.md: the FINAL checkpoint, per the 2026-12-13 candidate rule). Empty, a branch name or a short sha is REFUSED.
STACK            = "merge_requant"   # cell 3 is shared with the stage-2 notebook: its merged-model block runs ONLY when STACK == "vllm_merged", so here it is skipped
MERGED_REPO      = ""
MERGED_REVISION  = ""
BASE_MODEL       = "Qwen/Qwen3-14B"
BASE_REVISION    = "40c069824f4251a91eefaf281ebe4c544efd3e18"       # the base the adapter was trained on
LABEL            = "requant_v18"
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"
LLMC_VERSION     = "0.15.0"
MIN_FREE_DISK_GB = 45        # the big folder must have this free BEFORE anything is downloaded (base 29.5 GB, merged fp16 ~29.5 GB, quantized ~10 GB; the base shards are deleted as they are merged)
MIN_RAM_GB       = 20
# THE QUANTIZATION SETTINGS, EXACTLY AS MEASURED (requant_check2, reports/requant_check2/20261212T132316Z; scripts/qwen17/requant_step3.py holds the same data and a test pins it):
#   variant b = AWQ (AWQModifier from llmcompressor.modifiers.transform.awq + QuantizationModifier ignore lm_head, scheme W4A16_ASYM, targets Linear), model weights float16, sequential pipeline, activations offloaded to CUDA,
#   256 pinned-selection calibration texts (the v18 train rows, chat template, assistant turn included, thinking off), max_seq_length 2048, ONE visible T4, 166.5 s per decoder layer measured, 1.85 h projected, 11.8 GB GPU peak.
#   variant c (the ONE allowed rerun) = GPTQModifier, same scheme / ignore / targets / dtype / offload / calibration, 70.6 s per layer, 0.78 h projected.
VARIANT_ORDER    = ["b", "c"]
MAX_IDLE_MIN     = 25        # no new layer for this long: the quantizer is killed (a kill is NOT a fail of the method; it triggers the fallback)
MAX_PROJECTED_H  = 3.5       # a projection over this (after layers 1-2): killed
UPLOAD_MODEL     = True      # push the quantized model (about 10 GB) to a PRIVATE repo in ONE commit
MODEL_REPO       = "prospAprospA007/africa-giants-v18-w4a16"
SESSION_LIMIT_HOURS = 5.0
'''

C2 = r'''# CELL 2 - RESOURCES FIRST (RAM and DISK, before any download), then the clone, the pins, BOTH environments with the torch build for the driver (pre-flighted: a failure here costs minutes, not GPU hours), the GPU pre-flight and the recipe pre-flight.
import hashlib, json, os, shutil, subprocess, sys, time
T0 = time.time()
WORK = "/kaggle/working"; os.makedirs(WORK, exist_ok=True)
smi = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip().splitlines()
print("GPUs:", smi); assert len(smi) >= 1, "no GPU is visible"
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
import re
assert re.fullmatch(r"[0-9a-f]{40}", ADAPTER_REVISION or ""), "ADAPTER_REVISION must be the full 40-hex commit sha of the chosen v18 checkpoint (cell 1): got %r. Nothing was downloaded." % (ADAPTER_REVISION,)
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
import vllm_env, llmc_env, requant_gpu as RG, requant_watch as RW, requant_timing as RT, requant_step3 as S3
VENV_V, VENV_L = BIG + "/venv_vllm", BIG + "/venv_llmc"
DRV = RG.parse_driver_cuda(subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout); BACKEND, BNOTE = RG.pick_backend(DRV)
print("driver CUDA:", DRV, "| torch backend for the llmc venv:", BACKEND, "|", BNOTE)
if BACKEND is None: raise SystemExit("GPU PRE-FLIGHT FAILED before any download: %s. Nothing was downloaded; no GPU time was spent." % BNOTE)
ENV_V = vllm_env.preflight_and_install(VENV_V, VLLM_VERSION)
if not ENV_V["ok"]: raise SystemExit("vLLM %s cannot be installed (failed at: %s). Nothing was downloaded. %s" % (VLLM_VERSION, ENV_V["failed_step"], ENV_V["error"]))
ENV_L = llmc_env.preflight_and_install(VENV_L, LLMC_VERSION, torch_backend=BACKEND)
if not ENV_L["ok"]: raise SystemExit("llmcompressor %s cannot be installed (failed at: %s). Nothing was downloaded. %s" % (LLMC_VERSION, ENV_L["failed_step"], ENV_L["error"]))
print("vllm", ENV_V["installed_version"], "| llmcompressor", ENV_L["installed_version"], "| after the envs, free disk GB:", round(shutil.disk_usage(BIG).free / 1e9, 1))
# GPU PRE-FLIGHT: in BOTH venvs with the GPUs visible: torch.cuda.is_available(), the devices are T4s, an fp16 matmul runs on cuda:0. Fail = stop, before any download.
GPUCHK = {}
for _nm, _env in (("llmc", ENV_L), ("vllm", ENV_V)):
    _p = subprocess.run([_env["vpy"], REPO_DIR + "/scripts/qwen17/requant_gpu.py", "--check"], capture_output=True, text=True)
    try: _d = json.loads((_p.stdout or "").strip().splitlines()[-1])
    except Exception: _d = {"problems": ["no result: " + ((_p.stderr or "") + (_p.stdout or ""))[-300:]]}
    GPUCHK[_nm] = _d
    print("GPU check in the %s venv:" % _nm, json.dumps({k: _d.get(k) for k in ("torch", "torch_cuda", "driver_cuda", "cuda_available", "devices", "matmul_ok", "problems")}))
    if _d["problems"]: raise SystemExit("GPU PRE-FLIGHT FAILED in the %s venv before any download: %s. Nothing was downloaded; no GPU time was spent." % (_nm, _d["problems"]))
# RECIPE PRE-FLIGHT: the flat 2-modifier AWQ recipe, built exactly as the quantizer builds it, CPU only, BEFORE the base download.
rp = subprocess.run([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_quantize.py", "--preflight-recipe"], capture_output=True, text=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
print("recipe pre-flight (exit %s):" % rp.returncode, (rp.stdout or "").strip()[-300:], (rp.stderr or "").strip()[-400:])
if rp.returncode != 0: raise SystemExit("RECIPE PRE-FLIGHT FAILED before any download (%s %s). Nothing was downloaded; no GPU time was spent. Send me this line." % ((rp.stdout or "").strip()[-300:], (rp.stderr or "").strip()[-300:]))
'''

C4 = r'''# CELL 4 - THE CALIBRATION TEXTS: 256 rows of the v18 TRAIN split (128 understand frames over every safety class + 128 answer rows over the rule families, chosen in sha256(id) order: requant_calibration.select), rendered with the base tokenizer's chat template,
# assistant turn included, thinking off. The v18 bundle must be the cleared one (cell 3 checked its receipt and the adapter's manifest); the selection must not touch valid, the probe sets, the 400-question gate, the hold-outs, the conversation suites or the retest set.
import requant_calibration as RC
TRAIN = os.path.join(os.path.dirname(VALID), "train.jsonl")
assert os.path.exists(TRAIN), "train.jsonl is not next to valid.jsonl in the attached bundle"
_tb, _vb = open(TRAIN, "rb").read(), open(VALID, "rb").read()
assert hashlib.sha256(_tb + _vb).hexdigest() == rec["dataset_sha256"], "the attached train.jsonl + valid.jsonl are not the bytes the receipt names: refused"
TRAIN_ROWS = [json.loads(l) for l in _tb.decode("utf-8").splitlines() if l.strip()]
VALID_IDS = {json.loads(l)["id"] for l in _vb.decode("utf-8").splitlines() if l.strip()}
SEL = RC.select(TRAIN_ROWS)
LEAKS = RC.leaks(SEL, VALID_IDS, RC.eval_texts(REPO_DIR))
assert len(SEL) == 256 and not LEAKS, "the calibration selection is not 256 clean rows: n=%d, touching an eval set: %s" % (len(SEL), LEAKS[:5])
CAL_IDS = [r["id"] for r in SEL]
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(BASE_MODEL, revision=BASE_REVISION, token=TOKEN)
CAL_TEXTS = [RC.render(r, lambda m: tok.apply_chat_template(m, tokenize=False, enable_thinking=False)) for r in SEL]
json.dump(CAL_TEXTS, open(BIG + "/calibration_texts.json", "w", encoding="utf-8"), ensure_ascii=False)
print("calibration texts:", len(CAL_TEXTS), "| frames", sum(1 for r in SEL if r["kind"] == "understand"), "answers", sum(1 for r in SEL if r["kind"] == "answer"), "| mean chars", round(sum(map(len, CAL_TEXTS)) / len(CAL_TEXTS)),
      "| ids sha256", hashlib.sha256("\n".join(CAL_IDS).encode("utf-8")).hexdigest()[:12])
'''

C5 = r'''# CELL 5 - DOWNLOAD THE BASE AND MERGE, SHARD BY SHARD ON DISK, WRITTEN AS FLOAT16 (the base shards are deleted as they are merged). Equivalent to peft.merge_and_unload (tested on a tiny Qwen3); every adapter pair must be consumed.
# fp16 because variants b and c were measured in fp16 (a T4 has no bf16) and the quantizer reads the checkpoint's own dtype; a value outside the fp16 range would be counted below, never hidden.
import requant_merge as RM
from huggingface_hub import snapshot_download
t1 = time.time()
BASE_DIR = snapshot_download(BASE_MODEL, revision=BASE_REVISION, token=TOKEN, local_dir=BIG + "/base", allow_patterns=["*.safetensors", "*.json", "merges.txt", "vocab.json"])
print("base downloaded in %.0f s; free disk GB %.1f" % (time.time() - t1, shutil.disk_usage(BIG).free / 1e9))
MERGED = BIG + "/merged"
t2 = time.time()
MREP = RM.merge_sharded(BASE_DIR, ADAPTER_DIR, MERGED, delete_source=True, cast="float16")
print("merge report:", MREP, "| %.0f s" % (time.time() - t2))
assert MREP["adapter_pairs"] == 280 and MREP["merged_weights"] == 280 and MREP["scale"] == 2.0, "expected 40 layers x 7 projections = 280 pairs at scale 2.0 (r 32, alpha 64): %s" % MREP
assert MREP["cast_overflow_n"] == 0, "merging to float16 overflowed %d tensor(s) (first: %s): the fp16 route is not usable for this adapter. STOP and report (the pre-registered fallback does not cover a merge that overflows)." % (MREP["cast_overflow_n"], MREP["cast_overflow"])
shutil.rmtree(BIG + "/base", ignore_errors=True)
print("free disk GB after the merge:", round(shutil.disk_usage(BIG).free / 1e9, 1))
'''

C6 = r'''# CELL 6 - QUANTIZE: variant b first, EXACTLY as measured; an overflow (a non-finite value in the streamed log, or in any layer of the saved checkpoint) or a watchdog kill reruns ONCE with variant c; a second failure STOPS and reports (pre-registered).
# The watchdog is the monitor from requant_watch: a layer line is printed as it starts, no new layer for MAX_IDLE_MIN minutes or a projection over MAX_PROJECTED_H kills the quantizer. Subgraph 1 is the embedding, decoder layer j is subgraph j + 2.
QOUT = BIG + "/quantized"
HIST, RUNS = [], []
def run_one(key):
    q = S3.VARIANTS[key]
    shutil.rmtree(QOUT, ignore_errors=True)
    cfg = {"model_dir": MERGED, "load": "path", "variant": q["variant"], "scheme": q["scheme"], "dtype": q["dtype"], "offload": q["offload"], "calibration_json": BIG + "/calibration_texts.json", "num_samples": q["num_samples"],
           "max_seq_length": q["max_seq_length"], "save_dir": QOUT}
    json.dump(cfg, open(WORK + "/requant_cfg_%s.json" % key, "w"), indent=1)
    log_path = WORK + "/requant_quantize_%s.log" % key
    t3 = time.time()
    proc = subprocess.Popen([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_variant.py", WORK + "/requant_cfg_%s.json" % key], stdout=open(log_path, "w"), stderr=subprocess.STDOUT, start_new_session=True,
                            env=dict(os.environ, CUDA_VISIBLE_DEVICES="0", TOKENIZERS_PARALLELISM="false", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"), cwd=WORK)
    def _read(): return open(log_path, errors="replace").read()
    def _nonfinite(): return "nonfinite" in RT.flags(_read())                                  # the LIVE per-layer check: a nan / inf in the AWQ grid search or the loss line ends the run at once
    QM = RW.monitor(proc.poll, lambda: RW.kill_tree(proc), _read, max_idle_s=S3.MAX_IDLE_S, max_projected_h=S3.MAX_PROJECTED_H, no_marker_grace_s=40 * 60, every_s=20, stop_flag=_nonfinite)
    log = _read(); flags = RT.flags(log); cpu = RG.log_shows_cpu(log)
    finite = {"bad_layers": []}
    if QM["ended"] == "exited" and QM["exit_code"] == 0:                                           # the POST-SAVE per-layer check: every floating tensor of every layer, the embedding and the head
        _fp = subprocess.run([ENV_L["vpy"], "-c", "import sys, json; sys.path.insert(0, %r); import requant_step3 as S; print(json.dumps(S.finite_report(%r)))" % (REPO_DIR + "/scripts/qwen17", QOUT)], capture_output=True, text=True)
        try: finite = json.loads(_fp.stdout.strip().splitlines()[-1])
        except Exception: finite = {"bad_layers": ["finite check could not run: " + ((_fp.stderr or "") + (_fp.stdout or ""))[-200:]]}
        print("per-layer finite check:", {k: finite.get(k) for k in ("layers_checked", "tensors_checked", "bad_layers", "bad_tensors")})
    out = S3.outcome(QM["ended"], QM["exit_code"], flags, finite.get("bad_layers"))
    rec_ = {"variant": key, "settings": q, "outcome": out, "ended": QM["ended"], "exit_code": QM["exit_code"], "layers_started": QM["layers_started"], "total_layers": QM["total_layers"], "seconds_per_layer": QM["seconds_per_layer"],
            "projected_total_h": QM["projected_total_h"], "wall_s": round(time.time() - t3), "flags": flags, "cpu_lines": cpu[:3], "finite": finite, "log_tail": QM["log_tail"][-500:]}
    RUNS.append(rec_); HIST.append((key, out))
    print("variant %s: %s | ended %s | layers started %s/%s | %.2f h | flags %s | non-finite layers %s" % (key, out.upper(), QM["ended"], QM["layers_started"], QM["total_layers"], rec_["wall_s"] / 3600, flags, finite.get("bad_layers")))
    json.dump({"runs": RUNS}, open(WORK + "/requant_runs.json", "w"), indent=1)
    return out
nxt = S3.next_variant(HIST)
while nxt:
    run_one(nxt)
    print("pre-registered rule says:", S3.verdict(HIST))
    nxt = S3.next_variant(HIST)
if S3.verdict(HIST) != "DONE":
    json.dump({"runs": RUNS, "verdict": "STOP"}, open(WORK + "/requant_runs.json", "w"), indent=1)
    raise SystemExit("STOP (pre-registered): variant b and the ONE rerun with variant c both failed: %s. No third try. The model was NOT uploaded. Send me the last 800 characters of each log (requant_runs.json). This is CANNOT EVALUATE the route, not a fail of the adapter." % HIST)
VARIANT_USED = HIST[-1][0]
import requant_quantize as RQ
QOK, QWHY = RQ.check_output(QOUT)
print("quantized checkpoint check:", QOK, QWHY)
if not QOK: raise SystemExit("QUANTIZATION PRODUCED AN UNUSABLE CHECKPOINT (%s): STOP and report; the pre-registered rerun was already spent or does not cover this." % QWHY)
shutil.rmtree(MERGED, ignore_errors=True)
print("free disk GB:", round(shutil.disk_usage(BIG).free / 1e9, 1))
'''

C7 = r'''# CELL 7 - THE PROVENANCE FILE (read by the stage-2 notebook, which refuses a model that does not match it), then UPLOAD THE MODEL TO THE PRIVATE REPO IN ONE COMMIT, then the report in ONE commit to the -smoke repo. A failed upload never changes the result above.
vers = {"llmcompressor": ENV_L["installed_version"], "vllm": ENV_V["installed_version"], "driver_cuda": DRV, "torch_backend": BACKEND, "torch_llmc_venv": GPUCHK["llmc"].get("torch"), "torch_cuda": GPUCHK["llmc"].get("torch_cuda"), "devices": GPUCHK["llmc"].get("devices")}
PROV = S3.provenance(ADAPTER_REPO, ADAPTER_SUBDIR, ADAPTER_REVISION, BASE_MODEL, BASE_REVISION, rec["dataset_sha256"], CAL_IDS, S3.VARIANTS[VARIANT_USED], HEAD, vers, RUNS[-1]["wall_s"], MREP, RUNS[-1]["finite"])
PROV["fallback_used"] = VARIANT_USED != "b"; PROV["runs"] = [{k: r_[k] for k in ("variant", "outcome", "ended", "wall_s", "projected_total_h")} for r_ in RUNS]
json.dump(PROV, open(QOUT + "/requant_provenance.json", "w"), indent=1)
os.makedirs(WORK + "/smoke_out", exist_ok=True); json.dump(PROV, open(WORK + "/smoke_out/requant_provenance.json", "w"), indent=1)
print("provenance written: variant", VARIANT_USED, "| fallback used:", PROV["fallback_used"], "| dataset sha", rec["dataset_sha256"][:12], "| adapter", ADAPTER_REVISION[:12])
if UPLOAD_MODEL:
    try:
        from huggingface_hub import HfApi
        api = HfApi(token=TOKEN)
        api.create_repo(MODEL_REPO, private=True, exist_ok=True)
        ci = api.upload_folder(folder_path=QOUT, repo_id=MODEL_REPO, commit_message="v18 adapter %s merged into bf16 Qwen3-14B and quantized W4A16 (LLM Compressor %s, variant %s); dataset sha256 %s" % (ADAPTER_REVISION[:12], LLMC_VERSION, VARIANT_USED, rec["dataset_sha256"][:12]))
        print("model uploaded in ONE commit:", MODEL_REPO, getattr(ci, "oid", ci), "<- the 40-hex revision to put in the stage-2 notebook (MERGED_REVISION)")
    except Exception as e:
        print("MODEL UPLOAD FAILED (the quantized folder is still in", QOUT, "until the session ends):", type(e).__name__, str(e)[:300])
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import report_upload as RU
try:
    UP = RU.upload_run(WORK, LABEL, TOKEN)
    print("uploaded %d files in ONE commit -> %s %s (commit %s)" % (UP["n_files"], UP["repo"], UP["prefix"], UP["commit"]))
    print("fetch it on the PC: python scripts/qwen17/fetch_run_report.py " + LABEL)
except Exception as e:
    print("REPORT UPLOAD FAILED (the report is still in /kaggle/working): %s: %s" % (type(e).__name__, str(e)[:300]))
print("wall hours:", round((time.time() - T0) / 3600, 2))
'''

CELLS = [C1, C2, M.C3, C4, C5, C6, C7]


def pins():
    return {rel: hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() for rel in PINNED}


def build():
    cells = []
    for src in CELLS:
        src = src.replace("__PINS__", json.dumps(pins(), indent=1)).replace("__ADAPTER_REVISION__", candidate()["adapter_revision"])
        lines = src.split("\n")
        cells.append({"cell_type": "code", "metadata": {}, "source": [l + "\n" for l in lines[:-1]] + [lines[-1]], "outputs": [], "execution_count": None})
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


if __name__ == "__main__":
    print("wrote", OUT, "|", len(build()["cells"]), "cells")
