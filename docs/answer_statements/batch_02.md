# Answer statements, batch 02 (42 facts; 41 approved by the founder)

One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text (`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.

### 1. `p45_not_tanzanian` (paye) — **APPROVED**

- **Fact (served index row):** p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employment-income withholding certificate (Income Tax Act) -- there is no 'P9' form name in Tanzanian law either; 'P9' is Kenyan (KRA) terminology, the same defect already found and corrected in this project's paye_p9_deadline fact.
- **Swahili statement:** Mfanyakazi anapoacha kazi, mwajiri humpa cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).
- **Source:** https://www.tra.go.tz/page/pay-as-you-earn-paye; Income Tax Act Cap.332 R.E.2023 s.110(3)(b) (the same provision was s.85(3)(b) in the R.E.2015 numbering: renumbering trap, see paye_p9_deadline whose direct read of the R.E.2023 te | status: CORRECTED 2026-09-01 (Tier 3) | verified_by: yes
- **Note:** R28 2026-12-06: the same provision as paye_p9_deadline (thirty days from the end of employment); the fact's 'P45 is a UK form / P9 is Kenyan' remarks are rebuttals and are not carried
- **Checks:** OK

### 2. `permit_class_d_does_not_exist` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary)
- **Swahili statement:** Aina za vibali vya ukazi ni tatu: Class A (mwekezaji), Class B (mgeni aliyeajiriwa) na Class C (watafiti, wajitolea na makundi mengine yanayofanana).
- **Source:** Immigration Act Cap.54 R.E.2023, s.33(1): 'There shall be three classes of residence permits to be known respectively as Class A permits, Class B permits and Class C permits.' -- STATUTE-TIER, upgraded same day from the Immigratio | status: None | verified_by: yes
- **Note:** stated positively; the fact's 'no Class D' is a negation
- **Checks:** OK

### 3. `gn487a_visa_revocation` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** gn487a visa revocation: Visa and resident-permit revocation is a MANDATORY consequence upon conviction under GN487A s.3(3)(a) -- the Order's own text says a convicted non-citizen 'shall be liable to' a fine or imprisonment 'AND revocation of visa and resident permit.' It only attaches on CONVICTION, not on mere accusation, investigation, or GN487A's existence.
- **Swahili statement:** Mgeni anayepatikana na hatia chini ya GN 487A hufutiwa visa na kibali cha ukazi, pamoja na faini au kifungo; kufutwa huanza baada ya kupatikana na hatia.
- **Source:** GN No. 487A of 2025 (Business Licensing (Prohibition of Business Activities for Non-Citizens) Order), s.3(3)(a) -- fbattorneys.co.tz/gn487a | status: CONFIRMED -- corrected 2026-08-31 (see c | verified_by: yes
- **Note:** section number not carried (R44)
- **Checks:** OK

### 4. `vat_late_registration_penalty` (vat) — **APPROVED**

- **Fact (served index row):** vat late registration penalty: Penalty for failure to apply for VAT registration (Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2)): if the failure is knowing or reckless, a fine of 100 to 200 currency points or imprisonment of 1 to 2 years, or both; in any other case, a fine of 50 to 100 currency points or imprisonment of 1 to 3 months, or both. One currency point is TZS 20,000 (Second Schedule, raised from 15,000 by Finance Act 2024 s.97 from 1 July 2024; the Minister may adjust it by gazetted order, s.4(4
- **Swahili statement:** Kushindwa kuomba usajili wa VAT ni kosa: faini ya alama (currency points) 50 hadi 100, yaani TZS 1,000,000 hadi 2,000,000, au kifungo cha mwezi 1 hadi 3, au vyote viwili; ukifanya kwa makusudi au kwa uzembe ni alama 100 hadi 200, yaani TZS 2,000,000 hadi 4,000,000, au kifungo cha mwaka 1 hadi 2, au vyote viwili.
- **Source:** Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2) (tra.go.tz/images/uploads/acts/Tax_Administration_Act.pdf; the offence is in the TAA, not the VAT Act Cap.148, whose R.E.2023 text has no penalty for failing to register); cu | status: CONFIRMED | verified_by: yes
- **Note:** R28 READ 2026-12-06: the OLD text (fine up to TZS 200,000, 2-12 months, interest) matched no current text and resembled the repealed 1997 VAT Act; the offence is Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2), with the currency point at TZS 20,000 (Second Schedule as amended by Finance Act 2024 s.97). Statement REWRITTEN, needs a fresh approval. The 'no 2.5% monthly rate' rebuttal and the unverified 'interest' limb are not carried
- **Checks:** OK

### 5. `vat_withholding_formula_correct` (vat) — **APPROVED**

- **Fact (served index row):** vat withholding formula correct: VAT withholding rate applies to the CONSIDERATION (invoice value exclusive of VAT), NOT the VAT amount. The standard 18% VAT is split between TRA and the supplier. Goods: 3% x consideration withheld, supplier receives 15% x consideration (3 + 15 = 18). Services: 6% x consideration withheld, supplier receives 12% x consideration (6 + 12 = 18). Example goods: TZS 5M invoice, VAT = TZS 900,000; withholding = 3% x 5,000,000 = TZS 150,000; supplier receives TZS 750,000 of the VAT. Exampl
- **Swahili statement:** VAT ya zuio inakokotolewa kwenye thamani ya mauzo isiyojumuisha VAT: kwa bidhaa ni asilimia 3 (muuzaji hupokea asilimia 15), kwa huduma ni asilimia 6 (muuzaji hupokea asilimia 12). Mfano wa bidhaa za TZS 5,000,000: zuio ni TZS 150,000.
- **Source:** https://www.tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2025.pdf | status: CONFIRMED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 6. `wcf_threshold_no_minimum` (wcf) — **APPROVED**

- **Fact (served index row):** wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee count threshold. Contrast with SDL which requires 10+ employees. WCF: 0.5% of earnings (basic salary and fixed monthly allowances), paid monthly, from employee 1. SDL: 3.5% of total gross monthly emoluments (allowances included), from employee 10.
- **Swahili statement:** WCF inawahusu waajiri wote Tanzania Bara tangu mfanyakazi wa kwanza; hakuna idadi ya chini ya wafanyakazi. Kiwango ni asilimia 0.5 ya mapato kila mwezi.
- **Source:** wcf.go.tz official portal; VELMA Law; Workers Compensation Act No.20 of 2008; V.A Business Consultants July 2025; Lenvica.com | status: CONFIRMED | verified_by: yes
- **Note:** the comparison with SDL is not carried
- **Checks:** figure not near the front

### 7. `wcf_rate_0_5_percent_confirmed` (wcf) — **APPROVED**

- **Fact (served index row):** WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **Swahili statement:** Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara.
- **Source:** Workers Compensation (Payment of Tariff) Regulations, 2015 (GN 169/2015), made under Workers Compensation Act 2008 s.94 -- sets the base public/private split; the specific 2021 and 2022 amending regulations that produced the curre | status: PARTIAL -- current 0.5% figure CONFIRMED | verified_by: yes
- **Note:** from the Swahili index row; the fact has no status field (R29)
- **Checks:** OK

### 8. `wcf_paid_to_fund_not_tra` (wcf) — **APPROVED**

- **Fact (served index row):** wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to TRA. WCF and SDL are different levies collected by different institutions: WCF = 0.5% of gross emoluments, paid to the WCF Fund, funds workplace-injury compensation; SDL = 3.5% of gross emoluments (employers with 10+ employees), paid to TRA, funds skills development. The employee does NOT contribute to WCF — it is a criminal offence for an employer to deduct
- **Swahili statement:** Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hachangii WCF.
- **Source:** https://www.wcf.go.tz/pages/contribution; Workers Compensation Act No.20 of 2008 | status: CONFIRMED | verified_by: yes
- **Note:** the portal address is not carried (an authority is appended by code); 'not TRA' is a rebuttal and is not carried
- **Checks:** OK

### 9. `osha_vs_wcf_roles` (osha) — **APPROVED**

- **Fact (served index row):** OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Swahili statement:** OSHA husajili mahali pa kazi, hukagua na hutoa leseni ya utii kila mwaka; fidia ya ajali na magonjwa ya kazini hulipwa na WCF, ambapo mwajiri huchangia asilimia 0.5 ya mishahara. Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika.
- **Source:** osha.go.tz FAQ (OSHA does not compensate; refer to WCF) item 17; osha.go.tz services (s.16 OSH Act 2003); wcf.go.tz | status: CONFIRMED | verified_by: yes
- **Note:** APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact.
- **Checks:** figure not near the front

### 10. `small_headcount_still_register` (osha) — **APPROVED**

- **Fact (served index row):** Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Swahili statement:** Hata mwajiri mwenye mfanyakazi mmoja au wawili anasajili mahali pa kazi OSHA, na WCF huanza tangu mfanyakazi wa kwanza.
- **Source:** osha.go.tz (all workplaces, s.16 OSH Act 2003); wcf.go.tz (from first employee); cross-ref osha_vs_wcf_roles + wcf_threshold_no_minimum | status: CONFIRMED | verified_by: yes
- **Note:** APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact.
- **Checks:** OK

### 11. `vat_threshold_200m_july2024_increase` (vat) — **APPROVED**

- **Fact (served index row):** vat threshold 200m july2024 increase: VAT registration threshold was increased from TZS 100M to TZS 200M effective 1 JULY 2023 (NOT July 2024) by Government Notice No. 448Y of 2023, amending Regulation 14 of the VAT (General) Regulations 2015. Current thresholds: TZS 200M per 12 months OR TZS 100M per any 6-month rolling period (the 6-month figure is structurally half of the 12-month figure, per VAT Act s.28(2)(b)). Zanzibar has its own, separately-administered VAT threshold, reported by the Zanzibar Revenue Author
- **Swahili statement:** Kizingiti cha kusajili VAT ni TZS 200M kwa miezi 12 au TZS 100M kwa kipindi chochote cha miezi 6, tangu 1 Julai 2023 (GN 448Y ya 2023).
- **Source:** Government Notice No. 448Y of 2023 (The Value Added Tax (General) (Amendment) Regulations, 2023), s.4, amending Regulation 14 of the VAT (General) Regulations 2015 (GN 225/2015), made under VAT Act Cap.148 s.94/s.28(4) | status: CONFIRMED -- corrected 2026-08-31 (see c | verified_by: yes
- **Note:** the fact's 'NOT July 2024', the earlier 100M and the Zanzibar threshold are not carried (history / SC03)
- **Checks:** OK

### 12. `GN605A_effective_date` (minimum_wage) — **APPROVED**

- **Fact (served index row):** GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022 in its entirety. The 2022 order has NO force after 31 December 2025.
- **Swahili statement:** GN 605A ilitangazwa tarehe 13 Oktoba 2025 na ilianza kutumika tarehe 1 Januari 2026.
- **Source:** Government Notice No. 605A, 'The Labour Institutions (Minimum Wage for Private Sector) Order, 2025', published 13/10/2025 (Special Supplement No. 9 to Special Gazette No. 6 Vol. 106), official copy on kazi.go.tz (data/source_docum | status: LOCKED | verified_by: yes
- **Note:** the revoked 2022 order is not named (R5)
- **Checks:** OK

### 13. `GN605A_sector_count` (minimum_wage) — **APPROVED**

- **Fact (served index row):** Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina kiwango chake tofauti na sekta nyingine.
- **Swahili statement:** Kima cha chini cha mshahara chini ya GN 605A hakina kiwango kimoja kwa nchi nzima: kila sekta ina chake, sekta 16.
- **Source:** Labour Institutions (Minimum Wage for Private Sector) Order, 2025, GN No. 605A (published 13/10/2025), First and Second Schedule | status: LOCKED | verified_by: yes
- **Note:** from the Swahili index row. Founder 2026-12-06: 'sekta ndogo 46' DROPPED (the Order states no sub-sector count), the served row and the locked fact fixed. R28 READ 2026-12-05 (First and Second Schedule of the GN 605A PDF): 16 sectors in the First Schedule; the Second Schedule has 50 rates, 46 of them lettered sub-items under 12 sectors (the other 4 sectors have one rate each), so 46 is a count of sub-items, not a figure the Order states; no flat national rate (item 16 covers any other sector)
- **Checks:** OK

### 14. `GN605A_rate_range` (minimum_wage) — **APPROVED**

- **Fact (served index row):** Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wengine wa nyumbani); cha juu ni TZS 765,900 (sekta ya nishati, kampuni za kimataifa). TZS 175,000 ni kiwango cha kilimo na cha sekta yoyote isiyotajwa kwenye Agizo, si cha chini kabisa.
- **Swahili statement:** Viwango vya kima cha chini chini ya GN 605A ni kati ya TZS 80,000 (wafanyakazi wengine wa nyumbani) na TZS 765,900 (sekta ya nishati, kampuni za kimataifa); sekta isiyotajwa ni TZS 175,000 kwa mwezi.
- **Source:** PKF Eastern Africa GN 605A PDF Oct 2025 | status: LOCKED | verified_by: NO
- **Note:** -
- **Checks:** OK

### 15. `GN605A_key_sector_rates` (minimum_wage) — **APPROVED**

- **Fact (served index row):** GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, restaurants and one- and two-star hotels and lodgings (Second Schedule item 5(c)): TZS 195,000. Mining (prospecting): TZS 695,000. Energy international: TZS 765,900. Commercial banks: TZS 733,000. Construction Class I: TZS 515,000. Telecommunication: TZS 644,000. Industrial: TZS 200,000.
- **Swahili statement:** Baadhi ya viwango vya kima cha chini kwa mwezi chini ya GN 605A: kilimo TZS 175,000; hoteli za nyota 5 na 4 TZS 375,000; baa, migahawa na hoteli za nyota moja na mbili TZS 195,000; uchimbaji na utafutaji wa madini TZS 695,000; benki za biashara TZS 733,000; ujenzi Daraja la I TZS 515,000; mawasiliano ya simu TZS 644,000; nishati ya kimataifa TZS 765,900.
- **Source:** Labour Institutions (Minimum Wage for Private Sector) Order, 2025, GN No. 605A (published 13/10/2025), First and Second Schedule | status: LOCKED | verified_by: yes
- **Note:** R28 READ 2026-12-05 from the GN 605A PDF itself (data/source_documents/labour/gn605a_2025_kazi_go_tz_official.pdf, Second Schedule): all NINE figures of the first draft matched the Order (the industrial-sector 200,000 = item 13 was then dropped for length, so the text carries eight) (175,000 = 1(a); 375,000 = 5(a); 195,000 = 5(c), which groups bars and restaurants with one- and two-star hotels and lodgings, so the wording was widened from 'hotel bars'; 695,000 = 10(a); 733,000 = 12(b)(i); 515,000 = 9(a); 644,000 = 3(b); 200,000 = 13; 765,900 = 7(a)). FOUNDER 2026-12-06: the locked fact now carries verified_by from this read, the Order as its source and the item 5(c) wording; NO card is pinned to this fact (cards 018/019 pin other facts; my earlier 'pinned by a card' was wrong), so no card needs re-approval; this statement still needs the founder's approval of its new text
- **Checks:** OK

### 16. `OSHA_penalties` (osha) — **APPROVED**

- **Fact (served index row):** Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa kila siku (Sheria ya Afya na Usalama Mahali pa Kazi).
- **Swahili statement:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.
- **Source:** TanzLII CURRENT consolidation of the Occupational Health and Safety Act, Cap. 297 (Act No. 5 of 2003), eng@2023-12-31, ss.11 and 17 copied by the founder 2026-12-06 (amendment notes: Act No. 4 of 2017 s.40 [the Finance Act 2017] a | status: CONFIRMED against the TanzLII consolidat | verified_by: yes
- **Note:** APPROVED by the founder 2026-12-06 on s.17(6) of the TanzLII consolidation eng@2023-12-31 of Cap. 297 (founder copy 2026-12-06; includes Act No. 4 of 2017 s.40 and Act No. 5 of 2022 s.91). Wording: 'hadi TZS 100,000 kwa siku' (the text says up to; the draft said a flat amount). The Act number is not carried.
- **Checks:** OK

### 17. `VAT_withholding_base_disputed` (vat) — **APPROVED**

- **Fact (served index row):** VAT withholding base disputed: RESOLVED (2026-07-25) by primary legislation: the base is the CONSIDERATION (invoice value exclusive of VAT), not the VAT amount. Finance Act 2025 s.124 (VAT Act s.5(5)) splits the 18% standard rate — the withholding agent withholds 3% (goods) / 6% (services) of the supply and the supplier receives 15% / 12% respectively (3+15 = 6+12 = 18). The earlier 'dispute' arose from practitioner summaries loosely phrasing the split as '3% of the VAT'; the VAT-amount reading is inconsistent with
- **Swahili statement:** Msingi wa VAT ya zuio ni thamani ya mauzo isiyojumuisha VAT: wakala hukata asilimia 3 (bidhaa) au asilimia 6 (huduma), na muuzaji hupokea asilimia 15 au 12 ya VAT ya asilimia 18.
- **Source:** https://www.tra.go.tz/images/uploads/acts/THE_FINANCE_ACT,_2025.pdf | status: RESOLVED — consideration base confirmed  | verified_by: yes
- **Note:** the fact's 'dispute resolved' history is not carried
- **Checks:** OK

### 18. `NSSF_split_triggers` (nssf) — **APPROVED**

- **Fact (served index row):** NSSF split triggers: NSSF's statutory total is 20% of gross wage, of which the employer's share deductible from wages is 10% (First Schedule). THE RULE, from s.12(2)-(3): the employer MAY OPT to contribute at a greater rate than the First Schedule amount, up to the whole contribution rate. So an employer paying 15% with the employee paying 5%, or an employer paying the full 20% with the employee paying nothing, is acting lawfully. s.12(3) limits the option: it does not apply to a member whose contribution rate at a
- **Swahili statement:** Jumla ya NSSF ni asilimia 20 ya mshahara ghafi; mgao wa kawaida ni asilimia 10 mwajiri na asilimia 10 mwajiriwa. Mwajiri anaweza kuchagua kuchangia zaidi, mfano asilimia 15 na mwajiriwa asilimia 5, au asilimia 20 yote; jumla haibadiliki.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.12(1)-(3) and First Schedule | status: CONFIRMED AS A RULE (statute-tier, 2026- | verified_by: yes
- **Note:** section numbers not carried (R44)
- **Checks:** OK

### 19. `BRELA_fees_hedge` (company_registration) — **APPROVED**

- **Fact (served index row):** BRELA fees hedge: BRELA registration and filing fees change periodically via ministerial order. Training pairs must direct users to brela.go.tz or the ORS portal for current fees rather than stating specific TZS amounts. The annual return filing fee has been approximately TZS 22,000 but this must be verified before quoting in any business context.
- **Swahili statement:** Ada za BRELA hubadilika mara kwa mara kwa amri ya waziri, kwa hiyo kiasi cha sasa kinapaswa kuangaliwa kwenye tovuti ya BRELA kabla ya kulipa.
- **Source:** miamia.co.tz 2024; brela.go.tz ORS portal | status: HEDGE — do not state specific amounts in | verified_by: NO
- **Note:** a HEDGE fact by design: no figure
- **Checks:** OK

### 20. `vat_withholding_certificate_timing` (vat) — **APPROVED**

- **Fact (served index row):** Cheti cha VAT ya zuio kinatolewa lini na kiasi kilichozuiwa kinalipwa lini? Cheti: NOT LATER THAN the date on which VAT becomes payable. Kiasi kilichozuiwa kinalipwa TRA within 10 days after the end of each tax period, tangu 1 Julai 2026 (Finance Act 2026 s.95). Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.
- **Swahili statement:** Cheti cha VAT ya zuio kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango cha zuio na kiasi kilichozuiwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.
- **Source:** https://www.tra.go.tz/page/value-added-tax-vat | status: LOCKED | verified_by: yes
- **Note:** R37 2026-12-05 (advisor, LIVE ERROR): the earlier text sent the withheld amount to the 20th; Finance Act 2026 s.95 made it within ten days after the end of each tax period from 1 July 2026 (same figure as approved batch-1 item 41); the 10 and the date trace to vat_withholding_remittance_deadline. The statement text CHANGED, so it needs a fresh approval; the served index row 80 carries the old text until the next R15 regen
- **Checks:** figure not near the front

### 21. `brela_partnership_registration` (company_registration) — **APPROVED**

- **Fact (served index row):** brela partnership registration: A general partnership (ushirikiano wa kibiashara) in Tanzania can be registered with BRELA under the Business Names Registration Act or incorporated as a Limited Partnership. Required documents typically include: partnership deed, names and addresses of all partners, business name, nature of business, TIN for each partner. Exact current procedure and fees must be verified at brela.go.tz or via the ORS portal (ors.brela.go.tz) as requirements change by ministerial order.
- **Swahili statement:** Ushirikiano wa kibiashara husajiliwa BRELA kama jina la biashara au kama ushirikiano wenye ukomo; nyaraka na ada zinategemea utaratibu wa sasa wa BRELA.
- **Source:** brela.go.tz — ORS portal | status: HEDGE — specific steps unverifiable from | verified_by: NO
- **Note:** REWRITTEN 2026-12-06 (founder): the document list is dropped (unverifiable, BRELA practice); a pointer only. Resent for approval.
- **Checks:** OK

### 22. `brela_business_structures` (company_registration) — **APPROVED**

- **Fact (served index row):** brela business structures: BRELA registers businesses in THREE main legal forms: (1) sole proprietorship / individual — registered as a business name under the Business Names (Registration) Act Cap.213; (2) partnership (firm) — also registered as a business name under Cap.213 (a firm is two or more persons in partnership); (3) limited liability company — incorporated under the Companies Act Cap.212. The choice between a business name and a company depends on the desired legal structure and liability, NOT on the num
- **Swahili statement:** BRELA husajili biashara katika aina tatu za kisheria: mmiliki mmoja na ushirikiano (kama jina la biashara), na kampuni yenye dhima ndogo (chini ya Sheria ya Makampuni). Uchaguzi hutegemea muundo wa kisheria na dhima unayotaka.
- **Source:** Business Names (Registration) Act Cap.213 (brela.go.tz); Companies Act Cap.212 (brela.go.tz) | status: CONFIRMED | verified_by: yes
- **Note:** the Act chapter numbers are not carried (R44)
- **Checks:** OK

### 23. `osha_licence_renewal_frequency` (osha) — **APPROVED**

- **Fact (served index row):** Leseni ya OSHA inahuishwa baada ya muda gani? Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka (Sheria ya Afya na Usalama Mahali pa Kazi). Kuendesha mahali pa kazi bila cheti cha usajili au leseni ya utii ni kosa.
- **Swahili statement:** Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka.
- **Source:** TanzLII CURRENT consolidation of the Occupational Health and Safety Act, Cap. 297 (Act No. 5 of 2003), eng@2023-12-31, ss.11 and 17 copied by the founder 2026-12-06 (amendment notes: Act No. 4 of 2017 s.40 [the Finance Act 2017] a | status: CONFIRMED against the 2003 Act text (adv | verified_by: yes
- **Note:** APPROVED by the founder 2026-12-06 on s.17(3) of the TanzLII consolidation eng@2023-12-31 of Cap. 297 (founder copy 2026-12-06; includes Act No. 4 of 2017 s.40 and Act No. 5 of 2022 s.91): the compliance licence is issued every twelve months.
- **Checks:** OK

### 24. `nssf_employer_registration_deadline` (nssf) — **APPROVED**

- **Fact (served index row):** nssf employer registration deadline: Every contributing employer must register with NSSF WITHIN ONE MONTH of becoming a contributing employer. NSSF Act Cap.50 R.E.2023 s.11(1): "every contributing employer shall, unless such employer has been registered under the existing Fund, within one month, register under this section in the prescribed manner." s.11(2) fixes when that month starts: "The period of one month mentioned in subsection (1) shall, in every case, begin upon the commencement of this Act or the date whe
- **Swahili statement:** Kila mwajiri anayechangia NSSF anasajiliwa ndani ya mwezi mmoja baada ya kuwa mwajiri mchangiaji.
- **Source:** NSSF Act, Cap.50 R.E.2023, s.11(1) and (2) | status: CONFIRMED (statute-tier, 2026-10-05) --  | verified_by: yes
- **Note:** section number not carried
- **Checks:** OK

### 25. `efd_approved_supplier_verification` (efd) — **APPROVED**

- **Fact (served index row):** efd approved supplier verification: To verify that an EFD supplier/distributor (msambazaji) is TRA-approved, businesses should check tra.go.tz/page/efd-vfd-suppliers, which publishes a "List of Approved EFD/VFD Suppliers" PDF. TRA defines an approved supplier as a certified entity "by commissioner General for import, distribute and sell EFD/VFD, install, configure, integrate, train users" and provide related support. Businesses should only purchase EFD machines from TRA-approved dealers -- purchasing from unapprove
- **Swahili statement:** Ili kujua kama msambazaji wa EFD ameidhinishwa, angalia orodha ya wasambazaji walioidhinishwa kwenye tovuti ya TRA. Nunua mashine kutoka kwa wauzaji walioidhinishwa tu; ukinunua kwa asiyeidhinishwa, TRA inaweza kutoiwasha mashine.
- **Source:** https://www.tra.go.tz/page/efd-vfd-suppliers | status: CONFIRMED -- specific URL now reachable, | verified_by: yes
- **Note:** the page address is not carried
- **Checks:** OK

### 26. `OSHA_annual_inspection` (osha) — **APPROVED**

- **Fact (served index row):** OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- **Swahili statement:** OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi Tanzania.
- **Source:** tiseza.go.tz eregulations; OHS Act No. 5 of 2003 | status: LOCKED | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 27. `OSHA_safety_officer_threshold` (osha) — **APPROVED**

- **Fact (served index row):** Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila wafanyakazi 50. Dukani au ofisini: 1 kwa kila 100. Mkaguzi anaweza kuagiza uteuzi hata kwa wafanyakazi 4 au chini ya hapo. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi. (NOT a professionally hired/dedicated 'safety officer'.)
- **Swahili statement:** Mwajiri halazimiki kumwajiri afisa maalum wa usalama. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao; kiwandani ni mwakilishi 1 kwa kila wafanyakazi 50, dukani au ofisini 1 kwa kila 100. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi.
- **Source:** Occupational Health and Safety Act, Cap.297 R.E.2023, s.11 | status: CORRECTED 2026-09-01 (Tier 3) -- un-hedg | verified_by: yes
- **Note:** APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact.
- **Checks:** OK

### 28. `BRELA_COSOTA_split` (trademarks_ip) — **APPROVED**

- **Fact (served index row):** BRELA COSOTA split: Intellectual property in Tanzania is split between two bodies. BRELA (Business Registrations and Licensing Agency) administers: trademarks (alama za biashara), patents (hati miliki), and industrial designs (miundo ya viwanda). COSOTA (Copyright Society of Tanzania) administers: copyright and neighbouring rights (haki za ubunifu na haki jirani). There is NO body called ORT — ort.go.tz does not exist as a Tanzanian IP registry.
- **Swahili statement:** BRELA husimamia alama za biashara, hataza na miundo ya viwanda; COSOTA husimamia hakimiliki na haki jirani.
- **Source:** ARIPO; WIPO; US Trade.gov Tanzania IP report; IBA | status: LOCKED | verified_by: yes
- **Note:** the fact's 'there is no body called ORT' is a rebuttal and is not carried
- **Checks:** OK

### 29. `SDL_source_law` (sdl) — **APPROVED**

- **Fact (served index row):** SDL source law: SDL (Skills Development Levy) is imposed under Section 14 of the Vocational Education Training Act, Cap. 82. It is collected by TRA. Rate: 3.5% of total gross monthly emoluments, allowances included (reduced from 4% by Finance Act 2023, effective 1 July 2023). Applies to employers with 10 or more employees on Mainland Tanzania.
- **Swahili statement:** SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya mwezi ikijumuisha posho, kwa waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara; hukusanywa na TRA.
- **Source:** https://www.tra.go.tz/page/skills-development-levy-sdl | status: LOCKED | verified_by: yes
- **Note:** the Act name, section and the earlier 4% are not carried
- **Checks:** OK

### 30. `VAT_zero_rated_vs_exempt_input_VAT` (vat) — **APPROVED**

- **Fact (served index row):** Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- **Swahili statement:** Anayeuza bidhaa za zero-rated (kiwango 0%) anaweza kudai VAT ya manunuzi (input VAT); anayeuza bidhaa zilizosamehewa (exempt) hawezi.
- **Source:** VAT Act, Cap.148 R.E.2019, ss.2, 5, 68, 70 | status: CONFIRMED (statute-tier, 2026-09-02) --  | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 31. `gn487a_mgeni_cap357_definition` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** gn487a mgeni cap357 definition: GN487A defines 'non-citizen' by reference to the Tanzania Citizenship Act Cap.357 R.E.2023. Cap.357 recognises three citizen categories: citizen by birth, citizen by descent, and citizen by naturalisation. A person holding Tanzanian citizenship under any of these three categories is NOT a non-citizen for GN487A purposes. Whether dual nationals holding a Tanzanian passport qualify as citizens depends on Cap.357 — this is a legal interpretation that must be verified with an immigration
- **Swahili statement:** GN 487A hufafanua asiye raia kwa kutumia Sheria ya Uraia wa Tanzania: raia kwa kuzaliwa, kwa ukoo au kwa kujiandikisha hahesabiwi kuwa asiye raia. Hali ya mwenye uraia pacha inahitaji kuthibitishwa na wakili wa uhamiaji.
- **Source:** GN No. 487A of 2025, s.2 (Interpretation) -- "'non-citizen' has the meaning ascribed to it under the Tanzania Citizenship Act"; Tanzania Citizenship Act Cap.357, ss.3-12 (citizen by birth/descent/naturalisation) | status: HEDGE — dual citizen scenario requires l | verified_by: yes
- **Note:** the chapter number is not carried (R44)
- **Checks:** OK

### 32. `gn487a_msaidizi_definition` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** gn487a msaidizi definition: Under GN487A, a 'msaidizi' (facilitator) is a Tanzanian citizen who assists or aids a non-citizen to carry out any of the 15 prohibited business activities. This includes but may not be limited to lending their name, business licence, or identity to allow a non-citizen to operate a prohibited business. Penalty for msaidizi: TZS 5,000,000 fine OR imprisonment not exceeding 3 months. The facilitator and the non-citizen are BOTH penalised.
- **Swahili statement:** Msaidizi chini ya GN 487A ni raia wa Tanzania anayemsaidia mgeni kufanya shughuli yoyote kati ya 15 zilizokatazwa, kwa mfano kwa kukopesha jina, leseni au utambulisho wake; adhabu ni faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3, na msaidizi na mgeni wote wanaadhibiwa.
- **Source:** VELMA Law; GN487A Order text; Bowmans 30 Jul 2025 | status: LOCKED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 33. `gn487a_marriage_no_exemption` (non_citizen_rules) — **APPROVED**

- **Fact (served index row):** Kuoa au kuolewa na raia wa Tanzania HAKUKUPI msamaha wa GN487A wala uraia. Mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.
- **Swahili statement:** Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.
- **Source:** Clyde & Co July 2025; Tanzania Citizenship Act Cap.357 | status: LOCKED | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 34. `vat_withholding_buyer_remits_directly` (vat) — **APPROVED**

- **Fact (served index row):** vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the supplier's VAT return. TRA states: 'the withholding agent shall withhold 3%/6% and remit it to the Commissioner General.' The supplier receives a VAT Withholding Certificate as proof that the withheld amount has been remitted, which it then subtracts as output tax withheld in its VAT return (Finance Act 2025 s.71 amendment). The formula base is the considerat
- **Swahili statement:** Wakala wa kuzuia VAT (mnunuzi anayehitimu) huwasilisha VAT ya zuio moja kwa moja kwa Kamishna Mkuu wa TRA, si kupitia ritani ya VAT ya muuzaji; muuzaji hupokea cheti cha zuio na kukitumia kama kodi ya mauzo iliyozuiwa kwenye ritani yake.
- **Source:** https://www.tra.go.tz/page/value-added-tax-vat | status: LOCKED | verified_by: yes
- **Note:** -
- **Checks:** OK

### 35. `efd_tra_closure_authority` (efd) — **APPROVED**

- **Fact (served index row):** Nikikosa kutoa risiti ya EFD adhabu ni nini? TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara kutoa risiti za EFD (Sheria ya Usimamizi wa Kodi).
- **Swahili statement:** Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara.
- **Source:** Tax Administration Act, Cap.438 R.E.2019, s.64(1)(c) and s.64(2)(e); Finance Act 2023 s.54 (renumbering of the EFD-issuance trigger provision) | status: CONFIRMED (statute-tier, 2026-09-02) --  | verified_by: yes
- **Note:** from the Swahili index row; the fact has no status field (R29)
- **Checks:** OK

### 36. `sdl_payment_deadline` (sdl) — **APPROVED**

- **Fact (served index row):** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- **Swahili statement:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- **Source:** Vocational Education and Training Act, Cap.82 R.E.2023, s.16(1): 'Returns and time for payment of levy -- An employer... shall... file with the Commissioner on or before the seventh day of each month a return setting out the total | status: None | verified_by: yes
- **Note:** from the Swahili index row
- **Checks:** OK

### 37. `company_name_maintenance_fee` (company_registration) — **not approved**

- **Fact (served index row):** company name maintenance fee: company name maintenance fee: 50,000 TZS
- **Swahili statement:** Ada ya utunzaji wa jina la kampuni ni TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **Source:** https://www.brela.go.tz/pages/tozo-za-kampuni | status: CONFIRMED (2026-09-02) -- value unchange | verified_by: yes
- **Note:** RE-CHECKED 2026-12-05 against the LIVE BRELA fee page (capture brela_ada_kampuni_20261205T193934Z.html, item 3, label 'utunzaji' = maintenance, now used instead of 'kuhifadhi'); HIGH churn, approval expires after 30 days; effective date unknown (CLAUDE.md Section 11). RESOLVED 2026-12-07 (advisor, founder): the fact and its key are RENAMED company_name_maintenance_fee (they said 'reservation'); the statement already used the page's own word 'utunzaji', so its text is unchanged and it is resent for approval. History of the hold: RE-READ 2026-12-07T22:03Z (live page, sha256 5f2fc411..., byte-identical to the 2026-12-05 capture): item 3 reads 'Ada ya utunzaji wa Jina la Kampuni 50,000/=' and nothing on the page says reservation (kuhifadhi) or whether it recurs. The statement uses the page's own label and is NOT changed; the FACT's meaning ('reservation', also the key and the served row 224-index text) is unsupported and is queued for correction (docs/regen_pending.md, docs/r28_queue.md). NOT approved; resent
- **Checks:** OK

APPROVED: &nbsp; CHANGES: &nbsp; REJECT:

### 38. `company_name_change_fee` (company_registration) — **APPROVED**

- **Fact (served index row):** company name change fee: company name change fee: 22,000 TZS
- **Swahili statement:** Ada ya kubadilisha jina la kampuni ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **Source:** https://www.brela.go.tz/pages/tozo-za-kampuni | status: CONFIRMED (2026-09-02) -- value unchange | verified_by: yes
- **Note:** RE-CHECKED 2026-12-05 against the live BRELA fee page (item 4); HIGH churn, approval expires after 30 days
- **Checks:** OK

### 39. `late_filing_penalty_monthly_fee` (company_registration) — **APPROVED**

- **Fact (served index row):** BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- **Swahili statement:** Ukichelewa kuwasilisha ritani ya mwaka ya kampuni BRELA, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa (jedwali la ada la BRELA, 5 Desemba 2026).
- **Source:** https://www.brela.go.tz/pages/tozo-za-kampuni | status: CONFIRMED (2026-09-02) -- value unchange | verified_by: yes
- **Note:** RE-CHECKED 2026-12-05 against the live BRELA fee page (item 6, per month or part month); HIGH churn, approval expires after 30 days
- **Checks:** OK

### 40. `annual_return_filing_fee` (company_registration) — **APPROVED**

- **Fact (served index row):** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Swahili statement:** Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwaka ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **Source:** https://www.brela.go.tz/pages/tozo-za-kampuni | status: CONFIRMED (2026-09-02) -- value unchange | verified_by: yes
- **Note:** RE-CHECKED 2026-12-05 against the live BRELA fee page (item 7); HIGH churn, approval expires after 30 days
- **Checks:** OK

### 41. `certified_copy_agreement_law_constitution_fee` (company_registration) — **APPROVED**

- **Fact (served index row):** certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee schedule item 15(i), as at 2026-10-06; Companies Act Cap.212 R.E.2023, Part XII). SUPERSEDES USD 750 (published as at 2026-06-30).
- **Swahili statement:** Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **Source:** https://www.brela.go.tz/pages/tozo-za-kampuni | status: UPDATED 2026-10-06 -- portal tier, dated | verified_by: yes
- **Note:** RE-CHECKED 2026-12-05 against the live BRELA fee page (item 15(i)); the superseded USD 750 is NOT carried (history / R2); fee schedule item numbers move, so the item number is not carried; HIGH churn, approval expires after 30 days
- **Checks:** OK

### 42. `act_section_12` (company_registration) — **APPROVED**

- **Fact (served index row):** act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Companies Incorporated Outside Tanzania'. This includes the obligation to deliver documents/balance sheets to the Registrar and the late-filing penalty regime. Part XIII is 'General Provisions as to Registration'; winding up of unregistered companies is Part XI.
- **Swahili statement:** Kampuni za nje zinazofanya biashara Tanzania zinasimamiwa na sehemu ya Sheria ya Makampuni inayohusu kampuni zilizosajiliwa nje ya Tanzania; hii inajumuisha wajibu wa kuwasilisha nyaraka na mizania kwa Msajili na faini za kuchelewa kuwasilisha.
- **Source:** Companies Act Cap.212 R.E. 2023 -- PART XII heading and s.437(1), read directly: brela.go.tz/uploads/documents/sw-1758107576-THE%20COMPANIES%20ACT,%20REVISED%20EDITION,%202023.pdf | status: CONFIRMED against primary statute -- 202 | verified_by: yes
- **Note:** Part and section numbers are not carried (R44); the fact exists to disambiguate the Part number
- **Checks:** OK

*Mechanical checks failing: 3 of 42. Approved: 41 of 42.*