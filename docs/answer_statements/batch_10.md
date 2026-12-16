# Answer statements, batch 10 (6 facts; 2 approved by the founder)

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

### 4. `efd_threshold_tzs_11m` (efd) — **APPROVED**

- **Fact (served index row):** Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesajiliwa VAT anatumia EFD bila kujali kiasi. TRA pia imeorodhesha kutumia EFD: wafanyabiashara wa maeneo ya kati (prime areas) kulingana na kodi ya pango, na sekta teule: vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k. Wengine (si VAT, si sekta wal
- **Swahili statement:** Asiyesajiliwa VAT anatakiwa kutumia mashine ya EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesajiliwa VAT anatumia EFD bila kujali kiasi cha mauzo. TRA pia imeorodhesha baadhi ya biashara kutumia EFD, kama vipuri, vifaa vya ujenzi, vituo vya mafuta, maduka ya dawa, baa na migahawa.
- **Source:** Tax Administration Act Cap.438 R.E.2023 (data/source_documents/tra/tax_administration_act_cap438_re2023.pdf, PDF page 32): s.44(1) 'A person who supplies goods, renders services or receives payment in respect of goods supplied or  | status: CORRECTED 2026-12-07 (reverses the 2026- | verified_by: yes
- **Note:** REDRAFTED 2026-12-07 (batch 10, founder): the 'chini ya hapo anatoa risiti ya mkono yenye nakala' sentence is REMOVED (TRA's EFD page does not say it) and TRA's second-phase groups are added (prime areas by rent payable; selected sectors; the list ends 'etc.', so the statement says 'baadhi ya biashara ... kama'). Needs re-approval. | REWRITTEN 2026-12-07 (R28 reversal, founder): TRA's own current guidance (EFD/VFD page capture 2026-12-07 sha256 b8c63ba2..., Taxes and Duties at a Glance 2025/26) sets the line at TZS 11,000,000 of annual turnover for a person not registered for VAT; the Act and GN 101/2016 / GN 352J/2025 carry no figure and the Commissioner General s.44(2) exclusion list is UNLOCATED, so the figure rests on the regulator's published guidance. The boundary is worded 'or above' twice and 'exceeds' once in TRA's own documents: the stricter inclusive reading is used (R2). TZS 14,000,000 is in older sources only. The VAT-registered limb rests on TRA's EFD page (non-VAT traders were the second phase). Replaces the voided 'no threshold' statement; needs the founder's re-approval.
- **Checks:** OK

### 5. `efd_not_every_business` (efd) — **APPROVED**

- **Fact (served index row):** Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala
- **Swahili statement:** Si kila biashara. Aliyesajiliwa VAT anatumia EFD kila mara. Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (kama vipuri, vifaa vya ujenzi, vituo vya mafuta, maduka ya dawa, baa na migahawa). Wengine wanatoa risiti ya mkono yenye nakala.
- **Source:** Tax Administration Act Cap.438 R.E.2023 (data/source_documents/tra/tax_administration_act_cap438_re2023.pdf, PDF page 32): s.44(1) 'A person who supplies goods, renders services or receives payment in respect of goods supplied or  | status: CORRECTED 2026-12-07 (reverses the 2026- | verified_by: yes
- **Note:** RESTORED 2026-12-08 (founder, approved with this sentence added at the end; waiver of the figure-first check, a yes/no question; sources TRA EFD page and At a Glance 2025/26) | REDRAFTED 2026-12-07 (batch 10, founder): manual-receipt sentence removed; 'Si kila biashara' lead added; TRA-listed groups added. Needs re-approval. | REWRITTEN 2026-12-07 (R28 reversal, founder): same sources and basis as efd_threshold_tzs_11m (read above); the question this answers is who is excused (not every business), the sibling states the line. Replaces the voided 'kila biashara bila kujali mauzo' statement; needs the founder's re-approval.
- **Checks:** OK

### 6. `efd_receipt_per_transaction_no_minimum` (efd) — **APPROVED** (founder 2026-12-08, hash-pinned; RE-APPROVED 2026-12-16 when the R35 hold expired; text unchanged)

- **Fact (served index row):** Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **Swahili statement:** Anayetakiwa kutumia EFD anatoa risiti ya EFD kwa kila muamala, bila kujali kiasi; hakuna kiwango cha chini cha muamala.
- **Source:** Tax Administration Act, Cap.438 R.E.2019, s.36(1) and s.36(2) (renumbered s.44(1)/s.44(2) in R.E.2023, Finance Act 2023 s.54) | status: None | verified_by: yes
- **Note:** REDRAFTED 2026-12-08 (founder, advisor audit of e2a5244): scoped to a person who must use EFD (VAT-registered; or not VAT-registered at TZS 11,000,000 or more, or TRA-listed: see efd_threshold_tzs_11m) and the 'kwa mkono ... taarifa rasmi' sentence is DROPPED: it implied a manual receipt is the alternative for anyone outside the rule, which TRA's EFD page does not say. The per-transaction rule itself (no minimum value) rests on the Tax Administration Act s.44(1) (R.E.2023). Needs re-approval; the old approval is void by its pinned hash.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

*Mechanical checks failing: 0 of 6. Approved: 2 of 6.*