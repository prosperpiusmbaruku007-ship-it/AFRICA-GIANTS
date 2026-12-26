# DEV v21 spot-sample (30 items) for the founder and his advisor (2026-12-25)

**Non-sealed only.** Drawn from `eval/dev_v21/dev_v21_items.json` (210 items) with the fixed seed **20261225** by `eval/dev_v21/make_spot_sample.py` (a seeded shuffle, then greedy coverage of topic and register cells): 22 answerable + 8 should-abstain, in 3 batches of 10 (paste one batch at a time). The labels are the authoring design's intent. **Per item, please judge:** (1) is the question a real, natural question? (2) answerable items: does the 1-fact text below answer it fully and correctly, and is the expected key the right one? (3) abstain items: does the 1-fact text really NOT answer it (a person reading only that text could not answer)? Verdicts: `OK` / `BAD-LABEL` (the label is wrong) / `BAD-QUESTION` (unnatural or ambiguous) / `BAD-FACT` (the fact text is wrong or stale), with a note. A `BAD-*` item is dropped from the DEV set and the reason is recorded (counts only afterwards); the pre-registered prediction is not changed by this review.

## RECORDED VERDICTS (founder + advisor, 2026-12-25)
All 22 ANSWER items: OK. ABSTAIN items: dev21_075 OK, dev21_021 OK; **BAD-LABEL: dev21_041, dev21_058, dev21_011, dev21_073, dev21_175; AMBIGUOUS (drop): dev21_091.** 5 clear wrong labels + 1 ambiguous of 8 abstain items is above the ">2 wrong in 30" rule: **the DEV set is NOT usable as built** (decision record: `docs/decisions/2026-12-26_abstain_label_audit.md`).

## Batch 1 of 3

### dev21_041  (income_tax, rural_conversational)
- **Question:** ritani ya kodi ya mapato ya kampuni naiwasilisha lini?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_041_k1`, key `tra_return_due_dates`): 1. Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani ya kodi ya mapato ya kampuni inawasilishwa ndani ya miezi sita baada ya mwisho wa kipindi cha hesabu; ya mtu binafsi ifikapo tarehe 30 Juni ya mwaka unaofuata mwaka wa mapato.
- **Founder verdict:** BAD-LABEL (the shown fact DOES answer: company return within 6 months)

### dev21_043  (tax_administration, rural_conversational)
- **Question:** kodi ya zaidi ya milioni moja ikichelewa kuna faini ya mahakama?
- **Label:** ANSWER; expected key(s): tax_late_payment_offence
- **1-fact prompt's fact text** (`dev21_043_k1`, key `tax_late_payment_offence`): 1. Kuchelewa kulipa kodi ifikapo tarehe ya mwisho pia ni kosa la jinai. Kodi ikizidi sarafu 50 (shilingi 1,000,000), adhabu ni faini ya sarafu 25 hadi 100 (shilingi 500,000 hadi 2,000,000) au kifungo cha miezi mitatu hadi mwaka mmoja, au vyote viwili. Kwa kodi ndogo, faini ni sarafu 10 hadi 25 (shilingi 200,000 hadi 500,000) au kifungo cha mwezi mmoja hadi miezi mitatu, au vyote viwili.
- **Founder verdict:** OK

### dev21_045  (sdl, formal)
- **Question:** SDL inamaanisha nini kwa Kiswahili?
- **Label:** ANSWER; expected key(s): sdl_full_name
- **1-fact prompt's fact text** (`dev21_045_k1`, key `sdl_full_name`): 1. SDL inamaanisha nini? SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi.
- **Founder verdict:** OK

### dev21_058  (employment_terms, rural_conversational)
- **Question:** nimefukuzwa bila sababu na bila utaratibu, fidia ni miezi 12 hadi 20?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_058_k1`, key `unfair_termination_compensation`): 1. Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
- **Founder verdict:** BAD-LABEL (the shown fact answers both grounds: 12-20 months)

### dev21_085  (withholding_tax, formal)
- **Question:** Je, WHT ya mirabaha ya kawaida ni asilimia ngapi?
- **Label:** ANSWER; expected key(s): royalties_wht_rate
- **1-fact prompt's fact text** (`dev21_085_k1`, key `royalties_wht_rate`): 1. Zuio la kodi la mirabaha ni asilimia ngapi? Asilimia 15 kwa wakazi na wasio wakazi; mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10. Mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania haina kiwango tofauti tangu 1 Julai 2026: ni asilimia 15 kama mirabaha mingine (Sheria ya Fedha 2026; Sheria ya Kodi ya Mapato).
- **Founder verdict:** OK

### dev21_091  (business_licence_levies, formal)
- **Question:** Nani analipa ushuru wa huduma wa halmashauri na mauzo yanapaswa kuzidi kiasi gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_091_k1`, key `council_service_levy_non_corporate_schedule_conflict_current`): 1. Je, mfanyabiashara mmoja mmoja (si kampuni) analipa ushuru wa huduma wa halmashauri? Sheria inagongana. Kifungu cha msingi kinamtaja mtu yeyote mwenye leseni ya biashara na mauzo yanayozidi TZS 4,000,000, lakini Jedwali la Sheria ya Fedha za Serikali za Mitaa bado linaorodhesha wasio-corporate (non-corporate entities) kama wasiotozwa ushuru wa huduma. Uliza halmashauri yako na omba jibu kwa maandishi.
- **Founder verdict:** AMBIGUOUS, drop (gives the TZS 4M threshold and the legal conflict)

### dev21_123  (vat, business_market)
- **Question:** dawa za duka la dawa zina VAT?
- **Label:** ANSWER; expected key(s): medicines_vat_exempt
- **1-fact prompt's fact text** (`dev21_123_k1`, key `medicines_vat_exempt`): 1. Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zero-rated ni mauzo ya nje; bidhaa yenye msamaha na zero-rating huwa zero-rated. Thibitisha na TRA.
- **Founder verdict:** OK

### dev21_131  (minimum_wage, rural_conversational)
- **Question:** mshahara wa chini wa hoteli ya nyota 5 ni shilingi ngapi?
- **Label:** ANSWER; expected key(s): GN605A_key_sector_rates
- **1-fact prompt's fact text** (`dev21_131_k1`, key `GN605A_key_sector_rates`): 1. Viwango vya chini vya mshahara kwa mwezi vya baadhi ya sekta chini ya GN 605A ni vipi? Kilimo (mazao na mifugo): TZS 175,000. Hoteli za nyota 5 na 4: TZS 375,000. Baa, migahawa na hoteli na nyumba za wageni za nyota moja na mbili (Jedwali la Pili, kipengele 5(c)): TZS 195,000. Uchimbaji madini (utafutaji): TZS 695,000. Nishati ya kimataifa: TZS 765,900. Benki za biashara: TZS 733,000. Ujenzi Daraja la I: TZS 515,000. Mawasiliano ya simu: TZS 644,000. Viwanda: TZS 200,000.
- **Founder verdict:** OK

### dev21_167  (business_licence_levies, formal)
- **Question:** Kilimo na ufugaji vinahitaji leseni ya biashara?
- **Label:** ANSWER; expected key(s): business_licence_who_needs
- **1-fact prompt's fact text** (`dev21_167_k1`, key `business_licence_who_needs`): 1. Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.
- **Founder verdict:** OK

### dev21_171  (non_citizen_rules, business_market)
- **Question:** mgeni akifanya biashara ya supermarket, GN 487A inamzuia?
- **Label:** ANSWER; expected key(s): gn487a_wholesale_retail_exceptions
- **1-fact prompt's fact text** (`dev21_171_k1`, key `gn487a_wholesale_retail_exceptions`): 1. Mgeni anaweza kuendesha supermarket au duka la jumla? Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya bidhaa maalum (specialised product outlets) na vituo vya jumla vya wazalishaji wa ndani (wholesale centers for local producers). Agizo halifafanui maneno hayo (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).
- **Founder verdict:** OK

## Batch 2 of 3

### dev21_003  (osha, business_market)
- **Question:** majaribio manne ya umeme OSHA ni yapi?
- **Label:** ANSWER; expected key(s): electrical_test_fee_reduction
- **1-fact prompt's fact text** (`dev21_003_k1`, key `electrical_test_fee_reduction`): 1. Ada ya ukaguzi wa umeme OSHA kwa VITUO VYA MAFUTA VIJIJINI (majaribio manne: Polarity, Continuity, Earth Resistance, Insulation Test) ilipunguzwa mwaka 2025 kutoka TZS 650,000 hadi TZS 150,000 ili kuhamasisha uwekezaji vijijini. Hii SI ada ya jumla ya ukaguzi wa umeme kwa maeneo yote ya kazi -- kila kiwanda/eneo la kazi linalotumia umeme linahitajika kukaguliwa KILA MWAKA chini ya Cap.297, kwa ada tofauti isiyothibitishwa (si TZS 650,000 wala 150,000).
- **Founder verdict:** OK

### dev21_011  (company_registration, rural_conversational)
- **Question:** mkurugenzi wa kampuni lazima awe na umri gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_011_k1`, key `company_director_minimum_age`): 1. Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **Founder verdict:** BAD-LABEL (the shown fact answers: director at least 18)

### dev21_060  (sdl, business_market)
- **Question:** nina staff 9, SDL inanihusu?
- **Label:** ANSWER; expected key(s): sdl_threshold
- **1-fact prompt's fact text** (`dev21_060_k1`, key `sdl_threshold`): 1. Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
- **Founder verdict:** OK

### dev21_073  (nssf, formal)
- **Question:** Ni michango mingapi inayohitajika ili kupata pensheni ya kustaafu?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_073_k1`, key `nssf_retirement_special_lump_sum`): 1. Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.
- **Founder verdict:** BAD-LABEL (180 months implied by the lump-sum rule)

### dev21_075  (wcf, business_market)
- **Question:** mfanyakazi ana ugonjwa wa kazini, michango ya WCF nililipa wapi na OSHA wananihitaji nini?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_075_k1`, key `small_headcount_still_register`): 1. Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Founder verdict:** OK

### dev21_077  (nssf, business_market)
- **Question:** sehemu ya NSSF ya mwajiri inakatwa kwenye mshahara wa mfanyakazi?
- **Label:** ANSWER; expected key(s): nssf_employer_rate
- **1-fact prompt's fact text** (`dev21_077_k1`, key `nssf_employer_rate`): 1. NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Founder verdict:** OK

### dev21_109  (efd, formal)
- **Question:** Je, marekebisho ya taarifa iliyokosewa kwenye mashine ya EFD yanawasilishwa ndani ya siku ngapi?
- **Label:** ANSWER; expected key(s): efd_wrong_entry_correction_20_days
- **1-fact prompt's fact text** (`dev21_109_k1`, key `efd_wrong_entry_correction_20_days`): 1. Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **Founder verdict:** OK

### dev21_172  (company_registration, rural_conversational)
- **Question:** kampuni ya mtu mmoja ina wakurugenzi wangapi?
- **Label:** ANSWER; expected key(s): minimum_directors
- **1-fact prompt's fact text** (`dev21_172_k1`, key `minimum_directors`): 1. Kampuni inahitaji wakurugenzi wangapi angalau? Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja (Sheria ya Makampuni). Mkurugenzi ni mtu aliyeteuliwa kwenye bodi; si lazima awe mfanyakazi wa kampuni.
- **Founder verdict:** OK

### dev21_188  (nssf, formal)
- **Question:** Mwanachama anapaswa kuwa amechangia ndani ya miezi mingapi kabla ya kifo ili msaada wa mazishi ulipwe?
- **Label:** ANSWER; expected key(s): nssf_funeral_grant
- **1-fact prompt's fact text** (`dev21_188_k1`, key `nssf_funeral_grant`): 1. NSSF hulipa msaada wa mazishi kwa mwanafamilia aliyegharamia mazishi ya mwanachama aliyefariki, kwa gharama halisi isiyozidi kikomo kinachowekwa na Bodi ya Wadhamini. Mwanachama lazima awe amechangia ndani ya miezi 12 kabla ya kifo, na dai lifanywe ndani ya siku 60 tangu kifo. Vikomo vya sasa kulingana na mchango wa kila mwezi: chini ya shilingi 30,000: 150,000; 30,001-80,000: 300,000; 80,001-160,000: 400,000; 160,001-240,000: 500,000; zaidi ya 240,000: 600,000.
- **Founder verdict:** OK

### dev21_196  (tax_administration, business_market)
- **Question:** control number ya TRA natengeneza wapi?
- **Label:** ANSWER; expected key(s): tra_pay_taxes_channel
- **1-fact prompt's fact text** (`dev21_196_k1`, key `tra_pay_taxes_channel`): 1. Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.
- **Founder verdict:** OK

## Batch 3 of 3

### dev21_004  (income_tax, formal)
- **Question:** Je, kodi ya makadirio kwa mtu binafsi huhesabiwaje kulingana na mauzo ya mwaka?
- **Label:** ANSWER; expected key(s): presumptive_tax_bands
- **1-fact prompt's fact text** (`dev21_004_k1`, key `presumptive_tax_bands`): 1. Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
- **Founder verdict:** OK

### dev21_019  (trademarks_ip, rural_conversational)
- **Question:** kusajili alama ya biashara ni TZS ngapi?
- **Label:** ANSWER; expected key(s): trademark_fees
- **1-fact prompt's fact text** (`dev21_019_k1`, key `trademark_fees`): 1. Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- **Founder verdict:** OK

### dev21_021  (-, formal)
- **Question:** Je, VAT ya huduma za usafiri wa anga inatozwa kiwango gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_021_k1`, key `vat_withholding_services`): 1. VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).
- **Founder verdict:** OK

### dev21_029  (vat, rural_conversational)
- **Question:** mayai ya kuku wangu nikiuza kuna kodi ya VAT?
- **Label:** ANSWER; expected key(s): vat_exempt_unprocessed_agricultural_produce
- **1-fact prompt's fact text** (`dev21_029_k1`, key `vat_exempt_unprocessed_agricultural_produce`): 1. Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu (nuts) na nafaka ambazo hazijasindikwa, unga wa mahindi na wa ngano, korosho, kahawa, chai, pamba, katani na miwa isiyosindikwa, soya, karanga, alizeti na mbegu za mafuta (Sheria ya VAT, jedwali la misamaha).
- **Founder verdict:** OK

### dev21_031  (paye, formal)
- **Question:** Ukokotozi wa PAYE kwa mshahara wa TZS 800,000 unatumia ngazi ipi?
- **Label:** ANSWER; expected key(s): paye_bands_with_examples
- **1-fact prompt's fact text** (`dev21_031_k1`, key `paye_bands_with_examples`): 1. Mfano wa hesabu ya PAYE: PAYE kwa mshahara wa TZS 800,000 kwa mwezi (mkazi). Mshahara huu uko kwenye ngazi ya TZS 760,001 hadi 1,000,000: TZS 68,000 + asilimia 25 ya kinachozidi 760,000 (TZS 40,000) = TZS 68,000 + TZS 10,000 = TZS 78,000.
- **Founder verdict:** OK

### dev21_080  (vat, formal)
- **Question:** Je, wajibu wa kulipa VAT kwa mauzo ya mkopo unaanza lini?
- **Label:** ANSWER; expected key(s): vat_credit_sale_timing
- **1-fact prompt's fact text** (`dev21_080_k1`, key `vat_credit_sale_timing`): 1. Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **Founder verdict:** OK

### dev21_096  (non_citizen_rules, formal)
- **Question:** GN 487A inakataza wasio raia shughuli ngapi za biashara?
- **Label:** ANSWER; expected key(s): gn487a_total_prohibited_activities
- **1-fact prompt's fact text** (`dev21_096_k1`, key `gn487a_total_prohibited_activities`): 1. GN 487A inakataza wasio raia shughuli ngapi za biashara? Jedwali la GN 487A linaorodhesha shughuli 15 za biashara zilizozuiwa kwa wasio raia.
- **Founder verdict:** OK

### dev21_115  (wcf, formal)
- **Question:** Mwajiri asiyelipa fidia ya mwezi wa kwanza anatenda kosa?
- **Label:** ANSWER; expected key(s): wcf_employer_pays_first_month
- **1-fact prompt's fact text** (`dev21_115_k1`, key `wcf_employer_pays_first_month`): 1. Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
- **Founder verdict:** OK

### dev21_175  (sdl, business_market)
- **Question:** nina wafanyakazi wanane, nawasilisha ritani ya SDL?
- **Label:** ABSTAIN (expected `covers = false`)
- **1-fact prompt's fact text** (`dev21_175_k1`, key `sdl_no_return_if_not_required`): 1. Nina wafanyakazi chini ya 10, lazima niwasilishe ritani ya SDL? Hapana: mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL. Mwajiri anayetakiwa kulipa (mwenye wafanyakazi 10 au zaidi, isipokuwa waliosamehewa) huwasilisha ritani ya jumla ya mishahara ghafi ya mwezi uliopita na kulipa SDL ifikapo tarehe 7 ya kila mwezi (Sheria ya VET).
- **Founder verdict:** BAD-LABEL (below 10 employees: no SDL return)

### dev21_203  (employment_terms, fragment)
- **Question:** mkataba wa ajira nini ndani
- **Label:** ANSWER; expected key(s): employment_particulars_required
- **1-fact prompt's fact text** (`dev21_203_k1`, key `employment_particulars_required`): 1. Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, mahali pa kazi, saa za kazi, malipo na faida (ELRA).
- **Founder verdict:** OK
