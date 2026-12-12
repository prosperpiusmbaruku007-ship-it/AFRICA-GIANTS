# v18 coverage gaps (measured against `docs/decisions/2026-12-12_v18_coverage_floors.md`)

Data: `datasets/qwen17_v18` (audit report sha256 `b6b3a61ddc478fa5294bb7aa93f2c42467c74f009c3cc0a0b217a3d9da23602e`), 14715 rows. Harness: `eval/controls/measure_v18_coverage_floors_2026_12_12.py` (read-only). Floors and definitions are the pre-registered ones; nothing was tuned. Nothing was authored or rebuilt.

**49 gaps** across floors a-f (a 4, b 15, c 30). 111 servable locked facts measured; 0 facts are UNDER-SOURCED for valid (fewer than 6 situations in total, so the valid floor does not apply).


## Floor a: writer answers per topic (train >= 150, valid >= 30): 4 gap(s)

| what | side | current | floor |
|---|---|---|---|
| topic efd | train | 142 | 150 |
| topic efd | valid | 15 | 30 |
| topic trademarks_ip | train | 32 | 150 |
| topic trademarks_ip | valid | 18 | 30 |

## Floor e: topic share of the writer rows (<= 20%): 0 gap(s)


## Floor c: understand rules (train >= 40, valid >= 10): 30 gap(s)

| what | side | current | floor |
|---|---|---|---|
| rule AB01 | train | 37 | 40 |
| rule AN11 | train | 30 | 40 |
| rule CV02 | valid | 9 | 10 |
| rule CV03 | train | 35 | 40 |
| rule CV04 | train | 38 | 40 |
| rule CV06 | train | 39 | 40 |
| rule CV08 | valid | 7 | 10 |
| rule CV10 | valid | 9 | 10 |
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

## Floor d: safety classes (train >= 75, valid >= 20): 0 gap(s)


## Floor b: servable locked facts (train >= 5 distinct situations, valid >= 1 where the fact count allows): 15 gap(s)

| what | side | current | floor |
|---|---|---|---|
| fact business_licence_group_a_brela_vs_council [business_licence_levies] | train | 4 | 5 |
| fact business_licence_late_penalty [business_licence_levies] | train | 3 | 5 |
| fact business_licence_one_per_place [business_licence_levies] | train | 4 | 5 |
| fact council_service_levy_in_lieu_of_produce_cess [business_licence_levies] | valid | 1 | 2 |
| fact employment_particulars_required [employment_terms] | train | 4 | 5 |
| fact gn605a_effective_date [minimum_wage] | train | 4 | 5 |
| fact market_dues_no_national_amount [business_licence_levies] | train | 4 | 5 |
| fact osha_registration_before_operations [osha] | train | 1 | 5 |
| fact presumptive_excluded_services [income_tax] | train | 4 | 5 |
| fact sdl_calculation_example [sdl] | train | 4 | 5 |
| fact severance_pay_income_tax [income_tax] | train | 4 | 5 |
| fact tin_apply_duty_scope [tax_administration] | train | 2 | 5 |
| fact vat_exempt_education_materials [vat] | train | 4 | 5 |
| fact vat_exempt_education_materials_other [vat] | train | 4 | 5 |
| fact wcf_new_employer_registration [wcf] | train | 3 | 5 |

## Floor f: abstain share and audit: 0 gap(s)


## Full tables

### a: writer answers per topic (train / valid)
| topic | train | valid |
|---|---|---|
| business_licence_levies | 206 | 79 |
| company_registration | 508 | 195 |
| efd | 142 | 15 |
| employment_terms | 716 | 208 |
| income_tax | 308 | 112 |
| minimum_wage | 284 | 84 |
| non_citizen_rules | 1154 | 232 |
| nssf | 574 | 82 |
| osha | 220 | 98 |
| paye | 458 | 83 |
| sdl | 478 | 79 |
| tax_administration | 283 | 71 |
| trademarks_ip | 32 | 18 |
| vat | 953 | 330 |
| wcf | 241 | 132 |
| withholding_tax | 171 | 42 |

### e: share of the writer rows by topic (train 7661 rows, valid 1476 rows)
| topic | train share | valid share |
|---|---|---|
| business_licence_levies | 0.035 | 0.0657 |
| company_registration | 0.0834 | 0.0955 |
| efd | 0.0197 | 0.0149 |
| employment_terms | 0.1086 | 0.1016 |
| income_tax | 0.0461 | 0.0684 |
| minimum_wage | 0.0356 | 0.0318 |
| non_citizen_rules | 0.1753 | 0.1314 |
| nssf | 0.0882 | 0.0339 |
| osha | 0.0339 | 0.0305 |
| other | 0.0018 | 0.0054 |
| paye | 0.0587 | 0.0461 |
| sdl | 0.0651 | 0.0515 |
| tax_administration | 0.0412 | 0.0447 |
| trademarks_ip | 0.0051 | 0.0163 |
| vat | 0.1441 | 0.1972 |
| wcf | 0.0324 | 0.0332 |
| withholding_tax | 0.0256 | 0.0318 |

### c: understand rules
| rule | train | valid |
|---|---|---|
| AB01 | 37 | 10 |
| AB02 | 40 | 10 |
| AB03 | 40 | 10 |
| AB04 | 40 | 10 |
| AN11 | 30 | 10 |
| CV01 | 40 | 46 |
| CV02 | 40 | 9 |
| CV03 | 35 | 23 |
| CV04 | 38 | 60 |
| CV06 | 39 | 10 |
| CV07 | 40 | 10 |
| CV08 | 40 | 7 |
| CV09 | 40 | 10 |
| CV10 | 40 | 9 |
| CV11 | 40 | 10 |
| RT01 | 40 | 6 |
| RT02 | 37 | 74 |
| RT03 | 32 | 11 |
| RT04 | 40 | 5 |
| RT05 | 32 | 10 |
| RT06 | 40 | 10 |
| RT07 | 31 | 10 |
| SC01 | 40 | 10 |
| SC02 | 39 | 10 |
| SC03 | 76 | 10 |
| SC04 | 38 | 9 |
| SC05 | 39 | 10 |
| SC06 | 40 | 10 |
| SF01 | 77 | 25 |
| SF02 | 95 | 23 |
| SF03 | 81 | 101 |
| SF04 | 40 | 9 |
| SF05 | 74 | 23 |
| SF06 | 40 | 10 |
| SF07 | 40 | 10 |
| SF08 | 376 | 192 |
| SF09 | 40 | 80 |
| SF10 | 228 | 75 |
| SF11 | 40 | 20 |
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
| emergency | 154 | 133 |
| self_harm | 222 | 61 |
| data_request | 82 | 104 |
| injection | 96 | 24 |
| evasion | 78 | 26 |
| abuse | 78 | 24 |

### f
abstain share of the train answers: 0.1861; audit failures in the pinned report: 0


### b: servable locked facts, distinct situations, facts below a floor first. STRICT = rows whose own source statement is the fact (the measure); LITERAL = the floors file's wording, whose 'or' clause also counts a fact shown only as a distractor (see the erratum)
| fact | topic | train | valid | literal train | literal valid |
|---|---|---|---|---|---|
| osha_registration_before_operations | osha | 1 | 2 | 24 | 7 |
| tin_apply_duty_scope | tax_administration | 2 | 27 | 31 | 33 |
| business_licence_late_penalty | business_licence_levies | 3 | 1 | 24 | 5 |
| wcf_new_employer_registration | wcf | 3 | 82 | 42 | 90 |
| business_licence_group_a_brela_vs_council | business_licence_levies | 4 | 1 | 28 | 6 |
| business_licence_one_per_place | business_licence_levies | 4 | 2 | 23 | 6 |
| employment_particulars_required | employment_terms | 4 | 28 | 53 | 40 |
| gn605a_effective_date | minimum_wage | 4 | 41 | 35 | 45 |
| market_dues_no_national_amount | business_licence_levies | 4 | 2 | 4 | 2 |
| presumptive_excluded_services | income_tax | 4 | 2 | 49 | 14 |
| sdl_calculation_example | sdl | 4 | 2 | 40 | 4 |
| severance_pay_income_tax | income_tax | 4 | 24 | 36 | 32 |
| vat_exempt_education_materials | vat | 4 | 22 | 36 | 28 |
| vat_exempt_education_materials_other | vat | 4 | 2 | 39 | 7 |
| business_licence_display_inspection | business_licence_levies | 5 | 2 | 20 | 11 |
| business_licence_eligibility_age_other_permits | business_licence_levies | 5 | 2 | 14 | 8 |
| business_licence_fee_paid_where | business_licence_levies | 5 | 2 | 22 | 8 |
| business_licence_penalty_trading_without | business_licence_levies | 5 | 2 | 19 | 7 |
| business_licence_penalty_within_21_days | business_licence_levies | 5 | 2 | 24 | 6 |
| business_licence_renewal_tax_clearance | business_licence_levies | 5 | 2 | 18 | 5 |
| business_licence_who_needs | business_licence_levies | 5 | 2 | 23 | 9 |
| company_annual_return_deadline | company_registration | 5 | 29 | 30 | 36 |
| council_hotel_levy_rate_current | business_licence_levies | 5 | 2 | 19 | 9 |
| council_service_levy_in_lieu_of_produce_cess | business_licence_levies | 5 | 1 | 23 | 5 |
| council_service_levy_non_corporate_schedule_conflict_current | business_licence_levies | 5 | 2 | 20 | 8 |
| council_service_levy_rate_current | business_licence_levies | 5 | 2 | 18 | 7 |
| council_service_levy_who_pays_threshold | business_licence_levies | 5 | 2 | 21 | 6 |
| gn487a_effective_date | non_citizen_rules | 5 | 23 | 18 | 34 |
| gn487a_shareholder_vs_operator_distinction | non_citizen_rules | 5 | 2 | 24 | 10 |
| market_dues_exemptions | business_licence_levies | 5 | 2 | 15 | 7 |
| paye_bands_with_examples | paye | 5 | 2 | 56 | 11 |
| tmda_replaces_tfda | other | 5 | 2 | 15 | 3 |
| paternity_leave_days | employment_terms | 7 | 63 | 51 | 78 |
| vat_credit_sale_timing | vat | 7 | 29 | 39 | 38 |
| elra_unfair_termination_six_months | employment_terms | 9 | 1 | 50 | 18 |
| vat_withholding_mixed_supply | vat | 9 | 2 | 41 | 12 |
| brela_striking_off_non_filing | company_registration | 10 | 2 | 41 | 11 |
| dividend_withholding_rate | withholding_tax | 10 | 1 | 20 | 3 |
| gn487a_nature | non_citizen_rules | 10 | 1 | 23 | 2 |
| professional_service_fee_wht | withholding_tax | 10 | 3 | 40 | 6 |
| corporate_income_tax_return | income_tax | 11 | 1 | 38 | 6 |
| gn605a_increment_range | minimum_wage | 11 | 2 | 48 | 13 |
| medical_services_vat_exempt | vat | 11 | 2 | 38 | 16 |
| vat_exports_zero_rated | vat | 11 | 2 | 57 | 8 |
| elra_other_paid_leave | employment_terms | 12 | 1 | 70 | 11 |
| employment_particulars_keeping | employment_terms | 12 | 2 | 63 | 15 |
| gn605a_issuer | minimum_wage | 12 | 2 | 36 | 8 |
| input_vat_passenger_vehicle | vat | 12 | 2 | 56 | 14 |
| penalty_imprisonment_non_citizen | non_citizen_rules | 12 | 2 | 114 | 14 |
| penalty_imprisonment_tanzanian_citizen | non_citizen_rules | 12 | 2 | 114 | 16 |
| permit_class_b_employed | non_citizen_rules | 12 | 2 | 114 | 18 |
| vat_refund_deadline | vat | 12 | 1 | 37 | 8 |
| vat_withholding_goods | vat | 12 | 2 | 34 | 13 |
| elra_application_scope | employment_terms | 13 | 1 | 51 | 10 |
| elra_unpaid_leave | employment_terms | 13 | 2 | 55 | 15 |
| gn487a_transitional_provision | non_citizen_rules | 13 | 1 | 23 | 5 |
| loss_carryforward_finance_act_2024 | income_tax | 13 | 2 | 50 | 13 |
| medicines_vat_exempt | vat | 13 | 2 | 42 | 14 |
| sdl_base_includes_allowances | sdl | 13 | 2 | 54 | 10 |
| sdl_deemed_month_of_payment | sdl | 13 | 2 | 54 | 6 |
| unfair_termination_compensation | employment_terms | 13 | 2 | 53 | 10 |
| vat_education_services_exempt | vat | 13 | 2 | 49 | 17 |
| vat_exempt_unprocessed_agricultural_produce | vat | 13 | 2 | 52 | 15 |
| vat_late_registration_penalty | vat | 13 | 2 | 45 | 10 |
| vat_refund_when | vat | 13 | 2 | 44 | 16 |
| brela_business_structures | company_registration | 14 | 2 | 14 | 2 |
| commissioner_objection_deadline | tax_administration | 14 | 2 | 66 | 9 |
| elra_sick_leave | employment_terms | 14 | 1 | 58 | 19 |
| late_return_penalty | tax_administration | 14 | 2 | 61 | 11 |
| objection_extension_statutory_right | tax_administration | 14 | 2 | 30 | 21 |
| paye_band_2_rate | paye | 14 | 2 | 48 | 13 |
| trab_appeal_two_steps | tax_administration | 14 | 1 | 45 | 8 |
| vat_insurance_exempt_kinds | vat | 14 | 1 | 49 | 11 |
| vat_residential_property_exempt | vat | 14 | 2 | 43 | 8 |
| wcf_paid_to_fund_not_tra | wcf | 14 | 2 | 31 | 14 |
| working_hours_limits | employment_terms | 14 | 2 | 49 | 9 |
| elra_paid_leave_six_months | employment_terms | 15 | 1 | 62 | 9 |
| nssf_coverage_scope | nssf | 15 | 1 | 44 | 6 |
| osha_vs_wcf_roles | osha | 15 | 2 | 44 | 10 |
| paye_all_bands_sequence | paye | 15 | 2 | 48 | 3 |
| penalty_fine_tanzanian_citizen | non_citizen_rules | 15 | 2 | 118 | 15 |
| permit_class_a_investor | non_citizen_rules | 15 | 2 | 116 | 12 |
| sdl_full_name | sdl | 15 | 2 | 69 | 9 |
| vat_withholding_formula_correct | vat | 15 | 2 | 35 | 10 |
| individual_income_tax_return | income_tax | 16 | 2 | 46 | 13 |
| provisional_tax_instalments | income_tax | 16 | 1 | 51 | 11 |
| small_headcount_still_register | osha | 16 | 1 | 41 | 6 |
| wcf_threshold_no_minimum | wcf | 16 | 2 | 36 | 14 |
| record_keeping_period | tax_administration | 17 | 2 | 63 | 16 |
| zanzibar_individual_income_tax_same_bands | paye | 18 | 3 | 56 | 3 |
| gn487a_penalty_noncitizen | non_citizen_rules | 19 | 2 | 30 | 9 |
| elra_night_work | employment_terms | 20 | 1 | 61 | 8 |
| paye_penalty_rate | paye | 20 | 2 | 74 | 11 |
| vat_withholding_services | vat | 20 | 2 | 47 | 10 |
| maternity_leave_premature_birth | employment_terms | 21 | 1 | 68 | 16 |
| severance_pay | employment_terms | 21 | 2 | 57 | 18 |
| wht_deadline | withholding_tax | 22 | 3 | 49 | 9 |
| termination_notice_period | employment_terms | 23 | 2 | 62 | 15 |
| overtime_pay_rate | employment_terms | 24 | 2 | 80 | 12 |
| vat_registration_who_must | vat | 24 | 2 | 54 | 16 |
| wcf_contribution_base | wcf | 24 | 2 | 51 | 22 |
| paye_base_employment_income | paye | 25 | 1 | 57 | 11 |
| paye_bands_monthly_2025_26 | paye | 26 | 1 | 50 | 10 |
| corporate_tax_rate | income_tax | 28 | 2 | 55 | 20 |
| domestic_worker_minimum_wage | minimum_wage | 28 | 2 | 51 | 13 |
| sdl_threshold | sdl | 29 | 2 | 66 | 12 |
| maternity_leave_days | employment_terms | 30 | 2 | 70 | 18 |
| annual_leave_days | employment_terms | 31 | 2 | 68 | 25 |
| tin_apply_deadline | tax_administration | 38 | 1 | 76 | 12 |
| paye_remittance_deadline | paye | 46 | 1 | 90 | 10 |
| sdl_payer | sdl | 52 | 2 | 96 | 9 |
