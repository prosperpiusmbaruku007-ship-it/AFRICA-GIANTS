# -*- coding: utf-8 -*-
"""W4: chike/core_v2/amounts.py (the additive Swahili number-word reader) against its pre-registered bars. The unit corpus is `eval/controls/stage2_diagnosis_2026_12_19/w4_cases.py` (expected values computed by arithmetic there, independent of any parser);
the suite scan and the pattern-check cases are pinned from `w4_measure_out.json` (produced by `w4_measure.py`)."""
import json, os, re, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, REPO); sys.path.insert(0, D)
from chike.core_v2 import amounts as A  # noqa: E402
import w4_cases  # noqa: E402


def test_no_compiled_pattern_holds_a_control_character_and_the_source_has_none():
    """R39: a non-raw "\\b" compiled to a literal backspace in this module's own history and silently disabled a guard."""
    bad = [k for k, v in vars(A).items() if isinstance(v, re.Pattern) and any(ord(c) < 32 for c in v.pattern)]
    assert not bad, bad
    src = open(os.path.join(REPO, "chike", "core_v2", "amounts.py"), encoding="utf-8").read()
    assert not [c for c in src if ord(c) < 32 and c not in "\r\n\t"], "control character in the source"


def test_the_unit_corpus_is_at_least_150_and_the_new_reader_passes_every_case_in_its_scope():
    C = w4_cases.build()
    assert len(C) >= 150
    for cid, kind, text, exp in C:
        if kind == "head":
            assert A.read_headcount(text) == exp, (cid, text)
        elif kind == "digits":
            continue                                           # the digit / slang forms belong to chike.core_v2.validate, measured in w4_measure_out.json
        else:
            vals = [x.value for x in A.read_amounts(text) if x.value is not None]
            assert vals == (exp if isinstance(exp, list) else []), (cid, text, vals)


def test_ambiguous_forms_never_yield_a_value_and_are_flagged():
    for text in ("mshahara mia tano elfu", "mshahara tano elfu", "ada laki tano elfu", "mshahara elfu mia tano", "mshahara laki 1500", "mshahara laki laki", "kodi ya milioni tatu na elfu mia mbili"):
        r = A.read_amounts(text)
        assert r and all(x.value is None and x.kind == "ambiguous" for x in r), (text, r)


def test_planted_false_value_specimens_the_first_headcount_reader_produced_stay_dead():
    """Each was a FALSE VALUE on the suite scan (section 13 of the plan) and is now a case: none may come back."""
    for text in ("Mshahara wa mfanyakazi wangu ni 750000, PAYE ni ngapi?", "Namlipa mfanyakazi laki 4 na nusu kwa mwezi", "mshahara wa mfanyakazi ni 1,500,000/=", "Namlipa mfanyakazi 2.5m kwa mwezi",
                 "mwezi mmoja umepita, vibarua wangu", "Mfanyakazi alifanya kazi siku 26 mwezi huu", "Mfanyakazi wangu analipwa dola 500 za Marekani kwa mwezi", "Watu 3 wa kwanza wanapata TZS 1,200,000, wanne wanaofuata TZS 800,000, watano wa mwisho TZS 500,000",
                 "Mwezi Januari nilikuwa na watu 9, Februari nikaongeza mmoja kufikia 10", "NSSF ina mgawanyo mmoja tu wa 10 kwa 10 kati ya mwajiri na mfanyakazi, sivyo?"):
        assert A.read_headcount(text) is None, text
    assert [x.value for x in A.read_amounts("wafanyakazi 5 laki 6 kila mmoja")] == [600000], "5 is not read as 5 x laki"
    assert A.read_headcount("wafanyakazi 5 laki 6 kila mmoja") is None, "a digit directly before a scale word is ambiguous: no headcount is guessed (the existing parser's own reading is used)"
    assert A.read_headcount("5 wafanyakazi wangu") == 5 and A.read_headcount("mwezi mmoja umepita, vibarua wangu") is None, "the backward search never skips to an earlier number"
    assert A.read_headcount("sina wafanyakazi") == 0 and A.read_headcount("sina wafanykazi 3") is None


def test_the_measurement_output_pins_the_bars():
    o = json.load(open(os.path.join(D, "w4_measure_out.json"), encoding="utf-8"))
    assert o["n_cases"] >= 150 and o["new_reader_case_failures"] == []
    assert o["bars"]["a_negative_cases_false_values"] == 0 and o["bars"]["a_suite_readings_rejected_by_a_person"] == 0
    assert o["bars"]["b_pattern_cases"] == "7/7"
    assert o["bars"]["c_disagreements_with_existing_amounts"] == 0 and o["bars"]["c_disagreements_with_existing_headcount"] == 0
    assert o["suites"]["n_texts"] == 5993 and o["suites"]["differ_from_existing"] == 0
    # the existing parsers' defects found by the same corpus are recorded (not fixed here): the corpus must keep reproducing them
    assert o["existing_parser_case_failures"], "the existing parser fails some corpus cases (laki na nusu, bare scale words, laki-laki ...)"
    # no value in any recorded suite pair is the product of a bare/glued/ambiguous form
    assert all(p["value"] is not None for p in o["suites"]["distinct_span_value_pairs"])


def test_the_module_is_not_wired_into_the_pipeline_yet():
    """The measurement is of the reader alone. Wiring it into frame slots or engines is a separate change that must be re-measured; this test fails the day something imports it, so that day cannot pass unnoticed."""
    hits = []
    for root, _d, files in os.walk(os.path.join(REPO, "chike")):
        for f in files:
            if f.endswith(".py") and f != "amounts.py":
                src = open(os.path.join(root, f), encoding="utf-8").read()
                if re.search(r"core_v2\s+import[^\n]*\bamounts\b|core_v2\.amounts|from\s+\.\s+import[^\n]*\bamounts\b|from\s+\.amounts", src):
                    hits.append(os.path.join(root, f))
    assert not hits, "wired without re-measurement: %s" % hits
