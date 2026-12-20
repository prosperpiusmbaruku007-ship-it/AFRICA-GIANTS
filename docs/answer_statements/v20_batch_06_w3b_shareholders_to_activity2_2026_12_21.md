# v20 batch 06 (W3b-4), with C10-C15 APPLIED: 18 rewrites + 2 removals (clean fact session, 2026-12-21)

**STATUS: DRAFT, NOTHING APPROVED OR APPLIED.** To be reviewed together with batch 07. The earlier draft of this file was replaced; changed rows are `minimum_shareholders` (C10), `registration_certificate_processing_time` (C11), and the five VAT-deferment rows (C14, C15). Removed: `beneficial_owner_information_penalty_maximum` (C12, unsourced) and `trademark_renewal_period` (C13, Act not cached).

**1. `minimum_shareholders`** (row 112, aliases kept: 4)
Old (English, as served): minimum shareholders: A private company under the Companies Act Cap.212 requires a minimum of 2 shareholders (members) -- EXCEPT that since the 2021 amendment (s.26A, 'Single shareholder'), a private company may now be formed or continued with just 1 shareholder as an exception to the general rule. A PUBLIC company requires a minimum of 7 shareholders, not 2. Shareholders are PERSONS/MEMBERS, NOT 'employees' -- a shareholder need not be an employee of the company.

> Kampuni binafsi inahitaji wanahisa wangapi angalau? Wanahisa wasiopungua 2, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo inaanzishwa na mwanahisa 1 (Sheria ya Makampuni). Mwanahisa ni mtu au mwanachama; si lazima awe mfanyakazi wa kampuni.

Flags: C10 APPLIED (corrected to the Act): Companies Act Cap.212 R.E.2023 s.3(1): 'Any two or more persons, associated for any lawful purpose ... form an incorporated company ... save for a limited liability single shareholder company formed by an individual'; s.28(1): 'A limited liability single shareholder company shall be formed by one member.' CONSISTENT with the approved minimum_directors wording. The English row's limb 'a PUBLIC company requires a minimum of 7 shareholders' is NOT in the R.E.2023 text I read (searched 'seven'), so it is dropped from the served text; the 'private company may be formed with 1' generalisation is replaced by the single-shareholder LLC. 's.26A' removed (R44).


**2. `registration_certificate_processing_time`** (row 113, aliases kept: 4)
Old (English, as served): registration certificate processing time: 3 days -- company registration certificate processing time

> Cheti cha usajili wa kampuni kinatolewa baada ya siku ngapi? Cheti cha usajili wa kampuni hutolewa kupitia mfumo wa ORS ndani ya siku tatu endapo taarifa ulizoingiza ni sahihi; ikihitajika taarifa za ziada, mwombaji hujulishwa ndani ya siku tatu ili azirekebishe au kuziongeza.

Flags: C11 APPLIED: the approved statement text with its conditions (after the ask-aligned lead). HIGH churn (approval expires after 30 days). Small flag C19: the approved text names 'ORS' while served row `brela_online_account` says 'BOS, zamani ORS'; used verbatim as you decided.


**3. `annual_return_form_number`** (row 114, aliases kept: 4)
Old (English, as served): annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-return DUTY itself now sits at s.131 of the Companies Act Cap.212 R.E.2023 (28-day filing deadline from the return date), not s.128 -- current s.128 is 'Regulations as to branch register', an unrelated provision. Do not 'correct' the form's name to match the current section number; BRELA and practitioners still call it Form 128.

> Ritani ya mwaka ya kampuni inawasilishwa kwa fomu gani? Ni Fomu Na. 128. Jina hilo ni la zamani, kutoka uhesabuji wa Sheria ya Makampuni ya 2002; wajibu wenyewe wa ritani ya mwaka sasa uko kwenye kifungu tofauti cha Sheria ya Makampuni, na ritani inawasilishwa ndani ya siku 28 tangu tarehe ya ritani. BRELA na wataalamu bado wanaiita Fomu 128.

Flags: R44: 's.131' and 's.128' removed (the renumbering lives in metadata). 'Do not correct the name' (model-directed) removed; its meaning is carried by the last sentence.


**4. `business_name_maintenance_fee`** (row 116, aliases kept: 4)
Old (English, as served): business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name active) is TZS 5,000. This is separate from the initial application/registration fee, which is TZS 15,000.

> Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).

Flags: HIGH churn (approval expires after 30 days). Dated to the capture of 2026-12-06 already used for the approved statement `business_name_maintenance_fee`.


**5. `name_similarity_threshold`** (row 117, aliases kept: 4)
Old (English, as served): name similarity threshold: BRELA does not use a numeric similarity percentage as a legal rule for rejecting a proposed company name. The actual test (Companies Rules 2006 rr.2-3, under Companies Act Cap.212; and the Business Names (Registration) Act Cap.213) is QUALITATIVE: a name is rejected if it is 'identical with or similar to' an existing name such that it is 'likely to mislead the public,' or is otherwise undesirable, at the Registrar's discretion. A commonly-cited '50%' figure is an ORS (Online Registration System) on-screen UI similarity indicator, not a codified legal threshold.

> BRELA inakataa jina la kampuni kwa msingi gani wa kufanana? BRELA haitumii asilimia ya kufanana kama sheria ya kukataa jina. Kipimo cha kisheria ni cha ubora: jina linakataliwa likiwa sawa au linalofanana na jina lililopo kiasi kwamba linaweza kupotosha umma, au halifai vinginevyo, kwa uamuzi wa Msajili (Kanuni za Makampuni 2006; Sheria ya Makampuni; Sheria ya Majina ya Biashara (Usajili)). Asilimia 50 inayotajwa mara nyingi ni kiashiria cha kufanana kwenye mfumo wa usajili mtandaoni (ORS), si kiwango cha kisheria.

Flags: The 50% sentence is kept in plain lowercase because it answers a real customer confusion; delete it if you prefer. Rule numbers 'rr.2-3' and 'Cap.213' removed (R44).


**6. `application_fee_patent`** (row 119, aliases kept: 4)
Old (English, as served): application fee patent: 12,000 TZS -- patent application fee

> Ada ya kuomba hataza ni kiasi gani? Ni TZS 12,000 (jedwali la ada la BRELA).

Flags: Re-read 2026-12-21 against the dated capture `brela_ada_hataza_20261207T234129Z.html`: 'Maombi ya kupatiwa hataza ... SHT 12,000 /='. Confirmed.


**7. `patent_term`** (row 120, aliases kept: 4)
Old (English, as served): patent term: A Tanzanian patent's BASE term is 10 years from the filing date (Patents (Registration) Act, Cap.217, s.39(1)). The owner/licensee may apply for up to TWO separate 5-year extensions (application required 1-12 months before each expiry, and only if the invention is being 'worked' in Tanzania or a legitimate reason for not working it is proven), reaching a MAXIMUM of 20 years only if both extensions are sought and granted. A patent that lapses at year 10 with no extension application simply expires -- 20 years is NOT an automatic term.

> Hataza ya Tanzania inadumu kwa muda gani? Muda wa msingi ni miaka 10 tangu tarehe ya kuwasilisha ombi (Sheria ya Hataza (Usajili)). Mmiliki au mwenye leseni anaweza kuomba nyongeza mbili tofauti za miaka 5 kila moja (ombi litolewe miezi 1 hadi 12 kabla ya kila kipindi kuisha, na ikiwa uvumbuzi unatumika Tanzania au sababu halali ya kutoutumia imethibitishwa), hadi kiwango cha juu cha miaka 20 ikiwa nyongeza zote mbili zimeombwa na kutolewa. Hataza isiyoombewa nyongeza huisha baada ya miaka 10.

Flags: '20 years is NOT an automatic term' folded into the last positive sentence. 'Cap.217, s.39(1)' removed (R44). Not re-read against the Act here.


**8. `company_director_minimum_age`** (row 121, aliases kept: 4)
Old (English, as served): company director minimum age: A person shall not be capable of being appointed as a director of a company if, at the time of appointment, they have not attained the age of eighteen years

> Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).



**9. `vat_deferment_limit_date`** (row 123, aliases kept: 4)
Old (English, as served): vat deferment limit date: VAT deferment on IMPORTED capital goods ceased to apply from 30 June 2026 (Finance Act 2023 s.65(b), amending VAT Act Cap.148 s.11(1) proviso: "deferment on the imported capital goods shall cease to apply on the 30th day of June, 2026"). This is now a PAST cutoff, not an upcoming deadline. Deferment on LOCALLY MANUFACTURED capital goods is UNAFFECTED by this clause and continues under the same s.11(1), which has no cutoff for that branch.

> Mtu aliyesajiliwa VAT anaweza kuomba kuahirishiwa VAT kwa bidhaa za mtaji zilizotengenezwa nchini? Ndiyo: mtu aliyesajiliwa VAT anaomba kwa Kamishna Mkuu idhini ya kuahirisha malipo ya VAT kwa bidhaa za mtaji zilizotengenezwa nchini, kwa fomu na njia iliyoagizwa; ahirisho hili halina tarehe ya kikomo (Sheria ya VAT).

Flags: C14 APPLIED: the imported-goods branch (ceased 30 June 2026) is REMOVED from the text. Source of the branch still in force: VAT Act Cap.148 R.E.2023 s.11(1): 'A registered person may ... apply to the Commissioner General for approval to defer payment of value added tax on imported or locally manufactured capital goods. Provided that, deferment on the imported capital goods shall cease to apply on the 30th day of June, 2026.' Finance Acts 2024-2026: no amendment of s.11 found (searched). 's.11(1)' and the Finance Act 2023 reference removed from the text (R44; the expired limb is gone).


**10. `vat_deferment_threshold_percentage`** (row 124, aliases kept: 4)
Old (English, as served): vat deferment threshold percentage: VAT deferment on imported capital goods (VAT Act Cap.148 s.11) is available only if the applicant's turnover IS or IS EXPECTED TO BE at least 90% taxable supplies -- this is an ELIGIBILITY TEST on the importer's business mix, not a percentage of VAT that gets deferred.

> Ni nani anastahili ahirisho la VAT kwa bidhaa za mtaji? Kamishna Mkuu anaidhinisha ombi ikiwa mwombaji anafanya shughuli za kiuchumi, mauzo yake ni au yanatarajiwa kuwa angalau asilimia 90 ya mauzo yanayotozwa kodi, anatunza kumbukumbu sahihi na kuwasilisha ritani za VAT, anatii wajibu wake chini ya sheria za kodi, na hakuna sababu za kukataa ombi. Asilimia 90 ni sharti la ustahiki kuhusu mchanganyiko wa biashara ya mwombaji, si asilimia ya VAT inayoahirishwa (Sheria ya VAT).

Flags: C14 APPLIED: 'imported' removed; the test applies to both branches in s.11(2)(a)-(d) ('the person is carrying on an economic activity; ... turnover is, or is expected to be made up of at least ninety percent of taxable supplies; ... keeps proper records and files value added tax returns; and complies with obligations under this Act and any other tax law; and ... no reasons to refuse'). The refusal grounds of s.11(3) (outstanding liability/return; conviction for tax evasion) are not added here (a meaning extension; say if you want them). 'si asilimia ya VAT inayoahirishwa' kept (real confusion).


**11. `vat_deferment_minimum_value`** (row 125, aliases kept: 4)
Old (English, as served): vat deferment minimum value: The minimum VAT payable per unit of imported capital goods for VAT deferment eligibility (VAT Act Cap.148 s.11 scheme) is TZS 10,000,000.

> Kiwango cha chini cha VAT kwa kila kipande cha bidhaa za mtaji ili kustahili ahirisho ni kiasi gani? Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji zilizotengenezwa nchini (GN 448Y ya 2023, kanuni ya 5).

Flags: C15 APPLIED WITH A CORRECTION OF THE INSTRUMENT: you asked me to add GN 608 of 2018 if the quote confirms it. It does NOT confirm it as the current instrument: GN 608/2018 reg 3(b) changed 'twenty' to 'ten' in OLD regulation 5, but GN 448Y of 2023 (published 30/6/2023, in operation 1 July 2023) reg 3 'deleted regulations 4, 5, 6, 7, 8 and 9 and substituted for them', and its new regulation 5 reads: 'the Commissioner General shall not approve an application for deferment of value added tax on imported or locally manufactured capital goods unless the value added tax payable in respect of each unit of the capital goods is ten million shillings.' So the TZS 10,000,000 now rests on GN 448Y reg 5 (R29 mode 3: the instrument I was about to add had itself been superseded). Cited as GN 448Y; the imported limb is dropped. The Regulation's own word is 'is ten million shillings' (read as a minimum, as the served fact says).


**12. `vat_deferment_form_number`** (row 126, aliases kept: 4)
Old (English, as served): vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW

> Fomu ya ombi la ahirisho la VAT kwa bidhaa za mtaji ni ipi? Ni fomu ITX.247.02.E (GN 448Y ya 2023, kanuni ya 4).

Flags: C14 APPLIED: the 'filed online via TanESW' limb is dropped (TanESW is the import single-window; no quote in the Regulations for filing through it). GN 448Y reg 4(2): 'An application for deferment of value added tax shall be in Form ITX.247.02. E as prescribed in the Schedule' (and the Form was replaced by GN 448Y reg 5).


**13. `gn487a_full_legal_name`** (row 127, aliases kept: 4)
Old (English, as served): gn487a full legal name: GN 487A is Government Notice No. 487A. Its full legal name is: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025. GN 487A is NOT Government Notice No. 605A. Government Notice No. 605A is a completely different instrument -- the 2026 minimum wage order. Never state that GN 487A's name or number is 605A.

> GN 487A ni nini hasa? GN 487A ni Tangazo la Serikali Na. 487A. Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025 (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025). Tangazo la Serikali Na. 605A ni agizo tofauti: agizo la kima cha chini cha mshahara.

Flags: Plain fact as you decided ('Never state ...' removed). GUARD: the critical query 'GN487A full name' anchors on 'gn487a full legal name'. Proposed re-pin: 'Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025'.


**14. `gn487a_vs_gn605a_disambiguation`** (row 128, aliases kept: 4)
Old (English, as served): gn487a vs gn605a disambiguation: GN 487A and GN 605A are two DIFFERENT Government Notices and must never be conflated. GN 487A = Government Notice No. 487A = The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025 (effective 28 July 2025; bars non-citizens from 15 business activities). GN 605A = Government Notice No. 605A = the Private Sector Minimum Wage Order (gazetted 13 October 2025, effective 1 January 2026; sets minimum wages, revokes the 2022 wage order). Different numbers, different subjects, different Ministries. Asking for GN 487A's name must NOT return 605A, and asking about minimum wage must NOT return 487A.

> GN 487A na GN 605A ni nini, na zinatofautianaje? GN 487A (Tangazo la Serikali Na. 487A) ni Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025: lilianza kutumika tarehe 28 Julai 2025 na linawazuia wasio raia kufanya shughuli 15 za biashara. GN 605A (Tangazo la Serikali Na. 605A) ni Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi: lilichapishwa tarehe 13 Oktoba 2025, lilianza kutumika tarehe 1 Januari 2026, linaweka kima cha chini cha mshahara na kufuta agizo la 2022. Namba tofauti, mada tofauti, wizara tofauti.

Flags: Plain fact as you decided ('must never be conflated', 'must NOT return' removed).


**15. `gn487a_legal_authority`** (row 129, aliases kept: 4)
Old (English, as served): gn487a legal authority: GN487A is made under the Business Licensing Act (Cap. 101), section 14A(2)

> GN 487A imetolewa chini ya sheria gani? Imetolewa chini ya Sheria ya Leseni za Biashara.

Flags: R44: the section number (14A(2)) and 'Cap. 101' move to metadata. Because the number WAS the substance of this row, the Swahili answer is now thinner; your call whether to keep the row.


**16. `gn487a_salon_exception`** (row 130, aliases kept: 4)
Old (English, as served): gn487a salon exception: Salon business is prohibited for non-citizens UNLESS conducted in a hotel or for tourism purposes

> Mgeni anaweza kuendesha saluni? Biashara ya saluni imezuiwa kwa wasio raia isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii.



**17. `gn487a_prohibited_activity_1`** (row 131, aliases kept: 4)
Old (English, as served): gn487a prohibited activity 1: Prohibited activity 1: Sale of goods on a wholesale and retail basis, excluding supermarkets, specialised product outlets, and wholesale centers for local producers

> Shughuli ya 1 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uuzaji wa bidhaa kwa jumla na rejareja, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.

Flags: Same limbs as the approved batch-02 statement `gn487a_wholesale_retail_exceptions`.


**18. `gn487a_prohibited_activity_2`** (row 132, aliases kept: 4)
Old (English, as served): gn487a prohibited activity 2: Prohibited activity 2: Mobile money transfers

> Shughuli ya 2 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uhamishaji wa pesa kwa simu (mobile money transfers).



## Removals

- **`beneficial_owner_information_penalty_maximum`**: C12 RESULT: NOT SOURCED, so the row is REMOVED (parked in regen_pending.md as unsourced). What I searched: the cached Companies Act Cap.212 R.E.2023 (edition asserted) sections on beneficial owners (s.15(2)(b), s.118, s.456-457, s.469) and the Finance Acts 2024-2026: none states TZS 10,000,000. What the Act does print: failure to keep or notify the register of members and beneficial owners (s.118(5)) is 'a fine of not less than one hundred thousand shillings but not exceeding one million shillings'. The TZS 10,000,000 may come from the Companies (Beneficial Ownership) regulations or a later amendment, neither of which is cached. If you want a sourced replacement, the s.118(5) figure is a candidate NEW fact (needs your approval).

- **`trademark_renewal_period`**: C13 RESULT: the Trade and Service Marks Act is NOT cached (only BRELA's service page and fee schedule are), so the row is REMOVED and parked as unconfirmed. The fee for renewal stays in `trademark_fees`.

## Findings that need your eye
- **C15:** the instrument for the VAT-deferment minimum is GN 448Y of 2023 reg 5, not GN 608 of 2018 (superseded); see row `vat_deferment_minimum_value`.
- **The public-company '7 shareholders' limb** was dropped because the Act text I read does not state it.
- **C19** (small): the approved text for `registration_certificate_processing_time` says ORS; the served channel row says BOS (formerly ORS).
- The locked facts `vat_deferment_limit_date`, `vat_deferment_threshold_percentage`, `vat_deferment_minimum_value`, `vat_deferment_form_number` still carry the imported-goods wording in their `fact` text; their texts should be amended in the regen's metadata step (R27: only the `fact`/`correct_value` fields).

## R15 guards touching this batch
| row | guard | proposed re-pin |
|---|---|---|
| `gn487a_full_legal_name` | critical query 'GN487A full name' (anchor 'gn487a full legal name') | 'Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025' (approved) |
| high-churn fee rows | approvals expire after 30 days | re-check at the regen |
No other guard anchors on a key or text in these rows.
