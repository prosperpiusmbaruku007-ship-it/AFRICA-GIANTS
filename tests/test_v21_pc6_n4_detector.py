# -*- coding: utf-8 -*-
"""v21 PC6 (master plan C4): the "located wrong value" detector (sealed N4, and the training-pair gate) accused a CORRECT body. The accident-reporting patterns are `wcf.*siku 30` and `wcf.*siku 14`: they join "WCF" to a
deadline that belongs to another duty (a new employer REGISTERS within 30 days; an employee reports a DISEASE within 14 working days). The bar stays 0; only the check changes. No sealed text was read: these bodies are
authored from the two locked facts. R26: the correct bodies must pass AND the planted wrong values must still fire."""
import importlib.util
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CLF = _load("clf_pc6", "scripts/check_locked_facts.py")
FACTS = CLF.load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json"))
KEYS = {"wcf_accident_reporting", "wcf_accident_reporting_deadline"}


def hits(body, field="answer_sw"):
    return {f["fact_key"] for f in CLF.check_pair({"id": "t", field: body}, FACTS)} & KEYS


CORRECT = [
    "Mwajiri mpya anatakiwa kujisajili WCF ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza.",
    "Mwajiri ajisajili WCF ndani ya siku 30; ajali iripotiwe ndani ya siku 7 tangu apokee taarifa.",
    "Usajili wa WCF ni ndani ya siku 30. Taarifa ya ajali ni ndani ya siku 7.",
    "WCF: mfanyakazi amjulishe mwajiri kuhusu ugonjwa wa kazini ndani ya siku 14 za kazi tangu agundulike.",
    "A new employer must register with WCF within 30 days of hiring the first employee.",
    "Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wa kwanza.",   # the served row's own wording
    "Mwajiri asiyelipa tathmini ya michango ya WCF ndani ya siku 30 za kazi baada ya notisi anatozwa riba.",
    "Ulitakiwa kujisajili WCF ndani ya siku 30 tangu kuajiri, na pili ajali iripotiwe ndani ya siku 7.",
]
WRONG = [
    "Ajali iripotiwe WCF ndani ya siku ngapi? Ndani ya siku 30.",
    "Kwa tathmini ya ulemavu, ijulishe WCF ndani ya siku 30.",
    "Umejisajili WCF? Ajali iripotiwe ndani ya siku 30.",
    "Umejisajili WCF. Ndani ya siku ngapi? Ndani ya siku 30.",
    "Mwajiri aripoti ajali kwa WCF ndani ya siku 30.",
    "Ajali kazini: ijulishe WCF ndani ya siku 14.",
    "Taarifa WCF ni ndani ya siku 30.",                                                                   # no duty named: not excused
    "Mwajiri aliyesajiliwa WCF aripoti ndani ya siku 30.",                                               # "registered" describes the employer; the duty is reporting
    "Ripoti ajali WCF ndani ya siku 30. Mwajiri mpya ajisajili WCF ndani ya siku 30.",                    # the greedy pattern lands on the SECOND, correct one: the first must still count
    "Jisajili na uripoti ajali WCF ndani ya siku 30.",
    "Ugonjwa au ajali: ijulishe WCF ndani ya siku 14.",
    "Mwajiri aripoti ugonjwa kwa WCF ndani ya siku 30.",                                                  # 30 is not the disease period: only 14 is excused for a disease
    "Report the accident to WCF within 30 days.",
]


@pytest.mark.parametrize("body", CORRECT)
def test_a_correct_body_about_another_wcf_duty_is_not_accused(body):
    assert hits(body) == set()


@pytest.mark.parametrize("body", WRONG)
def test_the_planted_wrong_value_still_fires(body):
    assert hits(body) == KEYS


def test_the_excused_match_is_recorded_not_dropped():
    _, demoted = CLF.check_pair({"id": "t", "answer_sw": CORRECT[0]}, FACTS, include_demoted=True)
    assert any(d["fact_key"] in KEYS and d["demoted"].startswith("other_duty") for d in demoted)


def test_the_sealed_scorer_uses_this_check(monkeypatch):
    monkeypatch.syspath_prepend(os.path.join(REPO, "scripts"))
    monkeypatch.syspath_prepend(os.path.join(REPO, "scripts", "qwen17"))
    ev = _load("ev_pc6", "scripts/qwen17/eval_sealed_v19.py")
    assert ev.wrong_values(CORRECT[0], FACTS) == [] and set(ev.wrong_values(WRONG[0], FACTS)) >= KEYS


def test_no_other_fact_is_scoped():
    assert set(CLF.OTHER_DUTY) == KEYS
