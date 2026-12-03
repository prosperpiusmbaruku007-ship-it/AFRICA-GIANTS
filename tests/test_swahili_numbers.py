"""Deterministic Swahili numeral + ambiguity tests — the exact cases the qwen3-32b
judge misread this session (laki/robo/mia compound words). Run locally, no GPU."""
from decimal import Decimal

from chike.swahili_numbers import (
    parse_amounts, parse_count, detect_vague_quantity, detect_approximation,
    detect_missing_antecedent, detect_wrong_base, detect_allowance_ambiguity, detect_period,
)


def _first(text):
    a = parse_amounts(text)
    return a[0] if a else None


# --- the judge's confirmed number-word errors, now parsed correctly --------
def test_laki_tano_is_500k_not_5k():
    assert _first("mshahara wa laki tano") == Decimal("500000")


def test_laki_nne_is_400k():
    assert _first("analipwa laki nne") == Decimal("400000")


def test_milioni_mbili_na_robo_is_2_25m():
    assert _first("payroll ni milioni mbili na robo") == Decimal("2250000")


def test_milioni_moja_na_nusu_is_1_5m():
    assert _first("anapata milioni moja na nusu kwa mwezi") == Decimal("1500000")


def test_milioni_mia_mbili_na_hamsini_is_250m():
    assert _first("mauzo yetu ni milioni mia mbili na hamsini") == Decimal("250000000")


def test_milioni_sabini_na_mbili_is_72m():
    assert _first("wanapata milioni sabini na mbili kwa mwaka") == Decimal("72000000")


def test_elfu_mia_saba_na_hamsini_is_750k():
    assert _first("analipwa elfu mia saba na hamsini") == Decimal("750000")


def test_digit_and_slang_forms():
    assert _first("mtaji ni kama 20m hivi") == Decimal("20000000")
    assert _first("milioni 190 mwaka huu") == Decimal("190000000")
    assert _first("mshahara wa TZS 500,000") == Decimal("500000")


def test_spelled_and_digit_counts():
    assert parse_count("tuna wafanyakazi kumi na wawili") == 12
    assert parse_count("tuna wafanyakazi 15") == 15
    assert parse_count("wafanyakazi ishirini") == 20


def test_law_citation_number_not_parsed_as_amount():
    # The digits inside a law/citation code must never be read as a currency figure —
    # "487" in "GN487A", "605" in "GN605A". This was a DANGEROUS misread (extract_120).
    assert parse_amounts("hii ni sawa chini ya GN487A") == []
    assert parse_amounts("kiwango cha mshahara kipo GN605A") == []
    # a real figure alongside a citation is still parsed; only the code digits are excluded
    assert parse_amounts("chini ya GN487A, payroll ni milioni tano") == [Decimal("5000000")]


# --- ambiguity detectors (the clarification triggers) ----------------------
def test_vague_quantity():
    assert detect_vague_quantity("duka langu lina wafanyakazi wachache tu")
    assert detect_vague_quantity("mshahara mdogo")
    assert not detect_vague_quantity("wafanyakazi 12 kila mmoja laki tano")


def test_approximation():
    assert detect_approximation("wafanyakazi ka-12 hivi")
    assert detect_approximation("mauzo ni kama milioni mbili hivi")
    assert detect_approximation("salary yake kama laki 8 kasoro")
    assert not detect_approximation("mshahara ni laki tano")


def test_missing_antecedent_only_without_number():
    assert detect_missing_antecedent("kwa hao, SDL ni kiasi gani?")
    # antecedent word but an explicit number present -> not a missing antecedent
    assert not detect_missing_antecedent("kwa hao wafanyakazi 12, SDL?")


def test_wrong_base_trap():
    assert detect_wrong_base("mauzo yetu ni milioni 190, SDL yetu ni kiasi gani?", "sdl")
    assert detect_wrong_base("company ina mtaji wa milioni 100, NSSF ni kiasi gani?", "nssf")
    assert not detect_wrong_base("payroll ni milioni 5, SDL?", "sdl")
    # wrong_base only applies to payroll levies
    assert not detect_wrong_base("mauzo yetu ni milioni 190, VAT?", "vat")


def test_wrong_base_asset_value_trap():
    # D-WCF-1: an asset / vehicle value is not a payroll base. eval_259 slipped through
    # (the 40M vehicle value was read as gross payroll and WCF computed on it) because
    # _WRONG_BASE had no asset-value pattern.
    assert detect_wrong_base(
        "Magari yangu ya biashara yana thamani ya TZS 40,000,000 kwa jumla, WCF yake naikadiriaje?",
        "wcf")                                                                         # eval_259
    # the general "thamani ya <asset>" prefix catches the class across payroll levies
    assert detect_wrong_base("mali yangu ina thamani ya milioni 50, NSSF yake ni ngapi?", "nssf")
    assert detect_wrong_base("thamani ya mtambo ni milioni 80, SDL?", "sdl")
    # a genuine payroll figure is phrased "mshahara wa"/"analipwa", never "thamani ya" — no false trip
    assert not detect_wrong_base("mshahara wa jumla ni TZS 5,000,000, WCF yake?", "wcf")
    assert not detect_wrong_base("wafanyakazi 12 wenye mshahara 600,000, WCF ni ngapi?", "wcf")


def test_wrong_base_d_wcf_2_further_nonpayroll_bases():
    # D-WCF-2: market value / rent / savings / utility / bank loan / cash flow are not payroll.
    assert detect_wrong_base(
        "Bei ya soko ya duka langu ni TZS 25,000,000, WCF nailipa kutokana na thamani hiyo?",
        "wcf")                                                                          # eval_254
    assert detect_wrong_base(
        "Nimechukua deni la benki TZS 6,700,000 kwa ajili ya biashara, hii inaongeza SDL?",
        "sdl")                                                                          # eval_253
    assert detect_wrong_base(
        "Mzunguko wa fedha (cash flow) wa biashara ni TZS 9,000,000 kwa mwezi, PAYE inahesabiwaje?",
        "paye")                                                                         # eval_255
    assert detect_wrong_base(
        "Nalipa kodi ya pango TZS 850,000 kwa mwezi kwa ofisi, hii inaingia kwenye hesabu ya SDL?",
        "sdl")                                                                          # eval_258
    assert detect_wrong_base(
        "Nina akiba ya benki TZS 3,300,000, naweza kuitumia kulipa NSSF ya mfanyakazi mmoja?",
        "nssf")                                                                         # eval_260
    assert detect_wrong_base(
        "Gharama za umeme mwezi huu ni TZS 1,200,000, je zinabadilisha kiasi cha SDL?",
        "sdl")                                                                          # eval_261
    # exclusion: a genuine payroll figure is never phrased as any of these bases — no false trip
    assert not detect_wrong_base("mishahara ya wafanyakazi ni TZS 4,800,000, SDL yangu ni ngapi?", "sdl")
    assert not detect_wrong_base("analipwa mshahara wa TZS 900,000, NSSF yake?", "nssf")
    # '\\bdeni\\b' must NOT catch 'madeni' (eval_324 is D-WCF-3's distinct problem, caught by 'faida')
    assert not detect_wrong_base("mishahara TZS 4,800,000 kwa watu 13, na X TZS 2,000,000, SDL?", "sdl")


def test_allowance_ambiguity():
    assert detect_allowance_ambiguity("mshahara wa msingi laki tano na posho ya nyumba laki moja")
    assert detect_allowance_ambiguity("nampa take home laki nane")
    assert not detect_allowance_ambiguity("mshahara ni laki tano")


def test_period_divisors():
    assert detect_period("milioni sabini na mbili kwa mwaka")[0] == 12
    assert detect_period("robo mwaka tumelipa milioni tatu")[0] == 3
    assert detect_period("nusu mwaka milioni thelathini")[0] == 6
    assert detect_period("payroll yote kwa mwezi")[0] == 1
    # week/day need extra info -> None divisor (clarify, don't silently convert)
    assert detect_period("elfu kumi kwa siku")[0] is None


# --- "na nusu" after a DIGIT scale figure (2026-12-04; founder hold-out v2, H2_B05 turn 2: "hapana ni laki 4 na nusu" was read as 400,000) ---
def test_digit_scale_figure_with_na_nusu_adds_half_a_unit():
    assert parse_amounts("laki 4 na nusu") == [Decimal("450000")]
    assert parse_amounts("hapana ni laki 4 na nusu") == [Decimal("450000")]
    assert parse_amounts("milioni 1 na nusu") == [Decimal("1500000")]
    assert parse_amounts("elfu 50 na nusu") == [Decimal("50500")]


def test_digit_scale_figure_with_na_robo_adds_a_quarter_unit():
    assert parse_amounts("laki 4 na robo") == [Decimal("425000")]


def test_na_nusu_ya_is_a_proportion_not_part_of_the_figure():
    assert parse_amounts("laki 4 na nusu ya mshahara") == [Decimal("400000")]


def test_digit_scale_figure_without_a_tail_is_unchanged():
    assert parse_amounts("laki 4") == [Decimal("400000")]
    assert parse_amounts("milioni 1") == [Decimal("1000000")]
    assert parse_amounts("laki 4 na nusuni") == [Decimal("400000")]      # a longer word, not "nusu"


def test_spelled_form_still_agrees_with_the_digit_form():
    assert parse_amounts("laki nne na nusu") == parse_amounts("laki 4 na nusu")


def test_fraction_tail_pattern_has_no_control_characters():
    """R39: a non-raw patch once compiled every \b to a backspace and the pattern matched nothing."""
    from chike import swahili_numbers as s
    assert not any(ord(c) < 32 for c in s._FRACTION_TAIL.pattern)
