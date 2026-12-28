# -*- coding: utf-8 -*-
"""v21 PC2 (master plan C4): the engine must not ask for a figure the question already states, and must still ask when it does not (rows eval_281, eval_334, eval_318, and eval_326 whose recorded path was the same ask).

Every specimen goes through the real Orchestrator (R31: natural wording, no engine call with a hand-supplied argument). The clean limbs are as important as the firing ones: a figure is computed only where one reading exists."""
import re

import pytest

from chike import rules_engine, swahili_numbers as swn
from chike.model_abstraction import ModelBackend
from chike.orchestrator import Orchestrator


class _Silent(ModelBackend):
    def generate(self, prompt, params=None):
        return ""


def ask(q):
    return Orchestrator(backend=_Silent(), retriever=lambda *a, **k: ["x"], system_prompt="x").answer(q)


E281 = "Mshahara wake ni mkubwa kidogo, unafika TZS 920,000 hivi — PAYE yake ni ngapi?"
E334 = "Mfanyakazi ana mshahara wa msingi TZS 600,000 na posho ya usafiri TZS 150,000 na bonasi ya mara moja TZS 200,000 — PAYE ya mwezi huu?"
E318 = "Nina wafanyakazi 11 na mishahara TZS 5,500,000 na nataka kujua SDL na NSSF na pia je nasajili VAT kama mapato ni TZS 205,000,000?"
E326 = "Mfanyakazi ni mkazi analipwa TZS 1,100,000 na mwenzake si mkazi analipwa TZS 1,100,000 — PAYE ya kila mmoja ni ngapi?"

GIVEN = [
    (E281, ["108,000"]),
    ("Mshahara wake unafika TZS 650,000 hivi kwa mwezi, PAYE ni ngapi?", ["46,000"]),
    (E334, ["950,000", "115,500"]),
    ("Namlipa dereva mshahara 500,000, posho ya nyumba 100,000 na kamisheni 80,000. PAYE yake ni ngapi?", ["680,000", "52,000"]),
    ("PAYE ya mtu mwenye mshahara laki sita na posho ya chakula laki moja ni ngapi?", ["700,000", "56,000"]),
    (E326, ["158,000", "165,000"]),
    ("Mfanyakazi asiye mkazi analipwa 800,000 na mwingine ni mkazi analipwa 800,000, PAYE yao ni ngapi?", ["120,000", "78,000"]),
    ("PAYE ya mshahara wa 800k ni ngapi?", ["78,000"]),
    ("NSSF contribution ya salary ya 500k ni ngapi?", ["100,000"]),
    ("Nina wafanyakazi 12, mishahara jumla 6,000k, SDL ni ngapi?", ["210,000"]),
    ("nina wafanyakazi wanne kila mmoja laki tatu, NSSF ni ngapi", ["1,200,000", "240,000"]),
]


@pytest.mark.parametrize("q,needles", GIVEN)
def test_a_figure_already_in_the_question_is_computed_not_asked_for(q, needles):
    r = ask(q)
    assert not r.needs_clarification, r.text
    for n in needles:
        assert n in r.text, (n, r.text)


def test_eval_318_vat_part_is_answered_because_the_figure_crosses_both_limbs():
    r = ask(E318)
    assert not r.needs_clarification, r.text
    assert "192,500" in r.text and "1,100,000" in r.text and "Ndiyo, unatakiwa kujisajili VAT" in r.text
    assert "205,000,000" in r.text and "200,000,000" in r.text and "100,000,000" in r.text


@pytest.mark.parametrize("q,expected", [
    ("Je nasajili VAT kama mapato ni TZS 200,000,000?", True),              # inclusive, as vat_registration
    ("Je nasajili VAT kama mapato ni TZS 199,999,999?", False),             # crosses the six-month limb only if it IS a six-month figure
    ("Je nasajili VAT kama mapato ni TZS 120,000,000?", False),
    ("Je nasajili VAT kama mapato ni TZS 40,000,000?", False),
    ("Mauzo yangu ni TZS 250,000,000 ya bidhaa zilizosamehewa VAT, je nisajili VAT?", False),               # vd_14: exempt sales are not the turnover the threshold tests
    ("Tangu nifungue biashara miaka 4 iliyopita nimeuza TZS 210,000,000, je nasajili VAT?", False),      # a multi-year total addresses no limb
])
def test_vat_without_a_period_is_settled_only_when_every_period_gives_the_same_verdict(q, expected):
    r = ask(q)
    assert ("Ndiyo, unatakiwa kujisajili VAT" in r.text) is expected, r.text


STILL_ASK = [
    "what is PAYE kwa salary na profit ya 900000?",                                                       # the figure is a profit; "salary" is only mentioned
    "PAYE ya mfanyakazi wangu ni ngapi?",
    "Nataka kujua PAYE ya mshahara wa dereva wangu ni shilingi ngapi",
    "nina wafanyakazi wanne, NSSF yao ni ngapi",
    "mfanyakazi analipwa kama TZS 500,000 hivi, PAYE yake ni ngapi",                                      # ex_03, a frozen probe: 'kama' + quantity stays a guess
    "Mshahara wake ni karibu TZS 500,000 hivi, PAYE ni ngapi?",
    "Mshahara wake unafika laki tano hivi, PAYE ni ngapi?",                                               # a rounded word figure with a hedge
    "Mshahara ni TZS 700,000 pamoja na posho, PAYE ni ngapi?",                                            # one figure, gross/net unstated: unchanged
    "mshahara wa msingi TZS 500,000 pamoja na posho TZS 100,000, PAYE ni ngapi",                          # ex_11, a frozen probe: "including" or "plus"?
    "Mfanyakazi ana mshahara TZS 600,000 na posho ya kurudisha gharama za safari TZS 150,000, PAYE ni ngapi?",   # a reimbursement is outside the base
    "Mfanyakazi ana mshahara TZS 600,000 na posho TZS 150,000 na mkopo TZS 300,000, PAYE ni ngapi?",      # a figure with no pay role
    "Mshahara TZS 600,000 na bonasi ya mwaka TZS 1,200,000, PAYE ya mwezi ni ngapi?",                     # a yearly component in a monthly base
    "Mfanyakazi wa serikali ana mshahara TZS 600,000 na posho ya nyumba TZS 150,000, PAYE ni ngapi?",     # government allowances are excluded by law
    "Mfanyakazi analipwa TZS 900,000 na mwenzake analipwa TZS 700,000 na mmoja si mkazi, PAYE ni ngapi?", # which one is non-resident is not stated
]


@pytest.mark.parametrize("q", STILL_ASK)
def test_a_figure_that_is_missing_or_has_two_readings_is_still_asked_for(q):
    r = ask(q)
    assert r.needs_clarification, r.text
    assert not re.search(r"(?:PAYE|NSSF)[^.]*=\s*TZS", r.text), r.text


def test_sdl_and_nssf_bases_do_not_use_the_paye_component_sum():
    """The component sum is the PAYE base (paye_base_employment_income). NSSF's base has its own definition, so this route must not feed it."""
    assert ask(E334.replace("PAYE ya mwezi huu", "NSSF ya mwezi huu ni ngapi")).needs_clarification


def test_component_reader_needs_every_figure_labelled():
    assert [int(a) for a in swn.parse_pay_components(E334)] == [600000, 150000, 200000]
    assert swn.parse_pay_components("Mshahara TZS 600,000 na TZS 150,000, PAYE?") is None
    assert swn.parse_pay_components("Posho ya nyumba TZS 150,000 na bonasi TZS 50,000, PAYE?") is None       # no basic salary


def test_the_component_answer_says_what_was_added_and_what_would_change_it():
    t = ask(E334).text
    assert "TZS 600,000 + TZS 150,000 + TZS 200,000 = TZS 950,000" in t and "kurudisha gharama" in t


def test_k_suffix_reads_only_money_shapes():
    assert [int(a) for a in swn.parse_amounts("mshahara 800k")] == [800000]
    assert [int(a) for a in swn.parse_amounts("mshahara 1,500K kwa mwezi")] == [1500000]
    assert [int(a) for a in swn.parse_amounts("sheria 12kg na 5km")] == []
    assert swn.parse_amounts("1.2.3k") == []


def test_model_fallback_amounts_still_pass_the_base_check_on_a_form_the_parser_cannot_read():
    """The 2026-11-16 bypass tests used '800k' as the unreadable form; it is readable now, so the same bypass is re-tested on one that is not (R26)."""
    from chike.extraction import SlotExtractor

    class _M(ModelBackend):
        def generate(self, prompt, params=None):
            return ('{"gross_monthly_payroll": {"value": 800000, "confidence": "high"}, "employee_count": {"value": 1, "confidence": "high"}}'
                    if "Toa sehemu hizi" in prompt else "")

    def run(q):
        b = _M()
        return Orchestrator(backend=b, retriever=lambda *a, **k: [], system_prompt="x", extractor=SlotExtractor(b)).answer(q).text
    assert swn.parse_amounts("amana ya 800elf") == []
    assert "80,000" in run("Mshahara wa mfanyakazi ni 800elf kwa mwezi, NSSF ni ngapi?")                      # positive control: the fallback value is used
    assert "80,000" not in run("Nina amana ya 800elf, NSSF ni ngapi?")


def test_per_person_residency_engine():
    r = rules_engine.compute_paye_each([1100000, 1100000], resident=[True, False])
    assert int(r.amount) == 158000 + 165000
    with pytest.raises(ValueError):
        rules_engine.compute_paye_each([1, 2, 3], resident=[True, False])


def test_a_scale_word_glued_to_its_number_is_one_amount():
    """Found while authoring the specimen above: "laki8" was read as a bare "laki" = 100,000 and COMPUTED on."""
    assert [int(a) for a in swn.parse_amounts("mshahara ni laki8")] == [800000]
    assert [int(a) for a in swn.parse_amounts("mshahara ni elfu450")] == [450000]
    assert "78,000" in ask("PAYE ya mshahara wa laki8 ni ngapi?").text
