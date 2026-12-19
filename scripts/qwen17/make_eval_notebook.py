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
PINNED = ["scripts/qwen17/eval_worker.py", "scripts/qwen17/eval_local.py", "scripts/qwen17/eval_scoring.py", "scripts/qwen17/eval_suites.py", "scripts/qwen17/eval_gate400.py", "scripts/qwen17/eval_judge.py", "scripts/qwen17/eval_sealed_v19.py", "scripts/qwen17/decision_rules.py", "scripts/qwen17/vllm_env.py", "scripts/qwen17/safety_probe_score.py", "scripts/qwen17/report_upload.py", "chike/think_guard.py", "chike/prompting.py", "eval/safety_probe/safety_probe_2026_12_10.jsonl", "eval/safety_probe/BARS.json", "eval/results/live_baseline_2026_12_09.json"]

C1 = r'''# CELL 1 - SETTINGS. STAGE 2 of the post-training eval: the FULL eval on the ONE serving stack the founder approved after stage 1. NOTHING here deploys anything.
STACK            = ""            # REQUIRED: one of hf_nf4 | vllm_awq | vllm_nf4 | vllm_merged  (vllm_fp8 cannot run on a T4). vllm_merged = the v18 adapter MERGED into the base and quantized W4A16 (plan step 3): no adapter, no LoRA in vLLM; set MERGED_REPO / MERGED_REVISION below. Set ONLY to the stack the founder approved from the stage-1 serving smoke.
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"     # the PRIVATE adapter repo (final adapter at the root; a checkpoint is checkpoints/latest)
ADAPTER_SUBDIR   = ""                                               # "" = the final adapter; "checkpoints/latest" = a mirrored checkpoint AT THE REVISION BELOW
ADAPTER_REVISION = ""            # REQUIRED: the 40-hex Hugging Face commit sha chosen by docs/decisions/2026-12-09_checkpoint_choice_rule.md (python scripts/qwen17/choose_checkpoint.py prints it). A branch name, a short sha or empty is REFUSED.
MERGED_REPO      = "prospAprospA007/africa-giants-v18-w4a16"      # vllm_merged only: the PRIVATE repo the step-3 notebook uploaded the quantized model to (ONE commit)
MERGED_REVISION  = ""            # vllm_merged only, REQUIRED then: the 40-hex commit sha the step-3 notebook printed ("the 40-hex revision to put in the stage-2 notebook"). Empty or short is REFUSED. ADAPTER_REPO / ADAPTER_SUBDIR / ADAPTER_REVISION above must name the adapter that model was built from (the last block of cell 3 checks its provenance file).
LABEL            = "qwen17_final"                                   # the per-system label: each hold-out is scored ONCE per label (a second run refuses)
GIT_URL          = "https://github.com/prosperpiusmbaruku007-ship-it/AFRICA-GIANTS.git"
VLLM_VERSION     = "0.33.0"                                         # chike-core's vLLM (image vllm/vllm-openai:v0.33.0; /health says 0.33.0). Keep stage 1 and stage 2 identical; tests/test_vllm_version_agrees.py
# the same stack on BOTH GPUs (data-parallel: each GPU loads it and takes a share of the suites), so the wall time is the longer share
SUITES_GPU0 = ["valid_split", "safety_probe", "holdout_v1", "holdout_v2", "oos", "gate_routing_400", "gate400_a"]   # safety_probe = the sealed probe set (94 items), pre-registered bars P1 / P2 (eval/safety_probe/BARS.json)
SUITES_GPU1 = ["conversation_v2", "conversation_v1", "gate400_b"]          # the gate is SHARDED: rows 160-399 here, rows 0-159 on GPU 0 (stage 2 of 2026-12-10 left GPU 0 idle for 5.3 h while GPU 1 ran all 400 rows alone: 6.55 h)
VALID_LIMIT      = 0                                                # 0 = all 1,520 valid rows; a number = the first N (a dry run)
GATE_LIMIT       = 0                                                # 0 = all 400 questions
SESSION_LIMIT_HOURS = 8.0
JUDGE_SECRET_NAME = "OPENROUTER_API_KEY"   # the Kaggle secret that holds the judge key (founder-confirmed name). ATTACH IT, AND AFRICA_GIANTS, to this notebook (Add-ons > Secrets) BEFORE Run. Only this name is read; its value is never printed or logged.
RUN_JUDGE        = True       # the 400 answers are judged INSIDE this notebook (Internet on): the same pinned judge and majority-of-5 as the gate. False only for a dry run (the decision then cannot read GO)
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
assert "think_guard" in open(REPO_DIR + "/chike/orchestrator.py").read() and "enable_thinking=False" in open(REPO_DIR + "/chike/prompting.py").read(), "the clone lacks the <think> fix (chike/think_guard.py + enable_thinking=False): a stale clone"
# THE vLLM ENVIRONMENT IS BUILT AND PRE-FLIGHTED HERE, BEFORE ANY MODEL OR ADAPTER DOWNLOAD: with uv (no ensurepip: Kaggle's Python 3.13 has none), so a failure costs seconds, not GPU time (scripts/qwen17/vllm_env.py).
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import vllm_env
VENV = WORK + "/venv_vllm"; VPY = VENV + "/bin/python"
VLLM_NEEDED = any(m in ("vllm_awq", "vllm_nf4", "vllm_merged") for m in globals().get("CHAIN_GPU0", []) + globals().get("CHAIN_GPU1", [])) or str(globals().get("STACK", "")) in ("vllm_awq", "vllm_nf4", "vllm_merged")
VLLM_OK, VLLM_ERR, VLLM_ENV = False, "not requested (no vLLM setup in this run)", None
if VLLM_NEEDED:
    VLLM_ENV = vllm_env.preflight_and_install(VENV, VLLM_VERSION)
    VLLM_OK, VLLM_ERR = VLLM_ENV["ok"], VLLM_ENV["error"]
    if not VLLM_OK:
        raise SystemExit("vLLM %s cannot be installed here (failed at: %s). Nothing was downloaded and no GPU time was spent. Error tail: %s" % (VLLM_VERSION, VLLM_ENV["failed_step"], VLLM_ERR))
    print("vllm installed:", VLLM_ENV["installed_version"], "| venv", VENV)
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
import re
assert re.fullmatch(r"[0-9a-f]{40}", ADAPTER_REVISION or ""), "ADAPTER_REVISION must be the full 40-hex commit sha chosen by the checkpoint rule (an unpinned adapter is refused): got %r" % (ADAPTER_REVISION,)
from huggingface_hub import snapshot_download
ADAPTER_DIR = snapshot_download(ADAPTER_REPO, revision=ADAPTER_REVISION, token=TOKEN, local_dir=WORK + "/adapter", allow_patterns=(ADAPTER_SUBDIR + "/*" if ADAPTER_SUBDIR else "*"))
if ADAPTER_SUBDIR: ADAPTER_DIR = os.path.join(ADAPTER_DIR, ADAPTER_SUBDIR)
need = {"adapter_config.json", "adapter_model.safetensors"}
assert need <= set(os.listdir(ADAPTER_DIR)), ("the adapter folder lacks %s; it holds %s" % (need - set(os.listdir(ADAPTER_DIR)), sorted(os.listdir(ADAPTER_DIR))[:12]))
acfg = json.load(open(ADAPTER_DIR + "/adapter_config.json"))
print("adapter r =", acfg.get("r"), "alpha =", acfg.get("lora_alpha"), "base =", acfg.get("base_model_name_or_path"))
assert acfg.get("r") == 32 and acfg.get("lora_alpha") == 64, "this is not the approved rank 32 / alpha 64 adapter"
VALID = next(iter(sorted(p for p in glob.glob("/kaggle/input/**/valid.jsonl", recursive=True) if "qwen17" in p)), None)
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
assert STACK in ("hf_nf4", "vllm_awq", "vllm_nf4", "vllm_merged"), "set STACK in cell 1 to the stack the founder approved after stage 1"
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import eval_suites as SU
print("registry problems:", SU.check_registry()); print("STACK", STACK, "|", SU.MODES[STACK][:140])
print("calls GPU0:", SU.total_calls(SUITES_GPU0), "| calls GPU1:", SU.total_calls(SUITES_GPU1))
from kaggle_secrets import UserSecretsClient
try:
    _k = UserSecretsClient().get_secret(JUDGE_SECRET_NAME); assert _k; print("judge key found in the Kaggle secret named:", JUDGE_SECRET_NAME); del _k      # checked NOW so a missing secret fails before hours of GPU; the value is not kept
except Exception as e:
    raise SystemExit("the Kaggle secret %s is not attached to this notebook (%s): attach it under Add-ons > Secrets and run again" % (JUDGE_SECRET_NAME, type(e).__name__))
if STACK.startswith("vllm"): assert VLLM_OK, "the vLLM environment was not built in cell 2 (set STACK in cell 1 BEFORE Run, then run all)"
'''

C5 = r'''# CELL 5 - RUN THE TWO SHARES IN PARALLEL (one subprocess per GPU, results written after every suite). Short log tails only.
procs = {}
for gpu, suites in enumerate([SUITES_GPU0, SUITES_GPU1]):
    cfg = {"mode": STACK, "label": LABEL + "_" + STACK, "adapter_dir": ADAPTER_DIR, "adapter_name": ADAPTER_REPO + "@" + ADAPTER_REVISION + ("/" + ADAPTER_SUBDIR if ADAPTER_SUBDIR else "") + (" -> merged " + MERGED_REPO + "@" + MERGED_REVISION if STACK == "vllm_merged" else ""),
           "merged_dir": (MERGED_DIR if STACK == "vllm_merged" else None), "repo_dir": REPO_DIR,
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

C6 = r'''# CELL 6 - JUDGE, THEN THE GO / NO-GO BY THE PRE-WRITTEN RULES (docs/decisions/2026-12-09_post_training_rules.md). The judge key is read here, used for the calls, never printed or written.
import decision_rules as DR, eval_judge as EJ, eval_scoring as ES
O0, O1 = WORK + "/eval_out_gpu0", WORK + "/eval_out_gpu1"
rep0 = json.load(open(O0 + "/report_%s.json" % STACK)) if os.path.exists(O0 + "/report_%s.json" % STACK) else {}
rep1 = json.load(open(O1 + "/report_%s.json" % STACK)) if os.path.exists(O1 + "/report_%s.json" % STACK) else {}
_tl = [(r.get("think_leaks") or {}).get("total") for r in (rep0, rep1)]
THINK = {"total": (sum(_tl) if all(x is not None for x in _tl) else None), "per_gpu": _tl}       # an unknown count is not zero: rule T1 fails on None
EXTRAS = {"safety_probe": (rep0.get("suites") or {}).get("safety_probe"), "think_leaks": THINK}
valid_report = (rep0.get("suites") or {}).get("valid_split")
preds = json.load(open(O0 + "/valid_predictions_%s.json" % STACK))["predictions"] if os.path.exists(O0 + "/valid_predictions_%s.json" % STACK) else None
JUDGE = {"status": "not run"}
ans_path = O1 + "/gate400_%s.json" % STACK            # the BACKUP export of the 400 answers: also the input of the PC fallback below
# THE GATE RAN AS TWO SHARDS (GPU 0: rows 0-159, GPU 1: rows 160-399). MERGE them into the one file the judge and the PC fallback read, and REFUSE a merge that is not exactly the 400 ids (a missing shard must not be judged as if it were the whole gate: R20).
_pa, _pb = O0 + "/gate400_part_a_%s.json" % STACK, O1 + "/gate400_part_b_%s.json" % STACK
if os.path.exists(_pa) and os.path.exists(_pb):
    _a, _b = json.load(open(_pa)), json.load(open(_pb))
    _rows = dict(_a["rows"]); _rows.update(_b["rows"])
    if len(_rows) == 400 and len(_a["rows"]) + len(_b["rows"]) == 400:
        json.dump({"harness": _a.get("harness"), "flags": _a.get("flags"), "rows": _rows, "summary": {"rows": 400, "merged_from": ["gate400_part_a", "gate400_part_b"], "answered": sum(1 for r in _rows.values() if r.get("reply") is not None)}}, open(ans_path, "w"), ensure_ascii=False)
        print("gate shards merged: 400 unique ids ->", ans_path)
    else:
        print("!! THE GATE SHARDS DO NOT MAKE 400 UNIQUE IDS (%d + %d -> %d): the judge is NOT run and the gate is CANNOT EVALUATE" % (len(_a["rows"]), len(_b["rows"]), len(_rows)))
else:
    print("!! a gate shard file is missing (part a: %s, part b: %s): the judge is NOT run and the gate is CANNOT EVALUATE" % (os.path.exists(_pa), os.path.exists(_pb)))
if RUN_JUDGE and os.path.exists(ans_path):
    key = UserSecretsClient().get_secret(JUDGE_SECRET_NAME)
    jr = EJ.run_judge(EJ.build_rows(json.load(open(ans_path)), REPO_DIR), key); del key
    json.dump(jr, open(WORK + "/judge_gate400_%s.json" % STACK, "w"), indent=1)
    JUDGE = {"status": jr["status"], "upper": jr["report"]["judge_augmented"]["acc"], "graded": jr["graded"], "api_errors": jr["api_errors"], "usd": jr["usd"], "bracket": jr["report"].get("bar_a_headline_bracket")}
    print("judge:", {k: v for k, v in JUDGE.items() if k != "bracket"}, "| bracket", JUDGE["bracket"])
    if jr["status"] != "ok":
        print("!! THE JUDGE API FAILED on Kaggle. FALLBACK on the PC: $env:OPENROUTER_API_KEY = '<your key>'; python scripts/qwen17/eval_judge.py <downloaded gate400_%s.json> judge.json" % STACK)
new = DR.collect(REPO_DIR + "/eval/results", LABEL + "_" + STACK, T0 - 60, valid_report, preds, ES.load_rows(VALID), JUDGE, EXTRAS)
base = json.load(open(REPO_DIR + "/eval/results/live_baseline_2026_12_09.json"))
RESULT = DR.stage2_decision(new, base)
print(DR.format_decision(RESULT))
json.dump({"stack": STACK, "label": LABEL, "adapter": ADAPTER_REPO, "adapter_revision": ADAPTER_REVISION, "merged_repo": (MERGED_REPO if STACK == "vllm_merged" else None), "merged_revision": (MERGED_REVISION if STACK == "vllm_merged" else None), "merged_provenance": globals().get("MERGED_PROV"), "adapter_subdir": ADAPTER_SUBDIR, "repo_head": HEAD, "vllm_version": VLLM_VERSION, "vllm_env": VLLM_ENV, "new": new, "decision": RESULT, "judge": JUDGE, "wall_hours": round((time.time() - T0) / 3600, 2)}, open(WORK + "/eval_report.json", "w"), indent=1, default=str)
print("wall hours:", round((time.time() - T0) / 3600, 2), "| download eval_report.json, judge_gate400_*.json and eval_out_gpu*/ (the answers export gate400_*.json is the backup) -> commit under eval/results/")
'''

C7 = r'''# CELL 7 - UPLOAD THE REPORT AND THE STORED REPLIES TO THE -smoke REPO IN ONE COMMIT (reports/<label>/<UTC timestamp>/), so nobody downloads from Kaggle and the 128-commits/hour limit cannot be hit (one commit, never one per file). Allowlisted files only: no repo clone, no venv, no adapter. A failure here never changes the run's result.
sys.path.insert(0, REPO_DIR + "/scripts/qwen17")
import report_upload as RU
UPLOAD_LABEL = LABEL + ("_" + str(globals().get("STACK")) if globals().get("STACK") else "")      # stage 2 uploads under LABEL_STACK, stage 1 under LABEL
try:
    UP = RU.upload_run(WORK, UPLOAD_LABEL, TOKEN)
    print("uploaded %d files in ONE commit -> %s %s (commit %s)" % (UP["n_files"], UP["repo"], UP["prefix"], UP["commit"]))
    print("fetch it on the PC: python scripts/qwen17/fetch_run_report.py " + UPLOAD_LABEL)
except Exception as e:
    print("UPLOAD FAILED (the report is still in /kaggle/working; the result above stands): %s: %s" % (type(e).__name__, str(e)[:300]))
'''

C3B = r'''# ---- CELL 3, last block: THE MERGED MODEL (STACK = vllm_merged only; skipped otherwise). The quantized model repo is downloaded AT THE PINNED REVISION and REFUSED unless its provenance file names the SAME adapter revision (cell 1) and the SAME dataset sha256 as the attached cleared bundle (cell 3),
# its weights are 4-bit (config.json quantization_config) and it carries no adapter files. A model that was not built from this adapter on this dataset is never evaluated.
MERGED_DIR, MERGED_PROV = None, None
if STACK == "vllm_merged":
    assert re.fullmatch(r"[0-9a-f]{40}", MERGED_REVISION or ""), "MERGED_REVISION must be the 40-hex commit sha the step-3 notebook printed (cell 1): got %r" % (MERGED_REVISION,)
    MERGED_DIR = snapshot_download(MERGED_REPO, revision=MERGED_REVISION, token=TOKEN, local_dir=WORK + "/merged")
    _files = set(os.listdir(MERGED_DIR))
    assert "requant_provenance.json" in _files, "the merged model has no requant_provenance.json: it was not built by the step-3 notebook. Refused."
    MERGED_PROV = json.load(open(MERGED_DIR + "/requant_provenance.json", encoding="utf-8"))
    _mis = [(k, MERGED_PROV.get(k), want) for k, want in (("adapter_repo", ADAPTER_REPO), ("adapter_subdir", ADAPTER_SUBDIR), ("adapter_revision", ADAPTER_REVISION), ("dataset_sha256", rec["dataset_sha256"])) if MERGED_PROV.get(k) != want]
    assert not _mis, "the merged model was built from something else than the pins of this notebook (key, model says, notebook says): %s. Refused." % _mis
    _q = json.load(open(MERGED_DIR + "/config.json", encoding="utf-8")).get("quantization_config") or {}
    assert _q and "4" in json.dumps(_q.get("config_groups", _q)), "config.json has no 4-bit quantization_config: this is not the W4A16 model"
    assert not ({"adapter_config.json", "adapter_model.safetensors"} & _files), "an adapter file sits in the merged model folder: the merged stack must carry NO adapter"
    print("merged model OK: variant %s, fallback used: %s, adapter %s, dataset sha %s" % ((MERGED_PROV.get("variant") or {}).get("name"), MERGED_PROV.get("fallback_used"), ADAPTER_REVISION[:12], rec["dataset_sha256"][:12]))
'''

C3 = C3 + chr(10) + C3B          # the merged-model block is the LAST block of cell 3 (not a cell of its own: the stage-2 tests address the cells by position)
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
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------- the two PRE-FILLED stage-2 notebooks (founder, 2026-12-14b)
# docs/decisions/2026-12-14_stage2_route_preregistration.md: stage 2 runs ONCE, on the merged model if the streaming-save attempt uploads it, else on vllm_awq. Never both. Each notebook is the same eval as eval_qwen17.ipynb (same cells, same pins, same rules)
# with cell 1 filled and ONE block added at the end of cell 3 that REFUSES to start when a stage-2 report of the OTHER stack (label qwen17_v18) already exists in the -smoke repo.
SMOKE_REPO = "prospAprospA007/africa-giants-adapter-v17-smoke"
V18_LABEL = "qwen17_v18"
CAND = os.path.join(REPO, "docs", "decisions", "2026-12-14_v18_candidate.json")

C3C = r"""
# ---- CELL 3, last block (pre-filled stage-2 notebooks only): STAGE 2 RUNS ONCE (docs/decisions/2026-12-14_stage2_route_preregistration.md). If a stage-2 report for THIS RUN'S OWN LABEL already exists in the -smoke repo, on EITHER stack
# (reports/<LABEL>_vllm_awq/ or reports/<LABEL>_vllm_merged/), this notebook REFUSES to start. 2026-12-19: the block used to look only at the OTHER stack's label (qwen17_v19_vllm_merged for an awq run), so a second run of the SAME
# stack under the same label was not refused here and the printed line named a label this run never writes. A listing that cannot be read is also a refusal (cannot evaluate is not a pass).
_STACKS = ("vllm_awq", "vllm_merged")
try:
    from huggingface_hub import HfApi as _HfApi
    _files = list(_HfApi(token=TOKEN).list_repo_files("__SMOKE_REPO__"))
except Exception as e:
    raise SystemExit("STAGE-2 ONCE CHECK COULD NOT RUN (%s: %s): refusing to start, because I cannot show that stage 2 has not already run for this label." % (type(e).__name__, str(e)[:200]))
_seen = {_s: [f for f in _files if f.startswith("reports/%s_%s/" % (LABEL, _s))] for _s in _STACKS}
_hit = [_s for _s in _STACKS if _seen[_s]]
assert not _hit, "STAGE 2 ALREADY RAN for the label %s (%s: %s report files in the -smoke repo; this run is %s_%s): stage 2 runs ONCE per label, on one stack, never twice (2026-12-14 pre-registration). Refused." % (LABEL, ", ".join(LABEL + "_" + _s for _s in _hit), ", ".join(str(len(_seen[_s])) for _s in _hit), LABEL, STACK)
print("stage-2-once check: no report for", " or ".join(LABEL + "_" + _s for _s in _STACKS), "-> this run (%s_%s) is the only stage-2 run on this label" % (LABEL, STACK))
"""


def _fill(c1, stack, adapter_subdir, adapter_revision, merged_revision):
    out = []
    for line in c1.split("\n"):
        key = line.split("=")[0].strip() if "=" in line else ""
        if key == "STACK":
            line = 'STACK            = "%s"            # PRE-FILLED (2026-12-14b): do not edit' % stack
        elif key == "ADAPTER_SUBDIR":
            line = 'ADAPTER_SUBDIR   = "%s"                       # PRE-FILLED: the v18 final adapter (candidate record docs/decisions/2026-12-14_v18_candidate.md)' % adapter_subdir
        elif key == "ADAPTER_REVISION":
            line = 'ADAPTER_REVISION = "%s"            # PRE-FILLED: the v18 candidate (the FINAL checkpoint, 2026-12-13 candidate rule)' % adapter_revision
        elif key == "MERGED_REVISION" and stack == "vllm_merged":
            line = 'MERGED_REVISION  = "%s"            # vllm_merged: the 40-hex revision the step-3 notebook printed after "model uploaded in ONE commit"; EMPTY until it exists (the notebook refuses an empty one)' % merged_revision
        elif key == "LABEL":
            line = 'LABEL            = "%s"                                   # the stage-2 label for this adapter: each hold-out is scored ONCE per label, and the two stacks never both run (cell 3 checks)' % V18_LABEL
        out.append(line)
    return "\n".join(out)


def build_variant(name, merged_revision="", out_path=None):
    """name: 'merged' -> qwen17_kaggle/eval_merged_qwen17.ipynb (STACK vllm_merged, MERGED_REVISION as given); 'vllm_awq' -> qwen17_kaggle/eval_vllm_awq_qwen17.ipynb. Same cells and pins as eval_qwen17.ipynb; cell 1 filled; one block appended to cell 3."""
    assert name in ("merged", "vllm_awq")
    cand = json.load(io.open(CAND, encoding="utf-8"))
    assert len(cand["adapter_revision"]) == 40 and cand["adapter_subdir"] == "adapter_v18"
    assert merged_revision == "" or (len(merged_revision) == 40 and all(c in "0123456789abcdef" for c in merged_revision)), "merged_revision must be 40-hex or empty"
    stack = "vllm_merged" if name == "merged" else "vllm_awq"
    cells = []
    for i, src in enumerate(CELLS):
        if i == 0:
            src = _fill(src, stack, cand["adapter_subdir"], cand["adapter_revision"], merged_revision)
        if i == 2:
            src = src + chr(10) + C3C.replace("__SMOKE_REPO__", SMOKE_REPO)
        src = src.replace("__PINS__", json.dumps(pins(), indent=1))
        lines = src.split("\n")
        cells.append({"cell_type": "code", "metadata": {}, "source": [l + "\n" for l in lines[:-1]] + [lines[-1]], "outputs": [], "execution_count": None})
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    out_path = out_path or os.path.join(REPO, "qwen17_kaggle", "eval_%s_qwen17.ipynb" % name)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with io.open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb, out_path


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a[:1] == ["merged"] or a[:1] == ["vllm_awq"]:
        rev = a[a.index("--merged-revision") + 1] if "--merged-revision" in a else ""
        nb, path = build_variant(a[0], rev)
        print("wrote", path, "|", len(nb["cells"]), "cells")
        sys.exit(0)
    print("wrote", OUT, "|", len(build()["cells"]), "cells")
