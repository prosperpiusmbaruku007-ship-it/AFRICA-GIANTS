# -*- coding: utf-8 -*-
"""The ungrounded-wording scan (founder, 2026-12-30, G2 fix 3): planted runs it must list, clean replies it must leave, and the split between the asker's words and the missing-part sentence."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "qwen17"))
import v21_wording_scan as W  # noqa: E402

FACT = "SDL ni asilimia 3.5 ya mishahara ya wafanyakazi."


def _r(a, q="SDL ni ngapi", **k):
    return dict({"kind": "answer", "covers": True, "question": q, "answer": a, "facts": [FACT]}, **k)


def test_five_words_in_a_row_are_listed_and_four_are_not():
    assert W.group(_r("SDL ni asilimia 3.5. Wasiliana mapema sana kupitia tovuti.")) == "neither"
    assert W.group(_r("SDL ni asilimia 3.5. Wasiliana mapema sana kupitia.")) is None
    assert W.group(_r(FACT)) is None


def test_a_fact_word_breaks_the_run_and_so_does_a_sentence_end():
    assert W.group(_r("Wasiliana mapema sana SDL kupitia tovuti")) is None
    assert W.group(_r("Wasiliana mapema sana. Pitia tovuti rasmi leo.")) is None


def test_the_askers_words_and_the_missing_part_are_told_apart():
    assert W.group(_r("Kiwanda changu kipya cha matofali hulipa SDL", q="kiwanda changu kipya cha matofali kinalipa SDL")) == "question"
    assert W.group(_r(FACT + " Sina taarifa kuhusu muda wa kuomba marejesho.")) == "missing"


def test_abstaining_and_understand_rows_are_not_scanned():
    assert W.group(_r("", covers=False)) is None and W.group({"kind": "understand", "question": "x"}) is None
