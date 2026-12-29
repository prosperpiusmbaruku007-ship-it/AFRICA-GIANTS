# -*- coding: utf-8 -*-
"""v21 PC5 (master plan C4): an SDL / PAYE verdict states the engine's own amount, and the verdict asked for is the one given.
 (a) "tuko 12, mshahara jumla 8,000,000" as the ANSWER to the headcount question lost the payroll, so 280,000 was never said (core_017, gen_017_1_0027..30).
 (b) "Nina wafanyakazi 6, SDL inanihusu na ada ya BRELA ni ngapi?" was read as ONE amount question: "TZS 0" where "Hapana" was asked for, and the BRELA half dropped without a word (core_054, gen_054_0_0103..105)."""
import re

import pytest

from chike import decomposition as D
from chike.core_v2 import pipeline as P
from tests.test_core_v2 import Ans, FakeCore, NOW, fr
from tests.test_v21_pc3_typos_and_mixed_numbers import ask, levies

ASK = "Je, SDL inanihusu?"


def reply_to_the_ask(text, core=None):
    first = P.handle(ASK, None, core=FakeCore({ASK: fr("sdl", "applicability")}), answerer=Ans(), now=NOW)
    return P.handle(text, first["session"], core=core or FakeCore({}), answerer=Ans(), now=NOW + 5)


@pytest.mark.parametrize("text", ["tuko 12, mshahara jumla 8,000,000", "tuko kumi na mbili, mshahara jumla 8,000,000", "tuko 12, mshara jumla 8,000,000", "tuko 12, mshhara jumla 8,000,000", "tuko 12, msshahara jumla 8,000,000",
                                  "tuko 12 na mishahara yote ni milioni 8", "12, jumla ya mishahara TZS 8,000,000 kwa mwezi", "tuko kumi na 2, payroll jumla 8,000,000"])
def test_a_headcount_and_a_payroll_total_give_the_verdict_and_its_amount(text):
    r = reply_to_the_ask(text)
    assert r["path"] == "engine:sdl" and r["reply"].startswith("Ndiyo") and "TZS 280,000" in r["reply"], r["reply"]
    assert r["model_calls"] == 0 and r["v2"]["pending_used"] is True
    assert r["session"]["slots"]["employee_count"] == 12 and r["session"]["slots"]["payroll_total"] == 8000000


def test_below_the_threshold_the_total_does_not_change_the_verdict():
    r = reply_to_the_ask("tuko 6, mshahara jumla 8,000,000")
    assert r["path"] == "engine:sdl" and r["reply"].startswith("Hapana") and "280,000" not in r["reply"]


@pytest.mark.parametrize("text", ["tuko 12, mshahara 8,000,000",                 # each person's or the total? not said
                                  "tuko 12, mauzo jumla 8,000,000", "tuko 12, mtaji jumla 8,000,000", "tuko 12, mshahara jumla 8,000,000 na NSSF je?",
                                  "matawi 12, mshahara jumla 8,000,000", "tuko 12, mshahara jumla 8,000,000 au 9,000,000", "tuko 12, mshahara jumla ya mwaka 8,000,000", "tuko 12, mshahara jumla USD 80000"])
def test_anything_less_certain_is_not_filled(text):
    assert P.pending_count_and_payroll(text) is None


def test_a_later_total_is_read_from_the_message_when_the_frame_mislabels_it():
    """The frame puts the total under one employee's salary: SDL has no such input, so the amount went missing."""
    q, t = "nina wafanyakazi 12, SDL inanihusu?", "mshahara jumla ni 8,000,000, SDL ni kiasi gani?"
    core = FakeCore({q: fr("sdl", "applicability", slots={"employee_count": 12}), t: fr("sdl", "compute", slots={"salary_one_employee": 8000000}, is_followup=True)})
    a = Ans()
    s = P.handle(q, None, core=core, answerer=a, now=NOW)["session"]
    r = P.handle(t, s, core=core, answerer=a, now=NOW + 5)
    assert "TZS 280,000" in r["reply"] and r["session"]["slots"]["salary_one_employee"] is None


TWO = [("Nina wafanyakazi 6, SDL inanihusu na ada ya BRELA ni ngapi?", "Hapana", "wafanyakazi 6"), ("Nina wafanyakazi sita, SDL inanihusu na ada ya BRELA ni ngapi?", "Hapana", "wafanyakazi 6"),
       ("Nina wafanyakazi 6, SDL inanihus na ada ya BRELA ni ngapi?", "Hapana", "wafanyakazi 6"), ("Nina wfanyakazi 6, SDL inanihusu na ada ya BRELA ni ngapi?", "Hapana", "wafanyakazi 6"),
       ("Nina wafanyakazi 14, SDL inanihusu na ada ya BRELA ni ngapi?", "Ndiyo", "wafanyakazi 14"), ("Nina wafanyakazi 14, natakiwa kulipa SDL na leseni ya biashara ni shilingi ngapi?", "Ndiyo", "wafanyakazi 14")]


@pytest.mark.parametrize("q,lead,needle", TWO)
def test_the_verdict_leads_and_the_second_question_is_answered_too(q, lead, needle):
    r = ask(q)
    assert levies(r) == ["sdl", None] and not r.needs_clarification
    assert r.text.startswith(lead) and needle in r.text and "JIBU LA MODELI" in r.text, r.text


@pytest.mark.parametrize("q", ["Nina wafanyakazi 14, SDL inanihusu na ni kiasi gani?", "Nina wafanyakazi 12, SDL inanihusu na NSSF ni asilimia ngapi?", "SDL inanihusu na ada ya kuchelewa ni ngapi?", "SDL na ada ya BRELA ni ngapi?",
                               "Nina wafanyakazi 6 na leseni ya BRELA, SDL inanihusu?", "SDL inanihusu na BRELA?", "Kampuni ina TIN na wafanyakazi 12, SDL inatuhusu na lini?"])
def test_one_question_is_never_cut_in_two(q):
    assert D.decompose_query(q) == [q]


@pytest.mark.parametrize("sal", [270000, 500000, 760000, 1000000, 2500000])
def test_body_and_working_agree_on_the_compute_path(sal):
    """R43 scope: on the compute path every figure in the reply is the engine's; no model sentence stands beside it."""
    r = ask(f"Mshahara wangu ni {sal:,}, natakiwa kulipa PAYE?")
    c = r.sub_answers[0].computation
    assert levies(r) == ["paye"] and c.working in r.text and "JIBU LA MODELI" not in r.text
    assert set(re.findall(r"TZS ([\d,]+)", r.text)) == set(re.findall(r"TZS ([\d,]+)", c.working))
