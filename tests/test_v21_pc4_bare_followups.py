# -*- coding: utf-8 -*-
"""v21 PC4 (master plan C4): "kwa nini?" after an answer was sent to the fact path as "SDL: kwa nini?" (core_044, core_046, gen_046_1_0071..74). It now carries the previous QUESTION: an engine answer is re-derived by the
engine, a fact answer is retrieved on its own question plus the why. With nothing before it, one fixed question is asked. None of this needs the model to understand the message."""
import pytest

from chike import clarification as clar
from chike.core_v2 import frame as F, pipeline as P, policy
from tests.test_core_v2 import Ans, FakeCore, NOW, fr


def talk(core, *texts, ans=None, **kw):
    ans, sess, out = ans or Ans(), None, []
    for i, t in enumerate(texts):
        r = P.handle(t, sess, core=core, answerer=ans, now=NOW + 10 * i, **kw)
        sess = r["session"]
        out.append(r)
    return out, ans


WHY = ["kwa nini?", "Kwanini", "kwa nini hivyo?", "lakini kwa nini?", "kwa nini iko hivyo?", "mbona hivyo?", "sababu ni nini?", "why?", "je, kwa nini?"]
PAYE = "PAYE ya mshahara wa 800000 ni ngapi?"
SDL6 = "nina wafanyakazi 6, SDL inanihusu?"


@pytest.mark.parametrize("why", WHY)
@pytest.mark.parametrize("q,frame,path,needle", [
    (PAYE, fr("paye", "compute", slots={"salary_one_employee": 800000}), "engine:paye", "TZS 78,000"),
    (SDL6, fr("sdl", "applicability", slots={"employee_count": 6}), "engine:sdl", "wafanyakazi 6 (chini ya 10)"),
])
def test_a_why_after_an_engine_answer_gets_that_engine_answer_and_its_reason(q, frame, path, needle, why):
    core = FakeCore({q: frame})                                       # no frame for the follow-up: a model call for it would raise
    (a, b), ans = talk(core, q, why)
    assert a["path"] == path and b["path"] == path and needle in b["reply"]
    assert b["model_calls"] == a["model_calls"] - 1 and ans.questions[-1] == q                # the engine path's own count; no understanding call was added
    assert b["v2"]["policy"] == "why_followup" and b["frame"]["topic"] == frame["topic"] and b["frame"]["is_followup"] is True


def test_a_why_after_a_fact_answer_carries_that_question():
    q = "NSSF inalipwa lini?"
    (a, b), ans = talk(FakeCore({q: fr("nssf", "deadline")}), q, "kwa nini?")
    assert a["path"] == "fact" and b["path"] == "fact"
    assert ans.questions[-1] == "NSSF inalipwa lini, kwa nini?"


def test_the_topic_carried_is_the_LAST_one_and_survives_a_second_why():
    core = FakeCore({SDL6: fr("sdl", "applicability", slots={"employee_count": 6}), PAYE: fr("paye", "compute", slots={"salary_one_employee": 800000})})
    out, _ = talk(core, SDL6, PAYE, "kwa nini?", "kwa nini?")
    assert [r["path"] for r in out] == ["engine:sdl", "engine:paye", "engine:paye", "engine:paye"]


def test_a_why_after_a_filled_pending_question_carries_the_built_question():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability")})
    out, ans = talk(core, "Je, SDL inanihusu?", "6", "kwa nini?")
    assert out[2]["path"] == "engine:sdl" and "wafanyakazi 6" in out[2]["reply"] and ans.questions[-1] == ans.questions[-2]


def test_a_why_after_a_recovered_answer_repeats_the_recovered_question():
    q = "nina employees 6 na nataka kulipa SDL"
    out, _ = talk(FakeCore({q: fr("sdl", "applicability", slots={"employee_count": 6})}), q, "kwa nini?")
    assert out[0]["v2"].get("recovered_headcount") is True and out[1]["path"] == "engine:sdl" and "wafanyakazi 6" in out[1]["reply"]


def test_a_why_to_our_own_question_asks_it_again_and_keeps_waiting():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability")})
    out, _ = talk(core, "Je, SDL inanihusu?", "kwa nini?", "6")
    assert out[1]["reply"] == clar.applicability_clarification("sdl") and out[1]["path"] == "engine:sdl:ask" and out[1]["clarify"] and out[1]["model_calls"] == 0
    assert out[2]["path"] == "engine:sdl" and "wafanyakazi 6" in out[2]["reply"]


@pytest.mark.parametrize("why", WHY)
@pytest.mark.parametrize("adapter", [False, True])
def test_a_first_turn_why_asks_and_never_guesses(why, adapter, monkeypatch):
    """With the adapter prompts on, a short message of words goes to the model; a frame that then GUESSES a topic must not answer it."""
    monkeypatch.setattr(F, "adapter_prompts_enabled", lambda: adapter)
    ans = Ans()
    r = P.handle(why, None, core=FakeCore({why: fr("paye", "compute")}), answerer=ans, now=NOW)
    assert r["reply"] == clar.V2_NOT_UNDERSTOOD and r["path"] == clar.V2_ROUTE_NOT_UNDERSTOOD and ans.questions == []


def test_nothing_is_carried_past_a_reply_that_was_not_an_answer():
    core = FakeCore({SDL6: fr("sdl", "applicability", slots={"employee_count": 6}), "asante": fr("other", "other", is_smalltalk=True), "kwa nini?": fr("other", "other", confidence="low")})
    out, ans = talk(core, SDL6, "asante", "kwa nini?")
    assert ans.questions == [SDL6] and out[2]["reply"] == clar.V2_NOT_UNDERSTOOD


@pytest.mark.parametrize("text", ["kwa nini SDL ni 3.5%?", "kwa nini nilipe NSSF?", "kwa nini umeniuliza namba yangu?", "eleza VAT", "kwa nini nimeumizwa?", "sababu ya kodi", "nini?"])
def test_a_why_with_its_own_subject_is_not_a_bare_follow_up(text):
    assert not policy.is_bare_why(text)


def test_a_malformed_stored_question_is_ignored():
    (a,), _ = talk(FakeCore({SDL6: fr("sdl", "applicability", slots={"employee_count": 6})}), SDL6)
    for bad in ("x", {"q": 5}, None, {}):
        s = {**a["session"], "last": bad}
        r = P.handle("kwa nini?", s, core=FakeCore({"kwa nini?": fr("sdl", "other", is_followup=True)}), answerer=Ans(), now=NOW + 5)
        assert r["reply"]
