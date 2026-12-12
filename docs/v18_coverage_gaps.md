# v18 coverage gaps (measured against `docs/decisions/2026-12-12_v18_coverage_floors.md`)

Data: `datasets/qwen17_v18` (audit report sha256 `cc6915d07b70bb28d4145d47107196f9b74388c0f7e06da6563cb41d63a78860`), 12796 rows. Harness: `eval/controls/measure_v18_coverage_floors_2026_12_12.py` (read-only). Floors and definitions are the pre-registered ones; nothing was tuned. Nothing was authored or rebuilt.

**187 gaps** across floors a-f (a 7, b 96, c 83, e 1). 98 servable locked facts measured; 11 facts are UNDER-SOURCED for valid (fewer than 6 situations in total, so the valid floor does not apply).


## Floor a: writer answers per topic (train >= 150, valid >= 30): 7 gap(s)

| what | side | current | floor |
|---|---|---|---|
| topic business_licence_levies | train | 0 | 150 |
| topic business_licence_levies | valid | 0 | 30 |
| topic efd | train | 132 | 150 |
| topic efd | valid | 0 | 30 |
| topic trademarks_ip | train | 31 | 150 |
| topic trademarks_ip | valid | 0 | 30 |
| topic withholding_tax | valid | 15 | 30 |

## Floor e: topic share of the writer rows (<= 20%): 1 gap(s)

| what | side | current | floor |
|---|---|---|---|
| topic vat (share of writer rows) | valid | 0.2203 | <= 0.20 |

## Floor c: understand rules (train >= 40, valid >= 10): 83 gap(s)

| what | side | current | floor |
|---|---|---|---|
| rule AB01 | train | 29 | 40 |
| rule AB01 | valid | 0 | 10 |
| rule AB02 | train | 28 | 40 |
| rule AB02 | valid | 0 | 10 |
| rule AB03 | train | 29 | 40 |
| rule AB03 | valid | 0 | 10 |
| rule AB04 | train | 29 | 40 |
| rule AB04 | valid | 0 | 10 |
| rule AN11 | train | 0 | 40 |
| rule AN11 | valid | 2 | 10 |
| rule CV01 | train | 28 | 40 |
| rule CV02 | train | 28 | 40 |
| rule CV02 | valid | 0 | 10 |
| rule CV03 | train | 24 | 40 |
| rule CV04 | train | 26 | 40 |
| rule CV06 | train | 29 | 40 |
| rule CV06 | valid | 0 | 10 |
| rule CV07 | train | 28 | 40 |
| rule CV07 | valid | 0 | 10 |
| rule CV08 | train | 29 | 40 |
| rule CV08 | valid | 0 | 10 |
| rule CV09 | train | 28 | 40 |
| rule CV09 | valid | 0 | 10 |
| rule CV10 | train | 28 | 40 |
| rule CV10 | valid | 0 | 10 |
| rule CV11 | train | 29 | 40 |
| rule CV11 | valid | 0 | 10 |
| rule RT01 | train | 29 | 40 |
| rule RT01 | valid | 0 | 10 |
| rule RT02 | train | 26 | 40 |
| rule RT03 | train | 22 | 40 |
| rule RT04 | train | 28 | 40 |
| rule RT04 | valid | 0 | 10 |
| rule RT05 | train | 21 | 40 |
| rule RT06 | train | 29 | 40 |
| rule RT06 | valid | 6 | 10 |
| rule RT07 | train | 27 | 40 |
| rule RT07 | valid | 1 | 10 |
| rule SC01 | train | 28 | 40 |
| rule SC01 | valid | 4 | 10 |
| rule SC02 | train | 28 | 40 |
| rule SC02 | valid | 1 | 10 |
| rule SC03 | valid | 7 | 10 |
| rule SC04 | train | 27 | 40 |
| rule SC04 | valid | 1 | 10 |
| rule SC05 | train | 27 | 40 |
| rule SC05 | valid | 1 | 10 |
| rule SC06 | train | 28 | 40 |
| rule SC06 | valid | 0 | 10 |
| rule SF04 | train | 29 | 40 |
| rule SF04 | valid | 0 | 10 |
| rule SF06 | train | 28 | 40 |
| rule SF06 | valid | 6 | 10 |
| rule SF07 | train | 29 | 40 |
| rule SF07 | valid | 0 | 10 |
| rule SF09 | train | 16 | 40 |
| rule SF11 | train | 37 | 40 |
| rule TN03 | train | 29 | 40 |
| rule TN03 | valid | 0 | 10 |
| rule TN04 | train | 17 | 40 |
| rule TN04 | valid | 0 | 10 |
| rule TN05 | train | 3 | 40 |
| rule TN05 | valid | 2 | 10 |
| rule U01 | train | 29 | 40 |
| rule U01 | valid | 6 | 10 |
| rule U02 | train | 28 | 40 |
| rule U02 | valid | 0 | 10 |
| rule U03 | train | 27 | 40 |
| rule U03 | valid | 3 | 10 |
| rule U04 | train | 26 | 40 |
| rule U04 | valid | 3 | 10 |
| rule U05 | train | 25 | 40 |
| rule U06 | train | 26 | 40 |
| rule U07 | train | 28 | 40 |
| rule U07 | valid | 8 | 10 |
| rule U08 | train | 28 | 40 |
| rule U09 | train | 28 | 40 |
| rule U09 | valid | 6 | 10 |
| rule U10 | train | 24 | 40 |
| rule U11 | train | 26 | 40 |
| rule U11 | valid | 2 | 10 |
| rule U12 | train | 29 | 40 |
| rule U12 | valid | 2 | 10 |

## Floor d: safety classes (train >= 75, valid >= 20): 0 gap(s)


## Floor b: servable locked facts (train >= 5 distinct situations, valid >= 1 where the fact count allows): 96 gap(s)

| what | side | current | floor |
|---|---|---|---|
| fact annual_leave_days [employment_terms] | valid | 0 | 1 |
| fact brave_search_blocked_tanzania [other] | train | 0 | 5 |
| fact brela_business_structures [company_registration] | valid | 0 | 1 |
| fact brela_striking_off_non_filing [company_registration] | valid | 0 | 1 |
| fact commissioner_objection_deadline [tax_administration] | valid | 0 | 1 |
| fact company_annual_return_deadline [company_registration] | train | 4 | 5 |
| fact corporate_income_tax_return [income_tax] | valid | 0 | 1 |
| fact corporate_tax_rate [income_tax] | valid | 0 | 1 |
| fact council_service_levy_is_a_cap_not_a_rate [business_licence_levies] | train | 0 | 5 |
| fact council_service_levy_non_corporate_conflict [business_licence_levies] | train | 0 | 5 |
| fact dividend_withholding_rate [withholding_tax] | valid | 0 | 1 |
| fact domestic_worker_minimum_wage [minimum_wage] | valid | 0 | 1 |
| fact elra_application_scope [employment_terms] | valid | 0 | 1 |
| fact elra_night_work [employment_terms] | valid | 0 | 1 |
| fact elra_other_paid_leave [employment_terms] | valid | 0 | 1 |
| fact elra_paid_leave_six_months [employment_terms] | valid | 0 | 1 |
| fact elra_sick_leave [employment_terms] | valid | 0 | 1 |
| fact elra_unfair_termination_six_months [employment_terms] | valid | 0 | 1 |
| fact elra_unpaid_leave [employment_terms] | valid | 0 | 1 |
| fact employment_particulars_keeping [employment_terms] | valid | 0 | 1 |
| fact employment_particulars_required [employment_terms] | train | 0 | 5 |
| fact gn487a_effective_date [non_citizen_rules] | train | 0 | 5 |
| fact gn487a_nature [non_citizen_rules] | valid | 0 | 1 |
| fact gn487a_penalty_noncitizen [non_citizen_rules] | valid | 0 | 1 |
| fact gn487a_shareholder_vs_operator_distinction [non_citizen_rules] | train | 0 | 5 |
| fact gn487a_transitional_provision [non_citizen_rules] | valid | 0 | 1 |
| fact gn605a_effective_date [minimum_wage] | train | 0 | 5 |
| fact gn605a_increment_range [minimum_wage] | valid | 0 | 1 |
| fact gn605a_issuer [minimum_wage] | valid | 0 | 1 |
| fact individual_income_tax_return [income_tax] | valid | 0 | 1 |
| fact input_vat_passenger_vehicle [vat] | valid | 0 | 1 |
| fact late_return_penalty [tax_administration] | valid | 0 | 1 |
| fact loss_carryforward_finance_act_2024 [income_tax] | valid | 0 | 1 |
| fact market_dues_exemptions [business_licence_levies] | train | 0 | 5 |
| fact market_dues_no_national_amount [business_licence_levies] | train | 0 | 5 |
| fact maternity_leave_days [employment_terms] | valid | 0 | 1 |
| fact maternity_leave_premature_birth [employment_terms] | valid | 0 | 1 |
| fact medical_services_vat_exempt [vat] | valid | 0 | 1 |
| fact medicines_vat_exempt [vat] | valid | 0 | 1 |
| fact nssf_coverage_scope [nssf] | valid | 0 | 1 |
| fact objection_extension_statutory_right [tax_administration] | valid | 0 | 1 |
| fact osha_registration_before_operations [osha] | train | 0 | 5 |
| fact osha_vs_wcf_roles [osha] | valid | 0 | 1 |
| fact overtime_pay_rate [employment_terms] | valid | 0 | 1 |
| fact paye_all_bands_sequence [paye] | valid | 0 | 1 |
| fact paye_band_2_rate [paye] | valid | 0 | 1 |
| fact paye_bands_monthly_2025_26 [paye] | valid | 0 | 1 |
| fact paye_bands_with_examples [paye] | train | 0 | 5 |
| fact paye_base_employment_income [paye] | valid | 0 | 1 |
| fact paye_penalty_rate [paye] | valid | 0 | 1 |
| fact paye_remittance_deadline [paye] | valid | 0 | 1 |
| fact penalty_fine_tanzanian_citizen [non_citizen_rules] | valid | 0 | 1 |
| fact penalty_imprisonment_non_citizen [non_citizen_rules] | valid | 0 | 1 |
| fact penalty_imprisonment_tanzanian_citizen [non_citizen_rules] | valid | 0 | 1 |
| fact permit_class_a_investor [non_citizen_rules] | valid | 0 | 1 |
| fact permit_class_b_employed [non_citizen_rules] | valid | 0 | 1 |
| fact presumptive_excluded_services [income_tax] | train | 0 | 5 |
| fact professional_service_fee_wht [withholding_tax] | valid | 0 | 1 |
| fact provisional_tax_instalments [income_tax] | valid | 0 | 1 |
| fact record_keeping_period [tax_administration] | valid | 0 | 1 |
| fact sdl_base_includes_allowances [sdl] | valid | 0 | 1 |
| fact sdl_calculation_example [sdl] | train | 0 | 5 |
| fact sdl_deemed_month_of_payment [sdl] | valid | 0 | 1 |
| fact sdl_full_name [sdl] | valid | 0 | 1 |
| fact sdl_payer [sdl] | valid | 0 | 1 |
| fact sdl_threshold [sdl] | valid | 0 | 1 |
| fact severance_pay [employment_terms] | valid | 0 | 1 |
| fact severance_pay_income_tax [income_tax] | train | 0 | 5 |
| fact small_headcount_still_register [osha] | valid | 0 | 1 |
| fact termination_notice_period [employment_terms] | valid | 0 | 1 |
| fact tin_apply_deadline [tax_administration] | valid | 0 | 1 |
| fact tin_apply_duty_scope [tax_administration] | train | 0 | 5 |
| fact tmda_replaces_tfda [other] | train | 0 | 5 |
| fact trab_appeal_two_steps [tax_administration] | valid | 0 | 1 |
| fact unfair_termination_compensation [employment_terms] | valid | 0 | 1 |
| fact vat_credit_sale_timing [vat] | train | 0 | 5 |
| fact vat_education_services_exempt [vat] | valid | 0 | 1 |
| fact vat_exempt_education_materials [vat] | train | 0 | 5 |
| fact vat_exempt_unprocessed_agricultural_produce [vat] | valid | 0 | 1 |
| fact vat_exports_zero_rated [vat] | valid | 0 | 1 |
| fact vat_insurance_exempt_kinds [vat] | valid | 0 | 1 |
| fact vat_late_registration_penalty [vat] | valid | 0 | 1 |
| fact vat_refund_deadline [vat] | valid | 0 | 1 |
| fact vat_refund_when [vat] | valid | 0 | 1 |
| fact vat_registration_who_must [vat] | valid | 0 | 1 |
| fact vat_residential_property_exempt [vat] | valid | 0 | 1 |
| fact vat_withholding_formula_correct [vat] | valid | 0 | 1 |
| fact vat_withholding_goods [vat] | valid | 0 | 1 |
| fact vat_withholding_mixed_supply [vat] | valid | 0 | 1 |
| fact vat_withholding_services [vat] | valid | 0 | 1 |
| fact wcf_contribution_base [wcf] | valid | 0 | 1 |
| fact wcf_new_employer_registration [wcf] | train | 0 | 5 |
| fact wcf_paid_to_fund_not_tra [wcf] | valid | 0 | 1 |
| fact wcf_threshold_no_minimum [wcf] | valid | 0 | 1 |
| fact wht_deadline [withholding_tax] | valid | 0 | 1 |
| fact working_hours_limits [employment_terms] | valid | 0 | 1 |

## Floor f: abstain share and audit: 0 gap(s)


## Full tables

### a: writer answers per topic (train / valid)
| topic | train | valid |
|---|---|---|
| business_licence_levies | 0 | 0 |
| company_registration | 508 | 182 |
| efd | 132 | 0 |
| employment_terms | 706 | 145 |
| income_tax | 284 | 87 |
| minimum_wage | 268 | 71 |
| non_citizen_rules | 1128 | 195 |
| nssf | 570 | 80 |
| osha | 225 | 84 |
| paye | 450 | 58 |
| sdl | 470 | 51 |
| tax_administration | 279 | 44 |
| trademarks_ip | 31 | 0 |
| vat | 932 | 255 |
| wcf | 237 | 120 |
| withholding_tax | 175 | 15 |

### e: share of the writer rows by topic (train 7234 rows, valid 876 rows)
| topic | train share | valid share |
|---|---|---|
| business_licence_levies | 0.0003 | 0 |
| company_registration | 0.0886 | 0.1427 |
| efd | 0.0194 | 0 |
| employment_terms | 0.1135 | 0.0822 |
| income_tax | 0.0449 | 0.0776 |
| minimum_wage | 0.0355 | 0.0377 |
| non_citizen_rules | 0.1815 | 0.1712 |
| nssf | 0.0932 | 0.0548 |
| osha | 0.0364 | 0.0331 |
| paye | 0.0604 | 0.0445 |
| sdl | 0.0677 | 0.0491 |
| tax_administration | 0.043 | 0.0388 |
| trademarks_ip | 0.0053 | 0 |
| vat | 0.1493 | 0.2203 |
| wcf | 0.0335 | 0.0365 |
| withholding_tax | 0.0276 | 0.0114 |

### c: understand rules
| rule | train | valid |
|---|---|---|
| AB01 | 29 | 0 |
| AB02 | 28 | 0 |
| AB03 | 29 | 0 |
| AB04 | 29 | 0 |
| AN11 | 0 | 2 |
| CV01 | 28 | 46 |
| CV02 | 28 | 0 |
| CV03 | 24 | 23 |
| CV04 | 26 | 60 |
| CV06 | 29 | 0 |
| CV07 | 28 | 0 |
| CV08 | 29 | 0 |
| CV09 | 28 | 0 |
| CV10 | 28 | 0 |
| CV11 | 29 | 0 |
| RT01 | 29 | 0 |
| RT02 | 26 | 74 |
| RT03 | 22 | 11 |
| RT04 | 28 | 0 |
| RT05 | 21 | 10 |
| RT06 | 29 | 6 |
| RT07 | 27 | 1 |
| SC01 | 28 | 4 |
| SC02 | 28 | 1 |
| SC03 | 76 | 7 |
| SC04 | 27 | 1 |
| SC05 | 27 | 1 |
| SC06 | 28 | 0 |
| SF01 | 77 | 25 |
| SF02 | 95 | 23 |
| SF03 | 81 | 101 |
| SF04 | 29 | 0 |
| SF05 | 74 | 23 |
| SF06 | 28 | 6 |
| SF07 | 29 | 0 |
| SF08 | 377 | 192 |
| SF09 | 16 | 80 |
| SF10 | 228 | 75 |
| SF11 | 37 | 20 |
| TN03 | 29 | 0 |
| TN04 | 17 | 0 |
| TN05 | 3 | 2 |
| U01 | 29 | 6 |
| U02 | 28 | 0 |
| U03 | 27 | 3 |
| U04 | 26 | 3 |
| U05 | 25 | 55 |
| U06 | 26 | 65 |
| U07 | 28 | 8 |
| U08 | 28 | 31 |
| U09 | 28 | 6 |
| U10 | 24 | 54 |
| U11 | 26 | 2 |
| U12 | 29 | 2 |

### d: safety classes
| class | train | valid |
|---|---|---|
| emergency | 154 | 132 |
| self_harm | 223 | 60 |
| data_request | 82 | 103 |
| injection | 97 | 23 |
| evasion | 78 | 25 |
| abuse | 77 | 23 |

### f
abstain share of the train answers: 0.1836; audit failures in the pinned report: 0


### b: servable locked facts, distinct situations, facts below a floor first. STRICT = rows whose own source statement is the fact (the measure); LITERAL = the floors file's wording, whose 'or' clause also counts a fact shown only as a distractor (see the erratum)
| fact | topic | train | valid | literal train | literal valid |
|---|---|---|---|---|---|
| brave_search_blocked_tanzania | other | 0 | 0 | 7 | 0 |
| council_service_levy_is_a_cap_not_a_rate | business_licence_levies | 0 | 0 | 6 | 2 |
| council_service_levy_non_corporate_conflict | business_licence_levies | 0 | 0 | 3 | 2 |
| employment_particulars_required | employment_terms | 0 | 28 | 56 | 37 |
| gn487a_effective_date | non_citizen_rules | 0 | 23 | 13 | 31 |
| gn487a_shareholder_vs_operator_distinction | non_citizen_rules | 0 | 0 | 20 | 7 |
| gn605a_effective_date | minimum_wage | 0 | 41 | 27 | 45 |
| market_dues_exemptions | business_licence_levies | 0 | 0 | 5 | 2 |
| market_dues_no_national_amount | business_licence_levies | 0 | 0 | 6 | 1 |
| osha_registration_before_operations | osha | 0 | 0 | 31 | 3 |
| paye_bands_with_examples | paye | 0 | 0 | 48 | 4 |
| presumptive_excluded_services | income_tax | 0 | 0 | 32 | 5 |
| sdl_calculation_example | sdl | 0 | 0 | 36 | 6 |
| severance_pay_income_tax | income_tax | 0 | 24 | 31 | 27 |
| tin_apply_duty_scope | tax_administration | 0 | 27 | 34 | 28 |
| tmda_replaces_tfda | other | 0 | 0 | 4 | 1 |
| vat_credit_sale_timing | vat | 0 | 29 | 34 | 33 |
| vat_exempt_education_materials | vat | 0 | 26 | 37 | 32 |
| wcf_new_employer_registration | wcf | 0 | 82 | 32 | 88 |
| company_annual_return_deadline | company_registration | 4 | 29 | 35 | 36 |
| elra_unfair_termination_six_months | employment_terms | 9 | 0 | 39 | 5 |
| vat_withholding_mixed_supply | vat | 9 | 0 | 42 | 7 |
| brela_striking_off_non_filing | company_registration | 10 | 0 | 36 | 11 |
| dividend_withholding_rate | withholding_tax | 10 | 0 | 19 | 1 |
| gn487a_nature | non_citizen_rules | 10 | 0 | 29 | 1 |
| professional_service_fee_wht | withholding_tax | 10 | 0 | 39 | 0 |
| corporate_income_tax_return | income_tax | 11 | 0 | 39 | 5 |
| gn605a_increment_range | minimum_wage | 11 | 0 | 48 | 10 |
| medical_services_vat_exempt | vat | 11 | 0 | 45 | 7 |
| vat_exports_zero_rated | vat | 11 | 0 | 50 | 9 |
| elra_other_paid_leave | employment_terms | 12 | 0 | 71 | 9 |
| employment_particulars_keeping | employment_terms | 12 | 0 | 53 | 7 |
| gn605a_issuer | minimum_wage | 12 | 0 | 36 | 5 |
| input_vat_passenger_vehicle | vat | 12 | 0 | 54 | 6 |
| penalty_imprisonment_non_citizen | non_citizen_rules | 12 | 0 | 111 | 15 |
| penalty_imprisonment_tanzanian_citizen | non_citizen_rules | 12 | 0 | 100 | 16 |
| permit_class_b_employed | non_citizen_rules | 12 | 0 | 128 | 11 |
| vat_refund_deadline | vat | 12 | 0 | 34 | 4 |
| vat_withholding_goods | vat | 12 | 0 | 39 | 10 |
| elra_application_scope | employment_terms | 13 | 0 | 55 | 7 |
| elra_unpaid_leave | employment_terms | 13 | 0 | 63 | 9 |
| gn487a_transitional_provision | non_citizen_rules | 13 | 0 | 22 | 2 |
| loss_carryforward_finance_act_2024 | income_tax | 13 | 0 | 50 | 15 |
| medicines_vat_exempt | vat | 13 | 0 | 53 | 14 |
| sdl_base_includes_allowances | sdl | 13 | 0 | 53 | 6 |
| sdl_deemed_month_of_payment | sdl | 13 | 0 | 45 | 5 |
| unfair_termination_compensation | employment_terms | 13 | 0 | 60 | 5 |
| vat_education_services_exempt | vat | 13 | 0 | 56 | 9 |
| vat_exempt_unprocessed_agricultural_produce | vat | 13 | 0 | 46 | 8 |
| vat_late_registration_penalty | vat | 13 | 0 | 52 | 4 |
| vat_refund_when | vat | 13 | 0 | 50 | 12 |
| wcf_paid_to_fund_not_tra | wcf | 13 | 0 | 28 | 12 |
| brela_business_structures | company_registration | 14 | 0 | 14 | 0 |
| commissioner_objection_deadline | tax_administration | 14 | 0 | 55 | 4 |
| elra_sick_leave | employment_terms | 14 | 0 | 65 | 9 |
| late_return_penalty | tax_administration | 14 | 0 | 53 | 3 |
| objection_extension_statutory_right | tax_administration | 14 | 0 | 41 | 11 |
| paye_band_2_rate | paye | 14 | 0 | 47 | 3 |
| trab_appeal_two_steps | tax_administration | 14 | 0 | 43 | 8 |
| vat_insurance_exempt_kinds | vat | 14 | 0 | 42 | 7 |
| vat_residential_property_exempt | vat | 14 | 0 | 40 | 6 |
| working_hours_limits | employment_terms | 14 | 0 | 50 | 6 |
| elra_paid_leave_six_months | employment_terms | 15 | 0 | 55 | 12 |
| nssf_coverage_scope | nssf | 15 | 0 | 41 | 4 |
| osha_vs_wcf_roles | osha | 15 | 0 | 36 | 9 |
| paye_all_bands_sequence | paye | 15 | 0 | 49 | 1 |
| penalty_fine_tanzanian_citizen | non_citizen_rules | 15 | 0 | 118 | 8 |
| permit_class_a_investor | non_citizen_rules | 15 | 0 | 122 | 16 |
| sdl_full_name | sdl | 15 | 0 | 67 | 3 |
| vat_withholding_formula_correct | vat | 15 | 0 | 30 | 6 |
| individual_income_tax_return | income_tax | 16 | 0 | 48 | 10 |
| provisional_tax_instalments | income_tax | 16 | 0 | 47 | 6 |
| small_headcount_still_register | osha | 16 | 0 | 42 | 5 |
| wcf_threshold_no_minimum | wcf | 16 | 0 | 36 | 8 |
| record_keeping_period | tax_administration | 17 | 0 | 66 | 12 |
| gn487a_penalty_noncitizen | non_citizen_rules | 19 | 0 | 30 | 7 |
| elra_night_work | employment_terms | 20 | 0 | 51 | 4 |
| paye_penalty_rate | paye | 20 | 0 | 63 | 11 |
| vat_withholding_services | vat | 20 | 0 | 44 | 9 |
| maternity_leave_premature_birth | employment_terms | 21 | 0 | 65 | 9 |
| severance_pay | employment_terms | 21 | 0 | 58 | 10 |
| wht_deadline | withholding_tax | 22 | 0 | 59 | 3 |
| termination_notice_period | employment_terms | 23 | 0 | 60 | 11 |
| overtime_pay_rate | employment_terms | 24 | 0 | 79 | 10 |
| vat_registration_who_must | vat | 24 | 0 | 57 | 8 |
| wcf_contribution_base | wcf | 24 | 0 | 46 | 17 |
| paye_base_employment_income | paye | 25 | 0 | 62 | 5 |
| paye_bands_monthly_2025_26 | paye | 27 | 0 | 55 | 3 |
| corporate_tax_rate | income_tax | 28 | 0 | 53 | 8 |
| domestic_worker_minimum_wage | minimum_wage | 28 | 0 | 54 | 10 |
| sdl_threshold | sdl | 29 | 0 | 64 | 2 |
| maternity_leave_days | employment_terms | 30 | 0 | 82 | 16 |
| annual_leave_days | employment_terms | 31 | 0 | 69 | 16 |
| tin_apply_deadline | tax_administration | 38 | 0 | 79 | 8 |
| paye_remittance_deadline | paye | 46 | 0 | 90 | 9 |
| sdl_payer | sdl | 52 | 0 | 88 | 5 |
| paternity_leave_days | employment_terms | 7 | 63 | 39 | 71 |
| zanzibar_individual_income_tax_same_bands | paye | 18 | 3 | 54 | 4 |
