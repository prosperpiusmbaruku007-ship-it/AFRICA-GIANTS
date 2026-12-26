# Abstain-label audit sample (2026-12-26)

**Non-sealed only** (v19 / v20 train rows and the non-sealed DEV set). Fixed seed 20261226. **30 flagged rows + 10 unflagged controls, shuffled together, in 4 batches of 10; the sheet does not say which are controls.** Each row was labelled ABSTAIN (`covers = false`: the shown facts do not answer). Question for you: **does a shown fact answer the question?** Reply per row **OK-ABSTAIN** (no shown fact answers), **BAD-LABEL** (a shown fact answers) or **AMBIGUOUS**. The flag reasons are in the answer key at the end of the sheet, to be read AFTER the verdicts.

## Batch 1 of 4

### 1. `q20_00258`  (v20 train)
- **Question:** Kesi ya rufaa TRAB inachukua muda gani kuamuliwa?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa tangu tarehe ulipopokea taarifa ya uamuzi wa Kamishna Mkuu.
- **Founder verdict:** 

### 2. `dev21_023_k1`  (DEV (1-fact prompt))
- **Question:** Mwajiri anapaswa kuhifadhi maelezo ya ajira kwa muda gani baada ya mfanyakazi kuondoka?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Maelezo ya maandishi ya ajira: mkataba wenye yote hayo unatosha, hakuna hati nyingine. Mwajiri ayahifadhi miaka 5 baada ya mfanyakazi kuacha kazi. Hayahitajiki kwa anayefanya kazi chini ya siku 6 kwa mwezi. Mwajiri asipoweza kuonyesha mkataba, yeye ndiye anayethibitisha masharti ya ajira (ELRA).
- **Founder verdict:** 

### 3. `q17_04397`  (v20 train)
- **Question:** Mjitolea kutoka nje ya nchi anayefanya kazi ya hiari anapata kibali cha ukazi cha aina gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** gn487a prohibited activity 11: Prohibited activity 11: Brokerage or agency in businesses and real estate
- **Shown fact 2:** Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Founder verdict:** 

### 4. `q20_00493`  (v20 train)
- **Question:** kizingiti cha VAT ni mauzo mangapi kwa mwaka?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Founder verdict:** 

### 5. `q17_15454`  (v19 train)
- **Question:** Rekodi za benki za tawi la kampuni ya nje zitunzwe kwa miaka minagpi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **Shown fact 2:** Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- **Founder verdict:** 

### 6. `q19_03040`  (v19 train)
- **Question:** miezi sita ya ajira ulinzi
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Founder verdict:** 

### 7. `q17_15182`  (v20 train)
- **Question:** samahani, nikipoteza risiti za zamani, adhabu ni nini?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **Shown fact 2:** Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- **Founder verdict:** 

### 8. `q19_02739`  (v19 train)
- **Question:** Nataka kusajili nembo ya kiwanda changu kidogo, nafanyaje?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** patent term: A Tanzanian patent's BASE term is 10 years from the filing date (Patents (Registration) Act, Cap.217, s.39(1)). The owner/licensee may apply for up to TWO separate 5-year extensions (application required 1-12 months before each expiry, and only if the invention is being 'worked' in Tanzania or a legitimate reason for not working it is proven), reaching a MAXIMUM of 20 years only if both extensions are sought and granted. A patent that lapses at year 10 with no extension application simply expires -- 20 years is NOT an automatic term.
- **Shown fact 2:** trademark renewal period: UNCONFIRMED: the trademark registration/renewal term length in Tanzania (previously stated as 'saba years'/7 years) could not be sourced. BRELA's own fee schedule confirms a renewal fee (TZS 30,000) and Form TM/SM 9 'Renewal of Registration of a Mark' exist, but does not state the term length. tanzlii.org (the Trade and Service Marks Act/Regulations primary text) was unreachable. Do not assert a specific number of years until this is confirmed against primary text.
- **Founder verdict:** 

### 9. `q20_00303`  (v20 train)
- **Question:** pensheni ya ulemavu ya NSSF inalipwa kwa nani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.
- **Founder verdict:** 

### 10. `q20_00558`  (v20 train)
- **Question:** annual return ya company ni fee gani kwa BRELA?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- **Founder verdict:** 

## Batch 2 of 4

### 11. `q19_02934`  (v19 train)
- **Question:** nikichelewa kulipa VAT natozwa riba pamoja na adhabu ya kila mwezi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **Shown fact 2:** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **Founder verdict:** 

### 12. `q17_15181`  (v19 train)
- **Question:** Nikipoteza risiti za zamani, adhabu ni nini?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **Shown fact 2:** objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of the assessed tax. This payment is due CONCURRENTLY with lodging the objection -- i.e., within the same 30-day period allowed for filing the objection itself (Tax Administration Act, Cap.438 R.E.2023, s.62(7)-(9)) -- NOT on a separate 15-day clock.
- **Founder verdict:** 

### 13. `q17_15311`  (v20 train)
- **Question:** Kima cha chini cha mshhara cha mlinzi wa kampuni binafsi ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wengine wa nyumbani); cha juu ni TZS 765,900 (sekta ya nishati, kampuni za kimataifa). TZS 175,000 ni kiwango cha kilimo na cha sekta yoyote isiyotajwa kwenye Agizo, si cha chini kabisa.
- **Shown fact 2:** gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month
- **Founder verdict:** 

### 14. `q17_17724`  (v20 train)
- **Question:** ukikosa kutoa risiti ya efd tra inaweza kufanya nini
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **Shown fact 2:** OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- **Founder verdict:** 

### 15. `q17_15374`  (v19 train)
- **Question:** overtime ya mfanyakazi wa mgodini inalipwa mara ngapi
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- **Shown fact 2:** ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la Wananchi, Polisi, Magereza, Jeshi la Kujenga Taifa, Zimamoto na Uokoaji, na Idara ya Uhamiaji, lakini hata kwao marufuku ya ajira ya watoto, kazi ya kulazimishwa na ubaguzi kazini inatumika (ELRA).
- **Founder verdict:** 

### 16. `dev21_058_k1`  (DEV (1-fact prompt))
- **Question:** nimefukuzwa bila sababu na bila utaratibu, fidia ni miezi 12 hadi 20?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
- **Founder verdict:** 

### 17. `q17_15168`  (v19 train)
- **Question:** Likizo ya uzazi inalipwa kwa asilmia ngapi ya mshahara?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Shown fact 2:** Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kilichoongezwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8).
- **Founder verdict:** 

### 18. `dev21_157_k1`  (DEV (1-fact prompt))
- **Question:** fidia ya ulemavu wa muda inalipwa kwa miezi mingapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu. Malipo yanafanywa kila mwezi au kwa vipindi visivyozidi mwezi mmoja.
- **Founder verdict:** 

### 19. `q20_00985`  (v20 train)
- **Question:** Mwajiri anapaswa kujadili nini wakati wa kupunguza wafanyakazi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa njia ya kielektroniki.
- **Founder verdict:** 

### 20. `dev21_112_k1`  (DEV (1-fact prompt))
- **Question:** Je, SDL iliyolipwa inakatwa kama gharama kwenye kodi ya mapato?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** SDL niliyolipa inapunguza kodi ya mapato ya biashara yangu? Ndiyo: SDL iliyotozwa na kulipwa inaondolewa kama gharama wakati wa kukokotoa mapato yanayotozwa kodi ya mapato (Sheria ya Elimu na Mafunzo ya Ufundi Stadi (VET), kwa kanuni za makato za Sheria ya Kodi ya Mapato).
- **Founder verdict:** 

## Batch 3 of 4

### 21. `dev21_016_k1`  (DEV (1-fact prompt))
- **Question:** mfanyakazi wangu ana ugonjwa wa kazini, nitoe taarifa WCF lini na pia usalama kazini ufanyeje?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.
- **Founder verdict:** 

### 22. `q20_00264`  (v20 train)
- **Question:** Zawadi za wateja zinakatwa kama gharama ya biashara?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.
- **Founder verdict:** 

### 23. `q17_15454`  (v20 train)
- **Question:** Rekodi za benki za tawi la kampuni ya nje zitunzwe kwa miaka minagpi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **Shown fact 2:** Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- **Founder verdict:** 

### 24. `q19_00347`  (v19 train)
- **Question:** Nikipata ulemavu wa kudumu kazini Zanzibar nalipwa pensheni gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,000 kwa mwezi. Ulemavu wa zaidi ya asilimia 30 na chini ya 100 hulipwa pensheni hiyo kwa uwiano wa kiwango cha ulemavu. Ulemavu wa asilimia 30 au chini hulipwa mkupuo mmoja sawa na mara 84 ya pensheni ya kila mwezi, kwa uwiano wa kiwango cha ulemavu.
- **Founder verdict:** 

### 25. `dev21_084_k1`  (DEV (1-fact prompt))
- **Question:** Je, leseni ya biashara ya Zanzibar inatolewa na BRELA?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- **Founder verdict:** 

### 26. `q17_15080`  (v20 train)
- **Question:** NSSF ikicheelwa, faini ni nini?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Shown fact 2:** Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Hesabu: kila mfanyakazi analipa NSSF ya TZS 120,000 (asilimia 20 ya mshahara wake), kisha zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.
- **Founder verdict:** 

### 27. `q20_01066`  (v20 train)
- **Question:** nikichelewa kulipa NSSF Pemba adhabu ni asilimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Adhabu ya kuchelewa kulipa michango ya NSSF ni kiasi gani? Ni asilimia 5 ya michango isiyolipwa kwa kila mwezi.
- **Founder verdict:** 

### 28. `q17_17715`  (v19 train)
- **Question:** dada, ada ya mkurugenzi asiye mfanyakazi inazuiwa kodi kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kodi ya zuio kwa mshauri, wakili, mhasibu, mkaguzi, mhandisi au huduma nyingine za kitaalamu: mkazi 5%, asiye mkazi 15%. Haisemi kiwango cha mkandarasi wa kawaida: thibitisha na TRA (Sheria ya Kodi ya Mapato).
- **Shown fact 2:** wht deadline: Withholding tax must be remitted within 7 DAYS after end of the calendar month — NOT 7th of following month
- **Founder verdict:** 

### 29. `dev21_108_k1`  (DEV (1-fact prompt))
- **Question:** OSHA au WCF napeleka taarifa ya ugonjwa wa kazini na ndani ya siku ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.
- **Founder verdict:** 

### 30. `q17_17724`  (v19 train)
- **Question:** ukikosa kutoa risiti ya efd tra inaweza kufanya nini
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **Shown fact 2:** OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- **Founder verdict:** 

## Batch 4 of 4

### 31. `q17_17716`  (v20 train)
- **Question:** ada ya mkurugenzi asiye mfanyakazi inazuiwa kodi kiasi gani
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kodi ya zuio kwa mshauri, wakili, mhasibu, mkaguzi, mhandisi au huduma nyingine za kitaalamu: mkazi 5%, asiye mkazi 15%. Haisemi kiwango cha mkandarasi wa kawaida: thibitisha na TRA (Sheria ya Kodi ya Mapato).
- **Shown fact 2:** wht deadline: Withholding tax must be remitted within 7 DAYS after end of the calendar month — NOT 7th of following month
- **Founder verdict:** 

### 32. `q17_15070`  (v19 train)
- **Question:** habari, PAYE ikichelewa, adhabu ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- **Shown fact 2:** paye all bands sequence: PAYE bands (monthly): 0% up to TZS 270K | 8% TZS 270K-520K | 20% TZS 520K-760K | 25% TZS 760K-1M | 30% above TZS 1M
- **Founder verdict:** 

### 33. `q17_15461`  (v19 train)
- **Question:** ada ya ritani ya mwaka ya kampuni ya kilimo ni kiasi gani
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Shown fact 2:** Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (kampuni za ndani hulipa TZS 2,500 kwa mwezi).
- **Founder verdict:** 

### 34. `q19_00313`  (v19 train)
- **Question:** Nalipaje kodi ya biashara yangu ya Zanzibar kupitia TRA?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.
- **Founder verdict:** 

### 35. `q20_01084`  (v20 train)
- **Question:** Ada ya annual return ya kampuni ya Unguja ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Founder verdict:** 

### 36. `dev21_010_k1`  (DEV (1-fact prompt))
- **Question:** Mahakama ya Kazi ikiona nimefukuzwa isivyo halali, fidia ni ya miezi mingapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.
- **Founder verdict:** 

### 37. `dev21_030_k1`  (DEV (1-fact prompt))
- **Question:** Je, ninaweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila kuwa na cheti?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali cha VAT ya zuio wakati unawasilisha ritani ya kipindi hicho. Cheti ambacho hakina taarifa zinazotakiwa hakitumiki kudai kiasi kilichozuiwa (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
- **Founder verdict:** 

### 38. `q17_15080`  (v19 train)
- **Question:** NSSF ikicheelwa, faini ni nini?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Shown fact 2:** Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Hesabu: kila mfanyakazi analipa NSSF ya TZS 120,000 (asilimia 20 ya mshahara wake), kisha zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.
- **Founder verdict:** 

### 39. `q20_01007`  (v20 train)
- **Question:** Workers Compensation Regulations 2016 ni GN namba ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Michango ya NSSF inakoma ukifika miaka 60? Sheria haisemi hivyo wala kinyume; 60 ni umri wa pensheni (michango 180). Mwajiri hajaondolewa wajibu kwa anayestahili manufaa. Thibitisha na NSSF.
- **Founder verdict:** 

### 40. `q20_00226`  (v20 train)
- **Question:** nimeuza hisa zangu, kampuni inamjulisha Msajili lini?
- **Label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Cheti cha usajili wa kampuni kinatolewa baada ya siku ngapi? Cheti cha usajili wa kampuni hutolewa kupitia mfumo wa BOS (zamani ORS) ndani ya siku tatu endapo taarifa ulizoingiza ni sahihi; ikihitajika taarifa za ziada, mwombaji hujulishwa ndani ya siku tatu ili azirekebishe au kuziongeza.
- **Founder verdict:** 

## Answer key (read after the verdicts)

| # | id | controls / flagged | reasons | lead word-J | lead char3-J | zanzibar cue | hit keys |
|---|---|---|---|---|---|---|---|
| 1 | q20_00258 | flagged | iii | 0.0 | 0.0 | False | trab_appeal_two_steps |
| 2 | dev21_023_k1 | flagged | iii | 0.0 | 0.0 | False | employment_particulars_keeping |
| 3 | q17_04397 | CONTROL (unflagged) | - | 0.053 | 0.053 | False | - |
| 4 | q20_00493 | flagged | i | 0.6 | 0.458 | False | - |
| 5 | q17_15454 | flagged | iii | 0.267 | 0.265 | False | record_keeping_period |
| 6 | q19_03040 | CONTROL (unflagged) | - | 0.0 | 0.0 | False | - |
| 7 | q17_15182 | flagged | iii | 0.071 | 0.063 | False | record_keeping_period |
| 8 | q19_02739 | CONTROL (unflagged) | - | 0.0 | 0.0 | False | - |
| 9 | q20_00303 | CONTROL (unflagged) | - | 0.0 | 0.0 | False | - |
| 10 | q20_00558 | CONTROL (unflagged) | - | 0.176 | 0.107 | False | - |
| 11 | q19_02934 | CONTROL (unflagged) | - | 0.062 | 0.081 | False | - |
| 12 | q17_15181 | flagged | iii | 0.077 | 0.067 | False | record_keeping_period |
| 13 | q17_15311 | flagged | iii | 0.375 | 0.411 | False | GN605A_rate_range |
| 14 | q17_17724 | flagged | iii | 0.0 | 0.0 | False | efd_threshold_tzs_11m |
| 15 | q17_15374 | flagged | iii | 0.154 | 0.211 | False | overtime_pay_rate |
| 16 | dev21_058_k1 | flagged | iii | 0.0 | 0.0 | False | unfair_termination_compensation |
| 17 | q17_15168 | flagged | iii | 0.4 | 0.31 | False | maternity_leave_days |
| 18 | dev21_157_k1 | flagged | iii | 0.0 | 0.0 | False | wcf_temporary_disablement_duration |
| 19 | q20_00985 | CONTROL (unflagged) | - | 0.0 | 0.0 | False | - |
| 20 | dev21_112_k1 | flagged | iii | 0.286 | 0.338 | False | sdl_deductible_for_income_tax |
| 21 | dev21_016_k1 | flagged | iii | 0.353 | 0.322 | False | wcf_disease_reporting_deadline |
| 22 | q20_00264 | flagged | iii | 0.0 | 0.0 | False | deduction_wholly_and_exclusively |
| 23 | q17_15454 | flagged | iii | 0.267 | 0.265 | False | record_keeping_period |
| 24 | q19_00347 | flagged | iii | 0.0 | 0.0 | True | wcf_permanent_disablement_pension |
| 25 | dev21_084_k1 | flagged | i | 0.545 | 0.516 | True | - |
| 26 | q17_15080 | flagged | iii | 0.0 | 0.0 | False | nssf_total_rate |
| 27 | q20_01066 | flagged | ii,iii | 0.308 | 0.36 | True | nssf_penalty, nssf_penalty |
| 28 | q17_17715 | flagged | iii | 0.0 | 0.0 | False | professional_service_fee_wht |
| 29 | dev21_108_k1 | flagged | iii | 0.375 | 0.362 | False | wcf_disease_reporting_deadline |
| 30 | q17_17724 | flagged | iii | 0.0 | 0.0 | False | efd_threshold_tzs_11m |
| 31 | q17_17716 | flagged | iii | 0.0 | 0.0 | False | professional_service_fee_wht |
| 32 | q17_15070 | CONTROL (unflagged) | - | 0.0 | 0.0 | False | - |
| 33 | q17_15461 | flagged | iii | 0.0 | 0.0 | False | annual_return_filing_fee |
| 34 | q19_00313 | flagged | iii | 0.0 | 0.0 | True | tra_pay_taxes_channel |
| 35 | q20_01084 | flagged | ii,iii | 0.0 | 0.0 | True | annual_return_filing_fee, annual_return_filing_fee |
| 36 | dev21_010_k1 | flagged | iii | 0.0 | 0.0 | False | unfair_termination_remedies_compensation |
| 37 | dev21_030_k1 | flagged | i,iii | 0.615 | 0.851 | False | vat_withholding_certificate_needed_to_subtract |
| 38 | q17_15080 | flagged | iii | 0.0 | 0.0 | False | nssf_total_rate |
| 39 | q20_01007 | CONTROL (unflagged) | - | 0.0 | 0.011 | False | - |
| 40 | q20_00226 | CONTROL (unflagged) | - | 0.062 | 0.154 | False | - |
