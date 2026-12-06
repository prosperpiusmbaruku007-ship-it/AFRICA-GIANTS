# Answer statements, batch 06 (6 facts; 6 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `vat_withholding_services` (vat) — **APPROVED**

- **Fact (served index row):** vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT Act s.5(5)). The standard 18% VAT rate is split: the withholding agent remits 6% to TRA and the supplier receives the remaining 12% (the statute states this 12% expressly).
- **Swahili statement:** VAT ya zuio inazuiwa tu na wakala wa kuzuia. Kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 12 iliyobaki ya VAT ya asilimia 18.
- **Source:** https://www.tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2025.pdf | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-12-06: Finance Act 2026 s.91(a) (VAT Act s.5(5): goods 15% / services 12% to the supplier) restates the 12% and leaves the 6% withholding unchanged; s.91(b) adds the 3:2 mixed-supply rule (its own statement); s.95 moves the remittance to 10 days (its own statement). Same wording frame as the approved vat_withholding_goods.
- **Checks:** OK

### 2. `business_name_maintenance_fee` (company_registration) — **APPROVED**

- **Fact (served index row):** business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name active) is TZS 5,000. This is separate from the initial application/registration fee, which is TZS 15,000.
- **Swahili statement:** Ada ya uendeshaji wa jina la biashara ni TZS 5,000 kila mwaka; ada ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- **Source:** https://www.brela.go.tz/pages/tozo-za-majina-ya-biashara | status: CONFIRMED -- Tier 3 (2026-09-01): value  | verified_by: yes
- **Note:** RE-READ 2026-12-06 from the live BRELA business-name fee page (capture brela_ada_majina_20261206.html, sha256 16066ebe...): 'Ada ya maombi 15,000.00', 'Ada ya uendeshaji (inalipwa kila mwaka) 5,000.00'. Same regulator as the company-fee schedule that was replaced wholesale in 2026, so it is marked HIGH churn (approval expires after 30 days). Effective date unknown.
- **Checks:** OK

### 3. `company_director_minimum_age` (company_registration) — **APPROVED**

- **Fact (served index row):** company director minimum age: A person shall not be capable of being appointed as a director of a company if, at the time of appointment, they have not attained the age of eighteen years
- **Swahili statement:** Mkurugenzi wa kampuni lazima awe na umri wa miaka 18 au zaidi wakati wa kuteuliwa (Sheria ya Kampuni).
- **Source:** Companies Act Cap.212 R.E.2023, s.197: 'a person shall not be capable of being appointed as a director of a company which is subject to this section if at the time of his appointment he had not attained the age of eighteen years' | status: None | verified_by: yes
- **Note:** R28 2026-12-06: Companies Act Cap.212 R.E.2023 text read (cached PDF, edition asserted): the minimum-age section reads 'a person shall not be capable of being appointed as a director ... if at the time of his appointment he had not attained the age of eighteen years' (amended by Act 5 of 2021); it has no further subsection narrowing the companies it covers. Neither Finance Act 2025 nor 2026 amends the Companies Act.
- **Checks:** OK

### 4. `risk_assessment_frequency` (osha) — **APPROVED**

- **Fact (served index row):** risk assessment frequency: Workplace risk assessment (Occupational Health and Safety Act Cap.297, s.60) applies specifically to factories/workplaces involving HAZARDOUS processes, hazardous equipment, or hazardous chemicals likely to cause adverse health effects or serious damage -- NOT a universal requirement for every workplace. Required frequency: at least once a year ('mara moja kwa mwaka'), OR more often whenever circumstances make it necessary. The assessment must be carried out by an approved inspection auth
- **Swahili statement:** Tathmini ya hatari inahitajika kwa mahali pa kazi penye michakato, vifaa au kemikali hatari tu: angalau mara moja kwa mwaka, au mara nyingi zaidi inapohitajika, ikifanywa na mamlaka ya ukaguzi iliyoidhinishwa.
- **Source:** Occupational Health and Safety Act, Cap.297 R.E.2023, s.60 | status: CORRECTED 2026-09-01 (Tier 3) | verified_by: yes
- **Note:** OSH Act Cap.297 R.E.2023 s.60 (read 2026-09-01); not amended by Finance Act 2025 or 2026.
- **Checks:** OK

### 5. `paye_bands_monthly_2025_26` (paye) — **APPROVED**

- **Fact (served index row):** PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
- **Swahili statement:** Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.
- **Source:** TRA, Taxes and Duties at a Glance 2025/26 (July 2025), section 4.0 Resident Individual Income Tax, monthly table (tra.go.tz/images/uploads/pages/TAXES_AND_DUTIES_AT_A_GLANCE_2025_2026.pdf, cached sha256 3f2b62ca...); Income Tax Ac | status: CONFIRMED | verified_by: yes
- **Note:** REPLACED 2026-12-07 on the advisor's instruction with the approved card_004 text VERBATIM (card_004, founder-approved 2026-12-04, card_sha256 a34c3e66...; read from docs/answer_cards/batch_01.md). R28 2026-12-04: TRA 2025/26 guide + Income Tax Act First Schedule agree; Finance Act 2026 left the PAYE bands alone. The mechanical length check flags it (card text is longer than 360 chars): accepted, the advisor asked for the card text unchanged.
- **Checks:** long (446 chars)

### 6. `wht_director_fees` (withholding_tax) — **APPROVED**

- **Fact (served index row):** wht director fees: WHT on director fees (non-full-time directors) is 15% — a single rate for both residents and non-residents. Source: TRA.go.tz withholding tax page.
- **Swahili statement:** Kodi ya zuio kwa ada za mkurugenzi asiye mfanyakazi wa muda wote ni asilimia 15, kiwango kimoja kwa mkazi na asiye mkazi.
- **Source:** Income Tax Act Cap.332 R.E.2023, First Schedule para 4(a)(iii): 'in the case of director's fees referred to in section 7(2)(h) — fifteen percent' -- listed as its own subitem, not split by resident/non-resident status the way othe | status: None | verified_by: yes
- **Note:** Income Tax Act Cap.332 R.E.2023 First Schedule para 4(a)(iii), read 2026-09-02; Finance Act 2025 amends para 4(c) only and Finance Act 2026 amends para 4(b) only (grep of both Acts 2026-12-06), so para 4(a) is unchanged.
- **Checks:** OK

*Mechanical checks failing: 1 of 6. Approved: 6 of 6.*