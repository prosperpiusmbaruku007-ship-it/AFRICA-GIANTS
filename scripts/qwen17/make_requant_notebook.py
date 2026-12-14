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
PINNED = ["scripts/qwen17/" + f for f in ("requant_merge.py", "requant_quantize.py", "requant_variant.py", "requant_step3.py", "requant_mem.py", "requant_slice.py", "requant_stream.py", "requant_vllm_check.py", "requant_timing.py", "requant_calibration.py", "requant_gpu.py", "requant_watch.py", "llmc_env.py", "vllm_env.py", "report_upload.py")]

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
MIN_FREE_DISK_GB = 75        # the big folder must have this free BEFORE anything is downloaded (base 29.5 GB, merged fp16 ~29.5 GB, stream shards ~29.6 GB, packed ~11 GB; the base shards are deleted as they are merged and each stream shard as it is packed)
MIN_RAM_GB       = 20
# THE QUANTIZATION SETTINGS, EXACTLY AS MEASURED (requant_check2, reports/requant_check2/20261212T132316Z; scripts/qwen17/requant_step3.py holds the same data and a test pins it):
#   variant b = AWQ (AWQModifier from llmcompressor.modifiers.transform.awq + QuantizationModifier ignore lm_head, scheme W4A16_ASYM, targets Linear), model weights float16, sequential pipeline, activations offloaded to CUDA,
#   256 pinned-selection calibration texts (the v18 train rows, chat template, assistant turn included, thinking off), max_seq_length 2048, ONE visible T4, 166.5 s per decoder layer measured, 1.85 h projected, 11.8 GB GPU peak.
#   variant c (the ONE allowed rerun) = GPTQModifier, same scheme / ignore / targets / dtype / offload / calibration, 70.6 s per layer, 0.78 h projected.
VARIANT_ORDER    = ["c"]       # FOUNDER DECISION 2026-12-14 (setup-cause retry, recorded before this run): the first step-3 run STOPPED (b: a false `nonfinite` flag, c: SIGKILL during finalisation); ONE more run of variant c with the memory fault fixed, no AWQ, STOP if it fails
MAX_IDLE_MIN     = 25        # no new layer for this long: the quantizer is killed (a kill is a failed run: this notebook has ONE run of variant c and then STOPS)
MAX_PROJECTED_H  = 3.5       # a projection over this (after layers 1-2): killed
UPLOAD_MODEL     = True      # push the quantized model (about 10 GB) to a PRIVATE repo in ONE commit
MODEL_REPO       = "prospAprospA007/africa-giants-v18-w4a16"
SESSION_LIMIT_HOURS = 3.0   # the whole notebook is capped at 3 h (founder, 2026-12-14b): the quantize is killed and the run STOPS when it is reached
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

C6 = r'''# CELL 6 - QUANTIZE (variant c, GPTQ, settings UNCHANGED) with a STREAMING SAVE that never holds two copies. Founder decision 2026-12-14b (docs/decisions/2026-12-14_requant_streaming_save.md), recorded BEFORE this run: the first retry STOPPED at its save pre-flight
# (swapon refused; the save-path peak grew 1.68 GB per layer, 71.7 GB projected vs 32 GB). This is the ONE more attempt at the merged route; if it fails at any point the notebook STOPS, uploads the logs, and stage 2 runs on STACK = vllm_awq (pre-registered). No AWQ. No other retry.
# (a) the quantize process runs oneshot WITHOUT saving, then a manual writer walks the model one decoder layer at a time, writes that layer's fake-quantised fp16 weight + weight_scale + weight_zero_point (and the norms / embedding / head) to a small safetensors shard and
#     DELETES the layer's tensors before the next one (RSS must fall as it goes); no save_pretrained of the whole model;
# (b) a SEPARATE process packs the shards one at a time with compressed-tensors' own PackedQuantizationCompressor.compress (the function llmcompressor's save calls per module), writes config.json with the quantization_config llmcompressor itself writes, and the tokenizer files;
# (c) the packed model is checked: the per-layer finite check, the output check, and a vLLM load on the T4 that generates one reply.
# BEFORE the full quantize the whole chain (quantize + write + pack + vLLM load) runs on a 1-layer and a 2-layer slice of the real merged weights; each step's peak RSS is projected to 40 layers; write, pack or vLLM projecting over 29 GB stops here with "SAVE WOULD OOM"
# (the quantize step is projected and printed but not gated: it ran to its last subgraph in the first run, and a slice's quantize peak is dominated by the one-off model load). A [mem] line is printed every 20 s throughout. The watchdog is unchanged; the whole notebook is capped at 3 h.
import requant_mem as RMEM, requant_slice as RSL, requant_stream as RST, shutil
QOUT = BIG + "/quantized"
STREAM = BIG + "/stream"
HIST, RUNS = [], []
CUR = {"pid": None}
CAP_S = SESSION_LIMIT_HOURS * 3600
def _remaining(): return CAP_S - (time.time() - T0)
MLOG = RMEM.MemLogger(lambda: CUR["pid"] or os.getpid(), tag="setup", every_s=20, printer=lambda m: print(m, flush=True))
MLOG.start()
def _smoke_out():
    os.makedirs(WORK + "/smoke_out", exist_ok=True)
    for f in os.listdir(WORK):
        if f.startswith("requant_") and (f.endswith(".log") or f.endswith(".json")):
            shutil.copy(os.path.join(WORK, f), os.path.join(WORK + "/smoke_out", f))
def RU_upload(work, label, token):
    sys.path.insert(0, REPO_DIR + "/scripts/qwen17"); import report_upload as RU
    return RU.upload_run(work, label, token)
def _stop_with_report(msg):
    MLOG.stop(); _smoke_out()
    try:
        _u = RU_upload(WORK, LABEL, TOKEN); print("report (logs, requant_runs.json, the pre-flight) uploaded in ONE commit:", _u["repo"], _u["prefix"], _u["commit"])
    except Exception as e:
        print("REPORT UPLOAD FAILED (the files are in /kaggle/working and /kaggle/working/smoke_out):", type(e).__name__, str(e)[:200])
    raise SystemExit(msg)
def _popen(argv, log_path, env_extra=None):
    env = dict(os.environ, TOKENIZERS_PARALLELISM="false", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"); env.update(env_extra or {})
    return subprocess.Popen(argv, stdout=open(log_path, "w"), stderr=subprocess.STDOUT, start_new_session=True, env=env, cwd=WORK)
def _run_child(argv, log_path, timeout_s, env_extra=None):
    p = _popen(argv, log_path, env_extra); CUR["pid"] = p.pid
    try: rc = p.wait(timeout=max(30, min(timeout_s, _remaining())))
    except subprocess.TimeoutExpired:
        RW.kill_tree(p); rc = -999
    CUR["pid"] = None
    return rc, open(log_path, errors="replace").read()
def _cfg_variant(q, model_dir, stream_dir, num_samples):
    return {"model_dir": model_dir, "load": "path", "variant": q["variant"], "scheme": q["scheme"], "dtype": q["dtype"], "offload": q["offload"], "calibration_json": BIG + "/calibration_texts.json", "num_samples": num_samples,
            "max_seq_length": q["max_seq_length"], "save_stream": True, "stream_dir": stream_dir, "mem_log": True, "mem_every_s": 20}
_GPU0 = {"CUDA_VISIBLE_DEVICES": "0"}
def _finite(packed_dir):
    _fp = subprocess.run([ENV_L["vpy"], "-c", "import sys, json; sys.path.insert(0, %r); import requant_step3 as S; print(json.dumps(S.finite_report(%r)))" % (REPO_DIR + "/scripts/qwen17", packed_dir)], capture_output=True, text=True)
    try: return json.loads(_fp.stdout.strip().splitlines()[-1])
    except Exception: return {"bad_layers": ["finite check could not run: " + ((_fp.stderr or "") + (_fp.stdout or ""))[-200:]]}
def _chain(tag, model_dir, num_samples, vllm_util):
    """quantize + streaming write (child 1, llmc venv) -> pack (child 2, llmc venv) -> vLLM load + one reply (child 3, vllm venv). Returns (failure message or None, phases, details). Used for the slices (pre-flight); the full model runs the same three steps below with the watchdog."""
    q = S3.VARIANTS["c"]; sdir, pdir = BIG + "/stream_" + tag, BIG + "/packed_" + tag
    shutil.rmtree(sdir, ignore_errors=True); shutil.rmtree(pdir, ignore_errors=True)
    ph, det = {}, {}
    cfg1 = _cfg_variant(q, model_dir, sdir, num_samples); json.dump(cfg1, open(WORK + "/requant_pf_%s_cfg.json" % tag, "w"), indent=1)
    rc, log = _run_child([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_variant.py", WORK + "/requant_pf_%s_cfg.json" % tag], WORK + "/requant_pf_%s_quantize_write.log" % tag, 1500, _GPU0)
    ph.update(RMEM.parse_phases(log)); det["quantize_write_exit"] = rc
    if rc != 0 or "write" not in ph or not os.path.exists(sdir + "/requant_stream_manifest.json"):
        return "quantize + streaming write failed (exit %s, phases %s)" % (rc, sorted(ph)), ph, det
    json.dump({"stream_dir": sdir, "out_dir": pdir, "merged_dir": model_dir, "delete_input": True}, open(WORK + "/requant_pf_%s_pack.json" % tag, "w"))
    rc, log = _run_child([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_stream.py", "convert", WORK + "/requant_pf_%s_pack.json" % tag], WORK + "/requant_pf_%s_pack.log" % tag, 900, _GPU0)
    ph.update(RMEM.parse_phases(log)); det["pack_exit"] = rc
    if rc != 0 or "PACK_OK" not in log:
        return "packing failed (exit %s)" % rc, ph, det
    fin = _finite(pdir); det["finite"] = {k: fin.get(k) for k in ("layers_checked", "tensors_checked", "bad_layers")}
    if fin.get("bad_layers"):
        return "the packed slice has non-finite layers: %s" % fin.get("bad_layers"), ph, det
    rc, log = _run_child([ENV_V["vpy"], REPO_DIR + "/scripts/qwen17/requant_vllm_check.py", pdir, WORK + "/requant_pf_%s_vllm.json" % tag, str(vllm_util), "1024"], WORK + "/requant_pf_%s_vllm.log" % tag, 900, _GPU0)
    ph.update(RMEM.parse_phases(log)); det["vllm_exit"] = rc
    if rc != 0 or "VLLM_CHECK_OK" not in log:
        return "vLLM could not load the packed slice and generate (exit %s): %s" % (rc, log[-300:]), ph, det
    det["vllm_reply"] = json.load(open(WORK + "/requant_pf_%s_vllm.json" % tag)).get("text")
    shutil.rmtree(sdir, ignore_errors=True); shutil.rmtree(pdir, ignore_errors=True)
    return None, ph, det
# ---- THE PRE-FLIGHT: the whole chain on the REAL merged weights of layers 0..0 and 0..1, GPTQ with the real settings and 8 calibration texts; each step's peak RSS projected to 40 layers
MLOG.tag = "pre-flight"
PF_N, PF_DET = {}, {}
for _n in (1, 2):
    _sd = BIG + "/slice%d" % _n
    shutil.rmtree(_sd, ignore_errors=True)
    _info = RSL.make(MERGED, _sd, _n, log=lambda *a: None)
    _t = time.time()
    _fail, _ph, _det = _chain("s%d" % _n, _sd, 8, 0.5)
    shutil.rmtree(_sd, ignore_errors=True)
    PF_N[_n], PF_DET[_n] = _ph, dict(_det, wall_s=round(time.time() - _t), slice_bytes=_info["bytes"], failure=_fail)
    print("pre-flight, %d layer(s): %s | %.0f s | phases %s | %s" % (_n, "FAILED: " + _fail if _fail else "ok", time.time() - _t, {k: v["peak_gb"] for k, v in _ph.items()}, {k: _det.get(k) for k in ("finite", "vllm_reply")}))
    if _fail:
        json.dump({"preflight": PF_DET, "phases": PF_N, "verdict": "SAVE PRE-FLIGHT FAILED"}, open(WORK + "/requant_runs.json", "w"), indent=1)
        _stop_with_report("SAVE PRE-FLIGHT FAILED on the %d-layer slice: %s. The full quantize was NOT started. Stage 2 runs on STACK = vllm_awq (pre-registered). Send me this line; the logs are uploaded." % (_n, _fail))
PF = RMEM.project_steps(PF_N, layers=40, limit_gb=29.0)
print("pre-flight projection to 40 layers (limit %s GB; gated: write, pack, vllm):" % PF["limit_gb"], {k: (v["peak_full_gb"], "gated" if v["gated"] else "info") for k, v in PF["steps"].items()})
json.dump({"preflight": PF_DET, "phases": PF_N, "projection": PF}, open(WORK + "/requant_preflight.json", "w"), indent=1)
if PF["would_oom"]:
    json.dump({"preflight": PF_DET, "phases": PF_N, "projection": PF, "verdict": "SAVE WOULD OOM"}, open(WORK + "/requant_runs.json", "w"), indent=1)
    _over = {k: v["peak_full_gb"] for k, v in PF["steps"].items() if v["gated"] and v["would_oom"]}
    _stop_with_report("SAVE WOULD OOM: step(s) %s project over %s GB at 40 layers (1- and 2-layer slices through quantize + streaming write + pack + vLLM). The full quantize was NOT started. Stage 2 runs on STACK = vllm_awq (pre-registered). Send me this line and requant_preflight.json." % (_over, PF["limit_gb"]))
# ---- THE FULL RUN: step 1 = quantize + streaming write under the SAME watchdog (25 min idle, 3.5 h projection) and the 3 h cap
q = S3.VARIANTS["c"]
shutil.rmtree(STREAM, ignore_errors=True); shutil.rmtree(QOUT, ignore_errors=True)
json.dump(_cfg_variant(q, MERGED, STREAM, q["num_samples"]), open(WORK + "/requant_cfg_c.json", "w"), indent=1)
log_path = WORK + "/requant_quantize_c.log"
t3 = time.time()
proc = _popen([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_variant.py", WORK + "/requant_cfg_c.json"], log_path, _GPU0); CUR["pid"] = proc.pid; MLOG.tag = "quantize+write"
def _read(): return open(log_path, errors="replace").read()
def _stop_flag(): return S3.nonfinite_in_log(_read()) or _remaining() <= 0                       # the LIVE per-layer check (best_error=inf at progress 0 does not count) and the 3 h cap
QM = RW.monitor(proc.poll, lambda: RW.kill_tree(proc), _read, max_idle_s=S3.MAX_IDLE_S, max_projected_h=S3.MAX_PROJECTED_H, no_marker_grace_s=40 * 60, every_s=20, stop_flag=_stop_flag)
CUR["pid"] = None
log = _read(); flags = S3.flags(log); cpu = RG.log_shows_cpu(log); PH_FULL = RMEM.parse_phases(log)
out = S3.outcome(QM["ended"], QM["exit_code"], flags, [])
rec_ = {"variant": "c", "settings": q, "outcome": out, "ended": QM["ended"], "exit_code": QM["exit_code"], "layers_started": QM["layers_started"], "total_layers": QM["total_layers"], "seconds_per_layer": QM["seconds_per_layer"], "projected_total_h": QM["projected_total_h"],
        "wall_s": round(time.time() - t3), "flags": flags, "cpu_lines": cpu[:3], "finite": {"bad_layers": []}, "log_tail": QM["log_tail"][-500:], "phases": PH_FULL, "mem_logger_peak_gb": MLOG.peak_rss_gb, "min_available_gb": MLOG.min_available_gb, "preflight_projection": PF}
RUNS.append(rec_); HIST.append(("c", out))
print("variant c quantize + write: %s | ended %s | exit %s | layers started %s/%s | %.2f h | flags %s | phases %s" % (out.upper(), QM["ended"], QM["exit_code"], QM["layers_started"], QM["total_layers"], rec_["wall_s"] / 3600, flags, {k: v["peak_gb"] for k, v in PH_FULL.items()}))
json.dump({"preflight": PF_DET, "projection": PF, "runs": RUNS}, open(WORK + "/requant_runs.json", "w"), indent=1)
def _fail_full(msg):
    rec_["outcome"] = "failed"; HIST[-1] = ("c", "failed")
    json.dump({"preflight": PF_DET, "projection": PF, "runs": RUNS, "verdict": "STOP"}, open(WORK + "/requant_runs.json", "w"), indent=1)
    _stop_with_report("STOP (the one streaming-save attempt failed): %s. Stage 2 runs on STACK = vllm_awq (pre-registered). The model was NOT uploaded. The logs are uploaded as a report; send me requant_runs.json." % msg)
if out != "ok" or "write" not in PH_FULL or not os.path.exists(STREAM + "/requant_stream_manifest.json"):
    _fail_full("quantize + streaming write: %s (ended %s, exit %s, flags %s, phases %s)" % (out, QM["ended"], QM["exit_code"], flags, sorted(PH_FULL)))
shutil.rmtree(MERGED, ignore_errors=True)                                                         # the stream shards carry config + tokenizer files: the merged copy is no longer needed
print("free disk GB after the write:", round(shutil.disk_usage(BIG).free / 1e9, 1))
# step 2 = the packer, a SEPARATE process
MLOG.tag = "pack"
json.dump({"stream_dir": STREAM, "out_dir": QOUT, "merged_dir": None, "delete_input": True}, open(WORK + "/requant_pack_cfg.json", "w"))
_rc, _plog = _run_child([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_stream.py", "convert", WORK + "/requant_pack_cfg.json"], WORK + "/requant_pack.log", 2400, _GPU0)
rec_["phases"].update(RMEM.parse_phases(_plog))
if _rc != 0 or "PACK_OK" not in _plog:
    _fail_full("packing failed (exit %s): %s" % (_rc, _plog[-300:]))
# step 3 = the checks: per-layer finite, the output check, then vLLM loads the packed model on the T4 and generates ONE reply
MLOG.tag = "verify"
finite = _finite(QOUT); rec_["finite"] = finite
print("per-layer finite check:", {k: finite.get(k) for k in ("layers_checked", "tensors_checked", "bad_layers", "bad_tensors")})
if finite.get("bad_layers"):
    _fail_full("non-finite values in layer(s) %s of the packed model" % finite.get("bad_layers"))
import requant_quantize as RQ
QOK, QWHY = RQ.check_output(QOUT)
print("quantized checkpoint check:", QOK, QWHY)
if not QOK: _fail_full("the packed checkpoint is unusable: %s" % QWHY)
_rc, _vlog = _run_child([ENV_V["vpy"], REPO_DIR + "/scripts/qwen17/requant_vllm_check.py", QOUT, WORK + "/requant_vllm_full.json", "0.85", "1024"], WORK + "/requant_vllm_full.log", 1800, _GPU0)
rec_["phases"].update(RMEM.parse_phases(_vlog)); rec_["kernel_lines"] = RT.kernel_lines(_vlog)
if _rc != 0 or "VLLM_CHECK_OK" not in _vlog:
    _fail_full("vLLM could not load the packed model and generate (exit %s): %s" % (_rc, _vlog[-400:]))
rec_["vllm_reply"] = json.load(open(WORK + "/requant_vllm_full.json", encoding="utf-8")).get("text")
print("vLLM loaded the packed model on the T4 and generated:", repr(rec_["vllm_reply"]), "| kernels:", rec_["kernel_lines"][:2])
json.dump({"preflight": PF_DET, "projection": PF, "runs": RUNS}, open(WORK + "/requant_runs.json", "w"), indent=1)
MLOG.stop()
VARIANT_USED = "c"
print("pre-registered rule: the ONE streaming-save attempt is DONE (variant c, packed, finite, loads in vLLM)")
print("free disk GB:", round(shutil.disk_usage(BIG).free / 1e9, 1))
'''

C7 = r'''# CELL 7 - THE PROVENANCE FILE (read by the stage-2 notebook, which refuses a model that does not match it), then UPLOAD THE MODEL TO THE PRIVATE REPO IN ONE COMMIT, then the report in ONE commit to the -smoke repo. A failed upload never changes the result above.
vers = {"llmcompressor": ENV_L["installed_version"], "vllm": ENV_V["installed_version"], "driver_cuda": DRV, "torch_backend": BACKEND, "torch_llmc_venv": GPUCHK["llmc"].get("torch"), "torch_cuda": GPUCHK["llmc"].get("torch_cuda"), "devices": GPUCHK["llmc"].get("devices")}
PROV = S3.provenance(ADAPTER_REPO, ADAPTER_SUBDIR, ADAPTER_REVISION, BASE_MODEL, BASE_REVISION, rec["dataset_sha256"], CAL_IDS, S3.VARIANTS[VARIANT_USED], HEAD, vers, RUNS[-1]["wall_s"], MREP, RUNS[-1]["finite"])
PROV["setup_retry"] = "founder decision 2026-12-14b: the ONE more attempt at the merged route, variant c, with a STREAMING save (quantize without saving; a layer-by-layer writer that frees each layer; a separate packer using compressed-tensors PackedQuantizationCompressor.compress; vLLM load check); pre-flight projection " + json.dumps(PF)
PROV["save_route"] = "streaming"
PROV["phases"] = RUNS[-1].get("phases")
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
_smoke_out()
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
