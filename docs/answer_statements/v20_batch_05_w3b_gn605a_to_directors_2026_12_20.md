# v20 batch 05 (W3b-3): the next 20 English served rows as positive Swahili, SAME MEANING (clean fact session, 2026-12-20)

**STATUS: DRAFT, NOTHING APPROVED OR APPLIED.** Same rules as batches 03-04: positive plain Swahili, wrong values only in `wrong_patterns`, a contrast only where it answers a real confusion, R44 numbers of consolidated Acts moved to metadata, aliases kept, any meaning change flagged separately (C9 below). Recorded today (not in this batch): batch 03 approved (20), batch 04 approved (17: #6 removed, #14 and #20 edited as you decided, #18/#19 held), approvals pinned in `approvals.json` batches 16 and 17.

**Not in this batch, by your decisions:** `BRELA_fees_hedge`, `course_fee`, `minimum_contribution_months_health_insurance` (removed), `risk_assessment_frequency` (parked with the OSH rows), `gn487a_vs_gn605a_disambiguation` (rewrite, next batch), `gn487a_full_legal_name` (next batch), and the two held WCF rows (see the C8 finding file, with proposals).

**1. `GN605A_effective_date`** (row 72, aliases kept: 4)
Old (English, as served): GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022 in its entirety. The 2022 order has NO force after 31 December 2025.

> GN 605A ilianza kutumika lini? GN 605A (Agizo la Kima cha Chini cha Mshahara) lilichapishwa tarehe 13 Oktoba 2025 na lilianza kutumika tarehe 1 Januari 2026; lilifuta na kuchukua nafasi ya Agizo la Kima cha Chini cha Mshahara la 2022 kwa ukamilifu, na agizo hilo la 2022 halina nguvu baada ya tarehe 31 Desemba 2025.

Flags: 'NO force after 31 December 2025' kept positively (it is what the revocation means).


**2. `GN605A_key_sector_rates`** (row 75, aliases kept: 4)
Old (English, as served): GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, restaurants and one- and two-star hotels and lodgings (Second Schedule item 5(c)): TZS 195,000. Mining (prospecting): TZS 695,000. Energy international: TZS 765,900. Commercial banks: TZS 733,000. Construction Class I: TZS 515,000. Telecommunication: TZS 644,000. Industrial: TZS 200,000.

> Viwango vya chini vya mshahara kwa mwezi vya baadhi ya sekta chini ya GN 605A ni vipi? Kilimo (mazao na mifugo): TZS 175,000. Hoteli za nyota 5 na 4: TZS 375,000. Baa, migahawa na hoteli na nyumba za wageni za nyota moja na mbili (Jedwali la Pili, kipengele 5(c)): TZS 195,000. Uchimbaji madini (utafutaji): TZS 695,000. Nishati ya kimataifa: TZS 765,900. Benki za biashara: TZS 733,000. Ujenzi Daraja la I: TZS 515,000. Mawasiliano ya simu: TZS 644,000. Viwanda: TZS 200,000.

Flags: GUARD: the payload gate requires 'one- and two-star hotels and lodgings' and 'TZS 195,000' and forbids 'Hotel bars/restaurants'. Proposed re-pin: require 'hoteli na nyumba za wageni za nyota moja na mbili' and 'TZS 195,000'; forbid 'baa za hoteli' (the Swahili form of the forbidden reading). Same check, new wording.


**3. `VAT_withholding_base_disputed`** (row 77, aliases kept: 4)
Old (English, as served): VAT withholding base disputed: RESOLVED (2026-07-25) by primary legislation: the base is the CONSIDERATION (invoice value exclusive of VAT), not the VAT amount. Finance Act 2025 s.124 (VAT Act s.5(5)) splits the 18% standard rate — the withholding agent withholds 3% (goods) / 6% (services) of the supply and the supplier receives 15% / 12% respectively (3+15 = 6+12 = 18). The earlier 'dispute' arose from practitioner summaries loosely phrasing the split as '3% of the VAT'; the VAT-amount reading is inconsistent with the statute's express 12% supplier share for services. Training pairs SHOULD now use the consideration formula. See vat_withholding_formula_correct.

> VAT ya zuio inakokotolewa kwa msingi gani? Msingi ni thamani ya mauzo (ankara bila VAT). Sheria ya Fedha 2025 (Kifungu 124) inagawanya kiwango cha kawaida cha asilimia 18: wakala wa kuzuia anazuia asilimia 3 (bidhaa) au asilimia 6 (huduma) ya mauzo, na muuzaji anapokea asilimia 15 au asilimia 12 mtawalia (3 + 15 = 6 + 12 = 18).

Flags: Plain fact as you decided: the 'RESOLVED (2026-07-25)', the 'earlier dispute' and 'training pairs SHOULD' history removed. 'VAT Act s.5(5)' removed (R44).


**4. `NSSF_split_triggers`** (row 78, aliases kept: 4)
Old (English, as served): NSSF split triggers: NSSF's statutory total is 20% of gross wage, of which the employer's share deductible from wages is 10% (First Schedule). THE RULE, from s.12(2)-(3): the employer MAY OPT to contribute at a greater rate than the First Schedule amount, up to the whole contribution rate. So an employer paying 15% with the employee paying 5%, or an employer paying the full 20% with the employee paying nothing, is acting lawfully. s.12(3) limits the option: it does not apply to a member whose contribution rate at any given time does not exceed fifty percent of his contributions. The total never changes -- only who bears it. THE ACT DOES NOT ENUMERATE A LIST OF PERMITTED SPLITS; 10+10, 15+5 and 20+0 are instances of the s.12(2) option, not statutory categories.

> Mwajiri anaweza kuchangia NSSF zaidi ya kiwango cha kawaida? Ndiyo. Jumla ya michango ya NSSF ni asilimia 20 ya mshahara ghafi, ambapo sehemu ya mfanyakazi inayokatwa kwenye mshahara ni asilimia 10 (Jedwali la Kwanza la Sheria ya NSSF). Mwajiri anaweza kuchagua kuchangia kiwango kikubwa zaidi kuliko kilichowekwa, hadi kiwango chote cha mchango. Kwa hiyo mwajiri anayelipa asilimia 15 na mfanyakazi asilimia 5, au mwajiri anayelipa asilimia 20 yote na mfanyakazi sifuri, anafanya kihalali. Chaguo hili haliwahusu mwanachama ambaye kiwango chake cha mchango wakati wowote hakizidi asilimia 50 ya michango yake. Jumla haibadiliki; kinachobadilika ni nani anayeibeba. Sheria haiorodheshi mgawanyo unaoruhusiwa: 10 + 10, 15 + 5 na 20 + 0 ni mifano ya chaguo hilo.

Flags: C9 (separate): the English says 'the EMPLOYER's share deductible from wages is 10%'. An employer's share is not deducted from wages; the employee's share is (Act: the employer 'may deduct the employees' share'). I rendered 'sehemu ya mfanyakazi inayokatwa', which corrects a slip; confirm. R44: 'First Schedule' kept as a Schedule of the Act (not a section number); 's.12(2)-(3)' removed. Guard note: the NSSF-employer anchor 'mwajiri analipa asilimia 10' must still match exactly one row; this text avoids that phrase.


**5. `brela_business_structures`** (row 82, aliases kept: 4)
Old (English, as served): brela business structures: BRELA registers businesses in THREE main legal forms: (1) sole proprietorship / individual — registered as a business name under the Business Names (Registration) Act Cap.213; (2) partnership (firm) — also registered as a business name under Cap.213 (a firm is two or more persons in partnership); (3) limited liability company — incorporated under the Companies Act Cap.212. The choice between a business name and a company depends on the desired legal structure and liability, NOT on the number of employees or the amount of capital — there is no employee-count or capital threshold that forces incorporation. BRELA separately administers trademarks, patents and industrial designs (intellectual property); these are NOT business structures.

> BRELA inasajili biashara katika aina gani za kisheria? Aina tatu kuu: (1) mmiliki mmoja (sole proprietorship), aliyesajiliwa kama jina la biashara chini ya Sheria ya Majina ya Biashara (Usajili); (2) ushirika (firm), unaosajiliwa pia kama jina la biashara chini ya sheria hiyo, ambapo firm ni watu wawili au zaidi walio kwenye ushirika; (3) kampuni yenye dhima ndogo, inayoanzishwa chini ya Sheria ya Makampuni. Uchaguzi kati ya jina la biashara na kampuni unategemea muundo wa kisheria na dhima unayotaka, si idadi ya wafanyakazi wala kiasi cha mtaji; hakuna kiwango cha wafanyakazi au mtaji kinacholazimisha kuanzisha kampuni. BRELA pia inasimamia alama za biashara, hataza na miundo ya viwanda (mali bunifu); hizo si aina za muundo wa biashara.

Flags: Contrast KEPT in plain lowercase: 'si idadi ya wafanyakazi wala kiasi cha mtaji' answers a real confusion (the served row's denial was written against an invented threshold, see CLAUDE.md R7 closability note). 'Cap.213' and 'Cap.212' removed (chapter numbers, R44).


**6. `nssf_employer_registration_deadline`** (row 84, aliases kept: 4)
Old (English, as served): nssf employer registration deadline: Every contributing employer must register with NSSF WITHIN ONE MONTH of becoming a contributing employer. NSSF Act Cap.50 R.E.2023 s.11(1): "every contributing employer shall, unless such employer has been registered under the existing Fund, within one month, register under this section in the prescribed manner." s.11(2) fixes when that month starts: "The period of one month mentioned in subsection (1) shall, in every case, begin upon the commencement of this Act or the date when the person concerned becomes a contributing employer." So the clock runs from the date the employer becomes a contributing employer, not from registration of the business.

> Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.

Flags: The two quoted English clauses are rendered, not quoted; s.11(1)/(2) removed (R44). 'si tarehe biashara ilipousajiliwa' kept (a real confusion about when the clock starts).


**7. `efd_approved_supplier_verification`** (row 85, aliases kept: 4)
Old (English, as served): efd approved supplier verification: To verify that an EFD supplier/distributor (msambazaji) is TRA-approved, businesses should check tra.go.tz/page/efd-vfd-suppliers, which publishes a "List of Approved EFD/VFD Suppliers" PDF. TRA defines an approved supplier as a certified entity "by commissioner General for import, distribute and sell EFD/VFD, install, configure, integrate, train users" and provide related support. Businesses should only purchase EFD machines from TRA-approved dealers -- purchasing from unapproved suppliers may result in the machine not being activated by TRA.

> Nawezaje kuthibitisha msambazaji wa EFD ameidhinishwa na TRA? Angalia orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) kwenye tra.go.tz/page/efd-vfd-suppliers. TRA inamfafanua msambazaji aliyeidhinishwa kuwa taasisi iliyothibitishwa na Kamishna Mkuu kuingiza, kusambaza na kuuza EFD/VFD, kuweka, kusanidi, kuunganisha na kufundisha watumiaji, na kutoa msaada unaohusiana. Nunua mashine za EFD kutoka kwa wauzaji walioidhinishwa na TRA tu; ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.



**8. `BRELA_COSOTA_split`** (row 88, aliases kept: 4)
Old (English, as served): BRELA COSOTA split: Intellectual property in Tanzania is split between two bodies. BRELA (Business Registrations and Licensing Agency) administers: trademarks (alama za biashara), patents (hati miliki), and industrial designs (miundo ya viwanda). COSOTA (Copyright Society of Tanzania) administers: copyright and neighbouring rights (haki za ubunifu na haki jirani). There is NO body called ORT — ort.go.tz does not exist as a Tanzanian IP registry.

> Hakimiliki inasajiliwa wapi, na alama za biashara wapi? Mali bunifu Tanzania inagawanywa kati ya taasisi mbili. BRELA (Wakala wa Usajili wa Biashara na Leseni) inasimamia alama za biashara, hataza na miundo ya viwanda. COSOTA (Copyright Society of Tanzania) inasimamia hakimiliki na haki jirani (haki za ubunifu na haki jirani).

Flags: The sentence 'there is no body called ORT; ort.go.tz does not exist' removed (a model-directed rebuttal). Check that 'ORT' is in the fact's wrong_patterns; if not it should be added (not checked here).


**9. `SDL_source_law`** (row 89, aliases kept: 4)
Old (English, as served): SDL source law: SDL (Skills Development Levy) is imposed under Section 14 of the Vocational Education Training Act, Cap. 82. It is collected by TRA. Rate: 3.5% of total gross monthly emoluments, allowances included (reduced from 4% by Finance Act 2023, effective 1 July 2023). Applies to employers with 10 or more employees on Mainland Tanzania.

> SDL ilianzishwa na sheria gani? SDL inatozwa chini ya Sheria ya Elimu na Mafunzo ya Ufundi Stadi (VET) na inakusanywa na TRA. Kiwango ni asilimia 3.5 ya jumla ya mapato ghafi ya kila mwezi, posho zikijumuishwa (Sheria ya Fedha 2023, kuanzia tarehe 1 Julai 2023). Inawahusu waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara.

Flags: 'reduced from 4%' removed (history); the instrument for the 3.5% (R2) kept. 'Section 14' and 'Cap. 82' removed (R44).


**10. `gn487a_mgeni_cap357_definition`** (row 91, aliases kept: 4)
Old (English, as served): gn487a mgeni cap357 definition: GN487A defines 'non-citizen' by reference to the Tanzania Citizenship Act Cap.357 R.E.2023. Cap.357 recognises three citizen categories: citizen by birth, citizen by descent, and citizen by naturalisation. A person holding Tanzanian citizenship under any of these three categories is NOT a non-citizen for GN487A purposes. Whether dual nationals holding a Tanzanian passport qualify as citizens depends on Cap.357 — this is a legal interpretation that must be verified with an immigration lawyer.

> Nani ni mgeni (asiye raia) chini ya GN 487A? GN 487A inatumia maana ya 'non-citizen' ya Sheria ya Uraia wa Tanzania. Sheria hiyo inatambua aina tatu za raia: raia kwa kuzaliwa, raia kwa asili ya wazazi (descent) na raia kwa kujiandikisha (naturalisation). Mwenye uraia wa Tanzania kwa aina yoyote kati ya hizo si mgeni kwa madhumuni ya GN 487A. Kama mwenye uraia pacha anayeshika pasipoti ya Tanzania ni raia inategemea sheria hiyo; ni tafsiri ya kisheria, thibitisha na wakili wa uhamiaji.

Flags: 'Cap.357 R.E.2023' removed (R44: a chapter number). The three-category claim is the served row's, not re-read here.


**11. `gn487a_msaidizi_definition`** (row 92, aliases kept: 4)
Old (English, as served): gn487a msaidizi definition: Under GN487A, a 'msaidizi' (facilitator) is a Tanzanian citizen who assists or aids a non-citizen to carry out any of the 15 prohibited business activities. This includes but may not be limited to lending their name, business licence, or identity to allow a non-citizen to operate a prohibited business. Penalty for msaidizi: TZS 5,000,000 fine OR imprisonment not exceeding 3 months. The facilitator and the non-citizen are BOTH penalised.

> Msaidizi (facilitator) chini ya GN 487A ni nani? Ni raia wa Tanzania anayemsaidia au kumwezesha mgeni kufanya shughuli yoyote kati ya 15 zilizozuiwa; hii inajumuisha kukopesha jina, leseni ya biashara au utambulisho wake ili mgeni aendeshe biashara iliyozuiwa, na inaweza kujumuisha mengine. Adhabu ya msaidizi: faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3. Msaidizi na mgeni wote wawili wanaadhibiwa.

Flags: Figures unchanged. Observation: the Order's own words are 'assists or aids'; the examples (lending name, licence, identity) are the served row's gloss, not the Order's.


**12. `vat_withholding_buyer_remits_directly`** (row 94, aliases kept: 4)
Old (English, as served): vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the supplier's VAT return. TRA states: 'the withholding agent shall withhold 3%/6% and remit it to the Commissioner General.' The supplier receives a VAT Withholding Certificate as proof that the withheld amount has been remitted, which it then subtracts as output tax withheld in its VAT return (Finance Act 2025 s.71 amendment). The formula base is the consideration (invoice value excl. VAT) — see vat_withholding_formula_correct.

> Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji. TRA inasema wakala wa kuzuia atazuia asilimia 3 au 6 na kuipeleka kwa Kamishna Mkuu. Muuzaji anapokea cheti cha VAT ya zuio kama uthibitisho kwamba kiasi kilichozuiwa kimepelekwa, na anakipunguza kama kodi ya mauzo iliyozuiwa kwenye ritani yake ya VAT (Sheria ya Fedha 2025). Msingi wa hesabu ni thamani ya mauzo (ankara bila VAT).

Flags: 'si kupitia ritani ya VAT ya muuzaji' kept: it is the substance of who remits (a real confusion), not a wrong value. 'Finance Act 2025 s.71 amendment' reduced to the Act name (the section there is a VAT Act section, R44).


**13. `company_name_change_fee`** (row 98, aliases kept: 4)
Old (English, as served): company name change fee: company name change fee: 22,000 TZS

> Ada ya kubadilisha jina la kampuni ni kiasi gani? Ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).

Flags: HIGH churn (BRELA fee schedule; approval expires after 30 days; effective date unknown). Re-read 2026-12-20 against the capture of 2026-12-05T19:39:34Z: item 4 'Kwa mabadiliko ya Jina la Kampuni 22,000/='.


**14. `certified_copy_agreement_law_constitution_fee`** (row 101, aliases kept: 4)
Old (English, as served): certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee schedule item 15(i), as at 2026-10-06; Companies Act Cap.212 R.E.2023, Part XII). SUPERSEDES USD 750 (published as at 2026-06-30).

> Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni kiasi gani? Ni TZS 2,000,000 (jedwali la ada la BRELA, 5 Desemba 2026; Sheria ya Makampuni).

Flags: HIGH churn. Re-read against the 2026-12-05 capture: 'Kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje 2,000,000/='. The old 'SUPERSEDES USD 750' (history) and the item number and Part number removed (item numbers moved between captures; R44).


**15. `act_section_12`** (row 102, aliases kept: 4)
Old (English, as served): act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Companies Incorporated Outside Tanzania'. This includes the obligation to deliver documents/balance sheets to the Registrar and the late-filing penalty regime. Part XIII is 'General Provisions as to Registration'; winding up of unregistered companies is Part XI.

> Kampuni za kigeni zinazofanya biashara Tanzania zinasimamiwa na sehemu gani ya Sheria ya Makampuni? Zinasimamiwa na sehemu ya Sheria ya Makampuni inayohusu kampuni zilizosajiliwa nje ya Tanzania (Companies Incorporated Outside Tanzania), ikiwemo wajibu wa kuwasilisha nyaraka na mizania kwa Msajili na adhabu ya kuchelewa kuwasilisha.

Flags: Part numbers (XII, XIII, XI) and section range moved to metadata as you decided. Guard check: the payload gate that bans a reversed 'Part XIII / ss.320-328' sweeps for those strings and finds none; the positive Part XII gate is on `brela_foreign_late_filing_penalty` (already Swahili), not on this row.


**16. `vat_registration_notification_deadline_commissioner`** (row 106, aliases kept: 4)
Old (English, as served): vat registration notification deadline commissioner: When the Commissioner General registers a person for VAT who failed to apply despite being liable, the person must be notified within 14 days of the registration -- NOT the 30-day figure that applies to a liable person's own application deadline

> Kamishna Mkuu akinisajili VAT bila mimi kuomba, nitajulishwa lini? Kamishna Mkuu akimsajili VAT mtu aliyetakiwa kusajiliwa lakini hakuomba, mtu huyo anajulishwa ndani ya siku 14 tangu usajili. Muda wa mtu kuomba mwenyewe ni siku 30, ambao ni wajibu tofauti.

Flags: 'NOT the 30-day figure' turned into a plain statement that 30 days is the separate own-application period.


**17. `vat_return_submission_deadline`** (row 107, aliases kept: 4)
Old (English, as served): vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same date VAT itself becomes payable

> Ritani ya VAT inawasilishwa lini? Ritani ya VAT ya mauzo ya ndani (yasiyo ya kuagiza kutoka nje) inatakiwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, ambayo ndiyo tarehe VAT yenyewe inapolipwa.



**18. `workers_compensation_rules_citation`** (row 109, aliases kept: 4)
Old (English, as served): workers compensation rules citation: Workers Compensation Regulations, 2016 (Government Notice No. 185 of 2016, gazetted 27 May 2016) -- Kanuni za Sheria ya Fidia kwa Wafanyakazi za mwaka 2016

> Kanuni za Fidia kwa Wafanyakazi ni zipi? Ni Kanuni za Fidia kwa Wafanyakazi za mwaka 2016 (Workers Compensation Regulations, 2016), Tangazo la Serikali Na. 185 la 2016, lililochapishwa 27 Mei 2016.



**19. `workers_compensation_amendment_rules_citation`** (row 110, aliases kept: 4)
Old (English, as served): workers compensation amendment rules citation: Workers Compensation (Amendment) Regulations, 2021 (Government Notice No. 668, published 10 September 2021) -- Kanuni za Sheria ya Fidia kwa Wafanyakazi Marekebisho ya mwaka 2021

> Marekebisho ya Kanuni za Fidia kwa Wafanyakazi ni yapi? Ni Kanuni za Fidia kwa Wafanyakazi (Marekebisho) za mwaka 2021 (Workers Compensation (Amendment) Regulations, 2021), Tangazo la Serikali Na. 668, lililochapishwa 10 Septemba 2021.



**20. `minimum_directors`** (row 111, aliases kept: 4)
Old (English, as served): minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one director. Directors are PERSONS (natural persons appointed to the board), NOT 'employees' -- a director need not be, and often is not, an employee of the company.

> Kampuni inahitaji wakurugenzi wangapi angalau? Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja (Sheria ya Makampuni). Mkurugenzi ni mtu aliyeteuliwa kwenye bodi; si lazima awe mfanyakazi wa kampuni.

Flags: Contrast kept as a plain positive ('si lazima awe mfanyakazi'). 'Cap.212' removed (R44). Same limbs as the approved `minimum_directors` statement.


## C8, the WCF base (finding): see `docs/answer_statements/v20_wcf_base_finding_2026_12_20.md`
The base is **basic salary plus the fixed allowances paid with it each month** (GN 185/2016 definition of "annual earnings"; portal item d). `wcf_threshold_no_minimum` was right; `wcf_paid_to_fund_not_tra` said "gross emoluments" and was the wrong row. Both held rows are proposed there with the confirmed base.

## Separate flagged correction in this batch
- **C9 `NSSF_split_triggers`:** "the employer's share deductible from wages is 10%" is a slip for the employee's share (an employer does not deduct its own share). Rendered as the employee's share; confirm.

## R15 guards touching this batch (the dry run must re-pin; nothing changed yet)
| row | guard | change |
|---|---|---|
| `GN605A_key_sector_rates` | payload gate: requires 'one- and two-star hotels and lodgings', 'TZS 195,000'; forbids 'Hotel bars/restaurants' | require 'hoteli na nyumba za wageni za nyota moja na mbili', 'TZS 195,000'; forbid 'baa za hoteli' |
| `NSSF_split_triggers` / `nssf_employer_rate` | anchor 'mwajiri analipa asilimia 10' must match exactly one row | new text avoids that phrase; dry run confirms |
| `brela_business_structures` | none by key; the 'si idadi ya wafanyakazi wala kiasi cha mtaji' contrast is kept | none |
| `act_section_12` | the reversed 'Part XIII / ss.320-328' sweep | finds none; no re-pin needed |
Also from batch 03/04, the proposed Swahili anchors you approved (vat_withholding_services, gn487a_effective_date, wcf_accident_reporting_deadline, the vat_late_registration_penalty gate) are recorded in `docs/regen_pending.md`.

## Decisions I need
Approve / edit / reject each of the 20; decide C9; approve / edit / reject the two WCF proposals.
