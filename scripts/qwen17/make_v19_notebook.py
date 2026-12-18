# -*- coding: utf-8 -*-
"""Generate qwen17_kaggle/eval_vllm_awq_v19_qwen17.ipynb: THE v19 STAGE-2 NOTEBOOK (founder, 2026-12-18; PRE-REGISTERED in docs/decisions/2026-12-14_stage2_route_preregistration.md and docs/decisions/2026-12-15_round_v19_plan.md).

ONE stage-2 run, on `vllm_awq` (the route the 2026-12-14 rule fixes when no merged model exists), with:
  * the v19 adapter pinned by its Hugging Face commit (404c012c...), subfolder adapter_v19;
  * the R15 373-row index pinned by BOTH file shas of the Kaggle CPU run on ac9d123 (the notebook REFUSES to start otherwise, before any download);
  * the pipeline config of plan item 3 (MAX_FACTS 3, card_022 scoped, no lexical safety gate) as it is in the repo the notebook clones, and every existing stage-2 rule, suite, bar and the judge UNCHANGED (cells 4-7 are the base notebook's cells);
  * the signed sealed-set bars N1-N5: the private file is downloaded at run time with the AFRICA_GIANTS secret, its sha256 asserted before a row is parsed, kept OUTSIDE /kaggle/working, never printed; results are counts and item ids only.

    python scripts/qwen17/make_v19_notebook.py"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_eval_notebook as M      # noqa: E402

REPO = M.REPO
OUT = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v19_qwen17.ipynb")

LABEL = "qwen17_v19"
ADAPTER_REVISION = "404c012c5683e1a18e210a7a606663472d5138a6"      # HF commit "qwen17 v19 top-up adapter, dataset sha256 c5ce0c9b79b2" (docs/decisions/2026-12-18_v19_topup_candidate.md)
ADAPTER_SUBDIR = "adapter_v19"
INDEX_TEXT_SHA256 = "d67c47fbc33c97b911441bf8eb4253add4115411d3ede00af122853e2935f60a"      # kaggle/rag_facts_text.json (R15 Kaggle CPU run on ac9d123, HF dataset commit 449e9380)
INDEX_EMB_SHA256 = "cf4c57657f5da3e49524feadf29003d04f80c200578cd7e1cf317c54fe028eb8"       # kaggle/rag_embeddings.npy
INDEX_ROWS = 373
SEALED_REPO, SEALED_REPO_PATH = "prospAprospA007/africa-giants-sealed-v19", "frozen/answers_v19.jsonl"
SEALED_SHA256 = "b32709e834febb2dbc56a7f346e0026234c627fbe5d75ac239bc8e049c428b94"

C1_EXTRA = '''
# ---- v19 stage 2 (PRE-FILLED 2026-12-18, do not edit): the sealed set and the index pins
SEALED_REPO       = "__SEALED_REPO__"      # PRIVATE dataset repo; read with the AFRICA_GIANTS secret, ONCE per label, by this notebook only
SEALED_REPO_PATH  = "__SEALED_PATH__"
SEALED_SHA256     = "__SEALED_SHA__"        # the frozen sha256 (eval/sealed_v19/MANIFEST.json): a different file is REFUSED before a row is parsed
INDEX_TEXT_SHA256 = "__IDX_TEXT__"          # kaggle/rag_facts_text.json of the R15 CPU run on ac9d123 (373 rows)
INDEX_EMB_SHA256  = "__IDX_EMB__"           # kaggle/rag_embeddings.npy
INDEX_ROWS        = __IDX_ROWS__
'''

C2_INDEX = r'''
# ---- CELL 2, last block (v19 stage 2): THE R15 INDEX PIN. The clone's index files must hash to the two shas of the Kaggle CPU run that passed every regen guard, and the config count must be the row count. A clone that does not carry them is REFUSED
# before any model or adapter is downloaded (a stale clone would silently evaluate the OLD 224-row index and the result would look like a v19 result).
import numpy as _np
_it = hashlib.sha256(open(REPO_DIR + "/kaggle/rag_facts_text.json", "rb").read()).hexdigest()
_ie = hashlib.sha256(open(REPO_DIR + "/kaggle/rag_embeddings.npy", "rb").read()).hexdigest()
assert _it == INDEX_TEXT_SHA256, "kaggle/rag_facts_text.json in the clone is %s, not the R15 index %s: the clone is stale or the index changed. REFUSED." % (_it[:12], INDEX_TEXT_SHA256[:12])
assert _ie == INDEX_EMB_SHA256, "kaggle/rag_embeddings.npy in the clone is %s, not the R15 index %s. REFUSED." % (_ie[:12], INDEX_EMB_SHA256[:12])
_cfg = json.load(open(REPO_DIR + "/kaggle/chike_config.json", encoding="utf-8"))
assert _np.load(REPO_DIR + "/kaggle/rag_embeddings.npy").shape == (INDEX_ROWS, 768) and len(json.load(open(REPO_DIR + "/kaggle/rag_facts_text.json", encoding="utf-8"))) == INDEX_ROWS == _cfg.get("rag_fact_count"), "the index rows, the embeddings and chike_config.rag_fact_count disagree"
print("R15 index pinned: %d rows, text %s, embeddings %s" % (INDEX_ROWS, _it[:12], _ie[:12]))
'''

C3_SEALED = r'''
# ---- CELL 3, last block (v19 stage 2): THE SEALED SET. Downloaded NOW, to a directory OUTSIDE /kaggle/working (so it can never become notebook output), with the AFRICA_GIANTS token, and its sha256 asserted BEFORE a row is parsed.
# Nothing sealed is ever printed: only counts, rates and item ids leave the scorer (eval_sealed_v19.assert_no_plaintext).
SEALED_PRIVATE_DIR = "/tmp/sealed_v19_private"; os.makedirs(SEALED_PRIVATE_DIR, exist_ok=True)
from huggingface_hub import hf_hub_download
SEALED_LOCAL = hf_hub_download(SEALED_REPO, SEALED_REPO_PATH, repo_type="dataset", token=TOKEN, local_dir="/tmp/sealed_v19")
assert not os.path.abspath(SEALED_LOCAL).startswith(os.path.abspath(WORK)), "the sealed file must not live under the working directory"
sys.path.insert(0, REPO_DIR + "/scripts/qwen17"); sys.path.insert(0, REPO_DIR + "/scripts"); sys.path.insert(0, REPO_DIR)
import eval_sealed_v19 as SV
_got = SV.sha256_file(SEALED_LOCAL)
assert _got == SEALED_SHA256, "the sealed file's sha256 is %s, not the frozen %s: REFUSED (nothing was read)" % (_got[:12], SEALED_SHA256[:12])
SV.load_rows(SEALED_LOCAL, SEALED_SHA256)       # composition + schema checked here; the rows are discarded and never printed
print("sealed v19: sha256 matches the frozen %s; 150 rows, composition 119 / 21 / 10 (no content shown)" % SEALED_SHA256[:12])
'''

C6_SEALED = r'''# ---- CELL 6, v19 block: THE SEALED BARS. The judge (same pinned judge, majority of 5) grades the ANSWER block; N2-N5 are scored by reply kind, authority named, locked-fact wrong patterns and the fixed safety strings. Ids and counts ONLY.
SEALED = None
_rows = SV.load_rows(SEALED_LOCAL, SEALED_SHA256)
_recs = SV.merge_replies(SEALED_PRIVATE_DIR, STACK, _rows)
if _recs is not None:
    json.dump({"rows": _recs}, open(SEALED_PRIVATE_DIR + "/sealed_v19_replies_%s.json" % STACK, "w", encoding="utf-8"), ensure_ascii=False)       # the merged private file (never under WORK)
    _sj = {"status": "not run"}
    if RUN_JUDGE:
        _k = UserSecretsClient().get_secret(JUDGE_SECRET_NAME)
        _sj = SV.run_judge(_rows, _recs, _k); del _k
    import check_locked_facts as _CLF
    SEALED = SV.aggregate(_rows, _recs, _sj, json.load(open(REPO_DIR + "/kaggle/chike_config.json", encoding="utf-8"))["refusal_phrases"], SV.safety_texts(), _CLF.load_locked_facts(REPO_DIR + "/scripts/locked_facts.json"))
    json.dump(SEALED, open(WORK + "/sealed_v19_aggregate_%s.json" % STACK, "w"), indent=1)
    print(SV.format_aggregate(SEALED))
else:
    print("!! the sealed replies of BOTH halves are not all there (a suite did not run or did not finish): the N rules CANNOT EVALUATE and the decision cannot read GO")
EXTRAS["sealed_v19"] = SEALED
'''

C7_REPLIES = r'''
# ---- CELL 7, v19 block: the sealed REPLIES go to the PRIVATE sealed repo only, for the hand adjudication of the N1 queue (the replies are model output; the gold stays in the repo's frozen file). Never to the -smoke repo, never to git.
try:
    from huggingface_hub import HfApi as _Api
    _Api(token=TOKEN).upload_file(path_or_fileobj=SEALED_PRIVATE_DIR + "/sealed_v19_replies_%s.json" % STACK, path_in_repo="results/%s/replies.json" % UPLOAD_LABEL, repo_id=SEALED_REPO, repo_type="dataset",
                                  commit_message="stage-2 sealed replies for hand adjudication, label %s (replies only; no gold)" % UPLOAD_LABEL)
    print("sealed replies -> %s results/%s/replies.json (private)" % (SEALED_REPO, UPLOAD_LABEL))
except Exception as e:
    print("PRIVATE REPLY UPLOAD FAILED (%s): the replies are still in %s on this machine until the session ends" % (type(e).__name__, SEALED_PRIVATE_DIR))
'''


def _c1(c1):
    out = []
    for line in c1.split("\n"):
        key = line.split("=")[0].strip() if "=" in line else ""
        if key == "STACK":
            line = 'STACK            = "vllm_awq"            # PRE-FILLED (2026-12-18, the route the 2026-12-14 pre-registration fixes): do not edit'
        elif key == "ADAPTER_SUBDIR":
            line = 'ADAPTER_SUBDIR   = "%s"                       # PRE-FILLED: the v19 top-up final checkpoint (docs/decisions/2026-12-18_v19_topup_candidate.md)' % ADAPTER_SUBDIR
        elif key == "ADAPTER_REVISION":
            line = 'ADAPTER_REVISION = "%s"            # PRE-FILLED: the Hugging Face commit of adapter_v19' % ADAPTER_REVISION
        elif key == "LABEL":
            line = 'LABEL            = "%s"                                   # a NEW label: each hold-out is scored once per label, and the sealed set is read once per label' % LABEL
        elif key == "SUITES_GPU1":
            assert '"gate400_b"]' in line
            line = line.replace('"gate400_b"]', '"gate400_b", "sealed_v19_b"]', 1)
        elif key == "SUITES_GPU0":
            assert '"gate400_a"]' in line
            line = line.replace('"gate400_a"]', '"gate400_a", "sealed_v19_a"]', 1)
        out.append(line)
    extra = (C1_EXTRA.replace("__SEALED_REPO__", SEALED_REPO).replace("__SEALED_PATH__", SEALED_REPO_PATH).replace("__SEALED_SHA__", SEALED_SHA256)
             .replace("__IDX_TEXT__", INDEX_TEXT_SHA256).replace("__IDX_EMB__", INDEX_EMB_SHA256).replace("__IDX_ROWS__", str(INDEX_ROWS)))
    return "\n".join(out) + extra


def _swap(src, old, new):
    assert src.count(old) == 1, "the base cell no longer contains the unique text this v19 variant edits: %r" % old[:60]
    return src.replace(old, new)


def build(out_path=None):
    cells = []
    for i, src in enumerate(M.CELLS):
        if i == 0:
            src = _c1(src)
        if i == 1:
            src = src + chr(10) + C2_INDEX
        if i == 2:
            src = src + chr(10) + M.C3C.replace("__SMOKE_REPO__", M.SMOKE_REPO) + chr(10) + C3_SEALED
        if i == 4:
            src = _swap(src, '"gate_limit": GATE_LIMIT or None, "device": 0}', '"gate_limit": GATE_LIMIT or None, "device": 0, "sealed_path": SEALED_LOCAL, "sealed_private_dir": SEALED_PRIVATE_DIR}')
        if i == 5:
            src = _swap(src, "new = DR.collect(", C6_SEALED + "new = DR.collect(")
            src = _swap(src, "RESULT = DR.stage2_decision(new, base)", "RESULT = DR.stage2_decision(new, base, sealed_v19=True)")
        if i == 6:
            src = src + chr(10) + C7_REPLIES
        src = src.replace("__PINS__", json.dumps(M.pins(), indent=1))
        lines = src.split("\n")
        cells.append({"cell_type": "code", "metadata": {}, "source": [l + "\n" for l in lines[:-1]] + [lines[-1]], "outputs": [], "execution_count": None})
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    out_path = out_path or OUT
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with io.open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return nb, out_path


if __name__ == "__main__":
    nb, path = build()
    print("wrote", path, "|", len(nb["cells"]), "cells")
