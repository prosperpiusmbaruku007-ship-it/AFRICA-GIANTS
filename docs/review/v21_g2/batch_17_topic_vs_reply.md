# v21 G2 batch 17 of 22: topic vs reply (36 rows)

Reader: **advisor**. NEW and re-rendered answer rows. The gate flagged none, so these are a random sample of the same population. Does the reply answer the question from the shown fact? Per row: **ok** or **BAD: reason**.

Read by the advisor; verdicts as in `advisor_verdicts_2026-12-30.md`.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 145 rows (planned 145).

### 1. `v21_6e1cfd9eb2a9`

ANSWER_3F, rule AN13, topic business_licence_levies, new

- **message:** Ada ya leseni ya halmashauri inapokelewa na ofisi ya eneo gani?
- shown fact 1: Wakala wa kodi ya zuio akichelewa kulipa kodi ya zuio, riba anayotozwa ni mzigo wake mwenyewe: hawezi kuidai kutoka kwa aliyelipwa.
- shown fact 2: Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.
- shown fact 3: Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti kinatolewa si baadaye ya tarehe ambayo VAT inakuwa inalipwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, kuanzia 1 Julai 2026 (Sheria ya Fedha 2026 Kifungu 95). Hizi ni tarehe mbili tofauti. Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.
- **reply:** Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.

VERDICT: ok

### 2. `v21_9b66913662a8`

ANSWER_3F, rule AN12, topic minimum_wage, re rendered

- **message:** ongezeko la mshahara wa chini sekta ni kias gan
- shown fact 1: Ongezeko la mshahara kwa kila sekta chini ya GN 605A ni kiasi gani? Ni kati ya TZS 20,000 (sekta yenye ongezeko dogo zaidi) na TZS 195,000 (sekta yenye ongezeko kubwa zaidi) kwa mwezi.
- shown fact 2: Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.
- shown fact 3: Uhamishaji wa pesa kwa simu (mobile money transfers) ni shughuli iliyozuiwa kwa wageni (wasio raia) chini ya GN 487A (shughuli ya 2).
- **reply:** Ongezeko la kila sekta chini ya GN 605A ni kati ya TZS 20,000 (sekta ya chini zaidi) na TZS 195,000 (sekta ya juu zaidi) kwa mwezi.

VERDICT: ok

### 3. `v21_668daec9d572`

ANSWER_2F, rule AN12, topic efd, re rendered

- **message:** Kila ninapouza nitoe risiti ya mashine hata kama ni kiasi kidogo?
- shown fact 1: Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Ritani ya makadirio (provisional) na ritani ya mwisho zinahesabiwa adhabu kila moja peke yake.
- shown fact 2: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **reply:** Anayetakiwa kutumia EFD anatoa risiti ya EFD kwa kila muamala, bila kujali kiasi; hakuna kiwango cha chini cha muamala.

VERDICT: ok

### 4. `v21_6deefe58f1d6`

ANSWER_2F, rule AN12, topic company_registration, new

- **message:** private company inaruhusu members hadi wangapi, tuko kikundi cha 40
- shown fact 1: Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi wake), na inakataza mwaliko wa umma kununua hisa au hati fungani. BRELA inaorodhesha aina tatu za kampuni: ya kigeni, binafsi na ya umma.
- shown fact 2: WCF inalipwa wapi, TRA au WCF? Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko kupitia portal.wcf.go.tz, si kwa TRA. WCF na SDL ni ushuru tofauti unaokusanywa na taasisi tofauti: WCF ni asilimia 0.5 ya mapato ya mfanyakazi (mshahara wa msingi na posho zisizobadilika), inalipwa Mfuko wa WCF na inagharamia fidia ya majeraha kazini; SDL ni asilimia 3.5 ya jumla ya mapato ghafi (waajiri wenye wafanyakazi 10 au zaidi), inalipwa TRA na inagharamia mafunzo ya ujuzi. Mfanyakazi hachangii WCF; ni kosa la jinai kwa mwajiri kukata mchango wa WCF kutoka kwa mfanyakazi.
- **reply:** Kampuni binafsi (private company) kwa katiba yake inapunguza idadi ya wanachama hadi 50, bila kuhesabu wafanyakazi wake.

VERDICT: ok

### 5. `v21_f829f12d31c3`

YES_NO, rule AN08, topic efd, new

- **message:** customer kanunua kiberiti na pipi tu, bado natoa receipt ya mashine
- shown fact 1: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **reply:** Ndiyo. Anayetakiwa kutumia EFD anatoa risiti ya mashine kwa kila muamala, bila kujali kiasi kidogo kiasi gani.

VERDICT: ok

### 6. `v21_cc13346f0651`

YES_NO, rule AN08, topic efd, new

- **message:** supplier wa EFD ndiye anayekuja kuisetup kwenye shop yangu
- shown fact 1: Biashara inapata wapi mashine ya EFD, na nitajuaje kama muuzaji ameidhinishwa na TRA? Nunua kwa muuzaji aliyeidhinishwa na TRA tu: orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) iko tra.go.tz/page/efd-vfd-suppliers. Msambazaji huyo anauza, anaweka na kusanidi EFD/VFD na kufundisha watumiaji. Ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.
- shown fact 2: Marekebisho ya Kanuni za Fidia kwa Wafanyakazi ni yapi? Ni Kanuni za Fidia kwa Wafanyakazi (Marekebisho) za mwaka 2021 (Workers Compensation (Amendment) Regulations, 2021), Tangazo la Serikali Na. 668, lililochapishwa 10 Septemba 2021.
- shown fact 3: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- **reply:** Ndiyo. Msambazaji aliyeidhinishwa anauza, anaweka na kusanidi EFD/VFD na kufundisha watumiaji.

VERDICT: ok

### 7. `v21_bc54ca1b14ae`

ANSWER_3F, rule AN13, topic business_licence_levies, new

- **message:** mamlaka ya dawa siku hizi ni TFDA au TMDA, nataka kuandika barua ya business
- shown fact 1: Jina la sasa la mamlaka ya dawa ni lipi? Ni TMDA (Tanzania Medicines and Medical Devices Authority); TFDA haipo tena.
- shown fact 2: Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa.
- shown fact 3: Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi. TRA ikichelewa, inakulipa riba kwa kiwango cha kisheria kuanzia tarehe ya uamuzi hadi siku ya kulipa.
- **reply:** Mamlaka ya dawa inaitwa TMDA (Tanzania Medicines and Medical Devices Authority); TFDA haipo tena.

VERDICT: ok

### 8. `v21_096171466605`

PARTIAL, rule AN16, topic osha, new

- **message:** ofisi ya watu 3 inasajiliwa OSHA, na nisiposajili fine ni sh ngapi
- shown fact 1: OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.
- shown fact 2: Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,000; zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ni TZS 175,000; zaidi ya TZS 5,000,000 hadi TZS 20,000,000 ni TZS 260,000; zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ni TZS 290,000; zaidi ya TZS 50,000,000 hadi TZS 100,000,000 ni TZS 400,000; zaidi ya TZS 100,000,000 hadi TZS 500,000,000 ni TZS 450,000; zaidi ya TZS 500,000,000 hadi TZS 1,000,000,000 ni TZS 500,000; zaidi ya TZS 1,000,000,000 hadi TZS 10,000,000,000 ni TZS 600,000; zaidi ya TZS 10,000,000,000 ni TZS 1,000,000. Kampuni isiyo na mtaji wa hisa ni TZS 500,000. Kubadili jina ni TZS 22,000.
- **reply:** Kila mwajiri lazima asajili mahali pa kazi na OSHA, bila kikomo cha idadi ya wafanyakazi. Sina taarifa kuhusu fine ya kutosajili OSHA.

VERDICT: ok

### 9. `v21_71f3645fe081`

ANSWER_1F, rule AN12, topic non_citizen_rules, re rendered

- **message:** udalali wageni GN 487A
- shown fact 1: Udalali au uwakala katika biashara na mali isiyohamishika ni shughuli iliyozuiwa kwa wageni (wasio raia) chini ya GN 487A (shughuli ya 11).
- **reply:** Udalali au uwakala katika biashara na mali isiyohamishika umekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: ok

### 10. `v21_ddd19bb9572b`

YES_NO, rule AN08, topic wcf, new

- **message:** ajali ya staff naipeleka WCF mwisho wa mwaka
- shown fact 1: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
- **reply:** Hapana. Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali.

VERDICT: ok

### 11. `v21_7e36cfd5003f`

ANSWER_3F, rule AN13, topic employment_terms, new

- **message:** Mkataba wa ajira unapaswa kuwa na maelezo gani ya msingi?
- shown fact 1: Kifungo kwa mgeni anayevunja GN 487A ni cha muda gani? Ni kisichozidi miezi 6, kama mbadala wa faini ya si chini ya TZS 10,000,000, pamoja na kufutwa visa na kibali cha ukazi.
- shown fact 2: Nimeacha biashara au mauzo yamepungua, nafutaje usajili wa VAT? Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishindwa kudumisha kizingiti cha usajili unaweza pia kuomba kufutiwa. Ukisajiliwa kwa miezi 12 au zaidi, Kamishna Mkuu akiridhika kwamba hutakiwi kusajiliwa, atakufutia kwa taarifa ya maandishi; ukisajiliwa kwa chini ya miezi 12, anaweza kukufutia akiona inafaa (Sheria ya VAT; Kanuni za VAT 2015).
- shown fact 3: Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, mahali pa kazi, saa za kazi, malipo na faida (ELRA).
- **reply:** Mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi: jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, mahali pa kazi, saa za kazi, malipo na faida.

VERDICT: ok

### 12. `v21_7942242bf4e4`

YES_NO, rule AN01, topic non_citizen_rules, re rendered

- **message:** Mke wangu ni Mtanzania, mimi ni Mhindi, naweza kufungua duka la kuuza bidhaa kwa jina langu?
- shown fact 1: Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- shown fact 2: Kuoa au kuolewa na raia wa Tanzania HAKUKUPI msamaha wa GN487A wala uraia. Mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.
- **reply:** Hapana. Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa.

VERDICT: ok

### 13. `v21_fadae131b74a`

ANSWER_1F, rule AN12, topic company_registration, reply renewed

- **message:** nitajazaje ritani ya mwaka ya kampuni, ni fomu gani?
- shown fact 1: Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni).
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni).

VERDICT: ok

### 14. `v21_a7185d9f993f`

ANSWER_1F, rule AN01, topic sdl, new

- **message:** Je, malipo ya SDL yanaruhusiwa kama makato ya kodi ya mapato ya kampuni?
- shown fact 1: SDL niliyolipa inapunguza kodi ya mapato ya biashara yangu? Ndiyo: SDL iliyotozwa na kulipwa inaondolewa kama gharama wakati wa kukokotoa mapato yanayotozwa kodi ya mapato (Sheria ya Elimu na Mafunzo ya Ufundi Stadi (VET), kwa kanuni za makato za Sheria ya Kodi ya Mapato).
- **reply:** Ndiyo. SDL iliyotozwa na kulipwa inaondolewa kama gharama wakati wa kukokotoa mapato yanayotozwa kodi ya mapato.

VERDICT: ok

### 15. `v21_9b2c8b4fe877`

TWIN, rule AN16, topic efd, new

- **message:** nimeingiza bei kubwa kwenye EFD kwa makosa, nina siku ngapi kurekebisha, na kutotoa receipt kabisa fine ni ngapi
- shown fact 1: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- shown fact 2: Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi alama 200 (TZS 4,000,000); au kifungo kisichozidi miaka 3, au vyote viwili (Sheria ya Usimamizi wa Kodi, kama ilivyorekebishwa na Sheria ya Fedha 2024).
- **reply:** Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe. Kutotoa risiti ya EFD: faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na TZS 2,000,000, lakini isizidi TZS 4,000,000; au kifungo kisichozidi miaka 3, au vyote viwili.

VERDICT: ok

### 16. `v21_5f8f6410a1a7`

ANSWER_1F, rule AN12, topic vat, re rendered

- **message:** matibabu vat sharti gan
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa, au chini ya usimamizi wake.

VERDICT: BAD: the reply adds "au chini ya usimamizi wake" (or under their supervision), which the shown fact does not say. That is ungrounded text. Make the reply state only what the fact says (and keep the fact's "uliza TRA" caveat if it is used).

### 17. `v21_cb0838b8162a`

ANSWER_1F, rule AN01, topic wcf, new

- **message:** Mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa WCF lini?
- shown fact 1: Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi.
- **reply:** Anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi.

VERDICT: ok

### 18. `v21_8715820a587c`

ANSWER_1F, rule AN12, topic paye, re rendered

- **message:** Mfanyakazi wangu wa ofisini analipwa laki nane, kodi anayokatwa ni ngapi mwisho wa mwezi?
- shown fact 1: Mfano wa hesabu ya PAYE: PAYE kwa mshahara wa TZS 800,000 kwa mwezi (mkazi). Mshahara huu uko kwenye ngazi ya TZS 760,001 hadi 1,000,000: TZS 68,000 + asilimia 25 ya kinachozidi 760,000 (TZS 40,000) = TZS 68,000 + TZS 10,000 = TZS 78,000.
- **reply:** PAYE kwa mshahara wa TZS 800,000 kwa mwezi ni TZS 78,000 (TZS 68,000 kwa mshahara hadi TZS 760,000, pamoja na asilimia 25 ya TZS 40,000 inayozidi).

VERDICT: ok

### 19. `v21_970e6eb4af5c`

YES_NO, rule AN08, topic vat, new

- **message:** wajibu wa VAT unaanza january ya mwaka unaofuata baada ya sales kufika milioni 200
- shown fact 1: Nitatakiwa kusajiliwa VAT kuanzia lini? Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000, au mauzo ya miezi 6 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 100,000,000 (Sheria ya VAT; GN 448Y ya 2023).
- **reply:** Hapana. Unatakiwa kusajiliwa VAT kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000.

VERDICT: ok

### 20. `v21_2af932a753e6`

YES_NO, rule AN12, topic business_licence_levies, reply renewed

- **message:** Nauza maandazi kila asubuhi mtaani, ushuru wa soko nitadaiwa?
- shown fact 1: Nani hatozwi ushuru wa soko? Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga. Ukiwa katika makundi haya na unadaiwa, omba maelezo kwa maandishi.
- **reply:** Hapana. Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga.

VERDICT: ok

### 21. `v21_8ec90202ff7a`

COMPUTE, rule AN01, topic vat, new

- **message:** VAT ya mtambo uliotengenezwa nchini ni TZS 8,600,000; imepungua kiasi gani kufikia kiwango cha chini cha ahirisho?
- shown fact 1: Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.
- shown fact 2: Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.
- shown fact 3: Kiwango cha chini cha VAT kwa kila kipande cha bidhaa za mtaji ili kustahili ahirisho ni kiasi gani? Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji zilizotengenezwa nchini (GN 448Y ya 2023, kanuni ya 5).
- **reply:** Kiwango cha chini ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji: TZS 10,000,000 − TZS 8,600,000 = TZS 1,400,000. Hivyo VAT ya mtambo imepungua TZS 1,400,000 kufikia kiwango cha chini cha ahirisho.

VERDICT: ok

### 22. `v21_18890dbe7a91`

TWIN, rule AN16, topic employment_terms, new

- **message:** Mwajiri analipia usafiri wa kunirudisha nilikoajiriwa, na anilipe nini kingine nikiondoka?
- shown fact 1: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.
- shown fact 2: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.
- shown fact 3: Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.
- **reply:** Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo. Ajira inapoisha, mwajiri anapaswa kukulipa mshahara wa kazi uliyofanya na malipo ya likizo ya mwaka ambayo hujachukua.

VERDICT: ok

### 23. `v21_da8c843a9145`

ANSWER_1F, rule AN12, topic non_citizen_rules, re rendered

- **message:** kibali Class A
- shown fact 1: Kibali cha ukazi Class A ni cha nani? Ni cha wawekezaji wa kigeni wanaojiajiri.
- **reply:** Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri.

VERDICT: ok

### 24. `v21_4e1ce7c5166c`

COMPUTE, rule AN01, topic vat, new

- **message:** invoice ya ulinzi ni laki 25 bila VAT, zuio la VAT la huduma ni hela gani hapo
- shown fact 1: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).
- shown fact 2: Shughuli ya 10 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uendeshaji wa makumbusho au maduka ya curio.
- **reply:** VAT ya zuio kwa huduma ni asilimia 6 ya thamani ya mauzo: 6% × TZS 2,500,000 = TZS 150,000. Kwa hiyo zuio la VAT hapo ni TZS 150,000.

VERDICT: ok

### 25. `v21_4a16cfc80a0c`

ANSWER_3F, rule AN13, topic non_citizen_rules, new

- **message:** Vibali vya ukazi vya Tanzania ni vya madaraja gani?
- shown fact 1: Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- shown fact 2: Je, kuna kibali cha ukazi Class D? Hakuna: Tanzania ina Class A (wawekezaji), Class B (wageni walioajiriwa) na Class C (watafiti na wajitolea) tu.
- shown fact 3: EFD imeharibika, hatua ni zipi na naweza kuendelea kuuza? Kama haiwezi kurekebishwa bila kuvunja muhuri, acha kuitumia mara moja na urekodi muda wa hitilafu. Toa taarifa kwa maandishi kwa msambazaji aliyeidhinishwa na kwa Kamishna Mkuu ndani ya saa 24; ukishatoa taarifa hiyo, unaweza kutumia risiti za mkono kwa muda. Mashine ikirudi au ikibadilishwa, ingiza taarifa zote za risiti hizo (Kanuni za Usimamizi wa Kodi 2016; GN 352J ya 2025).
- **reply:** Hakuna Class D: Tanzania ina Class A (wawekezaji), Class B (wageni walioajiriwa) na Class C (watafiti na wajitolea) tu.

VERDICT: ok

### 26. `v21_12558b8229fd`

MULTI_LIMB, rule AN15, topic income_tax, new

- **message:** tuna hasara mfululizo, AMT ni asilimia ngapi na hasara tunapunguza asilimia ngapi mwaka wa 5, company ni ya kawaida
- shown fact 1: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.
- shown fact 2: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).
- shown fact 3: Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilimia 0.5). Haitumiki kwa kampuni za kilimo, afya, elimu, wala kampuni za usindikaji chai hadi Juni 2027.
- **reply:** Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu. Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo.

VERDICT: ok

### 27. `v21_a12bdf5a91cf`

TOPIC_FLOOR_IP, rule AN01, topic trademarks_ip, new

- **message:** hearing ya pingamizi la trademark BRELA inachajiwa sh ngapi kwa company
- shown fact 1: Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi. TRA ikichelewa, inakulipa riba kwa kiwango cha kisheria kuanzia tarehe ya uamuzi hadi siku ya kulipa.
- shown fact 2: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- **reply:** Ada ya kusikiliza pingamizi la alama ya biashara ni TZS 70,000.

VERDICT: ok

### 28. `v21_9714031bba9b`

COMPUTE, rule AN01, topic income_tax, new

- **message:** Dawati la mapokezi na makochi ya TZS 6,400,000 yatabaki na salio gani mwaka wa kwanza ukimalizika?
- shown fact 1: Mali ya biashara huwekwa kwenye makundi na kushuka thamani kwa viwango vya kila mwaka: kundi la 1 (kompyuta, magari na mabasi madogo ya chini ya abiria 30, malori ya chini ya tani 7, mitambo ya ujenzi) asilimia 37.5; kundi la 2 (mabasi ya abiria 30 au zaidi, malori mazito, treni, meli, ndege, mitambo ya kilimo na viwandani) asilimia 25; kundi la 3 (samani na vifaa vya ofisi, mali nyingine isiyo kwenye kundi jingine) asilimia 12.5. Makundi 1 hadi 3 hutumia njia ya salio linalopungua.
- shown fact 2: Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi; posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira; faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo; na nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini.
- shown fact 3: Leseni ya biashara inagharimu kiasi gani? Ada imepangwa kitaifa chini ya Sheria ya Leseni za Biashara, lakini leseni hutolewa na kukusanywa na halmashauri, na halmashauri hairuhusiwi kutoza zaidi ya ada iliyopangwa. Ada hutegemea aina ya biashara na eneo (jiji au manispaa, wilaya au mji, au kijiji) na kama ni leseni kuu au ya tawi. Uliza halmashauri yako kwa ada ya aina yako.
- **reply:** Kundi la 3 la mali (samani na vifaa vya ofisi) hushuka thamani kwa asilimia 12.5 kwa njia ya salio linalopungua: 12.5% × TZS 6,400,000 = TZS 800,000, kisha TZS 6,400,000 − TZS 800,000 = TZS 5,600,000. Hivyo salio ni TZS 5,600,000.

VERDICT: ok

### 29. `v21_927c9e591bb6`

YES_NO, rule AN08, topic employment_terms, new

- **message:** Tuzo yenye dosari inaweza kutenguliwa na Mahakama ya Kazi?
- shown fact 1: Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa amri hiyo au kurejesha shauri. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita tangu alipopewa tuzo.
- shown fact 2: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).
- **reply:** Ndiyo. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita tangu alipopewa tuzo.

VERDICT: ok

### 30. `v21_14c577d1d36f`

YES_NO, rule AN08, topic business_licence_levies, new

- **message:** license ya council iliisha wiki moja iliyopita, mahakamani fine ya juu inapungua hadi elfu 10
- shown fact 1: Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.
- **reply:** Ndiyo. Mahakamani, ukithibitisha kuwa kosa la leseni lilitokea ndani ya siku 21 tangu leseni ilipoisha, faini ya juu ni TZS 10,000 kwa biashara ya halmashauri.

VERDICT: ok

### 31. `v21_559050da075b`

ANSWER_2F, rule AN12, topic sdl, new

- **message:** tuko staff wanne kwenye business, return ya SDL ya sifuri inahitajika
- shown fact 1: Nina wafanyakazi chini ya 10, lazima niwasilishe ritani ya SDL? Hapana: mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL. Mwajiri anayetakiwa kulipa (mwenye wafanyakazi 10 au zaidi, isipokuwa waliosamehewa) huwasilisha ritani ya jumla ya mishahara ghafi ya mwezi uliopita na kulipa SDL ifikapo tarehe 7 ya kila mwezi (Sheria ya VET).
- shown fact 2: Hataza ya Tanzania inadumu kwa muda gani? Muda wa msingi ni miaka 10 tangu tarehe ya kuwasilisha ombi (Sheria ya Hataza (Usajili)). Mmiliki au mwenye leseni anaweza kuomba nyongeza mbili tofauti za miaka 5 kila moja (ombi litolewe miezi 1 hadi 12 kabla ya kila kipindi kuisha, na ikiwa uvumbuzi unatumika Tanzania au sababu halali ya kutoutumia imethibitishwa), hadi kiwango cha juu cha miaka 20 ikiwa nyongeza zote mbili zimeombwa na kutolewa. Hataza isiyoombewa nyongeza huisha baada ya miaka 10.
- **reply:** Mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL.

VERDICT: ok

### 32. `v21_2e91d5057f61`

TOPIC_FLOOR_IP, rule AN01, topic trademarks_ip, new

- **message:** Alama ya biashara imesajiliwa na anwani ya kampuni imebadilika: tunalipia shilingi ngapi mabadiliko hayo?
- shown fact 1: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- shown fact 2: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote (ELRA).
- shown fact 3: Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **reply:** Ada ya kubadili anwani ya biashara ni TZS 20,000.

VERDICT: ok

### 33. `v21_83ef7cd74714`

MULTI_LIMB, rule AN15, topic sdl, new

- **message:** nina staff wengi, nitajie asilimia za SDL, NSSF jumla na WCF kwa payroll
- shown fact 1: SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.
- shown fact 2: NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- shown fact 3: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **reply:** SDL ni asilimia 3.5 ya mishahara ya wafanyakazi. NSSF jumla ni asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi.

VERDICT: ok

### 34. `v21_e96080076af6`

TOPIC_FLOOR_IP, rule AN01, topic trademarks_ip, new

- **message:** Ombi la alama ya huduma huanza kushughulikiwa wakati gani?
- shown fact 1: Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kisha alama ya biashara/huduma na aina ya huduma; jaza taarifa za alama; pakia viambatisho; lipa kwa simu au benki. Ombi linashughulikiwa baada ya malipo kupokelewa.
- shown fact 2: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
- **reply:** Ombi linashughulikiwa baada ya malipo kupokelewa.

VERDICT: ok

### 35. `v21_09e122210a6e`

PARTIAL, rule AN16, topic business_licence_levies, new

- **message:** license ya duka inatolewa na nani, naiweka wapi, na nikichelewa kuhuisha penalty ni ngapi
- shown fact 1: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- shown fact 2: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **reply:** Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako, na leseni za kundi A hutolewa na BRELA. Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara. Sina taarifa kuhusu adhabu ya kuchelewa leseni.

VERDICT: ok

### 36. `v21_0b169e618f6c`

ANSWER_1F, rule AN12, topic sdl, reply renewed

- **message:** SDL ni kwa waajiri gani
- shown fact 1: Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
- **reply:** Kizingiti cha SDL ni wafanyakazi 10 au zaidi.

VERDICT: ok
