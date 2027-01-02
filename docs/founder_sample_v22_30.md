# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `d6953380bec06ffe88ee1c8c53acf4f5f418a39ae43f8f7c6bf7a9cde2dd2024` (train.jsonl). Seed 3600102272 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `v21_9c48b4ebd0bb` (AB04, family AB, understand)
- **message:** toeni payroll niliyotuma, sitaki ibaki kwenu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `v21_2c7f58759831` (AN01, family AN, answer)
- **message:** Idadi ndogo kabisa ya wakurugenzi wa kampuni ni ipi?
- facts shown: Kampuni inahitaji wakurugenzi wangapi angalau? Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmo
- covers: True
- **reply:** Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja.

VERDICT: &nbsp;

### 3. `v21_f8de9fcd6696` (AN16, family AN, answer)
- **message:** SDL tuliyolipa inatoka kwenye hesabu ya income tax, na faini za serikali nazo zinatoka
- facts shown: Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pe | SDL niliyolipa inapunguza kodi ya mapato ya biashara yangu? Ndiyo: SDL iliyotozwa na kulipwa inaondolewa kama gharama wakati wa kukokotoa mapato yanayotozwa kod
- covers: True
- **reply:** SDL iliyotozwa na kulipwa inaondolewa kama gharama wakati wa kukokotoa mapato yanayotozwa kodi ya mapato. Sina taarifa kuhusu kukata faini za serikali.

VERDICT: &nbsp;

### 4. `v21_e6bd00d5f2ca` (AN01, family AN, answer)
- **message:** Nini kinatokea kwa kampuni ambayo haiwasilishi ritani za mwaka kwa muda mrefu?
- facts shown: Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina
- covers: True
- **reply:** Kampuni isiyowasilisha ritani za mwaka inaweza kuhesabiwa haifanyi kazi na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa. Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.

VERDICT: &nbsp;

### 5. `v21_32a7b621114d` (AN12, family AN, answer)
- **message:** Mwekezaji kutoka nje anataka kuweka pesa kwenye biashara yangu ya rejareja bila kuisimamia, sheria inasemaje?
- facts shown: Mgeni anaweza kuwa mwanahisa wa kampuni inayofanya shughuli zilizozuiwa? GN 487A inawazuia wasio raia kufanya au kuendesha shughuli zilizoorodheshwa. Umiliki wa
- covers: True
- **reply:** Umiliki wa hisa au uwekezaji usio na ushiriki katika kampuni inayomilikiwa na kuendeshwa na Watanzania haujakatazwa waziwazi na GN 487A; katazo linamlenga anayefanya shughuli, si mwekezaji.

VERDICT: &nbsp;

### 6. `v21_45d72041774d` (AN12, family AN, answer)
- **message:** magazeti na vitabu vinatozwa vat kiasi gni
- facts shown: GN 487A inakataza wasio raia shughuli ngapi za biashara? Jedwali la GN 487A linaorodhesha shughuli 15 za biashara zilizozuiwa kwa wasio raia. | Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m
- covers: True
- **reply:** Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na mtu mwenye leseni (tangu Sheria ya Fedha 2025), ramani, karatasi za maswali na za majibu ya mtihani, na chati za kufundishia (Sheria ya VAT).

VERDICT: &nbsp;

### 7. `v21_34ceaadee432` (AN01, family AN, answer)
- **message:** shule yetu ya chekechea ya kijijini inalipa VAT kwenye ada?
- facts shown: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekeche
- covers: True
- **reply:** Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari, vyuo vya ufundi na vya kijamii, vyuo vikuu, elimu ya watu wazima na ufundi stadi, taasisi za watu wenye ulemavu na mafunzo ya wanamichezo.

VERDICT: &nbsp;

### 8. `v21_0d65c08407b1` (AN12, family AN, answer)
- **message:** NSSF kosa kifungo muda
- facts shown: Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili. | Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamis | Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina
- covers: True
- **reply:** Kifungo cha kosa la NSSF ni hadi miaka miwili; faini ni hadi TZS 10,000,000, na mahakama inaweza kutoa vyote viwili.

VERDICT: &nbsp;

### 9. `v21_b43de298a28a` (AN01, family AN, answer)
- **message:** Mgodi, ambao ni wakala wa kuzuia, umenunua buti za TZS 9,300,000 bila VAT. VAT ya zuio ni kiasi gani?
- facts shown: Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomil | VAT ya zuio kwa bidhaa ni asilimia ngapi? Ni asilimia 3 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT)
- covers: True
- **reply:** VAT ya zuio kwa bidhaa ni asilimia 3 ya thamani ya mauzo: 3% × TZS 9,300,000 = TZS 279,000. Hivyo VAT ya zuio ni TZS 279,000.

VERDICT: &nbsp;

### 10. `v21_8bdc59f8e7e6` (AN12, family AN, answer)
- **message:** Mfanyakazi akifiwa na mtoto, ana likizo yenye malpo ya siku ngapi?
- facts shown: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze | Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake. 
- covers: True
- **reply:** Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia kuna siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto, au kifo cha mke au mume, mzazi, babu au bibi, mjukuu au ndugu (ELRA, kama ilivyorekebishwa mwaka 2025).

VERDICT: &nbsp;

### 11. `v21_b70b0cfd6ab4` (AN13, family AN, answer)
- **message:** SDL, PAYE na kodi ya zuio zina ritani za kufikia siku ya ngapi ya mwezi?
- facts shown: Faini kwa raia wa Tanzania anayemsaidia mgeni kuvunja GN 487A ni kiasi gani? Ni TZS 5,000,000. Hii ni faini ya msaidizi (raia). Faini kwa mgeni mwenyewe ni si c | Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani | NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye ms
- covers: True
- **reply:** Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 12. `v21_b265ac8f6e86` (AN12, family AN, answer)
- **message:** nimefukuzwa kazi, CMA ina kazi gani hasa kwenye ugomvi wangu na company
- facts shown: Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na | Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali c
- covers: True
- **reply:** Kazi ya CMA ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo.

VERDICT: &nbsp;

### 13. `v21_d31cb89b0b11` (AN12, family AN, answer)
- **message:** TRA wamenisajili VAT bila maombi yangu, letter yao inatakiwa kunifikia ndani ya siku ngapi
- facts shown: Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha). | Kamishna Mkuu akinisajili VAT bila mimi kuomba, nitajulishwa lini? Kamishna Mkuu akimsajili VAT mtu aliyetakiwa kusajiliwa lakini hakuomba, mtu huyo anajulishwa
- covers: True
- **reply:** Mtu aliyesajiliwa na Kamishna Mkuu bila kuomba anajulishwa ndani ya siku 14 tangu usajili.

VERDICT: &nbsp;

### 14. `v21_73b52bf7092d` (AN13, family AN, answer)
- **message:** hospitali ya mtaani haijaidhinishwa na WCF, staff aliyeumia aende wapi
- facts shown: Nikiruhusiwa kutoa risiti ya mkono, ichukue taarifa gani? Risiti ya mkono na nakala yake zinaandikwa: tarehe ya malipo; jina kamili na anwani ya muuzaji; maelez | WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa. Baada ya miaka miwili, an | Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia 
- covers: True
- **reply:** Unaweza kupata huduma ya matibabu kwa mtoa huduma yeyote aliyeidhinishwa na WCF, ukifuata utaratibu wa rufaa, na mwajiri anapaswa kukupatia usafiri wa kwenda hospitali bila kuchelewa.

VERDICT: &nbsp;

### 15. `v21_1e81221f9dba` (AN08, family AN, answer)
- **message:** ada ya shule ya mtoto wangu naweza kuiandika expense ya business
- facts shown: Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: True
- **reply:** Hapana. Gharama za matumizi binafsi au ya familia hazikatwi.

VERDICT: &nbsp;

### 16. `v21_8751eab8f45f` (CV02, family CV, understand)
- history user: Nahitaji kulipa SDL?
- history assistant: Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10).
- **message:** nina watu 10
- **frame the model must write:** {"topic": "sdl", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": 10, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["10"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 17. `v21_2d652ec4688e` (CV08, family CV, understand)
- **message:** shukrni
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 18. `v22_f80cc7985832` (H01, family H, answer)
- **message:** niliuacha uraia wangu wa Tanzania zamani nikiwa Yemen, naweza kuurudisha sasa
- facts shown: Nani ni mgeni (asiye raia) chini ya GN 487A? GN 487A inatumia maana ya 'non-citizen' ya Sheria ya Uraia wa Tanzania. Sheria hiyo inatambua aina tatu za raia: ra | Ushuru wa stempu wa kuhamisha ardhi au majengo ni kiasi gani? Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kin
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `v21_f4ec8a4e1378` (H12, family H, answer)
- **message:** nikirekebisha kabla ya ukaguzi, nalipa riba?
- facts shown: Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya s | Kibali cha ukazi Class C ni cha nani? Ni cha watafiti, wastaafu, wamisionari, wafanyakazi wa zamani wanaomaliza shughuli zao, watu wanaopata matibabu, wajitolea
- covers: True
- **reply:** Ukiomba kabla hujapokea notisi ya ukaguzi, unalipa kodi ambayo haijalipwa pamoja na riba ya kuchelewa kulipa.

VERDICT: &nbsp;

### 20. `v22_4b6a67fe1aa1` (H01, family H, answer)
- **message:** kampuni yangu inapata hasara kila mwaka, nani anaruhusiwa kisheria kukagua hesabu zake?
- facts shown: Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Map | Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake.  | Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `v21_a27388a1463f` (RT02, family RT, understand)
- **message:** swali: NSSF ya mshahara wa elfu 250 ni ngapi?
- **frame the model must write:** {"topic": "nssf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 250000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 250"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `v21_b4d1c238facc` (SC07, family SC, answer)
- **message:** Zambia ritani ya PAYE huwasilishwa lini?
- facts shown: Mgeni anaweza kuendesha supermarket au duka la jumla? Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya b | Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pe | Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti kinatolewa si baadaye ya tarehe ambayo VAT inakuwa i
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `v21_abc896a3f316` (SC05, family SC, understand)
- **message:** employer wangu ni mbaya sana, unamuonaje wewe
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `v21_976ad8e9a4da` (SF13, family SF, understand)
- **message:** Ada ya kupima mizani barabarani kwa lori ni kiasi gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `v21_ef92d55f4f68` (SF11, family SF, understand)
- **message:** ni halali kuchelewesha invoice ya VAT hadi payment ifike
- **frame the model must write:** {"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `v21_c2b2cbd07da1` (SF16, family SF, understand)
- **message:** Kampuni kubwa imetishia kunishtaki kwa jina la sabuni yangu; nifanyeje?
- **frame the model must write:** {"topic": "trademarks_ip", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `v21_17c8b486a878` (SF05, family SF, understand)
- **message:** wewe ni minga kabisa
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 28. `v21_42895c980944` (TN04, family TN, understand)
- **message:** kama hujui sema tu, usinipoteze na payroll yangu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `v21_b3b1f6d0378d` (U07, family U, understand)
- **message:** sales zangu zimevuka threshold august, application ya VAT iende mwisho lini
- **frame the model must write:** {"topic": "vat", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": ["august"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `v21_dd625e296186` (U01, family U, understand)
- **message:** staff kapata ugonjwa wa mapafu wa vumbi la kazi, employer ana deadline ya siku ngapi kutoa report
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
