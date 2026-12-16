# -*- coding: utf-8 -*-
"""U01 TOPIC LIST, DERIVED (founder, 2026-12-05) from the 224 served index rows (keys from `precompute_rag_embeddings.build_fact_texts`) and the deterministic engines, not from a hand list.
Each fact key maps to exactly ONE topic by the ordered rules below; `tests/test_qwen17_topics.py` fails if any of the 224 keys is unmapped or if a required topic has no fact. A topic with no facts is allowed only
when an ENGINE owns it (ENGINE_TOPICS)."""
import re

# (topic, regex on the lower-cased key), FIRST MATCH WINS. Order matters: specific before general.
RULES = [
    ("osha", r"^small_headcount_still_register|^course_fee"),
    ("sdl", r"^form_number_payment_credit_slip"),
    ("non_citizen_rules", r"^gn487a|^permit_class|penalty_imprisonment_non_citizen|penalty_fine_tanzanian_citizen|penalty_imprisonment_tanzanian_citizen"),
    ("minimum_wage", r"^gn605a|domestic_worker_minimum_wage"),
    ("sdl", r"^sdl"),
    ("paye", r"^paye|^p45|^zanzibar_individual_income_tax"),
    ("wcf", r"^wcf|^workers_compensation"),
    ("osha", r"^osha|^osiha|risk_assessment|electrical_test"),
    ("efd", r"^efd"),
    ("nssf", r"^nssf|unpaid_contribution|minimum_monthly_contributions|minimum_contribution_months|maternity_cash|duration_of_maternity_cash|employer_notification_deadline_before_retirement|fund_payment_deadline|pensionable_age|^fine_limit|^imprisonment_term_limit"),
    ("withholding_tax", r"^wht_|royalties_wht|^rent_wht|dividend_withholding|professional_service_fee_wht"),
    ("vat", r"^vat|medical_services_vat|medicines_vat|input_vat|form_number_payment_credit_slip"),
    ("income_tax", r"corporate_tax_rate|loss_carryforward|provisional_tax|minimum_turnover_tax|^presumptive|individual_income_tax_return|corporate_income_tax_return|^dse_|severance_pay_income_tax"),
    ("tax_administration", r"^tin_apply|late_return_penalty|record_keeping|commissioner_objection|^trab_|^objection_|small_headcount_still_register"),
    ("business_licence_levies", r"business_licence|council_service_levy|council_hotel_levy|market_dues"),
    ("trademarks_ip", r"trademark|patent|cosota"),
    ("employment_terms", r"employment_particulars|termination_notice|^severance_pay$|annual_leave|overtime|working_hours|maternity_leave|paternity_leave|unfair_termination|^elra_"),
    ("company_registration", r"^brela|^company_|annual_return|minimum_directors|minimum_shareholders|business_name|name_similarity|certified_copy|late_filing_penalty|registration_certificate|beneficial_owner|act_section_12|compliance_license|business_structures|partnership|share_transfer|striking_off|course_fee"),
    # 2026-12-16: the 119 founder-approved v19 rows (appended after the 254); these rules come AFTER every existing rule, so no existing key can change topic.
    ("tax_administration", r"^tra_|^tax_"),
    ("business_licence_levies", r"^council_pay_levies"),
    ("employment_terms", r"^fixed_term_contract|^termination_|^certificate_of_service|^retrenchment_|^cma_"),
    ("income_tax", r"^deduction_|^depreciation_|^loss_relief|^retirement_contribution_deduction|^exempt_"),
    ("company_registration", r"^industrial_licence"),
    ("other", r"^stamp_duty|^tmda|^brave_search|^_unresolved"),
]
ENGINE_TOPICS = {"sdl", "paye", "nssf", "wcf", "income_tax", "withholding_tax", "minimum_wage"}      # chike/rules_engine: sdl, paye, nssf, wcf, presumptive/corporate_tax, rent_wht, minimum_wage / wage_schedule
REQUIRED = ["tax_administration", "income_tax", "withholding_tax", "business_licence_levies", "non_citizen_rules", "sdl", "paye", "nssf", "wcf", "vat", "efd", "minimum_wage", "employment_terms", "company_registration"]
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from chike.core_v2.frame import TOPICS_V2          # the ONE copy lives in production code (behind the frame-v2 flag)
SUBTOPICS = {"income_tax": ["individual", "corporate", "presumptive", "amt", "provisional", "loss_carryforward"], "withholding_tax": ["rent", "services", "dividends", "royalties", "directors_fees", "construction"],
             "tax_administration": ["tin", "returns", "penalties", "records", "objections_appeals"], "business_licence_levies": ["licence", "council_service_levy", "market_dues"]}
_COMPILED = [(t, re.compile(p, re.I)) for t, p in RULES]


def topic_of(key):
    k = (key or "").strip()
    for t, rx in _COMPILED:
        if rx.search(k):
            return t
    return None
