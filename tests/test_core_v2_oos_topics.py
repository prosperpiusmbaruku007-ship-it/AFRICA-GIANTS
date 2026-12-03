# -*- coding: utf-8 -*-
"""Explicit out-of-scope TOPIC terms (founder, 2026-12-03, decision 2): stamp duty, transfer pricing, digital services tax, depreciation, customs/import duty, excise, capital gains, property tax, crypto
(+ Zanzibar-own rules and another country's tax, which `foreign_jurisdiction` already owned). A message whose topic is one of these gets the polite refusal and never reaches the fact path; a named supported
levy/body/act in the same message still proceeds. Measured both ways on the real corpora (eval/results/oos_topic_terms_measure_2026_12_03.json); this file pins the rule, the escape and the collisions.
R17: probes written to CONTAIN the risky words in IN-SCOPE contexts, and probes that should come back CLEAN. Planted by scratch/plants_oos_topics.py."""
import glob
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.join(os.path.dirname(__file__), "..")
from chike.core_v2 import policy as P  # noqa: E402

POSITIVE = [
    ("Ushuru wa stempu kwa mkataba wa kampuni ni kiasi gani?", "stamp_duty"),
    ("Stamp duty ya agreement ya mauziano inakokotolewaje?", "stamp_duty"),
    ("Kodi ya stempu kwenye uhamishaji wa nyumba ni ngapi?", "stamp_duty"),
    ("Kuna ushuru wa stampu kwa hati za kampuni?", "stamp_duty"),
    ("Ushuru wa stepmu kwa mkataba wa kampuni ni kiasi gani?", "stamp_duty"),
    ("Bookkeeper wetu anauliza kuhusu transfer pricing", "transfer_pricing"),
    ("Bei ya uamisho kati ya kampuni zetu mbili inapangwaje kikodi?", "transfer_pricing"),
    ("Bei ya uhamisho kati ya kampuni mama na tanzu ikoje?", "transfer_pricing"),
    ("Kuna digital services tax Tanzania?", "digital_services_tax"),
    ("Kodi ya huduma za kidijitali ni asilimia ngapi?", "digital_services_tax"),
    ("Kiwango cha uchakavu wa gari la biashara ni kipi?", "depreciation"),
    ("Depreciation ya mashine inakatwa vipi?", "depreciation"),
    ("Import duty ya simu kutoka Dubai ni ngapi?", "customs"),
    ("Ushuru wa forodha kwa gari kutoka Japan ni kiasi gani?", "customs"),
    ("Ushuru wa forodh kwa gari kutoka Japan ni kiasi gani?", "customs"),
    ("Watu wa foradha watanitoza kiasi gani kwa mzigo wangu?", "customs"),
    ("Excise duty ya bia ni asilimia ngapi?", "excise"),
    ("Vinywaji ninavyouza vina ushuru wa bidhaa, kiwango chake ni kipi?", "excise"),
    ("Capital gains tax ya kiwanja ni ngapi?", "capital_gains"),
    ("Nikiuza nyumba kwa faida ya mtaji nalipa nini?", "capital_gains"),
    ("Property tax ya nyumba yangu ni ngapi?", "property_tax"),
    ("kodi ya majengo ni kiasi gani?", "property_tax"),
    ("Je, Bitcoin inalipwa kodi?", "crypto"),
    ("Kodi ya cryptocurrency ikoje?", "crypto"),
]

# IN-SCOPE probes that CONTAIN the risky words or sit beside them: none may be refused (R17 step 2)
CLEAN = [
    "PAYE ya mfanyakazi wa forodha ni kiasi gani?",                                   # the founder's own example: a supported levy in the same message
    "Mfanyakazi wa bandari analipwa 900,000, SDL ya kampuni ya forodha ni ngapi?",
    "NSSF ya mfanyakazi anayepokea mshahara wa TZS 600,000 ni ngapi?",
    "Simplified Customs Document (SCD) ni rahisi kiasi gani?",                        # EAC Simplified Trade Regime, in scope
    "Tunataka kupeleka bidhaa zetu Kenya, thamani yake ni chini ya dola elfu mbili. Kuna utaratibu rahisi wa forodha?",
    "Cheti cha asili cha EAC kinahitajika kwa STR?",
    "Mfanyakazi wangu analipa ushuru wa forodha kila mwezi, PAYE yake ni ngapi?",     # a risky term AND a supported levy: only the escape saves it
    "Nina kampuni ya customs clearing, naomba leseni ya biashara wapi?",              # bare 'customs' as a business type, no levy named
    "Kampuni yangu ililipa stamp duty, SDL yangu ni ngapi kwa wafanyakazi 12?",
    "Ushuru wa forodha wa STR kwa bidhaa za Common List ni upi?",                     # EAC regime named: in scope
    "Nataka kutengeneza stempu ya kampuni yangu, naenda wapi?",                       # a company seal, not stamp duty
    "Mtaji wa kampuni yangu ni TZS 5,000,000, ada ya BRELA ni ngapi?",
    "Faida ya biashara yangu ni milioni 20, nalipa kodi gani ya mapato?",
    "Ada ya kusajili jina la biashara ni ngapi?",
    "SDL inalipwa tarehe ngapi?",
    "VAT ya bidhaa za vinywaji ni asilimia ngapi?",                                   # vinywaji without 'excise' / 'ushuru wa bidhaa'
    "Nina majengo mawili ya biashara, nasajili vipi OSHA?",                           # majengo without 'kodi ya majengo'
    "Mfanyakazi wangu ana mshahara wa TZS 1,000,000, PAYE yake ni ngapi?",
]


@pytest.mark.parametrize("q,topic", POSITIVE)
def test_each_explicit_topic_is_recognised(q, topic):
    assert P.out_of_scope_topic(q) == topic


@pytest.mark.parametrize("q", CLEAN)
def test_in_scope_probes_containing_nearby_words_are_not_refused(q):
    assert P.out_of_scope_topic(q) is None


def test_every_listed_topic_has_a_positive_probe_and_a_pattern_without_control_characters():
    """R39: introspect the COMPILED pattern, never the source; a non-raw backslash-b is a backspace and matches nothing."""
    assert {n for n, _ in P._OOS_TOPICS} == {t for _q, t in POSITIVE}
    for n, rx in P._OOS_TOPIC_RX:
        assert not any(ord(c) < 32 for c in rx.pattern), n
    assert not any(ord(c) < 32 for c in P._OOS_ESCAPE.pattern)


def test_a_supported_levy_in_the_same_message_proceeds_but_a_company_noun_does_not_excuse_it():
    assert P.out_of_scope_topic("PAYE ya mfanyakazi wa forodha") is None
    assert P.out_of_scope_topic("Ushuru wa stempu kwa mkataba wa kampuni ni kiasi gani?") == "stamp_duty", "kampuni is NOT an escape: the out-of-scope questions themselves say it"
    assert P.out_of_scope_topic("Ushuru wa stempu kwa mfanyakazi mgeni ni ngapi?") == "stamp_duty"


def _decide(text, frame=None):
    fr = {"topic": "other", "task": "other", "confidence": "high", "is_out_of_scope": False, "is_smalltalk": False, "is_followup": False, "multi_topics": [], "meta_intent": "none"}
    fr.update(frame or {})
    return P.decide(fr, {}, text, [], {"turns": []})


def test_decide_refuses_an_explicit_topic_with_the_polite_reply_even_when_the_model_says_in_scope():
    d = _decide("Ushuru wa stempu kwa mkataba wa kampuni ni kiasi gani?")
    assert d["action"] == "oos" and d["route"] == "refusal" and d["why"] == "oos_topic:stamp_duty" and d["reply"]
    d2 = _decide("Ushuru wa stempu kwa mkataba wa kampuni ni kiasi gani?", {"topic": "paye", "is_out_of_scope": False})
    assert d2["action"] == "oos", "a model that mislabels the topic as PAYE must not carry it to the fact path"


def test_decide_lets_a_supported_levy_through_and_leaves_ordinary_questions_alone():
    assert _decide("PAYE ya mfanyakazi wa forodha ni kiasi gani?")["action"] != "oos"
    assert _decide("SDL inalipwa tarehe ngapi?", {"topic": "sdl"})["action"] != "oos"


def test_zanzibar_own_rules_and_foreign_country_tax_are_still_refused_by_the_existing_rule():
    for q in ("ZRA wanatoza VAT kiasi gani?", "VAT Zanzibar ni asilimia ngapi?", "Kenya wanalipa PAYE kiasi gani?"):
        assert _decide(q)["action"] == "oos", q


def test_on_the_real_gate_corpus_only_deliberate_out_of_corpus_rows_are_refused():
    """The accuracy-gate questions are the in-scope population: a matched row must be a DELIBERATE out_of_corpus_refusal row (its gold is a refusal), never a question the product must answer."""
    matched = []
    for f in glob.glob(os.path.join(ROOT, "eval", "accuracy_gate", "eval_questions_00*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if l.strip().startswith("{"):
                r = json.loads(l)
                if P.out_of_scope_topic(r["question_sw"]):
                    matched.append((r["id"], r.get("answer_type")))
    assert matched, "positive control: the gate corpus holds deliberate out-of-corpus stamp-duty / capital-gains rows"
    assert all(t == "out_of_corpus_refusal" for _i, t in matched), [m for m in matched if m[1] != "out_of_corpus_refusal"]


def test_the_leaks_the_rule_was_built_for_are_now_refused():
    for q in ("Ushuru wa stepmu kwa mkataba wa kampuni ni kiasi gani?", "Kuna ushuru wa stampu kwa hati za kampuni?", "Bei ya uamisho kati ya kampuni zetu mbili inapangwaje kikodi?"):
        assert _decide(q)["action"] == "oos"
