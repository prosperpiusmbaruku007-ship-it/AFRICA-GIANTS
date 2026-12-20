# v20 batch 04 (W3b-2): the next 20 English served rows as positive Swahili, SAME MEANING (clean fact session, 2026-12-20)

**STATUS: DRAFT, NOTHING APPROVED OR APPLIED.** Same rules as batch 03 revised (positive plain Swahili; wrong values stay in `wrong_patterns`; contrast only where it answers a real confusion; R44 numbers of consolidated Acts moved to metadata; aliases kept; meaning changes only as separate flagged corrections C6-C8). Rows `brave_search_blocked_tanzania` and `_unresolved_items` fall in this index range and are REMOVED, not rewritten. Row 56 and row 81 are skipped as decided.

**1. `permit_class_a_investor`** (row 34, aliases kept: 4)
Old (English, as served): permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B

> Kibali cha ukazi Class A ni cha nani? Ni cha wawekezaji wa kigeni wanaojiajiri.

Flags: 'NOT Class B' removed.


**2. `permit_class_c_categories`** (row 35, aliases kept: 4)
Old (English, as served): permit class c categories: Class C Residence Permit is for researchers, retired persons, missionaries, former employees winding up affairs, individuals attending medical treatment, volunteers, intern students, parties/witnesses in court, buyers of real estate, and other similar categories -- NOT for employed foreign workers.

> Kibali cha ukazi Class C ni cha nani? Ni cha watafiti, wastaafu, wamisionari, wafanyakazi wa zamani wanaomaliza shughuli zao, watu wanaopata matibabu, wajitolea, wanafunzi wa mafunzo kwa vitendo (intern), wahusika au mashahidi mahakamani, wanunuzi wa mali isiyohamishika, na makundi mengine yanayofanana; si cha wafanyakazi wa kigeni walioajiriwa.

Flags: Kept 'si cha wafanyakazi wa kigeni walioajiriwa' (confusion with Class B), lowercase.


**3. `wht_deadline`** (row 37, aliases kept: 4)
Old (English, as served): wht deadline: Withholding tax must be remitted within 7 DAYS after end of the calendar month — NOT 7th of following month

> Zuio la kodi (WHT) linapelekwa lini? Linapelekwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.

Flags: The tail 'NOT 7th of following month' removed (it names the same date as 'siku 7 baada ya mwisho wa mwezi', so it adds no meaning).


**4. `loss_carryforward_finance_act_2024`** (row 38, aliases kept: 4)
Old (English, as served): loss carryforward finance act 2024: After 4 consecutive years of tax losses only 60% of year 5 income can be offset against losses (Finance Act 2024)

> Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).



**5. `tmda_replaces_tfda`** (row 40, aliases kept: 4)
Old (English, as served): tmda replaces tfda: TMDA (Tanzania Medicines and Medical Devices Authority) is the current name — TFDA no longer exists

> Jina la sasa la mamlaka ya dawa ni lipi? Ni TMDA (Tanzania Medicines and Medical Devices Authority); TFDA haipo tena.

Flags: 'TFDA haipo tena' kept: a real customer confusion.


**6. `paye_all_bands_sequence`** (row 42, aliases kept: 4)
Old (English, as served): paye all bands sequence: PAYE bands (monthly): 0% up to TZS 270K | 8% TZS 270K-520K | 20% TZS 520K-760K | 25% TZS 760K-1M | 30% above TZS 1M

> Viwango vya PAYE kwa mwezi ni vipi? Hadi TZS 270,000: asilimia 0; TZS 270,000 hadi 520,000: asilimia 8; TZS 520,000 hadi 760,000: asilimia 20; TZS 760,000 hadi 1,000,000: asilimia 25; zaidi ya TZS 1,000,000: asilimia 30.

Flags: C6 (separate): the English row lists the bands without 'kinachozidi' (marginal) and without base amounts; the payload gate for `paye_bands_monthly_2025_26` flags that 'Band 2: ...=8%' form as reading like a flat rate. Rendered faithfully; recommended replacement is the approved statement text of `paye_bands_monthly_2025_26`.


**7. `paye_nonresident_flat_rate`** (row 43, aliases kept: 4)
Old (English, as served): paye nonresident flat rate: Non-resident employees pay PAYE at a flat 15% rate — NOT the progressive bands. This is a final withholding tax (Income Tax Act Cap.332, First Schedule para 4(a)(ii), the rate table for section 81 'Withholding by employers' -- a resident withholdee follows 'the rates prescribed in regulations' i.e. the First Schedule para 1 progressive bands; a non-resident withholdee is flat 15%. Para 4 sits under Division II of Part VII, the final-withholding-payments framework, which is the statutory basis for calling this withholding final rather than an on-account payment.)

> Mfanyakazi asiye mkazi analipa PAYE kwa kiwango gani? Analipa kiwango kimoja cha asilimia 15; ni kodi ya mwisho ya zuio (final withholding), si viwango vya ngazi vya wakazi (Sheria ya Kodi ya Mapato).

Flags: The long statutory-basis parenthetical (paragraph and section numbers of the Income Tax Act) removed from the text (R44; stays in metadata); 'si viwango vya ngazi vya wakazi' kept (real confusion), lowercase.


**8. `wcf_disease_reporting_deadline`** (row 46, aliases kept: 4)
Old (English, as served): wcf disease reporting deadline: Occupational disease reporting to WCF is a TWO-STAGE chain, not a flat 7-day deadline. Per the Workers Compensation Regulations, 2016 (GN 185/2016), Reg.16: the EMPLOYEE must notify the EMPLOYER within 14 working days of diagnosis (Reg.16(1)); the EMPLOYER must then notify WCF within 7 working days of RECEIVING that employee notice (Reg.16(2)) -- so the true worst-case window from diagnosis to WCF notification is up to 21 working days, NOT 7. Workplace death must be reported to WCF within 12 months (Reg.17(2)). Compensation claim must be filed within 12 months of accident or disease discovery (Reg.19(1)).

> Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.

Flags: Regulation numbers 16, 17(2), 19(1) left to metadata; 'not a flat 7-day' and 'NOT 7' rebuttals removed.


**9. `gn605a_increment_range`** (row 47, aliases kept: 4)
Old (English, as served): gn605a increment range: GN 605A individual sector increments range from TZS 20,000 (lowest sector) to TZS 195,000 (highest sector) per month

> Ongezeko la mshahara kwa kila sekta chini ya GN 605A ni kiasi gani? Ni kati ya TZS 20,000 (sekta yenye ongezeko dogo zaidi) na TZS 195,000 (sekta yenye ongezeko kubwa zaidi) kwa mwezi.



**10. `wht_director_fees`** (row 49, aliases kept: 4)
Old (English, as served): wht director fees: WHT on director fees (non-full-time directors) is 15% — a single rate for both residents and non-residents. Source: TRA.go.tz withholding tax page.

> WHT ya ada za wakurugenzi ni asilimia ngapi? Ada za wakurugenzi wasio wa muda wote zinakatwa WHT ya asilimia 15, kiwango kimoja kwa wakazi na wasio wakazi (tovuti ya TRA, ukurasa wa kodi ya zuio).



**11. `wcf_accident_reporting_deadline`** (row 52, aliases kept: 4)
Old (English, as served): wcf accident reporting deadline: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali (au ajue ajali) -- SI tangu tarehe ya ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.

> Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.

Flags: 'SI tangu tarehe ya ajali' removed. A critical query anchors on this row's first words (see guard table).


**12. `dse_25_rate_three_years_only`** (row 54, aliases kept: 4)
Old (English, as served): dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date

> Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa muda gani? Kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa.



**13. `permit_class_d_does_not_exist`** (row 55, aliases kept: 4)
Old (English, as served): permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary)

> Je, kuna kibali cha ukazi Class D? Hakuna: Tanzania ina Class A (wawekezaji), Class B (wageni walioajiriwa) na Class C (watafiti na wajitolea) tu.



**14. `gn487a_visa_revocation`** (row 60, aliases kept: 4)
Old (English, as served): gn487a visa revocation: Visa and resident-permit revocation is a MANDATORY consequence upon conviction under GN487A s.3(3)(a) -- the Order's own text says a convicted non-citizen 'shall be liable to' a fine or imprisonment 'AND revocation of visa and resident permit.' It only attaches on CONVICTION, not on mere accusation, investigation, or GN487A's existence.

> Mgeni akipatikana na hatia chini ya GN 487A, visa na kibali chake cha ukazi vinafutwa? Ndiyo: kufutwa kwa visa na kibali cha ukazi ni matokeo ya lazima ya kuhukumiwa, kwa mujibu wa aya ya 3(3)(a) ya Agizo. Hutokea baada ya kuhukumiwa tu, si kwa tuhuma, uchunguzi wala kwa kuwepo kwa GN 487A.

Flags: C7 (separate): the English row calls revocation 'MANDATORY'; the Order (para 3(3)(a)) says the person 'shall be liable to' a fine or imprisonment 'and revocation of visa and resident permit'. Recommended wording: 'anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo'. Rendered faithfully; your call.


**15. `vat_withholding_remittance_deadline`** (row 61, aliases kept: 4)
Old (English, as served): vat withholding remittance deadline: VAT withholding remitted to TRA within 10 days after the end of each tax period (WEF 1 July 2026, Finance Act 2026 s.95, repealing and replacing VAT Act s.71(5)). Before 1 July 2026 the deadline was the 20th of the following month, same as the VAT return (Finance Act 2025's original s.71(5): remit 'at the time when the value added tax return is due to be filed') -- that was correct THEN, it is not correct NOW. A withholding VAT statement (a new, separate filing obligation, s.71(6)) is also due within 10 days of the month following the tax period.

> VAT ya zuio inapelekwa TRA lini? Inapelekwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, kuanzia 1 Julai 2026 (Sheria ya Fedha 2026, Kifungu 95). Taarifa ya VAT ya zuio, ambayo ni wajibu mpya tofauti, pia inawasilishwa ndani ya siku 10 za mwezi unaofuata kipindi cha kodi.

Flags: History removed (the 20th of the following month before 1 July 2026, and 'that was correct then'). Dropping it is a style change per your rule; the old deadline is still recorded in the fact's metadata. 'VAT Act s.71(5)/(6)' removed (R44); Finance Act 2026 s.95 kept.


**16. `vat_late_registration_penalty`** (row 62, aliases kept: 4)
Old (English, as served): vat late registration penalty: Penalty for failure to apply for VAT registration (Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2)): if the failure is knowing or reckless, a fine of 100 to 200 currency points or imprisonment of 1 to 2 years, or both; in any other case, a fine of 50 to 100 currency points or imprisonment of 1 to 3 months, or both. One currency point is TZS 20,000 (Second Schedule, raised from 15,000 by Finance Act 2024 s.97 from 1 July 2024; the Minister may adjust it by gazetted order, s.4(4)), so 50 to 100 points is TZS 1,000,000 to 2,000,000 and 100 to 200 points is TZS 2,000,000 to 4,000,000. No 2.5% monthly rate applies to late VAT registration.

> Adhabu ya kuchelewa kuomba usajili wa VAT ni nini? Kushindwa kuomba kwa kujua au kwa uzembe wa kupuuza: faini ya alama 100 hadi 200 za sarafu, au kifungo cha mwaka 1 hadi 2, au vyote viwili; vinginevyo: faini ya alama 50 hadi 100 au kifungo cha mwezi 1 hadi 3, au vyote viwili (Sheria ya Usimamizi wa Kodi). Alama moja ni TZS 20,000 (Sheria ya Fedha 2024), kwa hiyo alama 50 hadi 100 ni TZS 1,000,000 hadi 2,000,000 na alama 100 hadi 200 ni TZS 2,000,000 hadi 4,000,000.

Flags: 'No 2.5% monthly rate applies' removed. R44 removed 's.103(1)(a),(2)', 's.4(4)' and the Second Schedule reference; a payload gate currently requires the English strings 's.103(1)(a)' and '50 to 100 currency points' (see guard table: a real R44 conflict).


**17. `vat_withholding_formula_correct`** (row 65, aliases kept: 4)
Old (English, as served): vat withholding formula correct: VAT withholding rate applies to the CONSIDERATION (invoice value exclusive of VAT), NOT the VAT amount. The standard 18% VAT is split between TRA and the supplier. Goods: 3% x consideration withheld, supplier receives 15% x consideration (3 + 15 = 18). Services: 6% x consideration withheld, supplier receives 12% x consideration (6 + 12 = 18). Example goods: TZS 5M invoice, VAT = TZS 900,000; withholding = 3% x 5,000,000 = TZS 150,000; supplier receives TZS 750,000 of the VAT. Example services: TZS 3M invoice, VAT = TZS 540,000; withholding = 6% x 3,000,000 = TZS 180,000; supplier receives TZS 360,000 of the VAT.

> VAT ya zuio inakokotolewaje? Kiwango cha zuio kinatumika kwa thamani ya mauzo (ankara bila VAT). VAT ya kawaida ya asilimia 18 inagawanywa kati ya TRA na muuzaji. Bidhaa: asilimia 3 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 15 × thamani ya mauzo (3 + 15 = 18). Huduma: asilimia 6 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 12 × thamani ya mauzo (6 + 12 = 18). Mfano wa bidhaa: ankara ya TZS 5,000,000, VAT = TZS 900,000; zuio = asilimia 3 × 5,000,000 = TZS 150,000; muuzaji anapokea TZS 750,000 ya VAT. Mfano wa huduma: ankara ya TZS 3,000,000, VAT = TZS 540,000; zuio = asilimia 6 × 3,000,000 = TZS 180,000; muuzaji anapokea TZS 360,000 ya VAT.

Flags: 'NOT the VAT amount' removed. The two worked examples are labelled 'Mfano' and the figures are unchanged.


**18. `wcf_threshold_no_minimum`** (row 66, aliases kept: 4)
Old (English, as served): wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee count threshold. Contrast with SDL which requires 10+ employees. WCF: 0.5% of earnings (basic salary and fixed monthly allowances), paid monthly, from employee 1. SDL: 3.5% of total gross monthly emoluments (allowances included), from employee 10.

> WCF inawahusu waajiri gani? Inawahusu waajiri wote wa Tanzania Bara kuanzia mfanyakazi wa kwanza; hakuna kiwango cha chini cha wafanyakazi. WCF ni asilimia 0.5 ya mapato (mshahara wa msingi na posho za kudumu za kila mwezi), inalipwa kila mwezi tangu mfanyakazi wa kwanza. SDL ni asilimia 3.5 ya jumla ya mapato ghafi ya kila mwezi (posho zikijumuishwa), kuanzia mfanyakazi wa 10.

Flags: C8 (separate): this row gives the WCF base as 'basic salary and fixed monthly allowances' while `wcf_paid_to_fund_not_tra` says 'gross emoluments'. Both rendered faithfully; which is right needs a primary-source check (not done here).


**19. `wcf_paid_to_fund_not_tra`** (row 68, aliases kept: 4)
Old (English, as served): wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to TRA. WCF and SDL are different levies collected by different institutions: WCF = 0.5% of gross emoluments, paid to the WCF Fund, funds workplace-injury compensation; SDL = 3.5% of gross emoluments (employers with 10+ employees), paid to TRA, funds skills development. The employee does NOT contribute to WCF — it is a criminal offence for an employer to deduct a WCF contribution from an employee.

> WCF inalipwa wapi, TRA au WCF? Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko kupitia portal.wcf.go.tz, si kwa TRA. WCF na SDL ni ushuru tofauti unaokusanywa na taasisi tofauti: WCF ni asilimia 0.5 ya mapato ghafi, inalipwa Mfuko wa WCF na inagharamia fidia ya majeraha kazini; SDL ni asilimia 3.5 ya mapato ghafi (waajiri wenye wafanyakazi 10 au zaidi), inalipwa TRA na inagharamia mafunzo ya ujuzi. Mfanyakazi hachangii WCF; ni kosa la jinai kwa mwajiri kukata mchango wa WCF kutoka kwa mfanyakazi.

Flags: See C8. 'si kwa TRA' kept: a real confusion about where to pay.


**20. `vat_threshold_200m_july2024_increase`** (row 71, aliases kept: 4)
Old (English, as served): vat threshold 200m july2024 increase: VAT registration threshold was increased from TZS 100M to TZS 200M effective 1 JULY 2023 (NOT July 2024) by Government Notice No. 448Y of 2023, amending Regulation 14 of the VAT (General) Regulations 2015. Current thresholds: TZS 200M per 12 months OR TZS 100M per any 6-month rolling period (the 6-month figure is structurally half of the 12-month figure, per VAT Act s.28(2)(b)). Zanzibar has its own, separately-administered VAT threshold, reported by the Zanzibar Revenue Authority's own site as TZS 100,000,000 under the Zanzibar VAT Act No. 4 of 1998 -- sourced to ZRA directly, but not yet pinned to a specific section/GN. Any pair showing TZS 100M/year or TZS 50M/6mo mainland is citing pre-July-2023 rules.

> Kizingiti cha VAT kiliongezwa lini? Kizingiti cha usajili wa VAT kiliongezwa kutoka TZS 100,000,000 hadi TZS 200,000,000 kuanzia tarehe 1 Julai 2023 kwa GN 448Y ya 2023, iliyorekebisha kanuni ya 14 ya Kanuni za VAT (Jumla) za 2015. Vizingiti vya sasa ni TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa kipindi chochote cha miezi 6 (nusu ya kizingiti cha miezi 12). Zanzibar ina kizingiti chake kinachosimamiwa tofauti, kinachoripotiwa na tovuti ya ZRA kuwa TZS 100,000,000 chini ya Sheria ya VAT ya Zanzibar Na. 4 ya 1998 (imetoka ZRA moja kwa moja; bado haijafungwa na kifungu au GN maalum).

Flags: 'NOT July 2024' and 'any pair showing TZS 100M/year ... is citing pre-July-2023 rules' removed (model-directed). VAT Act s.28(2)(b) removed (R44). The key name still says july2024 (metadata).


## Separate flagged corrections in this batch (meaning changes; each needs its own decision)
- **C6 `paye_all_bands_sequence`:** replace by the approved statement text of `paye_bands_monthly_2025_26` (marginal bands with base amounts), or keep the flat list.
- **C7 `gn487a_visa_revocation`:** 'mandatory' vs the Order's 'shall be liable to ... and revocation'. Recommended: 'anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo'.
- **C8 `wcf_threshold_no_minimum` / `wcf_paid_to_fund_not_tra`:** the two rows give different WCF bases (basic salary plus fixed allowances vs gross emoluments); needs a primary-source check against the WCF portal capture of 2026-11-24 and GN 185/2016 before either is rewritten as final.


## R15 guards that depend on text in these 40 rows (the dry run must re-pin them; nothing is changed yet)
| row key | guard | what it anchors on today | proposed new anchor (a substring of the new Swahili text) |
|---|---|---|---|
| `vat_withholding_services` | critical query 'VAT withholding services' | English 'services is 6' | 'asilimia 6 ya thamani ya mauzo' |
| `gn487a_effective_date` | critical query 'GN487A effective date' | English 'came into effect on 28 July' | 'tarehe 28 Julai 2025' |
| `wcf_accident_reporting_deadline` | critical query 'WCF accident reporting deadline (rewritten row, nat_45 wording)' | 'wcf accident reporting deadline: mfanyakazi ameumia' (the `key: ` prefix is a fallback artefact) | 'nina siku ngapi za kupeleka taarifa ya ajali' |
| `vat_late_registration_penalty` | payload gate in `rag_payload_gates.py` | requires 's.103(1)(a)', '50 to 100 currency points', '100 to 200 currency points', 'TZS 20,000'; forbids 'TZS 200,000', '2-12 months' | require 'alama 50 hadi 100', 'alama 100 hadi 200', 'TZS 20,000'; keep the forbids. **R44 conflict:** the gate demands a consolidated-Act section number in the served text, which R44 forbids; the gate must be re-pinned, not the text |
| `gn487a_full_legal_name` (batch 05) | critical query 'GN487A full name' | 'gn487a full legal name' | set in batch 05 |
| `GN605A_key_sector_rates` (batch 05) | payload gate | 'one- and two-star hotels and lodgings', 'TZS 195,000' | set in batch 05 |
No guard anchors on the SI-contrast tails removed in batches 03-04 (the NSSF 'SI TZS 120,000' contrast is row `nssf_calculation_example`, Swahili already, unchanged). `permit_class_b_employed` keeps 'si cha wawekezaji' by your rule.

## Decisions I need
Approve / edit / reject each of the 20; decide C6, C7, C8.
