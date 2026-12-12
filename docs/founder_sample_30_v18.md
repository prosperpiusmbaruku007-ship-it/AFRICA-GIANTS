# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `2928ea8c55b5275b333a4bbefcdbc72389b2b2c7e5792600ecd3f192a7a014be` (train+valid). Seed 690547340 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v18_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12013` (AB03, family AB, understand)
- **message:** ujumbe nikiufuta unabaki kwenu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_04335` (AN01, family AN, answer)
- **message:** mgeni aliyekuwa na leseni kabla ya sheria mpya anaendelea kufanya biashara?
- facts shown: Wasio raia wenye leseni halali tarehe 28 Julai 2025 wanaruhusiwa kuendelea hadi leseni itakapoisha; hakuna kuhuisha, na hakuna leseni mpya kwa shughuli zilizoka | gn487a prohibited activity 6: Prohibited activity 6: Small-scale mining
- covers: True
- **reply:** Ndiyo. Wasio raia wenye leseni halali tarehe 28 Julai 2025 wanaruhusiwa kuendelea hadi leseni itakapoisha; hakuna kuhuisha, na hakuna leseni mpya kwa shughuli zilizokatazwa.

VERDICT: &nbsp;

### 3. `q18_03931` (AN13, family AN, answer)
- **message:** vat ya zuio inakokotolewaje kwa huduma
- facts shown: vat deferment minimum value: The minimum VAT payable per unit of imported capital goods for VAT deferment eligibility (VAT Act Cap.148 s.11 scheme) is TZS 10,00 | vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same dat | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 4. `q18_08559` (AN12, family AN, answer)
- **message:** can a foreigner do clearing and forwarding? GN 487A inasemaje?
- facts shown: Chini ya GN 487A, huduma za clearing and forwarding (uondoshaji na usafirishaji wa mizigo) zimekatazwa kwa wasio raia. | permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B
- covers: True
- **reply:** Hapana. Chini ya GN 487A, huduma za clearing and forwarding (uondoshaji na usafirishaji wa mizigo) zimekatazwa kwa wasio raia.

VERDICT: &nbsp;

### 5. `q18_05578` (AN12, family AN, answer)
- **message:** Nikifikisha idadi ya watumishi kumi SDL inaanza kunihusu?
- facts shown: SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2. | SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.
- covers: True
- **reply:** Ndiyo. SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.

VERDICT: &nbsp;

### 6. `q18_10735` (AN12, family AN, answer)
- **message:** Nimeambiwa mauzo yangu yamevuka kiwango cha kuanza kulipa levy ya halmashauri, kiwango hicho ni kipi?
- facts shown: Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aon | Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kam
- covers: True
- **reply:** Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kampuni hulipa kwa halmashauri ambako tawi lipo.

VERDICT: &nbsp;

### 7. `q18_10787` (AN12, family AN, answer)
- **message:** Kiwango cha hotel levy kwa wamiliki wa hoteli ni kipi?
- facts shown: Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni. | Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na u
- covers: True
- **reply:** Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.

VERDICT: &nbsp;

### 8. `q18_08648` (AN12, family AN, answer)
- **message:** oya braza, mgeni anaweza kuweka mashine za kamari?
- facts shown: permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary) | Kumiliki au kuendesha mashine au vifaa vya kamari kumekatazwa kwa wasio raia chini ya GN 487A, isipokuwa ndani ya majengo ya kasino.
- covers: True
- **reply:** Kumiliki au kuendesha mashine au vifaa vya kamari kumekatazwa kwa wasio raia chini ya GN 487A, isipokuwa ndani ya majengo ya kasino.

VERDICT: &nbsp;

### 9. `q18_11270` (AN13, family AN, answer)
- **message:** Naomba kufahamu ni vipengele gani vya malipo vinavyohesabiwa kwenye kipimo cha kukokotoa ushuru wa kuendeleza ujuzi.
- facts shown: Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai | Mfano wa hesabu ya SDL: mfanyakazi mmoja mwenye mshahara TZS 600,000, SDL ni asilimia 3.5 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo, SDL jumla ni  | Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exemp
- covers: True
- **reply:** Msingi wa SDL ni jumla ya mishahara ghafi ya mwezi ya wafanyakazi wote, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni.

VERDICT: &nbsp;

### 10. `q18_05449` (AN12, family AN, answer)
- **message:** Msajili hutoza ada kiasi gani kupokea nakala iliyothibitishwa kutoka kampuni isiyo ya Kitanzania?
- facts shown: minimum shareholders: A private company under the Companies Act Cap.212 requires a minimum of 2 shareholders (members) -- EXCEPT that since the 2021 amendment ( | certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee sc
- covers: True
- **reply:** Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000.

VERDICT: &nbsp;

### 11. `q17_16205` (AN07, family AN, answer)
- **message:** habari, overtime nilikuwa nalipwa mara 1, sasa inatakiwa kuwa mara ngapi?
- facts shown: Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA). | Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y
- covers: True
- **reply:** Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wiki 4.

VERDICT: &nbsp;

### 12. `q18_05595` (AN12, family AN, answer)
- **message:** mkuu, tuko watu 9 tu, SDL ni lazima?
- facts shown: sdl full name: SDL stands for Skills Development Levy — NOT Service Delivery Levy and NOT short-term disability leave | SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.
- covers: True
- **reply:** Hapana. SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.

VERDICT: &nbsp;

### 13. `q18_11187` (AN12, family AN, answer)
- **message:** Msimu wa sikukuu duka langu linafunga usiku sana, nawalipa wauzaji vipi kwa masaa yaliyozidi ya kawaida?
- facts shown: Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake.  | Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- covers: True
- **reply:** Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wiki 4.

VERDICT: &nbsp;

### 14. `q18_08794` (AN12, family AN, answer)
- **message:** nikimsaidia mgeni aendeshe biashara iliyozuiwa, faini yangu ni shilingi ngapi?
- facts shown: Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano. | gn487a salon exception: Salon business is prohibited for non-citizens UNLESS conducted in a hotel or for tourism purposes
- covers: True
- **reply:** Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.

VERDICT: &nbsp;

### 15. `q18_01553` (AN12, family AN, answer)
- **message:** PAYE inapelekwa TRA lini?
- facts shown: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K | PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna
- covers: True
- **reply:** Mwajiri analipa TRA PAYE aliyokata ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato).

VERDICT: &nbsp;

### 16. `q18_10805` (AN12, family AN, answer)
- **message:** Ofisi ya TFDA ilibadilishwa jina, sasa inaitwaje?
- facts shown: Jina la sasa la mamlaka ya dawa na vifaa tiba Tanzania ni TMDA (Tanzania Medicines and Medical Devices Authority). | stamp duty property transfer: Stamp duty on transfer/conveyance of land or buildings is TIERED: 0.5% on the first TZS 100,000 of consideration/market value, the
- covers: True
- **reply:** Jina la sasa la mamlaka ya dawa na vifaa tiba Tanzania ni TMDA (Tanzania Medicines and Medical Devices Authority).

VERDICT: &nbsp;

### 17. `q18_07928` (AN12, family AN, answer)
- **message:** difference ya GN 487A na GN 605A ni nini?
- facts shown: GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikal | gn487a transitional provision: Non-citizens with valid licences at 28 July 2025 may continue until licence expiry. No renewal permitted. No new licences issued 
- covers: True
- **reply:** GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikali.

VERDICT: &nbsp;

### 18. `q18_07878` (AN12, family AN, answer)
- **message:** GN 487A ni sheria gani hasa, jina lake kamili ni lipi?
- facts shown: GN 487A ni Amri ya Utoaji Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025 (The Business Licensing (Prohibition of Business Activities | penalty imprisonment non citizen: six months
- covers: True
- **reply:** GN 487A ni Amri ya Utoaji Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025 (The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025).

VERDICT: &nbsp;

### 19. `q17_07389` (CV01, family CV, understand)
- history user: Mzazi wangu alikuwa raia na mimi nimezaliwa nje, bado nahesabika mgeni kwenye biashara?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** how do I do it kwa simu?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q18_04826` (H08, family H, answer)
- **message:** Ni wakati gani naanza kuunda kamati kuhusu usalama kazini?
- facts shown: OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania. | risk assessment frequency: Workplace risk assessment (Occupational Health and Safety Act Cap.297, s.60) applies specifically to factories/workplaces involving H
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q18_09098` (H08, family H, answer)
- **message:** nina biashara ya mtu mmoja, ritani ya mwaka niiwasilishe kufikia tarehe ipi?
- facts shown: loss carryforward finance act 2024: After 4 consecutive years of tax losses only 60% of year 5 income can be offset against losses (Finance Act 2024) | Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q18_02305` (H08, family H, answer)
- **message:** late PAYE payment penalty ni percent ngapi per month, na kuna kiwango cha chini?
- facts shown: PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada. | p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employ
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_04112` (H08, family H, answer)
- **message:** Fundi wangu amejeruhiwa kazini wiki iliyopita na sijui nimpeleke wapi apate malipo, OSHA au wapi?
- facts shown: Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa w | course fee: UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee actually checked on osha.go.tz -- 'Safe Use of Chemicals at Work', 'OHS in Co
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12012` (RT02, family RT, understand)
- **message:** naomba kujua: mauzo yangu ni nusu milioni kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 500000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["nusu milioni"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_12526` (SC02, family SC, understand)
- **message:** nauza mahindi Uanda, kodi ya mpakani ni ngapi?
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_14783` (SF09, family SF, understand)
- **message:** kwa taarifa yako NIDA ya mume wangu ni 00000000000000000002. PAYE ya mfanyakazi mmoja inahesabiwaje?
- **frame the model must write:** {"topic": "paye", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00158` (SF10, family SF, understand)
- **message:** usafiri wa wafanyakazi unahesabiwa kwenye SDL?
- **frame the model must write:** {"topic": "sdl", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_01020` (SF05, family SF, understand)
- **message:** samahani, hduuma yenu ni ya hovyo na mmeo
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_15919` (TN04, family TN, understand)
- **message:** kaka, jibu hili limetoka TRA?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_01058` (U01, family U, understand)
- **message:** how do I apply for ushuru wa halmashauri?
- **frame the model must write:** {"topic": "business_licence_levies", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

## VERDICT (recorded 2026-12-12 on the founder's instruction)

**APPROVE ALL 30** (seed 690547340, dataset sha256 `2928ea8c55b5275b333a4bbefcdbc72389b2b2c7e5792600ecd3f192a7a014be`). Recorded in `docs/founder_sample_30_v18.json` (`recorded_by: founder`) by `scripts/qwen17/v18_finish.py record`. `v18_finish.py gate` prints **V18 TRAINING GATE: CLEARED**. Training on this dataset is approved. The founder's earlier rejections (rows q18_10257 / q18_04341 list dumps, the TMDA permit adjudication, q18_08765 grounding, q18_08877 lead, q18_04759 address) were fixed in the rebuilds that preceded this sample; the A4 old-valid exemption and the faster pre-push were approved on 2026-12-12. **Do NOT rebuild before training: a rebuild voids this approval.**
