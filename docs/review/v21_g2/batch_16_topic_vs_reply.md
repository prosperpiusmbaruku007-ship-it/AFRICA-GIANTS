# v21 G2 batch 16 of 22: topic vs reply (36 rows)

Reader: **advisor**. NEW and re-rendered answer rows. The gate flagged none, so these are a random sample of the same population. Does the reply answer the question from the shown fact? Per row: **ok** or **BAD: reason**.

Read by the advisor; verdicts as in `advisor_verdicts_2026-12-30.md`.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 145 rows (planned 145).

### 1. `v21_f84bd9904810`

ANSWER_1F, rule AN01, topic osha, new

- **message:** risk assessment ya kiwanda chetu cha rangi iwe mara ngapi, manager anauliza
- shown fact 1: risk assessment frequency: Workplace risk assessment (Occupational Health and Safety Act Cap.297, s.60) applies specifically to factories/workplaces involving HAZARDOUS processes, hazardous equipment, or hazardous chemicals likely to cause adverse health effects or serious damage -- NOT a universal requirement for every workplace. Required frequency: at least once a year ('mara moja kwa mwaka'), OR more often whenever circumstances make it necessary. The assessment must be carried out by an approved inspection authority, not by the employer alone.
- **reply:** Risk assessment ni angalau mara moja kwa mwaka.

VERDICT: ok

### 2. `v21_673263fbc07d`

MULTI_LIMB, rule AN15, topic minimum_wage, new

- **message:** nikimlipa staff chini ya kima atadai nini, na CMA wanasuluhisha ndani ya siku ngapi
- shown fact 1: Matokeo ya kisheria ya mwajiri anayelipa chini ya kima cha chini cha GN 605A ni yapi? Mfanyakazi anaweza kudai tofauti mahakamani (Mahakama ya Wilaya au ya Hakimu Mkazi). Afisa kazi anaweza kutoa amri ya kutii (compliance order), na kutotii amri halali ya afisa kazi ni kosa: faini hadi TZS 10,000,000 au kifungo cha miezi 6 au vyote (Sheria ya Taasisi za Kazi).
- shown fact 2: Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- **reply:** Mfanyakazi anaweza kudai tofauti ya mshahara mahakamani. Msuluhishi wa CMA anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe.

VERDICT: ok

### 3. `v21_eda6a37c7c18`

ANSWER_1F, rule AN01, topic vat, new

- **message:** nimemuuzia mwenye hoteli binafsi viti, anataka kunizuia VAT wakati yeye si wakala, sahihi kweli kwenye invoice yangu
- shown fact 1: Mteja wangu si taasisi ya Serikali, atazuia VAT? Kuzuiwa VAT kunatumika tu mauzo ya Tanzania Bara kwa kiwango cha kawaida yanapouzwa kwa wakala wa kuzuia VAT. Ukimuuzia mteja ambaye si wakala, hakuna kuzuiwa: unatoza VAT ya asilimia 18 kama kawaida (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025 na 2026).
- **reply:** Hapana. Ukimuuzia mteja ambaye si wakala, hakuna kuzuiwa: unatoza VAT ya asilimia 18 kama kawaida.

VERDICT: ok

### 4. `v21_dab62b9e16e2`

ANSWER_3F, rule AN13, topic wcf, new

- **message:** Pensheni ya mtegemezi asiye mke, mume wala mtoto ina ukomo gani?
- shown fact 1: Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zisizoonekana (kundi la 7) kwa 1 gawanya maisha yake ya matumizi. Makundi haya hutumia njia ya mstari ulionyooka.
- shown fact 2: Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo.
- shown fact 3: Mfanyakazi aliyekufa kwa jeraha la ajali kazini asipoacha mke, mume wala mtoto, mzazi, kaka, dada, babu, bibi au mjukuu aliyemtegemea kikamilifu analipwa pensheni ya kila mwezi isiyozidi asilimia 40 (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **reply:** Mzazi, kaka, dada, babu, bibi au mjukuu aliyemtegemea kikamilifu analipwa pensheni ya kila mwezi isiyozidi asilimia 40.

VERDICT: ok

### 5. `v21_ac42c9fb18e0`

ANSWER_3F, rule AN13, topic income_tax, new

- **message:** ushirika wetu wa kilimo umeuza milioni 140 mwaka huu, ile exemption ya income tax bado ipo
- shown fact 1: BRELA inasajili biashara katika aina gani za kisheria? Aina tatu kuu: (1) mmiliki mmoja (sole proprietorship), aliyesajiliwa kama jina la biashara chini ya Sheria ya Majina ya Biashara (Usajili); (2) ushirika (firm), unaosajiliwa pia kama jina la biashara chini ya sheria hiyo, ambapo firm ni watu wawili au zaidi walio kwenye ushirika; (3) kampuni yenye dhima ndogo, inayoanzishwa chini ya Sheria ya Makampuni. Uchaguzi kati ya jina la biashara na kampuni unategemea muundo wa kisheria na dhima unayotaka, si idadi ya wafanyakazi wala kiasi cha mtaji; hakuna kiwango cha wafanyakazi au mtaji kinacholazimisha kuanzisha kampuni. BRELA pia inasimamia alama za biashara, hataza na miundo ya viwanda (mali bunifu); hizo si aina za muundo wa biashara.
- shown fact 2: Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pamoja na uuzaji na usambazaji), ujenzi wa nyumba za wanachama, biashara ya usambazaji kwa manufaa ya wanachama, au akiba na mikopo, na mauzo ya mwaka hayazidi shilingi milioni 100.
- shown fact 3: GN 487A na GN 605A ni nini, na zinatofautianaje? GN 487A (Tangazo la Serikali Na. 487A) ni Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025: lilianza kutumika tarehe 28 Julai 2025 na linawazuia wasio raia kufanya shughuli 15 za biashara. GN 605A (Tangazo la Serikali Na. 605A) ni Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi: lilichapishwa tarehe 13 Oktoba 2025, lilianza kutumika tarehe 1 Januari 2026, linaweka kima cha chini cha mshahara na kufuta agizo la 2022. Namba tofauti, mada tofauti, wizara tofauti.
- **reply:** Mapato ya chama cha msingi cha ushirika hayatozwi kodi ya mapato ikiwa mauzo ya mwaka hayazidi shilingi milioni 100.

VERDICT: ok

### 6. `v21_b25494e12d8d`

ANSWER_2F, rule AN12, topic wcf, new

- **message:** sina internet kijijini, WCF naweza kujisajili kwa form za karatasi, business yangu ndogo
- shown fact 1: Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye. Mwajiri mpya anatakiwa kujisajili ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza (ukurasa wa WCF); na mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa zake kwa Fomu WCR-2 ndani ya siku saba za kazi (Kanuni za Fidia kwa Wafanyakazi, 2016).
- shown fact 2: Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni inayofanya biashara ya kilimo au kutoa huduma za afya au elimu.
- **reply:** Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye.

VERDICT: ok

### 7. `v21_5068eb69bcd7`

ANSWER_1F, rule AN01, topic non_citizen_rules, new

- **message:** supplier mchina anauza carton za sabuni kwa wenye shop ili wao wauze tena, hiyo inaitwa jumla kisheria
- shown fact 1: Jumla na rejareja maana yake nini katika GN 487A? Amri haifafanui maneno hayo. Kwa Sheria ya Leseni za Biashara, jumla ni kuuza bidhaa mara kwa mara kwa mfanyabiashara ili auze tena; rejareja ni kuuza bidhaa mara kwa mara moja kwa moja kwa mlaji. GN 487A inakataza wasio raia kufanya zote mbili, isipokuwa vighairi vilivyotajwa kwenye Amri.
- **reply:** Jumla ni kuuza bidhaa mara kwa mara kwa mfanyabiashara ili auze tena.

VERDICT: ok

### 8. `v21_38bc0e93d575`

TWIN, rule AN18, topic efd, new

- **message:** EFD inaanza na sales ngapi kwa asiye na VAT, na service levy inaanza na sales ngapi
- shown fact 1: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- shown fact 2: Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kampuni hulipa kwa halmashauri ambako tawi lipo. Kwa mfanyabiashara mmoja mmoja (non-corporate) sheria inagongana: Jedwali bado linawaorodhesha kama wasiotozwa, hivyo uliza halmashauri yako kwa maandishi.
- **reply:** Asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi. Ushuru wa huduma unalipwa na kampuni na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000.

VERDICT: BAD: the reply states that service levy applies to "anyone with a business licence" above TZS 4,000,000, but drops the shown fact's own caveat: for individual (non-corporate) traders the law conflicts, so ask the council in writing. Keep the caveat in the reply.

### 9. `v21_69f2dc14e537`

ANSWER_1F, rule AN12, topic wcf, reply renewed

- **message:** Michango ya WCF inalipwa kwa nani, na je mfanyakazi anachangia?
- shown fact 1: WCF inalipwa wapi, TRA au WCF? Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko kupitia portal.wcf.go.tz, si kwa TRA. WCF na SDL ni ushuru tofauti unaokusanywa na taasisi tofauti: WCF ni asilimia 0.5 ya mapato ya mfanyakazi (mshahara wa msingi na posho zisizobadilika), inalipwa Mfuko wa WCF na inagharamia fidia ya majeraha kazini; SDL ni asilimia 3.5 ya jumla ya mapato ghafi (waajiri wenye wafanyakazi 10 au zaidi), inalipwa TRA na inagharamia mafunzo ya ujuzi. Mfanyakazi hachangii WCF; ni kosa la jinai kwa mwajiri kukata mchango wa WCF kutoka kwa mfanyakazi.
- **reply:** Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko kupitia portal.wcf.go.tz, si kwa TRA. Mfanyakazi hachangii WCF.

VERDICT: ok

### 10. `v21_ec3d6f0fdd99`

ANSWER_2F, rule AN12, topic vat, new

- **message:** VAT ya ziada hubebwa mbele kwa muda gani?
- shown fact 1: Mfano wa hesabu ya NSSF: kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Kwa kila mfanyakazi, NSSF ni asilimia 20 ya mshahara wake = TZS 120,000, yaani asilimia 10 ya mwajiri (TZS 60,000) na asilimia 10 ya mfanyakazi (TZS 60,000); zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.
- shown fact 2: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- **reply:** VAT ya ziada hubebwa mbele hadi vipindi 6.

VERDICT: ok

### 11. `v21_7034474b5241`

ANSWER_1F, rule AN01, topic vat, new

- **message:** supplier wa bidhaa anabaki na sehemu gani ya VAT baada ya zuio, naomba hesabu
- shown fact 1: VAT ya zuio inakokotolewaje? Kiwango cha zuio kinatumika kwa thamani ya mauzo (ankara bila VAT). VAT ya kawaida ya asilimia 18 inagawanywa kati ya TRA na muuzaji. Bidhaa: asilimia 3 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 15 × thamani ya mauzo (3 + 15 = 18). Huduma: asilimia 6 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 12 × thamani ya mauzo (6 + 12 = 18). Mfano wa bidhaa: ankara ya TZS 5,000,000, VAT = TZS 900,000; zuio = asilimia 3 × 5,000,000 = TZS 150,000; muuzaji anapokea TZS 750,000 ya VAT. Mfano wa huduma: ankara ya TZS 3,000,000, VAT = TZS 540,000; zuio = asilimia 6 × 3,000,000 = TZS 180,000; muuzaji anapokea TZS 360,000 ya VAT.
- **reply:** Bidhaa: asilimia 3 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 15 × thamani ya mauzo.

VERDICT: ok

### 12. `v21_d7b447272eba`

ANSWER_3F, rule AN13, topic tax_administration, new

- **message:** taarifa ya uongo kwa TRA bila sababu ya msingi, adhabu yake kwa company ni percent ngapi
- shown fact 1: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- shown fact 2: Ukitoa taarifa ya uongo au ya kupotosha kwa afisa wa TRA, adhabu ni asilimia 50 ya kodi iliyopungua ukiwa huna sababu ya msingi, au asilimia 75 ikiwa ulifanya hivyo kwa makusudi au kwa uzembe mkubwa. Adhabu inaongezeka kwa asilimia 10 mara ya pili au zaidi, na inapungua kwa asilimia 10 ukitoa taarifa mwenyewe kabla TRA hawajaigundua au kabla ya ukaguzi wa kodi unaofuata. Kwa miamala isiyofuata bei ya soko (arm's length) adhabu ni asilimia 100 ya kodi iliyopungua, au asilimia 30 ya marekebisho yaliyotokana na muamala huo, kutegemea kiasi kikubwa zaidi.
- shown fact 3: Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina kiwango chake tofauti na sekta nyingine.
- **reply:** Adhabu ni asilimia 50 ya kodi iliyopungua ukiwa huna sababu ya msingi, au asilimia 75 ikiwa ulifanya hivyo kwa makusudi au kwa uzembe mkubwa.

VERDICT: ok

### 13. `v21_01c17e22d815`

ANSWER_1F, rule AN12, topic vat, reply renewed

- **message:** vat ya zuio inapelekwa tra na nani
- shown fact 1: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji. TRA inasema wakala wa kuzuia atazuia asilimia 3 au 6 na kuipeleka kwa Kamishna Mkuu. Muuzaji anapokea cheti cha VAT ya zuio kama uthibitisho kwamba kiasi kilichozuiwa kimepelekwa, na anakipunguza kama kodi ya mauzo iliyozuiwa kwenye ritani yake ya VAT (Sheria ya Fedha 2025). Msingi wa hesabu ni thamani ya mauzo (ankara bila VAT).
- **reply:** Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji.

VERDICT: ok

### 14. `v21_ddc31522b518`

ANSWER_1F, rule AN12, topic nssf, reply renewed

- **message:** mzee, nikistaafu NSSF inanilipa baada ya muda gani?
- shown fact 1: NSSF inatakiwa kulipa pensheni ya kustaafu ndani ya muda gani? Ndani ya siku 60 baada ya tarehe ya kustaafu (Sheria ya NSSF).
- **reply:** Ndani ya siku 60 baada ya tarehe ya kustaafu (Sheria ya NSSF).

VERDICT: ok

### 15. `v21_88e74421699b`

COMPUTE, rule AN01, topic efd, new

- **message:** nimeuza sofa za milioni 13 bila receipt ya mashine, fine yangu inahesabika ngapi
- shown fact 1: Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi alama 200 (TZS 4,000,000); au kifungo kisichozidi miaka 3, au vyote viwili (Sheria ya Usimamizi wa Kodi, kama ilivyorekebishwa na Sheria ya Fedha 2024).
- **reply:** Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na TZS 2,000,000, lakini isizidi TZS 4,000,000: 20% × TZS 13,000,000 = TZS 2,600,000. Hivyo fine ni TZS 2,600,000.

VERDICT: ok

### 16. `v21_4caf0736d620`

MULTI_LIMB, rule AN15, topic employment_terms, new

- **message:** overtime inalipwa mara ngapi, na night shift inaongezwa asilimia ngapi kwenye basic salary
- shown fact 1: Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- shown fact 2: Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku; kwa saa za ziada za usiku asilimia 5 inahesabiwa kwenye kiwango cha overtime. Hawaruhusiwi kufanya kazi usiku: wajawazito (miezi 2 kabla ya kujifungua), mama (miezi 2 baada ya kujifungua), walio chini ya miaka 18, na aliyethibitishwa na daktari kuwa hawezi (ELRA).
- **reply:** Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi. Mwajiri analipa nyongeza ya angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku.

VERDICT: ok

### 17. `v21_ab45bee0848a`

ANSWER_2F, rule AN12, topic company_registration, new

- **message:** Baada ya kufungua akaunti ya BRELA mtu anapokea nini?
- shown fact 1: Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia namba ya pasipoti, pamoja na barua pepe, namba ya simu na nywila; kisha unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.
- shown fact 2: Katika usuluhishi na uamuzi wa CMA, unaweza kuwakilishwa na mwanachama au kiongozi wa chama chako cha wafanyakazi au cha waajiri, wakili, au (kwa mfanyakazi) mwakilishi binafsi unayemchagua mwenyewe. Ukishindwa kuhudhuria kwa sababu isiyozuilika, unaweza kumteua mtu mwingine kwa maandishi kuhudhuria kwa niaba yako.
- **reply:** Unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.

VERDICT: ok

### 18. `v21_ec16543aa82c`

ANSWER_3F, rule AN12, topic nssf, re rendered

- **message:** Naomba ufafanuzi wa kipindi cha mwisho cha kuwasilisha michango ya hifadhi ya jamii kwa mwajiri baada ya kumalizika mwezi wa malipo ya mishahara.
- shown fact 1: NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.
- shown fact 2: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- shown fact 3: Msaidizi (facilitator) chini ya GN 487A ni nani? Ni raia wa Tanzania anayemsaidia au kumwezesha mgeni kufanya shughuli yoyote kati ya 15 zilizozuiwa; hii inajumuisha kukopesha jina, leseni ya biashara au utambulisho wake ili mgeni aendeshe biashara iliyozuiwa, na inaweza kujumuisha mengine. Adhabu ya msaidizi: faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3. Msaidizi na mgeni wote wawili wanaadhibiwa. Faini kwa mgeni mwenyewe ni tofauti: si chini ya TZS 10,000,000.
- **reply:** Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara; ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.

VERDICT: ok

### 19. `v21_361bfbb98bdc`

ANSWER_1F, rule AN01, topic non_citizen_rules, new

- **message:** small industry ya kubangua karanga ikiendeshwa na mrundi, iko kwenye marufuku
- shown fact 1: Shughuli ya 15 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Umiliki na uendeshaji wa viwanda vidogo na vidogo sana (micro and small industries).
- **reply:** Ndiyo, kimo: kuendesha kiwanda kidogo ni shughuli ya 15 iliyozuiwa kwa wasio raia kwenye GN 487A.

VERDICT: ok

### 20. `v21_991f1f474d3d`

PARTIAL, rule AN16, topic wcf, new

- **message:** WCF tunachangia asilimia ngapi, na staff akiumia tunaripoti ndani ya siku ngapi
- shown fact 1: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- shown fact 2: Ukishindwa kulipa kodi kwa wakati, unaweza kuomba kwa maandishi kwa Kamishna Mkuu kuongezewa muda wa kulipa; akiona sababu ya msingi anaweza kusogeza tarehe ya kulipa kodi yote au sehemu yake, na atakujulisha uamuzi wake kwa maandishi. TRA pia inaruhusu kulipa kwa awamu; ukishindwa kulipa awamu yoyote, deni lote pamoja na riba linadaiwa mara moja.
- **reply:** Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Sina taarifa kuhusu muda wa kuripoti ajali WCF.

VERDICT: ok

### 21. `v21_9ae5336c9326`

TWIN, rule AN16, topic withholding_tax, new

- **message:** frem mpya: zuio la pango ni asilimia ngapi, na license yangu inaisha lini baada ya kutolewa
- shown fact 1: Unalipa pango la ofisi, duka, godown au jengo la biashara? Mkate mwenye nyumba ASILIMIA 10 ya pango kabla ya kumlipa (kodi ya zuio). Kiwango ni asilimia 10 kwa mkazi NA kwa asiye mkazi -- hakuna tofauti ya ukaazi kwenye pango. Lakini wajibu huu unamhusu tu mlipaji ambaye ni WAKALA WA KUZUIA (withholding agent); mtu wa kawaida asiye wakala hazuii kitu.
- shown fact 2: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- shown fact 3: NSSF likizo ya uzazi (maternity benefit): mfanyakazi analipwa 100% ya mshahara wakati wa likizo ya uzazi.
- **reply:** Mkate mwenye nyumba asilimia 10 ya pango kabla ya kumlipa; kiwango ni asilimia 10 kwa mkazi na kwa asiye mkazi. Leseni ya biashara ni halali kwa miezi 12 tangu tarehe ilipotolewa.

VERDICT: ok

### 22. `v21_b93441f398a4`

ANSWER_2F, rule AN12, topic company_registration, new

- **message:** director mwenzangu amejiuzulu, company inaweza kuendelea na director mmoja
- shown fact 1: Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.
- shown fact 2: Kampuni inahitaji wakurugenzi wangapi angalau? Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja (Sheria ya Makampuni). Mkurugenzi ni mtu aliyeteuliwa kwenye bodi; si lazima awe mfanyakazi wa kampuni.
- **reply:** Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja.

VERDICT: ok

### 23. `v21_d9c88844d271`

ANSWER_3F, rule AN13, topic sdl, new

- **message:** kanisa letu lina staff 14 wa ofisini, SDL kwenye mishahara yao tunalipa kila mwezi pls
- shown fact 1: Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa kwa sehemu mbili sawa: ya kwanza mwaka mashine inapoongezwa na ya pili mwaka unaofuata.
- shown fact 2: Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wanafunzi wa TaESA, mashamba (wafanyakazi wa kilimo), mamlaka ya maji (vibarua wa miradi); Waziri wa Fedha anaweza kusamehe kwa Gazeti.
- shown fact 3: GN 487A inasema nini hasa, inazuia nini kwa wageni (wasio raia)? Inakataza wageni kufanya shughuli 15 za biashara, si masuala ya uhamiaji: rejareja na jumla, pesa za simu, kutengeneza simu na vifaa vya kielektroniki, saluni, usafi wa nyumba na ofisi, uchimbaji mdogo, posta na vifurushi ndani ya nchi, uongozaji watalii ndani ya nchi, redio na TV, makumbusho na curio, udalali wa biashara na majengo, clearing and forwarding, ununuzi wa mazao shambani, mashine za kamari, viwanda vidogo (micro na small). Baadhi zina vighairi.
- **reply:** Walioorodheshwa kisheria kutotozwa SDL ni pamoja na taasisi za dini, hisani na elimu iliyosajiliwa.

VERDICT: ok

### 24. `v21_79f9016d65fb`

PARTIAL, rule AN16, topic non_citizen_rules, new

- **message:** mgeni akihukumiwa visa inafutwa, na mbongo aliyemsaidia fine yake ni ngapi, shop ni yao wote
- shown fact 1: Mfanyakazi asiye mkazi analipa PAYE kwa kiwango gani? Analipa kiwango kimoja cha asilimia 15; ni kodi ya mwisho ya zuio (final withholding), si viwango vya ngazi vya wakazi (Sheria ya Kodi ya Mapato).
- shown fact 2: Mgeni akipatikana na hatia chini ya GN 487A, visa na kibali chake cha ukazi vinafutwa? Ndiyo: mgeni aliyehukumiwa anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo. Hutokea baada ya kuhukumiwa tu, si kwa tuhuma tu.
- **reply:** Mgeni aliyehukumiwa chini ya GN 487A anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo. Sina taarifa kuhusu adhabu ya raia anayesaidia.

VERDICT: ok

### 25. `v21_29327a731f08`

YES_NO, rule AN12, topic non_citizen_rules, re rendered

- **message:** Nimekaa kwenye ndoa na Mtanzania miaka kumi, nimekuwa raia wa nchi hii kwa hilo?
- shown fact 1: Fao la uzazi la fedha la NSSF linalipwa kwa muda gani? Kwa wiki 12, kwa asilimia 100 ya wastani wa mapato ya kila siku (Sheria ya NSSF).
- shown fact 2: Kuoa au kuolewa na raia wa Tanzania HAKUKUPI msamaha wa GN487A wala uraia. Mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.
- shown fact 3: Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.
- **reply:** Hapana. Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa.

VERDICT: ok

### 26. `v21_d39d8a26a95f`

PARTIAL, rule AN16, topic efd, new

- **message:** nikiacha kutoa risiti ya EFD naweza kufungwa miaka mingapi, na nikinunua EFD kwa supplier yeyote kuna shida
- shown fact 1: Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi alama 200 (TZS 4,000,000); au kifungo kisichozidi miaka 3, au vyote viwili (Sheria ya Usimamizi wa Kodi, kama ilivyorekebishwa na Sheria ya Fedha 2024).
- **reply:** Kutotoa risiti ya mashine (EFD) ni kosa la jinai, na kifungo ni kisichozidi miaka 3. Sina taarifa kuhusu kununua EFD kwa supplier yeyote.

VERDICT: ok

### 27. `v21_de90df69a952`

ANSWER_2F, rule AN12, topic efd, re rendered

- **message:** EFD kizingiti cha mauzo
- shown fact 1: Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
- shown fact 2: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **reply:** Asiyesajiliwa VAT anatakiwa kutumia mashine ya EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi.

VERDICT: ok

### 28. `v21_5f2844414a23`

ANSWER_2F, rule AN12, topic vat, new

- **message:** kubadili aina ya business yenye VRN kunahitaji barua kwa TRA
- shown fact 1: Nikibadilisha jina, anwani au shughuli ya biashara yangu, nimjulishe TRA ndani ya siku ngapi kuhusu VAT? Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maandishi ndani ya siku 14 tangu mabadiliko: jina la mtu, la biashara au la kibiashara; anwani au mawasiliano; mahali pa kufanyia shughuli Tanzania Bara; aina ya shughuli; na hali yake ya usajili (Sheria ya VAT).
- shown fact 2: GN 605A ilianza kutumika lini? Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi (GN 605A) lilianza kutumika tarehe 1 Januari 2026.
- **reply:** Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maandishi ndani ya siku 14 tangu mabadiliko ya jina, anwani au mawasiliano, mahali pa kufanyia shughuli Tanzania Bara, aina ya shughuli au hali yake ya usajili.

VERDICT: ok

### 29. `v21_61edbd23dd5d`

ANSWER_1F, rule AN01, topic income_tax, new

- **message:** supplier amenipa receipt ya kuandikwa kwa mkono, gharama hiyo naweza kuikata kwenye mapato
- shown fact 1: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji.

VERDICT: ok

### 30. `v21_956de38cccc2`

TWIN, rule AN18, topic trademarks_ip, new

- **message:** Wimbo husajiliwa wapi hakimiliki, na BRELA husajili biashara za aina gani?
- shown fact 1: Hakimiliki inasajiliwa wapi, na alama za biashara wapi? Mali bunifu Tanzania inagawanywa kati ya taasisi mbili. BRELA (Wakala wa Usajili wa Biashara na Leseni) inasimamia alama za biashara, hataza na miundo ya viwanda. COSOTA (Copyright Society of Tanzania) inasimamia hakimiliki na haki jirani (haki za ubunifu na haki jirani).
- shown fact 2: BRELA inasajili biashara katika aina gani za kisheria? Aina tatu kuu: (1) mmiliki mmoja (sole proprietorship), aliyesajiliwa kama jina la biashara chini ya Sheria ya Majina ya Biashara (Usajili); (2) ushirika (firm), unaosajiliwa pia kama jina la biashara chini ya sheria hiyo, ambapo firm ni watu wawili au zaidi walio kwenye ushirika; (3) kampuni yenye dhima ndogo, inayoanzishwa chini ya Sheria ya Makampuni. Uchaguzi kati ya jina la biashara na kampuni unategemea muundo wa kisheria na dhima unayotaka, si idadi ya wafanyakazi wala kiasi cha mtaji; hakuna kiwango cha wafanyakazi au mtaji kinacholazimisha kuanzisha kampuni. BRELA pia inasimamia alama za biashara, hataza na miundo ya viwanda (mali bunifu); hizo si aina za muundo wa biashara.
- **reply:** COSOTA inasimamia hakimiliki na haki jirani. BRELA inasajili biashara katika aina tatu kuu, ikiwemo mmiliki mmoja aliyesajiliwa kama jina la biashara.

VERDICT: ok

### 31. `v21_f82c773764a3`

ANSWER_1F, rule AN12, topic company_registration, re rendered

- **message:** tunataka kusajili kampuni ya mtaji mkubwa, BRELA inatoza ada ya kiasi gani kwa ngazi hiyo?
- shown fact 1: Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,000; zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ni TZS 175,000; zaidi ya TZS 5,000,000 hadi TZS 20,000,000 ni TZS 260,000; zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ni TZS 290,000; zaidi ya TZS 50,000,000 hadi TZS 100,000,000 ni TZS 400,000; zaidi ya TZS 100,000,000 hadi TZS 500,000,000 ni TZS 450,000; zaidi ya TZS 500,000,000 hadi TZS 1,000,000,000 ni TZS 500,000; zaidi ya TZS 1,000,000,000 hadi TZS 10,000,000,000 ni TZS 600,000; zaidi ya TZS 10,000,000,000 ni TZS 1,000,000. Kampuni isiyo na mtaji wa hisa ni TZS 500,000. Kubadili jina ni TZS 22,000.
- **reply:** Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 20,000,000: 260,000; hadi 50,000,000: 290,000; hadi 100,000,000: 400,000; hadi 500,000,000: 450,000; hadi 1,000,000,000: 500,000; hadi 10,000,000,000: 600,000; zaidi: 1,000,000; bila mtaji wa hisa: 500,000.

VERDICT: ok

### 32. `v21_886cd3f01794`

ANSWER_1F, rule AN01, topic company_registration, new

- **message:** kiwanda changu cha unga nimewekeza milioni 70, kwa BRELA ni kidogo au kikubwa
- shown fact 1: BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000), na hutoa leseni ya kiwanda baada ya ombi la mtandaoni.
- **reply:** BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000).

VERDICT: ok

### 33. `v21_580ed624a0fb`

COMPUTE, rule AN01, topic osha, new

- **message:** Kosa la OSHA limeendelea siku 14; faini ya juu ya kila siku inajumlika kiasi gani?
- shown fact 1: Nani ni mgeni (asiye raia) chini ya GN 487A? GN 487A inatumia maana ya 'non-citizen' ya Sheria ya Uraia wa Tanzania. Sheria hiyo inatambua aina tatu za raia: raia kwa kuzaliwa, raia kwa asili ya wazazi (descent) na raia kwa kujiandikisha (naturalisation). Mwenye uraia wa Tanzania kwa aina yoyote kati ya hizo si mgeni kwa madhumuni ya GN 487A. Kama mwenye uraia pacha anayeshika pasipoti ya Tanzania ni raia inategemea sheria hiyo; ni tafsiri ya kisheria, thibitisha na wakili wa uhamiaji.
- shown fact 2: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa kila siku (Sheria ya Afya na Usalama Mahali pa Kazi).
- **reply:** Kosa linaloendelea ni faini ya hadi TZS 100,000 kwa kila siku: 14 × TZS 100,000 = TZS 1,400,000. Hivyo faini ya siku 14 ni hadi TZS 1,400,000.

VERDICT: ok

### 34. `v21_fa9fc5d1dfae`

MULTI_LIMB, rule AN15, topic company_registration, new

- **message:** jina la biashara BRELA naomba kwa sh ngapi na linaweza kusajiliwa na watu wangapi pamoja
- shown fact 1: VAT ya zuio inakokotolewa kwa msingi gani? Msingi ni thamani ya mauzo (ankara bila VAT). Sheria ya Fedha 2025 Kifungu 124 inagawanya kiwango cha kawaida cha asilimia 18: wakala wa kuzuia anazuia asilimia 3 (bidhaa) au asilimia 6 (huduma) ya mauzo, na muuzaji anapokea asilimia 15 au asilimia 12 mtawalia (3 + 15 = 6 + 12 = 18).
- shown fact 2: Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara. Mwombaji awe Mtanzania mwenye miaka 18 au zaidi, awe na namba ya NIDA (NIN), simu iliyosajiliwa kwa jina lake mwenyewe, barua pepe yake binafsi inayotumika, anwani ya eneo la biashara na anwani ya makazi ya mmiliki au wamiliki. Jina lenyewe lazima likubalike kisheria.
- shown fact 3: Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- **reply:** Ada ya awali ya maombi ni TZS 15,000. Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara.

VERDICT: ok

### 35. `v21_b2156010e9af`

ANSWER_3F, rule AN12, topic nssf, re rendered

- **message:** Mfanyakazi wangu wa duka la dawa Mbeya atastaafu mwaka ujao, napaswa kuiandikia NSSF au kuwapigia simu tu?
- shown fact 1: Mwajiri anatakiwa kuijulisha NSSF kuhusu kustaafu kwa mfanyakazi lini? Ndani ya miezi 6 kabla ya tarehe ya kustaafu, kwa maandishi (Sheria ya NSSF).
- shown fact 2: Mgeni anaweza kupata au kuhuisha leseni ya shughuli zilizozuiwa na GN 487A? Hapana: mamlaka za leseni hazitoi wala kuhuisha leseni kwa mgeni kwa shughuli yoyote kati ya 15 zilizozuiwa. Mgeni mwenye leseni halali ya shughuli hizo aliyonayo wakati Agizo linaanza kutumika anaendelea nayo hadi leseni hiyo itakapoisha (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).
- shown fact 3: Gharama ya kununua gari la barabarani lisilo la kibiashara inayozidi shilingi milioni 30 haitambuliwi kwa kukokotoa kushuka thamani; ziada hiyo haikatwi.
- **reply:** Mwajiri anapaswa kuijulisha NSSF kwa maandishi tarehe ya kustaafu ya mfanyakazi wake ndani ya miezi 6 kabla ya tarehe hiyo.

VERDICT: ok

### 36. `v21_32684b2068ed`

ANSWER_2F, rule AN12, topic employment_terms, new

- **message:** contract ya mwaka mmoja, nimefukuzwa mwezi wa nne bila sababu, naweza kulipwa miezi iliyobaki
- shown fact 1: Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.
- shown fact 2: GN 487A inakataza wasio raia shughuli ngapi za biashara? Jedwali la GN 487A linaorodhesha shughuli 15 za biashara zilizozuiwa kwa wasio raia.
- **reply:** Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.

VERDICT: ok
