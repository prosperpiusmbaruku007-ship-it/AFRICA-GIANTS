# v20 batch 03 (W3b-1): 20 English served rows rewritten as Swahili, SAME MEANING (clean fact session, 2026-12-20)

**STATUS: DRAFT, NOTHING APPROVED OR APPLIED.** Rows are the English `key: value` fallback rows of the served index (`build_fact_texts()`), in index order. Rule: figures, citations, limbs unchanged; ask-aligned lead; aliases kept (they are keyed by fact key and carry over unchanged, count shown); R44 numbers of consolidated Acts move to metadata (listed per row); every meaning change is a separate flagged correction (C1-C5 below), never folded into the rewrite.

**Population note:** I count **119 English-fallback rows**, minus row 56 `gn487a_transitional_provision` (replaced) and row 81 (removed) = **117 to rewrite**, against your '97 English + 3 mixed'. I cannot reproduce your 100; the extra 17 are mostly the 15 `gn487a_prohibited_activity_N` one-liners and index housekeeping rows. Two rows are not facts at all and I propose REMOVING rather than rewriting them: `_unresolved_items` (19 chars) and `brave_search_blocked_tanzania` (a note about a search tool). Say which population you intended; I will do all 117 unless told otherwise (about 5 more batches of ~20). Rows 95, 163, 164, 165 are Swahili already (approved wording); row 65 `vat_withholding_formula_correct` is in a later batch.

## The 20 rows

**1. `paye_band_2_rate`** (row 0, aliases kept: 4)
Old (English, as served): paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000

> Kiwango cha pili cha PAYE ni asilimia ngapi? Ni asilimia 8 kwa mapato kati ya TZS 270,001 na TZS 520,000.

Flags: C1 (separate): the English row does not say 'kwa mwezi'; the bands are monthly. Rendered faithfully without it.


**2. `paye_personal_relief`** (row 2, aliases kept: 4)
Old (English, as served): paye personal relief: Tanzania has NO separate PAYE personal relief deduction. The 0% band on first TZS 270,000/month IS the effective tax-free amount. Both TZS 26,000 and TZS 27,000 'personal relief' figures are WRONG.

> Je, kuna punguzo la kibinafsi (personal relief) la PAYE Tanzania? Hapana: hakuna makato tofauti ya punguzo la kibinafsi la PAYE. Kiwango cha sifuri cha TZS 270,000 za kwanza kwa mwezi ndicho kiasi kisichotozwa kodi. Takwimu za TZS 26,000 na TZS 27,000 kama 'punguzo la kibinafsi' SI sahihi.

Flags: Both rebuttal figures kept (a served-row anchor; the no-rebuttal rule is for answer cards).


**3. `paye_p9_deadline`** (row 3, aliases kept: 4)
Old (English, as served): paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b)). 'Form P9' is Kenyan (KRA) terminology -- Tanzania's TRA has no form by that name; do not use it.

> Cheti cha mwaka cha zuio la mapato ya ajira kinatakiwa lini? Kinatakiwa ifikapo tarehe 30 Januari ya mwaka unaofuata (Sheria ya Kodi ya Mapato). 'Fomu P9' ni istilahi ya Kenya (KRA); TRA ya Tanzania haina fomu yenye jina hilo, usiitumie.

Flags: R44: 's.110(3)(b)' removed from the text (stays in the fact's metadata). C2 (separate): the approved statement for this key also gives 'ndani ya siku 30 tangu ajira iishe' for a leaver; the English row does not. Rendered faithfully without it.


**4. `p45_not_tanzanian`** (row 4, aliases kept: 4)
Old (English, as served): p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employment-income withholding certificate (Income Tax Act) -- there is no 'P9' form name in Tanzanian law either; 'P9' is Kenyan (KRA) terminology, the same defect already found and corrected in this project's paye_p9_deadline fact.

> Fomu P45 ipo Tanzania? Hapana: Fomu P45 haipo Tanzania, ni fomu ya mishahara ya Uingereza. Kinachofanana nayo Tanzania ajira inapoisha ni cheti cha mwaka cha zuio la mapato ya ajira (Sheria ya Kodi ya Mapato). Hakuna pia fomu iitwayo 'P9' katika sheria ya Tanzania; 'P9' ni istilahi ya Kenya (KRA).

Flags: Dropped the clause 'the same defect already found and corrected in this project's paye_p9_deadline fact' (project-internal, no meaning for the asker). C2 applies: the approved statement says a leaver gets the certificate within 30 days of the end of employment; the English row calls the ANNUAL certificate the equivalent.


**5. `sdl_full_name`** (row 6, aliases kept: 4)
Old (English, as served): sdl full name: SDL stands for Skills Development Levy — NOT Service Delivery Levy and NOT short-term disability leave

> SDL inamaanisha nini? SDL ni Skills Development Levy (Ushuru wa Kuendeleza Ujuzi). Si Service Delivery Levy, wala si short-term disability leave.

Flags: 'Ushuru wa Kuendeleza Ujuzi' is the wording of the approved statement for this key.


**6. `sdl_payer`** (row 8, aliases kept: 4)
Old (English, as served): sdl payer: SDL is paid by the employer only — NOT deducted from employee wages

> Nani analipa SDL, mwajiri au mfanyakazi? SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.



**7. `nssf_penalty`** (row 11, aliases kept: 4)
Old (English, as served): nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions

> Adhabu ya kuchelewa kulipa michango ya NSSF ni kiasi gani? Ni asilimia 5 ya michango isiyolipwa kwa kila mwezi.



**8. `nssf_retirement_age`** (row 12, aliases kept: 4)
Old (English, as served): nssf retirement age: NSSF pensionable (retirement) age is 60 (Cap.50 s.2, definition of 'pensionable age'). Early retirement is available from age 55 to ANY insured person within 5 years of pensionable age who has paid at least 180 monthly contributions (ss.25(c), 29) -- this is a GENERAL early-retirement provision, NOT a mining-sector-specific rate. Minimum 180 months (15 years) of contributions is required for a retirement pension (s.25(b)).

> Umri wa kustaafu wa NSSF ni miaka mingapi? Umri wa pensheni (kustaafu) wa NSSF ni miaka 60 (Sheria ya NSSF). Kustaafu mapema kunawezekana kuanzia umri wa miaka 55 kwa mwanachama yeyote aliyewekewa bima aliye ndani ya miaka 5 kabla ya umri wa pensheni na aliyelipa angalau michango 180 ya kila mwezi; hii ni kanuni ya jumla ya kustaafu mapema, SI kiwango maalum cha sekta ya madini. Pensheni ya kustaafu inahitaji angalau miezi 180 (miaka 15) ya michango.

Flags: R44: 'Cap.50 s.2', 'ss.25(c), 29' and 's.25(b)' removed from the text (metadata).


**9. `vat_reduced_rates`** (row 14, aliases kept: 4)
Old (English, as served): vat reduced rates: Tanzania does NOT have reduced VAT rates of 5% or 10% for any product category (food, electricity, etc.) — there is no such thing as a category-based reduced VAT rate. The only rates are 18% standard, 0% zero-rated, and exempt (no VAT). SEPARATELY, a narrower 16% rate applies to a specific TRANSACTION TYPE, not a product category: B2C taxable supplies to a person in Mainland Tanzania who is NOT VAT-registered, paid through a bank or electronic payment system approved by the Commissioner General, effective 1 Sep 2025 (Finance Act 2025). This does not contradict 'no 5%/10% category rates' — it is a payment-channel/customer-type carve-out on top of the standard rate, not a reduced rate for a good or service category.

> Tanzania ina viwango vya VAT vilivyopunguzwa vya asilimia 5 au 10? Hapana: hakuna viwango vilivyopunguzwa vya asilimia 5 au 10 kwa kundi lolote la bidhaa (chakula, umeme n.k.); hakuna kiwango cha VAT kinachotegemea kundi la bidhaa. Viwango pekee ni asilimia 18 (kawaida), asilimia 0 (zero-rated) na zisizo na VAT (zilizosamehewa). TOFAUTI, kiwango finyu cha asilimia 16 kinatumika kwa AINA YA MUAMALA, si kundi la bidhaa: mauzo ya kawaida yanayotozwa kodi kwa mtu wa Tanzania Bara asiyesajiliwa VAT, yanayolipwa kupitia benki au mfumo wa malipo ya kielektroniki ulioidhinishwa na Kamishna Mkuu, kuanzia 1 Septemba 2025 (Sheria ya Fedha 2025). Hii haipingani na kauli ya kutokuwepo kwa viwango vya asilimia 5 au 10 vya makundi: ni upekee wa njia ya malipo na aina ya mteja juu ya kiwango cha kawaida, si kiwango kilichopunguzwa kwa kundi la bidhaa au huduma.

Flags: C3 (separate, IMPORTANT): this row says the 16% rate is 'effective 1 Sep 2025'. CLAUDE.md Section 11 and the approved statement for this key say implementation rules are pending a Commissioner General notice and TRA has not announced the start. Rendered faithfully; the correction is below.


**10. `vat_registration_threshold`** (row 15, aliases kept: 4)
Old (English, as served): vat registration threshold: VAT registration threshold is TZS 200,000,000 per year OR TZS 100,000,000 per 6 months

> Kizingiti cha kusajili VAT ni kiasi gani? Ni mauzo ya TZS 200,000,000 kwa mwaka au TZS 100,000,000 kwa miezi 6.

Flags: C4 (separate): R2 requires the instrument for a threshold; this row names none. Proposed addition below.


**11. `vat_withholding_goods`** (row 16, aliases kept: 4)
Old (English, as served): vat withholding goods: VAT withholding on goods is 3% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT Act s.5(5)). The standard 18% VAT rate is split: the withholding agent remits 3% to TRA and the supplier receives the remaining 15%.

> VAT ya zuio kwa bidhaa ni asilimia ngapi? Ni asilimia 3 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 3 TRA na muuzaji anapokea asilimia 15 iliyobaki.

Flags: R44: 'VAT Act s.5(5)' removed from the text (metadata). The English does not define 'withholding agent'; the approved statement does (not added: meaning change).


**12. `vat_withholding_services`** (row 17, aliases kept: 4)
Old (English, as served): vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT Act s.5(5)). The standard 18% VAT rate is split: the withholding agent remits 6% to TRA and the supplier receives the remaining 12% (the statute states this 12% expressly).

> VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).

Flags: R44: 'VAT Act s.5(5)' removed (metadata).


**13. `gn487a_effective_date`** (row 19, aliases kept: 4)
Old (English, as served): gn487a effective date: GN 487A came into effect on 28 July 2025

> GN 487A ilianza kutumika lini? Ilianza kutumika tarehe 28 Julai 2025.



**14. `gn605a_effective_date`** (row 23, aliases kept: 4)
Old (English, as served): gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026

> GN 605A ilianza kutumika lini? Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi (GN 605A) lilianza kutumika tarehe 1 Januari 2026.



**15. `gn605a_average_increase`** (row 24, aliases kept: 4)
Old (English, as served): gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month

> Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni kiasi gani? Ni asilimia 33.4, kutoka TZS 275,060 hadi TZS 358,322 kwa mwezi.



**16. `commissioner_objection_deadline`** (row 28, aliases kept: 4)
Old (English, as served): commissioner objection deadline: TRA Commissioner must determine an objection within 6 months from date of admission — NOT 90 days

> Kamishna wa TRA anapaswa kuamua pingamizi ndani ya muda gani? Ndani ya miezi 6 tangu tarehe pingamizi lilipokubaliwa, SI siku 90.



**17. `trab_appeal_two_steps`** (row 29, aliases kept: 4)
Old (English, as served): trab appeal two steps: TRAB appeal requires TWO steps: (1) Notice of Intention within 30 days AND (2) Statement of Appeal within 45 days

> Rufaa kwa TRAB ina hatua ngapi? Hatua MBILI: (1) Notisi ya Nia (Notice of Intention) ndani ya siku 30 NA (2) Taarifa ya Rufaa (Statement of Appeal) ndani ya siku 45.

Flags: C5 (separate, IMPORTANT): the advisor/founder REWROTE the approved statement for this key on 2026-12-07 because this very wording reads as sequential (30 + 45 = 75 days) and mislabels the first step; both periods run from receipt of the Commissioner General's decision. Rendered faithfully here ONLY so you can see it; the recommended text is the correction below.


**18. `objection_deposit_requirement`** (row 30, aliases kept: 4)
Old (English, as served): objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of the assessed tax. This payment is due CONCURRENTLY with lodging the objection -- i.e., within the same 30-day period allowed for filing the objection itself (Tax Administration Act, Cap.438 R.E.2023, s.62(7)-(9)) -- NOT on a separate 15-day clock.

> Nalipa kiasi gani kabla pingamizi langu la kodi halijakubaliwa? Mlipakodi anapaswa kulipa kiasi KIKUBWA ZAIDI kati ya kodi isiyopingwa au theluthi moja ya kodi iliyokadiriwa. Malipo haya yanafanyika wakati huo huo wa kuwasilisha pingamizi, yaani ndani ya siku 30 zilezile za kuwasilisha pingamizi (Sheria ya Usimamizi wa Kodi), SI kwa kipindi tofauti cha siku 15.

Flags: R44: 's.62(7)-(9)' and 'Cap.438 R.E.2023' removed from the text (metadata).


**19. `stamp_duty_property_transfer`** (row 32, aliases kept: 4)
Old (English, as served): stamp duty property transfer: Stamp duty on transfer/conveyance of land or buildings is TIERED: 0.5% on the first TZS 100,000 of consideration/market value, then 1% on the value in excess of TZS 100,000 (Stamp Duty Act, Cap.189, Schedule, Article 22(b) 'CONVEYANCE') -- NOT a flat 1%.

> Ushuru wa stempu wa kuhamisha ardhi au majengo ni kiasi gani? Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000 (Sheria ya Ushuru wa Stempu, Jedwali, 'CONVEYANCE'), SI asilimia 1 moja kwa moja.

Flags: R44: 'Cap.189' and 'Article 22(b)' removed (metadata). Observation, not checked: the R11 OOC list names stamp duty, so I did not verify this row is reachable.


**20. `permit_class_b_employed`** (row 33, aliases kept: 4)
Old (English, as served): permit class b employed: Class B Residence Permit is for EMPLOYED EXPATRIATES working for companies — NOT for investors

> Kibali cha ukazi Class B ni cha nani? Ni cha wageni walioajiriwa wanaofanya kazi kwa kampuni, SI cha wawekezaji.



## Separate flagged corrections (meaning changes; NOT part of the rewrite, each needs its own approve / edit / reject)
- **C1 `paye_band_2_rate`:** add "kwa mwezi" (bands are monthly; the approved statement says so).
- **C2 `paye_p9_deadline`, `p45_not_tanzanian`:** the approved statements add that a leaver gets the withholding certificate within 30 days of the end of employment (`paye_p9_deadline` BATCH_01 / `p45_not_tanzanian` BATCH_02). The served English rows give only the 30 January annual date (and call the annual certificate the termination equivalent). Proposed: add the 30-day limb to both, from the approved texts.
- **C3 `vat_reduced_rates`:** replace "kuanzia 1 Septemba 2025" for the 16% by the approved statement's position: Finance Act 2025 set the 16% rate, but TRA has not announced when it starts. Proposed text for that sentence: "Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia."
- **C4 `vat_registration_threshold`:** add the instrument (R2): "(GN 448Y ya 2023; Sheria ya VAT)": 200,000,000 per 12 months, 100,000,000 per 6 months. Source read in batch 01 (GN 448Y reg 4; VAT Act s.28(2)).
- **C5 `trab_appeal_two_steps`:** replace with the approved statement: "Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa tangu tarehe ulipopokea taarifa ya uamuzi wa Kamishna Mkuu." (Tax Revenue Appeals Act Cap.408 R.E.2023, read 2026-12-07.) **Recommended; the faithful rendering above repeats a wording already judged misleading.**

## Decisions I need
1. Approve / edit / reject each of the 20 rewrites (C-flagged rows: say whether to approve the faithful text, the correction, or both as two steps).
2. Approve / edit / reject C1-C5.
3. Population: all 117, and remove `_unresolved_items` and `brave_search_blocked_tanzania`?
