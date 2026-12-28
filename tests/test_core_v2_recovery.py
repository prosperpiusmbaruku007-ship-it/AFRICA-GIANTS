"""CHIKE v2 (2026-12-03): a self-contained message is answered by the EXISTING path in the user's own words; the frame recovers only what that path cannot read. The one recovery: the existing path
asked for a headcount although the message states one next to a people-noun-like word ('wafanyakayi 6' written with a typo its parser does not know). A number next to anything else is not a
headcount ('matawi 6' = 6 branches). Planted in scratch/plants_core_v2.py."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import FakeCore, NOW, fr, run  # noqa: E402

from chike import clarification as clar  # noqa: E402
from chike.core_v2 import validate as V  # noqa: E402


@pytest.mark.parametrize("value,text,ok", [
    (6, "nna wafanyakayi 6 natakiwa kulipa sdl", True),
    (6, "nna 6 wafanyakai natakiwa kulipa sdl", True),
    (12, "my staff are 12, SDL inatakiwa?", True),
    (6, "Nina matawi 6 nchini kote, SDL ni ngapi?", False),
    (6, "Nina maduka 6, SDL ni ngapi?", False),
    (8, "Natakiwa kulipa SDL? nina wafanyakazi 6", False),            # the number must be THE number in the text
])
def test_a_number_is_a_headcount_only_next_to_a_people_noun_like_word(value, text, ok):
    assert V.count_near_people_noun(value, text) is ok


def test_an_unknown_typo_of_the_headcount_noun_is_recovered_by_the_frame():
    text = "nna wafanyakai 6 natakiwa kulipa sdl"            # a spelling the existing parser does not know
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6})})
    r, ans = run(core, text)
    if ans.questions[0:1] == [text] and r["v2"].get("recovered_headcount"):
        assert ans.questions == [text, "Nina wafanyakazi 6, SDL inanihusu?"] and r["reply"].startswith("Hapana") and "wafanyakazi 6" in r["reply"]
    else:
        # the existing parser already reads this spelling: then v1 answered at once, which is equally correct
        assert r["reply"].startswith("Hapana") and "wafanyakazi 6" in r["reply"]


def test_the_recovery_path_itself_with_a_spelling_the_existing_parser_cannot_read():
    from chike import swahili_numbers as swn
    text = "tuna wafannyakkayi 6 natakiwa kulipa sdl"                    # a one-letter slip is repaired before this step since v21 PC3; this one is too far from the word for that
    assert swn.parse_count(text) is None, "specimen check: the existing parser really cannot read this spelling"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6})})
    r, ans = run(core, text)
    assert r["v2"].get("recovered_headcount") is True
    assert ans.questions == [text, "Nina wafanyakazi 6, SDL inanihusu?"]
    assert r["reply"].startswith("Hapana") and "wafanyakazi 6" in r["reply"]


@pytest.mark.parametrize("text", ["Natakiwa kulipa SDL, nina matawi 6", "Natakiwa kulipa SDL? Nina maduka 6", "SDL inanihusu? tuna magari 6"])
def test_a_number_next_to_something_else_is_never_recovered_as_a_headcount(text):
    """Specimen verified: for each text the EXISTING path asks the headcount, so a recovery that skipped the people-noun check WOULD fire (the model mislabels the 6 as employees)."""
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6})})
    r, ans = run(core, text)
    assert ans.questions == [text] and not r["v2"].get("recovered_headcount")
    assert r["reply"] == clar.applicability_clarification("sdl"), "the existing path's own question stands: 6 branches / shops / cars are not employees"


def test_a_headcount_the_user_never_wrote_is_never_recovered():
    text = "tuna wafanyakzi wengi natakiwa kulipa sdl"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6})})        # invented by the model
    r, ans = run(core, text)
    assert not r["v2"].get("recovered_headcount") and r["v2"]["violations"] == ["employee_count"]
    assert r["reply"] == clar.applicability_clarification("sdl")


@pytest.mark.parametrize("text,frame,kind,topic", [
    ("Natakiwa kulipa SDL?", fr("sdl", "applicability"), "employee_count", "sdl"),
    ("Nilipe PAYE kiasi gani?", fr("paye", "compute"), "salary_one_employee", "paye"),
    ("PAYE ya jumla ya mishahara yote ni milioni 8", fr("paye", "compute", slots={"payroll_total": 8000000}), "salary_one_employee", "paye"),
])
def test_whatever_the_existing_path_asks_the_next_bare_number_answers(text, frame, kind, topic):
    core = FakeCore({text: frame})
    r, _ = run(core, text)
    assert r["session"]["pending"] == {"kind": kind, "topic": topic}
    assert r["model_calls"] == 0, "a fixed ask is the existing path's own, so it stays instant-eligible"


def test_a_non_ask_answer_counts_the_understanding_call_as_a_model_call():
    text = "Je, SDL inanihusu? Nina wafanyakazi 12"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 12})})
    r, _ = run(core, text)
    assert r["reply"].startswith("Ndiyo") and r["model_calls"] == 1 and r["session"]["pending"] is None


# ---------------- the CONTEXTUAL branches of the policy (a self-contained message never reaches them) ----------------

def _after(core, first, first_frame_kw, second, second_frame):
    core.script[first] = fr(**first_frame_kw)
    core.script[second] = second_frame
    r1, _ = run(core, first)
    return run(core, second, sess=r1["session"], now=NOW + 30)


def test_a_contextual_paye_total_is_explained_not_computed():
    core = FakeCore({})
    r, ans = _after(core, "Nilipe PAYE kiasi gani? mshahara 800000", dict(topic="paye", task="compute", slots={"salary_one_employee": 800000}),
                    "na kwa mishahara yote ya wafanyakazi milioni 8?", fr("paye", "compute", slots={"payroll_total": 8000000}, is_followup=True))
    assert r["reply"] == clar.PAYE_PER_EMPLOYEE and "2,228,000" not in r["reply"] and r["v2"]["policy"] == "paye_total_offered"


def test_a_contextual_sdl_followup_with_no_headcount_asks_for_it():
    core = FakeCore({})
    r, ans = _after(core, "Nilipe PAYE kiasi gani? mshahara 800000", dict(topic="paye", task="compute", slots={"salary_one_employee": 800000}),
                    "na SDL je?", fr("sdl", "applicability", is_followup=True))
    assert r["reply"] == clar.applicability_clarification("sdl") and r["v2"]["policy"] == "sdl_missing_count"
    assert r["session"]["pending"] == {"kind": "employee_count", "topic": "sdl"}


@pytest.mark.parametrize("task", ["deadline", "penalty", "procedure", "rate"])
def test_a_contextual_followup_that_does_not_compute_asks_for_no_slot(task):
    core = FakeCore({})
    r, ans = _after(core, "nina wafanyakazi 12, SDL inanihusu?", dict(topic="sdl", task="applicability", slots={"employee_count": 12}),
                    "na inalipwa lini?", fr("sdl", task, is_followup=True))
    expected = "SDL: na inalipwa lini?" if task != "rate" else "SDL ni asilimia ngapi?"
    assert r["reply"] != clar.applicability_clarification("sdl") and ans.questions[-1] == expected, ans.questions
    assert "Nina wafanyakazi" not in ans.questions[-1], "a deadline/penalty/procedure follow-up is never turned into an applicability question"


def test_a_stated_zero_corrects_a_remembered_headcount_on_the_model_path():
    core = FakeCore({})
    r, ans = _after(core, "nina wafanyakazi 12, SDL inanihusu?", dict(topic="sdl", task="applicability", slots={"employee_count": 12}),
                    "kwa sasa sina wafanyakazi", fr("sdl", "applicability", is_followup=True, is_correction=True))
    assert r["reply"].startswith("Hapana") and "wafanyakazi 0" in r["reply"] and r["session"]["slots"]["employee_count"] == 0


@pytest.mark.parametrize("task", ["deadline", "penalty", "procedure"])
def test_a_contextual_non_computing_followup_with_a_MISSING_slot_still_asks_nothing(task):
    """The slot is genuinely missing here (only a PAYE salary is remembered, no SDL headcount), so a policy that asked for slots on every task would ask the headcount."""
    core = FakeCore({})
    r, ans = _after(core, "Nilipe PAYE kiasi gani? mshahara 800000", dict(topic="paye", task="compute", slots={"salary_one_employee": 800000}),
                    "na SDL inalipwa lini?", fr("sdl", task, is_followup=True))
    assert r["reply"] != clar.applicability_clarification("sdl") and r["session"]["pending"] is None
    assert ans.questions[-1] == "na SDL inalipwa lini?"
