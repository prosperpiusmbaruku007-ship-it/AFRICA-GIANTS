# -*- coding: utf-8 -*-
"""The W3b v20_v19vec arm (2026-12-21): construction, bar b'', slot-taker classes, the guard harness and the cell are pinned. OFFLINE (no e5)."""
import io
import json
import os
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as P  # noqa: E402
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402
import w3b_v19vec_2026_12_21 as V  # noqa: E402


def _j(p):
    return json.load(open(os.path.join(REPO, p), encoding="utf-8"))


def _landed_v20_381_emb():
    """The landed 381-row v20 embeddings, read from git (efc157e): after the v20.1 landing the working tree holds the 383-row index."""
    blob = subprocess.run(["git", "show", "efc157e:kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout
    return np.load(io.BytesIO(blob))


@pytest.fixture(scope="module")
def indexes():
    old = W.v19_keys_from_archive()
    blob = subprocess.run(["git", "show", W.V19_COMMIT + ":kaggle/rag_embeddings.npy"], cwd=REPO, check=True, capture_output=True).stdout
    emb19 = np.load(io.BytesIO(blob))
    emb20 = _landed_v20_381_emb()      # 2026-12-21 (v20.1 landing): the landed 381-row v20 index from git, not the working tree
    _t, keys20, _d = P.build_fact_texts()
    return list(old["keys"]), emb19, list(keys20), emb20


def test_the_arm_is_the_exact_v19_vector_by_key_except_the_five_exceptions_new_rows_and_removed_keys(indexes):
    keys19, emb19, keys20, emb20 = indexes
    mat, replaced = V.build_v19vec(emb19, keys19, emb20, keys20)
    new = set(_j("scripts/v20_index_rows.json")["new_rows"])
    removed = set(_j("scripts/v20_index_rows.json")["removed"])
    both = {k for k in keys20 if k in set(keys19)}
    assert mat.shape == emb20.shape == (381, 768) and len(both) == 360 and len(replaced) == 355
    assert set(replaced) == both - set(V.EXCEPTIONS) and all(k in both for k in V.EXCEPTIONS) and len(V.EXCEPTIONS) == 5
    assert not (new & set(replaced)) and not (removed & set(keys20)) and len(new) == 21
    assert V.check_v19vec_rows(mat, replaced, emb19, keys19, emb20, keys20) == []
    pos19 = {k: j for j, k in enumerate(keys19)}
    for j, k in enumerate(keys20):
        want = emb19[pos19[k]] if k in set(replaced) else emb20[j]
        assert np.array_equal(mat[j], want)
    assert all(np.array_equal(mat[keys20.index(k)], emb20[keys20.index(k)]) for k in V.EXCEPTIONS)       # the exceptions keep v20 vectors
    assert all(np.array_equal(mat[keys20.index(k)], emb20[keys20.index(k)]) for k in new)                # so do the new rows
    # the inputs are untouched
    assert not np.shares_memory(mat, emb20)


def test_check_v19vec_rows_fires_on_a_planted_wrong_row(indexes):
    keys19, emb19, keys20, emb20 = indexes
    mat, replaced = V.build_v19vec(emb19, keys19, emb20, keys20)
    mat = mat.copy()
    mat[keys20.index(replaced[0])] += 1e-3            # one vector no longer equals the recorded v19 vector
    assert V.check_v19vec_rows(mat, replaced, emb19, keys19, emb20, keys20) == [replaced[0]]
    mat2, rep2 = V.build_v19vec(emb19, keys19, emb20, keys20)
    assert V.check_v19vec_rows(mat2, rep2[1:], emb19, keys19, emb20, keys20)        # a dropped replacement is also caught


def test_bar_b_double_prime_counts_only_v19_selected_drops_and_reports_intended_removals_separately():
    k1 = {"a": "k_a", "b": "k_b", "c": "brela_partnership_registration", "d": "trademark_renewal_period", "e": "k_e"}
    sel19 = {"a": True, "b": True, "c": True, "d": True, "e": False}
    arm = {"a": True, "b": False, "c": False, "d": False, "e": False}
    r = V.bar_b_double_prime(sel19, arm, k1)
    assert r["lost_ids"] == ["b"] and r["lost"] == 1 and not r["pass"]
    assert set(r["intended_removals"]) == {"c", "d"} and r["never_selected_under_v19"] == ["e"]            # e (eval_192's shape) cannot count as lost
    assert V.bar_b_double_prime(sel19, {**arm, "b": True}, k1)["pass"]                                 # intended removals and never-selected do not fail the bar
    assert V.INTENDED_REMOVAL_KEYS == {"brela_partnership_registration": "eval_079", "trademark_renewal_period": "eval_194"}


def test_the_founders_numbers_are_reproduced_from_the_uploaded_three_arm_result_when_it_is_present():
    ref = _j("eval/results/w3b_retrieval_measure_2026_12_21.json")["controls"]
    assert {i: c["v19_rank1_key"] for i, c in ref.items() if c["v19_rank1_key"] in V.INTENDED_REMOVAL_KEYS} == {"eval_079": "brela_partnership_registration", "eval_194": "trademark_renewal_period"}
    assert V.ARMS == ["v19", "v20", "v20_v19vec"]
    assert V.classify_key("vat_required_from_first_day_of_month", set(_j("scripts/v20_index_rows.json")["new_rows"])) == "NEW"
    assert V.classify_key("gn487a_msaidizi_definition", set()) == "EXCEPTION" and V.classify_key("paye_penalty_rate", set()) == "NEITHER"


def test_the_guard_harness_extracts_the_committed_guards_and_fires_both_ways():
    crit = V.extract_guards(os.path.join(REPO, "kaggle", "regenerate_rag_e5.py"))
    assert len(crit) == 109 and all(len(c) == 3 and c[2] for c in crit)
    texts = ["alpha " + crit[0][2][0], "unrelated beta", "unrelated gamma", "Faini ya chini kabisa kwa mgeni (asiye raia) anayevunja GN 487A ni 10,000,000"]
    nf = np.eye(4, 8)
    one = [crit[0]]

    def enc_hit(q):                      # the query points at row 0, which carries the anchor
        return np.eye(1, 8, 0)[0]

    def enc_miss(q):                     # the query points at an unrelated row
        return np.eye(1, 8, 2)[0] + 0.0
    nf2 = np.array([[1, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0]], float)
    assert V.run_guards(nf2, texts, enc_hit, one)["critical:" + crit[0][0]] is True            # fires PASS when the anchor row is retrieved
    # three unrelated rows fill the top 3 -> the anchor row is outside it, the guard must FAIL
    texts_far = ["unrelated a", "unrelated b", "unrelated c", texts[3]] + ["alpha " + crit[0][2][0]]
    nf3 = np.eye(5, 8)

    def enc_far(q):
        v = np.zeros(8); v[0] = v[1] = v[2] = 1.0
        return v
    assert V.run_guards(nf3, texts_far, enc_far, one)["critical:" + crit[0][0]] is False        # and fails when it is not
    out = V.run_guards(nf2, texts, enc_hit, one)
    assert set(out) == {"critical:" + crit[0][0], "contrast:NSSF 120k", "disambiguation:eval_380"} and out["contrast:NSSF 120k"] is False


def test_the_cell_states_the_frozen_bars_the_intended_removals_and_that_nothing_is_landed_and_runs_the_v19vec_script():
    doc = open(os.path.join(REPO, "kaggle", "RUN_W3B_SELECTED_SET_2026_12_21.md"), encoding="utf-8").read()
    nxt = doc.split("# RUN 2")[1].split("# NEXT RUN 3:")[0]
    for needle in ("(b'')", "FROZEN", "INTENDED REMOVALS", "eval_079", "eval_194", "ALREADY RUN", "SAFETY_IMMEDIATE", "REJECTED", "NEW", "EXCEPTIONS", "NEITHER", "355", "council_service_levy_non_corporate_schedule_conflict_current",
                   "gn487a_penalty_noncitizen"):
        assert needle in nxt, needle
    assert "full regen" in nxt.lower()
    cell = nxt.split("```python")[1].split("```")[0]
    assert "w3b_v19vec_2026_12_21 as V" in cell and not any(ln.lstrip().startswith(("!", "%")) for ln in cell.splitlines())
    assert "DO NOT RE-RUN" in doc.split("# RUN 2")[0]
    src = open(os.path.join(REPO, "eval", "controls", "w3b_v19vec_2026_12_21.py"), encoding="utf-8").read()
    assert src.count("raise SystemExit(3)") >= 4 and "np.save" not in src and ".encode(passages" not in src
    note = open(os.path.join(REPO, "docs", "decisions", "2026-12-21_w3b_measure_FAIL.md"), encoding="utf-8").read()
    for needle in ("2e9ca5036a", "REJECTED", "FROZEN AFTER THIS", "(b'')", "eval_079", "eval_194", "AFTER seeing the results"):
        assert needle in note, needle
    pend = open(os.path.join(REPO, "docs", "regen_pending.md"), encoding="utf-8").read()
    assert "GOLD RE-CHECK QUEUE" in pend and "eval_079" in pend and "eval_194" in pend
