"""CHIKE v2 bare-fragment safety rule (founder, 2026-12-02): a message that is ONLY a number/amount, ndiyo/hapana, or at most two words naming no supported topic, with NO pending question and NO
session context, gets the fixed 'Samahani, sijakuelewa vizuri' clarification + examples. DETERMINISTIC and independent of the model: it runs before the model is called, so it never reaches the fact path
or an engine, whatever frame the model would have returned (CP4 run 7: bare 'ndiyo'/'hapana'/'TZS 500,000' were answered through the fact path). The same fragments WITH context must still continue.
Planted in scratch/plants_bare_fragment.py: reverting each limb must turn a test here red."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import FakeCore, NOW, fr, run  # noqa: E402

from chike import clarification as clar  # noqa: E402
from chike.core_v2 import frame as F, policy  # noqa: E402

NO_CONTEXT = ["800000", "ndiyo", "hapana", "TZS 500,000", "6", "12", "sita", "milioni 2", "laki tano", "kwa nini?", "kwa 15?", "asilimia ngapi?", "ndio", "1,500,000", "TSh 800,000/="]


@pytest.mark.parametrize("text", NO_CONTEXT)
def test_a_bare_fragment_with_no_context_gets_the_fixed_clarification_before_the_model(text):
    # the scripted model would CONFIDENTLY hand it to the fact path (the measured failure); the rule must not even ask it
    core = FakeCore({text: fr("paye", "compute", conf="high", slots={"salary_one_employee": 800000})})
    r, ans = run(core, text)
    assert r["reply"] == clar.V2_NOT_UNDERSTOOD and r["path"] == clar.V2_ROUTE_NOT_UNDERSTOOD
    assert r["action"] == "not_understood" and r["model_calls"] == 0 and r["guards"] == []
    assert ans.questions == [], "no engine, no fact path"
    assert core.understand_calls == 0, "independent of the model"
    assert r["v2"]["policy"] == "bare_fragment_no_context"
    assert "Nina wafanyakazi 6" in r["reply"], "carries an example"


def test_it_holds_when_the_model_is_down_too():
    core = FakeCore({}, fail=True)
    r, ans = run(core, "ndiyo")
    assert not r.get("fallback_v1") and r["reply"] == clar.V2_NOT_UNDERSTOOD and ans.questions == []


@pytest.mark.parametrize("text", ["asante", "habari", "hujambo", "mambo", "hello", "wewe ni nani?", "unafanya nini?", "kwaheri", "sawa", "ok", "poa", "sawa asante", "asante sana"])
def test_small_talk_and_pure_acknowledgements_are_not_fragments(text):
    assert not policy.is_bare_fragment(text)


@pytest.mark.parametrize("text", ["PAYE?", "kodi?", "na NSSF je?", "TIN", "leseni gani?", "SDL ni asilimia ngapi?", "Nina wafanyakazi 6, SDL inanihusu?", "PAYE ya mshahara wa 800000 ni ngapi?", "naomba nijue kuhusu hiyo kodi"])
def test_a_message_naming_a_supported_topic_or_a_real_question_is_not_a_fragment(text):
    assert not policy.is_bare_fragment(text)


def test_an_emoji_only_message_is_left_to_the_model():
    assert not policy.is_bare_fragment("👍")


# ---- the same fragments WITH context must still fill / continue ----

def test_a_bare_count_after_the_sdl_question_still_fills_it():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability")})
    r1, ans = run(core, "Je, SDL inanihusu?")
    assert r1["session"]["pending"] == {"kind": "employee_count", "topic": "sdl"}
    r2, ans2 = run(core, "6", sess=r1["session"], now=NOW + 5)
    assert r2["v2"]["pending_used"] is True and r2["v2"].get("policy") != "bare_fragment_no_context"
    assert ans2.questions, "the existing engine answered"


def test_a_bare_fragment_after_an_answer_is_not_caught_by_the_rule():
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000}),
                     "ndiyo": fr("other", "other", conf="high", is_followup=True)})
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    r2, _ = run(core, "ndiyo", sess=r1["session"], now=NOW + 5)
    assert r2["v2"]["policy"] != "bare_fragment_no_context" and core.understand_calls == 2


def test_a_session_that_expired_has_no_context_again():
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000})})
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    r2, ans = run(core, "ndiyo", sess=r1["session"], now=NOW + 24 * 3600)
    assert r2["reply"] == clar.V2_NOT_UNDERSTOOD and ans.questions == []


# ---- the prompt: repair is narrow, follow-ups are follow-ups ----

def test_the_prompt_narrows_repair_and_names_the_followup_forms():
    line = [l for l in F.SYSTEM.split("\n") if "meta_intent = repair" in l][0]
    assert "TU" in line and "sikuelewi" in line and "rudia" in line
    assert "ufafanue" not in F.SYSTEM, "'elaborate' is what pulled 'kwa nini?' into repair"
    assert any("SWALI LA KUFUATILIA" in l and "SI repair" in l for l in F.SYSTEM.split("\n"))


def test_the_authored_examples_carry_the_previous_task_and_are_not_the_suite_wording():
    """CP4 run 8 (measured): follow-up examples with task "other" broke every PAYE follow-up, and low-confidence bare-fragment examples made 'poa' / 'unafanya nini?' stop being small talk.
    So the follow-up examples carry the previous answer's task (compute), there is NO low-confidence bare-fragment example (policy.bare_fragment_decision does that deterministically), and a small-talk contrast stays."""
    by = {n: f for _h, n, f in F.FEWSHOT}
    for n in ("kwa nini iko hivyo?", "na ya NSSF je?", "vipi hiyo nyingine?"):
        assert by[n]["is_followup"] and by[n]["meta_intent"] == "none" and by[n]["task"] == "compute", n
    assert by["safi sana, nimeelewa"]["is_smalltalk"]
    assert not [n for _h, n, f in F.FEWSHOT if f["confidence"] == "low" and f["topic"] == "other" and not _h and f["meta_intent"] == "none" and not f["is_smalltalk"] and n in ("ndiyo", "TZS 750,000", "kwa nini hivyo?")]
    import json
    suite = {json.loads(l)["turns"][-1]["u"] for l in open(os.path.join(os.path.dirname(__file__), "..", "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8") if l.strip()}
    added = ["kwa nini iko hivyo?", "na ya NSSF je?", "vipi hiyo nyingine?", "safi sana, nimeelewa"]
    assert not [a for a in added if a in suite]
    assert all("meta_intent" in f for _h, _n, f in F.FEWSHOT)


@pytest.mark.parametrize("text", ["TZS 1 500 000", "800000 800000 800000", "TSh 2 000 000 /="])
def test_a_number_over_more_than_two_tokens_is_still_only_a_number(text):
    """the number branch is independent of the two-word rule (a 4-token amount is not caught by it)"""
    assert len(text.split()) > 2 and policy.is_bare_fragment(text)


@pytest.mark.parametrize("text", ["ndiyo ndiyo ndiyo", "hapana hapana hapana"])
def test_a_repeated_yes_or_no_is_still_only_a_yes_or_no(text):
    assert len(text.split()) > 2 and policy.is_bare_fragment(text)
