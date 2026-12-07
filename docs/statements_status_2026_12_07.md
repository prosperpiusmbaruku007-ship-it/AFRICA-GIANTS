# Statement status of the 240 served facts (2026-12-07, later: after the ELRA facts and batch 09; RECOUNTED from approvals.json)

**LATEST COUNT (code over the 240 served keys, not subtraction):** approved **182 / 240** (182 / 236 excluding the 4 never-statements); drafted-awaiting review **15** (batch 09: 13; plus the two EFD statements whose approvals were VOIDED today); not drafted **43**.
Why 240 and 182: seven ELRA locked facts were added (233 -> 240, each with a served row); the founder-approved EFD statements `efd_not_every_business` and `efd_threshold_tzs_11m` were VOIDED (advisor, R28: TRA's own guidance says 11M, the Act and GN 101 of 2016 say no figure, the exclusion notice is not located; dated hold to 2026-12-14).

| not drafted, by reason | n |
|---|---|
| never a statement | 4 |
| hedge or engine | 9 |
| citation fact | 3 |
| blocked, source missing | 13 (OSH Act 3, Local Government Finance Act 6, IP sources 4) |
| blocked, fix or discrepancy | 6 + 5 = **11** (the 6 VAT-deferment / fact-fix items, plus BRELA: `beneficial_owner_information_penalty_maximum` (BRELA FAQ 5M-10M vs Companies Act 100,000-1,000,000 for register failures), `minimum_shareholders` (the 'public company needs 7' limb is not in Cap.212 R.E.2023), `name_similarity_threshold` (Companies Rules 2006 not cached), `registration_certificate_processing_time_new` ('1 days') and `compliance_license_processing_time_old` ('28 days'): no source) |
| BRELA re-read | 0 left (6 drafted in batch 09, 5 moved to blocked above) |
| doable now | 3 (`business_licence_expiry_30_june`, `presumptive_excluded_services`, `zanzibar_individual_income_tax_same_bands`) |
| **total** | **43** |

---

(Earlier count, after batch 08, kept for provenance:)

# Statement status of the 233 served facts (2026-12-07, after batch 08; RECOUNTED from approvals.json)

Derived by `statement_rows.approved_statements()` against `answer_statements.ROW` plus the BATCH tables; the classification of the 49 remaining facts is a reading of each fact's own provenance and is recorded so that nothing is silently left out.

| | n | what it means |
|---|---|---|
| **APPROVED (current)** | **184 / 233** (184 / 229 excluding the 4 never-statements) | a founder approval pinned to the exact text, counted by `statement_rows.approved_statements()` over the 233 served keys, recounted 2026-12-07 after batch 08 |
| **DRAFTED, awaiting review** | **0** | every draft in the BATCH tables is approved (counted: BATCH_01-08 keys that are served and not approved = 0) |
| **Not drafted** | **49** | by reason below; each key is in exactly one group (checked: no key uncovered, none in two) |

(Correction: my 2026-12-07 push summary said "46 drafted, 3 not drafted" by subtraction. That was wrong: the 46 drafts were approved this round, and the 49 not-drafted were never part of that sum. 184 + 0 + 49 = 233.)

| reason | n | group |
|---|---|---|
| never a statement (meta / out of scope) | 4 | A |
| hedge or engine: a statement would mislead | 9 | B |
| citation facts, not participant answers | 3 | C |
| blocked on a source we do not have | 13 | D (OSH Act 3, Local Government Finance Act 6, IP sources 4) |
| blocked on a fact fix or unresolved discrepancy | 6 | E |
| BRELA re-read (live fee page / Companies Act) | 11 | F |
| doable now (next batch) | 3 | G |
| **total** | **49** | |

## The 49 not drafted
**A. Never a statement: meta or out of scope (4).** `stamp_duty_property_transfer` (an out-of-scope topic, SC01: the right row is the decline), `tmda_replaces_tfda`, `brave_search_blocked_tanzania` (project notes, not compliance facts), `_unresolved_items` (a metadata bucket, not a fact). **Recommendation: remove them from the fact denominator**, which would make the total 229.

**B. The answer IS a hedge or an engine; a statement would mislead (9).** `minimum_contribution_months_health_insurance` (not settleable from Cap.50), `nssf_contributions_age_60` (the Act is silent), `sdl_domestic_workers_scope` (hedge), `vat_voluntary_registration` (Act text and TRA FAQ unreconciled), `wht_construction_services` (arithmetic open for ordinary contractors), `paye_bands_with_examples`, `sdl_calculation_example`, `nssf_calculation_example` (worked examples with DERIVED figures: AN02 forbids teaching them, and the engines compute them), `gn487a_shareholder_vs_operator_distinction` (**HELD**: the Schedule's gambling-machines and micro-and-small-industries items say "ownership", so "passive shareholding is not prohibited" is not safe to state). These feed the abstain banks; they are not statements.

**C. Citation facts, not participant answers (3).** `form_number_payment_credit_slip` (form name unconfirmed), `workers_compensation_rules_citation`, `workers_compensation_amendment_rules_citation`.

**D. BLOCKED on a source we do not have (13).**
- **OSH Act not cached (3):** `osha_registration_before_operations`, `course_fee` (hedge), `electrical_test_fee_reduction`. The founder saved ss.11 and 17 from TanzLII on 2026-12-06 but the file is not in `data/source_documents/osha/`; the registration-before-operations rule needs the Act.
- **Local Government Finance Act not cached, and amended by BOTH Finance Acts (6):** `council_service_levy_is_a_cap_not_a_rate`, `council_service_levy_non_corporate_conflict`, `market_dues_no_national_amount`, `market_dues_exemptions`, `business_licence_fee_national_schedule_local_collection`, `business_licence_authority`.
- **BRELA bare strings with NO source (2), removed from the served plan 2026-12-08 (founder, R37):** `registration_certificate_processing_time_new` ('1 days') and `compliance_license_processing_time_old` ('28 days'): nothing in the BRELA FAQ, newsletter or captured service pages supports either figure (docs/r28_reads_2026_12_07_batch11.md); the first fed nat_41's fabricated "siku 1". Not to be drafted or served until a primary source states a time.
- **Intellectual-property sources old or missing (4):** `patent_term` (cites Cap.217 R.E.2002, an old edition: R29 mode 2 not ruled out), `application_fee_patent`, `trademark_renewal_period` (hedge), `trademark_fees` (no `verified_by`).

**E. BLOCKED on a fact fix or an unresolved discrepancy (6).** `vat_deferment_limit_date` (status carries an UNRESOLVED DISCREPANCY), `vat_deferment_threshold_percentage` and `vat_deferment_minimum_value` and `vat_deferment_form_number` (the imported-goods deferment branch ceased on 30 June 2026, so a statement would describe a scheme that no longer exists; the minimum value is "not statute-text-grounded"; the form has no status), `vat_registration_notification_deadline_commissioner` (the section number is illegible in the source text layer), `minimum_monthly_contributions_maternity_benefit` (the fact holds only "36"; the Act says 36 of which 12 in the last 36 months: **the fact must be amended before a statement**).

**F. BRELA facts that need the live fee page or the Companies Act re-read (11), doable next, not yet read.** `registration_certificate_processing_time`, `annual_return_form_number`, `beneficial_owner_information_penalty_maximum` (a BRELA FAQ of unknown date, in a schedule family replaced wholesale in 2026), `name_similarity_threshold`, `minimum_directors`, `minimum_shareholders` (Companies Act cached), `company_registration_ladder` and `brela_filing_fees` (no `verified_by`; the ladder can be read from the 2026-12-05 capture), `brela_foreign_late_filing_penalty` (dated portal capture).

**G. Next batch, R28 doable now (3).** `business_licence_expiry_30_june` (Cap.101 R.E.2023 is cached; FA2025 amends the Business Licensing Act, so that Part is read first), `presumptive_excluded_services` (no `verified_by`), `zanzibar_individual_income_tax_same_bands` (already R28-read on 2026-12-06 from TRA's two pages).

## Two real defects found in batch 08's reads, both from a later Finance Act the facts had never been compared with
1. **`royalties_wht_rate` was WRONG from 1 July 2026.** Finance Act 2026 s.27(c)(i)(aa) deletes sub-sub-paragraph (iii) of First Schedule para 4(b). After Finance Act 2024 s.46(b)(i) inserted "(iii) in the case of royalty payment to resident sports entity or Tanzania Football Federation - five percent" the deleted (iii) IS that limb; the film / video / sound-recording 10% (renamed (iii)) and the 15% default stand. The fact, its approved statement and the served row all said 5%. Fixed in the fact and the statement (approval VOID, resent), signature `ROYALTY_SPORTS_ENTITY_5_PERCENT` added to the stale-claim list (so a rebuild cannot re-ingest it: the stale served row would otherwise be quoted as context), the rows carrying it left `datasets/qwen17` on the rebuild (`Shirikisho la Mpira` now matches 0 lines of train.jsonl and valid.jsonl; the count before was not taken), **the SERVED row stays wrong until the held regen** (`docs/regen_pending.md`). Why it was missed: Finance Act 2026 s.27 WAS read in full on 2026-09-01, but for paragraph 2 (presumptive tax, the facts `presumptive_tax_*`); its paragraph 4(b) limb in the same section was never compared with the royalties fact, which was last read on 2026-08-31 and approved as a statement on 2026-12-06. Same shape as Part XII and the consolidated-Act trap: a correct fact not re-checked against a later amendment of the SAME section that had already been opened for another purpose.
2. **The FA2025 change to para 4(c) does NOT touch the professional-fee fact**, which I checked because it looked as if it might: s.60(e) changes (i) (extractive-industry service fees) and (ii) (insurance premiums paid to a non-resident) from five to ten percent but leaves (iii) (s.106(1)(c): non-resident service fees and resident professional services, five and fifteen percent). Recorded so a later pass does not read "FA2025 raised WHT on services to 10%" as a defect here.
