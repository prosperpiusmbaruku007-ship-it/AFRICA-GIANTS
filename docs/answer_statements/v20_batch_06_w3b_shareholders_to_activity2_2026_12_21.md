# v20 batch 06 (W3b-4): the next 20 English served rows as positive Swahili, SAME MEANING (clean fact session, 2026-12-21)

**STATUS: DRAFT, NOTHING APPROVED OR APPLIED.** Same rules as batches 03-05. Recorded today before this draft: batch 05 approved (19 as drafted; `NSSF_split_triggers` with your two sentences removed; the s.12(3) limb is flagged for re-read in the fact's metadata `_s12_3_reread_flag`), the two WCF rewrites approved and pinned in `approvals.json` batch 17 (#18, #19), `BRELA_COSOTA_split` got `\bORT\b` added to its wrong_patterns (`ort.go.tz` was already there), approvals batch 18 pinned.

Remaining after this batch: gn487a_prohibited_activity_4 to _15 and the other short GN 487A rows, the NSSF/benefit one-liners, the PAYE-adjacent short rows, presumptive-tax and council-levy rows (about 30 rows, two more batches).

**1. `minimum_shareholders`** (row 112, aliases kept: 4)
Old (English, as served): minimum shareholders: A private company under the Companies Act Cap.212 requires a minimum of 2 shareholders (members) -- EXCEPT that since the 2021 amendment (s.26A, 'Single shareholder'), a private company may now be formed or continued with just 1 shareholder as an exception to the general rule. A PUBLIC company requires a minimum of 7 shareholders, not 2. Shareholders are PERSONS/MEMBERS, NOT 'employees' -- a shareholder need not be an employee of the company.

> Kampuni binafsi inahitaji wanahisa wangapi angalau? Kampuni binafsi inahitaji wanahisa wasiopungua 2 (Sheria ya Makampuni); lakini tangu marekebisho ya 2021, kampuni binafsi inaweza kuanzishwa au kuendelea na mwanahisa 1 tu. Kampuni ya umma inahitaji wanahisa wasiopungua 7. Mwanahisa ni mtu au mwanachama; si lazima awe mfanyakazi wa kampuni.

Flags: C10 (separate): the English row says 'a private company may be formed with 1 shareholder' (2021 amendment). The approved statements and the Act text read in batch 02 speak of the 'limited liability single shareholder company' (kampuni ya mwanahisa mmoja yenye dhima ndogo). Rendered faithfully; recommended wording: 'kampuni ya mwanahisa mmoja yenye dhima ndogo inaweza kuanzishwa na mwanahisa 1'. 's.26A' removed (R44).


**2. `registration_certificate_processing_time`** (row 113, aliases kept: 4)
Old (English, as served): registration certificate processing time: 3 days -- company registration certificate processing time

> Cheti cha usajili wa kampuni kinatolewa baada ya siku ngapi? Kinatolewa ndani ya siku 3.

Flags: HIGH churn key. C11 (separate): the approved statement for this key adds 'kupitia mfumo wa ORS ... ikiwa taarifa ulizoingiza ni sahihi; ikihitajika taarifa za ziada, mwombaji hujulishwa ndani ya siku tatu'. Rendered faithfully (short); recommended: the approved statement text.


**3. `annual_return_form_number`** (row 114, aliases kept: 4)
Old (English, as served): annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-return DUTY itself now sits at s.131 of the Companies Act Cap.212 R.E.2023 (28-day filing deadline from the return date), not s.128 -- current s.128 is 'Regulations as to branch register', an unrelated provision. Do not 'correct' the form's name to match the current section number; BRELA and practitioners still call it Form 128.

> Ritani ya mwaka ya kampuni inawasilishwa kwa fomu gani? Ni Fomu Na. 128. Jina hilo ni la zamani, kutoka uhesabuji wa Sheria ya Makampuni ya 2002; wajibu wenyewe wa ritani ya mwaka sasa uko kwenye kifungu tofauti cha Sheria ya Makampuni, na ritani inawasilishwa ndani ya siku 28 tangu tarehe ya ritani. BRELA na wataalamu bado wanaiita Fomu 128.

Flags: R44: 's.131' and 's.128' removed (the renumbering lives in metadata). 'Do not correct the name' (model-directed) removed; its meaning is carried by the last sentence.


**4. `beneficial_owner_information_penalty_maximum`** (row 115, aliases kept: 4)
Old (English, as served): beneficial owner information penalty maximum: 10,000,000 TZS -- maximum penalty for beneficial-owner non-disclosure

> Adhabu ya juu ya kutotoa taarifa za wamiliki manufaa ni kiasi gani? Ni TZS 10,000,000.

Flags: C12 (separate, needs a source): no instrument is named, and I did not find the penalty section in the cached Companies Act R.E.2023 in the time I had (R2: a penalty figure needs its instrument). Rendered faithfully; recommend I locate the section before approval, or hold the row.


**5. `business_name_maintenance_fee`** (row 116, aliases kept: 4)
Old (English, as served): business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name active) is TZS 5,000. This is separate from the initial application/registration fee, which is TZS 15,000.

> Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).

Flags: HIGH churn (approval expires after 30 days). Dated to the capture of 2026-12-06 already used for the approved statement `business_name_maintenance_fee`.


**6. `name_similarity_threshold`** (row 117, aliases kept: 4)
Old (English, as served): name similarity threshold: BRELA does not use a numeric similarity percentage as a legal rule for rejecting a proposed company name. The actual test (Companies Rules 2006 rr.2-3, under Companies Act Cap.212; and the Business Names (Registration) Act Cap.213) is QUALITATIVE: a name is rejected if it is 'identical with or similar to' an existing name such that it is 'likely to mislead the public,' or is otherwise undesirable, at the Registrar's discretion. A commonly-cited '50%' figure is an ORS (Online Registration System) on-screen UI similarity indicator, not a codified legal threshold.

> BRELA inakataa jina la kampuni kwa msingi gani wa kufanana? BRELA haitumii asilimia ya kufanana kama sheria ya kukataa jina. Kipimo cha kisheria ni cha ubora: jina linakataliwa likiwa sawa au linalofanana na jina lililopo kiasi kwamba linaweza kupotosha umma, au halifai vinginevyo, kwa uamuzi wa Msajili (Kanuni za Makampuni 2006; Sheria ya Makampuni; Sheria ya Majina ya Biashara (Usajili)). Asilimia 50 inayotajwa mara nyingi ni kiashiria cha kufanana kwenye mfumo wa usajili mtandaoni (ORS), si kiwango cha kisheria.

Flags: The 50% sentence is kept in plain lowercase because it answers a real customer confusion; delete it if you prefer. Rule numbers 'rr.2-3' and 'Cap.213' removed (R44).


**7. `trademark_renewal_period`** (row 118, aliases kept: 4)
Old (English, as served): trademark renewal period: UNCONFIRMED: the trademark registration/renewal term length in Tanzania (previously stated as 'saba years'/7 years) could not be sourced. BRELA's own fee schedule confirms a renewal fee (TZS 30,000) and Form TM/SM 9 'Renewal of Registration of a Mark' exist, but does not state the term length. tanzlii.org (the Trade and Service Marks Act/Regulations primary text) was unreachable. Do not assert a specific number of years until this is confirmed against primary text.

> Alama ya biashara inasajiliwa kwa miaka mingapi, na kuhuisha ni lini? Muda wa usajili na wa kuhuisha alama ya biashara Tanzania haujathibitishwa. Jedwali la ada la BRELA linaonyesha ada ya kuhuisha ya TZS 30,000 na fomu TM/SM 9 ('Renewal of Registration of a Mark'), lakini halitaji idadi ya miaka. Thibitisha muda huo na BRELA.

Flags: C13 (separate): an 'unconfirmed' row. The tool-failure remark ('tanzlii unreachable') is removed (R30: a tool failure is not a property of the source). The Trade and Service Marks Act probably states the term; I did not read it. Recommend either I source it, or you remove the row (the fee is in `trademark_fees`).


**8. `application_fee_patent`** (row 119, aliases kept: 4)
Old (English, as served): application fee patent: 12,000 TZS -- patent application fee

> Ada ya kuomba hataza ni kiasi gani? Ni TZS 12,000 (jedwali la ada la BRELA).

Flags: Re-read 2026-12-21 against the dated capture `brela_ada_hataza_20261207T234129Z.html`: 'Maombi ya kupatiwa hataza ... SHT 12,000 /='. Confirmed.


**9. `patent_term`** (row 120, aliases kept: 4)
Old (English, as served): patent term: A Tanzanian patent's BASE term is 10 years from the filing date (Patents (Registration) Act, Cap.217, s.39(1)). The owner/licensee may apply for up to TWO separate 5-year extensions (application required 1-12 months before each expiry, and only if the invention is being 'worked' in Tanzania or a legitimate reason for not working it is proven), reaching a MAXIMUM of 20 years only if both extensions are sought and granted. A patent that lapses at year 10 with no extension application simply expires -- 20 years is NOT an automatic term.

> Hataza ya Tanzania inadumu kwa muda gani? Muda wa msingi ni miaka 10 tangu tarehe ya kuwasilisha ombi (Sheria ya Hataza (Usajili)). Mmiliki au mwenye leseni anaweza kuomba nyongeza mbili tofauti za miaka 5 kila moja (ombi litolewe miezi 1 hadi 12 kabla ya kila kipindi kuisha, na ikiwa uvumbuzi unatumika Tanzania au sababu halali ya kutoutumia imethibitishwa), hadi kiwango cha juu cha miaka 20 ikiwa nyongeza zote mbili zimeombwa na kutolewa. Hataza isiyoombewa nyongeza huisha baada ya miaka 10.

Flags: '20 years is NOT an automatic term' folded into the last positive sentence. 'Cap.217, s.39(1)' removed (R44). Not re-read against the Act here.


**10. `company_director_minimum_age`** (row 121, aliases kept: 4)
Old (English, as served): company director minimum age: A person shall not be capable of being appointed as a director of a company if, at the time of appointment, they have not attained the age of eighteen years

> Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).



**11. `vat_deferment_limit_date`** (row 123, aliases kept: 4)
Old (English, as served): vat deferment limit date: VAT deferment on IMPORTED capital goods ceased to apply from 30 June 2026 (Finance Act 2023 s.65(b), amending VAT Act Cap.148 s.11(1) proviso: "deferment on the imported capital goods shall cease to apply on the 30th day of June, 2026"). This is now a PAST cutoff, not an upcoming deadline. Deferment on LOCALLY MANUFACTURED capital goods is UNAFFECTED by this clause and continues under the same s.11(1), which has no cutoff for that branch.

> Ahirisho la VAT kwa bidhaa za mtaji zilizoagizwa kutoka nje bado lipo? Ahirisho la VAT (deferment) kwa bidhaa za mtaji zilizoagizwa kutoka nje lilikoma kutumika tarehe 30 Juni 2026 (Sheria ya Fedha 2023, Kifungu 65(b)). Ahirisho kwa bidhaa za mtaji zilizotengenezwa nchini halijaathiriwa na linaendelea, bila tarehe ya kikomo.

Flags: 'Cap.148 s.11(1) proviso' removed (R44); the Finance Act 2023 section is kept. The wording 'now a PAST cutoff' became the past tense of 'lilikoma'.


**12. `vat_deferment_threshold_percentage`** (row 124, aliases kept: 4)
Old (English, as served): vat deferment threshold percentage: VAT deferment on imported capital goods (VAT Act Cap.148 s.11) is available only if the applicant's turnover IS or IS EXPECTED TO BE at least 90% taxable supplies -- this is an ELIGIBILITY TEST on the importer's business mix, not a percentage of VAT that gets deferred.

> Ni nani anastahili ahirisho la VAT kwa bidhaa za mtaji zilizoagizwa? Mwombaji anastahili ikiwa mauzo yake yanayotozwa kodi ni angalau asilimia 90 ya mauzo yake, au yanatarajiwa kuwa hivyo; ni sharti la ustahiki kuhusu mchanganyiko wa biashara ya mwagizaji, si asilimia ya VAT inayoahirishwa (Sheria ya VAT).

Flags: C14 (separate, for your call): the imported-goods branch of deferment ended on 30 June 2026 (previous row). This row, `vat_deferment_minimum_value` and `vat_deferment_form_number` describe the same scheme. Keep only if you want the history of the scheme served; otherwise remove all three. 'si asilimia ya VAT inayoahirishwa' kept (a real confusion).


**13. `vat_deferment_minimum_value`** (row 125, aliases kept: 4)
Old (English, as served): vat deferment minimum value: The minimum VAT payable per unit of imported capital goods for VAT deferment eligibility (VAT Act Cap.148 s.11 scheme) is TZS 10,000,000.

> Kiwango cha chini cha VAT kwa kila kipande cha bidhaa za mtaji zilizoagizwa ili kustahili ahirisho ni kiasi gani? Ni TZS 10,000,000 (Sheria ya VAT).

Flags: C15 (separate): R2 wants the instrument that sets the figure; CLAUDE.md R29 records it as GN 608 of 2018 (which halved 20,000,000). I did not re-read GN 608 for this. Recommended wording: '(GN 608 ya 2018)'. See C14.


**14. `vat_deferment_form_number`** (row 126, aliases kept: 4)
Old (English, as served): vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW

> Fomu ya ombi la ahirisho la VAT kwa bidhaa za mtaji ni ipi? Ni ITX 247.02.E, inawasilishwa mtandaoni kupitia TanESW.

Flags: See C14.


**15. `gn487a_full_legal_name`** (row 127, aliases kept: 4)
Old (English, as served): gn487a full legal name: GN 487A is Government Notice No. 487A. Its full legal name is: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025. GN 487A is NOT Government Notice No. 605A. Government Notice No. 605A is a completely different instrument -- the 2026 minimum wage order. Never state that GN 487A's name or number is 605A.

> GN 487A ni nini hasa? GN 487A ni Tangazo la Serikali Na. 487A. Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025 (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025). Tangazo la Serikali Na. 605A ni agizo tofauti: agizo la kima cha chini cha mshahara.

Flags: Plain fact as you decided ('Never state ...' removed). GUARD: the critical query 'GN487A full name' anchors on 'gn487a full legal name'. Proposed re-pin: 'Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025'.


**16. `gn487a_vs_gn605a_disambiguation`** (row 128, aliases kept: 4)
Old (English, as served): gn487a vs gn605a disambiguation: GN 487A and GN 605A are two DIFFERENT Government Notices and must never be conflated. GN 487A = Government Notice No. 487A = The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025 (effective 28 July 2025; bars non-citizens from 15 business activities). GN 605A = Government Notice No. 605A = the Private Sector Minimum Wage Order (gazetted 13 October 2025, effective 1 January 2026; sets minimum wages, revokes the 2022 wage order). Different numbers, different subjects, different Ministries. Asking for GN 487A's name must NOT return 605A, and asking about minimum wage must NOT return 487A.

> GN 487A na GN 605A ni nini, na zinatofautianaje? GN 487A (Tangazo la Serikali Na. 487A) ni Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025: lilianza kutumika tarehe 28 Julai 2025 na linawazuia wasio raia kufanya shughuli 15 za biashara. GN 605A (Tangazo la Serikali Na. 605A) ni Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi: lilichapishwa tarehe 13 Oktoba 2025, lilianza kutumika tarehe 1 Januari 2026, linaweka kima cha chini cha mshahara na kufuta agizo la 2022. Namba tofauti, mada tofauti, wizara tofauti.

Flags: Plain fact as you decided ('must never be conflated', 'must NOT return' removed).


**17. `gn487a_legal_authority`** (row 129, aliases kept: 4)
Old (English, as served): gn487a legal authority: GN487A is made under the Business Licensing Act (Cap. 101), section 14A(2)

> GN 487A imetolewa chini ya sheria gani? Imetolewa chini ya Sheria ya Leseni za Biashara.

Flags: R44: the section number (14A(2)) and 'Cap. 101' move to metadata. Because the number WAS the substance of this row, the Swahili answer is now thinner; your call whether to keep the row.


**18. `gn487a_salon_exception`** (row 130, aliases kept: 4)
Old (English, as served): gn487a salon exception: Salon business is prohibited for non-citizens UNLESS conducted in a hotel or for tourism purposes

> Mgeni anaweza kuendesha saluni? Biashara ya saluni imezuiwa kwa wasio raia isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii.



**19. `gn487a_prohibited_activity_1`** (row 131, aliases kept: 4)
Old (English, as served): gn487a prohibited activity 1: Prohibited activity 1: Sale of goods on a wholesale and retail basis, excluding supermarkets, specialised product outlets, and wholesale centers for local producers

> Shughuli ya 1 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uuzaji wa bidhaa kwa jumla na rejareja, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.

Flags: Same limbs as the approved batch-02 statement `gn487a_wholesale_retail_exceptions`.


**20. `gn487a_prohibited_activity_2`** (row 132, aliases kept: 4)
Old (English, as served): gn487a prohibited activity 2: Prohibited activity 2: Mobile money transfers

> Shughuli ya 2 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uhamishaji wa pesa kwa simu (mobile money transfers).



## Separate flagged corrections in this batch
C10 `minimum_shareholders` (single-shareholder wording); C11 `registration_certificate_processing_time` (use the approved statement); C12 `beneficial_owner_information_penalty_maximum` (no instrument, penalty section not located); C13 `trademark_renewal_period` (unconfirmed row; source it or remove); C14 the three VAT-deferment rows (the imported-goods branch ended 30 June 2026; keep or remove); C15 `vat_deferment_minimum_value` (add GN 608 of 2018).

## R15 guards touching this batch
| row | guard | proposed re-pin |
|---|---|---|
| `gn487a_full_legal_name` | critical query 'GN487A full name' (anchor 'gn487a full legal name') | 'Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025' |
| `annual_return_form_number`, `registration_certificate_processing_time`, `business_name_maintenance_fee`, fee rows | high-churn approvals expire after 30 days | re-check at the regen, as the approved statements already require |
No other guard anchors on a key or text in these 20 rows (checked by key in the regen guard, payload gates and the precompute file; the dry run re-verifies).

## Decisions I need
Approve / edit / reject each of the 20; decide C10-C15.
