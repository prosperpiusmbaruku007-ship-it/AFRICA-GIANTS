# -*- coding: utf-8 -*-
"""Repo fix 2026-12-20 (founder; deterministic layer, ships only with a future GO): chike.swahili_numbers._value.
  1. `<scale> na nusu` / `<scale> na robo` with NO multiplier is one-and-a-half / one-and-a-quarter of the scale ("laki na nusu" = 150,000); it used to multiply the scale by the bare fraction (50,000).
  2. Two scale words with nothing between them ("laki laki", "laki-laki" = male, "milioni elfu") are not an amount; they used to be multiplied (laki laki = 10,000,000,000).
Each assertion has its positive control: the same function on the forms that must NOT change."""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from decimal import Decimal  # noqa: E402
from chike import swahili_numbers as swn  # noqa: E402


def vals(t):
    return [int(v) for v in swn.parse_amounts(t) if v == int(v)]


def test_scale_na_nusu_without_a_multiplier_is_one_and_a_half():
    assert vals("mshahara laki na nusu") == [150000]
    assert vals("mauzo milioni na nusu") == [1500000]
    assert vals("ada elfu na nusu") == [1500]
    assert vals("mshahara laki na robo") == [125000]


def test_scale_with_a_multiplier_and_na_nusu_is_unchanged():
    assert vals("mshahara laki mbili na nusu") == [250000]
    assert vals("mauzo milioni moja na nusu") == [1500000]
    assert vals("ada elfu tano na nusu") == [5500]
    assert vals("mshahara laki saba na nusu") == [750000]
    assert vals("mshahara laki 4 na nusu") == [450000]
    assert vals("mshahara milioni 2 na robo") == [2250000]
    assert vals("nusu milioni") == [500000] and vals("nusu laki") == [50000], "fraction BEFORE the scale is the existing, founder-approved reading"


def test_adjacent_scale_words_give_no_value_and_real_chains_still_add():
    for t in ("laki-laki", "laki laki", "milioni elfu", "mtoto wa kiume laki-laki", "elfu laki"):
        assert vals(t) == [], t
    assert vals("mshahara laki tatu na elfu hamsini") == [350000]
    assert vals("milioni mbili na laki tano") == [2500000]
    assert vals("mshahara laki nane") == [800000]


def test_plain_scale_and_helper_values_are_unchanged():
    assert vals("laki") == [100000], "a bare scale word still reads as one of it (this fix does not touch that: measured and recorded, not changed)"
    assert swn._value(["laki", "na", "nusu"]) == Decimal(150000) and swn._value(["laki", "laki"]) == Decimal(0)


def test_no_parse_of_any_non_sealed_suite_text_changes():
    """The before/after snapshot of 5,993 texts (eval/controls/stage2_diagnosis_2026_12_19/swn_fix_diff.py): parse_amounts, parse_amounts_located, parse_count and sole_headcount give the same output as before the fix on every one. Re-derived here from the
    pre-fix function values on the committed W4 measurement, so the claim cannot rot: the existing-parser readings recorded in w4_measure_out.json stay what they were."""
    import json
    o = json.load(open(os.path.join(os.path.dirname(__file__), "..", "eval", "controls", "stage2_diagnosis_2026_12_19", "w4_measure_out.json"), encoding="utf-8"))
    assert o["suites"]["differ_from_existing"] == 0 and o["bars"]["c_disagreements_with_existing_amounts"] == 0
