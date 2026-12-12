# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/requant_check2_qwen17.ipynb: the SECOND requant check (founder, 2026-12-12), decided before its results. Evaluates nothing about quality.
  1. TINY end to end on Qwen3-0.6B with torchao out of the way: dummy-LoRA merge, W4A16 RTN quantize on a T4, load in vLLM 0.33.0 ON A T4, one reply, and the linear KERNEL vLLM chose (T4 = compute 7.5: no Marlin). PASS/FAIL.
  2. TIMING on a 2-layer SLICE of the real Qwen3-14B (real weights of layers 0-1, num_hidden_layers = 2), real calibration settings (256 pinned texts, 2048 tokens), for four variants:
       a AWQ bf16 offload cpu (GPU 0; today's baseline)   b AWQ fp16 offload cuda (GPU 1)   c GPTQ W4A16 fp16 offload cuda (GPU 0, after a)   d RTN W4A16 (GPU 1, no calibration)
     seconds per layer and "projected full 40-layer quantize: X h" for each; inf/nan and out-of-memory are flagged.
  3. THE DECISION RULE, recorded BEFORE the run (docs/decisions/2026-12-12_requant_check2_preregistration.md, scripts/qwen17/requant_timing.decide): AWQ if its best eligible variant projects <= 3 h; else GPTQ if <= 3 h; else RTN. Final for v18 step 3.
Same 30-minute watchdog, ONE-commit report upload (label requant_check2). T4 x2, Internet on, secret AFRICA_GIANTS, the private dataset qwen17-full attached.
    python scripts/qwen17/make_requant_check2_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M  # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "requant_check2_qwen17.ipynb")
PINNED = ["scripts/qwen17/" + f for f in ("requant_quantize.py", "requant_merge.py", "requant_calibration.py", "requant_gpu.py", "requant_watch.py", "requant_tiny.py", "requant_timing.py", "requant_variant.py", "requant_slice.py", "llmc_env.py", "vllm_env.py", "report_upload.py")] + [
    "eval/controls/requant_2026_12_10/calibration_ids.json"]

C1 = r'''# CELL 1 - SETTINGS. REQUANT CHECK 2: evaluates nothing about quality, deploys nothing. HARD 30-minute budget. The DECISION RULE is in requant_timing.decide and docs/decisions/2026-12-12_requant_check2_preregistration.md (written before this run).
LABEL            = "requant_check2"
BUDGET_MIN       = 30
TINY_MODEL       = "Qwen/Qwen3-0.6B"
BASE_MODEL       = "Qwen/Qwen3-14B"
BASE_REVISION    = "40c069824f4251a91eefaf281ebe4c544efd3e18"
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"
LLMC_VERSION     = "0.15.0"
MIN_FREE_DISK_GB = 30
MIN_RAM_GB       = 20
CAPS_MIN         = {"a": 12, "b": 7, "c": 7, "d": 4}      # per-variant time caps (minutes); a variant that has not finished a layer by its cap is PROJECTED from what it showed
'''

C2 = r'''# CELL 2 - RESOURCES, torchao OUT OF THE WAY, CLONE, PINS, TOKEN, REPORT, THE 30-MINUTE WATCHDOG, HELPERS.
import hashlib, json, os, shutil, subprocess, sys, time, threading
T0 = time.time()
WORK = "/kaggle/working"; os.makedirs(WORK, exist_ok=True); OUTD = WORK + "/smoke_out"; os.makedirs(OUTD, exist_ok=True)
smi = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip().splitlines()
print("GPUs:", smi); assert len(smi) >= 2, "this notebook needs T4 x2"
def _ram_gb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemTotal"): return int(l.split()[1]) / 1e6
    except Exception: pass
    return None
RAM = _ram_gb(); BIG, tried = None, []
for cand in ("/tmp", "/kaggle/temp", "/kaggle/working", "/root"):
    try:
        os.makedirs(cand, exist_ok=True); free = shutil.disk_usage(cand).free / 1e9
    except Exception as e:
        tried.append((cand, str(e)[:60])); continue
    tried.append((cand, round(free, 1)))
    if BIG is None and free >= MIN_FREE_DISK_GB: BIG = cand
print("RAM total GB:", RAM, "| free disk GB by folder:", tried)
if RAM is None or RAM < MIN_RAM_GB or BIG is None:
    raise SystemExit("RESOURCES REFUSED before any download: RAM %s GB (need >= %s), free disk %s (need >= %s GB in one folder)." % (RAM, MIN_RAM_GB, tried, MIN_FREE_DISK_GB))
BIG = BIG + "/requant_check2"; os.makedirs(BIG, exist_ok=True)
# THE FIRST CHECK'S 2_tiny_merge FAILURE: Kaggle's default env has torchao 0.10.0, which transformers/peft refuse to import ("Found an incompatible version of torchao"). Uninstall it, then PROVE peft + transformers import.
subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], capture_output=True, text=True)
for pkg in ["peft", "huggingface_hub", "safetensors", "numpy", "uv"]:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=False)
_imp = subprocess.run([sys.executable, "-c", "import transformers, peft; from transformers import AutoModelForCausalLM; print('imports ok', transformers.__version__, peft.__version__)"], capture_output=True, text=True)
print("torchao removed; peft/transformers import check:", (_imp.stdout or _imp.stderr).strip()[-300:])
TORCHAO_OK = _imp.returncode == 0
REPO_DIR = WORK + "/AFRICA-GIANTS"
if not os.path.isdir(REPO_DIR): subprocess.run(["git", "clone", "--depth", "1", GIT_URL, REPO_DIR], check=True)
HEAD = subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
PINS = __PINS__
def _h(rel): return hashlib.sha256(open(os.path.join(REPO_DIR, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
bad = [(rel, _h(rel)[:12]) for rel, want in PINS.items() if _h(rel) != want]
assert not bad, "the clone differs from this notebook's pins (stale or newer clone): %s" % bad
print("repo HEAD", HEAD, "| files match the pins:", len(PINS))
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import vllm_env, llmc_env, requant_gpu as RG, requant_watch as RW, requant_timing as RT, requant_slice as RS, requant_calibration as RC, report_upload as RU
from kaggle_secrets import UserSecretsClient
_us, TOKEN, FOUND = UserSecretsClient(), None, None
for name in ("HF_TOKEN", "AFRICA_GIANTS"):
    try: TOKEN, FOUND = _us.get_secret(name), name; break
    except Exception: pass
assert TOKEN, "no Kaggle secret named HF_TOKEN or AFRICA_GIANTS is attached"
os.environ["HF_TOKEN"] = TOKEN; print("Hugging Face token found in the Kaggle secret named:", FOUND)
STAGES = ("1_tiny_merge", "1_tiny_quantize", "1_tiny_vllm_t4", "2_slice", "2a_awq_bf16_cpu", "2b_awq_fp16_cuda", "2c_gptq_fp16_cuda", "2d_rtn")
REPORT = {"label": LABEL, "repo_head": HEAD, "budget_min": BUDGET_MIN, "stages": {s: {"status": "NOT RUN"} for s in STAGES}, "versions": {}, "variants": {}, "tiny": {}, "notes": [], "torchao_import_ok": TORCHAO_OK}
STOP = {"stop": False, "why": None}
LOCK = threading.Lock()
def rec(stage, ok, detail="", secs=None):
    with LOCK:
        REPORT["stages"][stage] = {"status": "PASS" if ok else "FAIL", "detail": str(detail)[:700], "seconds": None if secs is None else round(secs)}
    print("[%5.1f min] %-20s %s %s" % ((time.time() - T0) / 60, stage, "PASS" if ok else "FAIL", str(detail)[:230]), flush=True)
def write_report():
    REPORT["wall_min"] = round((time.time() - T0) / 60, 1); REPORT["watchdog"] = {"fired": WD.fired, "where": WD.where, "stage_at_end": WD.stage}
    REPORT["all_pass"] = all(v["status"] == "PASS" for v in REPORT["stages"].values())
    RW.dump(OUTD + "/requant_check2_report.json", REPORT)
def upload():
    try:
        up = RU.upload_run(WORK, LABEL, TOKEN); print("uploaded %d files in ONE commit -> %s %s" % (up["n_files"], up["repo"], up["prefix"])); print("fetch it on the PC: python scripts/qwen17/fetch_run_report.py " + LABEL)
    except Exception as e:
        print("UPLOAD FAILED (the report is in /kaggle/working/smoke_out):", type(e).__name__, str(e)[:300])
def _fired(where): print("\n*** WATCHDOG: the %d-minute budget is spent while in stage %r. Every child process was killed. Report follows. ***" % (BUDGET_MIN, where), flush=True)
def _hard_stop(where):
    print("*** WATCHDOG HARD STOP: not finished 2 minutes after the limit (stuck in %r). Writing the report, uploading, leaving the kernel. ***" % where, flush=True)
    try: write_report(); upload()
    finally: os._exit(0)
WD = RW.Watchdog(BUDGET_MIN * 60, on_fire=_fired, on_hard_stop=_hard_stop); WD.start()
def run_child(cmd, log_name, env=None, timeout_s=None, cwd=WORK):
    lf = open(WORK + "/smoke_%s.log" % log_name, "w")
    p = WD.register(subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, env=dict(os.environ, **(env or {})), cwd=cwd, start_new_session=True))
    t = time.time()
    while p.poll() is None:
        if WD.fired or (timeout_s and time.time() - t > timeout_s): RW.kill_tree(p); return -9
        time.sleep(1)
    return p.returncode
def tail(log_name, n=500):
    try: return open(WORK + "/smoke_%s.log" % log_name, errors="replace").read()[-n:]
    except Exception: return ""
def readlog(log_name):
    try: return open(WORK + "/smoke_%s.log" % log_name, errors="replace").read()
    except Exception: return ""
'''

C3 = r'''# CELL 3 - ENVIRONMENTS (llmc with the torch build for the driver, vllm) built together, and the 2-LAYER SLICE of the real Qwen3-14B prepared in the background (only the shards that hold layers 0-1, the embedding and the head are downloaded).
WD.set_stage("setup")
t = time.time()
DRV = RG.parse_driver_cuda(subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout); BACKEND, BNOTE = RG.pick_backend(DRV)
print("driver CUDA:", DRV, "| torch backend:", BACKEND, "|", BNOTE); REPORT["versions"].update({"driver_cuda": DRV, "torch_backend": BACKEND})
assert BACKEND, BNOTE
SLICE = {"dir": BIG + "/slice14", "ready": False, "error": None, "cal": BIG + "/cal14.json", "seconds": None}
def prep_slice():
    t1 = time.time()
    try:
        from huggingface_hub import hf_hub_download, snapshot_download
        base = BIG + "/base14"
        idx = hf_hub_download(BASE_MODEL, "model.safetensors.index.json", revision=BASE_REVISION, token=TOKEN, local_dir=base)
        shards = RS.needed_shards(json.load(open(idx))["weight_map"]); print("slice needs shards:", shards)
        rc = run_child([sys.executable, "-c", "from huggingface_hub import snapshot_download as d; d(%r, revision=%r, local_dir=%r, allow_patterns=%r)" % (BASE_MODEL, BASE_REVISION, base, shards + ["*.json", "merges.txt", "vocab.json"])], "slice_download", timeout_s=600)
        assert rc == 0, "slice download exit %s: %s" % (rc, tail("slice_download", 300))
        rc = run_child([sys.executable, REPO_DIR + "/scripts/qwen17/requant_slice.py", "make", base, SLICE["dir"]], "slice_make", timeout_s=400)
        assert rc == 0, "slice make exit %s: %s" % (rc, tail("slice_make", 300))
        shutil.rmtree(base + "/.cache", ignore_errors=True)
        import glob
        TRAIN = next(iter(sorted(p for p in glob.glob("/kaggle/input/**/train.jsonl", recursive=True) if "qwen17" in p)), None)
        assert TRAIN, "attach the private dataset qwen17-full (train.jsonl)"
        CAL = json.load(open(REPO_DIR + "/eval/controls/requant_2026_12_10/calibration_ids.json"))
        assert hashlib.sha256(open(TRAIN, "rb").read().replace(b"\r\n", b"\n")).hexdigest() == CAL["train_sha256"], "the attached train.jsonl is not the one the calibration was pinned against"
        ids = set(CAL["ids"]); rows = {}
        for l in open(TRAIN, encoding="utf-8"):
            r = json.loads(l)
            if r["id"] in ids: rows[r["id"]] = r
        assert len(rows) == 256
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(SLICE["dir"])
        json.dump([RC.render(rows[i], lambda m: tok.apply_chat_template(m, tokenize=False, enable_thinking=False)) for i in CAL["ids"]], open(SLICE["cal"], "w", encoding="utf-8"), ensure_ascii=False)
        SLICE["ready"], SLICE["seconds"] = True, time.time() - t1
        rec("2_slice", True, "2-layer slice of Qwen3-14B (real weights of layers 0-1) + the 256 pinned calibration texts", time.time() - t1)
    except Exception as e:
        SLICE["error"] = "%s: %s" % (type(e).__name__, str(e)[:300]); rec("2_slice", False, SLICE["error"], time.time() - t1)
th_slice = threading.Thread(target=prep_slice); th_slice.start()
res = {}
VENV_V, VENV_L = BIG + "/venv_vllm", BIG + "/venv_llmc"
ths = [threading.Thread(target=lambda: res.__setitem__("v", vllm_env.preflight_and_install(VENV_V, VLLM_VERSION, log=lambda m: None))), threading.Thread(target=lambda: res.__setitem__("l", llmc_env.preflight_and_install(VENV_L, LLMC_VERSION, torch_backend=BACKEND, log=lambda m: None)))]
[x.start() for x in ths]
while any(x.is_alive() for x in ths) and not WD.fired: time.sleep(2)
ENV_V, ENV_L = res.get("v", {"ok": False, "error": "not finished"}), res.get("l", {"ok": False, "error": "not finished"})
print("envs built in %.1f min | vllm ok: %s | llmc ok: %s" % ((time.time() - t) / 60, ENV_V["ok"], ENV_L["ok"]))
if not (ENV_V["ok"] and ENV_L["ok"]): STOP.update(stop=True, why="env: %s %s" % (ENV_V.get("error"), ENV_L.get("error")))
REPORT["versions"].update({"vllm": ENV_V.get("installed_version"), "llmc": ENV_L.get("installed_version")})
'''

C4 = r'''# CELL 4 - THE VARIANT RUNNER, and GPU 0's chain (a, then c) started in a background thread as soon as the slice is ready. GPU 1 does the tiny end to end, then d and b.
WD.set_stage("2_variants")
VARIANTS = {"a": dict(stage="2a_awq_bf16_cpu", variant="awq", scheme="W4A16_ASYM", dtype="bf16", offload="cpu", gpu=0, kind="awq"),
            "b": dict(stage="2b_awq_fp16_cuda", variant="awq", scheme="W4A16_ASYM", dtype="fp16", offload="cuda", gpu=1, kind="awq"),
            "c": dict(stage="2c_gptq_fp16_cuda", variant="gptq", scheme="W4A16_ASYM", dtype="fp16", offload="cuda", gpu=0, kind="gptq"),
            "d": dict(stage="2d_rtn", variant="rtn", scheme="W4A16_ASYM", dtype="bf16", offload="cpu", gpu=1, kind="rtn")}
def run_variant(key):
    v = VARIANTS[key]; name = "variant_" + key; t = time.time(); cap = min(CAPS_MIN[key] * 60, max(60, WD.remaining_s() - 150))
    cfg = {"model_dir": SLICE["dir"], "variant": v["variant"], "scheme": v["scheme"], "dtype": v["dtype"], "offload": v["offload"], "calibration_json": SLICE["cal"], "num_samples": 256, "max_seq_length": 2048}
    json.dump(cfg, open(WORK + "/smoke_cfg_%s.json" % name, "w"))
    lf = open(WORK + "/smoke_%s.log" % name, "w")
    p = WD.register(subprocess.Popen([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_variant.py", WORK + "/smoke_cfg_%s.json" % name], stdout=lf, stderr=subprocess.STDOUT, start_new_session=True,
                                     env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(v["gpu"]), TOKENIZERS_PARALLELISM="false", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"), cwd=WORK))
    P = RW.Progress(); peak = 0; ended = None
    while True:
        log = readlog(name); P.feed(log)
        s = {i: m for i, m, u in RW.gpu_sample()}; peak = max(peak, s.get(v["gpu"], 0))
        rc = p.poll()
        done_layer = P.first_seen.get(3) is not None                      # subgraph 1 is the embedding, subgraph 2 is decoder layer 0: layer 0 is complete when subgraph 3 starts
        if rc is not None: ended = "exited"
        elif WD.fired: ended = "watchdog"
        elif v["kind"] in ("gptq",) and done_layer: ended = "layer_done"
        elif v["kind"] == "awq" and done_layer: ended = "layer_done"
        elif time.time() - t > cap: ended = "cap"
        if ended: break
        time.sleep(5)
    if p.poll() is None: RW.kill_tree(p)
    log = readlog(name); P.feed(log); fl = RT.flags(log)
    out = {"variant": v["variant"], "dtype": v["dtype"], "offload": v["offload"], "gpu": v["gpu"], "ended": ended, "exit_code": p.poll(), "run_s": round(time.time() - t), "gpu_peak_mem_mib": peak, "flags": fl, "cpu_lines": RG.log_shows_cpu(log)[:3]}
    layer_s, method = None, None
    if v["kind"] in ("gptq", "awq") and P.first_seen.get(2) and P.first_seen.get(3):
        layer_s, method = P.first_seen[3] - P.first_seen[2], "measured: one full decoder layer (subgraph 2 start to subgraph 3 start)"
    if layer_s is None and v["kind"] == "awq":
        pr = RT.project_awq_layer(log)
        if pr: layer_s, method = pr["seconds"], pr["method"]; out["per_mapping_s"] = pr["per_mapping"]
        g = RT.parse_grid(log); out["grid"] = [(m["name"].split("layers.")[-1], "%d/%d" % (m["n"], m["total"]), m["s_per_it"]) for m in g][:6]
    tm = [l for l in log.replace("\r", "\n").split("\n") if l.startswith("VARIANT_TIMING")]
    if layer_s is None and tm:
        q = float(tm[-1].split("quantize_s=")[1].split()[0]); layer_s, method = q / 2.0, "whole 2-layer run / 2 (includes the embedding and head: an upper bound per layer)"
    if layer_s is None and v["kind"] == "gptq": method = "not projected: layer 0 had not finished by the cap"
    out.update({"layer_seconds": None if layer_s is None else round(layer_s, 1), "method": method, "projected_full_40_layer_h": None if layer_s is None else round(RT.project_h(layer_s), 2)})
    if "nonfinite" in fl or "oom" in fl or (out["exit_code"] not in (0, None, -9) and ended == "exited"): out["problem"] = "flags %s, exit %s: %s" % (fl, out["exit_code"], log[-300:].replace("\n", " "))
    with LOCK: REPORT["variants"][key] = out
    ok = layer_s is not None and not (set(fl) & {"nonfinite", "oom"})
    rec(v["stage"], ok, "ended %s after %ss | %s | layer %s s | projected full 40-layer quantize: %s h | GPU%d peak %s MiB | flags %s | %s" % (ended, out["run_s"], method, out["layer_seconds"], out["projected_full_40_layer_h"], v["gpu"], peak, fl, out.get("problem", "")), time.time() - t)
    print("   projected full 40-layer quantize (%s): %s" % (v["stage"], ("%.2f h" % out["projected_full_40_layer_h"]) if out["projected_full_40_layer_h"] is not None else "not known"), flush=True)
def gpu0_chain():
    while not SLICE["ready"] and not SLICE["error"] and not WD.fired: time.sleep(2)
    if SLICE["ready"] and not WD.fired and not STOP["stop"]:
        run_variant("a")
        if not WD.fired and WD.remaining_s() > 240: run_variant("c")
th_gpu0 = threading.Thread(target=gpu0_chain)
if not STOP["stop"]: th_gpu0.start()
'''

C5 = r'''# CELL 5 - TINY END TO END (GPU 1) on Qwen3-0.6B: dummy LoRA merged as requant_merge.py does, W4A16 RTN quantize on the GPU, loaded in vLLM 0.33.0 ON THE T4, one reply, and WHICH KERNEL vLLM chose. Then d and b on GPU 1.
WD.set_stage("1_tiny")
TB, TA, TM = BIG + "/tiny_base", BIG + "/tiny_adapter", BIG + "/tiny_merged"
def tiny_quantize_and_load(scheme, tag):
    TQ = BIG + "/tiny_quant_" + tag; t = time.time()
    json.dump({"model_dir": TM, "variant": "rtn", "scheme": scheme, "dtype": "bf16", "offload": "cpu", "save_dir": TQ}, open(WORK + "/smoke_cfg_tiny_%s.json" % tag, "w"))
    rq = run_child([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_variant.py", WORK + "/smoke_cfg_tiny_%s.json" % tag], "tiny_quantize_" + tag, env={"CUDA_VISIBLE_DEVICES": "1", "TOKENIZERS_PARALLELISM": "false"}, timeout_s=300)
    import requant_quantize as RQ
    qok, qwhy = RQ.check_output(TQ) if rq == 0 else (False, "quantize exit %s: %s" % (rq, tail("tiny_quantize_" + tag, 300)))
    cpu = RG.log_shows_cpu(readlog("tiny_quantize_" + tag))
    rec("1_tiny_quantize", rq == 0 and qok and not cpu, "%s RTN on CUDA GPU 1 | %s | CPU lines %s" % (scheme, qwhy, cpu[:2]), time.time() - t)
    if not (rq == 0 and qok): return False, None
    t = time.time()
    rv = run_child([ENV_V["vpy"], REPO_DIR + "/scripts/qwen17/requant_tiny.py", "generate", TQ, OUTD + "/tiny_vllm_reply_%s.json" % tag], "vllm_tiny_" + tag, env={"CUDA_VISIBLE_DEVICES": "1", "TOKENIZERS_PARALLELISM": "false"}, timeout_s=300)
    lg = readlog("vllm_tiny_" + tag); kl = RT.kernel_lines(lg)
    try: rep = json.load(open(OUTD + "/tiny_vllm_reply_%s.json" % tag)); ok = rv == 0 and rep.get("n_tokens", 0) >= 1; d = "reply %r (%s tokens)" % (rep.get("text"), rep.get("n_tokens"))
    except Exception: ok, d = False, "vLLM exit %s: %s" % (rv, lg[-500:].replace("\n", " "))
    REPORT["tiny"][tag] = {"scheme": scheme, "vllm_ok": ok, "kernel_lines": kl, "detail": d}
    rec("1_tiny_vllm_t4", ok, "%s | KERNEL LINES: %s" % (d, kl[:3] or "none printed"), time.time() - t)
    print("   vLLM kernel chosen on the T4 for %s:" % scheme, kl or "(no kernel line found; see smoke_vllm_tiny_%s.log)" % tag)
    return ok, kl
if STOP["stop"] or WD.fired or not TORCHAO_OK:
    print("skipped:", STOP["why"] or ("watchdog" if WD.fired else "torchao import still broken"))
    if not TORCHAO_OK: rec("1_tiny_merge", False, "peft/transformers still do not import after removing torchao: " + (_imp.stderr or _imp.stdout)[-300:])
else:
    t = time.time()
    rc = run_child([sys.executable, "-c", "from huggingface_hub import snapshot_download as d; d(%r, local_dir=%r, allow_patterns=['*.safetensors','*.json','merges.txt','vocab.json'])" % (TINY_MODEL, TB)], "tiny_download", timeout_s=240)
    r1 = run_child([sys.executable, REPO_DIR + "/scripts/qwen17/requant_tiny.py", "make-adapter", TB, TA], "tiny_adapter", timeout_s=240) if rc == 0 else -1
    code = "import sys; sys.path.insert(0, %r); import requant_merge as RM; print(RM.merge_sharded(%r, %r, %r))" % (REPO_DIR + "/scripts/qwen17", TB, TA, TM)
    r2 = run_child([sys.executable, "-c", code], "tiny_merge", timeout_s=240) if r1 == 0 else -1
    mt = tail("tiny_merge", 600); ok_merge = r1 == 0 and r2 == 0 and "'adapter_pairs': 196" in mt and "'merged_weights': 196" in mt
    rec("1_tiny_merge", ok_merge, "download %s, adapter %s, merge %s: %s" % (rc, r1, r2, mt[-200:] if ok_merge else (tail("tiny_adapter", 300) + mt[-300:])), time.time() - t)
    if ok_merge:
        ok, kl = tiny_quantize_and_load("W4A16_ASYM", "asym")
        if not ok and WD.remaining_s() > 900:
            print("the ASYMMETRIC W4A16 checkpoint did not load on the T4: trying the SYMMETRIC W4A16 once (the finding either way)")
            tiny_quantize_and_load("W4A16", "sym")
'''

C6 = r'''# CELL 6 - GPU 1: d (RTN, no calibration) then b (AWQ fp16, activations offloaded to cuda). GPU 0's chain (a then c) runs in its thread meanwhile.
WD.set_stage("2_variants_gpu1")
while not SLICE["ready"] and not SLICE["error"] and not WD.fired: time.sleep(2)
if SLICE["ready"] and not WD.fired and not STOP["stop"]:
    for k in ("d", "b"):
        if WD.remaining_s() > 200: run_variant(k)
        else: print("skipped variant", k, ": not enough budget left")
'''

C7 = r'''# CELL 7 - THE DECISION (pre-registered rule), THE REPORT, THE UPLOAD (ONE commit; fetch: python scripts/qwen17/fetch_run_report.py requant_check2).
WD.set_stage("report")
th_gpu0.join(timeout=max(5, WD.remaining_s() - 60)) if th_gpu0.is_alive() else None
proj = {k: {"h": (REPORT["variants"].get(k) or {}).get("projected_full_40_layer_h"), "flags": (REPORT["variants"].get(k) or {}).get("flags", [])} for k in "abcd"}
CHOICE, WHY = RT.decide(proj); REPORT["decision"] = {"choice": CHOICE, "why": WHY, "projections_h": proj, "rule": "AWQ if its best eligible variant projects <= 3 h; else GPTQ if <= 3 h; else RTN (recorded before the run; final for v18 step 3)"}
write_report()
print("\n===== REQUANT CHECK 2 =====")
for k, v in REPORT["stages"].items(): print("%-20s %-8s %s" % (k, v["status"], (v.get("detail") or "")[:170]))
for k in "abcd": print("variant %s: projected full 40-layer quantize %s h | flags %s" % (k, proj[k]["h"], proj[k]["flags"]))
print("DECISION (pre-registered rule):", CHOICE, "|", WHY)
print("wall: %.1f min (budget %d) | watchdog fired: %s %s" % ((time.time() - T0) / 60, BUDGET_MIN, WD.fired, WD.where or ""))
upload(); WD.finish()
'''

CELLS = [C1, C2, C3, C4, C5, C6, C7]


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
