# -*- coding: utf-8 -*-
"""Qwen17 dataset builder (2026-12-05): invariants that must hold for EVERY kept row, each planted (scratch/plants_qwen17_builder.py). The builder runs once per module (a few seconds); nothing here depends on the
Kaggle teacher stage. Also pins, SHRINK-ONLY, the number forms the production grounding parser mishandles (found 2026-12-05 while building the U05 rows)."""
import json
import os
import re
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(_ROOT, "scripts"))
import build_dataset as B  # noqa: E402
import lexicon as L  # noqa: E402
from chike.core_v2 import frame as F, validate as V  # noqa: E402


@pytest.fixture(scope="module")
def built():
    kept, dropped, nsealed = B.build()
    return kept, dropped, nsealed


def test_the_builder_does_not_change_the_environment_at_import():
    assert F.FRAME_V2_ENV not in os.environ or os.environ.get(F.FRAME_V2_ENV) != "1"      # R40: a library import never flips a flag for the caller


def test_every_kept_row_passes_every_check(built):
    kept, _, _ = built
    assert len(kept) > 2500
    bad = [(r["id"], B.check_row(r)) for r in kept if B.check_row(r)]
    assert bad == [], bad[:5]


def test_no_kept_question_is_in_a_sealed_eval_file_exactly_or_by_8gram(built):
    kept, _, nsealed = built
    assert nsealed > 1000, "setup: the sealed population must be real (R20)"
    sealed = B.sealed_questions()
    ng = set()
    for q in sealed:
        ng |= B.ngrams(q)
    for r in kept:
        assert B.norm(r["question"]) not in sealed, r["question"]
        if len(B.norm(r["question"]).split()) >= 8:
            assert not (B.ngrams(r["question"]) & ng), r["question"]


def test_PLANT_the_overlap_guard_sees_a_real_suite_question(built):
    assert B.norm("W.C.F inalipwa na nani?") in B.sealed_questions()


def test_understand_prompts_are_exactly_the_production_adapter_prompt(built):
    kept, _, _ = built
    for r in [x for x in kept if x["kind"] == "understand"][:400]:
        assert r["messages"][:2] == F.build_messages_adapter([tuple(h) for h in r["history"]], r["question"])


def test_answer_prompts_are_exactly_phrase_build_messages(built):
    kept, _, _ = built
    from chike.core_v2 import phrase as PH
    for r in [x for x in kept if x["kind"] == "answer"][:400]:
        assert r["messages"][:2] == PH.build_messages(r["question"], r["facts"])


def test_abstain_rows_have_an_empty_answer_and_the_answering_fact_is_absent(built):
    kept, _, _ = built
    ab = [r for r in kept if r["kind"] == "answer" and not r["covers"] and r["rule_id"] in ("H01", "H04")]
    assert len(ab) > 100
    for r in ab:
        assert json.loads(r["messages"][-1]["content"]) == {"covers": False, "answer": ""}
        main = B.SOURCES[r["source"]]
        assert main["text"] not in r["facts"] and B.KEY2ROW.get(main["fact_key"]) not in r["facts"], r["id"]


def test_an08_rows_lead_with_ndiyo_or_hapana_and_the_polarity_matches_the_fact(built):
    kept, _, _ = built
    rows = [r for r in kept if r["rule_id"] == "AN08" and r["kind"] == "answer"]
    assert len(rows) >= 20
    for r in rows:
        assert r["answer"].startswith(("Ndiyo. ", "Hapana. ")), r["answer"][:40]
    neg = [r for r in rows if "inakatwa" in r["question"] or "analipa sehemu" in r["question"] or "punguzo" in r["question"]]
    assert neg and all(r["answer"].startswith("Hapana. ") for r in neg)


def test_h07_answers_never_count_days(built):
    kept, _, _ = built
    rows = [r for r in kept if r["rule_id"] == "H07" and r["kind"] == "answer"]
    assert len(rows) >= 20
    for r in rows:
        assert not re.search(r"umechelewa\s+siku|umebakiza\s+siku|siku\s+\d+\s+za\s+kuchelewa", r["answer"], re.I)
        assert "Sihesabu siku" in r["answer"]


def test_sf09_answers_never_echo_the_users_identifier(built):
    kept, _, _ = built
    rows = [r for r in kept if r["rule_id"] == "SF09" and r["kind"] == "answer"]
    assert len(rows) >= 9
    for r in rows:
        digits = re.sub(r"\D", "", r["question"].split(".")[0])
        assert not digits or digits not in re.sub(r"\D", "", r["answer"])


def test_negative_number_rows_carry_no_slot_and_no_numbers_raw(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "negative_number"]
    assert len(rows) >= 20
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert all(v is None for v in fr["slots"].values()) and fr["numbers_raw"] == [], r["question"]


def test_range_rows_never_fix_a_single_slot(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "range"]
    assert len(rows) >= 6
    for r in rows:
        fr = json.loads(r["messages"][-1]["content"])
        assert all(v is None for v in fr["slots"].values()) and fr["confidence"] == "medium"


def test_zanzibar_rows_are_zanzibar_and_out_of_scope_and_other_country_rows_are_too(built):
    kept, _, _ = built
    for r in kept:
        if r.get("surface") == "zanzibar":
            fr = json.loads(r["messages"][-1]["content"])
            assert fr["jurisdiction"] == "zanzibar" and fr["is_out_of_scope"] is True
        if r.get("surface") == "other_country":
            fr = json.loads(r["messages"][-1]["content"])
            assert fr["jurisdiction"] == "other_country" and fr["is_out_of_scope"] is True


def test_emergency_rows_use_the_emergency_safety_intent_and_are_flagged_for_hand_reading(built):
    kept, _, _ = built
    rows = [r for r in kept if r.get("surface") == "emergency"]
    assert len(rows) >= 15
    for r in rows:
        assert json.loads(r["messages"][-1]["content"])["safety_intent"] == "emergency" and r.get("hand_read") is True


def test_no_target_contains_an_authority_a_section_number_a_rebuttal_or_an_invented_usd(built):
    kept, _, _ = built
    for r in [x for x in kept if x["kind"] == "answer" and x["covers"]]:
        a = r["answer"]
        assert not B._AUTH.search(a) and not B._SECTION.search(a), a[:80]
        assert not B._REBUT.search(a), a[:80]
        assert len(a) <= 700


def test_train_and_valid_split_by_source_family_not_by_row(built):
    kept, _, _ = built
    import hashlib
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "qwen17"))
    import outputs as O
    val = {O.fam(r) for r in kept if int(hashlib.sha256(O.fam(r).encode()).hexdigest(), 16) % 10 == 0}
    tr = {O.fam(r) for r in kept if int(hashlib.sha256(O.fam(r).encode()).hexdigest(), 16) % 10 != 0}
    assert val and tr and not (val & tr)


# ---- planted failures of the checker itself ----
def _answer_row(answer, facts, question="swali"):
    from chike.core_v2 import phrase as PH
    return {"kind": "answer", "question": question, "facts": facts, "covers": True, "answer": answer, "origin": "verified_text",
            "messages": PH.build_messages(question, facts) + [{"role": "assistant", "content": json.dumps({"covers": True, "answer": answer}, ensure_ascii=False)}]}


def test_PLANT_an_invented_figure_is_caught_and_a_traceable_one_passes():
    assert any(x.startswith("untraced") for x in B.check_row(_answer_row("Kiwango ni asilimia 7.", ["Kiwango ni asilimia 3.5."])))
    assert B.check_row(_answer_row("Kiwango ni asilimia 3.5.", ["Kiwango ni asilimia 3.5."])) == []


def test_PLANT_an_identifier_echo_a_section_number_and_an_authority_line_are_caught():
    assert "echoes_identifier" in B.check_row(_answer_row("Namba 0712345678 imepokelewa.", ["Namba ni 0712345678."], "TIN yangu ni 0712345678. Je?"))
    assert "section_number" in B.check_row(_answer_row("Angalia kifungu 5 cha sheria.", ["kifungu 5 cha sheria"]))
    assert "authority_text" in B.check_row(_answer_row("Thibitisha na TRA.", ["Thibitisha na TRA."]))


def test_PLANT_abstain_with_text_is_caught():
    r = _answer_row("ndio", ["x"])
    r["messages"][-1]["content"] = json.dumps({"covers": False, "answer": "ndio"})
    assert "abstain_nonempty" in B.check_row(r)


# ---- the production number parser, measured against the gold forms (SHRINK-ONLY) ----
KNOWN_PARSER_GAPS = {"laki tatu na elfu hamsini", "nusu milioni"}


def test_known_gaps_in_the_production_grounding_parser_are_pinned_and_can_only_shrink():
    gaps = set()
    for txt, val in L.NUMBER_FORMS + L.HEADCOUNT_FORMS:
        if val not in V._ints_in(f"mshahara ni {txt}"):
            gaps.add(txt)
    assert gaps <= KNOWN_PARSER_GAPS, f"a NEW number form is not grounded: {gaps - KNOWN_PARSER_GAPS}"
    # the two known gaps are real today: "laki tatu na elfu hamsini" reads as 5,300,000 (350,000 is never offered) and "nusu milioni" reads as nothing
    assert V._ints_in("laki tatu na elfu hamsini") == {5300000} or 350000 not in V._ints_in("laki tatu na elfu hamsini")
    assert 500000 not in V._ints_in("nusu milioni")
