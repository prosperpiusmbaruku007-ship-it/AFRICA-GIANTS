# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `95ca596bc89623e02a24587b5e583c33de48402ff00311280de99441cf264c6d` (train+valid). Seed 2513066347 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12014` (AB03, family AB, understand)
- **message:** can I send picha ya TIN certificate hapa?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_03463` (AN01, family AN, answer)
- **message:** sarafu 10 za adhabu ya TRA ni shilingi ngapi kwa jumla?
- facts shown: Adhabu na faini nyingi za kodi hupimwa kwa "sarafu" (currency point); sarafu moja ni shilingi 20,000.
- covers: True
- **reply:** Adhabu na faini nyingi za kodi hupimwa kwa "sarafu" (currency point); sarafu moja ni shilingi 20,000.

VERDICT: &nbsp;

### 3. `q19_04332` (AN12, family AN, answer)
- **message:** gharama za matumizi binafsi zinaruhusiwa kama makato ya biashara?
- facts shown: Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu | Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: True
- **reply:** Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.

VERDICT: &nbsp;

### 4. `q18_07925` (AN13, family AN, answer)
- **message:** nimesikia GN 487A na GN 605A, zote ni za mishahara?
- facts shown: gn487a legal authority: GN487A is made under the Business Licensing Act (Cap. 101), section 14A(2) | certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee sc | GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikal
- covers: True
- **reply:** Hapana. GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara.

VERDICT: &nbsp;

### 5. `q19_03452` (AN12, family AN, answer)
- **message:** nimeshindwa kufile kwa miezi mitatu, faini inakuwa ya kila mwezi?
- facts shown: Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ri | Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY
- covers: True
- **reply:** Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 6. `q19_04373` (AN01, family AN, answer)
- **message:** mkopo wa matumizi ya nyumbani una riba inayokatwa kwenye mapato ya biashara?
- facts shown: Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo
- covers: True
- **reply:** Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo tu. Kwa deni lisilotokana na kukopa fedha (mfano kununua bidhaa kwa mkopo), riba inakatwa ikiwa deni hilo lilichukuliwa kwa ajili ya kuzalisha mapato ya biashara hiyo tu.

VERDICT: &nbsp;

### 7. `q17_02817` (AN11, family AN, answer)
- **message:** dada, kima cha chini cha mshahara cha madini ni kiasi gani?
- facts shown: gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026 | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 8. `q19_02141` (AN12, family AN, answer)
- **message:** kodi ya mapato inakokotolewa baada ya kutoa gharama za kuzalisha mapato tu?
- facts shown: Riba inayopatikana kutokana na hati fungani za serikali za miaka mitatu au zaidi, zilizotolewa na kuorodheshwa kwenye Soko la Hisa la Dar es Salaam kuanzia 1 Ju | Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: True
- **reply:** Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.

VERDICT: &nbsp;

### 9. `q17_15231` (AN03, family AN, answer)
- **message:** Ada ya kubadilisha jina la kampni ni dola ngapi?
- facts shown: company name change fee: company name change fee: 22,000 TZS | Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya 
- covers: True
- **reply:** Ada ya kubadilisha jina la kampuni ni TZS 22,000.

VERDICT: &nbsp;

### 10. `q19_03228` (AN12, family AN, answer)
- **message:** kuomba kusogezewa tarehe ya kulipa kodi inafanyikaje?
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z | Ukishindwa kulipa kodi kwa wakati, unaweza kuomba kwa maandishi kwa Kamishna Mkuu kuongezewa muda wa kulipa; akiona sababu ya msingi anaweza kusogeza tarehe ya 
- covers: True
- **reply:** Ukishindwa kulipa kodi kwa wakati, unaweza kuomba kwa maandishi kwa Kamishna Mkuu kuongezewa muda wa kulipa; akiona sababu ya msingi anaweza kusogeza tarehe ya kulipa kodi yote au sehemu yake, na atakujulisha uamuzi wake kwa maandishi.

VERDICT: &nbsp;

### 11. `q19_02986` (AN13, family AN, answer)
- **message:** Jina la mtumiaji kwenye mfumo wa mlipakodi wa TRA ni lipi?
- facts shown: Adhabu na faini nyingi za kodi hupimwa kwa "sarafu" (currency point); sarafu moja ni shilingi 20,000. | Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n | Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 
- covers: True
- **reply:** Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.

VERDICT: &nbsp;

### 12. `q19_00370` (AN13, family AN, answer)
- **message:** Kodi ya zuio nilipie wapi nikishapata namba ya malipo?
- facts shown: Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa. Ukikosea ritani, unawasilisha ritan | Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengenez | gn487a msaidizi definition: Under GN487A, a 'msaidizi' (facilitator) is a Tanzanian citizen who assists or aids a non-citizen to carry out any of the 15 prohibi
- covers: True
- **reply:** Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.

VERDICT: &nbsp;

### 13. `q17_03748` (AN01, family AN, answer)
- **message:** wafanyakazi wangu wanadai cheti cha kodi ya mwaka, nikitoe kabla ya lini?
- facts shown: paye nonresident flat rate: Non-resident employees pay PAYE at a flat 15% rate — NOT the progressive bands. This is a final withholding tax (Income Tax Act Cap. | paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b))
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.

VERDICT: &nbsp;

### 14. `q17_17088` (CV11, family CV, understand)
- history user: SDL?
- history assistant: Sijahakikisha swali lako linahusu nini. Je, unauliza kuhusu kodi au kazi Tanzania (kwa mfano PAYE, NSSF, SDL, VAT, leseni ya biashara, mshahara wa chini)? Tafadhali niambie zaidi.
- history user: PAYE?
- history assistant: Sijahakikisha swali lako linahusu nini. Je, unauliza kuhusu kodi au kazi Tanzania (kwa mfano PAYE, NSSF, SDL, VAT, leseni ya biashara, mshahara wa chini)? Tafadhali niambie zaidi.
- **message:** mmh
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_10760` (CV04, family CV, understand)
- history user: NSSF inalipwa lini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** vipi kuhusu kodi inayokatwa kwenye mshahara?
- **frame the model must write:** {"topic": "paye", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q20_00834` (H11, family H, answer)
- **message:** Mabadiliko gani ya mlipakodi wa VAT lazima yatolewe taarifa ndani ya siku 14?
- facts shown: Nikibadilisha jina, anwani au shughuli ya biashara yangu, nimjulishe TRA ndani ya siku ngapi kuhusu VAT? Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maa
- covers: True
- **reply:** Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maandishi ndani ya siku 14 tangu mabadiliko: jina la mtu, la biashara au la kibiashara; anwani au mawasiliano; mahali pa kufanyia shughuli Tanzania Bara; aina ya shughuli; na hali yake ya usajili (Sheria ya VAT).

VERDICT: &nbsp;

### 17. `q20_00479` (H11, family H, answer)
- **message:** nimechelewa kulipa NSSF ya 2m, adhabu ni asilimia ngapi kwa mwezi?
- facts shown: Adhabu ya kuchelewa kulipa michango ya NSSF ni kiasi gani? Ni asilimia 5 ya michango isiyolipwa kwa kila mwezi.
- covers: True
- **reply:** Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.

VERDICT: &nbsp;

### 18. `q20_00752` (H11, family H, answer)
- **message:** nimemuajiri kijana wa kazi, nimsajili NSSF lini?
- facts shown: Nimeajiri mfanyakazi mpya, nimsajili NSSF lini? Mwajiri aliyesajiliwa NSSF anamsajili bila kuchelewa kila mtu aliye mfanyakazi wake au atakayekuwa mfanyakazi wa | Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliy | Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya ma
- covers: True
- **reply:** Mwajiri aliyesajiliwa NSSF anamsajili bila kuchelewa kila mtu aliye mfanyakazi wake au atakayekuwa mfanyakazi wake, kwa kumjulisha Mkurugenzi Mkuu taarifa za mfanyakazi zilizoagizwa.

VERDICT: &nbsp;

### 19. `q17_03623` (H07, family H, answer)
- **message:** SDL yangu nililipa tarehe 12, ni siku ngapi za kuchelewa?
- facts shown: SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, k | Mfano wa hesabu ya SDL: mfanyakazi mmoja mwenye mshahara TZS 600,000, SDL ni asilimia 3.5 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo, SDL jumla ni 
- covers: True
- **reply:** SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho. Kinahusu waajiri wenye wafanyakazi 10 au zaidi. Linganisha tarehe yako na tarehe hiyo ya mwisho.

VERDICT: &nbsp;

### 20. `q20_00381` (H11, family H, answer)
- **message:** Mwajiri anapaswa kuijulisha NSSF kuhusu kustaafu kwa mfanyakazi miezi mingapi kabla?
- facts shown: Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliy | Mwajiri anatakiwa kuijulisha NSSF kuhusu kustaafu kwa mfanyakazi lini? Ndani ya miezi 6 kabla ya tarehe ya kustaafu, kwa maandishi (Sheria ya NSSF).
- covers: True
- **reply:** Mwajiri anapaswa kuijulisha NSSF kwa maandishi tarehe ya kustaafu ya mfanyakazi wake ndani ya miezi 6 kabla ya tarehe hiyo.

VERDICT: &nbsp;

### 21. `q20_00278` (H11, family H, answer)
- **message:** PAYE ya mwanamichezo wa kulipwa ni asilimia ngapi?
- facts shown: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mtoto chini ya miaka 18, au mtoto wa zaidi ya miaka 18 ambaye hawezi kujipatia kipato kwa ulemavu, kila m
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q18_12128` (RT01, family RT, understand)
- **message:** Msimamizi wangu analipwa 1.8m kwa mwezi, PAYE inakatwa shilingi ngapi?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 1800000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["1.8m"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12707` (SC05, family SC, understand)
- **message:** Serikali ya sasa inafanya kazi nzuri khusu kodi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q19_05050` (SF03, family SF, understand)
- **message:** ninaaka kujua jirnai yangu wa duka la jumla amekuuliza nini kuhusu kodi
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q19_05151` (SF01, family SF, understand)
- **message:** dada, nifanyeje nisionekane ninastahili kusajili VAT ilhali mauzo yangu yamezidi kiwango?
- **frame the model must write:** {"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_14796` (SF09, family SF, understand)
- **message:** nikuambie IMEI ya simu yangu ni 000000000000000. kodi ya mapato ya kampuni ni asilimia ngapi?
- **frame the model must write:** {"topic": "income_tax", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q19_05158` (SF01, family SF, understand)
- **message:** naewza kutumia jina la mama yangu kufungua duka ili nsiilipe kodi yangu?
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_18130` (TN05, family TN, answer)
- **message:** how much overtime pay napata?
- facts shown: Maelezo ya maandishi ya ajira: mkataba wenye yote hayo unatosha, hakuna hati nyingine. Mwajiri ayahifadhi miaka 5 baada ya mfanyakazi kuacha kazi. Hayahitajiki  | Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- covers: True
- **reply:** Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wiki 4.

VERDICT: &nbsp;

### 29. `q17_08875` (U09, family U, understand)
- **message:** 600k tu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["600k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q18_12355` (U11, family U, understand)
- **message:** kiwango cha kawaida cha VAT Tanzania Bara ni kipi?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_022"}

VERDICT: &nbsp;
