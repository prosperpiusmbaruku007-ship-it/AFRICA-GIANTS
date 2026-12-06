# Answer statements, batch 03 (14 facts; 0 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `paye_personal_relief` (paye) — **not approved**

- **Fact (served index row):** paye personal relief: Tanzania has NO separate PAYE personal relief deduction. The 0% band on first TZS 270,000/month IS the effective tax-free amount. Both TZS 26,000 and TZS 27,000 'personal relief' figures are WRONG.
- **Swahili statement:** Tanzania haina punguzo la kibinafsi la PAYE; kiasi cha kwanza cha mshahara cha TZS 270,000 kwa mwezi kiko kwenye kiwango cha sifuri, yaani hakitozwi kodi.
- **Source:** Income Tax Act, Cap.332 R.E.2019 (no personal relief provision found); Finance Acts 2022, 2023, 2024, 2025, 2026 (none introduces one) | status: CONFIRMED (statute-tier, absence-of-prov | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. the fact's TZS 26,000 / 27,000 rebuttal is not carried (R2)
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 2. `sdl_rate` (sdl) — **not approved**

- **Fact (served index row):** SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.
- **Swahili statement:** SDL ni asilimia 3.5 ya mishahara ya wafanyakazi.
- **Source:** https://www.tra.go.tz/page/skills-development-levy-sdl | status: CONFIRMED -- merged with sdl_rate_2025 ( | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. the fact's 'si asilimia 4, si asilimia 2' is not carried (R2)
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 3. `sdl_threshold` (sdl) — **not approved**

- **Fact (served index row):** Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
- **Swahili statement:** SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.
- **Source:** https://www.tra.go.tz/page/skills-development-levy-sdl | status: CONFIRMED | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. the fact's 'si 11, si 4' is not carried
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 4. `sdl_payer` (sdl) — **not approved**

- **Fact (served index row):** sdl payer: SDL is paid by the employer only — NOT deducted from employee wages
- **Swahili statement:** SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.
- **Source:** Vocational Education and Training Act, Cap.82 R.E.2023, s.14(2): 'The levy shall be the sum of money equal to three point five per centum of the total gross monthly emoluments payable BY THE EMPLOYER to his employees' | status: CONFIRMED | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 5. `nssf_employer_rate` (nssf) — **not approved**

- **Fact (served index row):** NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Swahili statement:** Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfanyakazi, kutoka pesa zake mwenyewe; haikatwi kwenye mshahara wa mfanyakazi. Mfanyakazi huchangia asilimia 10 yake tofauti.
- **Source:** NSSF Act, Cap.50 R.E.2023, First Schedule (Made under sections 5(2)(c) and 12(1) and (5)), G.N. No. 286 of 2000 (secondary -- see note) | status: CONFIRMED (statute-tier, re-read in R.E. | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. the website remark is not carried
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 6. `nssf_total_rate` (nssf) — **not approved**

- **Fact (served index row):** NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Swahili statement:** Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi.
- **Source:** NSSF Act, Cap.50 R.E.2023, First Schedule (Made under sections 5(2)(c) and 12(1) and (5)), G.N. No. 286 of 2000 (secondary -- see note) | status: CONFIRMED (statute-tier, re-read in R.E. | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 7. `nssf_penalty` (nssf) — **not approved**

- **Fact (served index row):** nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions
- **Swahili statement:** Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.14(3) | status: CONFIRMED (statute-tier, 2026-10-05) --  | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. fact: 5% per month of unpaid contributions; nssf_payment_deadline adds 'or part of a month'
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 8. `nssf_payment_deadline` (nssf) — **not approved**

- **Fact (served index row):** NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.
- **Swahili statement:** Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara; ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.14(1) and (3) | status: CONFIRMED -- grounded against primary Ac | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. the fact's 'si tarehe 10' rebuttal is not carried
- **Checks:** figure not near the front

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 9. `vat_standard_rate` (vat) — **not approved**

- **Fact (served index row):** Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- **Swahili statement:** Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18.
- **Source:** VAT Act, Cap. 148, s.5(1) (18%, read directly); Finance Act 2025 (No. 11) section 124 adding s.5(5) and s.5(6) to the VAT Act, and section 131 adding s.70(3) (proof of bank or electronic payment for supplies at 16%) (tra.go.tz/ima | status: CONFIRMED (18% general rate, primary; th | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. the 16% e-payment exception is in vat_reduced_rates (batch 1)
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 10. `vat_registration_threshold` (vat) — **not approved**

- **Fact (served index row):** vat registration threshold: VAT registration threshold is TZS 200,000,000 per year OR TZS 100,000,000 per 6 months
- **Swahili statement:** Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa mwaka au TZS 100,000,000 kwa miezi 6.
- **Source:** Government Notice No. 448Y of 2023 (The Value Added Tax (General) (Amendment) Regulations, 2023), s.4, amending Regulation 14 of the VAT (General) Regulations 2015 (GN 225/2015), made under VAT Act Cap.148 s.94/s.28(4) | status: CONFIRMED -- re-sourced 2026-08-31 (see  | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 11. `vat_registration_threshold_annual` (vat) — **not approved**

- **Fact (served index row):** Kizingiti cha kusajili VAT: mauzo ya TZS 200,000,000 kwa miezi 12.
- **Swahili statement:** Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT.
- **Source:** Government Notice No. 448Y of 2023 (The Value Added Tax (General) (Amendment) Regulations, 2023), s.4, amending Regulation 14 of the VAT (General) Regulations 2015 (GN 225/2015) -- same instrument as vat_registration_threshold; cr | status: None | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 12. `vat_registration_threshold_six_months` (vat) — **not approved**

- **Fact (served index row):** Kizingiti cha kusajili VAT: mauzo ya TZS 100,000,000 kwa miezi 6.
- **Swahili statement:** Mauzo ya TZS 100,000,000 kwa miezi 6 yanakulazimisha kusajili VAT.
- **Source:** Government Notice No. 448Y of 2023 (The Value Added Tax (General) (Amendment) Regulations, 2023), s.4, amending Regulation 14 of the VAT (General) Regulations 2015 (GN 225/2015) -- same instrument as vat_registration_threshold; cr | status: None | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 13. `vat_return_submission_deadline` (vat) — **not approved**

- **Fact (served index row):** vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same date VAT itself becomes payable
- **Swahili statement:** Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile ile VAT inapolipwa.
- **Source:** https://www.tra.go.tz/page/value-added-tax-vat (TRA's own VAT guidance page) | status: None | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved. fact status field absent: R29, its verified_by is the evidence
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 14. `gn605a_effective_date` (minimum_wage) — **not approved**

- **Fact (served index row):** gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- **Swahili statement:** Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026.
- **Source:** https://tanzlii.org/akn/tz/act/gn/2025/605a/eng@2025-10-13 | status: CONFIRMED | verified_by: yes
- **Note:** DRAFT 2026-12-06, not approved.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

*Mechanical checks failing: 1 of 14. Approved: 0 of 14.*