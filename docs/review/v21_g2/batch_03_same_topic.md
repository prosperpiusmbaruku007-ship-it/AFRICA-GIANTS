# v21 G2 batch 03 of 22: same topic (40 rows)

Reader: **advisor first, founder signs**. Abstain rows that show a fact of the SAME topic. Does the shown fact answer the question, wholly or partly? Per row: **ok** (it does not) or **BAD: reason**.

Read by the advisor; verdicts as in `advisor_verdicts_2026-12-30.md`. **Signed by the founder, 2026-12-30.**

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 240 rows (planned 300).

### 1. `v21_4956af724d50`

ABSTAIN_ADJACENT, rule H01, topic business_licence_levies, new

- **message:** halmashauri wanachukua asilimia ngapi ya sales zangu kama ushuru wa huduma
- shown fact 1: Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 2. `v21_02c6cefe030b`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** Mama anayeuza maandazi sokoni adaiwe ushuru wa soko?
- shown fact 1: Ushuru wa soko au genge ni kiasi gani? Hakuna kiwango kimoja cha kitaifa. Kiasi hupangwa chini ya Sheria ya Masoko na sheria ndogo za kila halmashauri (zaidi ya halmashauri 180, kila moja na yake), na hubadilika mara kwa mara. Uliza meneja wa soko au ofisi ya mapato ya halmashauri yako.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 3. `v21_210d5ae76b21`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** ninayo mining license ya dhahabu, na business license ya council nayo niwe nayo
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 4. `v21_2d03d3e29880`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** Mfugaji anayeuza ng'ombe wake mwenyewe mnadani anahitaji leseni ya biashara?
- shown fact 1: Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 5. `v21_42782d4f1afa`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** Mkulima anayeuza mazao yake mwenyewe gengeni anatozwa ushuru wa soko?
- shown fact 1: Ushuru wa soko au genge ni kiasi gani? Hakuna kiwango kimoja cha kitaifa. Kiasi hupangwa chini ya Sheria ya Masoko na sheria ndogo za kila halmashauri (zaidi ya halmashauri 180, kila moja na yake), na hubadilika mara kwa mara. Uliza meneja wa soko au ofisi ya mapato ya halmashauri yako.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 6. `v21_a229c8afaa7c`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** dogo ana miaka 17 anataka kufungua shop, council watampa license
- shown fact 1: Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa; adhabu huongezeka kwa asilimia 2 kwa kila kipindi cha siku 30, au sehemu yake, kinachofuata. Mamlaka ya leseni inaweza kupunguza au kuondoa adhabu hiyo ikiona ni haki.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 7. `v21_abc8703e8c09`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** nakaanga samaki jioni pale sokoni, market dues zangu ni sh ngapi kwa siku
- shown fact 1: Ushuru wa soko au genge ni kiasi gani? Hakuna kiwango kimoja cha kitaifa. Kiasi hupangwa chini ya Sheria ya Masoko na sheria ndogo za kila halmashauri (zaidi ya halmashauri 180, kila moja na yake), na hubadilika mara kwa mara. Uliza meneja wa soko au ofisi ya mapato ya halmashauri yako.
- **reply:** (abstains: covers false, no reply text)

VERDICT: BAD: the shown fact IS the answer to "how much are market dues" (no national rate; set per council; ask the market manager). Abstaining teaches the model to ignore a fact that answers. Make it an ANSWER from that fact, or show a non-answering fact.

### 8. `v21_ba581aa1002f`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** nafuga kuku na kuuza mayai yangu mwenyewe, business license ya council ni lazima
- shown fact 1: Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 9. `v21_e0f23e8f4104`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** license ya biashara ya bar yenye kibali cha pombe ni sh ngapi council
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 10. `v21_0a7222aeea89`

ABSTAIN_H08, rule H08, topic business_licence_levies, new

- **message:** Leseni yangu ya biashara imeungua moto; nakala mpya naiombaje?
- shown fact 1: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 11. `v21_24cc59cd4e8f`

ABSTAIN_H08, rule H08, topic business_licence_levies, new

- **message:** nabadilisha aina ya bidhaa za duka, council wanataka license mpya au ile ile inatosha
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 12. `v21_c0cd5b0eb501`

ABSTAIN_H08, rule H08, topic business_licence_levies, new

- **message:** Halmashauri huchukua siku ngapi kutoa leseni ya biashara baada ya maombi?
- shown fact 1: Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 13. `v21_c7126f95b71f`

ABSTAIN_H08, rule H08, topic business_licence_levies, new

- **message:** leseni ya duka la vipodozi Ilala ni laki ngapi kwa mwaka
- shown fact 1: Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 14. `v21_fb7122c408ef`

ABSTAIN_H08, rule H08, topic business_licence_levies, new

- **message:** meza ya sokoni Mabibo wanatoza ushuru wa siku elfu ngapi
- shown fact 1: Nani hatozwi ushuru wa soko? Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga. Ukiwa katika makundi haya na unadaiwa, omba maelezo kwa maandishi.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 15. `v21_0fb845eba415`

ABSTAIN_ADJACENT, rule H01, topic company_registration, new

- **message:** jina nililohifadhi BRELA linadumu siku ngapi
- shown fact 1: Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 16. `v21_f08245f61092`

ABSTAIN_ADJACENT, rule H01, topic company_registration, new

- **message:** ku-register company ya mtaji wa milioni 30 ada ni ngapi
- shown fact 1: Ada ya kubadilisha jina la kampuni ni kiasi gani? Ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 17. `v21_1c96978da7b0`

ABSTAIN_GROUP, rule AN11, topic company_registration, new

- **message:** Raia wa Kongo asiye na NIDA anafunguaje akaunti ya BRELA mtandaoni?
- shown fact 1: Jina la kampuni nililohifadhi BRELA linakaa kwa muda gani? Msajili anaweza kuhifadhi jina kwa ombi la maandishi kwa siku 30, au muda mrefu zaidi usiozidi siku 60 akiruhusu kwa sababu maalum; wakati huo hakuna kampuni nyingine inayoruhusiwa kusajiliwa kwa jina hilo (Sheria ya Makampuni).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 18. `v21_58c848b79d8e`

ABSTAIN_GROUP, rule AN11, topic company_registration, new

- **message:** foreign company inataka ku-file balance sheet BRELA, fee ni sh ngapi
- shown fact 1: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 19. `v21_eb83b65c82d9`

ABSTAIN_GROUP, rule AN11, topic company_registration, new

- **message:** Kampuni ya kigeni inalipa ada gani kuwasilisha nyaraka zake BRELA?
- shown fact 1: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 20. `v21_ebbcbfccbc07`

ABSTAIN_GROUP, rule AN11, topic company_registration, new

- **message:** branch ya kampuni ya Kenya hapa Dar imechelewa annual return, penalty ya mwezi ni sh ngapi
- shown fact 1: BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 21. `v21_f29cf3386edf`

ABSTAIN_GROUP, rule AN11, topic company_registration, new

- **message:** nafungua company peke yangu bila partner, mkurugenzi wa pili ni lazima
- shown fact 1: Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NIDA (au pasi ya kusafiria kwa raia wa kigeni) pamoja na namba ya mlipakodi (TIN). Viambatisho ni katiba ya kampuni, fomu ya uadilifu na fomu ya majumuisho (consolidated form).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 22. `v21_f6159c186599`

ABSTAIN_GROUP, rule AN11, topic company_registration, new

- **message:** Tawi la kampuni ya Uganda lisipopeleka ritani kwa miezi mitatu linatozwa faini gani?
- shown fact 1: BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 23. `v21_0bbf0421456a`

ABSTAIN_H08, rule H08, topic company_registration, new

- **message:** katibu wa kampuni amejiuzulu, namba ya fomu ya kumbadilisha BRELA ni ipi?
- shown fact 1: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 24. `v21_3124f781ad4b`

ABSTAIN_H08, rule H08, topic company_registration, new

- **message:** password ya account ya BRELA nimesahau na email haifunguki
- shown fact 1: Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia namba ya pasipoti, pamoja na barua pepe, namba ya simu na nywila; kisha unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 25. `v21_43885ef5d277`

ABSTAIN_H08, rule H08, topic company_registration, new

- **message:** BRELA wanachukua siku ngapi kutoa cheti cha company baada ya payment
- shown fact 1: Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NIDA (au pasi ya kusafiria kwa raia wa kigeni) pamoja na namba ya mlipakodi (TIN). Viambatisho ni katiba ya kampuni, fomu ya uadilifu na fomu ya majumuisho (consolidated form).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 26. `v21_8287c1432744`

ABSTAIN_H08, rule H08, topic company_registration, new

- **message:** kufunga kampuni kwa hiari BRELA wanachaji laki ngapi
- shown fact 1: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 27. `v21_b99679f746cd`

ABSTAIN_H08, rule H08, topic company_registration, new

- **message:** kubadilisha director BRELA natoa sh ngapi
- shown fact 1: Ada ya kubadilisha jina la kampuni ni kiasi gani? Ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 28. `v21_be9293629ea7`

ABSTAIN_H08, rule H08, topic company_registration, new

- **message:** Kuongeza mwanahisa mpya kwenye kampuni kunalipiwa ada gani?
- shown fact 1: Kampuni binafsi inahitaji wanahisa wangapi angalau? Wanahisa wasiopungua 2, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo inaanzishwa na mwanahisa 1 (Sheria ya Makampuni). Mwanahisa ni mtu au mwanachama; si lazima awe mfanyakazi wa kampuni.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 29. `v21_36bb14a7123a`

ABSTAIN_ADJACENT, rule H01, topic efd, new

- **message:** Mashine ya EFD inaweza kuuzwa kwa mfanyabiashara mwingine?
- shown fact 1: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 30. `v21_4948f7843c93`

ABSTAIN_ADJACENT, rule H01, topic efd, new

- **message:** mteja hakupewa receipt ya fiscal, fine ya duka ni milioni ngapi
- shown fact 1: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 31. `v21_8c714f66e664`

ABSTAIN_ADJACENT, rule H01, topic efd, new

- **message:** mashine ya risiti imezima leo asubuhi, sales za leo naziandikaje
- shown fact 1: Nikiruhusiwa kutoa risiti ya mkono, ichukue taarifa gani? Risiti ya mkono na nakala yake zinaandikwa: tarehe ya malipo; jina kamili na anwani ya muuzaji; maelezo kamili ya bidhaa au huduma na ubora na thamani yake au kiasi kilichotozwa; jina kamili na anwani ya mnunuzi; TIN; na taarifa nyingine ambazo Kamishna Mkuu atazitangaza. Ni kwa waliotengwa na wajibu wa kutoa risiti ya mashine tu (Sheria ya Usimamizi wa Kodi).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 32. `v21_baaccccd4350`

ABSTAIN_ADJACENT, rule H01, topic efd, new

- **message:** Nimeingiza kiasi kisicho sahihi kwenye mashine ya fiscal; hatua za kusahihisha ni zipi?
- shown fact 1: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 33. `v21_f58f37fa3013`

ABSTAIN_ADJACENT, rule H01, topic efd, new

- **message:** nisipotoa receipt ya EFD fine yake ni sh ngapi
- shown fact 1: Naweza kumpa mtu mwingine mashine yangu ya EFD aitumie? Hapana. Mtumiaji hahamishi mashine ya fiscal kwa mtu mwingine kwa matumizi yoyote wala haruhusu mtu mwingine aitumie. Mashine iwekwe mahali panapofikika na panapoonekana kwa urahisi na wateja kwenye mahali pa kazi, na bango la TRA la kudai risiti libandikwe mahali panapoonekana (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 34. `v21_3af544cc16ef`

ABSTAIN_GROUP, rule AN11, topic efd, new

- **message:** VAT number ninayo ila sales ni milioni 4 kwa mwaka, machine ya EFD ninunue
- shown fact 1: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 35. `v21_f31b981ff7f4`

ABSTAIN_GROUP, rule AN11, topic efd, new

- **message:** famasi yangu ina sales za milioni 7 tu kwa mwaka, EFD ni lazima
- shown fact 1: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 36. `v21_0193985a6315`

ABSTAIN_H08, rule H08, topic efd, new

- **message:** EFD ikiisha roll ya karatasi naweza kuendelea kuuza bila receipt
- shown fact 1: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 37. `v21_2141c7fa1109`

ABSTAIN_H08, rule H08, topic efd, new

- **message:** mashine ndogo ya EFD ya duka inauzwa bei gani siku hizi bro
- shown fact 1: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. Mwongozo wa TRA.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 38. `v21_81c4a38a24ec`

ABSTAIN_H08, rule H08, topic efd, new

- **message:** supplier wa mashine ya EFD amefunga ofisi, warranty yangu ya receipt printer naidai wapi
- shown fact 1: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 39. `v21_85395f000902`

ABSTAIN_ADJACENT, rule H01, topic employment_terms, new

- **message:** saa za ziada zinalipwa mara ngapi ya salary ya kawaida
- shown fact 1: Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 40. `v21_bb8d7a405415`

ABSTAIN_ADJACENT, rule H01, topic employment_terms, new

- **message:** likizo ya baba ni siku ngapi jamani mke kajifungua jana
- shown fact 1: Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake. Mwajiri apange ichukuliwe ndani ya miezi 6 baada ya mzunguko, au miezi 12 kwa ridhaa ya mfanyakazi na sababu ya kiutendaji (ELRA).
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok
