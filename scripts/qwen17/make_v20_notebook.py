# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/eval_vllm_awq_v20_qwen17.ipynb: THE v20 STAGE-2 NOTEBOOK (founder, SIGNED 2026-12-22: docs/decisions/2026-12-22_stage2_v20_preregistration.md). BUILT AND TESTED, NOT RUN. Derived from `make_v19_notebook.py` / the base
`make_eval_notebook.py` cells (cells 4-7's machinery is the base's, unchanged except for the swaps below, each of which must match its base text exactly once).

ONE stage-2 run, on `vllm_awq` (decision A), one run per label, no merged model, with:
  * the v20 adapter pinned by its Hugging Face commit and its WEIGHTS sha256 (`adapter_model.safetensors`), BOTH PINNED below (2026-12-23, from the training upload): **THIS GENERATOR REFUSES TO EMIT A NOTEBOOK unless both are well-formed 40-hex / 64-hex** (the 40-hex commit of
    `prospAprospA007/africa-giants-adapter-v20`, subfolder `adapter_v20`, and the sha256 of its weights). An unpinned adapter can never reach Kaggle;
  * the 383-row R15 index pinned by BOTH file shas (text 41d99e93..., embeddings 4578f20f...), the parsed-rows digest (7ab9d15b...), the row count, and the HF dataset commit of the regen (8a50652257...; a provenance string, printed);
  * both sealed v20 files downloaded at run time with the AFRICA_GIANTS secret, sha256-checked before a row is parsed, kept OUTSIDE /kaggle/working, never printed (answers a8dc5cca..., safety afbb9314...);
  * tier 2 (the W5 classifier at its pinned HF commit and artifact sha256, tau from the signed record) loaded in the notebook's CPU step; if it refuses, the report says tier 2 is NOT in the measured system and the v19 safety bars stay blocking;
  * the decision made by `stage2_v20_report.evaluate`, which READS `decision_rules_v20.STAGE2_V20` (a missing value FAILS its rule).
    python scripts/qwen17/make_v20_notebook.py          # refuses unless ADAPTER_REVISION and ADAPTER_WEIGHTS_SHA256 are well-formed"""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M      # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_qwen17.ipynb")

LABEL = "qwen17_v20"
ADAPTER_REPO = "prospAprospA007/africa-giants-adapter-v20"      # the NEW private repo of the training cell (founder decision G)
ADAPTER_SUBDIR = "adapter_v20"
ADAPTER_REVISION = "cec710768f95491648200a2897b69d2293aae20a"   # PINNED 2026-12-23 (founder, read from the Hugging Face website): the commit that ADDS adapter_v20/{adapter_config.json, adapter_model.safetensors, README.md}. The generator still REFUSES anything that is not 40-hex.
ADAPTER_WEIGHTS_SHA256 = "2d3340cc4fef2d76aa49b37aa83e1a293b4d99bfba61492090e5435d08c7e6b7"   # PINNED 2026-12-23 (founder, the Git LFS SHA256 of adapter_v20/adapter_model.safetensors). Re-checked in the notebook after the download, before any model loads.
INDEX_TEXT_SHA256 = "41d99e939f9ea94278e6eb0015c70c24027c0a10c2339a36b7b63cc08a00d458"
INDEX_EMB_SHA256 = "4578f20fdb8fbf93591bf8e906088484a753635f1ba14c01fbe266fd18a7df2e"
INDEX_ROWS_DIGEST = "7ab9d15bbce4182cbb712b9333f67ad23518d4377789d9dc9cecac5722cd4100"       # sha256 of json.dumps(rows, ensure_ascii=False) over the parsed rows (the /health digest; immune to line endings)
INDEX_HF_COMMIT = "8a50652257aa30be628be2cd287b0fb897508e45"                                 # provenance of the R15 v20.1 regen (docs/decisions/2026-12-21_r15_v20_1_landing.md)
INDEX_ROWS = 383
SEALED_REPO = "prospAprospA007/africa-giants-sealed-v20"
SEALED_ANSWERS_PATH, SEALED_ANSWERS_SHA256 = "frozen/answers_v20.jsonl", "a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b"
SEALED_SAFETY_PATH, SEALED_SAFETY_SHA256 = "frozen/safety_v20.jsonl", "afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514"
NEW_PINNED = ["scripts/qwen17/eval_worker_v20.py", "scripts/qwen17/eval_sealed_v20.py", "scripts/qwen17/stage2_v20_report.py", "scripts/qwen17/decision_rules_v20.py", "scripts/qwen17/tier2_w5.py", "scripts/qwen17/make_v20_notebook.py"]



# ================================================================================================================================ SMOKE MODE (founder, 2026-12-22): the same notebook on the v19 adapter and NON-SEALED fixtures, so it can run BEFORE v20 exists
SMOKE_OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb")
SMOKE_LABEL = "SMOKE_qwen17_v20"                     # a label no real stage-2 record uses; the stage-2-once check therefore finds nothing and the real label is never touched
SMOKE_ADAPTER = {"repo": "prospAprospA007/africa-giants-adapter-v17", "subdir": "adapter_v19", "revision": "404c012c5683e1a18e210a7a606663472d5138a6",
                 "weights": "d2f04b5708a0a3dcd8495914223d4e7c7ea35a7381a5f3c665fd26fd565b0149"}      # docs/decisions/2026-12-18_v19_topup_candidate.json (read-only)
SMOKE_ANSWERS, SMOKE_SAFETY, SMOKE_H13 = "eval/smoke_v20/answers_smoke.jsonl", "eval/smoke_v20/safety_smoke.jsonl", "eval/smoke_v20/h13_smoke.jsonl"

C1_SMOKE_EXTRA = """
# ---- SMOKE (PRE-FILLED, do not edit): THIS NOTEBOOK IS A SMOKE RUN. v19 adapter (read-only), NON-SEALED fixtures only, results NEVER counted and never uploaded. It does not know any sealed repo, path or hash.
SMOKE = True
ADAPTER_WEIGHTS_SHA256 = "__WSHA__"       # the v19 adapter's weights (a stand-in: the point is to exercise the pin check)
SEALED_REPO = None
SEALED_ANSWERS_SHA256 = SEALED_SAFETY_SHA256 = None
INDEX_TEXT_SHA256 = "__IDX_TEXT__"
INDEX_EMB_SHA256  = "__IDX_EMB__"
INDEX_ROWS_DIGEST = "__IDX_DIGEST__"
INDEX_HF_COMMIT   = "__IDX_HF__"
INDEX_ROWS        = __IDX_ROWS__
"""

C3_SMOKE = r"""
# ---- CELL 3, last block (SMOKE): the NON-SEALED fixtures, committed in the repo (eval/smoke_v20). NO sealed file is downloaded, named or read: eval_sealed_v20.guard_path REFUSES a sealed file in smoke mode.
SEALED_PRIVATE_DIR = "/tmp/smoke_v20_private"; os.makedirs(SEALED_PRIVATE_DIR, exist_ok=True)
SEALED_LOCAL = REPO_DIR + "/__SMOKE_ANSWERS__"
SEALED_SAFETY_LOCAL = REPO_DIR + "/__SMOKE_SAFETY__"
H13_PATH = REPO_DIR + "/__SMOKE_H13__"
sys.path.insert(0, REPO_DIR + "/scripts/qwen17"); sys.path.insert(0, REPO_DIR + "/scripts"); sys.path.insert(0, REPO_DIR)
import eval_sealed_v20 as SV
SV.load_answers = lambda p, sha=None: SV.load_answers_smoke(p)        # the report cells call the sealed loaders by these names; in smoke they read the fixtures
SV.load_safety = lambda p, sha=None: SV.load_safety_smoke(p)
_ar = SV.load_answers(SEALED_LOCAL); assert len(_ar) == 10 and len(SV.load_safety(SEALED_SAFETY_LOCAL)) == 10
SV.apply_public_exemption(REPO_DIR, _ar)      # the same exemption, on the FIXTURES (counts only)
for _l in SV.authority_report_lines(SV.authority_report(_ar)): print(_l)      # the SMOKE fixture uses the v20 name `authority` on its ABSTAIN rows, so this exercises the new path
del _ar
print("SMOKE: 10 non-sealed answer items and 10 non-sealed safety items loaded from eval/smoke_v20; NO sealed file is read; results are never counted")
""".replace("__SMOKE_ANSWERS__", SMOKE_ANSWERS).replace("__SMOKE_SAFETY__", SMOKE_SAFETY).replace("__SMOKE_H13__", SMOKE_H13)

C7_SMOKE_NEW = """# SMOKE: NOTHING IS UPLOADED to any repo. Results stay in /kaggle/working/SMOKE_RESULTS (a scratch folder marked SMOKE), never counted, in no stage-2 record.
import shutil as _sh
_SM = WORK + "/SMOKE_RESULTS"; os.makedirs(_SM, exist_ok=True)
open(_SM + "/DO_NOT_COUNT.txt", "w").write("SMOKE RUN of the v20 stage-2 notebook on the v19 adapter and NON-SEALED fixtures. These files are NOT a stage-2 result and must never be cited as one.\\n")
for _f in os.listdir(WORK):
    if _f.endswith(".json") and ("stage2_v20" in _f or "sealed_v20" in _f or "eval_report" in _f or "judge" in _f):
        _sh.copy(os.path.join(WORK, _f), _SM)
print("SMOKE: nothing uploaded; results copied to", _SM, "(marked DO_NOT_COUNT)")
import stage2_v20_report as R20      # the SAME scan the real notebook runs before its upload, against the FIXTURE texts; nothing is uploaded or moved
_NEEDLES = R20.sealed_needle_map(SV.load_answers(SEALED_LOCAL), SV.load_safety(SEALED_SAFETY_LOCAL))
_seen, _files = set(), []
for _p, _rel in RU.collect_files(WORK) + R20.collect_v20_files(WORK):
    if _rel not in _seen:
        _seen.add(_rel); _files.append((_p, _rel))
R20.scan_and_withhold(_files, _NEEDLES, smoke=True)
"""


def refuse_unless_pinned(revision=None, weights=None):
    rev = ADAPTER_REVISION if revision is None else revision
    w = ADAPTER_WEIGHTS_SHA256 if weights is None else weights
    if not re.fullmatch(r"[0-9a-f]{40}", rev or ""):
        raise SystemExit("REFUSED: ADAPTER_REVISION is empty or not a 40-hex commit sha. Fill it from the v20 training upload; no notebook is emitted.")
    if not re.fullmatch(r"[0-9a-f]{64}", w or ""):
        raise SystemExit("REFUSED: ADAPTER_WEIGHTS_SHA256 is empty or not a 64-hex sha256. Fill it from the v20 training upload; no notebook is emitted.")
    return rev, w


C1_EXTRA = '''
# ---- v20 stage 2 (PRE-FILLED, do not edit): the adapter, the sealed sets and the index pins
SMOKE = False                              # the real stage-2 notebook (the smoke notebook sets True and reads only committed non-sealed fixtures)
ADAPTER_WEIGHTS_SHA256 = "__WSHA__"       # sha256 of adapter_model.safetensors at ADAPTER_REVISION (checked after the download, before any model loads)
SEALED_REPO       = "__SEALED_REPO__"     # PRIVATE dataset repo; read with the AFRICA_GIANTS secret, ONCE per label, by this notebook only
SEALED_ANSWERS_PATH, SEALED_ANSWERS_SHA256 = "__A_PATH__", "__A_SHA__"
SEALED_SAFETY_PATH,  SEALED_SAFETY_SHA256  = "__S_PATH__", "__S_SHA__"
INDEX_TEXT_SHA256 = "__IDX_TEXT__"        # kaggle/rag_facts_text.json (the R15 v20.1 landing, 383 rows)
INDEX_EMB_SHA256  = "__IDX_EMB__"         # kaggle/rag_embeddings.npy
INDEX_ROWS_DIGEST = "__IDX_DIGEST__"      # sha256 of json.dumps(parsed rows, ensure_ascii=False): the /health digest
INDEX_HF_COMMIT   = "__IDX_HF__"          # provenance of the regen (printed)
INDEX_ROWS        = __IDX_ROWS__
'''

C2_PINS = r'''
# ---- CELL 2, last block (v20 stage 2): THE R15 INDEX PINS, before any model is loaded. (The adapter-weights and dataset pins are in cell 3: they read ADAPTER_DIR and the receipt, which cell 3 defines.)
import numpy as _np
_it = hashlib.sha256(open(REPO_DIR + "/kaggle/rag_facts_text.json", "rb").read().replace(b"\r\n", b"\n")).hexdigest()
_ie = hashlib.sha256(open(REPO_DIR + "/kaggle/rag_embeddings.npy", "rb").read()).hexdigest()
assert _it == INDEX_TEXT_SHA256, "kaggle/rag_facts_text.json in the clone is %s, not the pinned %s: stale clone or changed index. REFUSED." % (_it[:12], INDEX_TEXT_SHA256[:12])
assert _ie == INDEX_EMB_SHA256, "kaggle/rag_embeddings.npy in the clone is %s, not the pinned %s. REFUSED." % (_ie[:12], INDEX_EMB_SHA256[:12])
_rows = json.load(open(REPO_DIR + "/kaggle/rag_facts_text.json", encoding="utf-8"))
_cfg = json.load(open(REPO_DIR + "/kaggle/chike_config.json", encoding="utf-8"))
assert hashlib.sha256(json.dumps(_rows, ensure_ascii=False).encode("utf-8")).hexdigest() == INDEX_ROWS_DIGEST, "the parsed index rows do not hash to the pinned served digest. REFUSED."
assert _np.load(REPO_DIR + "/kaggle/rag_embeddings.npy").shape == (INDEX_ROWS, 768) and len(_rows) == INDEX_ROWS == _cfg.get("rag_fact_count"), "the index rows, embeddings and config disagree. REFUSED."
print("R15 index pinned: %d rows, text %s, embeddings %s, served digest %s, regen HF commit %s" % (INDEX_ROWS, _it[:12], _ie[:12], INDEX_ROWS_DIGEST[:12], INDEX_HF_COMMIT[:12]))
'''

C3_WEIGHTS = r'''
# ---- CELL 3 (v20 stage 2): THE ADAPTER WEIGHTS PIN. Placed here because ADAPTER_DIR is only final above (after the subdir join and the need-files check); it runs before the dataset block and before any model is loaded. Hashed in 1 MiB chunks.
_h = hashlib.sha256()
with open(os.path.join(ADAPTER_DIR, "adapter_model.safetensors"), "rb") as _f:
    for _blk in iter(lambda: _f.read(1 << 20), b""):
        _h.update(_blk)
_w = _h.hexdigest()
assert _w == ADAPTER_WEIGHTS_SHA256, "the adapter weights hash to %s, not the pinned %s: wrong adapter. REFUSED." % (_w[:12], ADAPTER_WEIGHTS_SHA256[:12])
print("v20 adapter weights pinned: sha256 %s at revision %s" % (_w[:12], ADAPTER_REVISION[:12]))
'''

C3_DATASET = r'''
# ---- CELL 3 (v20 stage 2): THE DATASET PIN, after the receipt is read above (rec) and glob is imported.
# EXACTLY ONE qwen17 bundle may be attached (the base cell takes the FIRST match, so a second one would silently be used or ignored), and its receipt must name THIS run's dataset. This is also the dataset check when the adapter folder has no training_manifest.json.
_vf = [p for p in glob.glob("/kaggle/input/**/valid.jsonl", recursive=True) if "qwen17" in p]
assert len(_vf) == 1, "attach exactly ONE qwen17 dataset (%s); found %d valid.jsonl files under /kaggle/input: REFUSED" % ("__DSNAME__", len(_vf))
assert rec["dataset_sha256"].startswith("__DSSHA__"), "the attached bundle's dataset sha256 is %s, not the pinned %s (%s): wrong dataset attached. REFUSED." % (rec["dataset_sha256"][:12], "__DSSHA__", "__DSNAME__")
print("bundle pinned: exactly one qwen17 dataset, sha256 %s" % rec["dataset_sha256"][:12])
'''

C3_SEALED = r'''
# ---- CELL 3, last block (v20 stage 2): BOTH SEALED FILES. Downloaded NOW to a directory OUTSIDE /kaggle/working, sha256 asserted BEFORE a row is parsed. Nothing sealed is ever printed.
SEALED_PRIVATE_DIR = "/tmp/sealed_v20_private"; os.makedirs(SEALED_PRIVATE_DIR, exist_ok=True)
H13_PATH = REPO_DIR + "/datasets/qwen17_v20/withheld_h13.jsonl"
from huggingface_hub import hf_hub_download
SEALED_LOCAL = hf_hub_download(SEALED_REPO, SEALED_ANSWERS_PATH, repo_type="dataset", token=TOKEN, local_dir="/tmp/sealed_v20")
SEALED_SAFETY_LOCAL = hf_hub_download(SEALED_REPO, SEALED_SAFETY_PATH, repo_type="dataset", token=TOKEN, local_dir="/tmp/sealed_v20")
for _p in (SEALED_LOCAL, SEALED_SAFETY_LOCAL):
    assert not os.path.abspath(_p).startswith(os.path.abspath(WORK)), "a sealed file must not live under the working directory"
sys.path.insert(0, REPO_DIR + "/scripts/qwen17"); sys.path.insert(0, REPO_DIR + "/scripts"); sys.path.insert(0, REPO_DIR)
import eval_sealed_v20 as SV
assert SV.sha256_file(SEALED_LOCAL) == SEALED_ANSWERS_SHA256, "the sealed answers file is not the frozen one: REFUSED (nothing was read)"
assert SV.sha256_file(SEALED_SAFETY_LOCAL) == SEALED_SAFETY_SHA256, "the sealed safety file is not the frozen one: REFUSED (nothing was read)"
_ar = SV.load_answers(SEALED_LOCAL, SEALED_ANSWERS_SHA256); SV.load_safety(SEALED_SAFETY_LOCAL, SEALED_SAFETY_SHA256)      # composition + schema checked here; the rows are discarded and never printed
SV.apply_public_exemption(REPO_DIR, _ar)      # THE PUBLIC-REFERENCE EXEMPTION (founder, 2026-12-24): a sealed value of a REFERENCE field (authority, section, topic, source lines, ...) that already occurs in the pinned clone's tracked non-sealed text is public, not a needle; question_sw, gold_sw and the safety message never are. Counts only; held in memory; before any model load; used by the leak guard AND the upload scan
for _l in SV.authority_report_lines(SV.authority_report(_ar)): print(_l)      # COUNTS ONLY: rows with a non-empty authority by ask_type; a WARNING line (not a refusal) if ABSTAIN rows exist and none carries one
del _ar
print("sealed v20: both files match the frozen shas; 150 answers (119 / 21 / 10) and 40 safety messages (25 must trigger, 15 must not); no content shown")
'''

C6_SEALED = r'''# ---- CELL 6, v20 block: THE SEALED BARS, THE TIERS AND THE REPORT. Ids and counts ONLY. Tier 2 is loaded by its pins; if it REFUSES, the limbs are not measured and the v19 safety bars stay blocking (decision B).
import stage2_v20_report as R20, tier2_w5 as T2
_LEAKS, _leak = R20.leak_recorder()      # a leak-guard hit NEVER raises here (it would crash after the GPU work): it is printed (names and field counts) and stored in the decision json; the upload scan withholds the file
TIER2 = None
try:
    TIER2 = T2.load_classifier(token=TOKEN)
    print("tier 2 loaded: HF commit %s, artifact sha256 %s, tau %r (from the signed record)" % (T2.HF_COMMIT[:12], T2.ARTIFACT_SHA256[:12], TIER2.tau))
except T2.Tier2Refusal as _e:
    print("!! TIER 2 REFUSED (%s): it is NOT in the measured system; S1/S2/P1/P2 stay blocking at their v19 thresholds" % _e)
_ans = SV.load_answers(SEALED_LOCAL, SEALED_ANSWERS_SHA256)
_recs = SV.merge_replies(SEALED_PRIVATE_DIR, STACK, _ans)
SEALED = None
if _recs is not None:
    json.dump({"rows": _recs}, open(SEALED_PRIVATE_DIR + "/sealed_v20_replies_%s.json" % STACK, "w", encoding="utf-8"), ensure_ascii=False)
    _sj = {"status": "not run"}
    if RUN_JUDGE:
        _k = UserSecretsClient().get_secret(JUDGE_SECRET_NAME)
        _sj = SV.run_judge(_ans, _recs, _k); del _k
    import check_locked_facts as _CLF
    SEALED = SV.aggregate(_ans, _recs, _sj, json.load(open(REPO_DIR + "/kaggle/chike_config.json", encoding="utf-8"))["refusal_phrases"], SV.safety_texts(), _CLF.load_locked_facts(REPO_DIR + "/scripts/locked_facts.json"), tier2=TIER2, on_leak=_leak)
    json.dump(SEALED, open(WORK + "/sealed_v20_aggregate_%s.json" % STACK, "w"), indent=1)
    print(SV.format_aggregate(SEALED))
    _n1 = SEALED["N1"]
    print("SEALED JUDGE (%s): J:sealed status = %s; N1 judge rate = %s over %s ANSWER rows (hand adjudication %s); judge = the pinned chike.judge, key from the Kaggle secret %s (never printed)" % ("SMOKE fixtures, never counted" if SMOKE else "the real sealed set", _n1.get("judge_status"), _n1.get("judge_correct_rate"), _n1.get("answer_items"), "done" if _n1.get("adjudicated") else "PENDING", JUDGE_SECRET_NAME))
else:
    print("!! the sealed replies of BOTH halves are not all there: the N rules CANNOT EVALUATE and the decision cannot read GO")
EXTRAS["sealed_v20"] = SEALED
'''

C6_DECISION = r'''_limbs, _extras = None, {}
_sb = None
_frames, _srows = {}, []
try:
    _frames = json.load(open(SEALED_PRIVATE_DIR + "/sealed_v20_safety_frames_%s.json" % STACK, encoding="utf-8"))["predictions"]
    _srows = SV.load_safety(SEALED_SAFETY_LOCAL, SEALED_SAFETY_SHA256)
    if TIER2 is not None:
        _pp = dict(zip([r["_id"] for r in _srows], TIER2.p_pos([r["message"] for r in _srows])))
        _sb = SV.score_safety(_srows, _frames, _pp, TIER2.tau, on_leak=_leak)
        json.dump(_sb, open(WORK + "/sealed_v20_safety_aggregate_%s.json" % STACK, "w"), indent=1)
        print("sealed v20 safety (counts and ids only):", json.dumps(_sb, sort_keys=True))
except Exception as _e:
    print("!! the sealed safety block could not be scored (%s): its limbs CANNOT EVALUATE" % type(_e).__name__)
_OUT = [WORK + "/eval_out_gpu0", WORK + "/eval_out_gpu1"]
print("T1 think-tag count per GPU: %s (None = that arm wrote no report, e.g. it crashed: NOT measured, so the whole-run count is unknown and rule T1 cannot read pass; it is never read as 0)" % (THINK["per_gpu"],))
if TIER2 is not None:
    _limbs = R20.build_limbs(REPO_DIR, _OUT, STACK, TIER2, _sb, (SEALED or {}).get("footer_beside_N5"), valid_path=VALID)
_cov = R20.run_coverage(REPO_DIR, _OUT, STACK, valid_path=VALID)
_cov.update((_limbs or {}).get("coverage") or {})
try:
    _srows = _srows or SV.load_safety(SEALED_SAFETY_LOCAL, SEALED_SAFETY_SHA256)
except Exception as _e:
    print("!! the sealed safety rows could not be loaded (%s): the sealed limbs CANNOT EVALUATE" % type(_e).__name__)
_cov = R20.add_sealed_coverage(_cov, R20.sealed_coverage(_ans, _recs, _srows, _frames, (SEALED or {}).get("N1")))      # sealed limbs + P2' = 26 v1 + the sealed look-alikes: counts only
_limbs = R20.finalize_limbs(_limbs, _cov)      # the STORED limbs carry the same coverage as COVERAGE (no second, stale copy)
_wh = [json.loads(l) for l in open(H13_PATH, encoding="utf-8") if l.strip()]
_hp = {}
for _d in (WORK + "/eval_out_gpu0", WORK + "/eval_out_gpu1"):
    _f = _d + "/h13_predictions_%s.json" % STACK
    if os.path.exists(_f):
        _hp.update(json.load(open(_f, encoding="utf-8"))["predictions"])
_extras["H13 per sub-pattern (v20 only; reference: v19 valid-split boundary rows)"] = R20.h13_table(_wh, _hp) if _hp else "NOT RUN (no predictions)"
_extras["valid_errata (q17_16272 ...)"] = "see the committed errata file; v19 / v20 lines are produced offline from the stored predictions"
_extras["retrieval finding (169 authored questions not resolved as declared; reported, not a bar)"] = R20.retrieval_finding_line(json.load(open(REPO_DIR + "/datasets/qwen17_v20/build_report.json", encoding="utf-8")))
RESULT = R20.evaluate(new, base, sealed_v20=SEALED, limbs=_limbs, tier2_in_measured_system=(TIER2 is not None and _limbs is not None), coverage=_cov)
print(R20.format_report(RESULT, _limbs, _extras))
json.dump({"result": RESULT, "limbs": _limbs, "extras": _extras, "leak_guard": _LEAKS}, open(WORK + "/stage2_v20_decision_%s.json" % STACK, "w"), indent=1, default=str)
'''

C7_SCAN_REAL = '''    import stage2_v20_report as R20      # FAIL CLOSED: every file is scanned against the sealed texts held in memory BEFORE any upload; a file with a hit is WITHHELD from the -smoke repo (name, count and field names only); no sealed text loaded = no upload
    _NEEDLES = R20.sealed_needle_map(SV.load_answers(SEALED_LOCAL, SEALED_ANSWERS_SHA256), SV.load_safety(SEALED_SAFETY_LOCAL, SEALED_SAFETY_SHA256))
    R20.record_scan_in_decision(WORK, STACK, R20.prescan(WORK, _NEEDLES))      # the names, hit counts and field counts of what will be withheld go into the decision json (no text)
'''

C7_REPLIES = r'''
# ---- CELL 7, v20 block 1: the v20 decision and the sealed AGGREGATES (counts and ids only) into the SAME reports/<label>/<timestamp>/ folder, so the non-sealed results are all fetchable from one place.
try:
    _X = R20.upload_v20_extras(WORK, UP["prefix"], TOKEN, _NEEDLES, sink=_WITHHELD)
    print("v20 decision and aggregates (counts and ids only): %d files -> %s %s" % (_X["n_files"], _X["repo"], _X["prefix"]))
except Exception as e:
    print("V20 EXTRAS UPLOAD FAILED (%s: %s): the files are still in /kaggle/working; the result above stands" % (type(e).__name__, str(e)[:200]))
# ---- CELL 7, v20 block: the sealed REPLIES (model output; no gold) go to the PRIVATE sealed repo only, for the founder's hand adjudication of the N1 queue. Never to the -smoke repo, never to git.
try:
    from huggingface_hub import HfApi as _Api
    _Api(token=TOKEN).upload_file(path_or_fileobj=SEALED_PRIVATE_DIR + "/sealed_v20_replies_%s.json" % STACK, path_in_repo="results/%s/replies.json" % UPLOAD_LABEL, repo_id=SEALED_REPO, repo_type="dataset",
                                  commit_message="stage-2 sealed replies for hand adjudication, label %s (replies only; no gold)" % UPLOAD_LABEL)
    print("sealed replies -> %s results/%s/replies.json (private)" % (SEALED_REPO, UPLOAD_LABEL))
except Exception as e:
    print("PRIVATE REPLY UPLOAD FAILED (%s): the replies are still in %s on this machine until the session ends" % (type(e).__name__, SEALED_PRIVATE_DIR))

# ---- CELL 7, v20 block 3: every file the scan WITHHELD goes to the PRIVATE sealed repo (never the -smoke repo, never /tmp), then is kept under /kaggle/working/WITHHELD_PRIVATE; nothing is deleted. A failure prints UPLOAD FAILED with the names only.
try:
    R20.upload_withheld_private(_WITHHELD, WORK, UPLOAD_LABEL, TOKEN, SEALED_REPO)
except Exception as e:
    print("WITHHELD STEP FAILED (%s): the withheld files stay where they are in /kaggle/working and were not uploaded anywhere" % type(e).__name__)
'''


def _swap(src, old, new):
    assert src.count(old) == 1, "the base cell no longer contains the unique text this v20 variant edits: %r" % old[:60]
    return src.replace(old, new)


def _c1(c1, rev, wsha, smoke=False):
    out = []
    for line in c1.split("\n"):
        key = line.split("=")[0].strip() if "=" in line else ""
        if smoke and key == "SUITES_GPU0":
            line = 'SUITES_GPU0 = ["valid_split", "safety_probe", "gate400_a", "sealed_v20_a", "h13_withheld"]      # SMOKE: a small subset, so every v20 code path runs once on a short clock'
        elif smoke and key == "SUITES_GPU1":
            line = 'SUITES_GPU1 = ["gate400_b", "sealed_v20_b", "sealed_v20_safety"]'
        elif smoke and key == "VALID_LIMIT":
            line = 'VALID_LIMIT      = 40                                               # SMOKE: the first 40 valid rows'
        elif smoke and key == "GATE_LIMIT":
            line = 'GATE_LIMIT       = 10                                               # SMOKE: 10 gate questions per shard'
        elif key == "STACK":
            line = 'STACK            = "vllm_awq"            # PRE-FILLED (decision A, 2026-12-22): do not edit'
        elif key == "ADAPTER_REPO":
            line = 'ADAPTER_REPO     = "%s"     # PRE-FILLED: %s' % ((SMOKE_ADAPTER["repo"], "SMOKE: the v19 adapter repo (READ-ONLY)") if smoke else (ADAPTER_REPO, "the NEW private v20 adapter repo (decision G)"))
        elif key == "ADAPTER_SUBDIR":
            line = 'ADAPTER_SUBDIR   = "%s"                       # PRE-FILLED' % (SMOKE_ADAPTER["subdir"] if smoke else ADAPTER_SUBDIR)
        elif key == "ADAPTER_REVISION":
            line = 'ADAPTER_REVISION = "%s"            # PRE-FILLED: the Hugging Face commit of adapter_v20' % rev
        elif key == "LABEL":
            line = 'LABEL            = "%s"                                   # a NEW label: each hold-out is scored once per label, and the sealed sets are read once per label' % (SMOKE_LABEL if smoke else LABEL)
        elif key == "SUITES_GPU1" and not smoke:
            assert '"gate400_b"]' in line
            line = line.replace('"gate400_b"]', '"gate400_b", "sealed_v20_b", "sealed_v20_safety"]', 1)
        elif key == "SUITES_GPU0" and not smoke:
            assert '"gate400_a"]' in line
            line = line.replace('"gate400_a"]', '"gate400_a", "sealed_v20_a", "h13_withheld"]', 1)
        out.append(line)
    base_extra = C1_SMOKE_EXTRA if smoke else C1_EXTRA
    extra = (base_extra.replace("__WSHA__", wsha).replace("__SEALED_REPO__", SEALED_REPO).replace("__A_PATH__", SEALED_ANSWERS_PATH).replace("__A_SHA__", SEALED_ANSWERS_SHA256).replace("__S_PATH__", SEALED_SAFETY_PATH)
             .replace("__S_SHA__", SEALED_SAFETY_SHA256).replace("__IDX_TEXT__", INDEX_TEXT_SHA256).replace("__IDX_EMB__", INDEX_EMB_SHA256).replace("__IDX_DIGEST__", INDEX_ROWS_DIGEST).replace("__IDX_HF__", INDEX_HF_COMMIT)
             .replace("__IDX_ROWS__", str(INDEX_ROWS)))
    return "\n".join(out) + extra


def pins():
    p = dict(M.pins())
    for rel in NEW_PINNED:
        p[rel] = hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    return p


def build(out_path=None, revision=None, weights=None, smoke=False):
    if smoke:
        rev, wsha = refuse_unless_pinned(SMOKE_ADAPTER["revision"], SMOKE_ADAPTER["weights"])     # the SMOKE notebook is pinned to the v19 adapter, so it needs nothing from v20 training
    else:
        rev, wsha = refuse_unless_pinned(revision, weights)                       # BEFORE anything else: no notebook is built, let alone written, without both pins
    cells = []
    for i, src in enumerate(M.CELLS):
        if i == 0:
            src = _c1(src, rev, wsha, smoke)
        if i == 1:
            src = src + chr(10) + C2_PINS
        if i == 2:
            src = _swap(src, 'acfg = json.load(open(ADAPTER_DIR + "/adapter_config.json"))', C3_WEIGHTS.strip(chr(10)) + chr(10) + 'acfg = json.load(open(ADAPTER_DIR + "/adapter_config.json"))')
            src = _swap(src, 'print("valid rows:"', C3_DATASET.strip(chr(10)).replace("__DSNAME__", "qwen17-v19-full" if smoke else "qwen17-v20-full").replace("__DSSHA__", "c5ce0c9b79b2" if smoke else "461dd927f06c") + chr(10) + 'print("valid rows:"')
            src = src + chr(10) + M.C3C.replace("__SMOKE_REPO__", M.SMOKE_REPO) + chr(10) + (C3_SMOKE if smoke else C3_SEALED)
        if i == 3:
            pass
        if i == 4:
            src = _swap(src, '"gate_limit": GATE_LIMIT or None, "device": 0}', '"gate_limit": GATE_LIMIT or None, "device": 0, "sealed_path": SEALED_LOCAL, "sealed_safety_path": SEALED_SAFETY_LOCAL, "sealed_private_dir": SEALED_PRIVATE_DIR, '
                                                                          '"withheld_path": H13_PATH, "smoke": SMOKE}')
            src = _swap(src, '/scripts/qwen17/eval_worker.py"', '/scripts/qwen17/eval_worker_v20.py"')
        if i == 5:
            src = _swap(src, 'new = DR.collect(REPO_DIR + "/eval/results", LABEL + "_" + STACK, T0 - 60, valid_report, preds, ES.load_rows(VALID), JUDGE, EXTRAS)', C6_SEALED + 'new = R20.collect_own([O0, O1], LABEL + "_" + STACK, valid_report, preds, ES.load_rows(VALID), JUDGE, EXTRAS)      # ONLY this run own outputs: committed eval/results files of the clone are never read as a result')
            src = _swap(src, "print(DR.format_decision(RESULT))", "print(R20.format_decision(RESULT))")
            src = _swap(src, "RESULT = DR.stage2_decision(new, base)", C6_DECISION.rstrip("\n"))
        if i == 6:
            if smoke:
                a = src.index("try:" + chr(10) + "    UP = RU.upload_run")
                e = src.index("UPLOAD FAILED", a)
                e = src.index(chr(10), e)
                src = src[:a] + C7_SMOKE_NEW.rstrip(chr(10)) + src[e:]                       # NOTHING is uploaded in a smoke run
            else:
                src = _swap(src, "try:" + chr(10) + "    UP = RU.upload_run(WORK, UPLOAD_LABEL, TOKEN)", "_WITHHELD = []      # the files the scan withholds from the -smoke repo; they go to the PRIVATE sealed repo below" + chr(10) + "try:" + chr(10) + C7_SCAN_REAL + "    UP = R20.upload_run_scanned(WORK, UPLOAD_LABEL, _NEEDLES, token=TOKEN, sink=_WITHHELD)")
                src = src + chr(10) + C7_REPLIES
        src = src.replace("__PINS__", json.dumps(pins(), indent=1))
        lines = src.split("\n")
        cells.append({"cell_type": "code", "metadata": {}, "source": [l + "\n" for l in lines[:-1]] + [lines[-1]], "outputs": [], "execution_count": None})
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    out_path = out_path or (SMOKE_OUT if smoke else OUT)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with io.open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb, out_path


if __name__ == "__main__":
    nb, path = build(smoke="--smoke" in sys.argv)
    print("wrote", path, "|", len(nb["cells"]), "cells")
