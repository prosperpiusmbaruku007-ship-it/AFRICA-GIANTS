# -*- coding: utf-8 -*-
"""Floors plan step 1 (2026-12-06): the phrase banks are DATA a reviewer reads. Pin that (a) the committed review file equals what the module prints, so the advisor reads exactly what the build uses;
(b) no bank repeats a phrase (a repeated phrase is a row that dedupe will drop and a template count that lies); (c) importing the module has no side effects (R40)."""
import io
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))


def test_review_file_is_what_the_module_prints():
    import gen_floors_step1 as G
    committed = io.open(os.path.join(REPO, "docs", "qwen17_phrase_banks", "REVIEW_step1.md"), encoding="utf-8", newline="").read().replace("\r\n", "\n")
    assert committed == G.review_text(), "run: python scripts/qwen17/gen_floors_step1.py --review"


def test_no_bank_repeats_a_phrase():
    import gen_floors_step1 as G
    banks = {n: getattr(G, n) for n in ("DATES", "FRAGMENTS", "FOLLOW_NUM", "FOLLOW_NUM_T", "CORRECTIONS", "CORRECT_T", "SWITCH", "CONTINUE", "CONTINUE_T", "MENU_SHORT", "RT_PRE", "DIGIT_WRAP", "FRAG_WRAP")}
    for n, b in banks.items():
        assert len(b) == len(set(b)), (n, [x for x in b if b.count(x) > 1])
    for n in ("NUM_EXTRA", "HC_EXTRA"):
        b = getattr(G, n)
        assert len(b) == len({t for t, _ in b}), n


def test_every_number_form_carries_the_integer_it_names():
    import gen_floors_step1 as G
    forms = dict(G.NUM_EXTRA)
    assert forms["laki 6"] == 600000 and forms["milioni 2.5"] == 2500000 and forms["elfu 800"] == 800000 and forms["shilingi laki saba na nusu"] == 750000
    assert dict(G.HC_EXTRA)["kumi na watano"] == 15 and dict(G.HC_EXTRA)["thelathini"] == 30


def test_import_has_no_environment_side_effects():
    before = (os.getcwd(), dict(os.environ), list(sys.argv))
    import importlib
    import gen_floors_step1 as G
    importlib.reload(G)
    assert (os.getcwd(), dict(os.environ), list(sys.argv)) == before
