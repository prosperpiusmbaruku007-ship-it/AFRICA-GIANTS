# -*- coding: utf-8 -*-
"""v21 PC7 (founder, 2026-12-28): sales of VAT-EXEMPT goods are not registration turnover, so a figure of exempt sales must not get "Ndiyo, unatakiwa kujisajili".

RULE, read in data/source_documents/tra/vat_act_cap148_re2023.pdf (edition asserted below): the turnover for registration excludes "the value of a supply that would not be a taxable supply if the person were a taxable person", and a
taxable supply is "a supply, other than an exempt supply". The Act does not say whether a person with ONLY exempt sales may register.
CAUSE: the route tested the figure and its period only; nothing read the word "zilizosamehewa". FIX: the statement the founder approved on 2026-11-25 (VAT_EXEMPT_SALES_THRESHOLD_TEXT), word for word, after an opening approved 2026-12-28.
PC7b (founder, 2026-12-28): the same when the question NAMES what is sold and does not say exempt or taxable. No list of exempt goods and no classification of what is named."""
import os
import re
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, REPO)
from chike import routing                                                   # noqa: E402
from chike.model_abstraction import ModelBackend                            # noqa: E402
from chike.orchestrator import Orchestrator                                 # noqa: E402
from chike.rules_engine import fixed_statements as FS                       # noqa: E402


class _NoModel(ModelBackend):
    def generate(self, prompt, params=None):
        return "MODEL"


def ask(q):
    return Orchestrator(backend=_NoModel(), retriever=lambda *a, **k: ["x"], system_prompt="x").answer(q)


OPEN_ALL = "Mauzo ya TZS {} uliyotaja ni ya bidhaa zilizosamehewa VAT, kwa hiyo hayahesabiwi kwenye kizingiti cha usajili."
OPEN_SOME = ("Kabla ya kulinganisha na kizingiti, toa mauzo ya bidhaa zilizosamehewa VAT. Niambie mauzo ya bidhaa zinazotozwa VAT tu (pamoja na za kiwango 0%), na kama ni ya miezi 12 au miezi 6.")
ALL_EXEMPT = [
    ("Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT, natakiwa kujisajili VAT?", "250,000,000"),
    ("Nauza dawa za binadamu zilizosamehewa VAT, mauzo TZS 250,000,000 kwa mwaka. Nijisajili VAT?", "250,000,000"),
    ("Nina mauzo ya TZS 120,000,000 kwa miezi 6, bidhaa zote ni exempt. Lazima nisajili VAT?", "120,000,000"),
    ("Mauzo ni milioni 250 ya bidhaa zilizosamehewa VAT, natakiwa kujisajili VAT?", "250,000,000"),
    ("Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa za msamaha wa VAT, natakiwa kujisajili VAT?", "250,000,000"),
    ("Nauza mahindi ambayo hayatozwi VAT, mauzo yangu ni milioni 300 kwa mwaka, lazima nijisajili VAT?", "300,000,000"),
    ("Mauzo yangu ni wastani wa milioni 25 kila mwezi, bidhaa hazitozwi VAT, natakiwa kujisajili VAT?", "25,000,000"),
    ("Mauzo yangu ni TZS 150,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT, natakiwa kujisajili VAT?", "150,000,000"),
    ("I sell VAT exempt goods, my sales are TZS 250,000,000 per year. Do I need to register for VAT?", "250,000,000"),
]
SOME_EXEMPT = [
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, na baadhi ya bidhaa ni exempt. Natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT na TZS 20,000,000 ya bidhaa za kawaida, natakiwa kujisajili VAT?",
    "Nauza mahindi na soda, mahindi yamesamehewa VAT, mauzo yangu ni milioni 300 kwa mwaka, nisajili VAT?",
    "Nauza bidhaa zilizosamehewa VAT na vinywaji, mauzo TZS 250,000,000 kwa mwaka, nijisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, sehemu ni ya bidhaa zilizosamehewa VAT. Natakiwa kujisajili VAT?",
]
NAMED = [        # PC7b: names what is sold, does not say how VAT treats it, and the figure is at or above a threshold
    "nauza mahindi, mauzo milioni 250 kwa mwaka, nisajili VAT?",
    "Nauza simu. Mauzo yangu ni milioni 250 kwa mwaka. Nijisajili VAT?",                                      # a taxable-looking good gets the same: nothing is classified
    "Nina mgahawa, mauzo yangu ni TZS 250,000,000 kwa mwaka, natakiwa kujisajili VAT?",
    "Mauzo yangu ya mbolea ni TZS 200,000,000 kwa mwaka, natakiwa kujisajili VAT?",
    "Nauza mahindi, nimeuza milioni 110 ndani ya miezi 6, nisajili VAT?",                                     # the six-month limb
    "Nauza mahindi, mauzo wastani wa milioni 25 kila mwezi, nisajili VAT?",                                    # the stated average
    "Nauza mahindi, mauzo milioni 250, nisajili VAT?",                                                         # no period
    "Naendesha hoteli, mauzo yangu ya mwaka yamezidi TZS 250 milioni, je ni lazima kusajili VAT?",              # a lower bound
    "Nauza mahindi. Mapato yangu ni TZS 120,000,000 katika miezi 6 lakini kwa mwaka mzima ni TZS 190,000,000, je nasajili VAT?",      # both limbs
    "I sell maize, my sales are TZS 250,000,000 per year. Do I need to register for VAT?",
    "Natoa huduma ya usafi, mauzo yangu ni TZS 250,000,000 kwa mwaka, natakiwa kujisajili VAT?",
    "Nauza samaki, mauzo yangu ni milioni 250 kwa mwaka, kwa hiyo sihitaji kujisajili VAT, sawa?",               # a negated premise
    "Mimi nina biashara ya kuuza vifaa, mauzo yangu ya mwaka bado hayajafika milioni 200 lakini ndani ya miezi 6 nimeuza milioni 110. Sihitaji kujisajili VAT kwa sababu mwaka bado haujaisha, siyo?",      # "Hapana. Unatakiwa ..." is the same verdict
    "Mimi ni mkulima wa korosho, mapato yangu ni milioni 300 kwa mwaka, nisajili VAT?",
    "Mahindi yangu nimeuza milioni 260 kwa mwaka, natakiwa kujisajili VAT?",
    "Biashara: maziwa. Mauzo yangu: milioni 260 kwa mwaka. Natakiwa kujisajili VAT?",
    # these named a business and reached the MODEL before
    "Nina duka la dawa, mauzo ni milioni 300 kwa mwaka, nahitaji kusajili VAT?",
    "Mauzo ya saluni yangu ni milioni 220 kwa mwaka, je nisajili VAT?",
    "Kampuni yangu ni ya ujenzi, mapato ni milioni 400 kwa mwaka, je nasajili VAT?",
    "Shule yetu inaingiza milioni 500 kwa mwaka, tunatakiwa kujisajili VAT?",
    "Biashara yangu ya vinywaji imezidi milioni 250 kwa mwaka, je ni lazima kusajili VAT?",
]
PLAIN = [        # nothing is named: the plain verdict stays
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, nisajili VAT?",
    "Nauza bidhaa mbalimbali kwa jumla, mauzo yangu ni TZS 250,000,000 kwa mwaka, nisajili VAT?",
    "Nina biashara, mauzo yangu ni milioni 250 kwa mwaka, natakiwa kujisajili VAT?",
    "Nina duka, mauzo yangu ni milioni 250 kwa mwaka, natakiwa kujisajili VAT?",
    "Mimi ni mfanyabiashara wa kawaida, mauzo yangu ni milioni 250 kwa mwaka, nijisajili VAT?",
    "Duka letu lina mauzo ya TZS 300,000,000 kwa mwaka je tumevuka kizingiti cha VAT",
    "Nina wateja wengi, mauzo yangu ni milioni 250 kwa mwaka, nisajili VAT?",
    "Nauza kwa mkopo, mauzo yangu ni milioni 250 kwa mwaka, nisajili VAT?",
    "Nauza kidogo kidogo mtandaoni, mauzo yangu ni milioni 260 kwa mwaka, natakiwa kujisajili VAT?",
    "Katika miezi 6 iliyopita nimeuza jumla ya TZS milioni 120 — je nimefika kiwango cha VAT?",      # found by the sweep
    "Biashara yangu iko Mwanza, mauzo yangu ni milioni 260 kwa mwaka, natakiwa kujisajili VAT?",
    "Nina wafanyakazi 5, TIN na leseni ya biashara, mauzo yangu ni milioni 260 kwa mwaka, natakiwa kujisajili VAT?",
    "Ndani ya miezi 6 nimeuza milioni 110, ingawa mauzo yangu ya mwaka bado hayajafika milioni 200. Je nijisajili VAT?",
    "My sales are TZS 250,000,000 per year. Do I need to register for VAT?",
    # named, and said to be taxable
    "Nauza simu, bidhaa zinazotozwa VAT, mauzo yangu ni milioni 250 kwa mwaka, nisajili VAT?",
    "Nauza simu, hazijasamehewa VAT, mauzo yangu ni milioni 250 kwa mwaka, nisajili VAT?",
    "Nauza nje kahawa, zero-rated, mauzo yangu ni TZS 250,000,000 kwa mwaka, natakiwa kujisajili VAT?",
]
TAXABLE = [      # the word is absent, negated, or about something else: the engine's verdict stands
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa zero-rated, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka bila bidhaa za msamaha, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa zisizosamehewa VAT, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, bidhaa zangu hazijasamehewa VAT. Natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, bidhaa zangu si exempt. Natakiwa kujisajili VAT?",
    "Faini yangu ya TRA imesamehewa. Mauzo yangu ni TZS 250,000,000 kwa mwaka, natakiwa kujisajili VAT?",
    "Mwaka jana nilisamehewa faini na TRA. Mauzo yangu ni TZS 250,000,000 kwa mwaka, natakiwa kujisajili VAT?",
]


def _is_opening_plus_statement(r, opening):
    assert r.text.strip() == opening + "\n\n" + FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT, r.text
    assert not re.search(r"\bNdiyo\b|unatakiwa kujisajili", r.text, re.I)
    assert [s.sub_question.computation_type for s in r.sub_answers] == ["fixed_statement"], "a reviewed route, never auto-sent"


@pytest.mark.parametrize("q,figure", ALL_EXEMPT)
def test_all_exempt_sales_open_with_the_askers_own_figure(q, figure):
    _is_opening_plus_statement(ask(q), OPEN_ALL.format(figure))


@pytest.mark.parametrize("q", SOME_EXEMPT + NAMED)
def test_partly_exempt_or_unclassified_sales_ask_for_the_taxable_part(q):
    _is_opening_plus_statement(ask(q), OPEN_SOME)


@pytest.mark.parametrize("q", PLAIN)
def test_the_plain_verdict_stays_when_nothing_is_named_or_it_is_said_to_be_taxable(q):
    r = ask(q)
    assert "unatakiwa kujisajili VAT" in r.text and OPEN_SOME not in r.text, r.text


@pytest.mark.parametrize("q", ["Nauza mahindi, mauzo milioni 90 kwa mwaka, nisajili VAT?", "Nauza mahindi, mauzo yangu ni TZS 150,000,000 kwa mwaka, nisajili VAT?"])
def test_below_the_threshold_nothing_changes(q):
    r = ask(q)
    assert OPEN_SOME not in r.text and [s.sub_question.computation_type for s in r.sub_answers] == ["vat_registration"], r.text


@pytest.mark.parametrize("q", [
    "Nina wafanyakazi 12, nauza mchele, mauzo TZS 250,000,000 kwa mwaka — SDL ni ngapi na je nasajili VAT?",
    "Nauza mchele. Nina wafanyakazi 11 na mishahara TZS 5,500,000 — nataka kujua SDL, na pia je nasajili VAT kama mapato ni TZS 205,000,000?",      # the goods are in ANOTHER part of the message
])
def test_a_two_part_message_keeps_its_other_part(q):
    r = ask(q)
    assert OPEN_SOME in r.text and "SDL" in r.text and not re.search(r"\bNdiyo\b|unatakiwa kujisajili", r.text, re.I), r.text


def test_asking_whether_the_goods_are_charged_is_not_saying_so():
    r = ask("Je mahindi yanatozwa VAT? Mauzo yangu ni milioni 260 kwa mwaka, natakiwa kujisajili VAT?")
    assert OPEN_SOME in r.text and "unatakiwa kujisajili" not in r.text, r.text


def test_nothing_in_the_detector_lists_goods():
    from chike import goods_named as G
    for w in ("mahindi", "mchele", "dawa", "vitabu", "mbolea", "simu", "nguo", "maziwa", "xyzabc"):
        assert w not in G._NEUTRAL and G.named(f"nauza {w}, mauzo milioni 250") == w


@pytest.mark.parametrize("q", TAXABLE)
def test_taxable_sales_keep_the_verdict(q):
    r = ask(q)
    assert r.text.startswith("Ndiyo, unatakiwa kujisajili VAT."), r.text


@pytest.mark.parametrize("q", [
    "Mauzo yangu ni TZS 15,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT, nahitaji mashine ya EFD?",          # EFD ask
    "Dawa za TZS 5,000,000 zimesamehewa VAT?",                                                                # no registration ask
    "Je, kuna msamaha wa VAT kwa mauzo ya TZS 250,000,000 kwa mwaka?",                                          # asks for an exemption
    "Nauza bidhaa zilizosamehewa VAT, naweza kudai input VAT ya TZS 2,000,000?",
])
def test_neighbouring_questions_are_not_captured(q):
    assert not routing.vat_registration_on_exempt_sales(q)
    assert ask(q).text.strip() != FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT


def test_the_statement_says_what_the_act_says():
    src = os.path.join(REPO, "data", "source_documents", "tra", "vat_act_cap148_re2023.pdf")
    if not os.path.exists(src):
        pytest.skip("the source PDF is git-ignored and absent here")
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    from check_source_editions import assert_edition
    assert_edition("tra/vat_act_cap148_re2023.pdf", "R.E. 2023")
    assert "HAYAHESABIWI" in FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT and "200,000,000" in FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT and "100,000,000" in FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT


def test_the_v2_path_gives_the_same_statement():
    from chike.core_v2 import pipeline as P
    from tests.test_core_v2 import Ans, FakeCore, NOW, fr
    q = ALL_EXEMPT[0][0]
    for topic, task in (("vat", "applicability"), ("vat", "registration"), ("other", "other")):
        r = P.handle(q, None, core=FakeCore({q: fr(topic, task)}), answerer=Ans(), now=NOW)
        assert r["reply"].strip() == OPEN_ALL.format("250,000,000") + "\n\n" + FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT and r["path"] == "engine:fixed_statement" and "MODEL SENTENCE" not in r["reply"], (topic, task, r["path"], r["reply"][:80])
    r = P.handle(NAMED[0], None, core=FakeCore({NAMED[0]: fr("vat", "applicability")}), answerer=Ans(), now=NOW)
    assert r["reply"].startswith(OPEN_SOME) and "Ndiyo" not in r["reply"] and r["path"] == "engine:fixed_statement", r["reply"][:120]
