# -*- coding: utf-8 -*-
"""v20.1 regen (2026-12-21, founder-approved R10 change for the 383-row retrieval design): the committed passage file, the regen script's new blocks (EXECUTED offline against the real data, planted both ways), the Kaggle cell and
the replay verdict are pinned. OFFLINE: no e5, no Kaggle, nothing uploaded."""
import ast
import copy
import io
import json
import os
import re
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
import make_v20_retrieval_passages as G  # noqa: E402
import precompute_rag_embeddings as P  # noqa: E402
import w3b_replay_saved_2026_12_21 as RP  # noqa: E402
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402
import w3b_v19vec_2026_12_21 as V  # noqa: E402
import w3b_v19vec_r_2026_12_21 as R  # noqa: E402

REGEN = os.path.join(REPO, "kaggle", "regenerate_rag_e5.py")
SRC = open(REGEN, encoding="utf-8").read()


def _j(p):
    return json.load(open(os.path.join(REPO, p), encoding="utf-8"))


def _segment(start, end):
    a = SRC.index(start)
    return SRC[a:SRC.index(end, a)]


def _landed_v20_381_emb():
    """The landed 381-row v20 embeddings, read from git (efc157e): after the v20.1 landing the working tree holds the 383-row index."""
    blob = subprocess.run(["git", "show", "efc157e:kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout
    return np.load(io.BytesIO(blob))


@pytest.fixture(scope="module")
def passages():
    return _j("scripts/v20_retrieval_passages.json")


@pytest.fixture(scope="module")
def run3():
    old = W.v19_keys_from_archive()
    blob = subprocess.run(["git", "show", W.V19_COMMIT + ":kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout
    emb19 = np.load(io.BytesIO(blob))
    emb20 = _landed_v20_381_emb()      # 2026-12-21 (v20.1 landing): the landed 381-row v20 index from git, not the working tree
    t20, k20, _ = P.build_fact_texts()
    mat, _rep = V.build_v19vec(emb19, list(old["keys"]), emb20, list(k20))
    en = _j("eval/controls/w3b_retrieval_entries_2026_12_21.json")["entries"]
    mat_r, keys_r, texts_r = R.add_entries(mat, list(k20), list(t20), emb19, list(old["keys"]), en)
    return {"emb19": emb19, "emb20": emb20, "mat_r": mat_r, "keys_r": keys_r, "texts_r": texts_r, "t20": list(t20), "k20": list(k20)}


# ---------- the committed passage file ----------
def test_the_passage_file_is_what_the_generator_produces_and_its_sha_is_pinned_in_the_regen(passages):
    assert G.build() == passages                                                                  # regenerated from the v19 archive + this tree's builder
    body = {k: v for k, v in passages.items() if k != "canonical_sha256"}
    assert G.canonical_sha(body) == passages["canonical_sha256"]
    pinned = re.search(r"RETRIEVAL_PASSAGES_SHA256 = '([0-9a-f]{64})'", SRC).group(1)
    assert pinned == passages["canonical_sha256"]
    assert passages["counts"] == {"rows": 383, "v19_passage_rows": 357, "v20_passage_rows": 26, "entries": 2}
    assert G.ENTRIES == _j("eval/controls/w3b_retrieval_entries_2026_12_21.json")["entries"]
    assert all(r["passage"].startswith(P.E5_PASSAGE_PREFIX) for r in passages["rows"])


def test_the_passage_file_matches_the_run3_construction_row_for_row(passages, run3):
    rows = passages["rows"]
    assert [r["key"] for r in rows] == run3["keys_r"] and [r["served_text"] for r in rows] == run3["texts_r"]
    mats = {"v19": run3["emb19"], "v20": run3["emb20"]}
    for j, r in enumerate(rows):
        assert np.array_equal(mats[r["ref"]["source"]][r["ref"]["row"]], run3["mat_r"][j]), r["key"]      # the reference vector IS the run-3 vector
    new_keys = set(_j("scripts/v20_index_rows.json")["new_rows"])
    v20_rows = {r["key"] for r in rows if r["passage_from"] == "v20"}
    assert v20_rows == new_keys | set(V.EXCEPTIONS) and len(v20_rows) == 26
    assert sum(r["kind"] == "entry" for r in rows) == 2 and len(rows[381:]) == 2 and rows[:381] == [r for r in rows if r["kind"] == "served"]
    t20 = run3["t20"]
    assert [r["served_text"] for r in rows[:381]] == t20 and len(rows) - len({r["served_text"] for r in rows}) == 2
    # the v20 passages are exactly this tree's builder strings
    p20 = P.embed_passages(t20, run3["k20"])
    assert all(r["passage"] == p20[j] for j, r in enumerate(rows[:381]) if r["passage_from"] == "v20")


# ---------- the regen's new blocks, EXECUTED offline ----------
_BUILD = P.build_fact_texts()      # once, from the repo root (the builder reads a relative path)


def _passage_ns(path_root):
    t, k, _ = _BUILD
    return {"os": os, "json": json, "sys": sys, "np": np, "precompute": P, "PASSAGE_PREFIX": P.E5_PASSAGE_PREFIX, "fact_texts_to_embed": list(t), "fact_keys": list(k)}


def test_the_passage_block_passes_on_the_real_build_and_stops_on_each_planted_defect(tmp_path, monkeypatch, passages):
    block = _segment("# ── RETRIEVAL PASSAGES", "# ── EMBED WITH E5-BASE")
    ns = _passage_ns(REPO)
    monkeypatch.chdir(REPO)
    exec(compile(block, "regen_block_1", "exec"), ns)
    assert len(ns["fact_texts_to_embed"]) == 383 and len(ns["retrieval_passages"]) == 383 and ns["fact_keys"][-2:] == ["gn487a_salon_exception", "paye_all_bands_sequence"]
    assert ns["_top3_distinct"](np.array([0.9, 0.89, 0.88, 0.5] + [0.0] * 379)) == [0, 1, 2]
    # planted defects: each must STOP (SystemExit), in a scratch copy of the tree
    for name, mutate in (("sha drift", lambda d: d["rows"][5].__setitem__("passage", "passage: tampered")),
                         ("served text drift", lambda d: d["rows"][7].__setitem__("served_text", "tampered text")),
                         ("entry served text drift", lambda d: d["rows"][382].__setitem__("served_text", "x"))):
        d = copy.deepcopy(passages)
        mutate(d)
        os.makedirs(tmp_path / name.replace(" ", "_") / "scripts", exist_ok=True)
        json.dump(d, open(tmp_path / name.replace(" ", "_") / "scripts" / "v20_retrieval_passages.json", "w", encoding="utf-8"), ensure_ascii=False)
        monkeypatch.chdir(tmp_path / name.replace(" ", "_"))
        with pytest.raises(SystemExit):
            exec(compile(block, "regen_block_1", "exec"), _passage_ns(REPO))
    # a MISSING file refuses
    os.makedirs(tmp_path / "missing", exist_ok=True)
    monkeypatch.chdir(tmp_path / "missing")
    with pytest.raises(SystemExit):
        exec(compile(block, "regen_block_1", "exec"), _passage_ns(REPO))


def test_the_reproduction_gate_passes_on_the_run3_vectors_and_stops_when_one_row_moves(monkeypatch, passages, run3):
    monkeypatch.chdir(REPO)
    block = _segment("# ── REPRODUCTION GATE", "print('[OK] reproduction gate")
    block += "print('[OK] reproduction gate: every row matches its run-3 vector')\n"
    import hashlib as _hl
    base = {"np": np, "sys": sys, "subprocess": subprocess, "_hl": _hl, "_rp": passages, "_rows": passages["rows"], "fact_keys": [r["key"] for r in passages["rows"]]}
    good = run3["mat_r"] / (np.linalg.norm(run3["mat_r"], axis=1, keepdims=True) + 1e-10)
    exec(compile(block, "regen_block_gate", "exec"), {**base, "embeddings_normalized": good})                      # the run-3 vectors reproduce themselves
    moved = good.copy()
    moved[10] = moved[10] + 0.05 * np.roll(moved[10], 7)                                                           # one row drifts below cosine 0.9999
    moved[10] /= np.linalg.norm(moved[10])
    with pytest.raises(SystemExit) as e:
        exec(compile(block, "regen_block_gate", "exec"), {**base, "embeddings_normalized": moved})
    assert e.value.code == 1
    wrong_ref = good.copy()
    wrong_ref[[3, 4]] = wrong_ref[[4, 3]]                                                                          # two rows swapped: a different vector per key
    with pytest.raises(SystemExit):
        exec(compile(block, "regen_block_gate", "exec"), {**base, "embeddings_normalized": wrong_ref})


def test_distinct_helpers_equal_the_old_top3_without_repeats_and_count_a_repeat_once():
    fns = [n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name in ("_distinct_idx", "_top3_distinct", "_distinct_rank")]
    assert [f.name for f in fns] == ["_distinct_idx", "_top3_distinct", "_distinct_rank"]
    rnd = np.random.RandomState(5)
    ns = {"np": np, "fact_texts_to_embed": ["t%d" % i for i in range(20)]}
    exec(compile(ast.Module(body=fns, type_ignores=[]), "helpers", "exec"), ns)
    for _ in range(50):
        sc = rnd.rand(20)
        assert ns["_top3_distinct"](sc) == [int(i) for i in np.argsort(sc)[-3:][::-1]]                         # no repeated text: exactly the old top-3
    ns["fact_texts_to_embed"] = ["A", "A", "B", "C"]
    assert ns["_top3_distinct"](np.array([0.9, 0.89, 0.88, 0.5])) == [0, 2, 3]
    assert ns["_distinct_rank"]([0, 1, 2, 3], 2) == 2 and ns["_distinct_rank"]([1, 0, 2, 3], 0) == 1


# ---------- the script's structure ----------
def test_the_regen_saves_nothing_before_the_gate_and_keeps_every_existing_check():
    assert SRC.index("# ── REPRODUCTION GATE") < SRC.index("np.save('rag_embeddings.npy'") and SRC.index("sys.exit(1)", SRC.index("REPRODUCTION GATE FAILED") - 200) > 0
    assert SRC.index("REPRODUCTION GATE FAILED") < SRC.index("# ── FULL VERIFICATION")
    for needle in ("_gmod.run_payload_gates(fact_keys, fact_texts_to_embed)", "assert _n_gates >= 20", "CONTRAST-LANGUAGE GUARD", "DISAMBIGUATION GUARD", "RANK-REGRESSION GATE", "CORRECTION-SYNC GATE",
                   "critical_queries = [", "ACCEPTED_AMBIGUOUS", "VERIFICATION FAILED", "do NOT upload a broken index", "check_facts_and_index(_locked, _served_texts)"):
        assert needle in SRC, needle
    assert SRC.index("_gmod.run_payload_gates(fact_keys, fact_texts_to_embed)") < SRC.index("fact_texts_to_embed = [_r['served_text'] for _r in _rows]")      # the 48 gates ran on the 381 SERVED rows
    assert "scripts/v20_retrieval_passages.json" in SRC.split("SOURCE_FILES = [")[1].split("]")[0]
    assert "EXPECTED_HEAD = 'cdf44c6'" in SRC and subprocess.run(["git", "merge-base", "--is-ancestor", "cdf44c6", "HEAD"], cwd=REPO).returncode == 0
    assert "prefixed = retrieval_passages" in SRC and "precompute.embed_passages(fact_texts_to_embed, fact_keys)" not in SRC.split("# ── EMBED WITH E5-BASE")[1].split("# ── FULL VERIFICATION")[0]
    assert "retrieval_passages[i][len(PASSAGE_PREFIX):][:100]" in SRC and "if fact_texts_to_embed[top_idx] == fact_text:" in SRC
    assert "_distinct_idx([i for i, t in enumerate(fact_texts_to_embed) if _kw.lower() in t.lower()])" in SRC and "_distinct_rank(order, anchor_idx)" in SRC
    assert SRC.count("_top3_distinct(") >= 4 and "np.argsort(scores)[-3:][::-1]" not in SRC
    ast.parse(SRC)


# ---------- the cell and the replay ----------
def test_the_cell_runs_the_regen_then_the_replay_only_after_a_passing_regen_and_writes_the_landing_steps():
    doc = open(os.path.join(REPO, "kaggle", "RUN_REGEN_V20_1_2026_12_21.md"), encoding="utf-8").read()
    for needle in ("DO NOT RE-RUN", "LANDED", "NOT DEPLOYED", "STANDING FOUNDER RULE", "SAFETY_IMMEDIATE", "383", "REPRODUCTION GATE", "0.9999", "44/44", "INTENDED REMOVALS", "eval_079", "eval_194", "eval_064", "eval_259", "VERDICT", "LANDING STEPS",
                   "EXPECTED_SERVED_SHA256", "rag_fact_count", "retrieve_scored", "kaggle/eval.py", "retrieval_only", "AFRICA_GIANTS", "Accelerator: None", "Internet: On", "scripts/v20_retrieval_passages.json"):
        assert needle in doc, needle
    cell = doc.split("```python")[1].split("```")[0]
    assert not any(ln.lstrip().startswith(("!", "%")) for ln in cell.splitlines()) and "w3b_replay_saved_2026_12_21 as R" in cell
    assert cell.index("kaggle/regenerate_rag_e5.py") < cell.index("if rc == 0:") < cell.index("w3b_replay_saved_2026_12_21")


def test_replay_verdict_needs_all_three_limbs_and_the_script_stops_on_a_mismatch():
    assert RP.replay_verdict(True, 0, 44, 44).startswith("PASS")
    for args in ((False, 0, 44, 44), (True, 1, 44, 44), (True, 0, 43, 44)):
        assert RP.replay_verdict(*args).startswith("FAIL")
    src = open(os.path.join(REPO, "eval", "controls", "w3b_replay_saved_2026_12_21.py"), encoding="utf-8").read()
    assert src.count("raise SystemExit(3)") >= 3 and "np.save" not in src and "rag_facts_text.json" in src and "retrieve_scored" not in src
    note = open(os.path.join(REPO, "docs", "decisions", "2026-12-21_w3b_measure_FAIL.md"), encoding="utf-8").read()
    for needle in ("1c346cc9ef", "RUN 3", "v20.1", "ADOPTED"):
        assert needle in note, needle
