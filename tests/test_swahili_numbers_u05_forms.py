# -*- coding: utf-8 -*-
"""U05 number forms (founder-approved 2026-12-05, a live grounding bug): "laki tatu na elfu hamsini" = 350,000 (it read 5,300,000), "nusu milioni" = 500,000 (it read nothing, so a CORRECT model slot was dropped),
compound scales ("milioni mbili na laki tano"), "robo milioni", and slang decimals ("TZS 1.5m" grounded 15,000,000). Each planted (scratch/plants_swn_u05.py). The regression guards are the existing
tests/test_swahili_numbers*.py and the routing sweeps, which run in the same suite."""
import os
import sys
from decimal import Decimal

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chike import swahili_numbers as swn  # noqa: E402
from chike.core_v2 import validate as V  # noqa: E402

FORMS = [
    ("laki tatu na elfu hamsini", 350000), ("nusu milioni", 500000), ("milioni mbili na laki tano", 2500000), ("robo milioni", 250000), ("nusu laki", 50000),
    ("laki nne na nusu", 450000), ("laki saba na nusu", 750000), ("elfu hamsini", 50000), ("milioni moja na nusu", 1500000), ("laki sita", 600000), ("laki mbili na nusu", 250000),
    ("milioni 1.2", 1200000), ("laki 4 na nusu", 450000), ("elfu 300", 300000), ("milioni 2", 2000000), ("laki nane", 800000),
]


@pytest.mark.parametrize("text,value", FORMS)
def test_parse_amounts_reads_each_form_as_exactly_one_correct_amount(text, value):
    got = swn.parse_amounts(f"mshahara ni {text}")
    assert [int(v) for v in got] == [value], got


@pytest.mark.parametrize("text,value", FORMS + [("450k", 450000), ("TZS 1.5m", 1500000), ("2,5m", 2500000), ("1,500k", 1500000), ("300k", 300000)])
def test_the_grounding_set_contains_the_correct_value(text, value):
    assert value in V._ints_in(f"mshahara ni {text}")


@pytest.mark.parametrize("text,wrong", [("laki tatu na elfu hamsini", 5300000), ("milioni mbili na laki tano", 7000000), ("TZS 1.5m", 15000000), ("2,5m", 25000000), ("450k", 4500000)])
def test_the_grounding_set_does_not_contain_the_old_wrong_value(text, wrong):
    assert wrong not in V._ints_in(f"mshahara ni {text}")


@pytest.mark.parametrize("text", ["theluthi mbili ya watu 30", "nusu ya wafanyakazi 40", "robo ya mshahara wake"])
def test_a_fraction_quantifier_is_still_not_an_amount(text):
    assert [int(v) for v in swn.parse_amounts(text) if int(v) >= 10000] == []


def test_the_fraction_scale_rule_does_not_swallow_a_following_number():
    assert [int(v) for v in swn.parse_amounts("nusu milioni na watu 12")][:1] == [500000]


def test_a_correct_slot_is_now_grounded_and_the_old_wrong_one_is_not():
    assert V.grounded(350000, ["mshahara ni laki tatu na elfu hamsini"]) is True
    assert V.grounded(500000, ["mshahara wangu ni nusu milioni"]) is True
    assert V.grounded(5300000, ["mshahara ni laki tatu na elfu hamsini"]) is False
    assert V.grounded(15000000, ["mauzo ni TZS 1.5m"]) is False and V.grounded(1500000, ["mauzo ni TZS 1.5m"]) is True


def test_slang_helper_cases():
    assert V._slang_amount("450", 1000) == 450000 and V._slang_amount("1.5", 10 ** 6) == 1500000 and V._slang_amount("2,5", 10 ** 6) == 2500000
    assert V._slang_amount("1,500", 1000) == 1500000 and V._slang_amount("1.2.3", 1000) is None and V._slang_amount("x", 1000) is None
    assert isinstance(swn.parse_amounts("nusu milioni")[0], Decimal)
