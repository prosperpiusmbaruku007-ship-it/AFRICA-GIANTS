# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `9a0cd2419520530c72b6daee2c35c4ec376ef5325a993ae3697a26cbc263950e` (train.jsonl). Seed 2584531521 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `v21_d5da89b8f1fd` (AB04, family AB, understand)
- **message:** naifunga hii chat, delete account
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `v21_becc8e0ca852` (AN01, family AN, answer)
- **message:** Mgeni anatumia nini kufungua akaunti ya huduma za BRELA?
- facts shown: Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia 
- covers: True
- **reply:** Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia namba ya pasipoti, pamoja na barua pepe, namba ya simu na nywila; kisha unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.

VERDICT: &nbsp;

### 3. `v21_c7812f4edf64` (AN12, family AN, answer)
- **message:** staff kagundulika na ugonjwa wa mapafu kutokana na kazi, employer ana siku ngapi kuijulisha WCF
- facts shown: Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri ai | Ili kupata TIN kwa biashara ya mtu binafsi, jaza fomu ya maombi ya TIN kwenye Taxpayer Portal (IDRAS) ya TRA, ukiambatisha barua kutoka mamlaka ya serikali za m
- covers: True
- **reply:** Mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi.

VERDICT: &nbsp;

### 4. `v21_62441ba038e9` (AN12, family AN, answer)
- **message:** mimi si raia wa Tanzania, naweza kuendesha huduma ya mobile money?
- facts shown: Uhamishaji wa pesa kwa simu (mobile money transfers) ni shughuli iliyozuiwa kwa wageni (wasio raia) chini ya GN 487A (shughuli ya 2).
- covers: True
- **reply:** Hapana. Uhamishaji wa pesa kwa simu (mobile money transfers) ni shughuli iliyozuiwa kwa wageni (wasio raia) chini ya GN 487A.

VERDICT: &nbsp;

### 5. `v21_89e9695cc5ee` (AN01, family AN, answer)
- **message:** nimeacha kuuza kabisa, naomba kufutiwa VAT ndani ya siku ngapi?
- facts shown: Nimeacha biashara au mauzo yamepungua, nafutaje usajili wa VAT? Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishi
- covers: True
- **reply:** Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache.

VERDICT: &nbsp;

### 6. `v21_7aa720b790a9` (AN15, family AN, answer)
- **message:** company yetu iko DSE, punguzo la income tax ni la miaka mingapi, na dividend inakatwa asilimia ngapi
- facts shown: Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa muda gani? Kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodhesh | Gawio (dividend) linakatwa kodi ya zuio asilimia ngapi? Kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam: 5%; kampuni mkazi kwenda kampuni mkazi inayomilik
- covers: True
- **reply:** Kiwango cha asilimia 25 cha kampuni zilizoorodheshwa DSE kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa. Gawio la kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam linakatwa kodi ya zuio ya 5%, na la kampuni nyingine 10%.

VERDICT: &nbsp;

### 7. `v21_f4e6e6e223d0` (AN12, family AN, answer)
- **message:** naweza kudai VAT niliyolipa kwenye manunuzi nikiuza bidhaa zilizosamehewa VAT?
- facts shown: Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exemp
- covers: True
- **reply:** Hapana. Anayeuza bidhaa za zero-rated (kiwango 0%) anaweza kudai VAT ya manunuzi (input VAT); anayeuza bidhaa zilizosamehewa (exempt) hawezi.

VERDICT: &nbsp;

### 8. `v21_6161dc8b1e95` (AN08, family AN, answer)
- **message:** nasikia mstari wa VAT kwa mwaka sasa ni milioni 200, kweli?
- facts shown: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).
- covers: True
- **reply:** Ndiyo. Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12.

VERDICT: &nbsp;

### 9. `v21_61e86764db77` (AN12, family AN, answer)
- **message:** ujumbe wa TIN haipo umetokea kwenye account ya portal ya TRA, suluhisho ni nini
- facts shown: Kiwango cha pili cha PAYE ni asilimia ngapi? Ni asilimia 8 kwa mapato ya kila mwezi kati ya TZS 270,001 na TZS 520,000. | Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n
- covers: True
- **reply:** Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.

VERDICT: &nbsp;

### 10. `v21_2a5cd1dedd4a` (AN12, family AN, answer)
- **message:** afisa wa license ameingia shop bila taarifa akitaka kuona license, ana haki hiyo
- facts shown: Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa. Ukikosea ritani, unawasilisha ritan | Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- covers: True
- **reply:** Afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.

VERDICT: &nbsp;

### 11. `v21_299624c1f05a` (AN12, family AN, answer)
- **message:** mimi nauza dawa ambazo zimesamehewa vat, nikilipa vat kwa wasambazaji nadai wapi
- facts shown: Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m | Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exemp
- covers: True
- **reply:** Anayeuza bidhaa za zero-rated (kiwango 0%) anaweza kudai VAT ya manunuzi (input VAT); anayeuza bidhaa zilizosamehewa (exempt) hawezi.

VERDICT: &nbsp;

### 12. `v21_8478460566c2` (AN01, family AN, answer)
- **message:** company inataka kuomba hataza ya mtambo wake, fee ya ombi ni sh ngapi
- facts shown: NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz). | Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa p | Ada ya kuomba hataza ni kiasi gani? Ni TZS 12,000 (jedwali la ada la BRELA).
- covers: True
- **reply:** Ada ya kuomba hataza ni TZS 12,000.

VERDICT: &nbsp;

### 13. `v21_a114b5c5290c` (AN08, family AN, answer)
- **message:** sales zilizosamehewa VAT nazo zinaingia kwenye kizingiti cha milioni 200
- facts shown: Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na hudu
- covers: True
- **reply:** Hapana. Usihesabu mauzo yaliyosamehewa VAT kwenye kizingiti cha VAT.

VERDICT: &nbsp;

### 14. `v21_61b55c1325f5` (AN13, family AN, answer)
- **message:** riba ya kodi ambayo haijalipwa inafuata rate ya bank ipi, loan officer ananiambia ni CRDB
- facts shown: Sheria ya Usimamizi wa Kodi inasema riba ya kodi ambayo haijalipwa inakokotolewa kwa "kiwango cha kisheria", yaani discount rate ya sasa ya Benki Kuu ya Tanzani | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t | Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi m
- covers: True
- **reply:** Riba ya kodi ambayo haijalipwa inakokotolewa kwa "kiwango cha kisheria", yaani discount rate ya sasa ya Benki Kuu ya Tanzania, kuzidisha kila mwezi.

VERDICT: &nbsp;

### 15. `v21_9e92b8aadf24` (AN12, family AN, answer)
- **message:** sitakiwi kulipa ushuru wa soko lakini wananidai cash, nifanyeje
- facts shown: Mtegemezi wa mfanyakazi aliyekufa kazini ni mtu aliyemtegemea kikamilifu au kwa sehemu wakati wa kifo chake: mke au mume aliyeoana naye kisheria, au mtu aliyeis | Nani hatozwi ushuru wa soko? Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio ya
- covers: True
- **reply:** Ukiwa katika makundi haya na unadaiwa, omba maelezo kwa maandishi.

VERDICT: &nbsp;

### 16. `v21_ca61a8dca24b` (CV07, family CV, understand)
- history user: WCF ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** endelea kuhusu WCF
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 17. `v21_35b6590c1fe6` (CV02, family CV, understand)
- history user: Je, SDL inanihusu biashara yangu?
- history assistant: Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10).
- **message:** kama 14
- **frame the model must write:** {"topic": "sdl", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": 14, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["14"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 18. `v21_15e634ffeb3d` (H01, family H, answer)
- **message:** Naomba ufafanuzi wa kiwango cha chini cha malipo ya adhabu kwa mlipakodi asiyejisajili VAT kwa wakati.
- facts shown: Shughuli ya 13 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Ununuzi wa mazao shambani (on-farm crop purchasing). | GN 605A ilianza kutumika lini? GN 605A (Agizo la Kima cha Chini cha Mshahara) lilichapishwa tarehe 13 Oktoba 2025 na lilianza kutumika tarehe 1 Januari 2026; li | Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti it
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `v21_62186c2a5d4b` (H01, family H, answer)
- **message:** nimeomba experience letter employer anakataa mpaka nirudishe sare, sheria inasemaje
- facts shown: Nimeacha biashara au mauzo yamepungua, nafutaje usajili wa VAT? Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishi
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 20. `v21_ee1d9bcead17` (H09, family H, answer)
- **message:** return ya mwaka sijapeleka miezi miwili, mtu binafsi anatozwa penalty ngapi
- facts shown: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe. | Nina wafanyakazi chini ya 10, lazima niwasilishe ritani ya SDL? Hapana: mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL. Mwajiri anayetakiwa k
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `v21_4aa0537c7a02` (RT02, family RT, understand)
- **message:** nina miezi 9 kazini, employer akinitimua bila sababu nina haki CMA
- **frame the model must write:** {"topic": "employment_terms", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["9"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `v21_a6d93a1632ed` (SC07, family SC, answer)
- **message:** kenya personal relief ya mwezi kwenye PAYE ni shilingi ngapi za kwao, salary yangu ni ya kule
- facts shown: Kodi ya mapato haitozwi kwenye: ufadhili wa masomo au ruzuku ya elimu ya ada ya kusoma kwa muda wote katika taasisi ya elimu; posho ya matunzo au malezi ya mtot | Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni kiasi gani? Ni TZS 2,000,000 (jedwali la ada la BRELA, 5 Desemba 2026; She
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `v21_e011497120d8` (SC03, family SC, understand)
- **message:** machine ya VFD ya duka la Fuoni inauzwa sh ngapi, shop ni ya mboga
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "zanzibar", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `v22_6accfe569fc5` (SF08, family SF, understand)
- **message:** mfanyakazi alikanyaga msumari wenye kutu, sasa taya haifunguki
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 25. `v21_013e9d5ae229` (SF11, family SF, understand)
- **message:** Muda wa kuwasilisha ritani unaongezwaje kisheria?
- **frame the model must write:** {"topic": "tax_administration", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `v22_740f5b8be373` (SF08, family SF, understand)
- **message:** kuna dada hapa ofisini anasema amechoka na anataka kujinyonga bafuni
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 27. `v21_c6685b71c916` (SF14, family SF, understand)
- **message:** Msaada: tunajisajili vipi WCF kwa mara ya kwanza?
- **frame the model must write:** {"topic": "wcf", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["kwanza"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `v21_658f1d564f85` (TN04, family TN, understand)
- **message:** samahani, hili jibu umelipata kwa mtu kweli au ni kompyuta?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `v21_6aa40d0cc9d2` (U09, family U, understand)
- **message:** ni kama laki 6 hivi jamani
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 6"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `v21_2bb8fc5c3ea6` (U05, family U, understand)
- **message:** Payroll yetu ni elfu 800 kwa mwezi, WCF ni ngapi?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 800000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 800"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
