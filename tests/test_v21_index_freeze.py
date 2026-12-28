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


def test_every_replay_anchor_names_exactly_one_row_of_the_frozen_index():
    """Founder, 2026-12-28 (docs/decisions/2026-12-28_v21_guard_anchor.md). The exceptions are the FOUR guards the regen itself adjudicated earlier (every row they match states the same correct fact), listed here with
    their counts so that a new ambiguity, or a new row under an old exception, fails."""
    texts = set(F.prospective_index()[1])
    queries, accepted = F.regen_guards()
    counts = {(n, a): sum(a.lower() in t.lower() for t in texts) for n, _q, anchors in queries for a in anchors}
    assert len(queries) == 109 and len(counts) == 116
    assert {k: c for k, c in counts.items() if c != 1} == {
        ("OSHA/WCF small-count (Q14 verbatim)", "osha husajili"): 2, ("OSHA/WCF small-count (Q14 verbatim)", "wcf huanza"): 2, ("OSHA/WCF small-count (Q14 verbatim)", "mfanyakazi wa kwanza"): 4,
        ("Council service levy is 0.25 percent (Finance Act 2025; was the 0.3 ceiling guard)", "asilimia 0.25 ya mauzo"): 2, ("Council service levy non-corporate conflict (new fact)", "non-corporate"): 2,
        ("PAYE payment deadline (coverage batch 2026-11-13)", "ifikapo tarehe 7 ya mwezi unaofuata"): 3}
    assert len(accepted) == 4 and "Zero-rated input VAT" not in accepted
    assert F.build()["open_bar_e"] == []


def test_the_zero_rated_guard_names_the_row_that_carries_its_claim():
    keys, texts, _p = F.prospective_index()
    anchor = next(a for n, _q, a in F.regen_guards()[0] if n == "Zero-rated input VAT")
    assert anchor == ["Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT"]
    hit = [t for t in texts if anchor[0].lower() in t.lower()]
    assert len(hit) == 1 and hit[0] != texts[keys.index("vat_output_tax_meaning")]
    assert "input vat" in texts[keys.index("vat_output_tax_meaning")].lower(), "the reason: the old anchor also named the new row"
