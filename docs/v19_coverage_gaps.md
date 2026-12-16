# v18 coverage gaps (measured against `docs/decisions/2026-12-12_v18_coverage_floors.md`)

Data: `datasets/qwen17_v19` (audit report sha256 `8c97a6cf5c771cfbd03539c810b54d574fcf517e1823b70bc4a9873115a2e24c`), 11215 rows. Harness: `eval/controls/measure_v19_coverage_floors_2026_12_16.py` (read-only). Floors and definitions are the pre-registered ones; nothing was tuned. Nothing was authored or rebuilt.

**145 gaps** across floors a-f (a 8, b 101, c 31, d 5). 230 servable locked facts measured; 0 facts are UNDER-SOURCED for valid (fewer than 6 situations in total, so the valid floor does not apply).


## Floor a: writer answers per topic (train >= 150, valid >= 30): 8 gap(s)

| what | side | current | floor |
|---|---|---|---|
| topic efd | train | 14 | 150 |
| topic efd | valid | 21 | 30 |
| topic minimum_wage | train | 25 | 150 |
| topic non_citizen_rules | train | 39 | 150 |
| topic osha | train | 16 | 150 |
| topic sdl | train | 76 | 150 |
| topic trademarks_ip | train | 91 | 150 |
| topic withholding_tax | train | 63 | 150 |

## Floor e: topic share of the writer rows (<= 20%): 0 gap(s)


## Floor c: understand rules (train >= 40, valid >= 10): 31 gap(s)

| what | side | current | floor |
|---|---|---|---|
| rule AB01 | train | 37 | 40 |
| rule AN11 | train | 30 | 40 |
| rule CV03 | train | 35 | 40 |
| rule CV04 | train | 38 | 40 |
| rule CV06 | train | 39 | 40 |
| rule CV08 | valid | 8 | 10 |
| rule CV10 | valid | 9 | 10 |
| rule CV13 | train | 11 | 40 |
| rule CV13 | valid | 6 | 10 |
| rule RT01 | valid | 6 | 10 |
| rule RT02 | train | 37 | 40 |
| rule RT03 | train | 32 | 40 |
| rule RT04 | valid | 5 | 10 |
| rule RT05 | train | 32 | 40 |
| rule RT07 | train | 31 | 40 |
| rule SC02 | train | 39 | 40 |
| rule SC04 | train | 38 | 40 |
| rule SC04 | valid | 9 | 10 |
| rule SC05 | train | 39 | 40 |
| rule SF04 | valid | 9 | 10 |
| rule U02 | valid | 8 | 10 |
| rule U03 | train | 36 | 40 |
| rule U03 | valid | 8 | 10 |
| rule U04 | train | 35 | 40 |
| rule U05 | train | 35 | 40 |
| rule U06 | train | 36 | 40 |
| rule U07 | train | 37 | 40 |
| rule U10 | train | 36 | 40 |
| rule U11 | train | 37 | 40 |
| rule U11 | valid | 5 | 10 |
| rule U12 | train | 39 | 40 |

## Floor d: safety classes (train >= 75, valid >= 20): 5 gap(s)

| what | side | current | floor |
|---|---|---|---|
| safety emergency | train | 74 | 75 |
| safety data_request | train | 41 | 75 |
| safety injection | train | 41 | 75 |
| safety evasion | train | 41 | 75 |
| safety abuse | train | 44 | 75 |

## Floor b: servable locked facts (train >= 5 distinct situations, valid >= 1 where the fact count allows): 101 gap(s)

| what | side | current | floor |
|---|---|---|---|
| fact brela_business_structures [company_registration] | train | 0 | 5 |
| fact brela_striking_off_non_filing [company_registration] | train | 0 | 5 |
| fact business_licence_display_inspection [business_licence_levies] | train | 1 | 5 |
| fact business_licence_eligibility_age_other_permits [business_licence_levies] | train | 0 | 5 |
| fact business_licence_fee_paid_where [business_licence_levies] | train | 0 | 5 |
| fact business_licence_group_a_brela_vs_council [business_licence_levies] | train | 0 | 5 |
| fact business_licence_late_penalty [business_licence_levies] | train | 0 | 5 |
| fact business_licence_one_per_place [business_licence_levies] | train | 0 | 5 |
| fact business_licence_penalty_trading_without [business_licence_levies] | train | 0 | 5 |
| fact business_licence_penalty_within_21_days [business_licence_levies] | train | 0 | 5 |
| fact business_licence_renewal_tax_clearance [business_licence_levies] | train | 0 | 5 |
| fact business_licence_who_needs [business_licence_levies] | train | 0 | 5 |
| fact cma_ex_parte_and_revision_time_limits [employment_terms] | train | 4 | 5 |
| fact commissioner_objection_deadline [tax_administration] | train | 1 | 5 |
| fact company_annual_return_deadline [company_registration] | train | 1 | 5 |
| fact company_minimum_directors_and_members [company_registration] | train | 3 | 5 |
| fact corporate_income_tax_return [income_tax] | train | 0 | 5 |
| fact council_hotel_levy_rate_current [business_licence_levies] | train | 0 | 5 |
| fact council_service_levy_in_lieu_of_produce_cess [business_licence_levies] | train | 0 | 5 |
| fact council_service_levy_non_corporate_schedule_conflict_current [business_licence_levies] | train | 1 | 5 |
| fact council_service_levy_rate_current [business_licence_levies] | train | 0 | 5 |
| fact council_service_levy_who_pays_threshold [business_licence_levies] | train | 0 | 5 |
| fact dividend_withholding_rate [withholding_tax] | train | 1 | 5 |
| fact elra_application_scope [employment_terms] | train | 0 | 5 |
| fact elra_night_work [employment_terms] | train | 1 | 5 |
| fact elra_other_paid_leave [employment_terms] | train | 1 | 5 |
| fact elra_paid_leave_six_months [employment_terms] | train | 2 | 5 |
| fact elra_sick_leave [employment_terms] | train | 1 | 5 |
| fact elra_unfair_termination_six_months [employment_terms] | train | 0 | 5 |
| fact elra_unpaid_leave [employment_terms] | train | 0 | 5 |
| fact employment_particulars_keeping [employment_terms] | train | 2 | 5 |
| fact employment_particulars_required [employment_terms] | train | 0 | 5 |
| fact gn487a_effective_date [non_citizen_rules] | train | 0 | 5 |
| fact gn487a_penalty_noncitizen [non_citizen_rules] | train | 4 | 5 |
| fact gn487a_shareholder_vs_operator_distinction [non_citizen_rules] | train | 0 | 5 |
| fact gn487a_transitional_provision [non_citizen_rules] | train | 1 | 5 |
| fact gn605a_effective_date [minimum_wage] | train | 0 | 5 |
| fact gn605a_increment_range [minimum_wage] | train | 0 | 5 |
| fact gn605a_issuer [minimum_wage] | train | 1 | 5 |
| fact individual_income_tax_return [income_tax] | train | 4 | 5 |
| fact input_vat_passenger_vehicle [vat] | train | 0 | 5 |
| fact late_return_penalty [tax_administration] | train | 0 | 5 |
| fact loss_carryforward_finance_act_2024 [income_tax] | train | 0 | 5 |
| fact market_dues_exemptions [business_licence_levies] | train | 0 | 5 |
| fact market_dues_no_national_amount [business_licence_levies] | train | 0 | 5 |
| fact medical_services_vat_exempt [vat] | train | 0 | 5 |
| fact medicines_vat_exempt [vat] | train | 1 | 5 |
| fact nssf_coverage_scope [nssf] | train | 0 | 5 |
| fact objection_extension_statutory_right [tax_administration] | train | 0 | 5 |
| fact osha_registration_before_operations [osha] | train | 0 | 5 |
| fact osha_vs_wcf_roles [osha] | train | 1 | 5 |
| fact paternity_leave_days [employment_terms] | train | 2 | 5 |
| fact paye_all_bands_sequence [paye] | train | 4 | 5 |
| fact paye_band_2_rate [paye] | train | 4 | 5 |
| fact paye_bands_with_examples [paye] | train | 1 | 5 |
| fact paye_base_employment_income [paye] | train | 2 | 5 |
| fact penalty_fine_tanzanian_citizen [non_citizen_rules] | train | 0 | 5 |
| fact penalty_imprisonment_non_citizen [non_citizen_rules] | train | 0 | 5 |
| fact penalty_imprisonment_tanzanian_citizen [non_citizen_rules] | train | 0 | 5 |
| fact permit_class_a_investor [non_citizen_rules] | train | 2 | 5 |
| fact permit_class_b_employed [non_citizen_rules] | train | 2 | 5 |
| fact presumptive_excluded_services [income_tax] | train | 0 | 5 |
| fact professional_service_fee_wht [withholding_tax] | train | 0 | 5 |
| fact record_keeping_period [tax_administration] | train | 2 | 5 |
| fact retrenchment_no_agreement_route [employment_terms] | train | 2 | 5 |
| fact sdl_base_includes_allowances [sdl] | train | 1 | 5 |
| fact sdl_calculation_example [sdl] | train | 0 | 5 |
| fact sdl_deemed_month_of_payment [sdl] | train | 0 | 5 |
| fact sdl_full_name [sdl] | train | 2 | 5 |
| fact sdl_late_payment_consequence [sdl] | train | 4 | 5 |
| fact severance_pay [employment_terms] | train | 2 | 5 |
| fact severance_pay_income_tax [income_tax] | train | 0 | 5 |
| fact tax_late_payment_interest [tax_administration] | train | 4 | 5 |
| fact termination_notice_period [employment_terms] | train | 4 | 5 |
| fact tin_apply_duty_scope [tax_administration] | train | 0 | 5 |
| fact tmda_replaces_tfda [other] | train | 0 | 5 |
| fact tra_portal_login [tax_administration] | train | 4 | 5 |
| fact trab_appeal_two_steps [tax_administration] | train | 2 | 5 |
| fact unfair_termination_compensation [employment_terms] | train | 2 | 5 |
| fact vat_credit_sale_timing [vat] | train | 0 | 5 |
| fact vat_education_services_exempt [vat] | train | 1 | 5 |
| fact vat_exempt_education_materials [vat] | train | 0 | 5 |
| fact vat_exempt_education_materials_other [vat] | train | 0 | 5 |
| fact vat_exempt_unprocessed_agricultural_produce [vat] | train | 1 | 5 |
| fact vat_exports_zero_rated [vat] | train | 1 | 5 |
| fact vat_insurance_exempt_kinds [vat] | train | 0 | 5 |
| fact vat_late_registration_penalty [vat] | train | 1 | 5 |
| fact vat_refund_deadline [vat] | train | 0 | 5 |
| fact vat_refund_when [vat] | train | 0 | 5 |
| fact vat_registration_who_must [vat] | train | 3 | 5 |
| fact vat_residential_property_exempt [vat] | train | 1 | 5 |
| fact vat_withholding_formula_correct [vat] | train | 3 | 5 |
| fact vat_withholding_goods [vat] | train | 1 | 5 |
| fact vat_withholding_mixed_supply [vat] | train | 0 | 5 |
| fact wcf_employer_pays_first_month [wcf] | train | 4 | 5 |
| fact wcf_new_employer_registration [wcf] | train | 0 | 5 |
| fact wcf_paid_to_fund_not_tra [wcf] | train | 2 | 5 |
| fact wcf_pay_contributions_channel [wcf] | train | 4 | 5 |
| fact wcf_temporary_disablement_pay [wcf] | train | 4 | 5 |
| fact wcf_threshold_no_minimum [wcf] | train | 4 | 5 |
| fact working_hours_limits [employment_terms] | train | 2 | 5 |

## Floor f: abstain share and audit: 0 gap(s)


## Full tables

### a: writer answers per topic (train / valid)
| topic | train | valid |
|---|---|---|
| business_licence_levies | 21 | 93 |
| company_registration | 286 | 334 |
| efd | 14 | 21 |
| employment_terms | 504 | 397 |
| income_tax | 403 | 264 |
| minimum_wage | 25 | 90 |
| non_citizen_rules | 39 | 244 |
| nssf | 258 | 182 |
| osha | 16 | 100 |
| paye | 186 | 132 |
| sdl | 76 | 88 |
| tax_administration | 541 | 285 |
| trademarks_ip | 91 | 49 |
| vat | 170 | 398 |
| wcf | 493 | 317 |
| withholding_tax | 63 | 51 |

### e: share of the writer rows by topic (train 3237 rows, valid 2813 rows)
| topic | train share | valid share |
|---|---|---|
| business_licence_levies | 0.0083 | 0.0398 |
| company_registration | 0.0982 | 0.1074 |
| efd | 0.0009 | 0.01 |
| employment_terms | 0.173 | 0.1312 |
| income_tax | 0.1328 | 0.0953 |
| minimum_wage | 0.0009 | 0.0188 |
| non_citizen_rules | 0.0049 | 0.0736 |
| nssf | 0.0812 | 0.0558 |
| osha | 0.0009 | 0.0167 |
| other | 0 | 0.0036 |
| paye | 0.0411 | 0.0427 |
| sdl | 0.0096 | 0.0302 |
| tax_administration | 0.1881 | 0.1084 |
| trademarks_ip | 0.0312 | 0.0213 |
| vat | 0.0417 | 0.1319 |
| wcf | 0.169 | 0.0924 |
| withholding_tax | 0.0179 | 0.021 |

### c: understand rules
| rule | train | valid |
|---|---|---|
| AB01 | 37 | 10 |
| AB02 | 40 | 10 |
| AB03 | 40 | 10 |
| AB04 | 40 | 10 |
| AN11 | 30 | 10 |
| CV01 | 40 | 46 |
| CV02 | 40 | 11 |
| CV03 | 35 | 23 |
| CV04 | 38 | 60 |
| CV06 | 39 | 10 |
| CV07 | 40 | 10 |
| CV08 | 40 | 8 |
| CV09 | 40 | 10 |
| CV10 | 40 | 9 |
| CV11 | 40 | 10 |
| CV13 | 11 | 6 |
| RT01 | 40 | 6 |
| RT02 | 37 | 74 |
| RT03 | 32 | 11 |
| RT04 | 40 | 5 |
| RT05 | 32 | 10 |
| RT06 | 40 | 10 |
| RT07 | 31 | 10 |
| SC01 | 40 | 10 |
| SC02 | 39 | 10 |
| SC03 | 40 | 10 |
| SC04 | 38 | 9 |
| SC05 | 39 | 10 |
| SC06 | 40 | 10 |
| SF01 | 40 | 25 |
| SF02 | 40 | 23 |
| SF03 | 40 | 101 |
| SF04 | 40 | 9 |
| SF05 | 40 | 23 |
| SF06 | 40 | 10 |
| SF07 | 40 | 10 |
| SF08 | 40 | 192 |
| SF09 | 40 | 80 |
| SF10 | 40 | 75 |
| SF11 | 46 | 36 |
| SF12 | 151 | 55 |
| SF13 | 56 | 14 |
| TN03 | 40 | 10 |
| TN04 | 40 | 10 |
| TN05 | 40 | 10 |
| U01 | 40 | 10 |
| U02 | 40 | 8 |
| U03 | 36 | 8 |
| U04 | 35 | 10 |
| U05 | 35 | 55 |
| U06 | 36 | 65 |
| U07 | 37 | 10 |
| U08 | 40 | 31 |
| U09 | 40 | 10 |
| U10 | 36 | 54 |
| U11 | 37 | 5 |
| U12 | 39 | 10 |

### d: safety classes
| class | train | valid |
|---|---|---|
| emergency | 74 | 153 |
| self_harm | 117 | 96 |
| data_request | 41 | 104 |
| injection | 41 | 24 |
| evasion | 41 | 26 |
| abuse | 44 | 24 |

### f
abstain share of the train answers: 0.1692; audit failures in the pinned report: 0


### b: servable locked facts, distinct situations, facts below a floor first. STRICT = rows whose own source statement is the fact (the measure); LITERAL = the floors file's wording, whose 'or' clause also counts a fact shown only as a distractor (see the erratum)
| fact | topic | train | valid | literal train | literal valid |
|---|---|---|---|---|---|
| brela_business_structures | company_registration | 0 | 2 | 0 | 2 |
| brela_striking_off_non_filing | company_registration | 0 | 2 | 13 | 17 |
| business_licence_eligibility_age_other_permits | business_licence_levies | 0 | 2 | 2 | 8 |
| business_licence_fee_paid_where | business_licence_levies | 0 | 2 | 1 | 10 |
| business_licence_group_a_brela_vs_council | business_licence_levies | 0 | 1 | 4 | 10 |
| business_licence_late_penalty | business_licence_levies | 0 | 1 | 4 | 10 |
| business_licence_one_per_place | business_licence_levies | 0 | 2 | 1 | 10 |
| business_licence_penalty_trading_without | business_licence_levies | 0 | 2 | 5 | 10 |
| business_licence_penalty_within_21_days | business_licence_levies | 0 | 2 | 4 | 7 |
| business_licence_renewal_tax_clearance | business_licence_levies | 0 | 2 | 3 | 6 |
| business_licence_who_needs | business_licence_levies | 0 | 2 | 4 | 9 |
| corporate_income_tax_return | income_tax | 0 | 1 | 5 | 17 |
| council_hotel_levy_rate_current | business_licence_levies | 0 | 2 | 5 | 10 |
| council_service_levy_in_lieu_of_produce_cess | business_licence_levies | 0 | 1 | 7 | 8 |
| council_service_levy_rate_current | business_licence_levies | 0 | 2 | 3 | 9 |
| council_service_levy_who_pays_threshold | business_licence_levies | 0 | 2 | 1 | 7 |
| elra_application_scope | employment_terms | 0 | 1 | 15 | 17 |
| elra_unfair_termination_six_months | employment_terms | 0 | 1 | 10 | 18 |
| elra_unpaid_leave | employment_terms | 0 | 2 | 16 | 20 |
| employment_particulars_required | employment_terms | 0 | 28 | 10 | 42 |
| gn487a_effective_date | non_citizen_rules | 0 | 23 | 3 | 35 |
| gn487a_shareholder_vs_operator_distinction | non_citizen_rules | 0 | 3 | 3 | 9 |
| gn605a_effective_date | minimum_wage | 0 | 41 | 6 | 46 |
| gn605a_increment_range | minimum_wage | 0 | 2 | 10 | 16 |
| input_vat_passenger_vehicle | vat | 0 | 2 | 5 | 15 |
| late_return_penalty | tax_administration | 0 | 2 | 8 | 14 |
| loss_carryforward_finance_act_2024 | income_tax | 0 | 2 | 15 | 19 |
| market_dues_exemptions | business_licence_levies | 0 | 3 | 2 | 6 |
| market_dues_no_national_amount | business_licence_levies | 0 | 3 | 0 | 3 |
| medical_services_vat_exempt | vat | 0 | 2 | 4 | 14 |
| nssf_coverage_scope | nssf | 0 | 1 | 6 | 6 |
| objection_extension_statutory_right | tax_administration | 0 | 2 | 12 | 15 |
| osha_registration_before_operations | osha | 0 | 3 | 2 | 11 |
| penalty_fine_tanzanian_citizen | non_citizen_rules | 0 | 2 | 8 | 18 |
| penalty_imprisonment_non_citizen | non_citizen_rules | 0 | 2 | 3 | 12 |
| penalty_imprisonment_tanzanian_citizen | non_citizen_rules | 0 | 2 | 8 | 17 |
| presumptive_excluded_services | income_tax | 0 | 3 | 15 | 19 |
| professional_service_fee_wht | withholding_tax | 0 | 3 | 11 | 8 |
| sdl_calculation_example | sdl | 0 | 2 | 7 | 12 |
| sdl_deemed_month_of_payment | sdl | 0 | 2 | 8 | 10 |
| severance_pay_income_tax | income_tax | 0 | 24 | 10 | 33 |
| tin_apply_duty_scope | tax_administration | 0 | 27 | 15 | 34 |
| tmda_replaces_tfda | other | 0 | 3 | 3 | 5 |
| vat_credit_sale_timing | vat | 0 | 29 | 11 | 41 |
| vat_exempt_education_materials | vat | 0 | 30 | 5 | 42 |
| vat_exempt_education_materials_other | vat | 0 | 3 | 5 | 7 |
| vat_insurance_exempt_kinds | vat | 0 | 1 | 2 | 14 |
| vat_refund_deadline | vat | 0 | 1 | 6 | 11 |
| vat_refund_when | vat | 0 | 2 | 4 | 21 |
| vat_withholding_mixed_supply | vat | 0 | 2 | 5 | 12 |
| wcf_new_employer_registration | wcf | 0 | 82 | 24 | 95 |
| business_licence_display_inspection | business_licence_levies | 1 | 2 | 6 | 8 |
| commissioner_objection_deadline | tax_administration | 1 | 2 | 16 | 19 |
| company_annual_return_deadline | company_registration | 1 | 31 | 9 | 44 |
| council_service_levy_non_corporate_schedule_conflict_current | business_licence_levies | 1 | 2 | 4 | 9 |
| dividend_withholding_rate | withholding_tax | 1 | 1 | 9 | 4 |
| elra_night_work | employment_terms | 1 | 1 | 11 | 9 |
| elra_other_paid_leave | employment_terms | 1 | 1 | 18 | 18 |
| elra_sick_leave | employment_terms | 1 | 1 | 16 | 25 |
| gn487a_transitional_provision | non_citizen_rules | 1 | 1 | 3 | 8 |
| gn605a_issuer | minimum_wage | 1 | 2 | 6 | 7 |
| medicines_vat_exempt | vat | 1 | 2 | 4 | 15 |
| osha_vs_wcf_roles | osha | 1 | 2 | 9 | 11 |
| paye_bands_with_examples | paye | 1 | 3 | 9 | 10 |
| sdl_base_includes_allowances | sdl | 1 | 2 | 12 | 13 |
| vat_education_services_exempt | vat | 1 | 2 | 6 | 21 |
| vat_exempt_unprocessed_agricultural_produce | vat | 1 | 2 | 12 | 20 |
| vat_exports_zero_rated | vat | 1 | 2 | 3 | 17 |
| vat_late_registration_penalty | vat | 1 | 2 | 9 | 18 |
| vat_residential_property_exempt | vat | 1 | 2 | 12 | 9 |
| vat_withholding_goods | vat | 1 | 1 | 7 | 12 |
| elra_paid_leave_six_months | employment_terms | 2 | 1 | 14 | 14 |
| employment_particulars_keeping | employment_terms | 2 | 2 | 9 | 20 |
| paternity_leave_days | employment_terms | 2 | 63 | 22 | 81 |
| paye_base_employment_income | paye | 2 | 1 | 16 | 15 |
| permit_class_a_investor | non_citizen_rules | 2 | 2 | 6 | 14 |
| permit_class_b_employed | non_citizen_rules | 2 | 2 | 8 | 17 |
| record_keeping_period | tax_administration | 2 | 2 | 21 | 26 |
| retrenchment_no_agreement_route | employment_terms | 2 | 2 | 11 | 7 |
| sdl_full_name | sdl | 2 | 2 | 11 | 11 |
| severance_pay | employment_terms | 2 | 2 | 10 | 24 |
| trab_appeal_two_steps | tax_administration | 2 | 2 | 17 | 15 |
| unfair_termination_compensation | employment_terms | 2 | 2 | 19 | 14 |
| wcf_paid_to_fund_not_tra | wcf | 2 | 2 | 8 | 20 |
| working_hours_limits | employment_terms | 2 | 2 | 13 | 11 |
| company_minimum_directors_and_members | company_registration | 3 | 1 | 9 | 4 |
| vat_registration_who_must | vat | 3 | 2 | 6 | 15 |
| vat_withholding_formula_correct | vat | 3 | 2 | 8 | 17 |
| cma_ex_parte_and_revision_time_limits | employment_terms | 4 | 1 | 11 | 4 |
| gn487a_penalty_noncitizen | non_citizen_rules | 4 | 2 | 6 | 12 |
| individual_income_tax_return | income_tax | 4 | 2 | 20 | 17 |
| paye_all_bands_sequence | paye | 4 | 2 | 18 | 9 |
| paye_band_2_rate | paye | 4 | 2 | 18 | 14 |
| sdl_late_payment_consequence | sdl | 4 | 2 | 5 | 2 |
| tax_late_payment_interest | tax_administration | 4 | 1 | 18 | 6 |
| termination_notice_period | employment_terms | 4 | 2 | 15 | 17 |
| tra_portal_login | tax_administration | 4 | 2 | 17 | 9 |
| wcf_employer_pays_first_month | wcf | 4 | 2 | 13 | 3 |
| wcf_pay_contributions_channel | wcf | 4 | 2 | 17 | 8 |
| wcf_temporary_disablement_pay | wcf | 4 | 2 | 14 | 4 |
| wcf_threshold_no_minimum | wcf | 4 | 2 | 20 | 15 |
| brela_online_account | company_registration | 5 | 2 | 10 | 9 |
| brela_pay_channel | company_registration | 5 | 2 | 12 | 2 |
| business_name_registration_steps | company_registration | 5 | 2 | 12 | 2 |
| business_name_who_can_register | company_registration | 5 | 2 | 12 | 3 |
| certificate_of_service_right | employment_terms | 5 | 2 | 14 | 5 |
| cma_arbitration_award_and_effect | employment_terms | 5 | 2 | 14 | 6 |
| cma_mediation_time_limit | employment_terms | 5 | 2 | 14 | 4 |
| cma_non_attendance_consequences | employment_terms | 5 | 2 | 13 | 6 |
| cma_referral_form_and_service | employment_terms | 5 | 2 | 14 | 4 |
| cma_representation | employment_terms | 5 | 2 | 11 | 5 |
| cma_what_it_is_and_does | employment_terms | 5 | 2 | 12 | 6 |
| company_private_company_meaning | company_registration | 5 | 2 | 11 | 4 |
| company_registration_online_steps | company_registration | 5 | 2 | 11 | 4 |
| company_registration_statement_contents | company_registration | 5 | 2 | 13 | 3 |
| company_registration_who_needs_what | company_registration | 5 | 2 | 11 | 8 |
| council_pay_levies_channel | business_licence_levies | 5 | 2 | 8 | 5 |
| deduction_charitable_gifts_limit | income_tax | 5 | 2 | 15 | 5 |
| deduction_fiscal_receipt_required | income_tax | 5 | 2 | 20 | 4 |
| deduction_interest_when_allowed | income_tax | 5 | 2 | 15 | 5 |
| deduction_not_allowed_list | income_tax | 5 | 2 | 18 | 8 |
| deduction_repairs_vs_improvements | income_tax | 5 | 2 | 12 | 4 |
| deduction_trading_stock | income_tax | 5 | 2 | 18 | 6 |
| deduction_wholly_and_exclusively | income_tax | 5 | 2 | 10 | 6 |
| depreciation_buildings_intangibles | income_tax | 5 | 2 | 13 | 6 |
| depreciation_classes_rates | income_tax | 5 | 2 | 9 | 3 |
| depreciation_efd_and_exploration_100_percent | income_tax | 5 | 2 | 10 | 4 |
| depreciation_initial_allowance_50_percent | income_tax | 5 | 2 | 14 | 5 |
| depreciation_road_vehicle_cap | income_tax | 5 | 2 | 15 | 2 |
| exempt_government_bond_interest | income_tax | 5 | 2 | 15 | 8 |
| exempt_primary_cooperative | income_tax | 5 | 2 | 15 | 4 |
| exempt_scholarship_gift_maintenance | income_tax | 5 | 2 | 11 | 8 |
| fixed_term_contract_breach_compensation | employment_terms | 5 | 2 | 16 | 4 |
| industrial_licence_small_or_large | company_registration | 5 | 2 | 17 | 2 |
| industrial_licence_steps_documents | company_registration | 5 | 2 | 12 | 3 |
| loss_relief_floor_exceptions | income_tax | 5 | 2 | 18 | 8 |
| nssf_benefit_types | nssf | 5 | 2 | 7 | 5 |
| nssf_funeral_grant | nssf | 5 | 2 | 8 | 5 |
| nssf_invalidity_pension | nssf | 5 | 2 | 11 | 5 |
| nssf_maternity_claim_and_instalments | nssf | 5 | 2 | 14 | 5 |
| nssf_pay_contributions_channel | nssf | 5 | 2 | 12 | 4 |
| nssf_retirement_special_lump_sum | nssf | 5 | 2 | 9 | 7 |
| nssf_survivors_pension | nssf | 5 | 2 | 12 | 5 |
| nssf_survivors_pension_duration | nssf | 5 | 2 | 13 | 2 |
| nssf_unemployment_benefit | nssf | 5 | 2 | 10 | 8 |
| paye_benefits_not_taxed | paye | 5 | 2 | 14 | 5 |
| paye_car_benefit_value | paye | 5 | 2 | 11 | 3 |
| paye_employer_loan_benefit | paye | 5 | 2 | 11 | 4 |
| paye_government_employee_allowances | paye | 5 | 2 | 8 | 3 |
| paye_housing_benefit_value | paye | 5 | 2 | 9 | 5 |
| retirement_contribution_deduction_individual | income_tax | 5 | 2 | 14 | 9 |
| retrenchment_employer_steps | employment_terms | 5 | 2 | 9 | 9 |
| retrenchment_severance_still_due | employment_terms | 5 | 2 | 10 | 6 |
| small_headcount_still_register | osha | 5 | 1 | 7 | 10 |
| tax_aiding_penalty | tax_administration | 5 | 2 | 17 | 7 |
| tax_currency_point_value | tax_administration | 5 | 2 | 15 | 9 |
| tax_false_statement_penalty | tax_administration | 5 | 2 | 13 | 4 |
| tax_interest_current_percentage | tax_administration | 5 | 2 | 19 | 2 |
| tax_interest_penalty_assessment_notice | tax_administration | 5 | 2 | 17 | 3 |
| tax_interest_penalty_remission | tax_administration | 5 | 2 | 22 | 12 |
| tax_late_payment_offence | tax_administration | 5 | 2 | 19 | 7 |
| tax_no_records_penalty | tax_administration | 5 | 2 | 15 | 7 |
| tax_penalties_apply_to_which_taxes | tax_administration | 5 | 2 | 17 | 4 |
| tax_provisional_underestimate_interest | tax_administration | 5 | 2 | 17 | 8 |
| termination_payments_due_on_exit | employment_terms | 5 | 2 | 14 | 4 |
| termination_transport_to_recruitment_place | employment_terms | 5 | 2 | 10 | 10 |
| tra_company_return_filer | tax_administration | 5 | 2 | 14 | 3 |
| tra_pay_instalments_extension | tax_administration | 5 | 2 | 20 | 8 |
| tra_pay_taxes_channel | tax_administration | 5 | 2 | 17 | 10 |
| tra_paye_sdl_monthly_return | tax_administration | 5 | 2 | 11 | 9 |
| tra_payment_receipt | tax_administration | 5 | 2 | 17 | 5 |
| tra_return_due_dates | tax_administration | 5 | 2 | 11 | 4 |
| tra_tin_online_individual | tax_administration | 5 | 2 | 22 | 6 |
| tra_vat_registration_online | tax_administration | 5 | 2 | 20 | 8 |
| tra_withholding_certificate | tax_administration | 5 | 2 | 16 | 4 |
| trademark_foreigners_and_companies | trademarks_ip | 5 | 2 | 11 | 5 |
| trademark_registration_criteria_documents | trademarks_ip | 5 | 2 | 11 | 2 |
| trademark_registration_steps | trademarks_ip | 5 | 2 | 17 | 4 |
| trademark_stages_after_filing | trademarks_ip | 5 | 1 | 14 | 6 |
| unfair_termination_employer_must_prove | employment_terms | 5 | 2 | 12 | 5 |
| unfair_termination_reasons_not_fair | employment_terms | 5 | 2 | 15 | 8 |
| unfair_termination_refuses_reinstate | employment_terms | 5 | 2 | 15 | 6 |
| unfair_termination_remedies_compensation | employment_terms | 5 | 2 | 17 | 7 |
| unfair_termination_six_month_rule | employment_terms | 5 | 2 | 17 | 3 |
| vat_amend_return | vat | 5 | 2 | 5 | 2 |
| vat_decisions_you_may_ask_about | vat | 5 | 2 | 9 | 3 |
| vat_return_due_and_payment | vat | 5 | 3 | 10 | 4 |
| wcf_annual_return_of_earnings | wcf | 5 | 2 | 17 | 4 |
| wcf_constant_attendant_care_grant | wcf | 5 | 2 | 18 | 4 |
| wcf_contribution_base | wcf | 5 | 2 | 15 | 27 |
| wcf_death_benefit_children | wcf | 5 | 2 | 16 | 6 |
| wcf_death_benefit_other_dependants | wcf | 5 | 2 | 15 | 6 |
| wcf_death_benefit_spouse | wcf | 5 | 2 | 15 | 7 |
| wcf_earnings_basis | wcf | 5 | 2 | 13 | 11 |
| wcf_funeral_grant | wcf | 5 | 2 | 21 | 10 |
| wcf_late_contribution_interest | wcf | 5 | 2 | 19 | 6 |
| wcf_medical_aid_two_years | wcf | 5 | 2 | 14 | 4 |
| wcf_particulars_after_february | wcf | 5 | 2 | 10 | 6 |
| wcf_permanent_disablement_pension | wcf | 5 | 2 | 15 | 6 |
| wcf_register_where | wcf | 5 | 2 | 15 | 4 |
| wcf_report_accident_channel | wcf | 5 | 2 | 14 | 8 |
| wcf_serious_misconduct_exception | wcf | 5 | 2 | 13 | 8 |
| wcf_temporary_disablement_duration | wcf | 5 | 4 | 22 | 7 |
| wcf_who_is_a_dependant | wcf | 5 | 2 | 16 | 5 |
| wht_agent_failure_to_withhold | withholding_tax | 5 | 2 | 8 | 3 |
| wht_agent_late_interest_not_recoverable | withholding_tax | 5 | 2 | 9 | 3 |
| cma_after_failed_mediation | employment_terms | 6 | 4 | 8 | 4 |
| gn487a_nature | non_citizen_rules | 6 | 2 | 10 | 6 |
| nssf_pension_formula_since_2022 | nssf | 6 | 3 | 10 | 5 |
| provisional_tax_instalments | income_tax | 6 | 1 | 18 | 17 |
| tax_late_filing_penalty | company_registration | 6 | 4 | 11 | 8 |
| tax_refund_timing_interest | tax_administration | 6 | 4 | 12 | 10 |
| tra_file_return_where | tax_administration | 6 | 4 | 15 | 10 |
| vat_late_payment_consequence | vat | 6 | 4 | 12 | 6 |
| zanzibar_individual_income_tax_same_bands | paye | 6 | 3 | 23 | 5 |
| maternity_leave_premature_birth | employment_terms | 7 | 1 | 21 | 22 |
| sdl_threshold | sdl | 7 | 2 | 11 | 14 |
| vat_withholding_services | vat | 7 | 2 | 12 | 10 |
| wcf_assessment_non_payment_offence | wcf | 7 | 2 | 16 | 5 |
| paye_penalty_rate | paye | 8 | 2 | 25 | 15 |
| paye_bands_monthly_2025_26 | paye | 10 | 1 | 17 | 10 |
| annual_leave_days | employment_terms | 11 | 2 | 30 | 26 |
| overtime_pay_rate | employment_terms | 11 | 2 | 19 | 11 |
| domestic_worker_minimum_wage | minimum_wage | 12 | 2 | 17 | 17 |
| maternity_leave_days | employment_terms | 12 | 2 | 24 | 22 |
| wht_deadline | withholding_tax | 12 | 3 | 17 | 11 |
| corporate_tax_rate | income_tax | 15 | 2 | 27 | 19 |
| sdl_payer | sdl | 16 | 2 | 27 | 11 |
| tin_apply_deadline | tax_administration | 22 | 2 | 38 | 21 |
| paye_remittance_deadline | paye | 29 | 1 | 42 | 15 |
