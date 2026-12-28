# -*- coding: utf-8 -*-
"""The v21 index freeze (scripts/v21_index_freeze.py): the committed pin is what the repo builds, a moved row is seen, and bar (e) finds a planted ambiguity."""
import copy
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO, os.path.join(REPO, "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from scripts import v21_index_freeze as F                                       # noqa: E402
from scripts import v21_index_rows as V                                         # noqa: E402


def test_the_committed_freeze_is_what_this_repo_builds():
    d = F._read(F.OUT)
    assert d == F.build()
    assert d["counts"] == {"rows": 396, "landed_v20_1": 383, "new_v21": 13}
    assert d["vectors_status"].startswith("PLAN"), "vectors are frozen only after the replay bars pass"


def test_the_landed_rows_are_unchanged_and_the_new_rows_are_appended_last():
    keys, texts, passages = F.prospective_index()
    assert texts[:383] == F._read(F.TEXTS) and passages[:383] == [r["passage"] for r in F._read(F.PASSAGES)["rows"]]
    assert keys[383:] == list(V.build()["new_rows"]) and len(set(keys)) == 396


def test_a_changed_new_row_changes_its_own_hash_and_no_other():
    rows = copy.deepcopy(V.build()["new_rows"])
    k = "brela_what_is_brela"
    rows[k]["text"] += " x"
    keys, texts, _ = F.prospective_index(rows)
    old = {r["key"]: r["text_sha256"] for r in F._read(F.OUT)["rows"]}
    assert [key for key, t in zip(keys, texts) if F._sha(t) != old[key]] == [k]


def test_it_refuses_a_missing_row_and_a_repeated_text():
    rows = copy.deepcopy(V.build()["new_rows"])
    short = dict(list(rows.items())[1:])
    with pytest.raises(ValueError):
        F.prospective_index(short)
    rows["brela_what_is_brela"]["text"] = F._read(F.TEXTS)[0]
    with pytest.raises(ValueError, match="repeats"):
        F.prospective_index(rows)


def test_the_new_passages_use_the_production_convention():
    from scripts import precompute_rag_embeddings as P
    key = next(k for k in P._V19_ALIASES if P.embed_suffix(k))
    assert F.passage_of("Maandishi.", P._V19_ALIASES[key]) == P.embed_passages(["Maandishi."], [key])[0]
    assert F.passage_of("Maandishi.", []) == "passage: Maandishi."


def test_bar_e_fires_on_a_planted_ambiguity_and_a_dead_anchor_and_is_clean_on_the_landed_index():
    texts = F.prospective_index()[1]
    assert F.anchor_problems(texts[:383]) == []
    g = ([("g", "query: x", ["abc"]), ("ok", "query: y", ["xyz"])], {"adj"})
    assert F.anchor_problems(["1 abc", "2 ABC", "xyz"], g) == [{"guard": "g", "anchor": "abc", "matches": 2}]
    assert F.anchor_problems(["xyz"], g) == [{"guard": "g", "anchor": "abc", "matches": 0}]
    assert F.anchor_problems(["1 abc", "2 abc", "xyz"], (g[0], {"g"})) == []
    assert F.anchor_problems(["abc", "abc", "xyz"], g) == [], "a repeated served text is one fact"


def test_the_only_open_anchor_is_the_one_waiting_for_the_founder():
    """vat_output_tax_meaning also contains 'input VAT'. The regen is an R10 file, so its anchor is changed only on the founder's word; this list may only shrink."""
    known = [{"guard": "Zero-rated input VAT", "anchor": "input vat", "matches": 2}]
    assert all(p in known for p in F.build()["open_bar_e"])
    proposed = "Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT"
    assert sum(proposed.lower() in t.lower() for t in F.prospective_index()[1]) == 1, "the proposed anchor names one fact"
