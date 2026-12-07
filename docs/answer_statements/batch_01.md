# Answer statements, batch 01 (41 facts; 40 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `paye_band_2_rate` (paye) — **APPROVED**

- **Fact (served index row):** paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- **Swahili statement:** Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 kwa mwezi.
- **Source:** Income Tax Act, Cap.332 R.E.2019, First Schedule para 1; Finance Act 2021 s.25 | status: CONFIRMED | verified_by: yes
- **Note:** founder's wording (review 2026-12-06)
- **Checks:** OK

### 2. `paye_penalty_rate` (paye) — **APPROVED**

- **Fact (served index row):** Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).
- **Swahili statement:** Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Currency point moja ni TZS 20,000.
- **Source:** Tax Administration Act Cap.438 R.E.2023, s.89(2)(a) -- the general penalty for failing to file a tax return or pay tax by the due date, applicable to PAYE as a tax law under this Act | status: CONFIRMED | verified_by: yes
- **Note:** founder-edited and APPROVED 2026-12-06: shilling values added; 5 x 20,000 and 15 x 20,000 recorded in the locked fact (currency_point_computation), FA2024 s.97
- **Checks:** OK

### 3. `paye_p9_deadline` (paye) — **APPROVED**

- **Fact (served index row):** paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b)). 'Form P9' is Kenyan (KRA) terminology -- Tanzania's TRA has no form by that name; do not use it.
- **Swahili statement:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.
- **Source:** Income Tax Act, Cap.332 R.E.2023, s.110(3)(b) | status: CONFIRMED -- corrected 2026-08-31 (see c | verified_by: yes
- **Note:** R28 2026-12-06: Income Tax Act Cap.332 R.E.2023 (header read from the cached PDF), the withholding-certificate provisions: the agent serves the withholdee; for employment income the certificate is served by 30th January after the year, or within thirty days of the employment ending. The fact's 'P9 is Kenyan' remark is a rebuttal and is not carried
- **Checks:** figure not near the front

### 4. `sdl_full_name` (sdl) — **APPROVED**

- **Fact (served index row):** sdl full name: SDL stands for Skills Development Levy — NOT Service Delivery Levy and NOT short-term disability leave
- **Swahili statement:** SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi.
- **Source:** Vocational Education and Training Act, Cap.82 R.E.2023, s.14 (levy imposition) -- SDL is created and named by this Act; cross-checked against https://www.tra.go.tz/page/skills-development-levy-sdl | status: CONFIRMED | verified_by: yes
- **Note:** the Swahili name is the one approved in card_001
- **Checks:** OK

### 5. `nssf_retirement_age` (nssf) — **APPROVED**

- **Fact (served index row):** nssf retirement age: NSSF pensionable (retirement) age is 60 (Cap.50 s.2, definition of 'pensionable age'). Early retirement is available from age 55 to ANY insured person within 5 years of pensionable age who has paid at least 180 monthly contributions (ss.25(c), 29) -- this is a GENERAL early-retirement provision, NOT a mining-sector-specific rate. Minimum 180 months (15 years) of contributions is required for a retirement pension (s.25(b)).
- **Swahili statement:** Umri wa kustaafu wa NSSF ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 kufikia umri huo na aliyechangia angalau miezi 180. Pensheni ya kustaafu inahitaji angalau miezi 180 (miaka 15) ya michango.
- **Source:** National Social Security Fund Act, Cap. 50 R.E. 2023, ss.2, 25, 29 | status: CONFIRMED -- corrected 2026-08-29 (see c | verified_by: yes
- **Note:** -
- **Checks:** OK

### 6. `vat_reduced_rates` (vat) — **APPROVED**

- **Fact (served index row):** vat reduced rates: Tanzania does NOT have reduced VAT rates of 5% or 10% for any product category (food, electricity, etc.) — there is no such thing as a category-based reduced VAT rate. The only rates are 18% standard, 0% zero-rated, and exempt (no VAT). SEPARATELY, a narrower 16% rate applies to a specific TRANSACTION TYPE, not a product category: B2C taxable supplies to a person in Mainland Tanzania who is NOT VAT-registered, paid through a bank or electronic payment system approved by the Commissioner General, 
- **Swahili statement:** Viwango vya VAT ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VAT. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia.
- **Source:** VAT Act Cap.148 s.5(1) (18%/0%/exempt structure); Finance Act 2025 B2C e-payment provision effective 1 Sep 2025 per CLAUDE.md §11 / EY / KPMG Finance Act 2025 summaries (secondary for the 16% carve-out specifically — see vat_stand | status: CONFIRMED -- amended 2026-08-29 to fold  | verified_by: yes
- **Note:** aligned with approved card_022 (its second sentence verbatim): the 16% rate exists in the Finance Act 2025 but is not yet in use
- **Checks:** OK

### 7. `vat_withholding_goods` (vat) — **APPROVED**

- **Fact (served index row):** vat withholding goods: VAT withholding on goods is 3% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT Act s.5(5)). The standard 18% VAT rate is split: the withholding agent remits 3% to TRA and the supplier receives the remaining 15%.
- **Swahili statement:** VAT ya zuio inazuiwa tu na wakala wa kuzuia: Wizara ya fedha, taasisi ya Serikali inayobakiza mapato yake, au mtu aliyesajiliwa aliyeteuliwa na Kamishna Mkuu kwa notisi. Kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 15 iliyobaki ya VAT ya asilimia 18.
- **Source:** https://www.tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2025.pdf | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-12-06: the definition of 'withholding agent' read from the Finance Act 2025 (cached PDF, edition asserted): the Ministry responsible for finance; a Government entity which retains whole or part of its collected revenue; a registered person appointed by the Commissioner General by notice
- **Checks:** figure not near the front

### 8. `gn487a_nature` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** gn487a nature: GN487A is a BUSINESS PROHIBITION ORDER listing 15 activities non-citizens cannot conduct. It is NOT about immigration or residence permits.
- **Swahili statement:** GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya.
- **Source:** https://tanzlii.org/akn/tz/act/gn/2025/487a/eng@2025-07-28 | status: CONFIRMED | verified_by: yes
- **Note:** the fact's 'NOT about immigration' remark is a rebuttal and is not carried
- **Checks:** OK

### 9. `gn487a_effective_date` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** gn487a effective date: GN 487A came into effect on 28 July 2025
- **Swahili statement:** GN 487A ilianza kutumika tarehe 28 Julai 2025.
- **Source:** https://tanzlii.org/akn/tz/act/gn/2025/487a/eng@2025-07-28 | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 10. `gn487a_penalty_noncitizen` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** Faini kwa mgeni (raia wa kigeni) anayevunja GN487A: si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa.
- **Swahili statement:** Mgeni anayevunja GN 487A anakabiliwa na faini isiyopungua TZS 10,000,000 AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa.
- **Source:** https://tanzlii.org/akn/tz/act/gn/2025/487a/eng@2025-07-28 | status: CONFIRMED | verified_by: yes
- **Note:** from the Swahili index row (the Order: fine OR imprisonment, with revocation added)
- **Checks:** OK

### 11. `gn487a_penalty_citizen_facilitator` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3.
- **Swahili statement:** Raia wa Tanzania anayemsaidia mgeni kukiuka GN 487A anaadhibiwa kwa faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3.
- **Source:** https://tanzlii.org/akn/tz/act/gn/2025/487a/eng@2025-07-28 | status: LOCKED | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 12. `gn487a_license_lending_is_facilitation` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN487A. Raia anayekopesha leseni yake kwa mgeni anaadhibiwa kama msaidizi wa mgeni.
- **Swahili statement:** Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN 487A; raia anayefanya hivyo anaadhibiwa kama msaidizi wa mgeni.
- **Source:** https://tanzlii.org/akn/tz/act/gn/2025/487a/eng@2025-07-28 | status: LOCKED | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 13. `gn605a_average_increase` (minimum_wage) — **APPROVED**

- **Fact (served index row):** gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month
- **Swahili statement:** Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni asilimia 33.4, na wastani mpya ni TZS 358,322 kwa mwezi.
- **Source:** https://media.tanzlii.org/media/legislation/381234/source_file/899df736805ad6f5/2025-605a.pdf (direct PDF mirror, reachable); https://tanzlii.org/akn/tz/act/gn/2025/605a/eng@2025-10-13 (HTML frontend, CAPTCHA-blocked) | status: CONFIRMED source reachable, value stays  | verified_by: yes
- **Note:** the fact's earlier (revoked 2022) average is NOT quoted (R5)
- **Checks:** OK

### 14. `royalties_wht_rate` (withholding_tax) — **APPROVED**

- **Fact (served index row):** royalties wht rate: The DEFAULT withholding tax rate on royalty payments is 15% for BOTH residents and non-residents (Income Tax Act Cap.332 First Schedule para 4(b), via s.82). TWO CARVE-OUTS exist: royalties for cinematographic films/video tapes/sound recordings are 10% (added by Finance Act 2022 s.72(b)(i)); royalties paid to a resident sports entity or the Tanzania Football Federation are 5% (added by Finance Act 2024 s.46(b)(i)).
- **Swahili statement:** Zuio la kodi la mirabaha ni asilimia 15 kwa wakazi na wasio wakazi. Mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10; mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania ni asilimia 5.
- **Source:** Income Tax Act, Cap.332, First Schedule para 4(b), as amended by Finance Act 2022 s.72(b) and Finance Act 2024 s.46(b) | status: CONFIRMED -- corrected 2026-08-31 (carve | verified_by: yes
- **Note:** -
- **Checks:** OK

### 15. `provisional_tax_instalments` (income_tax) — **APPROVED**

- **Fact (served index row):** Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Mapato).
- **Swahili statement:** Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato.
- **Source:** Income Tax Act Cap.332 R.E.2023, s.113(2)(a): 'on or before the last day of the third, sixth, ninth and twelfth months of the year of income' | status: CONFIRMED | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 16. `minimum_turnover_tax` (income_tax) — **APPROVED**

- **Fact (served index row):** Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilimia 0.5). Haitumiki kwa kampuni za kilimo, afya, elimu, wala kampuni za usindikaji chai hadi Juni 2027.
- **Swahili statement:** Kampuni yenye hasara kwa miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025. Haitumiki kwa kampuni za kilimo, afya na elimu, wala kampuni za usindikaji chai hadi Juni 2027.
- **Source:** Income Tax Act, Cap.332, First Schedule para 3(3) (rate/scope), as amended by Finance Act 2025 s.60(d)(ii); s.4(8) (exemptions), as amended by Finance Act 2024 s.34 (tea-processing carve-out) | status: CONFIRMED -- corrected 2026-08-31 (scope | verified_by: yes
- **Note:** the earlier 0.5% is NOT carried (history)
- **Checks:** OK

### 17. `commissioner_objection_deadline` (tax_administration) — **APPROVED**

- **Fact (served index row):** commissioner objection deadline: TRA Commissioner must determine an objection within 6 months from date of admission — NOT 90 days
- **Swahili statement:** Kamishna wa TRA anapaswa kuamua pingamizi ndani ya miezi 6 tangu tarehe pingamizi lilipokubaliwa.
- **Source:** Tax Administration Act Cap.438 R.E.2023 s.62(10)-(11): 'The Commissioner General shall determine an objection to a tax decision within six months from the date of admission of the notice of objection'; if he does not, the tax asse | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-12-06 DONE: Tax Administration Act Cap.438 R.E.2023 (read from the TRA-hosted PDF): 'The Commissioner General shall determine an objection to a tax decision within six months from the date of admission of the notice of objection'; if he does not, the decision is treated as confirmed and the objector may appeal to the Board. The locked fact's source was a PwC page: its citation should be upgraded to the Act
- **Checks:** OK

### 18. `trab_appeal_two_steps` (tax_administration) — **VOID (text changed after approval)**

- **Fact (served index row):** trab appeal two steps: TRAB appeal requires TWO steps: (1) Notice of Intention within 30 days AND (2) Statement of Appeal within 45 days
- **Swahili statement:** Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa tangu tarehe ulipopokea taarifa ya uamuzi wa Kamishna Mkuu.
- **Source:** Tax Revenue Appeals Act Cap.408 R.E.2023, s.17(2): '(a) a notice of appeal is served upon the Commissioner General within thirty days...; and (b) the appeal is lodged with the Board within forty-five days...' -- cross-checked agai | status: CONFIRMED | verified_by: yes
- **Note:** REWRITTEN 2026-12-07 on the advisor's review (the approved wording "hatua mbili ... kisha" read as sequential, 30 then 45 = 75 days). R28 against the Tax Revenue Appeals Act Cap.408 R.E.2023 s.17(2), read from the cached official PDF (edition asserted, data/source_documents/tra/the_tax_revenue_appeals_act_cap408_re2023.pdf, sha256 a4945f29...): BOTH periods run from the date the notice of final determination / decision of the Commissioner General is served on the appellant. Also corrected: s.17(2)(a) calls the 30-day step a notice of APPEAL; 'notice of intention to appeal' is s.17(3), the 15-day step for an appeal from the Board to the Tribunal. Finance Act 2026 ss.84-85 amend ss.8 and 23 only. Needs a fresh approval.
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 19. `objection_deposit_requirement` (tax_administration) — **APPROVED**

- **Fact (served index row):** objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of the assessed tax. This payment is due CONCURRENTLY with lodging the objection -- i.e., within the same 30-day period allowed for filing the objection itself (Tax Administration Act, Cap.438 R.E.2023, s.62(7)-(9)) -- NOT on a separate 15-day clock.
- **Swahili statement:** Kabla pingamizi la kodi halijakubaliwa, mlipakodi hulipa kiasi kikubwa zaidi kati ya kodi isiyopingwa au theluthi moja ya kodi iliyokadiriwa, ndani ya siku 30 zilezile za kuwasilisha pingamizi.
- **Source:** Tax Administration Act, Cap. 438 R.E. 2023, s.62(7)-(9) (objection to tax decision -- deposit requirement) | status: CONFIRMED -- corrected 2026-08-31 (see c | verified_by: yes
- **Note:** section numbers of the Act are not carried (R44)
- **Checks:** figure not near the front

### 20. `objection_extension_statutory_right` (tax_administration) — **APPROVED**

- **Fact (served index row):** Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu akiridhika hutoa nyongeza (Sheria ya Usimamizi wa Kodi). Thibitisha na TRA.
- **Swahili statement:** Mwenye sababu za msingi anaweza kuomba kuongezewa muda wa kuwasilisha pingamizi la siku 30; Kamishna Mkuu akiridhika na sababu hizo, hutoa nyongeza.
- **Source:** Tax Administration Act Cap.438 R.E.2023, s.62(2)-(3): 'A person who has reasonable ground to warrant extension of time to file an objection... may apply for an extension of time. Where the Commissioner General is satisfied by the  | status: CONFIRMED | verified_by: yes
- **Note:** R28 2026-12-06: the Act says a person with reasonable ground may apply and the Commissioner General, once satisfied, SHALL grant the extension. The '7 days before expiry' rule is NOT in the Act text (the locked fact's own verified_by already said so), so it is dropped. **The served index row still says 'Apply within 7 days before expiry': R37, queued in docs/r28_queue.md for the next R15 regen**
- **Checks:** OK

### 21. `permit_class_b_employed` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** permit class b employed: Class B Residence Permit is for EMPLOYED EXPATRIATES working for companies — NOT for investors
- **Swahili statement:** Kibali cha ukazi Class B ni cha wageni walioajiriwa na kampuni.
- **Source:** Immigration Act Cap.54 R.E.2023, s.36(1): specified employment offered by an employer in Tanzania, subject to Commissioner General satisfaction on qualifications/skill and benefit to Tanzania -- STATUTE-TIER, upgraded from the Imm | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 22. `permit_class_a_investor` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B
- **Swahili statement:** Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri.
- **Source:** Immigration Act Cap.54 R.E.2023, s.35(1): self-employed trade/business/profession/agriculture/investment, subject to security deposit and Commissioner General approval -- STATUTE-TIER, upgraded from the Immigration Service Departm | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 23. `permit_class_c_categories` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** permit class c categories: Class C Residence Permit is for researchers, retired persons, missionaries, former employees winding up affairs, individuals attending medical treatment, volunteers, intern students, parties/witnesses in court, buyers of real estate, and other similar categories -- NOT for employed foreign workers.
- **Swahili statement:** Kibali cha ukazi Class C ni cha watafiti, wastaafu, wamisionari, waliokuwa waajiriwa wanaomaliza mambo yao, wanaopata matibabu, wajitolea, wanafunzi wa mafunzo kwa vitendo, wanaohusika mahakamani, wanunuzi wa mali isiyohamishika na makundi mengine yanayofanana.
- **Source:** data/source_documents/immigration/residence_permit_guidelines.pdf (Immigration Service Department, for the detailed category list); Immigration Act Cap.54 R.E.2023 s.37(1) (for the residual-class definition itself); https://www.im | status: CONFIRMED -- corrected 2026-08-31 (see c | verified_by: yes
- **Note:** -
- **Checks:** OK

### 24. `corporate_tax_rate` (income_tax) — **APPROVED**

- **Fact (served index row):** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa zao kwa umma hulipa asilimia 25 kwa miaka mitatu tangu tarehe ya kuorodheshwa.
- **Swahili statement:** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).
- **Source:** Income Tax Act, Cap.332 R.E.2019, First Schedule para 3 | status: CONFIRMED | verified_by: yes
- **Note:** R37 2026-12-06: the served 25% float is CORRECT (Finance Act 2025 s.60(d)(i), read from the Act); it was the locked fact dse_25_rate_three_years_only whose source quote was stale (30%, R.E.2023). Figures also trace to that fact's corrected text
- **Checks:** OK

### 25. `wht_deadline` (withholding_tax) — **APPROVED**

- **Fact (served index row):** wht deadline: Withholding tax must be remitted within 7 DAYS after end of the calendar month — NOT 7th of following month
- **Swahili statement:** Kodi ya zuio inapaswa kuwasilishwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.
- **Source:** https://www.tra.go.tz/page/withholding-tax | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 26. `loss_carryforward_finance_act_2024` (income_tax) — **APPROVED**

- **Fact (served index row):** loss carryforward finance act 2024: After 4 consecutive years of tax losses only 60% of year 5 income can be offset against losses (Finance Act 2024)
- **Swahili statement:** Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara (Sheria ya Fedha 2024).
- **Source:** https://www.tra.go.tz/page/corporation-tax | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 27. `brela_share_transfer_legal_effect` (company_registration) — **APPROVED**

- **Fact (served index row):** Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.
- **Swahili statement:** Kampuni iliyohamisha au kuhamishiwa hisa inapaswa kumjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance).
- **Source:** Companies Act Cap.212 R.E.2023 s.86(1)-(2) (section inserted by Act No. 5 of 2021 s.32): 'A company which has transferred or transmitted its shares shall, within twenty-eight days from the date of transfer or transmission, notify  | status: CORRECTED 2026-12-06 (R28): the 'may lac | verified_by: yes
- **Note:** R28 2026-12-06: Companies Act Cap.212 R.E.2023 (cached PDF, header read): a company which has transferred or transmitted its shares shall, within twenty-eight days, notify the Registrar; the notification is attached with a copy of a tax clearance certificate. **The earlier claim 'may lack legal effect against third parties' is NOT in this section and has no primary source: the locked fact's source was the BRELA homepage. R37: the served index row is queued in docs/r28_queue.md**
- **Checks:** OK

### 28. `paye_all_bands_sequence` (paye) — **APPROVED**

- **Fact (served index row):** paye all bands sequence: PAYE bands (monthly): 0% up to TZS 270K | 8% TZS 270K-520K | 20% TZS 520K-760K | 25% TZS 760K-1M | 30% above TZS 1M
- **Swahili statement:** Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.
- **Source:** Income Tax Act Cap.332 R.E.2023, First Schedule (made under s.4(6)), paragraph 1(1) -- resident individual tax rates, stated in the Act as ANNUAL bands (last amended by Finance Act 2023 s.31) | status: CONFIRMED | verified_by: yes
- **Note:** approved card_004 text VERBATIM (founder, 2026-12-06)
- **Checks:** long (446 chars)

### 29. `paye_nonresident_flat_rate` (paye) — **APPROVED**

- **Fact (served index row):** paye nonresident flat rate: Non-resident employees pay PAYE at a flat 15% rate — NOT the progressive bands. This is a final withholding tax (Income Tax Act Cap.332, First Schedule para 4(a)(ii), the rate table for section 81 'Withholding by employers' -- a resident withholdee follows 'the rates prescribed in regulations' i.e. the First Schedule para 1 progressive bands; a non-resident withholdee is flat 15%. Para 4 sits under Division II of Part VII, the final-withholding-payments framework, which is the statutory 
- **Swahili statement:** Mfanyakazi asiye mkazi hulipa PAYE kwa kiwango kimoja cha asilimia 15, ambacho ni zuio la mwisho.
- **Source:** Income Tax Act, Cap.332, First Schedule para 4(a)(ii) (rate table for s.81 'Withholding by employers') | status: CONFIRMED -- grounded to primary statute | verified_by: yes
- **Note:** the fact's paragraph numbers are not carried
- **Checks:** OK

### 30. `brela_striking_off_non_filing` (company_registration) — **APPROVED**

- **Fact (served index row):** Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina muda maalum. Kampuni isipowasilisha ritani za mwaka (annual returns) inaweza kuhesabiwa haifanyi kazi (defunct) na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa chini ya Sheria ya Makampuni (Sura 212). Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.
- **Swahili statement:** Kampuni isiyowasilisha ritani za mwaka inaweza kuhesabiwa haifanyi kazi na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa. Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.
- **Source:** Companies Act Cap 212 ss.128/400/400A; BRELA gazette notice brela.go.tz/uploads/documents/sw-1653651054-1.pdf | status: CONFIRMED | verified_by: yes
- **Note:** from the Swahili index row; the chapter number is not carried (R44)
- **Checks:** figure not near the front

### 31. `wcf_disease_reporting_deadline` (wcf) — **APPROVED**

- **Fact (served index row):** wcf disease reporting deadline: Occupational disease reporting to WCF is a TWO-STAGE chain, not a flat 7-day deadline. Per the Workers Compensation Regulations, 2016 (GN 185/2016), Reg.16: the EMPLOYEE must notify the EMPLOYER within 14 working days of diagnosis (Reg.16(1)); the EMPLOYER must then notify WCF within 7 working days of RECEIVING that employee notice (Reg.16(2)) -- so the true worst-case window from diagnosis to WCF notification is up to 21 working days, NOT 7. Workplace death must be reported to WCF w
- **Swahili statement:** Ugonjwa wa kazini huripotiwa kwa hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi baada ya ugonjwa kutokea, kisha mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa. Kifo kinachotokana na ajali au ugonjwa wa kazini kinajulishwa kwa mwajiri au kwa WCF ndani ya miezi 12 tangu kifo, na madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali, ugonjwa au kifo.
- **Source:** Workers Compensation Regulations, 2016 (Government Notice No. 185 of 2016), Regulations 16, 17, 19 -- made under Workers Compensation Act No. 20 of 2008 ss.35, 39, 40 | status: CONFIRMED -- corrected 2026-08-29 (see c | verified_by: yes
- **Note:** R28 2026-12-06 DONE, GN 185/2016 read from the cached PDF: reg 16(1) employee to employer within fourteen working days; reg 16(2) employer to the Director General within seven working days after receipt; reg 17(2) notification of death to the employer or the Director General within twelve months from the date of death; reg 19(1) claim within twelve months. The 12 months is for NOTIFYING a death, so the earlier wording 'Kifo kiripotiwe WCF' was imprecise and is replaced
- **Checks:** long (393 chars)

### 32. `gn605a_increment_range` (minimum_wage) — **APPROVED**

- **Fact (served index row):** gn605a increment range: GN 605A individual sector increments range from TZS 20,000 (lowest sector) to TZS 195,000 (highest sector) per month
- **Swahili statement:** Ongezeko la kila sekta chini ya GN 605A ni kati ya TZS 20,000 (sekta ya chini zaidi) na TZS 195,000 (sekta ya juu zaidi) kwa mwezi.
- **Source:** https://www.pkfea.com/publications/2025/new-minimum-wage-order-2025-key-highlights-for-tanzania-s-private-sector/ | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 33. `rent_wht_rate` (withholding_tax) — **APPROVED**

- **Fact (served index row):** Unalipa pango la ofisi, duka, godown au jengo la biashara? Mkate mwenye nyumba ASILIMIA 10 ya pango kabla ya kumlipa (kodi ya zuio). Kiwango ni asilimia 10 kwa mkazi NA kwa asiye mkazi -- hakuna tofauti ya ukaazi kwenye pango. Lakini wajibu huu unamhusu tu mlipaji ambaye ni WAKALA WA KUZUIA (withholding agent); mtu wa kawaida asiye wakala hazuii kitu.
- **Swahili statement:** Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango kabla ya kumlipa mwenye nyumba, kwa mkazi na kwa asiye mkazi.
- **Source:** Income Tax Act Cap.332 R.E.2023, First Schedule para 4(b)(ii): 'in the case of interest, rent or a commuted pension paid to a resident withholdee or interest or rent paid to a non-resident withholdee – ten percent'; cross-checked  | status: None | verified_by: yes
- **Note:** from the Swahili index row; the fact has no status field (R29): read `verified_by`
- **Checks:** OK

### 34. `wcf_accident_reporting` (wcf) — **APPROVED**

- **Fact (served index row):** Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Swahili statement:** Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa au ajue ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi.
- **Source:** Workers Compensation Act Cap.263 R.E.2023, s.34(1): 'an employer shall, within seven days after receiving a notice of an accident from the employee or having learned in some other way that an accident has occurred, report the acci | status: None | verified_by: yes
- **Note:** R2 stricter-deadline rule: 'siku 7' (Act) over 'siku 7 za kazi' (Regulation) for the employer's report; the fact has no status field (R29)
- **Checks:** OK

### 35. `osha_registration_threshold_b004` (osha) — **APPROVED**

- **Fact (served index row):** OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.
- **Swahili statement:** Kila mwajiri anasajili mahali pa kazi na OSHA; sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.
- **Source:** Occupational Safety and Health Act No.5 of 2003 s.2(1), s.16, s.18 (advisor read 2026-12-06); osha.go.tz FAQ Q10 | status: None | verified_by: yes
- **Note:** APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact.
- **Checks:** OK

### 36. `dse_25_rate_three_years_only` (income_tax) — **APPROVED**

- **Fact (served index row):** dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date
- **Swahili statement:** Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa.
- **Source:** Income Tax Act Cap.332, First Schedule para 3(2)(a), AS AMENDED by Finance Act 2025 (No. 11) s.60(d)(i), in force 1 July 2025: a newly listed company with the Dar es Salaam Stock Exchange with at least TWENTY FIVE percent of its e | status: CONFIRMED -- corrected 2026-12-06 | verified_by: yes
- **Note:** -
- **Checks:** OK

### 37. `gn487a_transitional_provision` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** gn487a transitional provision: Non-citizens with valid licences at 28 July 2025 may continue until licence expiry. No renewal permitted. No new licences issued for prohibited activities.
- **Swahili statement:** Wasio raia wenye leseni halali tarehe 28 Julai 2025 wanaruhusiwa kuendelea hadi leseni itakapoisha; hakuna kuhuisha, na hakuna leseni mpya kwa shughuli zilizokatazwa.
- **Source:** GN No. 487A of 2025, ss.3(2) and 4 ("licensing authorities shall not issue or renew a licence..." / "a non-citizen who holds a valid licence...shall continue...up to such time when the licence expires") | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 38. `efd_threshold_tzs_11m` (efd) — **APPROVED**

- **Fact (served index row):** Kizingiti cha kuanza kutumia mashine ya EFD: EFD haina kizingiti cha mauzo kwa mwaka. SI TZS 200,000,000 — hiyo ni kizingiti cha kusajili VAT, si EFD. Na SI TZS 11,000,000.
- **Swahili statement:** Mashine ya EFD haina kizingiti cha mauzo kwa mwaka.
- **Source:** Tax Administration Act, Cap.438 R.E.2023, s.44 'Issuance of Fiscal Receipt' (OSG e-library, elibrary.osg.go.tz -- read directly; renumbered from s.36 in R.E.2019 by Finance Act 2023 s.54); Income Tax Act Cap.332, First Schedule pa | status: CORRECTED 2026-08-29 -- prior fact asser | verified_by: yes
- **Note:** the fact's rebuttals of TZS 200,000,000 and TZS 11,000,000 are not carried (R2)
- **Checks:** OK

### 39. `efd_not_every_business` (efd) — **APPROVED**

- **Fact (served index row):** Je nahitaji mashine ya risiti (EFD)? Ndiyo, kwa default, bila kujali kiasi cha mauzo yako (hata ukiuza milioni 15) na hata kama huna namba ya VAT -- HAKUNA kizingiti cha mauzo unaosubiri kufikia. Msamaha ni TU kwa taarifa rasmi ya TRA (Commissioner-General) inayokutaja wewe au kundi lako.
- **Swahili statement:** Kila biashara inatakiwa kutumia mashine ya EFD kwa kawaida, bila kujali kiasi cha mauzo na hata bila namba ya VAT; msamaha ni kwa taarifa rasmi ya TRA inayokutaja wewe au kundi lako tu.
- **Source:** Tax Administration Act, Cap.438 R.E.2023, s.44(2) -- read directly, 2026-08-29 | status: CORRECTED 2026-08-29 -- was calibrated f | verified_by: yes
- **Note:** from the Swahili index row; the fact has no status field (R29)
- **Checks:** OK

### 40. `efd_receipt_per_transaction_no_minimum` (efd) — **APPROVED**

- **Fact (served index row):** Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD) au inaruhusiwa kuandika kwa mkono? Lazima risiti ya mashine ya EFD KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini. Kuandika kwa mkono kunaruhusiwa TU kwa aliyeondolewa na taarifa rasmi ya TRA.
- **Swahili statement:** Kila muamala unahitaji risiti ya mashine ya EFD, bila kujali kiasi; hakuna kiwango cha chini. Kuandika kwa mkono kunaruhusiwa tu kwa aliyeondolewa na taarifa rasmi ya TRA.
- **Source:** Tax Administration Act, Cap.438 R.E.2019, s.36(1) and s.36(2) (renumbered s.44(1)/s.44(2) in R.E.2023, Finance Act 2023 s.54) | status: None | verified_by: yes
- **Note:** from the Swahili index row; the fact has no status field (R29)
- **Checks:** OK

### 41. `vat_withholding_remittance_deadline` (vat) — **APPROVED**

- **Fact (served index row):** vat withholding remittance deadline: VAT withholding remitted to TRA within 10 days after the end of each tax period (WEF 1 July 2026, Finance Act 2026 s.95, repealing and replacing VAT Act s.71(5)). Before 1 July 2026 the deadline was the 20th of the following month, same as the VAT return (Finance Act 2025's original s.71(5): remit 'at the time when the value added tax return is due to be filed') -- that was correct THEN, it is not correct NOW. A withholding VAT statement (a new, separate filing obligation, s.71(
- **Swahili statement:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.
- **Source:** Value Added Tax Act, Cap.148, s.71(5), as repealed and replaced by Finance Act 2026 s.95, in force 1 July 2026 | status: CONFIRMED -- corrected 2026-09-01 (deadl | verified_by: yes
- **Note:** the fact's earlier 20th-of-month rule is NOT carried (history)
- **Checks:** OK

*Mechanical checks failing: 6 of 41. Approved: 40 of 41.*