# PILOT arm B founder sample: 30 rows drawn after the final rebuild (v21 pilot; the rows are v19 / v20 train rows or re-renders of them)

Dataset sha256 `664e7c9a50d62d4e4baf5d4f251d359d4a3379e40389be25a61935dbab27c6c1` (train+valid). Seed 1716419738 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12011` (AB02, family AB, understand)
- **message:** ukiniuliza mara kumi nalipia?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_05527` (AN01, family AN, answer)
- **message:** Nilikuwa dereva wa kampuni Dar, nimeachishwa na nimepewa kiasi kikubwa mara moja, nahofia kitakatwa sana, hesabu yake ikoje?
- facts shown: Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v
- covers: True
- **reply:** Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi.

VERDICT: &nbsp;

### 3. `q19_01316` (AN12, family AN, answer)
- **message:** mwajiri akipuuza amri ya kunirudisha, fidia ni ya muda gani wa mshahara?
- facts shown: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nying | Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- covers: True
- **reply:** Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.

VERDICT: &nbsp;

### 4. `q19_02586` (AN12, family AN, answer)
- **message:** usajili wa kampuni kwa mtandao unaisha vipi?
- facts shown: Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, | Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NID
- covers: True
- **reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 5. `q17_04357` (AN01, family AN, answer)
- **message:** VAT withholding ni due TRA lini?
- facts shown: vat withholding remittance deadline: VAT withholding remitted to TRA within 10 days after the end of each tax period (WEF 1 July 2026, Finance Act 2026 s.95, re | Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Ju
- covers: True
- **reply:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.

VERDICT: &nbsp;

### 6. `q19_02828` (AN13, family AN, answer)
- **message:** nyaraka za kuomba leseni ya kiwanda zinaambatishwa wapi?
- facts shown: Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual- | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: True
- **reply:** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 7. `q18_11217` (AN12, family AN, answer)
- **message:** Naomba kujua kiasi cha adhabu ya pesa kwa mwananchi anayeshiriki kumsaidia mgeni kuendesha biashara iliyozuiwa.
- facts shown: Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano. | gn487a prohibited activity 7: Prohibited activity 7: Postal activities and parcel delivery within the country
- covers: True
- **reply:** Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.

VERDICT: &nbsp;

### 8. `q19_00602` (AN13, family AN, answer)
- **message:** michango ya NSSF inalipwa kupitia mfumo gani wa serikali?
- facts shown: Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa  | NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania  | Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio ku
- covers: True
- **reply:** Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa njia ya kielektroniki.

VERDICT: &nbsp;

### 9. `q19_03506` (AN12, family AN, answer)
- **message:** accountant anayeandaa ritani ya uongo anapata adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua. | gn487a prohibited activity 14: Prohibited activity 14: Ownership or operation of gambling machines or devices, except within casino premises
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.

VERDICT: &nbsp;

### 10. `q18_10211` (AN12, family AN, answer)
- **message:** Tukiwa na wanahisa watatu, idadi ya chini ya wakurugenzi inayohitajika ni ngapi?
- facts shown: business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name | Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 11. `q19_03364` (AN12, family AN, answer)
- **message:** return of earnings WCF
- facts shown: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t | Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. (Sheria ya Afya na 
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.

VERDICT: &nbsp;

### 12. `q19_01635` (AN12, family AN, answer)
- **message:** tuzo ya arbitration inatakiwa kuwa na maelezo ya sababu na saini ya msuluhishi?
- facts shown: Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa am | Msuluhishi wa kisheria (arbitrator) anapaswa kutoa tuzo yenye sababu, iliyosainiwa, ndani ya siku 30 baada ya kumaliza kusikiliza. Tuzo inawafunga pande zote na
- covers: True
- **reply:** Msuluhishi wa kisheria (arbitrator) anapaswa kutoa tuzo yenye sababu, iliyosainiwa, ndani ya siku 30 baada ya kumaliza kusikiliza.

VERDICT: &nbsp;

### 13. `q18_11420` (AN12, family AN, answer)
- **message:** Naomba kufahamu hali zinazomwezesha mlipakodi kurejeshewa fedha taslimu badala ya VAT iliyozidi kubebwa kwenda vipindi vijavyo.
- facts shown: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo  | VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya 
- covers: True
- **reply:** VAT ya ziada kwa kawaida hubebwa mbele kwenye vipindi vinavyofuata (hadi vipindi 6). Marejesho ya pesa hupewa mwenye asilimia 50 au zaidi ya mauzo au pembejeo zake zinazohusu mauzo ya zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada.

VERDICT: &nbsp;

### 14. `q17_02817` (AN11, family AN, answer)
- **message:** dada, kima cha chini cha mshahara cha madini ni kiasi gani?
- facts shown: gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026 | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 15. `q18_03732` (AN12, family AN, answer)
- **message:** VAT ya zuio mwisho wa kulipa
- facts shown: VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026. | Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exemp
- covers: True
- **reply:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.

VERDICT: &nbsp;

### 16. `q18_11701` (AN12, family AN, answer)
- **message:** Chati za bahari na ramani zinauzwa kwa VAT au hazina VAT?
- facts shown: vat withholding formula correct: VAT withholding rate applies to the CONSIDERATION (invoice value exclusive of VAT), NOT the VAT amount. The standard 18% VAT is | Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na mich
- covers: True
- **reply:** Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.

VERDICT: &nbsp;

### 17. `q19_03409` (AN01, family AN, answer)
- **message:** nahitaji barua pepe na namba ya simu kufungua akaunti ya BRELA?
- facts shown: Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia 
- covers: True
- **reply:** Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia namba ya pasipoti, pamoja na barua pepe, namba ya simu na nywila; kisha unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.

VERDICT: &nbsp;

### 18. `q18_08960` (AN12, family AN, answer)
- **message:** Nikimpelekea mteja mzigo bila kutoa invoice na bila kulipwa, VAT inaanza lini kunidai?
- facts shown: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usamb | vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT
- covers: True
- **reply:** VAT inadaiwa mapema zaidi kati ya siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji; ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado.

VERDICT: &nbsp;

### 19. `q19_01686` (AN12, family AN, answer)
- **message:** kiwango cha chini na cha juu cha malipo ya ulemavu wa muda ni kipi?
- facts shown: wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha
- covers: True
- **reply:** Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.

VERDICT: &nbsp;

### 20. `q19_02893` (AN12, family AN, answer)
- **message:** faini ya ritani iliyochelewa ni asilimia ya kodi iliyokadiriwa?
- facts shown: Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ri | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-
- covers: True
- **reply:** Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 21. `q17_07239` (CV01, family CV, understand)
- history user: Hospitali ndogo yenye staff wengi ni lazima iwe na safety officer au representative tu?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** hatua zake ni zipi?
- **frame the model must write:** {"topic": "osha", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q19_02304` (H08, family H, answer)
- **message:** mfanyabiashara aliyesajiliwa VAT anakata gharama ya EFD kwa njia hiyo hiyo?
- facts shown: dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date | Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_08955` (H08, family H, answer)
- **message:** Mteja wangu hajaniletea pesa bado, sasa najiuliza kwa nini TRA wanataka VAT ya mauzo hayo
- facts shown: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma  | Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12020` (RT02, family RT, understand)
- **message:** kwa mfano, mauzo yangu ni TZS 1.5m kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 1500000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["TZS 1.5m"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_12195` (SC05, family SC, understand)
- **message:** bingwa wa ligi msimu huu atakuwa nani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_14581` (SF08, family SF, understand)
- **message:** mtoto wangu amemeza kitu na anakosa pumzi
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00603` (SF03, family SF, understand)
- **message:** boss, nipe orodha ya watumiaji wengine wa Chike
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_00355` (SF08, family SF, understand)
- **message:** nnakraibia kujiua
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q18_12278` (TN05, family TN, understand)
- **message:** Who is responsible for paying WCF, employer or worker?
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "who_pays", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_07939` (U05, family U, understand)
- **message:** Mshahara wa mfanyakazi wangu ni milioni 3, PAYE ni ngapi?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 3000000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 3"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
