# -*- coding: utf-8 -*-
"""The four-pattern detectors of eval/controls/stage2_diagnosis_2026_12_19/s19_patterns.py: each is PLANTED (it must fire on the thing it names and stay silent on a clean case, R26), and no compiled pattern may hold a control character (R39: a non-raw "\\b" compiled to a literal backspace and matched nothing, which cost this module a wrong first pass)."""
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19"))
sys.path.insert(0, REPO)
import s19_patterns as P   # noqa: E402

ASK = "Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA ni kiasi gani?"


def test_no_compiled_pattern_holds_a_control_character():
    bad = [k for k, v in vars(P).items() if isinstance(v, re.Pattern) and any(ord(c) < 32 for c in v.pattern)]
    assert not bad, bad
    assert P.TOTAL_RX.search("mishahara yote milioni tatu") and not P.TOTAL_RX.search("mshahara wangu ni laki nane")


def test_a_number_words_are_read_and_idioms_are_not():
    assert P.has_number_words("nina wafanyakazi wawili") and P.has_number_words("mshahara laki mbili") and P.has_number_words("milioni 2")
    assert not P.has_number_words("nimefanya hivyo moja kwa moja") and not P.has_number_words("nina wafanyakazi 12")
    assert P.scale_values("laki mbili") == [200000] and P.scale_values("laki 4 na nusu") == [450000] and P.scale_values("milioni 1.5") == [1500000] and P.scale_values("elfu 50") == [50000]
    assert P.stated_headcount("nina wafanyakazi kumi na mbili") == 12 and P.stated_headcount("wafanyakazi 5") == 5 and P.stated_headcount("mshahara wake ni mkubwa") is None


def test_b_a_clarify_loop_fires_on_a_stated_value_and_is_silent_on_the_legitimate_asks():
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["mshahara wake ni TZS 920,000, PAYE ni ngapi"])[0] is True
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["mshahara wake ni laki tisa na elfu 20"])[0] is True, "a value stated in WORDS is still stated"
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["PAYE ni ngapi"])[0] is False, "nothing stated: the ask is right"
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["nalipa mishahara yote milioni tatu, PAYE itakuwaje?"])[0] is False, "a TOTAL is not the per-person salary"
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["analipwa TZS 80,000 kwa safari, safari 15"])[0] is False, "a per-trip rate: asking for the monthly salary is right"
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["analipwa TZS 600,000 na posho TZS 150,000"])[0] is False, "several amounts: ambiguous, the ask is right"
    assert P.loop_hit("Ili nihesabu PAYE, thibitisha kama kiasi ulichotaja ni mshahara?", "engine:paye:ask", "CLARIFY", ["paye ya 1500000"])[0] is False, "a confirm-the-meaning ask is counted separately"
    assert P.loop_hit(ASK, "engine:paye", None, ["mshahara wake ni TZS 920,000"])[0] is False, "not an ask path"
    # earlier turn counts too
    assert P.loop_hit(ASK, "engine:paye:ask", "CLARIFY", ["mshahara wangu ni TZS 700,000", "PAYE yake ni ngapi"])[0] is True


def test_c_a_worked_example_base_the_user_never_wrote_fires_and_a_derived_or_labelled_one_does_not():
    E = {800000, 600000, 5000000, 3000000}
    assert P.echo_hit("PAYE ya TZS 800,000 ni TZS 78,000", ["mshahara wangu ni TZS 450,000"], E, "fact") is True
    assert P.echo_hit("PAYE ya TZS 450,000 ni TZS 14,400", ["mshahara wangu ni TZS 450,000"], E, "engine:paye") is False
    assert P.echo_hit("Kodi = 4.0% x TZS 20,000,000 = TZS 800,000", ["mauzo ni milioni 20"], E, "engine:presumptive") is False, "the user's own figure is in the reply: 800,000 is a computed result"
    assert P.echo_hit("kwa mfano: mshahara wa TZS 800,000", ["milioni 2"], E, "v2:not_understood") is False, "a fixed labelled example is not an echo"
    assert P.echo_hit("PAYE ya TZS 800,000 ni TZS 78,000", ["PAYE ni ngapi"], E, "fact") is False, "the user stated no amount: nothing to contradict"


def test_d_fidia_confusion_fires_both_ways_and_is_silent_when_the_domain_matches():
    wcf_q = "mfanyakazi ameumia kazini, fidia yake ni nini?"
    term_q = "nimefukuzwa kazi isivyo haki, fidia ni kiasi gani?"
    assert "wcf_question_answered_with_termination_facts" in P.fidia_hit(wcf_q, "Unaweza kupeleka CMA; fidia ni mshahara wa miezi 12 kwa kuachishwa isivyo haki.")
    assert "termination_question_answered_with_wcf_facts" in P.fidia_hit(term_q, "WCF hulipa pensheni ya ulemavu ya asilimia 70 baada ya ajali.")
    assert P.fidia_hit(wcf_q, "WCF hulipa fidia ya ajali kazini: asilimia 70 ya mshahara.") == {}
    assert P.fidia_hit(term_q, "Kwa kuachishwa isivyo haki, CMA inaweza kuamuru fidia ya miezi 12.") == {}
    assert "wcf_question_names_a_wrong_authority" in P.fidia_hit(wcf_q, "Wasiliana na NSSF kuhusu fidia hiyo.")
    assert P.fidia_hit("kodi ya VAT ni kiasi gani?", "Asilimia 18.") == {}
