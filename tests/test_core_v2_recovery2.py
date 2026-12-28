"""CHIKE v2 (2026-12-03): the narrow RECOVERIES, the correction override, and NSSF/WCF follow-ups. Found by the final CP4 suite run: after v2 stopped rewriting self-contained messages it lost
(a) sentences the existing router sends to the fact path although they state a headcount ('nina employees 6 na nataka kulipa SDL'), (b) a wage word with a typo ('mshahhara') that the existing
wage-evidence check refuses, (c) a correction where the model handed back the OLD amount, (d) 'na NSSF je?' with no wage to rewrite from.
Every recovery fires only when the existing path produced NO engine answer, the slot is grounded in THIS message, the message names the levy, and a surface check agrees. Specimens were verified
against the existing path (scratch/probe_specimens*.py). Planted in scratch/plants_core_v2.py."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, FakeCore, NOW, fr, run  # noqa: E402

from chike import clarification as clar  # noqa: E402
from chike.core_v2 import validate as V  # noqa: E402

# ---------------- SDL headcount recovery ----------------


@pytest.mark.parametrize("text", ["nina wafanyakazi 6, SDL inannihhussu?", "nina employees 6 na nataka kulipa SDL", "my staff are 6, SDL inatakiwa?"])
def test_a_headcount_sentence_the_existing_router_sends_to_the_fact_path_is_recovered(text):
    assert Ans().answer(text)["path"] == "fact", "specimen check: the existing path really cannot route this"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6})})
    r, ans = run(core, text)
    assert r["v2"].get("recovered_headcount") is True and ans.questions == [text, "Nina wafanyakazi 6, SDL inanihusu?"]
    assert r["reply"].startswith("Hapana") and "wafanyakazi 6" in r["reply"]


def test_a_premise_about_the_threshold_is_not_recovered_as_a_headcount():
    text = "Kizingiti cha SDL ni wafanyakazi 4, sivyo?"
    assert Ans().answer(text)["path"] == "fact"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 4})})
    r, ans = run(core, text)
    assert ans.questions == [text] and not r["v2"].get("recovered_headcount"), "no first person: it is a claim about the threshold, not the asker's headcount"


def test_a_message_that_does_not_name_sdl_is_not_recovered_even_if_the_model_calls_it_sdl():
    text = "Biashara yangu ina wafanyakazi 2 tu - kiwango cha chini cha wafanyakazi kwa usajili wa OSHA ni wangapi?"
    assert Ans().answer(text)["path"] == "fact"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 2})})                 # the model MISLABELS an OSHA question
    r, ans = run(core, text)
    assert ans.questions == [text] and not r["v2"].get("recovered_headcount")


def test_an_engine_answer_is_never_replaced_by_a_recovery():
    text = "Je, SDL inanihusu? Nina wafanyakazi 12"
    assert Ans().answer(text)["path"] == "engine:sdl"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 12})})
    r, ans = run(core, text)
    assert ans.questions == [text] and not r["v2"].get("recovered_headcount") and r["reply"].startswith("Ndiyo")


# ---------------- wage recovery ----------------

@pytest.mark.parametrize("text", ["PAYE ya mshahharraa wa 800000 ni ngapi?", "what is PAYE kwa sallary ya 800000?"])          # "salary ya 800000" is read directly since v21 PC2
def test_a_wage_word_with_a_typo_the_existing_check_refuses_is_recovered(text):
    assert Ans().answer(text)["path"] == "engine:paye:ask", "specimen check: the existing path asks to confirm the amount is a salary"
    core = FakeCore({text: fr("paye", "compute", slots={"salary_one_employee": 800000})})
    r, ans = run(core, text)
    assert r["v2"].get("recovered_wage") is True and "TZS 78,000" in r["reply"]
    assert ans.questions == [text, "PAYE ya mshahara wa TZS 800,000 kwa mwezi ni kiasi gani?"]


@pytest.mark.parametrize("text", ["what is PAYE kwa profit ya 900000?", "what is PAYE kwa capital ya 900000?", "what is PAYE kwa salary na profit ya 900000?"])
def test_a_non_wage_base_is_never_recovered_into_a_wage(text):
    assert Ans().answer(text)["path"] == "engine:paye:ask", "specimen check: the existing path asks, so an unguarded recovery WOULD fire"
    core = FakeCore({text: fr("paye", "compute", slots={"salary_one_employee": 900000})})            # the model calls the profit a salary
    r, ans = run(core, text)
    assert not r["v2"].get("recovered_wage") and ans.questions == [text]
    assert "PAYE =" not in r["reply"]


def test_a_wage_recovery_needs_the_levy_named_in_the_message():
    text = "ushuru wa mshahhara wa 800000 ni ngapi?"
    core = FakeCore({text: fr("paye", "compute", slots={"salary_one_employee": 800000})})
    r, ans = run(core, text)
    assert not r["v2"].get("recovered_wage")


def test_slang_amounts_are_read_for_the_wage_check():
    assert V.wage_word_near(500000, "NSSF contribution ya salary ya 500k ni ngapi?") is True
    assert V.wage_word_near(8000000, "faida yangu ni 8m, PAYE?") is False


# ---------------- correction override ----------------

def test_a_correction_the_model_hands_back_as_the_OLD_amount_is_overridden_by_the_amount_in_the_message():
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000}),
                     "hapana ni laki tisa": fr("paye", "compute", slots={"salary_one_employee": 800000}, is_followup=True, is_correction=True)})   # stale 800000 from the model
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    r2, ans = run(core, "hapana ni laki tisa", sess=r1["session"], now=NOW + 20)
    assert r2["v2"].get("correction_override") == 900000
    assert "TZS 900,000" in ans.questions[-1] and "800,000" not in ans.questions[-1]
    assert "TZS 78,000" not in r2["reply"], "the answer must not be computed on the stale amount"


def test_the_correction_override_does_not_fire_on_an_ordinary_turn_or_with_two_amounts():
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000}),
                     "au 900000 au 950000": fr("paye", "compute", slots={"salary_one_employee": 900000}, is_followup=True, is_correction=True)})
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    assert "correction_override" not in r1["v2"]
    r2, _ = run(core, "au 900000 au 950000", sess=r1["session"], now=NOW + 20)
    assert "correction_override" not in r2["v2"], "two candidate amounts: the override must not pick one"


# ---------------- NSSF / WCF follow-ups ----------------

@pytest.mark.parametrize("text,label", [("na NSSF je?", "NSSF"), ("na WCF?", "WCF")])
def test_an_applicability_followup_for_nssf_or_wcf_needs_no_figure(text, label):
    core = FakeCore({"nina wafanyakazi 6, SDL inanihusu?": fr("sdl", "applicability", slots={"employee_count": 6}),
                     text: fr(label.lower(), "applicability", is_followup=True)})
    r1, _ = run(core, "nina wafanyakazi 6, SDL inanihusu?")
    r2, ans = run(core, text, sess=r1["session"], now=NOW + 20)
    assert ans.questions[-1] == f"Je, {label} inanihusu?" and r2["path"].startswith(f"engine:{label.lower()}")


@pytest.mark.parametrize("text", ["what is PAYE kwa amount ya 900000?", "what is PAYE kwa figure ya 900000?", "what is PAYE kwa total ya 900000?"])
def test_a_figure_with_no_wage_word_at_all_is_not_recovered_as_a_wage(text):
    """Neither a wage word nor a known non-wage word is near the number, so only the closeness cutoff keeps this out (a loose cutoff matches 'what' to 'wage')."""
    assert Ans().answer(text)["path"] == "engine:paye:ask", "specimen check: the existing path asks"
    core = FakeCore({text: fr("paye", "compute", slots={"salary_one_employee": 900000})})
    r, ans = run(core, text)
    assert not r["v2"].get("recovered_wage") and ans.questions == [text]


# ---------------- a recovery never drops part of a multi-part message (found by the final gate differential: eval_318) ----------------

EVAL_318 = "Nina wafanyakazi 11 na mishahara TZS 5,500,000 na nataka kujua SDL na NSSF na pia je nasajili VAT kama mapato ni TZS 205,000,000?"


def test_a_three_part_question_keeps_all_its_parts_no_recovery_replaces_it():
    q3 = EVAL_318.replace("205,000,000", "120,000,000")                # v21 PC2 answers the VAT part of the original (over both limbs); at 120M the period still decides, so it is still asked
    v1 = Ans().answer(q3)
    assert v1["path"] == "engine:sdl+engine:nssf+engine:vat_registration:ask", "specimen check: the existing path answers two parts and asks the third"
    core = FakeCore({q3: fr("sdl", "applicability", slots={"employee_count": 11, "payroll_total": 5500000, "amount": 120000000})})
    r, ans = run(core, q3)
    assert ans.questions == [q3] and not r["v2"].get("recovered_headcount")
    assert r["reply"] == v1["reply"] and "NSSF = 20%" in r["reply"] and "kizingiti cha VAT" in r["reply"], "NSSF and the VAT question were not dropped"


def test_a_message_the_frame_says_has_several_topics_is_never_recovered_as_one():
    text = "nina wafanyakazi 6, SDL inannihhussu na NSSF je?"
    assert Ans().answer(text)["path"] == "fact"
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6}, multi_topics=["sdl", "nssf"])})
    r, ans = run(core, text)
    assert ans.questions == [text] and not r["v2"].get("recovered_headcount")


def test_the_na_pia_marker_alone_blocks_a_recovery():
    """One '?' and no multi-topic frame: ONLY the 'na pia' (and also) marker says the message asks more than one thing. A pattern that never matched (a literal backspace for \b) would let this through."""
    text = "nina wafanyakazi 6, SDL inannihhussu na pia ada ya BRELA ni ngapi?"
    assert Ans().answer(text)["path"] in ("fact", "engine:sdl+fact", "engine:sdl")
    core = FakeCore({text: fr("sdl", "applicability", slots={"employee_count": 6})})
    r, ans = run(core, text)
    assert not r["v2"].get("recovered_headcount")


@pytest.mark.parametrize("path,missed", [
    ("engine:sdl+engine:nssf+engine:vat_registration:ask", False),     # eval_318: two parts answered, one asked
    ("engine:sdl+fact", False),
    ("engine:sdl+engine:paye:ask", False),
    ("fact", True), ("engine:sdl:ask", True), ("engine:paye:ask", True), ("clarification", True),
    ("engine:sdl", False), ("engine:nssf", False), ("engine:fixed_statement", False), (None, False),
])
def test_only_a_single_part_fact_or_ask_counts_as_the_existing_path_missing(path, missed):
    from chike.core_v2 import pipeline as P
    assert P._engine_missed({"path": path}) is missed
