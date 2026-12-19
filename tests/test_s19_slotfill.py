# -*- coding: utf-8 -*-
"""Slot-fill measurement harness (eval/controls/stage2_diagnosis_2026_12_19/s19_slotfill.py): the pure pieces are planted (slot state, what counts as a read, the reply-carries-the-value test)."""
import os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import s19_slotfill as S  # noqa: E402


def test_slot_state_is_planted_for_amounts_and_headcounts():
    f = lambda **s: {"slots": s}
    assert S.slot_state(f(salary_one_employee=800000), {800000}, "amount") == "FILLED_SAME"
    assert S.slot_state(f(payroll_total=800000), {800000}, "amount") == "FILLED_SAME", "any money slot counts"
    assert S.slot_state(f(salary_one_employee=None), {800000}, "amount") == "EMPTY" and S.slot_state(None, {800000}, "amount") == "EMPTY" and S.slot_state({}, {800000}, "amount") == "EMPTY"
    assert S.slot_state(f(salary_one_employee=80000), {800000}, "amount") == "DIFFERENT"
    assert S.slot_state(f(employee_count=5), {5}, "headcount") == "FILLED_SAME" and S.slot_state(f(employee_count=6), {5}, "headcount") == "DIFFERENT"
    assert S.slot_state(f(salary_one_employee=5), {5}, "headcount") == "EMPTY", "a money slot never answers a headcount question"
    assert S.slot_state(f(employee_count=True), {1}, "headcount") == "EMPTY", "a bool is not a count"


def test_what_the_existing_parsers_read_and_the_reply_test():
    assert S.read_amounts("mshahara wake ni laki nane") == {800000} and S.read_amounts("mshahara wake ni 450k") == {450000}
    assert S.read_amounts("nina wafanyakazi 5") == set(), "5 is under the 10,000 money floor"
    assert S.read_headcount("nna wafanyakazi watano") == 5 and S.read_headcount("mshahara laki nane") is None
    assert S.reply_has("PAYE ya TZS 800,000 ni TZS 78,000", {800000}) and not S.reply_has("PAYE ya TZS 600,000", {800000})
