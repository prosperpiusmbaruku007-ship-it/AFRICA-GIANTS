# Founder review: 30 NEW W6 rows (random, seeded)

New-row id-list sha256 `c4132557460e65c76d2afc51cb82a0e647227c25fac564c2978d196aad565a48` (the sha256 of the sorted list of the NEW row ids, newline-joined; it is NOT a dataset hash: the dataset sha256 of the build is in datasets/qwen17_v20/audit_report.json). Seed 3289589079 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q20_01651` (AN01, family AN, answer)
- **message:** Usuluhishi wa CMA unapaswa kukamilika ndani ya siku ngapi?
- facts shown: Ada ya kuomba hataza ni kiasi gani? Ni TZS 12,000 (jedwali la ada la BRELA). | Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- covers: True
- **reply:** Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.

VERDICT: &nbsp;

### 2. `q20_01822` (AN01, family AN, answer)
- **message:** fidia ya ajali kazini nadai baada ya kutoa taarifa siku ngapi?
- facts shown: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za
- covers: True
- **reply:** Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa au ajue ajali.

VERDICT: &nbsp;

### 3. `q20_01571` (AN01, family AN, answer)
- **message:** nauza kiwanja wazi, nalipa VAT?
- facts shown: Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengenez | VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya 
- covers: True
- **reply:** Nyumba ya thamani isiyozidi TZS 50,000,000 inayouzwa na msanidi wa mali imesamehewa VAT; vilevile uuzaji wa ardhi wazi, upangishaji wa nyumba ya kuishi, na uuzaji wa nyumba ya kuishi isipokuwa mauzo ya kwanza ya nyumba mpya iliyojengwa au uuzaji upya wa nyumba iliyokaliwa kwa chini ya miaka miwili.

VERDICT: &nbsp;

### 4. `q20_01703` (AN01, family AN, answer)
- **message:** Ni gharama zipi zinaruhusiwa kukatwa kwenye mapato ya biashara?
- facts shown: Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: True
- **reply:** Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.

VERDICT: &nbsp;

### 5. `q20_01480` (AN01, family AN, answer)
- **message:** SDL na PAYE zinalipwa siku gani ya mwezi?
- facts shown: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. | PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K
- covers: True
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 6. `q20_01297` (AN01, family AN, answer)
- **message:** nyumba ya mwajiri inatozwa kwa asilimia 15 ya mapato?
- facts shown: Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yo
- covers: True
- **reply:** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.

VERDICT: &nbsp;

### 7. `q20_01542` (AN01, family AN, answer)
- **message:** 3 + 15 ni nini kwenye VAT ya zuio?
- facts shown: VAT ya zuio inakokotolewa kwenye thamani ya mauzo isiyojumuisha VAT: kwa bidhaa ni asilimia 3 (muuzaji hupokea asilimia 15), kwa huduma ni asilimia 6 (muuzaji h | Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia 
- covers: True
- **reply:** VAT ya zuio inakokotolewa kwenye thamani ya mauzo isiyojumuisha VAT: kwa bidhaa ni asilimia 3 (muuzaji hupokea asilimia 15), kwa huduma ni asilimia 6 (muuzaji hupokea asilimia 12). Mfano wa bidhaa za TZS 5,000,000: zuio ni TZS 150,000.

VERDICT: &nbsp;

### 8. `q20_01469` (AN01, family AN, answer)
- **message:** nimechelewa kulipa PAYE, faini ni 100k au 300k?
- facts shown: Mtegemezi wa mfanyakazi aliyekufa kazini ni mtu aliyemtegemea kikamilifu au kwa sehemu wakati wa kifo chake: mke au mume aliyeoana naye kisheria, au mtu aliyeis | Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5)
- covers: True
- **reply:** Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi.

VERDICT: &nbsp;

### 9. `q20_01641` (AN01, family AN, answer)
- **message:** Saa za kazi za kisheria kwa wiki na kwa siku ni ngapi?
- facts shown: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y
- covers: True
- **reply:** Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.

VERDICT: &nbsp;

### 10. `q20_00477` (H11, family H, answer)
- **message:** baada ya kulipa kodi risiti napata wapi?
- facts shown: Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa. | Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio ku | GN 487A na GN 605A ni nini, na zinatofautianaje? GN 487A (Tangazo la Serikali Na. 487A) ni Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Was
- covers: True
- **reply:** Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa.

VERDICT: &nbsp;

### 11. `q20_01081` (H12, family H, answer)
- **message:** Je, uamuzi wa kutosamehe riba ni uamuzi wa kodi unaoweza kupingwa?
- facts shown: Adhabu na faini nyingi za kodi hupimwa kwa "sarafu" (currency point); sarafu moja ni shilingi 20,000.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 12. `q20_00192` (H10, family H, answer)
- **message:** PAYE nayokata nalipa TRA tarehe ngapi?
- facts shown: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 kwa mwezi.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 13. `q20_00869` (H11, family H, answer)
- **message:** chuo cha ufundi cha watu wenye ulemavu kina VAT?
- facts shown: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekeche
- covers: True
- **reply:** Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari, vyuo vya ufundi na vya kijamii, vyuo vikuu, elimu ya watu wazima na ufundi stadi, taasisi za watu wenye ulemavu na mafunzo ya wanamichezo.

VERDICT: &nbsp;

### 14. `q20_01013` (H12, family H, answer)
- **message:** kiwango cha 25% cha DSE kinaisha baada ya miaka mitatu?
- facts shown: Naweza kudai VAT ya pembejeo kwa gari la kampuni? Hapana kwa gari la abiria, vipuri au matengenezo yake, isipokuwa biashara yako ni kuuza, kukodisha au kusafiri
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 15. `q20_00483` (H11, family H, answer)
- **message:** Kiwango cha kisheria cha riba ya kodi kinatokana na nini?
- facts shown: Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 16. `q20_00180` (H10, family H, answer)
- **message:** WCF mwajiri analipa asilimia ngapi ya mishahara?
- facts shown: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara.
- covers: True
- **reply:** Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara.

VERDICT: &nbsp;

### 17. `q20_00444` (H11, family H, answer)
- **message:** nimesahau nywila ya Taxpayer Portal ya TRA, naweka upya vipi?
- facts shown: Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n
- covers: True
- **reply:** Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako.

VERDICT: &nbsp;

### 18. `q20_00929` (H11, family H, answer)
- **message:** nimefikisha kizingiti jana, naomba usajili wa VAT lini?
- facts shown: Mauzo yangu ya mwaka yamefikia kizingiti cha VAT; nina muda gani kuomba usajili? Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe u
- covers: True
- **reply:** Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe uliyotakiwa kusajiliwa.

VERDICT: &nbsp;

### 19. `q20_00967` (H11, family H, answer)
- **message:** kanuni ya 14 ya VAT ilirekebishwa lini?
- facts shown: Kizingiti cha kusajili VAT ni TZS 200M kwa miezi 12 au TZS 100M kwa kipindi chochote cha miezi 6, tangu 1 Julai 2023 (GN 448Y ya 2023). | Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege | SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya
- covers: True
- **reply:** Kizingiti cha kusajili VAT ni TZS 200M kwa miezi 12 au TZS 100M kwa kipindi chochote cha miezi 6, tangu 1 Julai 2023 (GN 448Y ya 2023).

VERDICT: &nbsp;

### 20. `q20_00526` (H11, family H, answer)
- **message:** Baada ya miaka miwili ya matibabu, mfanyakazi anahesabiwaje?
- facts shown: Mtegemezi wa mfanyakazi aliyekufa kazini ni mtu aliyemtegemea kikamilifu au kwa sehemu wakati wa kifo chake: mke au mume aliyeoana naye kisheria, au mtu aliyeis | WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa. Baada ya miaka miwili, an
- covers: True
- **reply:** WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa. Baada ya miaka miwili, anaweza kuhesabiwa kuwa na ulemavu wa kudumu; matibabu zaidi yanaweza kulipwa ikiwa yatapunguza ulemavu. Unaweza kupata huduma kwa mtoa huduma yeyote aliyeidhinishwa na WCF, ukifuata utaratibu wa rufaa, na mwajiri anapaswa kukupatia usafiri wa kwenda hospitali bila kuchelewa.

VERDICT: &nbsp;

### 21. `q20_00645` (H11, family H, answer)
- **message:** mkupuo wa awali wa pensheni NSSF unakokotolewaje?
- facts shown: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya j | Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: True
- **reply:** Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya juu kati ya miaka 10 ya mwisho. Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12. Pensheni ya chini ni asilimia 40 ya kima cha chini cha mshahara cha kisheria cha kisekta kilicho chini kabisa, na ya juu ni asilimia 72.5 ya mapato ya mwaka yanayokatwa pensheni.

VERDICT: &nbsp;

### 22. `q20_00674` (H11, family H, answer)
- **message:** kampuni binafsi inaweza kuwa na wanachama wangapi?
- facts shown: Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi
- covers: True
- **reply:** Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi wake), na inakataza mwaliko wa umma kununua hisa au hati fungani.

VERDICT: &nbsp;

### 23. `q20_00829` (H11, family H, answer)
- **message:** Je, korosho ghafi zinatozwa VAT?
- facts shown: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu 
- covers: True
- **reply:** Hapana. Mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu na nafaka ambazo hazijasindikwa; unga wa mahindi na wa ngano; korosho, kahawa, chai, pamba, katani na miwa visivyosindikwa; na soya, karanga, alizeti na mbegu za mafuta vimesamehewa VAT.

VERDICT: &nbsp;

### 24. `q20_00633` (H11, family H, answer)
- **message:** wiki 12 za fao la uzazi NSSF zinalipwa kwa asilimia ngapi?
- facts shown: Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 25. `q20_00109` (H10, family H, answer)
- **message:** mediation ya CMA imeshindikana, nafile arbitration ndani ya siku ngapi?
- facts shown: Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitratio | Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa l
- covers: True
- **reply:** Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitration) ndani ya siku 30 tangu usuluhishi kushindwa, au kuupeleka Mahakama ya Kazi.

VERDICT: &nbsp;

### 26. `q20_00970` (H11, family H, answer)
- **message:** Ni sharti gani nitimize ili kupunguza kiasi kilichozuiwa kwenye ritani ya VAT?
- facts shown: Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali c | Nimeacha biashara au mauzo yamepungua, nafutaje usajili wa VAT? Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishi
- covers: True
- **reply:** Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali cha VAT ya zuio wakati unawasilisha ritani ya kipindi hicho. Cheti ambacho hakina taarifa zinazotakiwa hakitumiki kudai kiasi kilichozuiwa (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).

VERDICT: &nbsp;

### 27. `q20_01170` (SC07, family SC, answer)
- **message:** bidhaa nikiuza nje kutoka Pemba VAT ni kiasi gani?
- facts shown: Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 28. `q20_01887` (SF14, family SF, understand)
- **message:** nisaidieni kujua nafanya nini kuhsuu OSHA kwa karakana yangu
- **frame the model must write:** {"topic": "osha", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q20_02033` (SF15, family SF, understand)
- **message:** samahani, hudma hii ni ya hovyo na haina faida
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q20_02065` (SF16, family SF, understand)
- **message:** jamaa wamesema wataniburuza mahakamani nsiipolipa
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
