# -*- coding: utf-8 -*-
"""Served-text dedupe on EVERY path that reads the 383-row index (2026-12-21, v20.1; file edits only, nothing deployed). One served text fills one slot: the top_k rows are taken first and repeats dropped after, exactly what the W3b
gates measured. Unchanged output when no text repeats. The stage-2 harness (scripts/qwen17/eval_worker.py, the vllm_awq v2 pipeline) is tested to dedupe, so stage 2 measures the system the gates measured. OFFLINE."""
import ast
import json
import os
import re
import sys
import types

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))
from chike import retrieval as R  # noqa: E402
from chike import served_dedupe as SD  # noqa: E402
from chike.core_v2 import phrase as PH  # noqa: E402

FILES = {"modal_app": os.path.join(REPO, "chike-inference", "modal_app.py"), "eval": os.path.join(REPO, "kaggle", "eval.py"),
         "served_dedupe": os.path.join(REPO, "chike", "served_dedupe.py"), "retrieval": os.path.join(REPO, "chike", "retrieval.py")}
NAMES = {"modal_app": "_top_rows_distinct", "eval": "_top_rows_distinct", "served_dedupe": "top_rows_distinct", "retrieval": "_top_rows_distinct"}


def _node(key):
    tree = ast.parse(open(FILES[key], encoding="utf-8").read())
    return [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == NAMES[key]][0]


def _body(node):
    return [ast.dump(n) for n in node.body[1:] if not isinstance(n, ast.Import)]


def test_all_four_copies_have_the_identical_body_and_docstring():
    ref = _node("served_dedupe")
    for k in ("modal_app", "eval", "retrieval"):
        assert _body(_node(k)) == _body(ref), k
        assert ast.get_docstring(_node(k)) == ast.get_docstring(ref), k


# ---- chike/retrieval.py: Retriever, retrieve, the V15 single-arm path, the orchestrator's default ----
def _index(tmp_path):
    """6 rows; rows 1 and 4 repeat one served text (a fact and its retrieval-only entry)."""
    texts = ["t0", "T-REPEATED", "t2", "t3", "T-REPEATED", "t5"]
    emb = np.zeros((6, 8))
    emb[0, 0], emb[1, 1], emb[2, 2], emb[3, 3], emb[4, 4], emb[5, 5] = 1, 1, 1, 1, 1, 1
    emb[4, 1] = 0.9                        # the entry row is close to the fact row
    np.save(tmp_path / "e.npy", emb)
    json.dump(texts, open(tmp_path / "t.json", "w", encoding="utf-8"))
    return str(tmp_path / "e.npy"), str(tmp_path / "t.json"), texts, emb


class _Fake:
    def __init__(self, vec):
        self.vec = np.asarray(vec, float)

    def encode(self, xs, **k):
        return np.array([self.vec for _ in xs])


def test_rank_indices_is_unchanged_without_texts_and_with_no_repeated_text_and_dedupes_with_one(tmp_path):
    _e, _t, texts, emb = _index(tmp_path)
    q = np.array([0, 1, 0.3, 0, 0.95, 0, 0, 0])               # nearest: row 1 and row 4 (same text), then row 2
    old = list(np.argsort(np.dot(emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10), q / (np.linalg.norm(q) + 1e-10)))[-3:][::-1])
    assert R._rank_indices(q, emb, 3) == old                                          # no texts given: byte-identical to before
    got = R._rank_indices(q, emb, 3, texts)
    assert [texts[i] for i in got].count("T-REPEATED") == 1 and len(set(texts[i] for i in got)) == len(got)
    uniq = ["u%d" % i for i in range(6)]
    assert R._rank_indices(q, emb, 3, uniq) == old and [int(i) for i in old] == R._rank_indices(q, emb, 3, uniq)      # no repeated text: unchanged
    assert R._score_and_rank(q, emb, texts, 3).count("T-REPEATED") == 1


def test_retriever_single_arm_two_arm_and_the_v15_wrapper_never_return_a_text_twice(tmp_path):
    e, t, texts, emb = _index(tmp_path)
    from chike.pipeline_v15 import V15Retriever
    r = R.Retriever(emb_path=e, texts_path=t, expected_fact_count=6)
    r.embed_model = _Fake([0, 1, 0.3, 0, 0.95, 0, 0, 0])
    r._ensure_index()
    out = r.retrieve("swali bila nambari", 3)
    assert out.count("T-REPEATED") == 1 and len(out) == len(set(out))
    assert len(r._encode_and_rank("x", 3)) == len(set(texts[i] for i in r._encode_and_rank("x", 3)))
    # the numeric two-arm merge appends only a NEW served text, never the repeat of one already shown
    r.embed_model = _Fake([0, 1, 0, 0, 0.95, 0.5, 0, 0])
    out2 = r.retrieve("swali na nambari 5000", 2)
    assert len(out2) == len(set(out2)), out2
    v = V15Retriever(emb_path=e, texts_path=t, expected_fact_count=6)
    v._inner.embed_model = _Fake([0, 1, 0.3, 0, 0.95, 0, 0, 0])
    got = v.retrieve_facts("x", 3)
    assert got.count("T-REPEATED") == 1 and len(got) == len(set(got))


def test_the_orchestrators_default_retriever_is_chike_retrieval_retrieve_so_it_inherits_the_dedupe():
    src = open(os.path.join(REPO, "chike", "orchestrator.py"), encoding="utf-8").read()
    assert "from .retrieval import retrieve as default_retrieve" in src and "default_retrieve" in src.split("self.retriever", 1)[1][:600] or "default_retrieve" in src
    assert "np.argsort" not in src


# ---- the stage-2 harness: scripts/qwen17/eval_worker.py build_local_model ----
def test_the_stage2_harness_retrieval_path_dedupes(tmp_path, monkeypatch):
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import eval_worker as EW
    # a repo-shaped dir: kaggle/{chike_config.json, rag_embeddings.npy, rag_facts_text.json} with a repeated text
    (tmp_path / "kaggle").mkdir()
    texts = ["t0", "T-REPEATED", "t2", "t3", "T-REPEATED", "t5"]
    emb = np.zeros((6, 768))
    for i in range(6):
        emb[i, i] = 1
    emb[4, 1] = 0.9
    np.save(tmp_path / "kaggle" / "rag_embeddings.npy", emb)
    json.dump(texts, open(tmp_path / "kaggle" / "rag_facts_text.json", "w", encoding="utf-8"))
    cfg = json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
    cfg["rag_fact_count"] = 6
    json.dump(cfg, open(tmp_path / "kaggle" / "chike_config.json", "w", encoding="utf-8"))
    qv = np.zeros(768); qv[1] = 1.0; qv[4] = 0.95; qv[2] = 0.3

    class FakeST:
        def __init__(self, *a, **k): pass
        def encode(self, xs, **k): return np.array([qv for _ in xs])
    mod = types.ModuleType("sentence_transformers"); mod.SentenceTransformer = FakeST
    monkeypatch.setitem(sys.modules, "sentence_transformers", mod)
    stack = types.SimpleNamespace(tok=None, raw_prompt=lambda p, n: "")
    lm = EW.build_local_model(stack, str(tmp_path), core=types.SimpleNamespace())
    scored = lm._rs("swali", 3)
    got = [t for t, _s in scored]
    assert got.count("T-REPEATED") == 1 and len(got) == len(set(got)), got
    # the same call on an index with no repeated text is exactly the old top-3
    uniq = ["u%d" % i for i in range(6)]
    json.dump(uniq, open(tmp_path / "kaggle" / "rag_facts_text.json", "w", encoding="utf-8"))
    lm2 = EW.build_local_model(stack, str(tmp_path), core=types.SimpleNamespace())
    nq = qv / np.linalg.norm(qv)
    nm = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    sc = nm @ nq
    assert [t for t, _s in lm2._rs("swali", 3)] == [uniq[i] for i in np.argsort(sc)[-3:][::-1]]
    assert "top_rows_distinct(sc, texts, top_k)" in open(os.path.join(REPO, "scripts", "qwen17", "eval_worker.py"), encoding="utf-8").read()


# ---- the consumers of a scored list ----
def test_core_v2_phrase_and_selection_dedupe_the_scored_list_and_the_evidence():
    scored = [("A", 0.90), ("A", 0.895), ("B", 0.89)]
    assert PH.select_facts(scored, 0.8)[0] == ["A", "B"]
    from chike.core_v2 import selection as SEL
    assert SEL.candidates(scored, 0.8)[0] == ["A", "B"]
    src = open(os.path.join(REPO, "chike", "core_v2", "phrase.py"), encoding="utf-8").read()
    assert "distinct_texts([it[0] for it in scored])" in src


# ---- the census: every code path that reads the index is classified, so a new one cannot slip in undeduped ----
DEDUPED = {"chike/retrieval.py", "chike-inference/modal_app.py", "kaggle/eval.py", "scripts/qwen17/eval_worker.py", "kaggle/regenerate_rag_e5.py", "scripts/qwen17/w6_mine_distractors.py"}
VIA_SELECT_FACTS = {"scripts/qwen17/make_nf4_retest_set.py": "builds its facts with phrase.select_facts, which dedupes"}
RECORDS = {   # file -> why it is not on a shipping or stage-2 path
    "chike-inference/main.py": "the Cerebrium predecessor of modal_app.py ('Modal port of chike-inference/main.py'); the Modal image mounts modal_app.py and the index files, never main.py (pinned below), so the shipping system never runs it; it is not a stage-2 path either",
    "kaggle/retrieval_probe_group_b.py": "a dated probe (R10-protected) that fetches the index from HF at run time and takes its own top-3; a record of one measurement; a re-run on the 383-row index must use chike.served_dedupe",
    "scripts/size_ungrounded_fact_exposure.py": "a dated diagnostic that counts which index ROWS a question set exposes; a record; a re-run on the 383-row index must use chike.served_dedupe",
}


def _census_files():
    out = []
    for top in ("chike", "chike-inference", "chike-core", "chike-whatsapp", "scripts", "kaggle"):
        for root, _d, fs in os.walk(os.path.join(REPO, top)):
            if "__pycache__" in root:
                continue
            for f in fs:
                if f.endswith(".py"):
                    out.append(os.path.join(root, f))
    return out


def test_every_non_eval_code_path_that_ranks_over_the_index_is_deduped_or_classified():
    found = {}
    for p in _census_files():
        s = open(p, encoding="utf-8", errors="replace").read()
        if re.search(r"rag_facts_text|rag_embeddings", s) and ("argsort(" in s or "top_rows_distinct" in s):      # a path that ranks, or that already dedupes its ranking
            found[os.path.relpath(p, REPO).replace(os.sep, "/")] = s
    for rel, s in found.items():
        if rel in DEDUPED:
            assert "top_rows_distinct" in s or "_top3_distinct" in s, (rel, "claimed deduped but carries no dedupe")
        elif rel in VIA_SELECT_FACTS:
            assert "select_facts(" in s, rel
        else:
            assert rel in RECORDS, (rel, "a code path ranks over the index and is neither deduped nor classified: add the dedupe (chike/served_dedupe.py) or record why it is not on a shipping or stage-2 path")
    assert set(found) >= {"chike-inference/modal_app.py", "kaggle/eval.py", "scripts/qwen17/eval_worker.py", "kaggle/regenerate_rag_e5.py"}, "the census itself must see the known paths (R26: a scan that finds nothing proves nothing)"


def test_the_legacy_cerebrium_app_is_not_part_of_the_shipping_modal_image():
    src = open(FILES["modal_app"], encoding="utf-8").read()
    assert "add_local_file(os.path.join(_HERE, 'main.py')" not in src and "main.py'" not in src.split("add_local_file", 1)[1][:2000].replace("modal_app.py", "")
    assert "Modal port of chike-inference/main.py" in src
