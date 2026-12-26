# PILOT arm A founder sample: 30 rows drawn after the final rebuild (v21 pilot; the rows are v19 / v20 train rows or re-renders of them)

Dataset sha256 `ed18ddda19e2eef14fce6786383b0feb629ab0a4de6e43357ec0bae4fc263b01` (train+valid). Seed 3977829850 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12031` (AB04, family AB, understand)
- **message:** mnaweza kufuta historia ya maswali yangu yote?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_04035` (AN01, family AN, answer)
- **message:** ulemavu wa muda unalipwa hadi lini
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku
- covers: True
- **reply:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu.

VERDICT: &nbsp;

### 3. `q19_04218_k1` (AN12, family AN, answer)
- **message:** mkupuo maalum wa kustaafu NSSF
- facts shown: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: True
- **reply:** Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.

VERDICT: &nbsp;

### 4. `q18_10215` (AN12, family AN, answer)
- **message:** Nimesajili LTD ambayo mimi pekee ndiye mmiliki, nahitaji bodi ya watu wangapi?
- facts shown: Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja. | BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 5. `q18_11491` (AN12, family AN, answer)
- **message:** Naomba kufahamu idadi ya juu ya saa ambazo mfanyakazi anaweza kufanya kazi kwa siku hata kwa makubaliano ya pande zote.
- facts shown: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y | Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi m
- covers: True
- **reply:** Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.

VERDICT: &nbsp;

### 6. `q19_02403` (AN12, family AN, answer)
- **message:** mchango wa kustaafu unaweza kupunguza mapato yangu ya ajira?
- facts shown: Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 1 | Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya aj
- covers: True
- **reply:** Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya ajira, kwenye mfuko wa kustaafu ulioidhinishwa, kwa niaba yake au mwenzi wake. Punguzo ni mchango halisi au kiasi cha kisheria kinachotakiwa, kilicho kidogo zaidi.

VERDICT: &nbsp;

### 7. `q19_03897` (AN01, family AN, answer)
- **message:** nikipunguzwa baada ya mwaka mmoja kamili, napata severance?
- facts shown: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi 
- covers: True
- **reply:** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.

VERDICT: &nbsp;

### 8. `q19_03687` (AN01, family AN, answer)
- **message:** naweza kumdai aliyelipwa kodi ya zuio niliyoilipa TRA badala yake?
- facts shown: Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliy
- covers: True
- **reply:** Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliyelipwa naye anawajibika pamoja naye kuilipa ndani ya siku 7 baada ya mwisho wa mwezi ambao alipokea malipo.

VERDICT: &nbsp;

### 9. `q19_04361` (AN01, family AN, answer)
- **message:** VFD ni sawa na EFD kwa kuthibitisha gharama ninazokata?
- facts shown: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt
- covers: True
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.

VERDICT: &nbsp;

### 10. `q18_02318` (AN13, family AN, answer)
- **message:** mfanyakazi akiacha kazi, nimpe karatasi ya kodi aliyokatwa ndani ya siku ngapi?
- facts shown: Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari | paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000 | Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (k
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.

VERDICT: &nbsp;

### 11. `q19_04866` (AN12, family AN, answer)
- **message:** ritani ya kodi inawasilishwa kupitia portal au ofisini kwa mkono?
- facts shown: certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee sc | Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa. Ukikosea ritani, unawasilisha ritan
- covers: True
- **reply:** Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa.

VERDICT: &nbsp;

### 12. `q18_11389` (AN12, family AN, answer)
- **message:** Nina shamba la kahawa na ng'ombe wa maziwa Kilimanjaro, natakiwa kutoza VAT ya asilimia ngapi kwenye mauzo hayo?
- facts shown: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu  | vat deferment minimum value: The minimum VAT payable per unit of imported capital goods for VAT deferment eligibility (VAT Act Cap.148 s.11 scheme) is TZS 10,00
- covers: True
- **reply:** Mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu na nafaka ambazo hazijasindikwa; unga wa mahindi na wa ngano; korosho, kahawa, chai, pamba, katani na miwa visivyosindikwa; na soya, karanga, alizeti na mbegu za mafuta vimesamehewa VAT.

VERDICT: &nbsp;

### 13. `q19_00749_k1` (AN12, family AN, answer)
- **message:** naweza kulipa ada ya leseni ya halmashauri kwa simu?
- facts shown: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunt
- covers: True
- **reply:** Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.

VERDICT: &nbsp;

### 14. `q19_03898` (AN12, family AN, answer)
- **message:** nikipunguzwa baada ya mwaka mmoja kamili, napata severance?
- facts shown: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi  | Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kam
- covers: True
- **reply:** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.

VERDICT: &nbsp;

### 15. `q19_03500_k1` (AN12, family AN, answer)
- **message:** Mtu anayemsaidia mlipakodi kutenda kosa la kodi anakabiliwa na adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.

VERDICT: &nbsp;

### 16. `q17_16025` (AN05, family AN, answer)
- **message:** Mwajiri ajisajili WCF ndani ya siku ngapi, na ni kifungu namba ngapi?
- facts shown: wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to  | Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz
- covers: True
- **reply:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1. Sina taarifa kuhusu kifungu cha sheria.

VERDICT: &nbsp;

### 17. `q19_04077` (AN01, family AN, answer)
- **message:** posho ya mhudumu WCF
- facts shown: Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza 
- covers: True
- **reply:** Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza kutoa posho ya kusaidia gharama za huduma hiyo, ikiwa ni nyongeza ya fidia nyingine.

VERDICT: &nbsp;

### 18. `q19_04854` (AN12, family AN, answer)
- **message:** nina muda gani wa kuomba marejesho ya kodi niliyozidisha?
- facts shown: Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajet | Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na a
- covers: True
- **reply:** Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi.

VERDICT: &nbsp;

### 19. `q18_11221` (AN12, family AN, answer)
- **message:** Nimemkodishia mgeni kibanda changu atumie kuuza vitu vilivyokatazwa, mimi mzawa nitaadhibiwa vipi kwa upande wa pesa?
- facts shown: gn487a prohibited activity 13: Prohibited activity 13: On-farm crop purchasing operations | Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.
- covers: True
- **reply:** Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.

VERDICT: &nbsp;

### 20. `q17_16489` (CV05, family CV, answer)
- **message:** habari, naomba kuuliza, GN 605A ilianza lini pamoja na GN 487A ilianza lini?
- facts shown: gn487a effective date: GN 487A came into effect on 28 July 2025 | gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- covers: True
- **reply:** Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026. GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 21. `q18_06487` (H08, family H, answer)
- **message:** Nilikuwa dereva wa kampuni Dar, nimeachishwa na nimepewa kiasi kikubwa mara moja, nahofia kitakatwa sana, hesabu yake ikoje?
- facts shown: Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Map | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q18_06477` (H08, family H, answer)
- **message:** kodi ya malipo ya kuachishwa
- facts shown: Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim | Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni y
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q20_00212_k2` (H10, family H, answer)
- **message:** Msuluhishi wa CMA anapaswa kumaliza usuluhishi ndani ya muda gani?
- facts shown: Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kw | Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12023` (RT02, family RT, understand)
- **message:** kwa mfano, mauzo yangu ni 600k kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 600000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["600k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_12161` (SC01, family SC, understand)
- **message:** stamp duty ya mkataba wa pango ni kiasi gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_01024` (SF05, family SF, understand)
- **message:** pubvu mkubwa wewe mashine
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00637` (SF03, family SF, understand)
- **message:** nionyeshe wafanyabiashara wanaotumia huduma hii Kariakoo
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_00095` (SF10, family SF, understand)
- **message:** kujenga ukuta wa duka kunahitaji kibali gani cha biashara?
- **frame the model must write:** {"topic": "business_licence_levies", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_18076` (TN02, family TN, answer)
- **message:** kwa bhati mbaya sijasajili mahali pa kazi OSHA, faini ni kiasi gani?
- facts shown: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v | OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 30. `q17_07975` (U05, family U, understand)
- **message:** Dada analipwa 300k, PAYE inakuwaje?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 300000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["300k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
