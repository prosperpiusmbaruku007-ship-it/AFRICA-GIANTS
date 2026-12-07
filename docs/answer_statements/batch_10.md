# Answer statements, batch 10 (3 facts; 0 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `business_licence_expiry_30_june` (business_licence_levies) — **not approved**

- **Fact (served index row):** Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- **Swahili statement:** Leseni ya biashara ni halali kwa miezi 12 tangu tarehe ilipotolewa; mwenye leseni anaweza kulipia ada ya hadi miaka 3 mfululizo.
- **Source:** Business Licensing Act Cap.101 R.E.2023 (brela.go.tz copy, data/source_documents/brela/business_licensing_act_cap101_re2023.pdf, sha256 650aa1c7, edition asserted in the manifest), s.7(1) 'A business licence granted under this Act | status: CORRECTED 2026-11-17 -- the prior value  | verified_by: yes
- **Note:** R28 2026-12-07: Business Licensing Act Cap.101 R.E.2023 s.7(1)-(2) (cached PDF, edition asserted) read, as the fact's own 2026-11-17 read did. FINANCE ACTS CHECKED FOR AN AMENDMENT OF THE ACT: Finance Act 2025 Part VI amends only ss.3, 4 and adds s.14A (non-citizens); Finance Act 2024 and Finance Act 2026 contain no amendment of this Act (searched the text); so s.7 stands as printed. The older calendar-date rule is history and is NOT in the statement (no-history rule).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 2. `presumptive_excluded_services` (income_tax) — **not approved**

- **Fact (served index row):** presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji (management), ujenzi (construction) na mafunzo (training). Hawa hutozwa kodi kwa viwango vya kawaida vya mtu binafsi.
- **Swahili statement:** Kodi ya makadirio haimhusu mtu binafsi mkazi ambaye mapato yake yanatokana na taaluma huru (independent professions) au huduma za kitaalamu (technical), uendeshaji (management), ujenzi (construction) na mafunzo (training) zenye chanzo Tanzania.
- **Source:** Income Tax Act Cap 332 First Schedule para 2(1)(a) as amended by the Finance Act 2022 s.72(a)(i). TRA's 2025/26 summary paraphrases this more narrowly ('professional services, construction industry and trainers') - the statute is  | status: CONFIRMED | verified_by: NO
- **Note:** R28 2026-12-07: Income Tax Act Cap.332 R.E.2023 (cached PDF, edition asserted), First Schedule para 2(1)(a), read verbatim: the individual's income must consist exclusively of business income 'not including income independent professions and providers of technical, management, construction and training services having a source in the United Republic'. Finance Act 2024, 2025 and 2026 checked: they change para 2(2) (threshold, FA2026), the Table and para 2(5) classes, never para 2(1)(a). The fact's old second sentence ('hutozwa kwa viwango vya kawaida') is a consequence, not a quote of the paragraph, so it is NOT in the statement. Resident individuals only: the paragraph begins 'Where a resident individual'. The fact has NO verified_by: this read is its provenance, and writing it into the fact is queued for the held regen package (a locked_facts edit needs the R15 regen, R48).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 3. `zanzibar_individual_income_tax_same_bands` (paye) — **not approved**

- **Fact (served index row):** PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
- **Swahili statement:** Viwango vya PAYE vya kila mwezi kwa mkazi ni vilevile Tanzania Bara na Zanzibar: hadi TZS 270,000 hakuna kodi; asilimia 8 ya kinachozidi TZS 270,000; TZS 20,000 na asilimia 20 ya kinachozidi TZS 520,000; TZS 68,000 na asilimia 25 ya kinachozidi TZS 760,000; TZS 128,000 na asilimia 30 ya kinachozidi TZS 1,000,000.
- **Source:** TRA, 'Income Tax for Individuals' (tra.go.tz/page/income-tax-for-individuals), capture of 2026-12-04, sha256 82901ee4791c...: two tables, 'For Tanzania Mainland' and 'For Zanzibar', with identical bands and the note 'Annual Income | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-12-06 (already read): TRA 'Income Tax for Individuals' capture of 2026-12-04 (two tables, Mainland and Zanzibar, identical) and TRA At-a-Glance 2025/26 section 4.0 (one table for both). INDIVIDUAL INCOME TAX / PAYE ONLY: Zanzibar SDL (the same guide prints 4% and 4+ employees), VAT, corporate tax, withholding and TIN are NOT covered and the statement says nothing about them. The Swahili-page sentence that the Mainland and Visiwani rates differ is about the calculators and stays recorded in the fact.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

*Mechanical checks failing: 0 of 3. Approved: 0 of 3.*