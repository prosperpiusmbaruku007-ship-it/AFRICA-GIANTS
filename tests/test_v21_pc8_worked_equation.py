# -*- coding: utf-8 -*-
"""v21 PC8 (founder, 2026-12-29): a figure that is in neither the question nor a shown fact is accepted ONLY when it equals the recomputed result of an equation stated in the reply whose operands all appear in the question or
the shown facts, or are the verified result of an EARLIER equation in the same reply (amended the same day, before any v21 run). Any mismatch still fires. Tested on production's checker (checker.trace_check, locality.trace, phrase.check_phrased) and on the stage-2 figure instrument (V4, eval_scoring_v21)."""
import importlib.util
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from chike import locality, worked_equation as WE                              # noqa: E402
from chike.core_v2 import checker, phrase as PH                                # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ES = _load("es_pc8", "scripts/qwen17/eval_scoring_v21.py")
SDL = "Kiwango cha SDL ni asilimia 3.5 ya mishahara yote, kwa mwajiri mwenye wafanyakazi 10 au zaidi (Sheria ya Fedha 2025)."
PAYE = "270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = 20,000 + 20% ya kinachozidi 520,000."
Q = "Nina wafanyakazi 12, mishahara jumla ni TZS 6,200,000. SDL ni ngapi?"


def v4(q, facts, answer):
    row = {"id": "x", "kind": "answer", "question": q, "facts": facts, "messages": [{"role": "assistant", "content": json.dumps({"covers": True, "answer": "g"})}]}
    return ES.score_answer(row, json.dumps({"covers": True, "answer": answer}))["figures_not_in_question_or_facts"]


def verdicts(q, facts, answer):
    """every instrument's answer to 'is every figure accepted?'"""
    return {"checker": checker.trace_check(answer, facts + [q])[0], "locality": locality.trace(answer, q, facts, [q])[0], "phrased": PH.check_phrased(answer, facts, [q], question=q)[0], "V4": not v4(q, facts, answer)}


ALL = {"checker": True, "locality": True, "phrased": True, "V4": True}
NONE = {k: False for k in ALL}


@pytest.mark.parametrize("q, facts, answer", [
    (Q, [SDL], "SDL ni asilimia 3.5 ya mishahara yote: 3.5% × TZS 6,200,000 = TZS 217,000."),
    (Q, [SDL], "Asilimia 3.5 ya TZS 6,200,000 = TZS 217,000 kwa mwezi."),
    (Q, [SDL], "SDL ni TZS 217,000 (6,200,000 x 3.5% = 217,000/=)."),
    (Q, [SDL], "SDL = 3.5% * TZS 6,200,000 = **TZS 217,000**"),
    ("Mshahara wa 420,000 unakatwa PAYE ngapi?", [PAYE], "PAYE: (TZS 420,000 − TZS 270,000) × 8% = TZS 12,000."),
    ("Mshahara wa 700,000 unakatwa PAYE ngapi?", [PAYE], "PAYE: TZS 20,000 + 20% × (700,000 - 520,000) = TZS 56,000."),
    ("NSSF jumla ni asilimia ngapi?", ["Mwajiri asilimia 10 na mfanyakazi 10%."], "NSSF: 10% + 10% = 20%."),
], ids=["percent times amount", "asilimia ya", "in brackets, /=", "bold", "minus then times", "band base plus", "percent sum"])
def test_a_correct_worked_equation_passes_everywhere(q, facts, answer):
    assert verdicts(q, facts, answer) == ALL


@pytest.mark.parametrize("answer", [
    "SDL: 3.5% × TZS 6,200,000 = TZS 271,000.",                                 # wrong result
    "SDL: 3.5% × TZS 6,200,000 = TZS 217,001.",                                 # off by one: exact, no tolerance
    "SDL: 4% × TZS 6,200,000 = TZS 248,000.",                                   # the rate is from nowhere, the arithmetic is right
    "SDL: 3.5% × TZS 6,500,000 = TZS 227,500.",                                 # the amount is from nowhere
    "SDL: 10% × TZS 6,200,000 = TZS 620,000.",                                  # 10 is in the fact, but as a headcount: not a rate
    "SDL ni TZS 217,000.",                                                      # right figure, no equation stated
    "SDL kwa TZS 6,200,000 ni TZS 217,000 kwa asilimia 3.5.",                   # all the parts, still no equation
    "SDL: 3.5% × TZS 6,200,000 = TZS 217,000, pamoja na ada ya TZS 45,000.",    # a good equation does not excuse another figure
    "SDL: 99 + mshahara 3.5% × TZS 6,200,000 = TZS 217,000.",                   # the equation as written has another term
    "SDL: 3.5% × TZS 6,200,000 = milioni 217,000.",                             # another value than the one computed
], ids=["wrong result", "off by one", "rate from nowhere", "amount from nowhere", "headcount used as a rate", "no equation", "parts only", "extra figure", "cut term", "scale word"])
def test_everything_else_still_fires_everywhere(answer):
    assert verdicts(Q, [SDL], answer) == NONE


def test_a_false_equation_fires_even_when_its_result_is_a_known_figure():
    q = "Nina wafanyakazi 12, mishahara jumla ni TZS 6,200,000, nimelipa TZS 45,000. SDL ni ngapi?"
    bad = "SDL: 3.5% × TZS 6,200,000 = TZS 45,000."
    assert verdicts(q, [SDL], bad) == NONE and v4(q, [SDL], bad) == ["45000"]
    assert verdicts(q, [SDL], "Umelipa TZS 45,000.") == ALL, "positive control: the figure alone traces"


PAYE_Q = "Mshahara wa 420,000 unakatwa PAYE ngapi?"
CHAIN = "TZS 420,000 − TZS 270,000 = TZS 150,000, kisha 8% × TZS 150,000 = TZS 12,000."


def test_a_verified_result_is_an_operand_of_a_later_equation():
    """AMENDED 2026-12-29 (founder, before any v21 run). Until then this test asserted the opposite, because the first rule named the question and the shown facts only."""
    assert verdicts(PAYE_Q, [PAYE], CHAIN) == ALL and v4(PAYE_Q, [PAYE], CHAIN) == []


@pytest.mark.parametrize("answer, figure", [
    ("TZS 420,000 − TZS 270,000 = TZS 160,000, kisha 8% × TZS 160,000 = TZS 12,800.", "12800"),                   # the first step does not compute; the second does
    ("TZS 420,000 − TZS 260,000 = TZS 160,000, kisha 8% × TZS 160,000 = TZS 12,800.", "12800"),                   # the first step computes from a figure that is from nowhere: not verified
    ("Kinachozidi ni TZS 150,000, kisha 8% × TZS 150,000 = TZS 12,000.", "12000"),                                # the intermediate is stated without an equation
    ("8% × TZS 150,000 = TZS 12,000, kwa kuwa TZS 420,000 − TZS 270,000 = TZS 150,000.", "12000"),                # proved only LATER
    ("TZS 420,000 − TZS 270,000 = TZS 150,000, kisha 8% × TZS 150,000 = TZS 12,500.", "12500"),                   # the second step does not compute
    ("TZS 420,000 − TZS 270,000 = TZS 150,000, kisha 9% × TZS 150,000 = TZS 13,500.", "13500"),                   # the second step's rate is from nowhere
], ids=["wrong first step", "unverified first step", "intermediate without an equation", "proved later", "wrong second step", "second rate from nowhere"])
def test_a_chain_with_anything_unverified_still_fires(answer, figure):
    assert verdicts(PAYE_Q, [PAYE], answer) == NONE and figure in v4(PAYE_Q, [PAYE], answer)


def test_a_proved_amount_is_not_a_proved_rate():
    q, f = "Nina 20 na 5, na mauzo ya TZS 1,000,000.", ["Kiwango ni asilimia 3."]
    assert verdicts(q, f, "20 − 5 = 15, kisha 3% × TZS 1,000,000 = TZS 30,000.") == ALL
    assert verdicts(q, f, "20 − 5 = 15, kisha 15% × TZS 1,000,000 = TZS 150,000.") == NONE


def test_an_amount_the_question_says_in_words_is_in_the_question():
    q = "tuna vijana watatu, kila mmoja laki tatu na nusu, WCF ni ngapi"
    f = ["WCF ni asilimia 0.5 ya mishahara yote ya mwezi."]
    a = "WCF: 3 × TZS 350,000 × 0.5% = TZS 5,250."
    assert verdicts(q, f, a) == ALL
    assert verdicts(q, f, a.replace("350,000", "340,000").replace("5,250", "5,100")) == NONE
    assert not checker.trace_check("Mshahara ni TZS 350,000.", f + [q])[0], "outside a verified equation nothing changes"


@pytest.mark.parametrize("text, want", [
    ("laki 6", {600000}), ("milioni mbili na nusu", {2500000}), ("miezi mitatu", {3}), ("450k", {450000}), ("watu kumi na mbili", {12}), ("elfu 80", {80000}), ("TZS 4,800,000", {4800000}), ("milioni 38", {38000000}), ("laki 4 na nusu", {450000}), ("kila mmoja laki tatu", {300000}),
])
def test_what_counts_as_stated(text, want):
    plain, pct = WE.stated([text])
    assert {int(x) for x in plain} == want and not pct


def test_rates_and_amounts_are_kept_apart():
    plain, pct = WE.stated(["Asilimia 3.5 kwa wafanyakazi 10; pia 18%"])
    assert {float(x) for x in pct} == {3.5, 18} and {float(x) for x in plain} == {10}


@pytest.mark.parametrize("text", ["Mishahara 270,001-520,000 = 8% ya kinachozidi 270,000", "TZS 500,000 – 1,000,000 = TZS 95,000", "hadi TZS 270,000 = sifuri", "Tarehe 30/6/2026", "520,001 - 760,000 = 20%", "NSSF = 20%", "= 5", "3 × = 4", "(5 × 3 = 15"])
def test_ranges_ladders_and_dates_are_not_false_equations(text):
    assert WE.read(text, ["1"])[1] == []


def test_production_checker_without_an_equation_is_unchanged():
    for a, ok in (("Kiwango ni asilimia 3.5.", True), ("Kiwango ni asilimia 4.", False), ("", False)):
        assert checker.trace_check(a, [SDL])[0] is ok
    assert checker.trace_check("Kiwango ni 4 na 7.", [SDL]) == (False, ["4", "7"])


def test_a_named_subject_still_limits_the_operands_to_its_own_facts():
    q = "Withholding ya riba (interest) kwa TZS 1,000,000 ni ngapi?"
    own, other = "Zuio la riba (interest withholding) ni asilimia 10.", "Zuio la pango ni asilimia 15."
    assert locality.trace("10% × TZS 1,000,000 = TZS 100,000", q, [own, other], [q])[0]
    assert not locality.trace("15% × TZS 1,000,000 = TZS 150,000", q, [own, other], [q])[0], "15% is a shown fact, but about rent"


# ---- the stage-2 scorer: a v21 file beside the frozen v19 / v20 one
def test_the_v21_scorer_changes_only_the_figure_list_and_leaves_the_frozen_module_as_it_was():
    row = {"id": "x", "kind": "answer", "rule_id": "R", "category": "C", "question": Q, "facts": [SDL], "messages": [{"role": "assistant", "content": json.dumps({"covers": True, "answer": "g"})}]}
    good, bad = [json.dumps({"covers": True, "answer": a}) for a in ("3.5% × TZS 6,200,000 = TZS 217,000", "3.5% × TZS 6,200,000 = TZS 217,001")]
    old, new = ES.ES.score_answer(row, good), ES.score_answer(row, good)
    assert old["figures_not_in_question_or_facts"] == ["217000"] and new["figures_not_in_question_or_facts"] == []
    assert {k: v for k, v in old.items() if k != "figures_not_in_question_or_facts"} == {k: v for k, v in new.items() if k != "figures_not_in_question_or_facts"}
    before = ES.ES.score_answer
    n = "answer_figures_not_in_question_or_facts"
    assert ES.score([row], {"x": good})[n]["n"] == 0 and ES.score([row], {"x": bad})[n]["n"] == 1
    assert ES.score([row], {"x": good})["per_rule"]["R"]["ok"] == 1
    assert ES.ES.score_answer is before and ES.ES.score([row], {"x": good})[n]["n"] == 1, "the v20 number stays reproducible"
    assert ES.score_answer(row, "not json") == {"valid_json": False}


def test_the_bar_itself_is_untouched():
    DR = _load("dr_pc8", "scripts/qwen17/decision_rules.py")
    tables = [t for t in vars(DR).values() if isinstance(t, dict) and "valid_fabricated_figure_fraction_max" in t]
    assert tables and all(t["valid_fabricated_figure_fraction_max"] == 0.02 for t in tables)


def test_n4_still_fires_on_a_located_wrong_value_inside_an_equation(monkeypatch):
    """N4 (locked wrong patterns) does not ask where a figure comes from, so PC8 does not touch it: a worked result that hits a locked wrong pattern is still counted and read by a person."""
    monkeypatch.syspath_prepend(os.path.join(REPO, "scripts"))
    ev = _load("ev_pc8", "scripts/qwen17/eval_sealed_v19.py")
    locked = {"fine": {"fact": "f", "wrong_patterns": [r"adhabu.*100,000"], "primary_source": "s"}}
    assert ev.wrong_values("Adhabu: 5% × TZS 2,000,000 = TZS 100,000.", locked) == ["fine"]
