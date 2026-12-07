# Answer statements, batch 07 (13 facts; 0 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `unpaid_contribution_penalty_rate` (nssf) — **not approved**

- **Fact (served index row):** Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa.
- **Swahili statement:** Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya kiasi kisicholipwa.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.14(3) | status: CONFIRMED (statute-tier, 2026-10-05) | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.14(3) 'a sum equal to five per centum of the amount unpaid shall be added as penalty for each month'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 2. `unpaid_contribution_penalty_frequency` (nssf) — **not approved**

- **Fact (served index row):** unpaid contribution penalty frequency: each month or a part of a month null
- **Swahili statement:** Adhabu ya NSSF ya kuchelewa inaongezwa kwa kila mwezi, au sehemu ya mwezi, ambao mchango haujalipwa.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.14(3) | status: CONFIRMED (statute-tier, 2026-10-05) | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.14(3), the penalty runs 'for each month' of delay (a part of a month counts: the fact's own wording). Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 3. `minimum_monthly_contributions_for_retirement_pension` (nssf) — **not approved**

- **Fact (served index row):** minimum monthly contributions for retirement pension: 180 monthly contributions
- **Swahili statement:** Pensheni ya kustaafu ya NSSF inahitaji angalau michango 180 ya kila mwezi.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.25(b) | status: CONFIRMED (statute-tier, 2026-10-05) | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.25(b) 'not less than 180 monthly contributions have been paid'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 4. `duration_of_maternity_cash_benefit` (nssf) — **not approved**

- **Fact (served index row):** duration of maternity cash benefit: 12 weeks
- **Swahili statement:** Mafao ya uzazi ya NSSF ya fedha hulipwa kwa kipindi cha wiki 12.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.47(a) | status: CONFIRMED (statute-tier, 2026-10-05) | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.47(a) 'cash benefit at the rate of 100 per centum of the average daily earnings for a period of twelve weeks'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 5. `maternity_cash_benefit_rate` (nssf) — **not approved**

- **Fact (served index row):** NSSF likizo ya uzazi (maternity benefit): mfanyakazi analipwa 100% ya mshahara wakati wa likizo ya uzazi.
- **Swahili statement:** Mafao ya uzazi ya NSSF ya fedha ni asilimia 100 ya wastani wa mapato ya kila siku.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.47(a) | status: CONFIRMED (statute-tier, 2026-10-05) --  | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.47(a): the base is the AVERAGE DAILY EARNINGS, not 'mshahara' as the served row says; the statement uses the Act's base. The served row (`maternity_cash_benefit_rate`: 'analipwa 100% ya mshahara') should be reworded in the next regen. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 6. `employer_notification_deadline_before_retirement` (nssf) — **not approved**

- **Fact (served index row):** employer notification deadline before retirement: 6 months
- **Swahili statement:** Mwajiri anapaswa kuijulisha NSSF kwa maandishi tarehe ya kustaafu ya mfanyakazi wake ndani ya miezi 6 kabla ya tarehe hiyo.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.51(1) | status: CONFIRMED (statute-tier, 2026-10-05) | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.51(1) 'within six months before the date of retirement of his employee, notify the Fund in writing'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 7. `fund_payment_deadline_after_retirement_notification` (nssf) — **not approved**

- **Fact (served index row):** fund payment deadline after retirement notification: 60 days
- **Swahili statement:** NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.51(2) | status: CONFIRMED (statute-tier, 2026-10-05) --  | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.51(2) 'within sixty days following the date of retirement, pay to the member the due retirement pension benefits'. The s.51(3) interest limb (late payment by the Fund) is NOT stated: the fact's own status says it is not yet read. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 8. `pensionable_age` (nssf) — **not approved**

- **Fact (served index row):** pensionable age: 60 years
- **Swahili statement:** Umri wa pensheni wa NSSF ni miaka 60.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.2 | status: CONFIRMED (statute-tier, 2026-10-05) | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.3 definition 'pensionable age means the age of sixty years'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 9. `fine_limit` (nssf) — **not approved**

- **Fact (served index row):** Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hicho kimepitwa na wakati.
- **Swahili statement:** Kosa la NSSF linaweza kuadhibiwa kwa faini isiyozidi TZS 10,000,000, au kifungo kisichozidi miaka miwili, au vyote viwili.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.76(1) | status: CORRECTED 2026-10-05 (statute-tier, R.E. | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.76(1) 'a fine not exceeding ten million shillings or to imprisonment for a term not exceeding two years or to both' (R.E.2023; the superseded R.E.2015 s.72 said one hundred thousand shillings: the renumbering trap, Section 4). Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 10. `imprisonment_term_limit` (nssf) — **not approved**

- **Fact (served index row):** Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili.
- **Swahili statement:** Kifungo cha kosa la NSSF ni hadi miaka miwili; faini ni hadi TZS 10,000,000, na mahakama inaweza kutoa vyote viwili.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.76(1) | status: CONFIRMED (statute-tier, 2026-10-05, R.E | verified_by: yes
- **Note:** R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.76(1), the same sentence as fine_limit. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 11. `medicines_vat_exempt` (vat) — **not approved**

- **Fact (served index row):** Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zero-rated ni mauzo ya nje; bidhaa yenye msamaha na zero-rating huwa zero-rated. Thibitisha na TRA.
- **Swahili statement:** Dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio vilivyoidhinishwa na Waziri vimesamehewa VAT, kwa hiyo hazitozwi VAT.
- **Source:** Value Added Tax Act, Cap.148 R.E.2023, Schedule (made under section 6(1)), Part I (supplies and imports exempt from VAT), item 7 'Medicine or pharmaceutical products'; s.5(3) (exempt + zero-rated = zero-rated); s.74(1)-(2) (partia | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-11-24 (the fact's own read) and RE-READ 2026-12-07: VAT Act Cap.148 R.E.2023 Schedule Part I, the medicine item: 'Essential Human and veterinary medicine, drugs, medical equipment and packaging material which have been approved by the responsible Minister' (packaging must be specifically designed for pharmaceutical products). Finance Acts 2024, 2025 and 2026 VAT Parts read in full 2026-12-07: none amends that item or the health-care item (FA2025 renumbers the Schedule items, so no item number is carried).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 12. `medical_services_vat_exempt` (vat) — **not approved**

- **Fact (served index row):** Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **Swahili statement:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa, au chini ya usimamizi wake.
- **Source:** Value Added Tax Act, Cap.148 R.E.2023, Schedule (made under section 6(1)), Part I (supplies and imports exempt from VAT), item 'Health care', para 1; read with ss.28(6)(a) and 29(1) | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-11-24 (the fact's own read) and RE-READ 2026-12-07: VAT Act Cap.148 R.E.2023 Schedule Part I, the health-care item: services provided '(a) by or in an institution approved ... by the Government; and (b) by, or under the supervision and control of, a person who is registered as being qualified ...'. Both limbs joined by 'and'. No Finance Act 2024-2026 VAT amendment touches it (read in full 2026-12-07).
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 13. `sdl_exemption_categories` (sdl) — **not approved**

- **Fact (served index row):** Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wanafunzi wa TaESA, mashamba (wafanyakazi wa kilimo), mamlaka ya maji (vibarua wa miradi); Waziri wa Fedha anaweza kusamehe kwa Gazeti.
- **Swahili statement:** SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, shule na vyuo vilivyosajiliwa, halmashauri, wanafunzi wa mafunzo wa TaESA na vibarua wa mamlaka ya maji katika miradi ya maji; taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu; na mashamba kwa wafanyakazi wa kilimo tu, bila mameneja wala usindikaji wa mazao. Waziri wa Fedha anaweza kusamehe zaidi kwa amri ya Gazeti.
- **Source:** Vocational Education and Training Act Cap.82 R.E.2023 s.19 (data/source_documents/tra/veta_act_cap82_re2023.pdf, sha256 eac6e92d) as amended by Finance Act 2024 s.112 (adds (k)) and Finance Act 2026 s.98 (rewords (a)); source of t | status: CONFIRMED 2026-11-23 against Cap.82 R.E. | verified_by: yes
- **Note:** R28 2026-12-07: Vocational Education and Training Act Cap.82 R.E.2023 (edition asserted, tra/veta_act_cap82_re2023.pdf) s.19(1)(a)-(j) and (3) read directly: government department or public institution wholly financed by the Government; diplomatic missions; the UN; international and foreign aid or technical-assistance institutions; religious institutions whose employees are SOLELY employed to administer places of worship, give religious instruction or administer religion, or provide public health; charitable organisations (s.19(2) definition); registered educational institutions; local government authority; TaESA intern students; farm employers whose employees are directly and solely engaged in farming (not management or processing); Finance Act 2024 s.112 adds (k), the water supply and sanitation authority on payment to casual labourers in water projects (already in the fact). (3) the Minister for Finance may exempt by order in the Gazette. The statement is long (the mechanical length flag): the conditions on religious bodies and farms are the point of the fact, and dropping them would answer 'does a church pay SDL?' wrongly.
- **Checks:** long (506 chars)

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

*Mechanical checks failing: 1 of 13. Approved: 0 of 13.*