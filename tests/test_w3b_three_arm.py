# -*- coding: utf-8 -*-
"""The W3b three-arm cell (2026-12-21): the alias map, the information-only terms, the bar logic and the cell text are pinned. OFFLINE (no e5)."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as P  # noqa: E402
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402
import w3b_selected_set_2026_12_21 as S  # noqa: E402


def _j(p):
    return json.load(open(os.path.join(REPO, p), encoding="utf-8"))


def test_alias_map_is_the_frozen_v19_text_of_the_115_rewritten_rows_and_is_not_in_the_real_build():
    amap = _j("eval/controls/w3b_alias_candidate_2026_12_21.json")["aliases"]
    assert set(amap) == set(_j("scripts/v20_index_rows.json")["rewrites"]) and len(amap) == 115
    old = W.v19_keys_from_archive()
    t19 = dict(zip(old["keys"], old["texts"]))
    assert all(amap[k] == t19[k] and amap[k].strip() for k in amap)
    assert not any(t in a for k, t in amap.items() for a in P._V19_ALIASES.get(k, []))      # not applied to the index build


def test_candidate_passages_change_only_the_aliased_rows_restore_state_and_keep_served_text():
    amap = _j("eval/controls/w3b_alias_candidate_2026_12_21.json")["aliases"]
    texts, keys, _ = P.build_fact_texts()
    before = {k: list(v) for k, v in P._V19_ALIASES.items()}
    base, cand = P.embed_passages(texts, keys), S.candidate_passages(P, texts, keys, amap)
    assert {k: list(v) for k, v in P._V19_ALIASES.items()} == before
    assert sorted(k for k, a, b in zip(keys, base, cand) if a != b) == sorted(amap) and len(cand) == 381
    for t, k, c in zip(texts, keys, cand):
        assert c.startswith(P.E5_PASSAGE_PREFIX + t)
        if k in amap:
            assert amap[k] in c and "Maneno ya kawaida ya swali:" in c

    class _Reverted:                        # a key whose aliases the R15 rank check reverted would silently drop the candidate alias
        _V19_REVERTED = frozenset([next(iter(amap))])
        _V19_ALIASES = P._V19_ALIASES
        embed_passages = staticmethod(P.embed_passages)
    with pytest.raises(AssertionError):
        S.candidate_passages(_Reverted, texts, keys, amap)


def test_bar_b_prime_fires_both_ways_and_selection_not_rank_decides_it():
    ok = {"a": {"selected": True}, "b": {"selected": True}}
    assert S.bar_b_prime(ok)["pass"] and S.bar_b_prime(ok)["lost_from_selected"] == 0
    bad = S.bar_b_prime({"a": {"selected": True}, "b": {"selected": False}})
    assert not bad["pass"] and bad["lost_ids"] == ["b"]
    keys = ["k0", "k1", "k2", "k3"]
    assert S.classify_control("k2", keys, [0, 1, 2], [0, 1, 2, 3]) == (True, False)       # shown at rank 3: selected, strict bar would call it lost
    assert S.classify_control("k2", keys, [0, 1], [0, 1, 2, 3]) == (False, False)
    assert S.classify_control("k0", keys, [0], [0, 1, 2, 3]) == (True, True)
    assert S.classify_control("vat_registration_threshold", ["vat_registration_threshold_annual", "x"], [0], [0, 1]) == (True, True)    # mapped successor
    assert S.classify_control("course_fee", ["z"], [0], [0]) == (False, False)                                                        # dropped key stays lost
    assert "(b') FAIL" in S.verdict(True, False) and "NOT CHECKED HERE" in S.verdict(True, True)


def test_information_terms_come_from_each_lost_keys_own_approved_text():
    terms = _j("eval/controls/w3b_key_terms_2026_12_21.json")["terms"]
    assert set(terms) == {r["v19_key"] for r in _j("eval/results/w3b_diagnosis_2026_12_21.json")["lost_rows"]} and len(terms) == 50
    t20 = dict(zip(P.build_fact_texts()[1], P.build_fact_texts()[0]))
    old = W.v19_keys_from_archive()
    t19 = dict(zip(old["keys"], old["texts"]))
    removed = set(_j("scripts/v20_index_rows.json")["removed"])
    for k, v in terms.items():
        assert v["from"] == ("v19" if k in removed else "v20")
        assert v["term"].lower() in (t19 if k in removed else t20)[k].lower(), k
    assert S.term_in_selected("TZS 200,000,000", ["kizingiti tzs 200,000,000"]) and not S.term_in_selected("x", [None, ""])


def test_the_cell_states_the_bars_the_after_the_fact_reason_and_that_nothing_is_landed():
    doc = open(os.path.join(REPO, "kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md"), encoding="utf-8").read()
    for needle in ("(b')", "AFTER seeing the 2026-12-21 result", "does NOT apply to or rescue", "NOT RUN", "SELECTED or DROPPED", "SAFETY_IMMEDIATE", *S.MAGNETS):
        assert needle in doc, needle
    cell = doc.split("```python")[1].split("```")[0]
    assert "w3b_selected_set_2026_12_21 as W" in cell and not any(ln.lstrip().startswith(("!", "%")) for ln in cell.splitlines())
    src = open(os.path.join(REPO, "eval/controls/w3b_selected_set_2026_12_21.py"), encoding="utf-8").read()
    assert src.count("raise SystemExit(3)") >= 2 and "np.save" not in src
    assert S.MAGNETS == ["sdl_calculation_example", "vat_withholding_agent_who", "sdl_no_return_if_not_required", "nssf_deducted_but_not_remitted_benefits"]
