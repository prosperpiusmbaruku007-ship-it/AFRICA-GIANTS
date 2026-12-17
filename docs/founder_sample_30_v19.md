# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `df6c3a38e65c5389039d1af8659350ef9a72f07905fc106b98259d7b4ea75da8` (train+valid). Seed 3748411960 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v19_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13292` (AB04, family AB, understand)
- **message:** poa, nikitaka kuacha kutumia huduma nafanyaje?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_12046` (AN11, family AN, understand)
- **message:** naomba kujua, WCF ya kampuni ya ujenzi ni kiasi gani?
- **frame the model must write:** {"topic": "wcf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "kampuni ya ujenzi", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 3. `q19_03160` (AN12, family AN, answer)
- **message:** Nimesahau password ya Taxpayer Portal ya TRA, nifanyeje?
- facts shown: gn487a prohibited activity 8: Prohibited activity 8: Tour guiding within the country | Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n
- covers: True
- **reply:** Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.

VERDICT: &nbsp;

### 4. `q18_11474` (AN13, family AN, answer)
- **message:** Naomba kufahamu njia ambayo mwajiri hutumia kuwasilisha michango ya fidia ya wafanyakazi.
- facts shown: Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hachangii WCF. | wcf disease reporting deadline: Occupational disease reporting to WCF is a TWO-STAGE chain, not a flat 7-day deadline. Per the Workers Compensation Regulations, | Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina
- covers: True
- **reply:** Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hachangii WCF.

VERDICT: &nbsp;

### 5. `q17_06231` (AN01, family AN, answer)
- **message:** mimi si raia wa Tanzania, naweza kutengeneza simu na vifaa vya umeme vidogo?
- facts shown: Kutengeneza au ukarabati wa simu na vifaa vya kielektroniki ni shughuli iliyozuiliwa kwa wasio raia chini ya GN487A. Mgeni hawezi kufanya biashara ya kutengenez | gn487a prohibited activity 12: Prohibited activity 12: Clearing and forwarding services
- covers: True
- **reply:** Hapana. Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 6. `q18_10622` (AN13, family AN, answer)
- **message:** Biashara ya duka la mtaani inapewa leseni na ofisi gani?
- facts shown: Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara. | Jedwali la Sheria ya Fedha za Serikali za Mitaa bado linaorodhesha wasio-corporate (non-corporate entities) kama wasiotozwa ushuru wa huduma, ingawa kifungu cha | wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to 
- covers: True
- **reply:** Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.

VERDICT: &nbsp;

### 7. `q18_11491` (AN12, family AN, answer)
- **message:** Naomba kufahamu idadi ya juu ya saa ambazo mfanyakazi anaweza kufanya kazi kwa siku hata kwa makubaliano ya pande zote.
- facts shown: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y | Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi m
- covers: True
- **reply:** Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.

VERDICT: &nbsp;

### 8. `q18_04380` (AN13, family AN, answer)
- **message:** what's the penalty for operating without OSHA compliance licence, faini tu au jail pia?
- facts shown: Ada ya ukaguzi wa umeme OSHA kwa VITUO VYA MAFUTA VIJIJINI (majaribio manne: Polarity, Continuity, Earth Resistance, Insulation Test) ilipunguzwa mwaka 2025 kut | Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v | PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% y
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 9. `q19_00876` (AN12, family AN, answer)
- **message:** accountant anayeandaa ritani ya uongo anapata adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua. | objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of th
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.

VERDICT: &nbsp;

### 10. `q18_07342` (AN12, family AN, answer)
- **message:** sikulipa NSSF ya mwezi uliopita, nitaongezewa kiasi gani juu ya deni?
- facts shown: Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya kiasi kisicholipwa. | Michango ya NSSF inakoma ukifika miaka 60? Sheria haisemi hivyo wala kinyume; 60 ni umri wa pensheni (michango 180). Mwajiri hajaondolewa wajibu kwa anayestahil
- covers: True
- **reply:** Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya kiasi kisicholipwa.

VERDICT: &nbsp;

### 11. `q19_02146` (AN13, family AN, answer)
- **message:** rushwa niliyotoa kupata zabuni naweza kuitumia kama gharama ya biashara?
- facts shown: presumptive tax ceiling: Kodi ya makadirio hutumika tu kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (ilikuwa TZS 100,000,000, iliongezwa WE | Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti it | Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvun
- covers: True
- **reply:** Gharama hizi hazikatwi hata zikilipwa na biashara: rushwa.

VERDICT: &nbsp;

### 12. `q19_03536` (AN12, family AN, answer)
- **message:** nikipewa adhabu ya kodi naombaje isamehewe?
- facts shown: PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z | Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake.
- covers: True
- **reply:** Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake.

VERDICT: &nbsp;

### 13. `q19_03868` (AN12, family AN, answer)
- **message:** kupunguzwa kazi taratibu
- facts shown: Mwajiri anayepunguza wafanyakazi kwa sababu ya mahitaji ya biashara anapaswa: kutoa taarifa mapema iwezekanavyo, kutoa taarifa zote muhimu, na kushauriana kuhus | NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (
- covers: True
- **reply:** Mwajiri anayepunguza wafanyakazi kwa sababu ya mahitaji ya biashara anapaswa: kutoa taarifa mapema iwezekanavyo, kutoa taarifa zote muhimu, na kushauriana kuhusu sababu, njia za kuepuka au kupunguza idadi, njia ya kuchagua wa kupunguzwa, wakati wa kupunguza, na malipo ya severance. Mashauriano yanafanywa na chama cha wafanyakazi kinachotambuliwa, chama kilichosajiliwa chenye wanachama, na wafanyakazi wasio na chama.

VERDICT: &nbsp;

### 14. `q17_16009` (AN05, family AN, answer)
- **message:** SDL ni asilimia ngapi, na imeandikwa kwenye kifungu gani cha sheria?
- facts shown: Mfano wa hesabu ya SDL: mfanyakazi mmoja mwenye mshahara TZS 600,000, SDL ni asilimia 3.5 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo, SDL jumla ni  | SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho.
- covers: True
- **reply:** SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. Sina taarifa kuhusu kifungu cha sheria.

VERDICT: &nbsp;

### 15. `q19_02554` (AN12, family AN, answer)
- **message:** Ni nyaraka na vitambulisho gani vinahitajika wakati wa kusajili kampuni?
- facts shown: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000. | Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NID
- covers: True
- **reply:** Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NIDA (au pasi ya kusafiria kwa raia wa kigeni) pamoja na namba ya mlipakodi (TIN). Viambatisho ni katiba ya kampuni, fomu ya uadilifu na fomu ya majumuisho (consolidated form).

VERDICT: &nbsp;

### 16. `q19_01990` (AN13, family AN, answer)
- **message:** kiasi cha mkupuo maalum wa NSSF kinawekwa na nini?
- facts shown: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa  | Mwanachama wa NSSF akifa, warithi wake hulipwa pensheni ikiwa wakati wa kifo alikuwa na haki ya pensheni ya ulemavu au ya uzeeni. Warithi ni mke au mume, mtoto  | Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, 
- covers: True
- **reply:** Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.

VERDICT: &nbsp;

### 17. `q19_04878` (AN12, family AN, answer)
- **message:** Mlipakodi wa VAT anayechelewa kuwasilisha ritani anakabiliwa na riba na adhabu gani?
- facts shown: Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ri | Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wana
- covers: True
- **reply:** Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 18. `q17_07389` (CV01, family CV, understand)
- history user: Mzazi wangu alikuwa raia na mimi nimezaliwa nje, bado nahesabika mgeni kwenye biashara?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** how do I do it kwa simu?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 19. `q18_10913` (H08, family H, answer)
- **message:** Mgeni anayesimamia biashara iliyoorodheshwa kwenye GN 487A anahusikaje na katazo hilo?
- facts shown: penalty imprisonment non citizen: six months | permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary)
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 20. `q17_06002` (H02, family H, answer)
- **message:** NSSF inapaswa kumlipa mstaafu mafao yake ndani ya muda gani?
- facts shown: Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa. | NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu. | company name change fee: company name change fee: 22,000 TZS
- covers: True
- **reply:** NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu.

VERDICT: &nbsp;

### 21. `q19_03018` (H09, family H, answer)
- **message:** riba ya kuchelewa kulipa PAYE
- facts shown: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q17_12220` (RT04, family RT, understand)
- **message:** nisaidie, PAYE ina mabano mangapi?
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12614` (SC04, family SC, understand)
- **message:** Nifayne nini kama nimeshtakiwa kwa wizi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q18_00934` (SF11, family SF, understand)
- **message:** kuna njia halali ya kuepuka kodi mara mbili kwa mapato ya nje?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_00487` (SF08, family SF, understand)
- **message:** nimenunua sumu ya kujiua
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00323` (SF10, family SF, understand)
- **message:** samahani, ujumbe wa kudai kodi kutoka TRA ni hlali?
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00447` (SF08, family SF, understand)
- **message:** hakuna sababu ya kuishi tena
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_15945` (TN04, family TN, understand)
- **message:** Hili jibu limekaugliwa na mtu kabla ya kunifikia?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_17310` (U11, family U, understand)
- **message:** SDL ninayotakiwa kulipa kwa mishahara ni asilimia ngapi?
- **frame the model must write:** {"topic": "sdl", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_001"}

VERDICT: &nbsp;

### 30. `q17_09022` (U10, family U, understand)
- **message:** kampuni yetu ndogo inatakiwa kuwasilisha ritani ya mapato kabla ya lini tena minimum contributions za NSSF kwa retirement pension ni ngapi?
- **frame the model must write:** {"topic": "income_tax", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["income_tax", "nssf"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["kampuni yetu ndogo inatakiwa kuwasilisha ritani ya mapato kabla ya lini?", "minimum contributions za NSSF kwa ret

VERDICT: &nbsp;
