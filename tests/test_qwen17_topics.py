# -*- coding: utf-8 -*-
"""U01 (founder, 2026-12-05): the v2 topic list is DERIVED from the 224 served facts + the engines. Every fact key maps to exactly one topic, every required topic has facts (or an engine), and the map covers
the real index. Planted (scratch/plants_qwen17_topics.py)."""
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))
import precompute_rag_embeddings as P  # noqa: E402
from qwen17 import topics as T  # noqa: E402
from chike.core_v2 import frame as F  # noqa: E402

_TEXTS, _KEYS, _ = P.build_fact_texts()


def test_every_one_of_the_224_keys_maps_to_a_v2_topic():
    assert len(_KEYS) == 382    # 2026-12-21: 373 -> 382 (v20 package, R48)
    bad = [k for k in _KEYS if T.topic_of(k) not in F.TOPICS_V2]
    assert bad == [], bad


def test_every_required_topic_has_facts_or_an_engine():
    counts = {t: sum(1 for k in _KEYS if T.topic_of(k) == t) for t in F.TOPICS_V2}
    for t in T.REQUIRED:
        assert counts[t] > 0 or t in T.ENGINE_TOPICS, t
    assert counts["tax_administration"] >= 5 and counts["withholding_tax"] >= 5 and counts["business_licence_levies"] >= 5 and counts["non_citizen_rules"] >= 30


def test_required_topics_match_the_founders_list():
    for need in ("tax_administration", "income_tax", "withholding_tax", "business_licence_levies", "non_citizen_rules", "sdl", "paye", "nssf", "wcf", "vat", "efd", "minimum_wage", "employment_terms"):
        assert need in T.REQUIRED and need in F.TOPICS_V2


def test_known_keys_map_where_the_founder_expects():
    expect = {"tin_apply_deadline": "tax_administration", "record_keeping_period": "tax_administration", "late_return_penalty": "tax_administration", "rent_wht_rate": "withholding_tax",
              "dividend_withholding_rate": "withholding_tax", "professional_service_fee_wht": "withholding_tax", "minimum_turnover_tax": "income_tax", "presumptive_tax_bands": "income_tax",
              "corporate_tax_rate": "income_tax", "council_service_levy_is_a_cap_not_a_rate": "business_licence_levies", "market_dues_no_national_amount": "business_licence_levies",
              "gn487a_nature": "non_citizen_rules", "permit_class_c_categories": "non_citizen_rules", "sdl_rate": "sdl", "wcf_contribution_base": "wcf", "domestic_worker_minimum_wage": "minimum_wage",
              "efd_not_every_business": "efd", "annual_leave_days": "employment_terms", "form_number_payment_credit_slip": "sdl", "small_headcount_still_register": "osha"}
    for k, v in expect.items():
        assert T.topic_of(k) == v, (k, T.topic_of(k))


def test_PLANT_an_unknown_key_is_unmapped_not_silently_assigned():
    assert T.topic_of("zzz_totally_unknown_key") is None and T.topic_of("") is None and T.topic_of(None) is None
