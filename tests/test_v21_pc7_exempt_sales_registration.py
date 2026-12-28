# -*- coding: utf-8 -*-
"""v21 PC7 (founder, 2026-12-28): sales of VAT-EXEMPT goods are not registration turnover, so a figure of exempt sales must not get "Ndiyo, unatakiwa kujisajili".

RULE, read in data/source_documents/tra/vat_act_cap148_re2023.pdf (edition asserted below): the turnover for registration excludes "the value of a supply that would not be a taxable supply if the person were a taxable person", and a
taxable supply is "a supply, other than an exempt supply". The Act does not say whether a person with ONLY exempt sales may register.
CAUSE: the route tested the figure and its period only; nothing read the word "zilizosamehewa". FIX: the question gets the statement the founder approved on 2026-11-25 (VAT_EXEMPT_SALES_THRESHOLD_TEXT), word for word."""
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


EXEMPT = [
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT, natakiwa kujisajili VAT?",
    "Nauza dawa za binadamu zilizosamehewa VAT, mauzo TZS 250,000,000 kwa mwaka. Nijisajili VAT?",
    "Nina mauzo ya TZS 120,000,000 kwa miezi 6, bidhaa zote ni exempt. Lazima nisajili VAT?",
    "Mauzo ni milioni 250 ya bidhaa zilizosamehewa VAT, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka, na baadhi ya bidhaa ni exempt. Natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa za msamaha wa VAT, natakiwa kujisajili VAT?",
    "Nauza mahindi ambayo hayatozwi VAT, mauzo yangu ni milioni 300 kwa mwaka, lazima nijisajili VAT?",
    "Mauzo yangu ni wastani wa milioni 25 kila mwezi, bidhaa hazitozwi VAT, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 150,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT, natakiwa kujisajili VAT?",
    "Mauzo yangu ni TZS 250,000,000 kwa mwaka ya bidhaa zilizosamehewa VAT na TZS 20,000,000 ya bidhaa za kawaida, natakiwa kujisajili VAT?",
    "I sell VAT exempt goods, my sales are TZS 250,000,000 per year. Do I need to register for VAT?",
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


@pytest.mark.parametrize("q", EXEMPT)
def test_exempt_sales_get_the_approved_statement_and_no_verdict(q):
    r = ask(q)
    assert r.text.strip() == FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT, r.text
    assert not re.search(r"\bNdiyo\b|unatakiwa kujisajili", r.text)
    assert [s.sub_question.computation_type for s in r.sub_answers] == ["fixed_statement"], "a reviewed route, never auto-sent"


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
    q = EXEMPT[0]
    for topic, task in (("vat", "applicability"), ("vat", "registration"), ("other", "other")):
        r = P.handle(q, None, core=FakeCore({q: fr(topic, task)}), answerer=Ans(), now=NOW)
        assert r["reply"].strip() == FS.VAT_EXEMPT_SALES_THRESHOLD_TEXT and r["path"] == "engine:fixed_statement" and "MODEL SENTENCE" not in r["reply"], (topic, task, r["path"], r["reply"][:80])
