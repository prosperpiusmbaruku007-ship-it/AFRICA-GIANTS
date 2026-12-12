# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/requant_check_qwen17.ipynb: the requant PIPELINE CHECK (founder, 2026-12-12). It evaluates NOTHING. It measures (1) that torch sees the Kaggle GPUs in the llmc venv and the vllm venv with a CUDA build the driver can run,
(2) that the REAL pipeline runs end to end on a tiny model (Qwen3-0.6B: dummy LoRA merge, the exact quantize recipe on CUDA, vLLM 0.33.0 load and one reply), and (3) how long the real Qwen3-14B quantize takes (layers 1-2 timed, projection printed, then killed).
HARD 30-minute budget: a watchdog thread kills every child process at the limit and, if the notebook is still stuck two minutes later, writes the report, uploads it and leaves the kernel. T4 x2, Internet on, secret AFRICA_GIANTS, the private dataset qwen17-full attached (train.jsonl for the calibration texts).
    python scripts/qwen17/make_requant_check_notebook.py"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M  # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "requant_check_qwen17.ipynb")
PINNED = ["scripts/qwen17/" + f for f in ("requant_quantize.py", "requant_merge.py", "requant_calibration.py", "requant_gpu.py", "requant_watch.py", "requant_tiny.py", "llmc_env.py", "vllm_env.py", "report_upload.py")] + [
    "eval/controls/requant_2026_12_10/calibration_ids.json"]

C1 = r'''# CELL 1 - SETTINGS. REQUANT PIPELINE CHECK: evaluates nothing, deploys nothing. HARD 30-minute budget.
LABEL            = "requant_check"
BUDGET_MIN       = 30
TINY_MODEL       = "Qwen/Qwen3-0.6B"
BASE_MODEL       = "Qwen/Qwen3-14B"
BASE_REVISION    = "40c069824f4251a91eefaf281ebe4c544efd3e18"       # the same base the adapter was trained on
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"
LLMC_VERSION     = "0.15.0"
MIN_FREE_DISK_GB = 45        # the 14B base is 29.5 GB; the envs and the tiny model need the rest
MIN_RAM_GB       = 20
MIN_STAGE3_MIN   = 8         # do not start the real-model timing with less than this left
'''

C2 = r'''# CELL 2 - RESOURCES, CLONE, PINS, TOKEN, THE REPORT AND THE 30-MINUTE WATCHDOG (nothing is downloaded before the resources are checked).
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
    raise SystemExit("RESOURCES REFUSED before any download: RAM %s GB (need >= %s), free disk %s (need >= %s GB in one folder). Nothing was downloaded." % (RAM, MIN_RAM_GB, tried, MIN_FREE_DISK_GB))
BIG = BIG + "/requant_check"; os.makedirs(BIG, exist_ok=True)
for pkg in ["peft", "huggingface_hub", "safetensors", "numpy", "uv"]:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=False)
REPO_DIR = WORK + "/AFRICA-GIANTS"
if not os.path.isdir(REPO_DIR): subprocess.run(["git", "clone", "--depth", "1", GIT_URL, REPO_DIR], check=True)
HEAD = subprocess.run(["git", "-C", REPO_DIR, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
PINS = __PINS__
bad = [(rel, hashlib.sha256(open(os.path.join(REPO_DIR, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()[:12]) for rel, want in PINS.items() if hashlib.sha256(open(os.path.join(REPO_DIR, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() != want]
assert not bad, "the clone differs from this notebook's pins (stale or newer clone): %s" % bad
print("repo HEAD", HEAD, "| files match the pins:", len(PINS))
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import vllm_env, llmc_env, requant_gpu as RG, requant_watch as RW, requant_quantize as RQ, requant_merge as RM, report_upload as RU
from kaggle_secrets import UserSecretsClient
_us, TOKEN, FOUND = UserSecretsClient(), None, None
for name in ("HF_TOKEN", "AFRICA_GIANTS"):
    try: TOKEN, FOUND = _us.get_secret(name), name; break
    except Exception: pass
assert TOKEN, "no Kaggle secret named HF_TOKEN or AFRICA_GIANTS is attached"
os.environ["HF_TOKEN"] = TOKEN; print("Hugging Face token found in the Kaggle secret named:", FOUND)
REPORT = {"label": LABEL, "repo_head": HEAD, "budget_min": BUDGET_MIN, "stages": {s: {"status": "NOT RUN"} for s in ("1_gpu_llmc", "1_gpu_vllm", "2_tiny_download", "2_tiny_merge", "2_tiny_quantize_cuda", "2_tiny_vllm", "3_real_download", "3_real_timing")}, "versions": {}, "notes": []}
STOP = {"stop": False, "why": None}
def rec(stage, ok, detail="", secs=None):
    REPORT["stages"][stage] = {"status": "PASS" if ok else "FAIL", "detail": str(detail)[:600], "seconds": None if secs is None else round(secs)}
    print("[%5.1f min] %-22s %s %s" % ((time.time() - T0) / 60, stage, "PASS" if ok else "FAIL", str(detail)[:200]), flush=True)
def write_report():
    REPORT["wall_min"] = round((time.time() - T0) / 60, 1); REPORT["watchdog"] = {"fired": WD.fired, "where": WD.where, "stage_at_end": WD.stage}
    REPORT["all_pass"] = all(v["status"] == "PASS" for v in REPORT["stages"].values())
    RW.dump(OUTD + "/requant_check_report.json", REPORT)
def upload():
    try:
        up = RU.upload_run(WORK, LABEL, TOKEN); print("uploaded %d files in ONE commit -> %s %s" % (up["n_files"], up["repo"], up["prefix"])); print("fetch it on the PC: python scripts/qwen17/fetch_run_report.py " + LABEL)
    except Exception as e:
        print("UPLOAD FAILED (the report is in /kaggle/working/smoke_out):", type(e).__name__, str(e)[:300])
def _fired(where):
    print("\n*** WATCHDOG: the %d-minute budget is spent while in stage %r. Every child process was killed. Report follows. ***" % (BUDGET_MIN, where), flush=True)
def _hard_stop(where):
    print("*** WATCHDOG HARD STOP: the notebook did not finish 2 minutes after the limit (stuck in %r). Writing the report, uploading, leaving the kernel. ***" % where, flush=True)
    try: write_report(); upload()
    finally: os._exit(0)
WD = RW.Watchdog(BUDGET_MIN * 60, on_fire=_fired, on_hard_stop=_hard_stop); WD.start()
def run_child(cmd, log_name, env=None, timeout_s=None, cwd=WORK):
    """Run a child in its own session (the watchdog kills the whole tree); returns the exit code, or -9 when the watchdog or the timeout ended it. Output goes to smoke_<log_name>.log."""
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
'''

C3 = r'''# CELL 3 - STAGE 1 (~3-6 min): THE GPU CHECK. Driver, the torch wheel built for a CUDA the driver can run, then in BOTH venvs with the GPUs visible: torch.cuda.is_available(), device is a T4, an fp16 matmul on cuda:0. Fail = stop. The 14B base download starts in the background meanwhile.
WD.set_stage("1_gpu")
t = time.time()
smi_txt = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
DRV = RG.parse_driver_cuda(smi_txt); BACKEND, BNOTE = RG.pick_backend(DRV)
print("driver CUDA:", DRV, "| torch backend:", BACKEND, "|", BNOTE); REPORT["versions"].update({"driver_cuda": DRV, "torch_backend": BACKEND, "backend_note": BNOTE, "nvidia_smi_header": smi_txt.splitlines()[2:4]})
if BACKEND is None:
    STOP.update(stop=True, why=BNOTE); rec("1_gpu_llmc", False, BNOTE); rec("1_gpu_vllm", False, "not reached: " + BNOTE)
else:
    BASE14 = BIG + "/base14"
    DL = WD.register(subprocess.Popen([sys.executable, "-c", "from huggingface_hub import snapshot_download as d; d(%r, revision=%r, local_dir=%r, allow_patterns=['*.safetensors','*.json','merges.txt','vocab.json']); print('DONE')" % (BASE_MODEL, BASE_REVISION, BASE14)],
                                       stdout=open(WORK + "/smoke_download14b.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)); DL_T0 = time.time()
    res = {}
    def _mk(key, fn):
        def go(): res[key] = fn()
        th = threading.Thread(target=go); th.start(); return th
    VENV_V, VENV_L = BIG + "/venv_vllm", BIG + "/venv_llmc"
    th = [_mk("v", lambda: vllm_env.preflight_and_install(VENV_V, VLLM_VERSION, log=lambda m: None)), _mk("l", lambda: llmc_env.preflight_and_install(VENV_L, LLMC_VERSION, torch_backend=BACKEND, log=lambda m: None))]
    while any(x.is_alive() for x in th) and not WD.fired: time.sleep(2)
    ENV_V, ENV_L = res.get("v", {"ok": False, "error": "not finished"}), res.get("l", {"ok": False, "error": "not finished"})
    print("envs built in %.1f min | vllm ok: %s | llmc ok: %s" % ((time.time() - t) / 60, ENV_V["ok"], ENV_L["ok"]))
    for key, env, nm in (("1_gpu_llmc", ENV_L, "llmc"), ("1_gpu_vllm", ENV_V, "vllm")):
        if not env["ok"]:
            rec(key, False, "venv failed at %s: %s" % (env.get("failed_step"), env.get("error"))); STOP.update(stop=True, why="%s venv" % nm); continue
        p = subprocess.run([env["vpy"], REPO_DIR + "/scripts/qwen17/requant_gpu.py", "--check"], capture_output=True, text=True)
        try: d = json.loads((p.stdout or "").strip().splitlines()[-1])
        except Exception: d = {"problems": ["no result: " + ((p.stderr or "") + (p.stdout or ""))[-300:]]}
        REPORT["versions"][nm] = {"installed": env.get("installed_version"), "torch": d.get("torch"), "torch_cuda": d.get("torch_cuda"), "devices": d.get("devices"), "driver_cuda": d.get("driver_cuda")}
        print(nm, "->", json.dumps({k: d.get(k) for k in ("torch", "torch_cuda", "cuda_available", "devices", "matmul_ok", "problems")}))
        rec(key, not d["problems"], "torch %s CUDA %s, driver CUDA %s, devices %s; problems: %s" % (d.get("torch"), d.get("torch_cuda"), d.get("driver_cuda"), d.get("devices"), d["problems"]), time.time() - t)
        if d["problems"]: STOP.update(stop=True, why="%s GPU check failed: %s" % (nm, d["problems"]))
    if not STOP["stop"]:
        rp = subprocess.run([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_quantize.py", "--preflight-recipe"], capture_output=True, text=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
        print("recipe pre-flight:", rp.returncode, (rp.stdout or "").strip()[-200:]); REPORT["notes"].append("recipe pre-flight exit %s: %s" % (rp.returncode, (rp.stdout or rp.stderr or "").strip()[-200:]))
        if rp.returncode != 0: STOP.update(stop=True, why="recipe pre-flight failed")
print("STOP:", STOP)
'''

C4 = r'''# CELL 4 - STAGE 2 (~10 min): TINY END TO END on Qwen3-0.6B. Dummy LoRA -> merge exactly as requant_merge.py -> the EXACT recipe (AWQModifier from transform.awq + QuantizationModifier W4A16_ASYM, sequential, CPU offload) on CUDA -> vLLM 0.33.0 loads it and replies. PASS/FAIL per stage.
WD.set_stage("2_tiny")
if STOP["stop"] or WD.fired:
    print("skipped:", STOP["why"] or "watchdog")
else:
    TB, TA, TM, TQ = BIG + "/tiny_base", BIG + "/tiny_adapter", BIG + "/tiny_merged", BIG + "/tiny_quant"
    t = time.time()
    rc = run_child([sys.executable, "-c", "from huggingface_hub import snapshot_download as d; d(%r, local_dir=%r, allow_patterns=['*.safetensors','*.json','merges.txt','vocab.json'])" % (TINY_MODEL, TB)], "tiny_download", timeout_s=240)
    rec("2_tiny_download", rc == 0 and os.path.isdir(TB), "exit %s %s" % (rc, tail("tiny_download", 200) if rc else ""), time.time() - t)
    ok_merge = False
    if rc == 0:
        t = time.time()
        r1 = run_child([sys.executable, REPO_DIR + "/scripts/qwen17/requant_tiny.py", "make-adapter", TB, TA], "tiny_adapter", timeout_s=240)
        code = "import sys; sys.path.insert(0, %r); import requant_merge as RM; print(RM.merge_sharded(%r, %r, %r))" % (REPO_DIR + "/scripts/qwen17", TB, TA, TM)
        r2 = run_child([sys.executable, "-c", code], "tiny_merge", timeout_s=240) if r1 == 0 else -1
        mt = tail("tiny_merge", 600); ok_merge = (r1 == 0 and r2 == 0 and "'adapter_pairs': 196" in mt and "'merged_weights': 196" in mt)
        rec("2_tiny_merge", ok_merge, "adapter exit %s, merge exit %s: %s" % (r1, r2, (tail("tiny_adapter", 200) if r1 else mt[-300:])), time.time() - t)
    if ok_merge:
        t = time.time()
        r3 = run_child([sys.executable, REPO_DIR + "/scripts/qwen17/requant_tiny.py", "calibration", TB, BIG + "/tiny_cal.json", "32"], "tiny_calibration", timeout_s=120)
        json.dump({"merged_dir": TM, "out_dir": TQ, "calibration_json": BIG + "/tiny_cal.json", "num_samples": 32, "max_seq_length": 512, "require_cuda": True}, open(WORK + "/smoke_cfg_tiny_quantize.json", "w"))
        lf = open(WORK + "/smoke_quantize_tiny.log", "w")
        qp = WD.register(subprocess.Popen([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_quantize.py", WORK + "/smoke_cfg_tiny_quantize.json"], stdout=lf, stderr=subprocess.STDOUT, start_new_session=True,
                                          env=dict(os.environ, CUDA_VISIBLE_DEVICES="0", TOKENIZERS_PARALLELISM="false", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"), cwd=WORK))
        base0 = (RW.gpu_sample() or [(0, 0, 0)])[0]; peak_mem, peak_util = 0, 0
        while qp.poll() is None and not WD.fired and time.time() - t < 420:
            s = {i: (m, u) for i, m, u in RW.gpu_sample()}; m0, u0 = s.get(0, (0, 0)); peak_mem, peak_util = max(peak_mem, m0), max(peak_util, u0); time.sleep(1)
        if qp.poll() is None: RW.kill_tree(qp)
        log = tail("quantize_tiny", 100000); cpu = RG.log_shows_cpu(log); qok, qwhy = RQ.check_output(TQ)
        on_cuda = (not cpu) and peak_mem > base0[1] + 100
        REPORT["tiny_quantize"] = {"exit": qp.returncode, "seconds": round(time.time() - t), "peak_gpu0_mem_mib": peak_mem, "baseline_gpu0_mem_mib": base0[1], "peak_gpu0_util": peak_util, "cpu_lines": cpu[:5], "check_output": qwhy}
        rec("2_tiny_quantize_cuda", qp.returncode == 0 and qok and on_cuda, "exit %s | output: %s | GPU0 memory %s -> %s MiB, peak util %s%% | 'No accelerator' lines: %s | log tail: %s" % (qp.returncode, qwhy, base0[1], peak_mem, peak_util, cpu[:2], "" if qp.returncode == 0 else log[-300:]), time.time() - t)
        if qp.returncode == 0 and qok:
            VG = WD.register(subprocess.Popen([ENV_V["vpy"], REPO_DIR + "/scripts/qwen17/requant_tiny.py", "generate", TQ, OUTD + "/tiny_vllm_reply.json"], stdout=open(WORK + "/smoke_vllm_tiny.log", "w"), stderr=subprocess.STDOUT,
                                               env=dict(os.environ, CUDA_VISIBLE_DEVICES="1", TOKENIZERS_PARALLELISM="false"), cwd=WORK, start_new_session=True)); VG_T0 = time.time()
            print("vLLM tiny load started in the background on GPU 1 (the real-model timing runs on GPU 0 meanwhile)")
'''

C5 = r'''# CELL 5 - STAGE 3 (~10-15 min): THE REAL MODEL'S TIMING. Qwen3-14B base (no merge), the real calibration settings (256 pinned texts, 2048 tokens, sequential, CPU offload, GPU 0); stream per-layer progress; time layers 1-2; print the projection; kill it. Evaluates nothing.
WD.set_stage("3_real")
PROJ = None
if STOP["stop"] or WD.fired or "BASE14" not in globals():
    print("skipped:", STOP["why"] or "watchdog")
else:
    t = time.time()
    while DL.poll() is None and not WD.fired: time.sleep(3)
    dl_ok = DL.returncode == 0
    rec("3_real_download", dl_ok and os.path.exists(BASE14 + "/config.json"), "exit %s after %.1f min; %s" % (DL.returncode, (time.time() - DL_T0) / 60, open(WORK + "/smoke_download14b.log", errors="replace").read()[-150:]), time.time() - DL_T0)
    left = WD.remaining_s() / 60
    if not dl_ok or WD.fired: print("the 14B base is not there: stage 3 cannot run")
    elif left < MIN_STAGE3_MIN:
        REPORT["stages"]["3_real_timing"] = {"status": "FAIL", "detail": "only %.1f min of the budget were left after the download (need %d): not started" % (left, MIN_STAGE3_MIN)}; print(REPORT["stages"]["3_real_timing"]["detail"])
    else:
        import glob, requant_calibration as RC
        TRAIN = next(iter(sorted(p for p in glob.glob("/kaggle/input/**/train.jsonl", recursive=True) if "qwen17" in p)), None)
        assert TRAIN, "attach the private dataset qwen17-full (train.jsonl): the calibration texts come from it"
        CAL = json.load(open(REPO_DIR + "/eval/controls/requant_2026_12_10/calibration_ids.json"))
        th = hashlib.sha256(open(TRAIN, "rb").read().replace(b"\r\n", b"\n")).hexdigest()
        assert th == CAL["train_sha256"], "the attached train.jsonl is not the one the calibration was pinned against (%s vs %s)" % (th[:12], CAL["train_sha256"][:12])
        ids = set(CAL["ids"]); rows = {}
        for l in open(TRAIN, encoding="utf-8"):
            r = json.loads(l)
            if r["id"] in ids: rows[r["id"]] = r
        assert len(rows) == 256, len(rows)
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(BASE14)
        TEXTS = [RC.render(rows[i], lambda m: tok.apply_chat_template(m, tokenize=False, enable_thinking=False)) for i in CAL["ids"]]
        json.dump(TEXTS, open(BIG + "/cal14.json", "w", encoding="utf-8"), ensure_ascii=False)
        json.dump({"merged_dir": BASE14, "out_dir": BIG + "/q14", "calibration_json": BIG + "/cal14.json", "num_samples": 256, "max_seq_length": 2048, "require_cuda": True}, open(WORK + "/smoke_cfg_real_quantize.json", "w"))
        lf = open(WORK + "/smoke_quantize_real.log", "w")
        qp = WD.register(subprocess.Popen([ENV_L["vpy"], REPO_DIR + "/scripts/qwen17/requant_quantize.py", WORK + "/smoke_cfg_real_quantize.json"], stdout=lf, stderr=subprocess.STDOUT, start_new_session=True,
                                          env=dict(os.environ, CUDA_VISIBLE_DEVICES="0", TOKENIZERS_PARALLELISM="false", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"), cwd=WORK))
        t = time.time(); gpu_peaks = {"mem": 0, "util": 0}
        def _log():
            s = {i: (m, u) for i, m, u in RW.gpu_sample()}; m0, u0 = s.get(0, (0, 0)); gpu_peaks["mem"], gpu_peaks["util"] = max(gpu_peaks["mem"], m0), max(gpu_peaks["util"], u0)
            return open(WORK + "/smoke_quantize_real.log", errors="replace").read()
        M = RW.monitor(qp.poll, lambda: RW.kill_tree(qp), _log, max_idle_s=10 * 60, stop_after_projection=True, no_marker_grace_s=max(60, WD.remaining_s() - 60), every_s=5, stop_flag=lambda: WD.fired)
        full = open(WORK + "/smoke_quantize_real.log", errors="replace").read(); cpu = RG.log_shows_cpu(full)
        M.update({"gpu0_peak_mem_mib": gpu_peaks["mem"], "gpu0_peak_util": gpu_peaks["util"], "cpu_lines": cpu[:5], "seconds": round(time.time() - t)})
        PROJ = M["projected_total_h"]; REPORT["real_quantize"] = M
        ok = PROJ is not None and not cpu
        print("projected full quantize: %s" % (("%.2f h" % PROJ) if PROJ is not None else "NOT KNOWN (%s)" % M["ended"]))
        rec("3_real_timing", ok, "ended: %s | layers started %s/%s | s per layer %s | GPU0 peak %s MiB, util %s%% | 'No accelerator' lines: %s | %s" % (M["ended"], M["layers_started"], M["total_layers"], M["seconds_per_layer"], gpu_peaks["mem"], gpu_peaks["util"], cpu[:2], "" if ok else M["log_tail"][-300:]), time.time() - t)
'''

C6 = r'''# CELL 6 - THE tiny vLLM RESULT, THE REPORT, THE UPLOAD (ONE commit to the -smoke repo; fetch: python scripts/qwen17/fetch_run_report.py requant_check).
WD.set_stage("report")
if "VG" in globals():
    while VG.poll() is None and not WD.fired and time.time() - VG_T0 < 420: time.sleep(2)
    if VG.poll() is None: RW.kill_tree(VG)
    try: rep = json.load(open(OUTD + "/tiny_vllm_reply.json")); ok = VG.returncode == 0 and rep.get("n_tokens", 0) >= 1; d = "reply %r (%s tokens; a dummy-LoRA 0.6B may say nonsense, only that it answers matters)" % (rep.get("text"), rep.get("n_tokens"))
    except Exception: ok, d = False, "vLLM exit %s: %s" % (VG.returncode, tail("vllm_tiny", 400))
    rec("2_tiny_vllm", ok, d, time.time() - VG_T0)
write_report()
print("\n===== REQUANT PIPELINE CHECK =====")
for k, v in REPORT["stages"].items(): print("%-24s %-8s %s" % (k, v["status"], (v.get("detail") or "")[:150]))
print("projected full quantize:", ("%.2f h" % PROJ) if PROJ is not None else "not known")
print("wall: %.1f min (budget %d) | watchdog fired: %s %s" % ((time.time() - T0) / 60, BUDGET_MIN, WD.fired, WD.where or ""))
upload(); WD.finish()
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
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


if __name__ == "__main__":
    print("wrote", OUT, "|", len(build()["cells"]), "cells")
