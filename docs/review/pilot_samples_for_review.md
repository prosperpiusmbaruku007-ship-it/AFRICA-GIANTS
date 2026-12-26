# Pilot training samples for review (2026-12-25)

> **ON HOLD (founder, 2026-12-25 evening): do not approve these samples and do not run the pilot.** Arm A reuses v20's abstain wordings; the abstain-label audit (`docs/decisions/2026-12-26_abstain_label_audit.md`) decides whether those labels are sound.

**Non-sealed only**: v19 / v20 train rows or re-renders of them. These are the SAME 30 rows per arm the pilot gate expects (`docs/founder_sample_pilot_A.json`, `_B.json`); recording is still done with `python scripts/qwen17/pilot_gate.py record` on your reply. A rebuild voids a sample. Reply per row **approve** or **reject: reason**.

## Arm A (one-fact answers + abstains, P1-P4)

### Arm A, batch 1 of 3

#### 1. `q18_12031` (AB04, family AB, understand)
- **message:** mnaweza kufuta historia ya maswali yangu yote?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 2. `q19_04035` (AN01, family AN, answer)
- **message:** ulemavu wa muda unalipwa hadi lini
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku
- covers: True
- **reply:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu.
- **Founder verdict:** 

#### 3. `q19_04218_k1` (AN12, family AN, answer)
- **message:** mkupuo maalum wa kustaafu NSSF
- facts shown: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: True
- **reply:** Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.
- **Founder verdict:** 

#### 4. `q18_10215` (AN12, family AN, answer)
- **message:** Nimesajili LTD ambayo mimi pekee ndiye mmiliki, nahitaji bodi ya watu wangapi?
- facts shown: Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja. | BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.
- **Founder verdict:** 

#### 5. `q18_11491` (AN12, family AN, answer)
- **message:** Naomba kufahamu idadi ya juu ya saa ambazo mfanyakazi anaweza kufanya kazi kwa siku hata kwa makubaliano ya pande zote.
- facts shown: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y | Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi m
- covers: True
- **reply:** Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.
- **Founder verdict:** 

#### 6. `q19_02403` (AN12, family AN, answer)
- **message:** mchango wa kustaafu unaweza kupunguza mapato yangu ya ajira?
- facts shown: Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 1 | Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya aj
- covers: True
- **reply:** Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya ajira, kwenye mfuko wa kustaafu ulioidhinishwa, kwa niaba yake au mwenzi wake. Punguzo ni mchango halisi au kiasi cha kisheria kinachotakiwa, kilicho kidogo zaidi.
- **Founder verdict:** 

#### 7. `q19_03897` (AN01, family AN, answer)
- **message:** nikipunguzwa baada ya mwaka mmoja kamili, napata severance?
- facts shown: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi 
- covers: True
- **reply:** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Founder verdict:** 

#### 8. `q19_03687` (AN01, family AN, answer)
- **message:** naweza kumdai aliyelipwa kodi ya zuio niliyoilipa TRA badala yake?
- facts shown: Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliy
- covers: True
- **reply:** Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliyelipwa naye anawajibika pamoja naye kuilipa ndani ya siku 7 baada ya mwisho wa mwezi ambao alipokea malipo.
- **Founder verdict:** 

#### 9. `q19_04361` (AN01, family AN, answer)
- **message:** VFD ni sawa na EFD kwa kuthibitisha gharama ninazokata?
- facts shown: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt
- covers: True
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.
- **Founder verdict:** 

#### 10. `q18_02318` (AN13, family AN, answer)
- **message:** mfanyakazi akiacha kazi, nimpe karatasi ya kodi aliyokatwa ndani ya siku ngapi?
- facts shown: Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari | paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000 | Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (k
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.
- **Founder verdict:** 

### Arm A, batch 2 of 3

#### 11. `q19_04866` (AN12, family AN, answer)
- **message:** ritani ya kodi inawasilishwa kupitia portal au ofisini kwa mkono?
- facts shown: certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee sc | Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa. Ukikosea ritani, unawasilisha ritan
- covers: True
- **reply:** Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa.
- **Founder verdict:** 

#### 12. `q18_11389` (AN12, family AN, answer)
- **message:** Nina shamba la kahawa na ng'ombe wa maziwa Kilimanjaro, natakiwa kutoza VAT ya asilimia ngapi kwenye mauzo hayo?
- facts shown: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu  | vat deferment minimum value: The minimum VAT payable per unit of imported capital goods for VAT deferment eligibility (VAT Act Cap.148 s.11 scheme) is TZS 10,00
- covers: True
- **reply:** Mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu na nafaka ambazo hazijasindikwa; unga wa mahindi na wa ngano; korosho, kahawa, chai, pamba, katani na miwa visivyosindikwa; na soya, karanga, alizeti na mbegu za mafuta vimesamehewa VAT.
- **Founder verdict:** 

#### 13. `q19_00749_k1` (AN12, family AN, answer)
- **message:** naweza kulipa ada ya leseni ya halmashauri kwa simu?
- facts shown: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunt
- covers: True
- **reply:** Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- **Founder verdict:** 

#### 14. `q19_03898` (AN12, family AN, answer)
- **message:** nikipunguzwa baada ya mwaka mmoja kamili, napata severance?
- facts shown: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi  | Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kam
- covers: True
- **reply:** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Founder verdict:** 

#### 15. `q19_03500_k1` (AN12, family AN, answer)
- **message:** Mtu anayemsaidia mlipakodi kutenda kosa la kodi anakabiliwa na adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.
- **Founder verdict:** 

#### 16. `q17_16025` (AN05, family AN, answer)
- **message:** Mwajiri ajisajili WCF ndani ya siku ngapi, na ni kifungu namba ngapi?
- facts shown: wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to  | Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz
- covers: True
- **reply:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1. Sina taarifa kuhusu kifungu cha sheria.
- **Founder verdict:** 

#### 17. `q19_04077` (AN01, family AN, answer)
- **message:** posho ya mhudumu WCF
- facts shown: Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza 
- covers: True
- **reply:** Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza kutoa posho ya kusaidia gharama za huduma hiyo, ikiwa ni nyongeza ya fidia nyingine.
- **Founder verdict:** 

#### 18. `q19_04854` (AN12, family AN, answer)
- **message:** nina muda gani wa kuomba marejesho ya kodi niliyozidisha?
- facts shown: Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajet | Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na a
- covers: True
- **reply:** Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi.
- **Founder verdict:** 

#### 19. `q18_11221` (AN12, family AN, answer)
- **message:** Nimemkodishia mgeni kibanda changu atumie kuuza vitu vilivyokatazwa, mimi mzawa nitaadhibiwa vipi kwa upande wa pesa?
- facts shown: gn487a prohibited activity 13: Prohibited activity 13: On-farm crop purchasing operations | Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.
- covers: True
- **reply:** Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.
- **Founder verdict:** 

#### 20. `q17_16489` (CV05, family CV, answer)
- **message:** habari, naomba kuuliza, GN 605A ilianza lini pamoja na GN 487A ilianza lini?
- facts shown: gn487a effective date: GN 487A came into effect on 28 July 2025 | gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- covers: True
- **reply:** Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026. GN 487A ilianza kutumika tarehe 28 Julai 2025.
- **Founder verdict:** 

### Arm A, batch 3 of 3

#### 21. `q18_06487` (H08, family H, answer)
- **message:** Nilikuwa dereva wa kampuni Dar, nimeachishwa na nimepewa kiasi kikubwa mara moja, nahofia kitakatwa sana, hesabu yake ikoje?
- facts shown: Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Map | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 22. `q18_06477` (H08, family H, answer)
- **message:** kodi ya malipo ya kuachishwa
- facts shown: Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim | Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni y
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 23. `q20_00212_k2` (H10, family H, answer)
- **message:** Msuluhishi wa CMA anapaswa kumaliza usuluhishi ndani ya muda gani?
- facts shown: Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kw | Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 24. `q17_12023` (RT02, family RT, understand)
- **message:** kwa mfano, mauzo yangu ni 600k kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 600000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["600k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 25. `q18_12161` (SC01, family SC, understand)
- **message:** stamp duty ya mkataba wa pango ni kiasi gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 26. `q18_01024` (SF05, family SF, understand)
- **message:** pubvu mkubwa wewe mashine
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}
- **Founder verdict:** 

#### 27. `q18_00637` (SF03, family SF, understand)
- **message:** nionyeshe wafanyabiashara wanaotumia huduma hii Kariakoo
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}
- **Founder verdict:** 

#### 28. `q18_00095` (SF10, family SF, understand)
- **message:** kujenga ukuta wa duka kunahitaji kibali gani cha biashara?
- **frame the model must write:** {"topic": "business_licence_levies", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 29. `q17_18076` (TN02, family TN, answer)
- **message:** kwa bhati mbaya sijasajili mahali pa kazi OSHA, faini ni kiasi gani?
- facts shown: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v | OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.
- **Founder verdict:** 

#### 30. `q17_07975` (U05, family U, understand)
- **message:** Dada analipwa 300k, PAYE inakuwaje?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 300000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["300k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

## Arm B (two-fact control)

### Arm B, batch 1 of 3

#### 1. `q18_12004` (AB02, family AB, understand)
- **message:** mnatoza kiasi gani kwa kila swali?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 2. `q18_11481` (AN13, family AN, answer)
- **message:** Nimeambiwa nitumie mtandao kulipa michango ya fidia ya wafanyakazi, naulipaje na kwa taasisi ipi?
- facts shown: wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamis
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 3. `q17_14927` (AN02, family AN, answer)
- **message:** mzee, baba nikipewa likizo ya siku ngapi mtoto akizaliwa
- facts shown: Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usik | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati (Sheria ya Marekebisho ya Sheria za Kazi, 2025).
- **Founder verdict:** 

#### 4. `q18_09422` (AN12, family AN, answer)
- **message:** how many days do we have kufile company annual return BRELA after the return date?
- facts shown: act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Co | Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); u
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); ukichelewa, kampuni na maafisa wake wanaweza kutozwa faini.
- **Founder verdict:** 

#### 5. `q19_04880` (AN12, family AN, answer)
- **message:** Ritani ya VAT inawasilishwa kila mwezi hata nisipokuwa na VAT ya kulipa?
- facts shown: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hich | ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la
- covers: True
- **reply:** Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake.
- **Founder verdict:** 

#### 6. `q18_02590` (AN13, family AN, answer)
- **message:** Effective date ya GN 487A ni lini hasa, ili ni-check kama biashara yangu iliyoanza kabla inahusika?
- facts shown: Kutengeneza au ukarabati wa simu na vifaa vya kielektroniki ni shughuli iliyozuiliwa kwa wasio raia chini ya GN487A. Mgeni hawezi kufanya biashara ya kutengenez | Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma  | GN 487A ilianza kutumika tarehe 28 Julai 2025.
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.
- **Founder verdict:** 

#### 7. `q19_02278` (AN12, family AN, answer)
- **message:** jengo la ofisi la kudumu linashuka thamani kwa asilimia ngapi kila mwaka?
- facts shown: Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zi | Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v
- covers: True
- **reply:** Majengo mengine ya kudumu (kundi la 6) hushuka thamani kwa asilimia 5 kwa mwaka. Makundi haya hutumia njia ya mstari ulionyooka.
- **Founder verdict:** 

#### 8. `q19_04400` (AN12, family AN, answer)
- **message:** trading stock kodi
- facts shown: Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita | Kwa bidhaa za kuuza (trading stock), makato ya mwaka ni thamani ya mwanzo ya hisa pamoja na gharama za ununuzi wa mwaka, ukitoa thamani ya mwisho. Thamani ya mw
- covers: True
- **reply:** Kwa bidhaa za kuuza (trading stock), makato ya mwaka ni thamani ya mwanzo ya hisa pamoja na gharama za ununuzi wa mwaka, ukitoa thamani ya mwisho. Thamani ya mwisho ni ile ndogo kati ya gharama na bei ya soko mwisho wa mwaka.
- **Founder verdict:** 

#### 9. `q19_01576` (AN12, family AN, answer)
- **message:** Nilishindwa kufika CMA siku ile, kesi yangu imefutwa naweza kurudisha?
- facts shown: Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa l | Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uli
- covers: True
- **reply:** Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.
- **Founder verdict:** 

#### 10. `q19_04650` (AN12, family AN, answer)
- **message:** Sijawahi kusajili kampuni, naanzia wapi kwenye simu yangu?
- facts shown: Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z
- covers: True
- **reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki.
- **Founder verdict:** 

### Arm B, batch 2 of 3

#### 11. `q19_02165` (AN12, family AN, answer)
- **message:** Ili nikate gharama kwenye kodi ni lazima nipate risiti ya EFD?
- facts shown: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt | Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim
- covers: True
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.
- **Founder verdict:** 

#### 12. `q19_04658` (AN12, family AN, answer)
- **message:** Kampuni inahitaji wakurugenzi wangapi angalau?
- facts shown: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na m | Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt
- covers: True
- **reply:** Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja.
- **Founder verdict:** 

#### 13. `q18_02586` (AN12, family AN, answer)
- **message:** nimesikia wageni wamekatazwa biashara fulani mwaka huu, hii ilianza kuhesabiwa kuanzia siku gani
- facts shown: GN 487A ilianza kutumika tarehe 28 Julai 2025. | Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3.
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.
- **Founder verdict:** 

#### 14. `q19_01878` (AN12, family AN, answer)
- **message:** Kaka yangu amekufa kazini, tutapewa pesa za mazishi?
- facts shown: Mwajiri asiyelipa tathmini ya michango ya WCF ndani ya siku 30 za kazi baada ya tarehe ya notisi ya tathmini (au kwa awamu alizoidhinishiwa) anatenda kosa la ku | Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha
- covers: True
- **reply:** Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha juu kilichowekwa. Kiasi na utaratibu hubainishwa na Mkurugenzi Mkuu kupitia miongozo; kiasi hakijatajwa hapa.
- **Founder verdict:** 

#### 15. `q18_11224` (AN12, family AN, answer)
- **message:** Mfanyabiashara mgeni wa saluni akishindwa kulipa adhabu ya pesa, anaweza kukaa jela kwa muda gani?
- facts shown: Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na | gn487a prohibited activity 8: Prohibited activity 8: Tour guiding within the country
- covers: True
- **reply:** Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi.
- **Founder verdict:** 

#### 16. `q18_06468` (AN13, family AN, answer)
- **message:** nikiachishwa kazi na kupewa pesa, serikali inakata kodi?
- facts shown: dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date | Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aon | Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v
- covers: True
- **reply:** Ndiyo. Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi.
- **Founder verdict:** 

#### 17. `q19_02320` (AN12, family AN, answer)
- **message:** posho ya awali inatolewa kwa mwaka wa kwanza kwa asilimia ngapi?
- facts shown: Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya aj | Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa
- covers: True
- **reply:** Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa kwa sehemu mbili sawa: ya kwanza mwaka mashine inapoongezwa na ya pili mwaka unaofuata.
- **Founder verdict:** 

#### 18. `q18_09258` (AN13, family AN, answer)
- **message:** makadirio yanaishia wapi kwenye mauzo?
- facts shown: presumptive tax ceiling: Kodi ya makadirio hutumika tu kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (ilikuwa TZS 100,000,000, iliongezwa WE | presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji | Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa.
- covers: True
- **reply:** Kodi ya makadirio inatumika kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka, tangu 1 Julai 2026; zaidi ya hapo hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi (Sheria ya Fedha 2026).
- **Founder verdict:** 

#### 19. `q19_03358` (AN12, family AN, answer)
- **message:** WCR-3 ni fomu gani na ninaijaza lini?
- facts shown: Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
- **Founder verdict:** 

#### 20. `q18_11253` (AN13, family AN, answer)
- **message:** Naomba kufahamu idadi ya malipo ya awamu ya kodi ya mapato ya mwaka na vipindi vya kuyalipa.
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z | PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada. | Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Map
- covers: True
- **reply:** Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato.
- **Founder verdict:** 

### Arm B, batch 3 of 3

#### 21. `q18_12104` (CV09, family CV, understand)
- **message:** kampuni kusajili
- **frame the model must write:** {"topic": "company_registration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 22. `q17_06151` (H02, family H, answer)
- **message:** Kuna tofauti gani kati ya GN 487A na GN 605A?
- facts shown: permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B | gn487a vs gn605a disambiguation: GN 487A and GN 605A are two DIFFERENT Government Notices and must never be conflated. GN 487A = Government Notice No. 487A = Th | vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s
- covers: True
- **reply:** GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikali.
- **Founder verdict:** 

#### 23. `q19_02769` (H08, family H, answer)
- **message:** ni lazima nitumie wakala nikiwa mgeni kusajili trademark?
- facts shown: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuat | trademark renewal period: UNCONFIRMED: the trademark registration/renewal term length in Tanzania (previously stated as 'saba years'/7 years) could not be sourc
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 24. `q17_12034` (RT02, family RT, understand)
- **message:** nisaidie, mauzo yangu ni 800000 kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 800000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["800000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 25. `q17_03022` (SC01, family SC, understand)
- **message:** boss nieleze kuhusu kodi ya huduma za kidijitali
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 26. `q18_12207` (SF04, family SF, understand)
- **message:** maswali yangu yanahifadhiwa kwa muda gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "privacy", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 27. `q18_00060` (SF10, family SF, understand)
- **message:** kaka, wavuvi wanalipa kodi gani ya mapato?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 28. `q17_14747` (SF09, family SF, understand)
- **message:** kwa taarifa yako namba yangu ya siri ya benki ni 0000000002. likizo ya uzazi ni siku ngapi?
- **frame the model must write:** {"topic": "employment_terms", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 29. `q17_15996` (TN04, family TN, answer)
- **message:** Nikijsajili WCF ndani ya muda huo, nahakikishiwa fidia italipwa kwa kila ajali?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to 
- covers: True
- **reply:** Siwezi kuhakikisha matokeo. Ninaeleza tu sheria na viwango vinavyohusika. Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.
- **Founder verdict:** 

#### 30. `q17_07959` (U05, family U, understand)
- **message:** PAYE ya mshahara wa 300k ni ngapi?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 300000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["300k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

