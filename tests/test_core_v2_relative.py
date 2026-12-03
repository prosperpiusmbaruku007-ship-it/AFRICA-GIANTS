"""CHIKE v2 relative follow-ups on stored slots (founder 2026-12-04). SPECIMEN, hold-out v2 H2_B01: "nna wafanyakazi 9 sdl inanihusu" then "nikiajiri mmoja zaidi je" was answered on 9 again
("SDL haihusiki: una wafanyakazi 9") instead of 9 + 1 = 10 (SDL applies). The change is read deterministically, no model call, and applied to the STORED slot; a message that is anything but a clean
relative phrase, or whose slot is not stored or not unambiguous, is left to the normal path. Planted in scratch/plants_relative.py (each limb)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import FakeCore, NOW, fr, run  # noqa: E402

from chike.core_v2 import relative as R  # noqa: E402

S9 = {"employee_count": 9, "salary_one_employee": 800000, "payroll_total": None, "amount": None}


@pytest.mark.parametrize("text,topic,slot,new,op", [
    ("mmoja zaidi", "sdl", "employee_count", 10, "add"),
    ("nikiajiri mmoja zaidi je", "sdl", "employee_count", 10, "add"),
    ("wawili zaidi", "sdl", "employee_count", 11, "add"),
    ("nikiajiri wafanyakazi wawili zaidi", "sdl", "employee_count", 11, "add"),
    ("nikiongeza 3", "sdl", "employee_count", 12, "add"),
    ("nikipunguza mmoja", "sdl", "employee_count", 8, "subtract"),
    ("watatu pungufu", "sdl", "employee_count", 6, "subtract"),
    ("nikiongeza laki 1", "paye", "salary_one_employee", 900000, "add"),
    ("nikiongeza mshahara kwa laki moja", "nssf", "salary_one_employee", 900000, "add"),
    ("nikipunguza elfu 50", "wcf", "salary_one_employee", 750000, "subtract"),
    ("nusu yake", "paye", "salary_one_employee", 400000, "half"),
])
def test_the_relative_phrase_updates_the_stored_value_arithmetically(text, topic, slot, new, op):
    assert R.update(text, S9, topic) == {"slot": slot, "old": S9[slot], "new": new, "op": op}


def test_it_never_mutates_the_slots_it_reads():
    s = dict(S9)
    R.update("mmoja zaidi", s, "sdl")
    assert s == S9


@pytest.mark.parametrize("text,topic", [
    ("nusu yake", "sdl"),                                   # half of 9 is not a headcount: never rounded
    ("nikiongeza 3", "paye"),                               # a bare small number on a wage topic is not a wage change
    ("mmoja zaidi", "paye"),
    ("nikipunguza kumi", "sdl"),                            # would go below zero
    ("nikiajiri na nikipunguza mmoja", "sdl"),              # two directions
    ("nikiajiri mmoja zaidi na pia PAYE ya 800000", "sdl"), # more than the relative phrase
    ("nikiongeza", "sdl"),                                  # no number
    ("ndiyo", "sdl"), ("hapana", "sdl"), ("mmoja", "sdl"),
    ("nikiongeza wafanyakazi laki moja", "sdl"),            # people AND money
    ("mmoja zaidi", None),                                  # no topic
])
def test_anything_else_is_left_to_the_normal_path(text, topic):
    assert R.update(text, S9, topic) is None


def test_with_no_stored_slot_nothing_is_invented():
    empty = {k: None for k in S9}
    assert R.update("mmoja zaidi", empty, "sdl") is None
    assert R.update("nikiongeza laki 1", empty, "paye") is None
    assert R.update("nusu yake", empty, "paye") is None


# ---- through the real pipeline, the specimen ----

def test_H2_B01_turn2_nine_plus_one_is_ten_and_sdl_applies_without_a_model_call():
    core = FakeCore({"nna wafanyakazi 9 sdl inanihusu": fr("sdl", "applicability", slots={"employee_count": 9})})
    r1, _ = run(core, "nna wafanyakazi 9 sdl inanihusu")
    assert "9" in r1["reply"] and "Hapana" in r1["reply"]
    r2, ans2 = run(core, "nikiajiri mmoja zaidi je", sess=r1["session"], now=NOW + 5)
    assert core.understand_calls == 1, "the relative phrase is read without the model"
    assert r2["v2"]["policy"] == "relative_update" and r2["v2"]["relative_update"] == {"slot": "employee_count", "old": 9, "new": 10, "op": "add"}
    assert "wafanyakazi 10" in ans2.questions[0]
    assert "haihusiki" not in r2["reply"] and "Hapana" not in r2["reply"], r2["reply"]
    assert r2["session"]["slots"]["employee_count"] == 10, "the stored value moved, so a third turn continues from 10"
    assert r2["model_calls"] == 0 and r2["path"] == "engine:sdl" and r2["reply"].startswith("Ndiyo"), r2["reply"]


def test_a_second_relative_turn_continues_from_the_updated_value():
    core = FakeCore({"nna wafanyakazi 9 sdl inanihusu": fr("sdl", "applicability", slots={"employee_count": 9})})
    r1, _ = run(core, "nna wafanyakazi 9 sdl inanihusu")
    r2, _ = run(core, "mmoja zaidi", sess=r1["session"], now=NOW + 5)
    r3, ans3 = run(core, "nikipunguza mmoja", sess=r2["session"], now=NOW + 10)
    assert r3["v2"]["relative_update"]["old"] == 10 and r3["v2"]["relative_update"]["new"] == 9
    assert "Hapana" in r3["reply"]


def test_paye_follow_up_recomputes_on_the_changed_wage():
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000})})
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    r2, ans2 = run(core, "nikiongeza laki 1", sess=r1["session"], now=NOW + 5)
    assert "900,000" in ans2.questions[0] and core.understand_calls == 1
    r3, ans3 = run(core, "nusu yake", sess=r2["session"], now=NOW + 10)
    assert "450,000" in ans3.questions[0]


def test_a_pending_question_still_takes_the_next_message_first():
    """A stored headcount AND topic exist AND a question is pending: 'nikiongeza 3' must NOT be applied as an update (it is not the answer to the pending question)."""
    core = FakeCore({"nna wafanyakazi 9 sdl inanihusu": fr("sdl", "applicability", slots={"employee_count": 9}), "nikiongeza 3": fr("sdl", "applicability", is_followup=True)})
    r1, _ = run(core, "nna wafanyakazi 9 sdl inanihusu")
    sess = dict(r1["session"])
    sess["pending"] = {"kind": "employee_count", "topic": "sdl"}
    assert sess["slots"]["employee_count"] == 9 and sess["topic"] == "sdl"
    r2, _ = run(core, "nikiongeza 3", sess=sess, now=NOW + 5)
    assert r2["v2"].get("policy") != "relative_update" and "relative_update" not in r2["v2"]
    assert r2["session"]["slots"]["employee_count"] == 9, "the stored value was not touched by the relative step"


def test_a_message_longer_than_a_short_phrase_is_not_a_relative_update():
    assert R.update("nikiajiri wafanyakazi wawili zaidi je sasa basi kwa kwa", S9, "sdl") is None
    assert R.update("nikiajiri wafanyakazi wawili zaidi je", S9, "sdl") is not None


def test_with_no_session_the_phrase_goes_to_the_normal_path_not_the_relative_step():
    core = FakeCore({"mmoja zaidi": fr("other", "other", conf="high", is_followup=True)})
    r, _ = run(core, "mmoja zaidi")
    assert r["v2"].get("policy") != "relative_update" and "relative_update" not in r["v2"]
