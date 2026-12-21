#!/usr/bin/env python3
"""
FACTS <-> RAG INDEX SYNC CHECK.
Usage: python scripts/check_facts_index_sync.py
Exit code: 0 = every locked fact is verifiably reachable, 1 = unpinned drift found

WHY THIS EXISTS (2026-08-17). Three matchers were tried in one afternoon to answer
"is locked_facts.json a projection of the RAG index":

  v1  key-slug PREFIX match             -> "57 of 247 missing" (23%)   WRONG
  v2  key-slug EXACT + figure-in-blob   -> "28 of 247 missing" (11%)   WRONG, quoted
      to the founder as a correction before being checked
  v3  embedding cosine, then EVERY ROW READ BY HAND -> 13 genuinely missing (5%)

v1 and v2 both flagged `efd_threshold_tzs_11m` and `sdl_threshold` as absent when both
are in the index, in Swahili, under a different key. v2's failure mode was specific:
its "value figure appears in the index" fallback used a 3-character regex, so a value
written as words ("10 employees", "TZS 11 million") produced no marks and fell straight
into the unreachable bucket. v1 and v2 were BOTH published before being checked against
each other; v2 corrected v1's number and was never itself subjected to the check it was
built to perform. That is the failure mode this script exists to close.

THE EMBEDDING SCORE CANNOT BE THE CUT POINT EITHER — measured, not assumed. In the v3
adjudication (scratch/factpath_sync_gap_v2.json), the 'absent' bucket's best cosine score
reaches 0.886 and the 'present_elsewhere' bucket's lowest is 0.851: the two distributions
OVERLAP. A threshold that excludes every false positive also excludes true positives.
This is the same shape as the similarity-floor finding for the retrieval gate itself
(PROGRESS.md, "THE FLOOR CANNOT BE AN ABSOLUTE SCORE") — the two findings are the same
fact about this embedding space, discovered independently twice in one day.

SO THIS CHECK DOES NOT SCORE. It resolves each locked fact one of four ways:
  1. EXACT key match against an index row's key prefix       -> automatic pass
  2. SIBLING key match (index carries a versioned variant,
     e.g. sdl_rate -> sdl_rate_2025)                          -> automatic pass
  3. GROUPED: the key is a member of a FACT_GROUPS consolidation (2026-08-25), so it has
     no row of its own by design. Verified BY CONTENT, every run: the group's passage must
     be in the index AND must still contain this key's own figure. Not a row-number pin --
     R18's first incident was exactly that, verdicts pinned to row numbers that decayed
     silently when the index moved underneath them.
  4. a PINNED, human-verified verdict below, re-checked EVERY RUN against the CURRENT
     index content (not trusted blindly forever) — present_elsewhere / absent /
     fragment / pending_r15

Anything that resolves NONE of these three ways is DRIFT: a new locked fact, or an
edit to an existing one, that nobody has looked at against the index. The check FAILS.
This is deliberately more work than a score threshold — that is the point. A key
someone has not read cannot be marked safe by a number.

Run this whenever locked_facts.json OR kaggle/rag_facts_text.json changes. Wire it in
next to check_locked_facts.py per CLAUDE.md's "before writing any pair to disk" skill.
"""
import argparse
import json
import os
import sys

_HERE = os.path.dirname(__file__)
_REPO = os.path.normpath(os.path.join(_HERE, ".."))

FACTS_PATH = os.path.join(_REPO, "scripts", "locked_facts.json")
INDEX_PATH = os.path.join(_REPO, "kaggle", "rag_facts_text.json")

# --- PINNED VERDICTS, adjudicated by hand starting 2026-08-17 (scratch/factpath_sync_gap_v3.py) ---
# present_elsewhere: (needle) — a substring of the row's CURRENT text, searched across the
#   WHOLE index, not pinned to a row number. absent / fragment / pending_r15: (None) —
#   genuinely not there, by different reasons.
#
# REDESIGNED 2026-09-03, KEYED ON CONTENT INSTEAD OF ROW NUMBER (R18/CLAUDE.md).
# The original scheme was (verdict, row, needle): both the row number AND the needle had
# to match, so ANY regen that inserted or deleted a per-key row before a pinned row shifted
# every row after it and broke the pin — even though the fact's own text hadn't moved
# semantically, just numerically. This happened THREE times in this file's history (2026-08-17:
# 23 of 26 pins stale in one regen; 2026-08-26: pins relocated again for the consolidation
# cycle; 2026-09-03: 25 of the file's pins stale again after the fc9b0c8 -> b002b96 regen) —
# three occurrences makes it structural, not a one-off, and a scheme that requires a hand
# re-adjudication pass on every regen has a maintenance cost that grows with every fact added.
#
# The fix: search the ENTIRE index for the needle and require it to match EXACTLY ONE row.
# A regen that only reorders rows (the common case) now needs no pin update at all — the
# needle still matches, just at a different index. A regen that genuinely removes the fact's
# text (the rare, real-defect case) still fails loudly: zero matches. And a needle that
# becomes ambiguous — now matching two rows because a neighbour started using the same
# phrase — ALSO fails loudly, which the old (row, needle) scheme could not detect at all: it
# only ever checked `needle in index[row]`, so a second matching row elsewhere was invisible.
# Per R26, a control that can't fail is worse than none: _match_needle is exercised directly
# by tests/test_facts_index_sync.py with a needle planted to match nothing, a needle planted
# to match twice, and a clean needle that must pass — all three asserted, not eyeballed.
#
# This redesign is also why 7 of this file's pins are pinned "absent" rather than
# "present_elsewhere" even though their old (now-deleted) pins pointed at a row that still,
# coincidentally, contained matching text: osiha_act_citation, health_and_safety_act_citation,
# legal_citation_sdl, business_licensing_act_citation, order_made_under_section,
# business_licensing_act_chapter, tanzania_citizenship_act_reference. All seven are
# noise-dropped by is_noise_key()'s shape patterns and have had no standalone row of their
# own for some time — the row-number scheme could not distinguish "this fact's row moved"
# from "this fact's row is gone and something else now occupies that row number", and a
# needle-uniqueness search over the WHOLE index is exactly the check that surfaces the
# difference immediately: search for their old citation text across all 183 rows and it is
# nowhere, not just missing from one row.
PINNED = {
    # 2026-12-21 (v20 index package, R48): the 110 rewritten rows (W3b + batch 00b wording) are Swahili text with no "key:" prefix in the BUILT index, so a key-slug match fails there; each is pinned by the first words of its NEW text (unique across the build). While the package is PENDING the SERVED rows still match by slug and these pins are not consulted.
    "vat_registration_threshold": ("absent", None),    # 2026-12-21 (v20, founder): removed from the INDEX (near-duplicate of its two split rows); the locked fact stays. Was present_elsewhere "Kizingiti cha kusajili VAT ni kiasi ".
    # 2026-12-21 (v20): 12 keys removed from the served index by the founder; their locked facts stay (the content is not served).
    "brela_partnership_registration": ("absent", None),
    "gn487a_transitional_provision": ("absent", None),
    "_unresolved_items": ("absent", None),
    "brave_search_blocked_tanzania": ("absent", None),
    "BRELA_fees_hedge": ("absent", None),
    "course_fee": ("absent", None),
    "minimum_contribution_months_health_insurance": ("absent", None),
    "paye_all_bands_sequence": ("retrieval_only", "paye_bands_monthly_2025_26"),     # 2026-12-21 (v20.1 landing): a retrieval-only index entry with the exact v19 vector, serving its successor's text
    "beneficial_owner_information_penalty_maximum": ("absent", None),
    "trademark_renewal_period": ("absent", None),
    "gn487a_salon_exception": ("retrieval_only", "gn487a_prohibited_activity_4"),     # 2026-12-21 (v20.1 landing): a retrieval-only index entry with the exact v19 vector, serving its successor's text
    "council_service_levy_non_corporate_conflict": ("absent", None),
    # 2026-12-18 (v19 landing): the held regen shipped. Every former pending_r15 pin whose fact has a served row is now a present_elsewhere pin whose needle is the first words of THAT row (derived from build_fact_texts() and checked unique by the same _match_needle that re-checks it every run); the 11 BRELA fee-group members left the pending list because the group passage is in the index now.
    # 2026-12-18: five facts whose served row was rewritten Swahili-first by the package (read against the row text, not just the key) and so no longer match by key prefix:
    "gn487a_nature": ("present_elsewhere", "GN 487A inasema nini hasa, inazuia nini"),
    "royalties_wht_rate": ("present_elsewhere", "Zuio la kodi la mirabaha ni asilimia nga"),
    "GN605A_rate_range": ("present_elsewhere", "Kima cha chini kabisa cha mshahara ni ki"),
    "minimum_monthly_contributions_maternity_benefit": ("present_elsewhere", "NSSF mafao ya uzazi: nahitaji kuchangia"),
    "compliance_license_processing_time_old": ("absent", None),  # 2026-12-08 item 7: an unsourced BRELA bare string, dropped from the build; the served row (123 before) is gone with the regen
    # 2026-12-16 (v19 index package, R48): the 119 founder-approved rows of batches 1-6 are in the BUILT 373-row index (appended) and not yet in the SERVED one. Remove these entries when the CPU regen lands (test_pending_r15_keys_are_still_pending then confirms).
    "tra_pay_taxes_channel": ("present_elsewhere", "Unalipa kodi za TRA (PAYE, SDL, VAT, kod"),
    "tra_portal_login": ("present_elsewhere", "Jina la mtumiaji kwenye Taxpayer Portal"),
    "tra_file_return_where": ("present_elsewhere", "Unawasilisha ritani ya kodi mtandaoni ku"),
    "tra_return_due_dates": ("present_elsewhere", "Ritani za SDL, PAYE na kodi ya zuio zina"),
    "tra_payment_receipt": ("present_elsewhere", "Ukishalipa kodi kupitia Taxpayer Portal"),
    "tra_pay_instalments_extension": ("present_elsewhere", "Ukishindwa kulipa kodi kwa wakati, unawe"),
    "tra_tin_online_individual": ("present_elsewhere", "Ili kupata TIN kwa biashara ya mtu binaf"),
    "tra_company_return_filer": ("present_elsewhere", "Kampuni ikishakamilisha usajili BRELA, n"),
    "tra_paye_sdl_monthly_return": ("present_elsewhere", "Mwajiri anawasilisha ritani ya kila mwez"),
    "tra_withholding_certificate": ("present_elsewhere", "Hati ya kodi ya zuio inapatikana kwenye"),
    "tra_vat_registration_online": ("present_elsewhere", "Maombi ya kusajili VAT yanafanywa kupiti"),
    "nssf_pay_contributions_channel": ("present_elsewhere", "Mwajiri analipa michango ya NSSF ya kila"),
    "wcf_pay_contributions_channel": ("present_elsewhere", "Mwajiri analipa michango ya WCF kwa njia"),
    "wcf_register_where": ("present_elsewhere", "Mwajiri anajisajili WCF kwa njia ya mtan"),
    "wcf_particulars_after_february": ("present_elsewhere", "Mwajiri anayeanza biashara baada ya mwez"),
    "wcf_annual_return_of_earnings": ("present_elsewhere", "Kila mwaka mwajiri anawasilisha kwa Mkur"),
    "wcf_report_accident_channel": ("present_elsewhere", "Taarifa ya ajali, ugonjwa au kifo kilich"),
    "brela_pay_channel": ("present_elsewhere", "BRELA inapokea malipo ya huduma za mtand"),
    "brela_online_account": ("present_elsewhere", "Ili kutumia huduma za BRELA mtandaoni un"),
    "council_pay_levies_channel": ("present_elsewhere", "Halmashauri inaruhusiwa kisheria kutumia"),
    "tax_late_payment_interest": ("present_elsewhere", "Ukishindwa kulipa kodi ifikapo tarehe ya"),
    "tax_late_filing_penalty": ("present_elsewhere", "Ukichelewa kuwasilisha ritani au kulipa"),
    "tax_currency_point_value": ("present_elsewhere", "Adhabu na faini nyingi za kodi hupimwa k"),
    "tax_no_records_penalty": ("present_elsewhere", "Ukishindwa kutunza kumbukumbu na nyaraka"),
    "tax_false_statement_penalty": ("present_elsewhere", "Ukitoa taarifa ya uongo au ya kupotosha"),
    "tax_aiding_penalty": ("present_elsewhere", "Mtu anayemsaidia, kumshawishi au kumshau"),
    "tax_provisional_underestimate_interest": ("present_elsewhere", "Ukilipa kodi ya mapato kwa awamu (instal"),
    "tax_interest_penalty_remission": ("present_elsewhere", "Kamishna Mkuu wa TRA akiridhika kuwa kun"),
    "tax_interest_penalty_assessment_notice": ("present_elsewhere", "TRA ikikutoza riba au adhabu, inakupa ta"),
    "tax_late_payment_offence": ("present_elsewhere", "Kuchelewa kulipa kodi ifikapo tarehe ya"),
    "tax_refund_timing_interest": ("present_elsewhere", "Ukilipa kodi kupita kiasi, unaomba marej"),
    "wht_agent_failure_to_withhold": ("present_elsewhere", "Wakala wa kodi ya zuio akishindwa kuzuia"),
    "wht_agent_late_interest_not_recoverable": ("present_elsewhere", "Wakala wa kodi ya zuio akichelewa kulipa"),
    "wcf_late_contribution_interest": ("present_elsewhere", "Mwajiri asiyelipa michango ya WCF ndani"),
    "wcf_assessment_non_payment_offence": ("present_elsewhere", "Mwajiri asiyelipa tathmini ya michango y"),
    "tax_interest_current_percentage": ("present_elsewhere", "Sheria ya Usimamizi wa Kodi inasema riba"),
    "tax_penalties_apply_to_which_taxes": ("present_elsewhere", "Riba, adhabu na makosa ya Sheria ya Usim"),
    "sdl_late_payment_consequence": ("present_elsewhere", "Ukichelewa kulipa SDL au kuwasilisha rit"),
    "vat_late_payment_consequence": ("present_elsewhere", "Ukichelewa kuwasilisha ritani ya VAT au"),
    "vat_return_due_and_payment": ("present_elsewhere", "Mtu aliyesajiliwa VAT anawasilisha ritan"),
    "vat_amend_return": ("present_elsewhere", "Ukikosea ritani ya VAT, unaomba kwa Kami"),
    "vat_decisions_you_may_ask_about": ("present_elsewhere", "Chini ya Sheria ya VAT, maamuzi haya ni"),
    "unfair_termination_employer_must_prove": ("present_elsewhere", "Mwajiri akikuachisha kazi, ni yeye anaye"),
    "unfair_termination_six_month_rule": ("present_elsewhere", "Ulinzi wa Sheria ya Ajira na Mahusiano K"),
    "unfair_termination_reasons_not_fair": ("present_elsewhere", "Si sababu ya haki kumwachisha mfanyakazi"),
    "unfair_termination_remedies_compensation": ("present_elsewhere", "Msuluhishi au Mahakama ya Kazi ikiona ku"),
    "unfair_termination_refuses_reinstate": ("present_elsewhere", "Mwajiri akiamriwa akurudishe kazini au a"),
    "fixed_term_contract_breach_compensation": ("present_elsewhere", "Mwajiri akikiuka kwa kiasi kikubwa masha"),
    "termination_payments_due_on_exit": ("present_elsewhere", "Ajira inapoisha, mwajiri anapaswa kukuli"),
    "termination_transport_to_recruitment_place": ("present_elsewhere", "Ajira ikiisha mahali tofauti na ulipoaji"),
    "certificate_of_service_right": ("present_elsewhere", "Ajira inapoisha, mwajiri anapaswa kukupa"),
    "retrenchment_employer_steps": ("present_elsewhere", "Mwajiri anayepunguza wafanyakazi kwa sab"),
    "retrenchment_no_agreement_route": ("present_elsewhere", "Mashauriano ya kupunguza wafanyakazi yas"),
    "retrenchment_severance_still_due": ("present_elsewhere", "Ukipunguzwa kazi kwa mahitaji ya mwajiri"),
    "cma_what_it_is_and_does": ("present_elsewhere", "Tume ya Usuluhishi na Uamuzi (CMA) ni ch"),
    "cma_referral_form_and_service": ("present_elsewhere", "Mgogoro unapelekwa CMA kwa fomu iliyowek"),
    "cma_mediation_time_limit": ("present_elsewhere", "Msuluhishi anapaswa kumaliza kusuluhisha"),
    "cma_after_failed_mediation": ("present_elsewhere", "Msuluhishi akishindwa kusuluhisha ndani"),
    "cma_non_attendance_consequences": ("present_elsewhere", "Kwa malalamiko, mlalamikaji asipohudhuri"),
    "cma_representation": ("present_elsewhere", "Katika usuluhishi na uamuzi wa CMA, unaw"),
    "cma_arbitration_award_and_effect": ("present_elsewhere", "Msuluhishi wa kisheria (arbitrator) anap"),
    "cma_ex_parte_and_revision_time_limits": ("present_elsewhere", "Kesi ikisikilizwa upande mmoja au kufutw"),
    "wcf_temporary_disablement_pay": ("present_elsewhere", "Mfanyakazi aliyeumia kazini na kushindwa"),
    "wcf_temporary_disablement_duration": ("present_elsewhere", "Malipo ya ulemavu wa muda hayalipwi ikiw"),
    "wcf_employer_pays_first_month": ("present_elsewhere", "Mwajiri wako ndiye analipa fidia ya ulem"),
    "wcf_permanent_disablement_pension": ("present_elsewhere", "Ulemavu wa kudumu kwa asilimia 100 hulip"),
    "wcf_constant_attendant_care_grant": ("present_elsewhere", "Ulemavu uliotokana na kazi ukimfanya mfa"),
    "wcf_death_benefit_spouse": ("present_elsewhere", "Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke a"),
    "wcf_death_benefit_children": ("present_elsewhere", "Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mtoto"),
    "wcf_death_benefit_other_dependants": ("present_elsewhere", "Mfanyakazi aliyekufa kwa jeraha la ajali"),
    "wcf_who_is_a_dependant": ("present_elsewhere", "Mtegemezi wa mfanyakazi aliyekufa kazini"),
    "wcf_funeral_grant": ("present_elsewhere", "Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko"),
    "wcf_medical_aid_two_years": ("present_elsewhere", "WCF hulipa gharama zinazofaa za matibabu"),
    "wcf_serious_misconduct_exception": ("present_elsewhere", "Ajali ikisababishwa na utovu mkubwa wa n"),
    "wcf_earnings_basis": ("present_elsewhere", "Mshahara unaotumika kukokotoa fidia ya W"),
    "nssf_benefit_types": ("present_elsewhere", "NSSF hulipa mafao haya: pensheni ya uzee"),
    "nssf_retirement_special_lump_sum": ("present_elsewhere", "Mwanachama aliyefikia umri wa kustaafu ("),
    "nssf_pension_formula_since_2022": ("present_elsewhere", "Kwa mujibu wa NSSF, kwa wanaostaafu kuan"),
    "nssf_invalidity_pension": ("present_elsewhere", "Pensheni ya ulemavu ya NSSF hulipwa kwa"),
    "nssf_survivors_pension": ("present_elsewhere", "Mwanachama wa NSSF akifa, warithi wake h"),
    "nssf_survivors_pension_duration": ("present_elsewhere", "Pensheni ya mjane au mgane hulipwa maish"),
    "nssf_funeral_grant": ("present_elsewhere", "NSSF hulipa msaada wa mazishi kwa mwanaf"),
    "nssf_maternity_claim_and_instalments": ("present_elsewhere", "Fao la uzazi la NSSF la fedha hulipwa kw"),
    "nssf_unemployment_benefit": ("present_elsewhere", "Fao la kukosa ajira la NSSF hulipwa kwa"),
    "deduction_wholly_and_exclusively": ("present_elsewhere", "Unakata kwenye mapato ya biashara gharam"),
    "deduction_not_allowed_list": ("present_elsewhere", "Gharama hizi hazikatwi hata zikilipwa na"),
    "deduction_fiscal_receipt_required": ("present_elsewhere", "Gharama ya bidhaa au huduma unayotaka ku"),
    "deduction_interest_when_allowed": ("present_elsewhere", "Riba ya mkopo inakatwa kama gharama ya b"),
    "deduction_repairs_vs_improvements": ("present_elsewhere", "Gharama za kukarabati au kutunza mali ya"),
    "deduction_trading_stock": ("present_elsewhere", "Kwa bidhaa za kuuza (trading stock), mak"),
    "depreciation_classes_rates": ("present_elsewhere", "Mali ya biashara huwekwa kwenye makundi"),
    "depreciation_buildings_intangibles": ("present_elsewhere", "Majengo ya kudumu ya kilimo, ufugaji au"),
    "depreciation_efd_and_exploration_100_percent": ("present_elsewhere", "Mashine ya risiti ya kielektroniki (EFD)"),
    "depreciation_initial_allowance_50_percent": ("present_elsewhere", "Mashine inayotumika kiwandani, kwenye uf"),
    "depreciation_road_vehicle_cap": ("present_elsewhere", "Gharama ya kununua gari la barabarani li"),
    "deduction_charitable_gifts_limit": ("present_elsewhere", "Michango uliyotoa kwa taasisi ya hisani"),
    "loss_relief_floor_exceptions": ("present_elsewhere", "Sharti kwamba hasara zilizobebwa zisipun"),
    "retirement_contribution_deduction_individual": ("present_elsewhere", "Mtu binafsi anaweza kupunguza mapato yak"),
    "exempt_scholarship_gift_maintenance": ("present_elsewhere", "Kodi ya mapato haitozwi kwenye: ufadhili"),
    "exempt_primary_cooperative": ("present_elsewhere", "Mapato ya chama cha msingi cha ushirika"),
    "exempt_government_bond_interest": ("present_elsewhere", "Riba inayopatikana kutokana na hati fung"),
    "paye_benefits_not_taxed": ("present_elsewhere", "Kwenye mapato ya ajira hayahesabiwi: cha"),
    "paye_government_employee_allowances": ("present_elsewhere", "Posho ya nyumba, usafiri, uwajibikaji, k"),
    "paye_car_benefit_value": ("present_elsewhere", "Mwajiri akikupa gari la kutumia, thamani"),
    "paye_housing_benefit_value": ("present_elsewhere", "Mwajiri akikupa nyumba ya kukaa, faida i"),
    "paye_employer_loan_benefit": ("present_elsewhere", "Mkopo wa mwajiri kwa mfanyakazi hauna fa"),
    "company_registration_who_needs_what": ("present_elsewhere", "Kusajili kampuni BRELA, mwombaji anahita"),
    "company_registration_online_steps": ("present_elsewhere", "Kusajili kampuni BRELA mtandaoni: tembel"),
    "company_minimum_directors_and_members": ("present_elsewhere", "Kampuni inapaswa kuwa na wakurugenzi was"),
    "company_registration_statement_contents": ("present_elsewhere", "Pamoja na katiba ya kampuni (memorandum"),
    "company_private_company_meaning": ("present_elsewhere", "Kampuni binafsi (private company) ni kam"),
    "business_name_who_can_register": ("present_elsewhere", "Mtu mmoja au kikundi cha watu wasiozidi"),
    "business_name_registration_steps": ("present_elsewhere", "Kusajili jina la biashara BRELA mtandaon"),
    "trademark_registration_criteria_documents": ("present_elsewhere", "Alama ya biashara au huduma (nembo) inas"),
    "trademark_registration_steps": ("present_elsewhere", "Kusajili alama ya biashara au huduma BRE"),
    "trademark_foreigners_and_companies": ("present_elsewhere", "Mgeni hawezi kutuma maombi ya alama ya b"),
    "trademark_stages_after_filing": ("present_elsewhere", "Baada ya kutuma ombi la alama ya biashar"),
    "industrial_licence_small_or_large": ("present_elsewhere", "BRELA inaainisha viwanda kuwa vidogo (uw"),
    "industrial_licence_steps_documents": ("present_elsewhere", "Kupata leseni ya kiwanda BRELA mtandaoni"),
    # 2026-12-12 (founder-approved business-licence batch, Mainland only; R48 held package): 15 new rows exist in the BUILT index (after every existing row) and not yet in the SERVED one. Remove these entries when the regen lands.
    "vat_exempt_education_materials_other": ("present_elsewhere", "Hazina VAT: vitabu vya picha na vya kuch"),
    "business_licence_who_needs": ("present_elsewhere", "Kila anayefanya biashara Tanzania anahit"),
    "business_licence_one_per_place": ("present_elsewhere", "Kila mahali pa biashara panahitaji lesen"),
    "business_licence_renewal_tax_clearance": ("present_elsewhere", "Unapohuisha leseni ya biashara, unaambat"),
    "business_licence_late_penalty": ("present_elsewhere", "Ukichelewa kuchukua au kuhuisha leseni k"),
    "business_licence_penalty_trading_without": ("present_elsewhere", "Kufanya biashara bila leseni halali ni k"),
    "business_licence_penalty_within_21_days": ("present_elsewhere", "Mahakamani, ukithibitisha kuwa kosa lili"),
    "business_licence_group_a_brela_vs_council": ("present_elsewhere", "Leseni za biashara za kitaifa na kimatai"),
    "business_licence_fee_paid_where": ("present_elsewhere", "Ada ya leseni ya biashara ya halmashauri"),
    "business_licence_display_inspection": ("present_elsewhere", "Weka leseni ya biashara mahali panapoone"),
    "business_licence_eligibility_age_other_permits": ("present_elsewhere", "Mamlaka ya leseni haitoi leseni ya biash"),
    "council_service_levy_rate_current": ("present_elsewhere", "Ushuru wa huduma wa halmashauri (Tanzani"),
    "council_service_levy_in_lieu_of_produce_cess": ("present_elsewhere", "Kampuni inayolipa ushuru wa huduma haito"),
    "council_hotel_levy_rate_current": ("present_elsewhere", "Ushuru wa hoteli (hotel levy) wa Tanzani"),
    # 2026-12-06 (R48, the HELD package 2026-12-06b): the row exists in the BUILT index (row 224) and not yet in the SERVED one. Remove this entry when the regen lands (a redundant pending_r15 entry is stale weight).
    "zanzibar_individual_income_tax_same_bands": ("present_elsewhere", "PAYE na kodi ya mapato ya mfanyakazi wa"),
    "company_name_maintenance_fee": ("present_elsewhere", "TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni"),
    "vat_exempt_unprocessed_agricultural_produce": ("present_elsewhere", "Mazao ya kilimo na mifugo yanatozwa VAT?"),
    "vat_exports_zero_rated": ("present_elsewhere", "Mauzo ya nje yanatozwa VAT kiasi gani? A"),
    "vat_education_services_exempt": ("present_elsewhere", "Ada za shule na huduma za elimu zinatozw"),
    "vat_residential_property_exempt": ("present_elsewhere", "VAT kwenye nyumba na ardhi: uuzaji wa ar"),
    "vat_insurance_exempt_kinds": ("present_elsewhere", "Bima inatozwa VAT? Zilizosamehewa VAT ni"),
    "vat_exempt_education_materials": ("present_elsewhere", "Vitabu na vifaa vya elimu vinatozwa VAT?"),
    "nssf_coverage_scope": ("present_elsewhere", "NSSF inamhusu nani? Sheria inahusu Tanza"),
    "elra_application_scope": ("present_elsewhere", "ELRA inamhusu nani? Sheria ya Ajira na M"),
    "elra_night_work": ("present_elsewhere", "Kazi ya usiku na malipo yake: usiku ni b"),
    "elra_sick_leave": ("present_elsewhere", "Likizo ya ugonjwa: mfanyakazi ana haki y"),
    "elra_other_paid_leave": ("present_elsewhere", "Likizo yenye malipo ya siku 4 kwa jumla"),
    "elra_unpaid_leave": ("present_elsewhere", "Likizo bila malipo: baada ya ombi la maa"),
    "elra_paid_leave_six_months": ("present_elsewhere", "Likizo yenye malipo naipata baada ya mud"),
    "elra_unfair_termination_six_months": ("present_elsewhere", "Nimefanya kazi chini ya miezi 6, nikiach"),
    "tin_apply_duty_scope": ("present_elsewhere", "Nani anatakiwa kuomba TIN? Mtu yeyote an"),
    # 2026-12-05 four-row regen (rows 31, 39, 45, 64): the served text is a Swahili-first rewrite, so the key-name exact/sibling match no longer holds; each is pinned to a needle unique to its row (checked against the landed index).
    "objection_extension_statutory_right": ("present_elsewhere", "NDIYO, ni haki ya kisheria, si jambo la nadra"),
    "brela_share_transfer_legal_effect": ("present_elsewhere", "ndani ya siku 28 tangu tarehe ya uhamisho"),
    "wcf_new_employer_registration": ("present_elsewhere", "Fomu WCR-1"),
    "paye_bands_monthly_2025_26": ("present_elsewhere", "KIASI KINACHOZIDI mwanzo wake"),
    # sdl_employee_threshold pin removed 2026-08-17 -- the key itself was deleted
    # (merged into sdl_threshold, duplicate-key sweep; see PROGRESS "C4 applied").
    # needle narrowed 2026-09-03, found by the redesigned uniqueness search itself: bare
    # "TZS 11,000,000" is no longer unique -- row 57 (efd_not_every_business, pinned
    # separately below) also states the same figure as context for a DIFFERENT fact. This
    # ambiguity was invisible under the old (row, needle) scheme, which only ever checked
    # whether the needle was present AT the pinned row -- exactly the failure class the
    # redesign exists to surface.
    "efd_threshold_tzs_11m": ("present_elsewhere", "Kizingiti cha kuanza kutumia mashine ya EFD"),
    "osha_registration_threshold_b004": ("present_elsewhere", "kila mwajiri lazima asajili"),
    # 2026-12-06 regen: three rows are now Swahili-first (no `key:` prefix), so the key-sibling match no longer finds them; each is adjudicated by reading the served row for its CONTENT.
    "OSHA_penalties": ("present_elsewhere", "hadi TZS 100,000 kwa kila siku"),
    "osha_licence_renewal_frequency": ("present_elsewhere", "hutolewa kila baada ya miezi 12"),

    # --- Cap.50 R.E.2023 pass, 2026-10-05 ---------------------------------------------------
    # Both keys acquired a CONCISE_BILINGUAL_FACTS entry in this cycle, so their rows no longer
    # contain the key name and the exact/sibling key match cannot see them. THIS GATE BLOCKED
    # THE SHIP UNTIL THEY WERE ADJUDICATED, which is the behaviour wanted -- a fact whose row
    # stops being findable by key is indistinguishable, to a key-based check, from a fact that
    # fell out of the index altogether.
    #
    # Needles chosen by searching the ACTUAL shipped kaggle/rag_facts_text.json and confirming
    # uniqueness across all 184 rows, not by reading the CONCISE source and assuming it landed.
    # Deliberately NOT 'shilingi milioni kumi' (unique today, but a bare magnitude of the kind
    # that stopped being unique for 'USD 25' and 'asilimia 0.5' the moment rows moved next to
    # new neighbours) and NOT 'miaka miwili' (the fine row states it too, since the statutory
    # sentence is disjunctive). Each needle carries the SUBJECT, so it cannot drift onto the
    # sibling row -- the two rows describe two limbs of one sentence and are each other's
    # nearest false match.
    "fine_limit": ("present_elsewhere", "Faini ya juu kabisa kwa kosa la NSSF"),
    "imprisonment_term_limit": ("present_elsewhere", "kifungo (jela) cha hadi miaka miwili"),

    # RE-ADJUDICATED WHOLESALE, 2026-09-03, after the fc9b0c8 -> b002b96 double regen
    # (electrical-fee merge + 2 noise drops + 2 NSSF rewrites) actually ran and deployed.
    # This is the THIRD time this file has had to do this (see the 2026-08-17 note below,
    # "23 of 26 present_elsewhere pins went stale in one regen") -- confirms the pattern is
    # structural, not a one-off: any regen that inserts/deletes ANY per-key row before a
    # pinned row shifts every row number after it, since build_fact_texts() emits rows in
    # locked_facts.json's key-insertion order, not alphabetically or by content. Re-located
    # each by searching the ACTUAL deployed kaggle/rag_facts_text.json for its CONCISE
    # source text (scripts/precompute_rag_embeddings.py's CONCISE_BILINGUAL_FACTS dict is
    # the ground truth for what each key's row actually says now), then verified the chosen
    # needle is BOTH present at that row AND unique across the full 183-row index --
    # several of the old needles ('USD 25', 'asilimia 0.5') are no longer unique now that
    # rows moved next to different neighbours.
    #
    # SEVEN of the twenty-five were not actually stale-but-relocatable -- they were
    # NOISE-DROPPED. is_noise_key()'s shape patterns (`_act_citation$`, `_act_chapter$`,
    # `_act_reference$`, `^order_made_under_section$`) already matched these seven keys;
    # they have not had a standalone row for some time, and the OLD pins were only ever
    # coincidentally "valid" because a stale row number happened to still contain matching
    # citation text left over from a much earlier index layout. Reclassified "absent"
    # rather than re-pinned present_elsewhere, since there is no row to point at going
    # forward and is_noise_key() will keep dropping them on every future regen too.
    "small_headcount_still_register": ("present_elsewhere", "OSHA husajili maeneo YOTE"),
    "OSHA_annual_inspection": ("present_elsewhere", "ukaguzi wa lazima kila mwaka"),
    "gn487a_prohibited_activity_3": ("present_elsewhere", "Prohibited activity 3"),
    "osiha_act_citation": ("absent", None),  # noise-dropped, see block comment above
    "health_and_safety_act_citation": ("absent", None),  # noise-dropped
    "legal_citation_sdl": ("absent", None),  # noise-dropped
    "business_licensing_act_citation": ("absent", None),  # noise-dropped
    "order_made_under_section": ("absent", None),  # noise-dropped
    "business_licensing_act_chapter": ("absent", None),  # noise-dropped
    "tanzania_citizenship_act_reference": ("absent", None),  # noise-dropped

    "legal_citation_tax_administration": ("absent", None),
    "legal_citation_amendment_act_sdl": ("absent", None),
    "workers_compensation_act_citation": ("absent", None),
    "exemption_category_government_departments": ("absent", None),
    "exemption_category_diplomatic_missions": ("absent", None),
    "exemption_category_un_and_agencies": ("absent", None),
    "exemption_category_international_organizations_aid": ("absent", None),
    "exemption_category_religious_institutions": ("absent", None),
    "exemption_category_charitable_organizations": ("absent", None),
    "exemption_category_educational_institutions": ("absent", None),
    "exemption_category_local_government_authorities": ("absent", None),
    "exemption_category_trainees_under_TAESA": ("absent", None),
    "exemption_category_farm_employers_agriculture": ("absent", None),
    "exemption_category_water_authorities": ("absent", None),   # 2026-11-23: SDL s.19(1)(k), absorbed by the consolidated sdl_exemption_categories row like its siblings (listed in precompute _NOISE_KEYS_REVIEWED)

    "workers_compensation_act_section": ("fragment", None),
    "workers_compensation_rules_section": ("fragment", None),
    "workers_compensation_amendment_rules_section": ("fragment", None),
    "offence_penalty_mention": ("fragment", None),

    # efd_receipt_per_transaction_no_minimum: brand-new key, closing nat_37's live
    # regression. SHIPPED 2026-09-05 (the R15 regen run for real on Kaggle, kernel
    # prospaprospa/africa-giants-rag-regen v2) -- converted from pending_r15 to
    # present_elsewhere per this file's own established practice, since this fact is
    # CONCISE-rendered (no "key:" prefix), so it will NEVER resolve via exact/sibling
    # match even now that it exists -- unlike the four-keys precedent below, where exact
    # match was enough. Confirmed present at row 58 in the shipped kaggle/rag_facts_text.json
    # directly (not assumed from the Kaggle log). Needle verified unique.
    "efd_receipt_per_transaction_no_minimum": ("present_elsewhere", "KWA KILA muamala"),

    # vat_standard_rate: SHIPPED 2026-09-05, same regen. Its new ask-aligned CONCISE text
    # ("SIYO 14%...") replaced the old "key: value" fallback that used to exact-match --
    # confirmed the old row is gone and the new one is in at row 13, per this file's own
    # prediction two sessions ago ("present_elsewhere for vat_standard_rate ... the moment
    # the next regen ships").
    "vat_standard_rate": ("present_elsewhere", "SIYO 14%"),

    # late_payment_penalty_rate: SHIPPED 2026-09-05, same regen, DROPPED as noise per
    # R25's two-question test (a bare, uncited "2%" with no scope that was retrieving
    # RANK 1 for an unrelated VAT-rate question) -- confirmed genuinely absent from the
    # shipped index, not merely under-ranked. Per this file's own prediction: "absent for
    # late_payment_penalty_rate ... the moment the next regen ships".
    "late_payment_penalty_rate": ("absent", None),

    # 2026-11-24: sdl_base_includes_allowances (index row 218) and medical_services_vat_exempt (row 219) were pinned pending_r15 while the 220-row regen was packaged; the Kaggle run landed the same day. They are concise rows with no `key:` prefix, so they CONVERT to present_elsewhere (below) rather than resolving by exact key.

    # Written 2026-08-16 for the presumptive-tax coverage item, pending_r15 until the R15
    # regen ran. It ran on 2026-08-17 (the natural48 entry, PROGRESS.md) and all four keys
    # now resolve by EXACT key match against the new index -- confirmed via check(), not
    # assumed -- so their pins are removed rather than converted (exact match already
    # covers them; a redundant pending_r15 entry would just be stale weight). This is
    # test_pending_r15_keys_are_still_pending catching exactly what it was built to catch.

    # Third pass, 2026-08-17, same day: tightening the sibling matcher (see
    # _is_sibling's docstring -- a single-word slug like 'nssf' or 'brela' was letting
    # unrelated keys ride on the SAME row) demoted 5 real, already-indexed keys out of
    # "sibling" into unpinned drift. Re-verified each against its OWN correct row by
    # reading the index directly (scratch/local_regen_verify.py's sibling-audit pass).
    "nssf_employer_rate": ("present_elsewhere", "mwajiri analipa asilimia 10"),
    "nssf_total_rate": ("present_elsewhere", "jumla: asilimia 20"),
    # 🔴 THIS PIN WAS ANCHORED ON THE SUPERSEDED VALUE, AND SO IT DEFENDED THE DEFECT.
    # It read ("present_elsewhere", "ifikapo tarehe 10") -- the 10th -- from its 2026-09-03
    # re-adjudication. nssf_payment_deadline was grounded against Cap.50 s.14(1) on 2026-09-02
    # ("within one month after the end of the month..."), one day EARLIER, and this pin was then
    # written to assert that the index row still said the thing the Act does not say.
    #
    # So the gate did not merely fail to notice the row was stale. IT REQUIRED THE ROW TO BE
    # STALE: any regen that corrected row 63 would have tripped `drift_pin_stale` and been read
    # as the regression. A check pinned to a wrong value does not go quiet, it goes HOSTILE --
    # the same defect-defends-itself shape as act_section_12's wrong_patterns rejecting the
    # correct Part XII citation, now in the sync layer.
    #
    # THE MECHANISM TO WATCH FOR, because it is not specific to this key: these needles are
    # chosen by searching the INDEX for text that is present and unique, and a stale row is
    # present and unique. Nothing in the needle-selection step asks whether the text being
    # pinned is TRUE -- it is a uniqueness search, not a correctness one. Pinning a corrected
    # fact's row therefore records whatever the row currently says, right or wrong.
    # Re-anchored 2026-10-05 on the corrected text, which IS the claim (the statutory period).
    "nssf_payment_deadline": ("present_elsewhere", "ndani ya MWEZI MMOJA baada ya mwisho wa mwezi"),  # row 63
    "brela_striking_off_non_filing": ("present_elsewhere", "kufuta, kufunga au kuondoa"),

    # rent_wht_rate: NEW FACT, 2026-09-26 (commercial rent WHT is 10% for BOTH residents and
    # non-residents; Cap.332 First Schedule para 4(b)(ii) names the non-resident limb
    # explicitly and gives it the same ten percent). PENDING_R15 -- the fact was added in the
    # same commit series as the 16-row quarantine of the 15%-non-resident defect, and the RAG
    # index has not been regenerated since, so it is NOT retrievable in production yet. This
    # pin queues behind the SAME founder regen ext_31 has been waiting on since bb2c1ff.
    # ✅ SHIPPED 2026-10-05. The regen ran on Kaggle (184 facts, (184, 768), 0 self-retrieval
    # failures, all 36 critical queries, every anchor unique) and uploaded. Promoted from
    # pending_r15 to present_elsewhere, per this file's established practice for a
    # CONCISE-rendered fact: rent_wht_rate has no "key:" prefix in the index, so it will NEVER
    # resolve by exact or sibling match even now that it exists.
    # Needle CONFIRMED at row 50 in the shipped kaggle/rag_facts_text.json by direct read, not
    # assumed from the Kaggle log, and verified unique across all 184 rows. It is also the
    # critical-query guard's anchor and the fourth payload gate's assertion, so all three break
    # together if the clause is ever dropped -- deliberate, not redundant.
    "rent_wht_rate": ("present_elsewhere", "hakuna tofauti ya ukaazi kwenye pango"),

    # ✅ SHIPPED 2026-10-05, same regen. ext_31's ask-aligned rewrite (bb2c1ff) had been waiting
    # since 2026-09-24 and was reported as unadjudicated DRIFT by this check, NOT as a pin --
    # because the rewrite replaced the label-led "OSHA safety officer threshold: ..." key:value
    # fallback with CONCISE Swahili text opening "Afisa wa usalama kazini:", which no longer
    # exact-matches its own key. So the drift was the FIX landing, not a defect. Needle confirmed
    # at row 87 in the shipped index by direct read; it is the same substring
    # eval/grounding/bucket_e_reach_probes_014.jsonl matches on, which is why the payload gate
    # asserts it too.
    "OSHA_safety_officer_threshold":
        ("present_elsewhere", "NOT a professionally hired/dedicated 'safety officer'"),

    # ---- The three council-fee domains reclassified from COVERAGE GAP to ANSWERED
    # (scripts/add_local_levy_facts.py) were pinned pending_r15 here 2026-08-25, then
    # REMOVED 2026-08-26 once the batched R15 regen (packaged in 76897e3, run and shipped
    # after the nat_34 fix) made all five retrievable via exact/sibling match --
    # test_pending_r15_keys_are_still_pending caught it immediately, exactly the signal its
    # docstring describes. This is the second reachability cycle these pins were meant to
    # close (the first is the C4 cycle below); no PINNED entry needed now that they resolve
    # on their own.

    # C4 reachability cycle, 2026-08-17 -- three new keys written that cycle, PENDING_R15
    # at the time because the regen had not yet run. The regen ran the same day (R15
    # deploy entry, PROGRESS.md) and all three are now indexed -- promoted to
    # present_elsewhere below with their real rows. brela_foreign_late_filing_penalty is
    # the one the tightened sibling matcher above caught falsely riding on 'brela' before
    # the regen; it is genuinely indexed now.
    # re-adjudicated 2026-09-03 (was rows 176/177/178): 'USD 25' alone is no longer unique
    # (the brela_filing_fees GROUP passage at row 181 also states the same figure) --
    # narrowed to the fuller phrase that is unique to this key's own standalone row.
    # ⛔ RE-PINNED pending_r15 ON 2026-10-06, AND THE REASON THIS LINE CHANGED IS ITSELF THE
    # FINDING. The needle was "faini ni USD 25 kwa kila mwezi" -- a pin whose decisive substring
    # IS the value the fact now rejects. BRELA's own schedule moved this fee into shillings
    # (item 15(iv), TZS 70,000); the fact was amended, and this pin went on REQUIRING the
    # superseded figure to be retrievable. Identical in shape to check_facts_index_sync's own
    # 'ifikapo tarehe 10' pin (2026-10-05) and the regen's 'milioni kumi na moja' anchor
    # (2026-10-06): three instances in two days of a control pointed at the value its own fact
    # had rejected.
    #
    # Caught by scripts/check_anchor_provenance.py -- the structural check built for exactly
    # this, on the first real correction after it shipped. It had to be WIDENED to do it: the
    # amendment recorded the old value in a new `superseded_value` field the extractor did not
    # read, AND the fact names the old value in its own text in order to contradict it, so the
    # "never treat a currently-asserted value as superseded" rule suppressed it. Both fixed at
    # the extractor, with the polarity reasoning recorded there.
    #
    # pending_r15 rather than a new needle BECAUSE THE SHIPPED INDEX GENUINELY STILL SAYS USD 25.
    # Writing the corrected needle now would make this check fail for the right reason in the
    # wrong direction -- and writing the stale one is what just went wrong. The honest state is
    # "not reachable until the regen ships", which is what pending_r15 means.
    # ✅ RESOLVED 2026-10-07: the regen shipped (built from e3e1d0f, HF 2026-10-07T19:38:04Z) and
    # row 172 now reads "faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi". Re-pinned to a
    # CONTENT needle, which is the state `pending_r15` exists to be temporary against.
    #
    # ⛔ AND THE PIN HISTORY HERE IS THE WHOLE LESSON, so it stays: this key was pinned
    # `("present_elsewhere", "faini ni USD 25 kwa kila mwezi")` -- a pin that REQUIRED the
    # superseded figure in order to pass -- for the entire life of the BRELA amendment, and it
    # reported CLEAN the whole time. check_anchor_provenance.py caught it on 2026-10-05, and only
    # after being widened twice: the amendment put the old value in a NEW `superseded_value` field
    # the extractor did not read, and the fact names its old value in order to CONTRADICT it, so
    # the "currently asserted" filter suppressed the evidence. A content pin is only as current as
    # the content it was written against.
    #
    # The needle carries the SUBJECT, not just the magnitude: a bare "TZS 70,000" matches two rows
    # (this one and the brela_filing_fees group passage), and an ambiguous pin can pass on a row it
    # does not mean -- the same reasoning that rejected bare 'asilimia 10' and bare 'ss.437-447'.
    "brela_foreign_late_filing_penalty": (
        "present_elsewhere",
        "faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi"),
    # needle moved 2026-11-16 with the R44 strip: it was "Kifungu 16(2)", a section number, which is no longer in served text (it lives in primary_source).
    "osha_registration_before_operations": ("present_elsewhere", "hakuna muda wa siku baada ya kufungua"),
    "sdl_exemption_categories": ("present_elsewhere", "Nani hatozwi SDL?"),   # 2026-11-23: re-adjudicated against the REVISED row 174 (the old needle "zisizolipa SDL" belonged to the superseded wording); the new needle is the revised row's own lead

    # late_filing_penalty_monthly_fee: found 2026-08-26, by the sibling-match audit the fee
    # consolidation prompted (eval/results/sibling_match_audit.json). This key was NEVER
    # actually verified -- it was silently riding _is_sibling's match against
    # `late_filing_penalty_monthly_fee_section_12_act`'s row purely because the two slugs
    # share a multi-word prefix ("late filing penalty monthly fee"). The two facts are
    # UNRELATED: this one is the TZS 2,500/month domestic BRELA late-filing fee; the sibling
    # it was riding is the USD 25/month foreign-company (Section XII) fee. Consolidating the
    # foreign-company key into the brela_filing_fees group deletes its standalone row and
    # the coincidental sibling match with it -- exposing that this key's OWN row (a
    # CONCISE_BILINGUAL_FACTS Swahili sentence that does not slug-match its own key) was
    # never independently confirmed. Row verified against the PROSPECTIVE post-regen index
    # (build_fact_texts(), row 98) since this pin is being added in the same commit as the
    # consolidation it depends on. Re-adjudicated 2026-09-03: row shifted 98 -> 97 (it
    # swapped positions with annual_return_filing_fee, below, in the fc9b0c8/b002b96 regen).
    "late_filing_penalty_monthly_fee": ("present_elsewhere", "TZS 2,500 kwa kila mwezi"),

    # --- Second pass, 2026-08-17: this script's own first run found 20 MORE unpinned
    # keys the earlier v1/v2/v3 investigation never touched -- v3 only re-checked the 28
    # keys v2 had flagged, so it inherited v2's blind spot for everything v2 got right by
    # accident. Adjudicated the same way: read the locked value, search the index by
    # content, confirm by eye. ---
    # needle tightened 2026-08-26: bare "10,000,000" also matches vat_deferment_minimum_value's
    # row in the post-consolidation index (the sibling-match audit's disambiguation pass found
    # this collision while relocating pins) -- "(milioni kumi)" is unique to this fact's text.
    "gn487a_penalty_citizen_facilitator": ("present_elsewhere", "5,000,000 (milioni tano)"),
    # re-adjudicated 2026-09-03 (row numbers below were 91/58/66/68/95/99 -- all stale
    # after the fc9b0c8/b002b96 regen; the osiha/health_and_safety/business_licensing x2/
    # tanzania_citizenship pins formerly here were REMOVED, not relocated -- see the
    # "SEVEN of the twenty-five" comment near the top of PINNED, they are noise-dropped
    # and pinned "absent" up there instead).
    "gn487a_license_lending_is_facilitation": ("present_elsewhere", "leseni yake kwa mgeni"),
    # needle UPDATED 2026-09-05 (R15 regen shipped): the old needle "Si lazima" was part of
    # the STALE, previously-fabricated TZS 11,000,000 turnover-threshold text this row used
    # to carry -- fixed at the source 2026-09-03/04, shipped 2026-09-05. The corrected text
    # deliberately no longer contains "Si lazima" at all; re-pinning to it would have made
    # this key silently fall into drift_pin_stale the moment the regen landed. Same-day
    # discipline note: per this session's own stated rule, a pin describes what's LIVE and
    # is updated AFTER a ship, never before -- this edit happens in the same commit as the
    # index files precisely because the ship already happened by the time this is written.
    # New needle "HAKUNA kizingiti cha mauzo" confirmed present at row 57, unique, verified
    # directly against the shipped kaggle/rag_facts_text.json, not assumed from the log.
    # 2026-12-07 (R28 reversal, R37; HELD package): the served row still says 'HAKUNA kizingiti cha mauzo' (the 2026-08-29 reading); the rewritten row (VAT-registered always, otherwise TZS 11,000,000 or more) is in the BUILT index. Return this pin to
    # ("present_elsewhere", "TZS 11,000,000 au zaidi") when the regen lands; a redundant pending_r15 entry is stale weight.
    # 2026-12-08 (R48, HELD package; commit 22a303d): the served index still carries the pre-reversal row 57/58 and the pre-2026-12-05 BRELA fee-group passage (built row 182 differs). Pinned as pending_r15 so the check reports
    # them as PENDING, not stale. REMOVE these 12 entries (efd_not_every_business returns to ("present_elsewhere", "TZS 11,000,000 au zaidi")) when the regen lands; a redundant pending_r15 entry is stale weight.
    "efd_not_every_business": ("present_elsewhere", "Je, kila biashara inahitaji mashine ya r"),
    # needle narrowed: bare 'asilimia 0.5' is no longer unique (row 67, osha_vs_wcf_roles,
    # also now states the WCF rate inline as part of its own explanation).
    "wcf_rate_0_5_percent_confirmed": ("present_elsewhere", "asilimia 0.5 ya jumla"),
    "osha_vs_wcf_roles": ("present_elsewhere", "taasisi mbili tofauti"),
    "sdl_payment_deadline": ("present_elsewhere", "siku ya 7"),
    "annual_return_filing_fee": ("present_elsewhere", "ada ya kuwasilisha ritani"),
    # sdl_rate / GN605A_sector_count: drift found post-R15-regen, 2026-08-17 (the natural48
    # re-run entry, PROGRESS.md). Both rewritten this cycle into conversational Swahili
    # lead-ins ('SDL, ambayo huitwa pia "mafunzo": ...', 'Kima cha chini cha mshahara (GN
    # 605A): ...') that no longer split(":")[0] into "sdl rate" / "gn605a sector count" --
    # exactly the citation-clutter-adjacent tradeoff the readability rule accepts. Content
    # verified correct and present; needles chosen to avoid the OTHER row that shares the
    # same generic figure (row 212's SDL worked example also says "asilimia 3.5").
    "sdl_rate": ("present_elsewhere", "Si asilimia 4, si asilimia 2"),
    # GN605A_sector_count re-adjudicated 2026-09-03: row 72 -> 71, needle narrowed --
    # bare 'sekta 16' risked ambiguity as the index grows, 'sekta 16 na sekta ndogo' is
    # unique to this row specifically.
    "GN605A_sector_count": ("present_elsewhere", "kila sekta ina chake, sekta 16"),   # 2026-12-06: needle valid in the served row (which still says "... sekta 16 na sekta ndogo 46") AND in the revised row

    # maternity_cash_benefit_rate / unpaid_contribution_penalty_rate: promoted from
    # "not pinned, still exact-matching the old bare form" (see b002b96) to
    # present_elsewhere now that the b002b96 regen actually shipped their ask-aligned
    # CONCISE rewrites -- the old bare-form exact match is gone, this checker correctly
    # reported both as drift_unpinned, and this is that promotion, exactly as predicted.
    "maternity_cash_benefit_rate": ("present_elsewhere", "likizo ya uzazi"),
    "unpaid_contribution_penalty_rate": ("present_elsewhere", "ASILIMIA 5"),

    # gn487a_marriage_no_exemption: row 93 covers dual-nationality/naturalisation under
    # Cap.357 but never mentions marriage. A materially different claim -- genuinely absent.
    "gn487a_marriage_no_exemption": ("absent", None),
    # gn487a_signatory: "Jafo" (the minister) has zero hits anywhere in the index.
    "gn487a_signatory": ("absent", None),

    # --- Fragment-displacement fixes, 2026-09-03 (re-adjudicating nat_27/nat_36 after the
    # fc9b0c8 regen -- see PROGRESS.md). Both were old-schema bare "key: value" duplicates of
    # an existing, better-formed CONCISE fact, deliberately dropped from the index as noise
    # (_NOISE_KEYS_REVIEWED in precompute_rag_embeddings.py carries the full R25 justification
    # for each). Pinned absent here rather than left to fall into drift_unpinned.
    "contribution_rate_emplyees": ("absent", None),
    "penalty_fine_non_citizen": ("absent", None),

    # electrical_test_fee_reduction_initial / _final: NOT pinned here -- both were converted
    # to FACT_GROUPS members in the same commit (merged, self-retrieval-failure fix), so they
    # resolve automatically via _grouped_verdict, the same as every other FACT_GROUPS member.

    # corporate_tax_rate / minimum_turnover_tax: the corporate-tax source pass (4974cbc,
    # 2026-09-01) moved both into CONCISE_BILINGUAL_FACTS, so their slugs stopped exact-
    # matching -- never adjudicated by this checker until now (it predates the fc9b0c8 regen
    # that actually shipped them). Confirmed present and RANK 1 in the real deployed index by
    # the Kaggle regen's own guard queries ('Corporate tax rate (ask-aligned)', 'AMT loss-
    # making corporation (ask-aligned)' in kaggle/regenerate_rag_e5.py), and row-located
    # directly against the fetched, deployed rag_facts_text.json (2026-09-03).
    "corporate_tax_rate": ("present_elsewhere", "asilimia 30 kwa kampuni"),
    "minimum_turnover_tax": ("present_elsewhere", "hasara miaka mitatu mfululizo"),
    # prohibited_business_activities_for_non_citizens_order_year: value is the bare year
    # "2025". Row 19 states GN487A's effective date is 28 July 2025, so the YEAR is not
    # unretrievable -- but "2025" alone is too common a substring to pin reliably (it
    # would silently match almost any row a future index edit introduces), so this is
    # kept as a fragment rather than a fragile present_elsewhere pin.
    "prohibited_business_activities_for_non_citizens_order_year": ("fragment", None),
    # 2026-11-13 coverage batch: its 24 pending_r15 pins were REMOVED when the regen landed (HF commit of the 208-row index);
    # test_pending_r15_keys_are_still_pending is what forces that removal.
    # 2026-11-13 coverage batch (24 new facts + 4 rewritten rows): the served rows are CONCISE Swahili, led with the asker's words, so they
    # carry no `key: ` prefix and cannot match by key. Each is pinned present_elsewhere on a substring that is also the anchor of its
    # retrievability guard in kaggle/regenerate_rag_e5.py (unique across the 208-row index, checked by the regen). Re-checked every run.
    "paye_penalty_rate": ("present_elsewhere", "Nikichelewa kulipa PAYE adhabu ni nini"),
    "provisional_tax_instalments": ("present_elsewhere", "mwishoni mwa mwezi wa 3, 6, 9 na 12"),
    "VAT_zero_rated_vs_exempt_input_VAT": ("present_elsewhere", "HAWEZI kudai input VAT"),
    "paye_remittance_deadline": ("present_elsewhere", "PAYE inalipwa lini? Mwajiri analipa PAYE"),
    "employment_particulars_required": ("present_elsewhere", "maelezo ya maandishi anapoanza kazi"),
    "employment_particulars_keeping": ("present_elsewhere", "ayahifadhi miaka 5 baada ya mfanyakazi kuacha"),
    "termination_notice_period": ("present_elsewhere", "siku 28 kwa wa kila mwezi"),
    "severance_pay": ("present_elsewhere", "siku 7 kwa kila mwaka kamili"),
    "annual_leave_days": ("present_elsewhere", "Angalau siku 28 mfululizo"),
    "overtime_pay_rate": ("present_elsewhere", "Angalau mara 1.5 ya mshahara wa msingi"),
    "working_hours_limits": ("present_elsewhere", "saa 45 kwa wiki"),
    "maternity_leave_days": ("present_elsewhere", "Siku 84 zenye malipo"),
    "maternity_leave_premature_birth": ("present_elsewhere", "wiki 40 za ujauzito"),
    "paternity_leave_days": ("present_elsewhere", "siku 3 zenye malipo"),
    "unfair_termination_compensation": ("present_elsewhere", "miezi 12 hadi 24"),
    "domestic_worker_minimum_wage": ("present_elsewhere", "TZS 328,000"),
    "tin_apply_deadline": ("present_elsewhere", "Namba ya Mlipakodi (TIN) kwa TRA"),
    "individual_income_tax_return": ("present_elsewhere", "hivyo mwisho ni 30 Juni ya mwaka unaofuata"),
    "dividend_withholding_rate": ("present_elsewhere", "kampuni nyingine: 10%"),
    "professional_service_fee_wht": ("present_elsewhere", "mkazi 5%, asiye mkazi 15%"),
    "vat_registration_who_must": ("present_elsewhere", "huduma za kitaalamu zenye leseni"),
    "vat_refund_when": ("present_elsewhere", "hubebwa mbele hadi vipindi 6"),
    "vat_refund_deadline": ("present_elsewhere", "ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi"),
    "vat_credit_sale_timing": ("present_elsewhere", "invoice, siku ya kupokea malipo"),
    "record_keeping_period": ("present_elsewhere", "Miaka 5 tangu tarehe husika"),
    "input_vat_passenger_vehicle": ("present_elsewhere", "gari la abiria, vipuri au matengenezo"),
    "late_return_penalty": ("present_elsewhere", "Adhabu ya kuchelewa kuwasilisha return ya VAT"),
    # ---- 2026-11-16 follow-up: three NEW facts, shipped by the Kaggle regen (HF dataset commit 3565846) -- converted from pending_r15.
    "vat_voluntary_registration": ("present_elsewhere", "usajili wa hiari unaruhusiwa kwa"),
    "wht_construction_services": ("present_elsewhere", "uwiano wa 3:2 kati ya vifaa na huduma"),
    "vat_withholding_mixed_supply": ("present_elsewhere", "uwiano wa 3:2 kati ya bidhaa na huduma"),
    # business_licence_expiry_30_june: the KEY embeds a superseded value and the row is now embedded WITHOUT the "key: " prefix (so it no longer opens "business licence expiry 30 june"), hence a pin.
    "business_licence_expiry_30_june": ("present_elsewhere", "halali kwa miezi 12 tangu tarehe ilipotolewa"),
    # ---- 2026-11-17 follow-up: four NEW facts, shipped by the Kaggle regen (HF dataset commit f0696366, built from 8452139) -- converted from pending_r15.
    "corporate_income_tax_return": ("present_elsewhere", "kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni"),
    "business_licence_authority": ("present_elsewhere", "leseni za kundi A"),
    "gn605a_issuer": ("present_elsewhere", "Si PKF wala kampuni ya ushauri"),
    "severance_pay_income_tax": ("present_elsewhere", "hakuna kiwango maalum cha asilimia 15"),
    # ---- 2026-11-17 batch 3: ONE NEW fact, SHIPPED by the Kaggle regen (converted from pending_r15).
    "company_annual_return_deadline": ("present_elsewhere", "siku 28 baada ya tarehe hiyo"),   # shipped by the batch-3 regen (HF dataset commit 8dfb5d56, built from edd7357): converted from pending_r15
    # 2026-11-23: TWO NEW rows built (216, 217) and NOT yet served -- pending the Kaggle regen; flip to present_elsewhere with the anchors below when it lands.
    "sdl_domestic_workers_scope": ("present_elsewhere", "Haijathibitishwa. SDL hutozwa kila mwajiri"),   # shipped by the 2026-11-23 regen (Kaggle run of b3d43af): converted from pending_r15
    "nssf_contributions_age_60": ("present_elsewhere", "Sheria haisemi hivyo wala kinyume"),   # shipped by the 2026-11-23 regen: converted from pending_r15
    "sdl_base_includes_allowances": ("present_elsewhere", "posho zote (safari, malazi, burudani)"),   # shipped by the 2026-11-24 regen (Kaggle run of 3b8cf2f): converted from pending_r15
    "medical_services_vat_exempt": ("present_elsewhere", "Huduma za afya ni msamaha zikitolewa"),   # shipped by the 2026-11-24 regen: converted from pending_r15
    "form_number_payment_credit_slip": ("present_elsewhere", "Jina la fomu halijathibitishwa"),   # REWRITTEN IN PLACE (row 108) by the 2026-11-24 regen as a short Swahili row with no `key:` prefix, so the exact-key match no longer finds it
    # 2026-11-24b: four NEW facts built (rows 220-223) and NOT yet served -- pending the Kaggle regen (precompute _BATCH_2026_11_24B); convert each to present_elsewhere with its anchor when it lands. test_pending_r15_keys_are_still_pending removes a pin the moment its key resolves.
    "medicines_vat_exempt": ("present_elsewhere", "MSAMAHA, si zero-rated"),   # shipped by the 2026-11-24b regen (Kaggle run of fd451db): converted from pending_r15
    "paye_base_employment_income": ("present_elsewhere", "MAPATO YA AJIRA yote"),   # shipped by the 2026-11-24b regen (Kaggle run of fd451db): converted from pending_r15
    "sdl_deemed_month_of_payment": ("present_elsewhere", "AMBAO yamelipwa"),   # shipped by the 2026-11-24b regen (Kaggle run of fd451db): converted from pending_r15
    "wcf_contribution_base": ("present_elsewhere", "posho zisizobadilika zinazolipwa kila mwezi"),   # shipped by the 2026-11-24b regen (Kaggle run of fd451db): converted from pending_r15
    # 2026-12-21 (v20 landing, R15): the v20 package shipped (Kaggle CPU run of 8142bfa, HF dataset commit d36dbeee, 381 rows). Each of the 115 rewritten keys and the 21 new W3 keys is pinned present_elsewhere
    # by the first words of ITS OWN landed row (the shortest prefix of 30+ characters that matches exactly one row; derived from build_fact_texts() and re-checked unique by _match_needle on every run). These replace the 21 pending_r15 pins
    # and every older needle for these keys. The 13 REMOVED keys stay pinned absent above: vat_registration_threshold (index-only removal, 2026-12-21), brela_partnership_registration, gn487a_transitional_provision, _unresolved_items,
    # brave_search_blocked_tanzania, BRELA_fees_hedge, course_fee, minimum_contribution_months_health_insurance, paye_all_bands_sequence, beneficial_owner_information_penalty_maximum, trademark_renewal_period, gn487a_salon_exception, council_service_levy_non_corporate_conflict.
    "paye_band_2_rate": ("present_elsewhere", "Kiwango cha pili cha PAYE ni a"),
    "paye_personal_relief": ("present_elsewhere", "Kiwango cha sifuri cha TZS 270,000 za kwanza kwa mwezi"),   # v20 landing: the answer sentence of its own row, because the opening question contains this fact's superseded value (tests/test_anchor_provenance)
    "paye_p9_deadline": ("present_elsewhere", "Cheti cha mwaka cha zuio la ma"),
    "p45_not_tanzanian": ("present_elsewhere", "Fomu P45 inatumika Tanzania? F"),
    "sdl_full_name": ("present_elsewhere", "SDL inamaanisha nini? SDL ni S"),
    "sdl_payer": ("present_elsewhere", "Nani analipa SDL? SDL inalipwa"),
    "nssf_penalty": ("present_elsewhere", "Adhabu ya kuchelewa kulipa mic"),
    "nssf_retirement_age": ("present_elsewhere", "Umri wa kustaafu wa NSSF ni mi"),
    "vat_reduced_rates": ("present_elsewhere", "Viwango vya VAT Tanzania ni vi"),
    "vat_withholding_goods": ("present_elsewhere", "VAT ya zuio kwa bidhaa ni asil"),
    "vat_withholding_services": ("present_elsewhere", "VAT ya zuio kwa huduma ni asil"),
    "gn487a_effective_date": ("present_elsewhere", "GN 487A ilianza kutumika lini?"),
    "gn605a_effective_date": ("present_elsewhere", "GN 605A ilianza kutumika lini? A"),
    "gn605a_average_increase": ("present_elsewhere", "Ongezeko la wastani la kima ch"),
    "commissioner_objection_deadline": ("present_elsewhere", "Kamishna wa TRA anapaswa kuamu"),
    "trab_appeal_two_steps": ("present_elsewhere", "Rufaa kwa TRAB: notisi ya rufa"),
    "objection_deposit_requirement": ("present_elsewhere", "Nalipa kiasi gani kabla pingam"),
    "stamp_duty_property_transfer": ("present_elsewhere", "Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza"),   # v20 landing: the answer sentence of its own row, because the opening question contains this fact's superseded value (tests/test_anchor_provenance)
    "permit_class_b_employed": ("present_elsewhere", "Kibali cha ukazi Class B ni ch"),
    "permit_class_a_investor": ("present_elsewhere", "Kibali cha ukazi Class A ni ch"),
    "permit_class_c_categories": ("present_elsewhere", "Kibali cha ukazi Class C ni ch"),
    "wht_deadline": ("present_elsewhere", "Zuio la kodi (WHT) linapelekwa"),
    "loss_carryforward_finance_act_2024": ("present_elsewhere", "Hasara za kodi zinapunguzwaje "),
    "tmda_replaces_tfda": ("present_elsewhere", "Jina la sasa la mamlaka ya daw"),
    "paye_nonresident_flat_rate": ("present_elsewhere", "Mfanyakazi asiye mkazi analipa"),
    "wcf_disease_reporting_deadline": ("present_elsewhere", "Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14"),   # v20 landing: the answer sentence of its own row, because the opening question contains this fact's superseded value (tests/test_anchor_provenance)
    "gn605a_increment_range": ("present_elsewhere", "Ongezeko la mshahara kwa kila "),
    "wht_director_fees": ("present_elsewhere", "WHT ya ada za wakurugenzi ni a"),
    "wcf_accident_reporting_deadline": ("present_elsewhere", "Mfanyakazi ameumia, nina siku "),
    "dse_25_rate_three_years_only": ("present_elsewhere", "Kinatumika kwa miaka mitatu tu tangu"),   # v20 landing: the answer sentence of its own row, because the opening question contains this fact's superseded value (tests/test_anchor_provenance)
    "permit_class_d_does_not_exist": ("present_elsewhere", "Je, kuna kibali cha ukazi Clas"),
    "gn487a_visa_revocation": ("present_elsewhere", "Mgeni akipatikana na hatia chi"),
    "vat_withholding_remittance_deadline": ("present_elsewhere", "VAT ya zuio inapelekwa TRA lin"),
    "vat_late_registration_penalty": ("present_elsewhere", "Adhabu ya kuchelewa kuomba usa"),
    "vat_withholding_formula_correct": ("present_elsewhere", "VAT ya zuio inakokotolewaje? K"),
    "vat_threshold_200m_july2024_increase": ("present_elsewhere", "Kizingiti cha VAT kiliongezwa "),
    "GN605A_effective_date": ("present_elsewhere", "GN 605A ilianza kutumika lini? G"),
    "GN605A_key_sector_rates": ("present_elsewhere", "Viwango vya chini vya mshahara"),
    "VAT_withholding_base_disputed": ("present_elsewhere", "VAT ya zuio inakokotolewa kwa "),
    "NSSF_split_triggers": ("present_elsewhere", "Mwajiri anaweza kuchangia NSSF"),
    "brela_business_structures": ("present_elsewhere", "BRELA inasajili biashara katik"),
    "nssf_employer_registration_deadline": ("present_elsewhere", "Mwajiri anasajiliwa NSSF ndani"),
    "efd_approved_supplier_verification": ("present_elsewhere", "Nawezaje kuthibitisha msambaza"),
    "BRELA_COSOTA_split": ("present_elsewhere", "Hakimiliki inasajiliwa wapi, n"),
    "SDL_source_law": ("present_elsewhere", "SDL ilianzishwa na sheria gani"),
    "gn487a_mgeni_cap357_definition": ("present_elsewhere", "Nani ni mgeni (asiye raia) chi"),
    "gn487a_msaidizi_definition": ("present_elsewhere", "Msaidizi (facilitator) chini y"),
    "vat_withholding_buyer_remits_directly": ("present_elsewhere", "Nani anapeleka VAT ya zuio TRA"),
    "company_name_change_fee": ("present_elsewhere", "Ada ya kubadilisha jina la kam"),
    "certified_copy_agreement_law_constitution_fee": ("present_elsewhere", "Ada ya kuwasilisha nakala iliy"),
    "act_section_12": ("present_elsewhere", "Kampuni za kigeni zinazofanya "),
    "vat_registration_notification_deadline_commissioner": ("present_elsewhere", "Kamishna Mkuu akinisajili VAT "),
    "vat_return_submission_deadline": ("present_elsewhere", "Ritani ya VAT inawasilishwa li"),
    "workers_compensation_rules_citation": ("present_elsewhere", "Kanuni za Fidia kwa Wafanyakazi ni z"),
    "workers_compensation_amendment_rules_citation": ("present_elsewhere", "Marekebisho ya Kanuni za Fidia"),
    "minimum_directors": ("present_elsewhere", "Kampuni inahitaji wakurugenzi "),
    "minimum_shareholders": ("present_elsewhere", "Kampuni binafsi inahitaji wana"),
    "registration_certificate_processing_time": ("present_elsewhere", "Cheti cha usajili wa kampuni k"),
    "annual_return_form_number": ("present_elsewhere", "Ritani ya mwaka ya kampuni ina"),
    "business_name_maintenance_fee": ("present_elsewhere", "Ada ya kila mwaka ya kutunza j"),
    "name_similarity_threshold": ("present_elsewhere", "BRELA inakataa jina la kampuni"),
    "application_fee_patent": ("present_elsewhere", "Ada ya kuomba hataza ni kiasi "),
    "patent_term": ("present_elsewhere", "Hataza ya Tanzania inadumu kwa"),
    "company_director_minimum_age": ("present_elsewhere", "Mkurugenzi wa kampuni anatakiw"),
    "vat_deferment_limit_date": ("present_elsewhere", "Mtu aliyesajiliwa VAT anaweza "),
    "vat_deferment_threshold_percentage": ("present_elsewhere", "Ni nani anastahili ahirisho la"),
    "vat_deferment_minimum_value": ("present_elsewhere", "Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande"),   # v20 landing: the answer sentence of its own row, because the opening question contains this fact's superseded value (tests/test_anchor_provenance)
    "vat_deferment_form_number": ("present_elsewhere", "Fomu ya ombi la ahirisho la VA"),
    "gn487a_full_legal_name": ("present_elsewhere", "GN 487A ni nini hasa? GN 487A "),
    "gn487a_vs_gn605a_disambiguation": ("present_elsewhere", "GN 487A na GN 605A ni nini, na"),
    "gn487a_legal_authority": ("present_elsewhere", "GN 487A imetolewa chini ya she"),
    "gn487a_prohibited_activity_1": ("present_elsewhere", "Shughuli ya 1 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_2": ("present_elsewhere", "Shughuli ya 2 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_4": ("present_elsewhere", "Shughuli ya 4 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_5": ("present_elsewhere", "Shughuli ya 5 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_6": ("present_elsewhere", "Shughuli ya 6 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_7": ("present_elsewhere", "Shughuli ya 7 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_8": ("present_elsewhere", "Shughuli ya 8 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_9": ("present_elsewhere", "Shughuli ya 9 iliyozuiwa kwa w"),
    "gn487a_prohibited_activity_10": ("present_elsewhere", "Shughuli ya 10 iliyozuiwa kwa "),
    "gn487a_prohibited_activity_11": ("present_elsewhere", "Shughuli ya 11 iliyozuiwa kwa "),
    "gn487a_prohibited_activity_12": ("present_elsewhere", "Shughuli ya 12 iliyozuiwa kwa "),
    "gn487a_prohibited_activity_13": ("present_elsewhere", "Shughuli ya 13 iliyozuiwa kwa "),
    "gn487a_prohibited_activity_14": ("present_elsewhere", "Shughuli ya 14 iliyozuiwa kwa "),
    "gn487a_prohibited_activity_15": ("present_elsewhere", "Shughuli ya 15 iliyozuiwa kwa "),
    "gn487a_total_prohibited_activities": ("present_elsewhere", "GN 487A inakataza wasio raia s"),
    "unpaid_contribution_penalty_frequency": ("present_elsewhere", "Adhabu ya NSSF ya kuchelewa ku"),
    "minimum_monthly_contributions_for_retirement_pension": ("present_elsewhere", "Ninahitaji michango mingapi il"),
    "duration_of_maternity_cash_benefit": ("present_elsewhere", "Fao la uzazi la fedha la NSSF "),
    "employer_notification_deadline_before_retirement": ("present_elsewhere", "Mwajiri anatakiwa kuijulisha N"),
    "fund_payment_deadline_after_retirement_notification": ("present_elsewhere", "NSSF inatakiwa kulipa pensheni"),
    "pensionable_age": ("present_elsewhere", "Umri wa pensheni wa NSSF ni mi"),
    "penalty_imprisonment_non_citizen": ("present_elsewhere", "Kifungo kwa mgeni anayevunja G"),
    "penalty_fine_tanzanian_citizen": ("present_elsewhere", "Faini kwa raia wa Tanzania ana"),
    "penalty_imprisonment_tanzanian_citizen": ("present_elsewhere", "Kifungo kwa raia wa Tanzania a"),
    "gn487a_shareholder_vs_operator_distinction": ("present_elsewhere", "Mgeni anaweza kuwa mwanahisa w"),
    "presumptive_tax_bands": ("present_elsewhere", "Kodi ya makadirio ni kiasi gan"),
    "presumptive_tax_ceiling": ("present_elsewhere", "Kodi ya makadirio inamhusu mtu"),
    "presumptive_excluded_services": ("present_elsewhere", "Kodi ya makadirio inawahusu wa"),
    "council_service_levy_is_a_cap_not_a_rate": ("present_elsewhere", "Ushuru wa huduma wa halmashauri n"),
    "market_dues_no_national_amount": ("present_elsewhere", "Ushuru wa soko au genge ni kia"),
    "market_dues_exemptions": ("present_elsewhere", "Nani hatozwi ushuru wa soko? J"),
    "business_licence_fee_national_schedule_local_collection": ("present_elsewhere", "Leseni ya biashara inagharimu "),
    "wcf_threshold_no_minimum": ("present_elsewhere", "WCF inawahusu waajiri gani? In"),
    "wcf_paid_to_fund_not_tra": ("present_elsewhere", "WCF inalipwa wapi, TRA au WCF?"),
    "efd_tra_closure_authority": ("present_elsewhere", "Nikikosa kutoa risiti ya EFD a"),
    "paye_bands_with_examples": ("present_elsewhere", "Mfano wa hesabu ya PAYE: PAYE "),
    "sdl_calculation_example": ("present_elsewhere", "Mfano wa hesabu ya SDL (kwa mw"),
    "vat_withholding_certificate_timing": ("present_elsewhere", "Cheti cha VAT ya zuio (VAT wit"),
    "nssf_calculation_example": ("present_elsewhere", "Mfano wa hesabu ya NSSF: kwa w"),
    "council_service_levy_non_corporate_schedule_conflict_current": ("present_elsewhere", "Je, mfanyabiashara mmoja mmoja"),
    "council_service_levy_who_pays_threshold": ("present_elsewhere", "Ushuru wa huduma unalipwa na k"),
    "gn487a_penalty_noncitizen": ("present_elsewhere", "Faini ya chini kabisa kwa mgen"),
    "vat_registration_threshold_annual": ("present_elsewhere", "Kizingiti cha kusajili VAT ni "),
    "vat_registration_threshold_six_months": ("present_elsewhere", "Kizingiti cha kusajili VAT: ma"),
    "vat_apply_within_30_days": ("present_elsewhere", "Mauzo yangu ya mwaka yamefikia"),
    "vat_required_from_first_day_of_month": ("present_elsewhere", "Nitatakiwa kusajiliwa VAT kuan"),
    "vat_turnover_what_counts": ("present_elsewhere", "Mauzo yanayohesabiwa kwa kizin"),
    "vat_change_notification_14_days": ("present_elsewhere", "Nikibadilisha jina, anwani au "),
    "vat_cancel_registration": ("present_elsewhere", "Nimeacha biashara au mauzo yam"),
    "vat_withholding_agent_who": ("present_elsewhere", "Nani ni wakala wa kuzuia VAT ("),
    "vat_withholding_only_when_buyer_is_agent": ("present_elsewhere", "Mteja wangu si taasisi ya Seri"),
    "vat_withholding_certificate_needed_to_subtract": ("present_elsewhere", "Naweza kupunguza VAT iliyozuiw"),
    "efd_device_failure_steps": ("present_elsewhere", "Mashine yangu ya EFD imeharibi"),
    "efd_wrong_entry_correction_20_days": ("present_elsewhere", "Nimekosea kuingiza taarifa kwe"),
    "efd_customer_must_demand_receipt": ("present_elsewhere", "Mteja nikinunua, ni wajibu wan"),
    "efd_manual_receipt_particulars": ("present_elsewhere", "Nikiruhusiwa kutoa risiti ya m"),
    "efd_device_not_transferable_and_visible": ("present_elsewhere", "Naweza kumpa mtu mwingine mash"),
    "nssf_deduct_employee_share_timing": ("present_elsewhere", "Nimesahau kukata NSSF ya mfany"),
    "nssf_deducted_but_not_remitted_benefits": ("present_elsewhere", "Mwajiri amenikata NSSF lakini "),
    "nssf_register_employees_without_delay": ("present_elsewhere", "Nimeajiri mfanyakazi mpya, nim"),
    "sdl_deductible_for_income_tax": ("present_elsewhere", "SDL niliyolipa inapunguza kodi"),
    "sdl_no_return_if_not_required": ("present_elsewhere", "Nina wafanyakazi chini ya 10, "),
    "gn487a_wholesale_retail_exceptions": ("present_elsewhere", "Mgeni anaweza kuendesha superm"),
    "gn487a_licensing_authority_no_issue_renew": ("present_elsewhere", "Mgeni anaweza kupata au kuhuis"),
    "company_name_reservation_period": ("present_elsewhere", "Jina la kampuni nililohifadhi "),
    # 2026-12-21 (v20 landing): three keys that were reached through a SIBLING or a shared phrase in a row the package rewrote.
    # sdl_threshold: its old needle "wafanyakazi 10 au zaidi" now matches 5 rows (the new SDL rows say it too); pinned to the first words of its own row.
    # wcf_accident_reporting: it matched by SIBLING key against the English row "wcf accident reporting deadline: ...", which the package rewrote Swahili-first (wcf_accident_reporting_deadline); pinned to its own row.
    # registration_certificate_processing_time_new: the locked value "1 days" is unsourced (BRELA FAQ Q8 and the newsletter say THREE days; 2026-12-08 item 7 dropped it from the served plan). It matched by sibling to the English row of the SOURCED fact, which is now Swahili: pinned ABSENT, correctly.
    "sdl_threshold": ("present_elsewhere", "Kizingiti cha SDL ni wafanyaka"),
    "wcf_accident_reporting": ("present_elsewhere", "Ajali kazini, taarifa WCF ni n"),
    "registration_certificate_processing_time_new": ("absent", None),
}


# The consolidation is DEFINED in precompute_rag_embeddings.py -- the module that builds the
# index -- and imported here rather than restated. A second copy of the group membership would
# drift from the first, and this check would then certify an index it no longer describes.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from precompute_rag_embeddings import (  # noqa: E402
    FACT_GROUPS as _FACT_GROUPS,
    _GROUP_MEMBERS,
    _figure_of,
    fact_value as _fact_value,
)


def _key_slug(key):
    return key.replace("_", " ").strip().lower()


def _is_sibling(key_slug, index_slug):
    """A genuine sibling is a versioned variant (sdl_rate -> 'sdl rate 2025'), not any
    shared word. Found 2026-08-17: a raw startswith() let a single generic label --
    'nssf', 'brela', from CONCISE text like 'NSSF: ...' / 'BRELA: ...' -- silently
    verify FOUR different nssf_* keys against the SAME row (only one was actually it)
    and let a brand-new, not-yet-indexed key (brela_foreign_late_filing_penalty) pass
    as if it were already reachable. Requiring the SHORTER slug to carry at least 2
    words closes that: single-word index labels can no longer anchor a false sibling
    match, while genuine versioned pairs (which always share a multi-word stem) still
    match."""
    if not (index_slug.startswith(key_slug) or key_slug.startswith(index_slug)):
        return False
    shorter = key_slug if len(key_slug) <= len(index_slug) else index_slug
    return len(shorter.split()) >= 2


def _grouped_verdict(key, locked, index):
    """GROUPED, verified by content. Returns ('grouped', None) | ('drift', reason).

    Two ways this fails loudly, and both are real regressions rather than bookkeeping:
      - the group's passage is not in the index at all (a regen that did not run, or ran
        against a stale commit -- R15's CDN-cache trap);
      - the passage is there but no longer carries THIS member's figure, i.e. somebody
        edited the consolidated text and dropped a fee. That is the failure the whole
        consolidation is exposed to and the only automatic thing that would catch it.
    """
    spec = _FACT_GROUPS[_GROUP_MEMBERS[key]]
    stem = spec["text"][:40]
    rows = [r for r in index if r.startswith(stem)]
    if not rows:
        return "drift", f"group passage '{stem}...' is not in the index"
    fig = _figure_of(_fact_value(locked[key]))
    if fig and not any(fig in r for r in rows):
        return "drift", f"group passage no longer contains this key's figure {fig!r}"
    return "grouped", None


def _match_needle(needle, index):
    """Search the WHOLE index for `needle`. Returns (status, matches):
      status is 'unique' (exactly one row contains it -- the good case), 'absent'
      (zero rows -- the fact's text is genuinely gone), or 'ambiguous' (2+ rows --
      the needle no longer identifies a single row, which is the same silent-wrong-
      row failure as 'absent' one step removed: a caller that just took matches[0]
      could point at the wrong fact and never know).
    matches is the list of row indices found, in index order.

    This is the whole redesign: the old scheme checked one specific row number for
    the needle, so it broke on every reorder. This checks EVERY row for the needle
    and only accepts a result that is unambiguous, so reordering is free and a real
    loss of content -- or a real new collision -- both still fail loudly."""
    # 2026-12-21 (v20.1 landing): a retrieval-only entry REPEATS its successor's served text, so a needle is counted over DISTINCT served texts (the first row of each): one fact is one match, however many rows carry it.
    matches, _seen = [], set()
    for i, row in enumerate(index):
        if needle in row and row not in _seen:
            _seen.add(row)
            matches.append(i)
    if len(matches) == 1:
        return "unique", matches
    if len(matches) == 0:
        return "absent", matches
    return "ambiguous", matches


PASSAGES_PATH = os.path.join(_REPO, "scripts", "v20_retrieval_passages.json")


def _retrieval_only_verdict(key, successor, index, passages_path=PASSAGES_PATH):
    """RETRIEVAL-ONLY pin (v20.1, 2026-12-21). `key` is a removed fact kept as an extra index ROW that serves `successor`'s text: the committed passage file names the entry, and the index must carry that row at that position, with
    exactly two rows of that text (the successor's and the entry's). Returns ('retrieval_only', None) | ('drift', reason). A missing passage file is DRIFT, never a pass (cannot evaluate is not passed)."""
    if not os.path.exists(passages_path):
        return "drift", "scripts/v20_retrieval_passages.json is missing: cannot evaluate a retrieval-only pin"
    rows = json.load(open(passages_path, encoding="utf-8"))["rows"]
    hit = [(j, r) for j, r in enumerate(rows) if r["key"] == key and r["kind"] == "entry"]
    if len(hit) != 1:
        return "drift", f"the passage file has {len(hit)} entry rows for {key!r}, expected 1"
    j, r = hit[0]
    if r.get("successor") != successor:
        return "drift", f"the passage file maps {key!r} to {r.get('successor')!r}, the pin says {successor!r}"
    if len(index) != len(rows) or j >= len(index) or index[j] != r["served_text"]:
        return "drift", f"the index does not carry the entry row for {key!r} at row {j} with the successor's served text"
    if sum(1 for t in index if t == r["served_text"]) != 2:
        return "drift", f"the successor's served text must appear in exactly two rows (the fact and its entry), found {sum(1 for t in index if t == r['served_text'])}"
    return "retrieval_only", None


def check(facts_path=FACTS_PATH, index_path=INDEX_PATH):
    locked = json.load(open(facts_path, encoding="utf-8"))
    index = json.load(open(index_path, encoding="utf-8"))
    index_slugs = [f.split(":")[0].strip().lower() for f in index]

    report = {
        "exact": [], "sibling": [], "grouped": [], "present_elsewhere": [],
        "absent": [], "fragment": [], "pending_r15": [], "retrieval_only": [],
        "drift_unpinned": [], "drift_pin_stale": [],
    }

    for key in locked:
        if key.startswith("_"):
            continue
        slug = _key_slug(key)

        if slug in index_slugs:
            report["exact"].append(key)
            continue
        if any(_is_sibling(slug, s) for s in index_slugs):
            report["sibling"].append(key)
            continue
        if key in _GROUP_MEMBERS:
            verdict, reason = _grouped_verdict(key, locked, index)
            if verdict == "grouped":
                report["grouped"].append(key)
            elif PINNED.get(key, (None,))[0] == "pending_r15":
                # 2026-12-08: a group passage rebuilt in a HELD regen package is PENDING, not stale; only an explicit pin says so.
                report["pending_r15"].append(key)
            else:
                report["drift_pin_stale"].append(
                    {"key": key, "expected_substring": None, "reason": reason})
            continue

        pin = PINNED.get(key)
        if pin is None:
            report["drift_unpinned"].append(key)
            continue

        verdict, needle = pin
        if verdict == "present_elsewhere":
            status, matches = _match_needle(needle, index)
            if status == "unique":
                report["present_elsewhere"].append({"key": key, "row": matches[0]})
            else:
                reason = ("needle not found anywhere in the index" if status == "absent"
                          else f"needle matches {len(matches)} rows (ambiguous), "
                               f"no longer identifies one: {matches}")
                report["drift_pin_stale"].append(
                    {"key": key, "expected_substring": needle, "reason": reason})
        elif verdict == "retrieval_only":
            v, reason = _retrieval_only_verdict(key, needle, index)
            if v == "retrieval_only":
                report["retrieval_only"].append(key)
            else:
                report["drift_pin_stale"].append({"key": key, "expected_substring": needle, "reason": reason})
        elif verdict in ("absent", "fragment", "pending_r15"):
            report[verdict].append(key)
        else:  # pragma: no cover -- guards a typo in PINNED itself
            report["drift_unpinned"].append(key)

    ok = not report["drift_unpinned"] and not report["drift_pin_stale"]
    return ok, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--facts", default=FACTS_PATH)
    ap.add_argument("--index", default=INDEX_PATH)
    args = ap.parse_args()

    ok, report = check(args.facts, args.index)

    print(f"locked facts checked: {sum(len(v) for v in report.values())}")
    print(f"  exact key match          {len(report['exact'])}")
    print(f"  sibling key match        {len(report['sibling'])}")
    print(f"  grouped (consolidated)   {len(report['grouped'])}")
    print(f"  pinned present_elsewhere {len(report['present_elsewhere'])}")
    print(f"  pinned absent (known)    {len(report['absent'])}")
    print(f"  pinned fragment (n/a)    {len(report['fragment'])}")
    print(f"  pinned pending_r15       {len(report['pending_r15'])}")
    print()

    if report["drift_unpinned"]:
        print(f"DRIFT -- {len(report['drift_unpinned'])} key(s) not exact/sibling-matched "
              f"and not in PINNED:")
        for k in report["drift_unpinned"]:
            print(f"    {k}")
        print("  Adjudicate each: is the content in the index under a different key/language "
              "(add to PINNED as present_elsewhere with a unique substring), genuinely "
              "absent, a non-retrievable fragment, or pending an R15 regen? Then re-run.")
        print()

    if report["drift_pin_stale"]:
        print(f"DRIFT -- {len(report['drift_pin_stale'])} PINNED present_elsewhere / grouped "
              f"entries no longer verifiable against the current index:")
        for r in report["drift_pin_stale"]:
            needle_part = f" (needle: {r['expected_substring']!r})" if r["expected_substring"] else ""
            print(f"    {r['key']}: {r['reason']}{needle_part}")
        print("  Re-adjudicate: find the fact's new location (or confirm it is now genuinely "
              "absent) and update PINNED.")
        print()

    if ok:
        print("CLEAN -- every locked fact is exact-matched, sibling-matched, or a "
              "human-verified pin.")
    else:
        print("FAIL -- unadjudicated drift between locked_facts.json and the RAG index.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
