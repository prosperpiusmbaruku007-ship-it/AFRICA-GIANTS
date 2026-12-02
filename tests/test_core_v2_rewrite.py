"""CHIKE v2 (2026-12-03): the question is NOT rewritten when the message is self-contained. Found by the 400-row gate DIFFERENTIAL (v2 vs v1 on the same question): the first v2 rewrote every compute
question from the frame's slots, which relabelled non-wage figures as wages ('bei ya soko TZS 25,000,000, WCF?' became 'WCF ya mshahara wa TZS 25,000,000' and computed TZS 125,000) and turned a premise
about the SDL threshold into a headcount. The engines read the user's own words and apply their base / party / premise guards to them; a rewrite throws that away.
Planted in scratch/plants_core_v2_rewrite.py."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, FakeCore, NOW, fr, run  # noqa: E402

from chike import clarification as clar  # noqa: E402
from chike.core_v2 import pipeline as P  # noqa: E402


@pytest.mark.parametrize("text,frame_kw", [
    ("Bei ya soko ya duka langu ni TZS 25,000,000, WCF nailipa kutokana na thamani hiyo?", dict(topic="wcf", task="compute", slots={"amount": 25000000})),
    ("Nina mtaji wa TZS 15,000,000 nimeuwekeza kwenye biashara, NSSF yangu naichangiaje kutoka hapo?", dict(topic="nssf", task="compute", slots={"amount": 15000000})),
    ("Faida halisi ya biashara ni TZS 720,000 mwezi huu, PAYE yake ni kiasi gani?", dict(topic="paye", task="compute", slots={"salary_one_employee": 720000})),
    ("Kizingiti cha SDL ni wafanyakazi 4, sivyo?", dict(topic="sdl", task="applicability", slots={"employee_count": 4})),
    ("Mfanyakazi ana mshahara wa jumla wa TZS 500,000 kwa mwezi, mwajiri anachangia kiasi gani NSSF kwa sehemu yake?", dict(topic="nssf", task="compute", slots={"salary_one_employee": 500000})),
])
def test_a_self_contained_message_reaches_the_engine_in_the_users_own_words(text, frame_kw):
    core = FakeCore({text: fr(**frame_kw)})
    r, ans = run(core, text)
    assert ans.questions == [text], "the engine got the user's own words, not a rewrite"
    assert r["v2"]["rewritten"] is False


def test_a_non_wage_base_is_still_refused_by_the_engine_not_laundered_into_a_wage():
    text = "Bei ya soko ya duka langu ni TZS 25,000,000, WCF nailipa kutokana na thamani hiyo?"
    core = FakeCore({text: fr("wcf", "compute", slots={"amount": 25000000})})
    r, _ = run(core, text)
    assert "125,000" not in r["reply"] and r["reply"].startswith("Hapana"), r["reply"]


def test_a_premise_about_a_threshold_is_not_turned_into_a_headcount():
    text = "Kizingiti cha SDL ni wafanyakazi 4, sivyo?"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 4})})
    r, ans = run(core, text)
    assert "Nina wafanyakazi 4" not in " ".join(ans.questions)


def test_a_contextual_turn_is_rewritten_from_wage_labelled_slots_only_never_from_a_generic_amount():
    core = FakeCore({"nina wafanyakazi 12, SDL inanihusu?": fr("sdl", "applicability", slots={"employee_count": 12}),
                     "na kwa mtaji 15,000,000?": fr("nssf", "compute", slots={"amount": 15000000}, is_followup=True)})
    r1, _ = run(core, "nina wafanyakazi 12, SDL inanihusu?")
    r2, ans = run(core, "na kwa mtaji 15,000,000?", sess=r1["session"], now=NOW + 20)
    assert ans.questions == ["na kwa mtaji 15,000,000?"], "a generic `amount` is never turned into 'mshahara wa TZS ...'"


def test_a_followup_that_needs_the_remembered_wage_is_rewritten_from_it():
    core = FakeCore({"Nilipe PAYE kiasi gani? mshahara 800000": fr("paye", "compute", slots={"salary_one_employee": 800000}),
                     "na NSSF je?": fr("nssf", "compute", slots={"salary_one_employee": 800000}, is_followup=True)})
    r1, _ = run(core, "Nilipe PAYE kiasi gani? mshahara 800000")
    r2, ans = run(core, "na NSSF je?", sess=r1["session"], now=NOW + 20)
    assert ans.questions[-1] == "NSSF ya mshahara wa TZS 800,000?" and r2["v2"]["rewritten"] is True


def test_the_pending_answer_is_context_by_definition_and_is_rewritten():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability")})
    r1, _ = run(core, "Je, SDL inanihusu?")
    r2, ans = run(core, "6", sess=r1["session"], now=NOW + 5)
    assert ans.questions == ["Nina wafanyakazi 6, SDL inanihusu?"]


def test_a_slot_that_came_from_memory_not_from_this_message_makes_the_turn_contextual():
    frame = fr("sdl", "applicability", slots={"employee_count": 12})
    assert P.context_needed(frame, {"employee_count": 12}, "SDL ni kiasi gani?") is True
    assert P.context_needed(frame, {"employee_count": 12}, "tuna wafanyakazi 12, SDL ni kiasi gani?") is False


@pytest.mark.parametrize("task", ["deadline", "penalty", "procedure", "registration", "rate", "other"])
def test_a_slot_is_asked_for_only_when_the_task_needs_it(task):
    core = FakeCore({"SDL inalipwa tarehe ngapi?": fr("sdl", task)})
    r, ans = run(core, "SDL inalipwa tarehe ngapi?")
    assert r["reply"] != clar.applicability_clarification("sdl") and ans.questions == ["SDL inalipwa tarehe ngapi?"], "no headcount ask for a non-computing task"


@pytest.mark.parametrize("task", ["compute", "applicability"])
def test_a_slot_is_still_asked_for_when_the_task_computes(task):
    core = FakeCore({"Natakiwa kulipa SDL?": fr("sdl", task)})
    r, ans = run(core, "Natakiwa kulipa SDL?")
    assert r["reply"] == clar.applicability_clarification("sdl") and ans.questions == ["Natakiwa kulipa SDL?"], "a self-contained ask is the existing path's own question"
    assert r["session"]["pending"] == {"kind": "employee_count", "topic": "sdl"} and r["model_calls"] == 0, "pending is set from the existing path's ask, and the fixed ask stays instant-eligible"


def test_a_complete_question_the_frame_could_not_classify_is_handed_on_but_a_low_confidence_fragment_is_not():
    core = FakeCore({"malipo ya kuachishwa kazi yanahesabiwaje?": fr("other", "other", conf="high"), "kwa 15?": fr("other", "other", conf="low")})
    r1, a1 = run(core, "malipo ya kuachishwa kazi yanahesabiwaje?")
    assert a1.questions == ["malipo ya kuachishwa kazi yanahesabiwaje?"]
    r2, a2 = run(core, "kwa 15?")
    assert r2["reply"] == clar.V2_NOT_UNDERSTOOD and a2.questions == []
