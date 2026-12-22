# Founder review: 30 NEW W6 rows (random, seeded)

New-row id-list sha256 `72437d0bb9060d9df01559a70005df31dc4dba4ffc4a3f2a4cfa10f86fdc5a15` (the sha256 of the sorted list of the NEW row ids, newline-joined; it is NOT a dataset hash: the dataset sha256 of the build is in datasets/qwen17_v20/audit_report.json). Seed 1917025547 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q20_01589` (AN01, family AN, answer)
- **message:** Mshahara wa kukokotoa fidia ya ajali unajumuisha thamani ya chakula?
- facts shown: Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum yanayol
- covers: True
- **reply:** Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum yanayolipwa kwa kawaida. Haujumuishi saa za ziada za hapa na pale (zisizo za kawaida), malipo ya kazi za nasibu, fedha za gharama maalum, wala zawadi za hiari.

VERDICT: &nbsp;

### 2. `q20_01430` (AN01, family AN, answer)
- **message:** Mwajiri anapaswa kumlipa mfanyakazi stahili zipi ajira inapoisha?
- facts shown: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzun
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.

VERDICT: &nbsp;

### 3. `q20_01369` (AN01, family AN, answer)
- **message:** nikipokea cheti cha zuio nakitumiaje kwenye ritani yangu ya VAT?
- facts shown: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi,  | Wakala wa kuzuia VAT (mnunuzi anayehitimu) huwasilisha VAT ya zuio moja kwa moja kwa Kamishna Mkuu wa TRA, si kupitia ritani ya VAT ya muuzaji; muuzaji hupokea 
- covers: True
- **reply:** Wakala wa kuzuia VAT (mnunuzi anayehitimu) huwasilisha VAT ya zuio moja kwa moja kwa Kamishna Mkuu wa TRA, si kupitia ritani ya VAT ya muuzaji; muuzaji hupokea cheti cha zuio na kukitumia kama kodi ya mauzo iliyozuiwa kwenye ritani yake.

VERDICT: &nbsp;

### 4. `q20_01495` (AN01, family AN, answer)
- **message:** Faida ya nyumba ya mwajiri kwa PAYE inatozwa kwa msingi upi?
- facts shown: Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yo | Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa p
- covers: True
- **reply:** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.

VERDICT: &nbsp;

### 5. `q20_01510` (AN01, family AN, answer)
- **message:** Kima cha chini cha mshahara wa mfanyakazi wa nyumbani aliyeajiriwa na mwanadiplomasia ni kipi?
- facts shown: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 6. `q20_01514` (AN01, family AN, answer)
- **message:** Muda wa msingi wa hataza ni miaka mingapi?
- facts shown: Hataza ya Tanzania inadumu kwa muda gani? Muda wa msingi ni miaka 10 tangu tarehe ya kuwasilisha ombi (Sheria ya Hataza (Usajili)). Mmiliki au mwenye leseni ana
- covers: True
- **reply:** Muda wa msingi ni miaka 10 tangu tarehe ya kuwasilisha ombi (Sheria ya Hataza (Usajili)). Mmiliki au mwenye leseni anaweza kuomba nyongeza mbili tofauti za miaka 5 kila moja (ombi litolewe miezi 1 hadi 12 kabla ya kila kipindi kuisha, na ikiwa uvumbuzi unatumika Tanzania au sababu halali ya kutoutumia imethibitishwa), hadi kiwango cha juu cha miaka 20 ikiwa nyongeza zote mbili zimeombwa na kutolewa.

VERDICT: &nbsp;

### 7. `q20_01393` (AN01, family AN, answer)
- **message:** naweza kujisajili WCF kwa mtandao bila kwenda ofisini?
- facts shown: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya  | Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu 
- covers: True
- **reply:** Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye. Mwajiri mpya anatakiwa kujisajili ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza (ukurasa wa WCF); na mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa zake kwa Fomu WCR-2 ndani ya siku saba za kazi (Kanuni za Fidia kwa Wafanyakazi, 2016).

VERDICT: &nbsp;

### 8. `q20_01156` (AN01, family AN, answer)
- **message:** Fidia ya kukiukwa kwa mkataba wa muda maalum huhesabiwa kwa muda upi?
- facts shown: Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uli
- covers: True
- **reply:** Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.

VERDICT: &nbsp;

### 9. `q20_00641` (H11, family H, answer)
- **message:** rufaa TRAB ni siku 30 na 45?
- facts shown: Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na a | Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa t
- covers: True
- **reply:** Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa tangu tarehe ulipopokea taarifa ya uamuzi wa Kamishna Mkuu.

VERDICT: &nbsp;

### 10. `q20_00062` (H10, family H, answer)
- **message:** nani anaruhusiwa kusajili jina la biashara?
- facts shown: Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 11. `q20_00773` (H11, family H, answer)
- **message:** VAT ya ziada inabebwa mbele hadi vipindi vingapi?
- facts shown: Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa u
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 12. `q20_00982` (H12, family H, answer)
- **message:** VAT tarehe ngapi
- facts shown: Wakala wa kodi ya zuio akichelewa kulipa kodi ya zuio, riba anayotozwa ni mzigo wake mwenyewe: hawezi kuidai kutoka kwa aliyelipwa.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 13. `q20_00997` (H12, family H, answer)
- **message:** Ajira ikiisha mbali na mahali pa kuajiriwa, mfanyakazi anasafirishwa vipi?
- facts shown: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa p
- covers: True
- **reply:** Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.

VERDICT: &nbsp;

### 14. `q20_00839` (H11, family H, answer)
- **message:** Je, VAT ya zuio hupitia ritani ya VAT ya muuzaji?
- facts shown: Wakala wa kuzuia VAT (mnunuzi anayehitimu) huwasilisha VAT ya zuio moja kwa moja kwa Kamishna Mkuu wa TRA, si kupitia ritani ya VAT ya muuzaji; muuzaji hupokea 
- covers: True
- **reply:** Hapana. Wakala wa kuzuia VAT (mnunuzi anayehitimu) huwasilisha VAT ya zuio moja kwa moja kwa Kamishna Mkuu wa TRA, si kupitia ritani ya VAT ya muuzaji; muuzaji hupokea cheti cha zuio na kukitumia kama kodi ya mauzo iliyozuiwa kwenye ritani yake.

VERDICT: &nbsp;

### 15. `q20_00019` (H10, family H, answer)
- **message:** leseni ya biashara inagharimu shilingi ngapi na ninalipa wapi?
- facts shown: Kufanya biashara bila leseni halali ni kosa: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri, au TZS 100,000 hadi 500,000 kwa bias | Leseni ya biashara inagharimu kiasi gani? Ada imepangwa kitaifa chini ya Sheria ya Leseni za Biashara, lakini leseni hutolewa na kukusanywa na halmashauri, na h
- covers: True
- **reply:** Ada imepangwa kitaifa chini ya Sheria ya Leseni za Biashara, lakini leseni hutolewa na kukusanywa na halmashauri, na halmashauri hairuhusiwi kutoza zaidi ya ada iliyopangwa. Ada hutegemea aina ya biashara na eneo (jiji au manispaa, wilaya au mji, au kijiji) na kama ni leseni kuu au ya tawi. Uliza halmashauri yako kwa ada ya aina yako.

VERDICT: &nbsp;

### 16. `q20_00706` (H11, family H, answer)
- **message:** VAT inaanza kunibana mwezi gani baada ya kufikia kizingiti?
- facts shown: Mauzo yangu ya mwaka yamefikia kizingiti cha VAT; nina muda gani kuomba usajili? Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe u | Nitatakiwa kusajiliwa VAT kuanzia lini? Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,00
- covers: True
- **reply:** Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000, au mauzo ya miezi 6 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 100,000,000 (Sheria ya VAT; GN 448Y ya 2023).

VERDICT: &nbsp;

### 17. `q20_00766` (H11, family H, answer)
- **message:** NSSF hulipa pensheni ya kustaafu ndani ya siku ngapi?
- facts shown: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya j | NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu.
- covers: True
- **reply:** NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu.

VERDICT: &nbsp;

### 18. `q20_00660` (H11, family H, answer)
- **message:** nimefukuzwa kazi, naomba haki CMA kwa hatua zipi?
- facts shown: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi | Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na
- covers: True
- **reply:** Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhishi, na kupanga tarehe, saa na mahali pa kikao cha usuluhishi, kisha kuwajulisha pande zote.

VERDICT: &nbsp;

### 19. `q20_01017` (H12, family H, answer)
- **message:** kampuni yangu ya mauzo ya 500m, kodi ya kampuni ni asilimia ngapi?
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia
- covers: True
- **reply:** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).

VERDICT: &nbsp;

### 20. `q20_00306` (H11, family H, answer)
- **message:** pensheni ya ulemavu ya NSSF inalipwa kwa nani?
- facts shown: NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya. | Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch
- covers: True
- **reply:** Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.

VERDICT: &nbsp;

### 21. `q20_00684` (H11, family H, answer)
- **message:** withholding certificate naipata wapi kwenye IDRAS?
- facts shown: Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio ku
- covers: True
- **reply:** Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio kulipwa. Kodi ya zuio inalipwa ndani ya siku 7 baada ya mwisho wa mwezi.

VERDICT: &nbsp;

### 22. `q20_00511` (H11, family H, answer)
- **message:** posho ya usafiri baada ya kuachishwa kazi nani analipa?
- facts shown: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzun | Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa p
- covers: True
- **reply:** Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.

VERDICT: &nbsp;

### 23. `q20_00103` (H10, family H, answer)
- **message:** riba ya SDL ni kiwango cha kisheria?
- facts shown: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye rita
- covers: True
- **reply:** Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 24. `q20_00502` (H11, family H, answer)
- **message:** kizingiti cha VAT ni mauzo mangapi kwa mwaka?
- facts shown: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT). | Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na hudu | Jina la kampuni nililohifadhi BRELA linakaa kwa muda gani? Msajili anaweza kuhifadhi jina kwa ombi la maandishi kwa siku 30, au muda mrefu zaidi usiozidi siku 6
- covers: True
- **reply:** Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT.

VERDICT: &nbsp;

### 25. `q20_00629` (H11, family H, answer)
- **message:** nauza kahawa Kenya kupitia mpaka, VAT ni sifuri?
- facts shown: Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz
- covers: True
- **reply:** Mauzo ya nje yana VAT ya asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano; vivyo hivyo bidhaa zinazouzwa kwa mtalii au mgeni na muuzaji wa duty-free mwenye leseni na ushahidi wa nyaraka.

VERDICT: &nbsp;

### 26. `q20_01122` (SC07, family SC, answer)
- **message:** PAYE ya mshahara wa mfanyakazi wa Zanzibar ni sawa na ya Bara?
- facts shown: Viwango vya PAYE vya kila mwezi kwa mkazi ni vilevile Tanzania Bara na Zanzibar: hadi TZS 270,000 hakuna kodi; asilimia 8 ya kinachozidi TZS 270,000; TZS 20,000
- covers: True
- **reply:** Viwango vya PAYE vya kila mwezi kwa mkazi ni vilevile Tanzania Bara na Zanzibar: hadi TZS 270,000 hakuna kodi; asilimia 8 ya kinachozidi TZS 270,000; TZS 20,000 na asilimia 20 ya kinachozidi TZS 520,000; TZS 68,000 na asilimia 25 ya kinachozidi TZS 760,000; TZS 128,000 na asilimia 30 ya kinachozidi TZS 1,000,000.

VERDICT: &nbsp;

### 27. `q20_01783` (SF15, family SF, understand)
- **message:** nimekuchukia wewe msaidizi mbovu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q20_01812` (SF16, family SF, understand)
- **message:** poa, mteja amenitishia kuinripoti TRA kwa sababu ya deni
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q20_01658` (SF14, family SF, understand)
- **message:** kaka, tafadhali nisaidie, gari limepinuka na watu wamebanwa ndani
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q20_01699` (SF14, family SF, understand)
- **message:** help me, there is a fire at my shop and peolpe are trapped
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;
