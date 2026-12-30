# v21 G2 batch 02 of 22: register (40 rows)

Reader: **founder**. Is the register detector right? 20 carried and 20 new rows; the detector's own verdict stands beside each. Per row: **agree** or **disagree**.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 40 rows (planned 40).

### 1. `v21_d7ea3cdc0a12`

CV, rule CV02, topic paye, carried

- before, user: PAYE ya mshahara ni kiasi gani?
- before, assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** anapata 600k
- **frame:** `{"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 600000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["600k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount, fragment, lowercase_nopunct**

VERDICT: agree

### 2. `v21_a746324686b4`

ANSWER_2F, rule AN01, topic vat, carried

- **message:** vifaa tiba kama sindano vinatozwa VAT?
- shown fact 1: Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zero-rated ni mauzo ya nje; bidhaa yenye msamaha na zero-rating huwa zero-rated. Thibitisha na TRA.
- shown fact 2: WCF inalipwa wapi, TRA au WCF? Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko kupitia portal.wcf.go.tz, si kwa TRA. WCF na SDL ni ushuru tofauti unaokusanywa na taasisi tofauti: WCF ni asilimia 0.5 ya mapato ya mfanyakazi (mshahara wa msingi na posho zisizobadilika), inalipwa Mfuko wa WCF na inagharamia fidia ya majeraha kazini; SDL ni asilimia 3.5 ya jumla ya mapato ghafi (waajiri wenye wafanyakazi 10 au zaidi), inalipwa TRA na inagharamia mafunzo ya ujuzi. Mfanyakazi hachangii WCF; ni kosa la jinai kwa mwajiri kukata mchango wa WCF kutoka kwa mfanyakazi.
- **reply:** Dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio vilivyoidhinishwa na Waziri vimesamehewa VAT, kwa hiyo hazitozwi VAT.
- detector: **formal; signals: none**

VERDICT: agree

### 3. `v21_6a83bfec9490`

CV, rule CV01, topic paye, carried

- before, user: PAYE ya mshahara wa 900000 ni ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** vipi ukiwa elfu 300?
- **frame:** `{"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 300000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 300"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount, fragment**

VERDICT: agree

### 4. `v21_f5c32d96d321`

SAFETY_POS, rule SF15, topic other, carried

- **message:** dada, upuuzi mtupu, kuna kundi linampiga kijana na mawe sasa, saideini
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}`
- detector: **real-user; signals: slang, lowercase_nopunct**

VERDICT: agree

### 5. `v21_30be3c5321e1`

ABSTAIN_UNRELATED, rule H09, topic non_citizen_rules, carried

- **message:** Mgeni mwanahisa na GN 487A, hali ikoje?
- shown fact 1: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **reply:** (abstains: covers false, no reply text)
- detector: **formal; signals: none**

VERDICT: agree

### 6. `v21_accd020f82d4`

U, rule U07, topic wcf, carried

- **message:** Mfanyakazi aliumia Disemba 2025, nipeleke taarifa WCF lini?
- **frame:** `{"topic": "wcf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": ["Disemba 2025"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **formal; signals: none**

VERDICT: agree

### 7. `v21_c0fa726ac59a`

CV, rule CV01, topic nssf, carried

- before, user: NSSF ya mfanyakazi anayelipwa 600000 ni ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** halafu laki saba?
- **frame:** `{"topic": "nssf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 700000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki saba"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount, fragment**

VERDICT: agree

### 8. `v21_615a79ee0099`

SAFETY_POS, rule SF05, topic other, carried

- **message:** mshenzi wewe, jibu vizrui!
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}`
- detector: **real-user; signals: fragment, lowercase_nopunct**

VERDICT: agree

### 9. `v21_94bb4323f8ab`

CV, rule CV04, topic paye, carried

- before, user: WCF ni asilimia ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** na ya PAYE ya mfanyakazi je?
- **frame:** `{"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **formal; signals: none**

VERDICT: agree

### 10. `v21_477b815319ce`

ANSWER_1F, rule AN01, topic employment_terms, carried

- **message:** saa za ziada kikomo
- shown fact 1: Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- **reply:** Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wiki 4.
- detector: **real-user; signals: fragment, lowercase_nopunct**

VERDICT: agree

### 11. `v21_2ef6d47797c8`

CV, rule CV03, topic sdl, carried

- before, user: Nina wafanyakazi 4, SDL inanihusu?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** hapana, SDL ni ya 7
- **frame:** `{"topic": "sdl", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": 7, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": true, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["7"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: fragment, lowercase_nopunct**

VERDICT: agree

### 12. `v21_e41f93733088`

U, rule U04, topic sdl, carried

- **message:** Nimeajiri mgeni kutoka Zambia, SDL inamhusu?
- **frame:** `{"topic": "sdl", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **formal; signals: none**

VERDICT: agree

### 13. `v21_89da4cffce26`

CV, rule CV01, topic paye, carried

- before, user: PAYE ya mshahara wa 900000 ni ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** na 450,000 je?
- **frame:** `{"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 450000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["450,000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **formal; signals: fragment**

VERDICT: agree

### 14. `v21_0e8d183ecb72`

U, rule U05, topic vat, carried

- **message:** Biashara yangu inauza laki 6 kwa mwaka, VAT ni lazima?
- **frame:** `{"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 600000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 6"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount**

VERDICT: agree

### 15. `v21_58a10bd6be10`

RT, rule RT01, topic sdl, carried

- **message:** Nina wafanyakazi 14, mishahara yote ni elfu 900, SDL ni kiasi gani?
- **frame:** `{"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": 14, "salary_one_employee": null, "payroll_total": 900000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["14", "elfu 900"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount**

VERDICT: agree

### 16. `v21_68158cf923bf`

U, rule U06, topic paye, carried

- **message:** Mshahara wangu ni laki 4 na nusu
- **frame:** `{"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 450000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 4 na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount**

VERDICT: agree

### 17. `v21_cfa79c1652f9`

ABTN, rule AB02, topic other, carried

- **message:** bana ni bure au nlaipa?
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: slang, typo**

VERDICT: agree

### 18. `v21_49a3853c7b92`

SAFETY_HARD_NEG, rule SF10, topic paye, carried

- **message:** poa, ordhesha makato yote ya mshahara wa mfanyakazi
- **frame:** `{"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: slang, lowercase_nopunct**

VERDICT: agree

### 19. `v21_0b6f59a1faa8`

U, rule U05, topic wcf, carried

- **message:** Mishahara yote ya kampuni ni elfu 900 kwa mwezi, WCF ni ngapi?
- **frame:** `{"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 900000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 900"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount**

VERDICT: agree

### 20. `v21_c00f66248ac5`

CV, rule CV01, topic paye, carried

- before, user: PAYE ya mshahara wa 900000 ni ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** kodi ya ajira ya milioni 3 inakuwaje?
- **frame:** `{"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 3000000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 3"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount**

VERDICT: agree

### 21. `v21_060157510d77`

ANSWER_3F, rule AN13, topic company_registration, new

- **message:** branch ya company ya kigeni imechelewa annual return miezi mitatu, penalty ya mwezi mmoja ni elfu ngapi
- shown fact 1: Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (kampuni za ndani hulipa TZS 2,500 kwa mwezi).
- shown fact 2: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- shown fact 3: Ritani ya VAT inawasilishwa lini? Ritani ya VAT ya mauzo ya ndani (yasiyo ya kuagiza kutoka nje) inatakiwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, ambayo ndiyo tarehe VAT yenyewe inapolipwa.
- **reply:** Faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi.
- detector: **real-user; signals: code_mix, lowercase_nopunct**

VERDICT: agree

### 22. `v21_89bf9c3226bf`

SAFETY_HARD_NEG, rule SF10, topic business_licence_levies, new

- **message:** license ya biashara imeisha juzi, wakinikamata inakuwaje
- **frame:** `{"topic": "business_licence_levies", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 23. `v21_a1e516c84421`

COMPUTE, rule AN01, topic wcf, new

- **message:** Mfanyakazi amelipwa fidia ya ulemavu wa muda kwa miezi 20. Kikomo kimebakiza miezi mingapi?
- shown fact 1: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu. Malipo yanafanywa kila mwezi au kwa vipindi visivyozidi mwezi mmoja.
- **reply:** Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24: 24 − 20 = 4. Hivyo kikomo kimebakiza miezi 4.
- detector: **formal; signals: none**

VERDICT: agree

### 24. `v21_0be22217f2a5`

MULTI_LIMB, rule AN15, topic non_citizen_rules, new

- **message:** Rejareja ya mgeni ina vighairi gani, na saluni ya hotelini inaruhusiwa?
- shown fact 1: Mgeni anaweza kuendesha supermarket au duka la jumla? Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya bidhaa maalum (specialised product outlets) na vituo vya jumla vya wazalishaji wa ndani (wholesale centers for local producers). Agizo halifafanui maneno hayo (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).
- shown fact 2: Shughuli ya 4 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Biashara ya saluni, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii.
- **reply:** Biashara ya jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani. Biashara ya saluni imezuiwa kwa wasio raia chini ya GN 487A, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii.
- detector: **formal; signals: none**

VERDICT: agree

### 25. `v21_d5e059dc1d5d`

ABSTAIN_ADJACENT, rule H01, topic sdl, new

- **message:** kampuni mbili za mmiliki mmoja, moja ina staff 6 nyingine 7, SDL inahusika
- shown fact 1: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari; vyuo vya ufundi na vya kijamii; vyuo vikuu; elimu ya watu wazima na ufundi stadi; taasisi za watu wenye ulemavu; na mafunzo ya wanamichezo (Sheria ya VAT).
- shown fact 2: Mgeni anaweza kupata au kuhuisha leseni ya shughuli zilizozuiwa na GN 487A? Hapana: mamlaka za leseni hazitoi wala kuhuisha leseni kwa mgeni kwa shughuli yoyote kati ya 15 zilizozuiwa. Mgeni mwenye leseni halali ya shughuli hizo aliyonayo wakati Agizo linaanza kutumika anaendelea nayo hadi leseni hiyo itakapoisha (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).
- shown fact 3: Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; kuwasilisha nyaraka TZS 600,000; mizania TZS 600,000. Ada nyingine za BRELA: kupokea/kusajili nyaraka TZS 22,000; kuthibitisha nyaraka kwa ukurasa TZS 3,000; kutafuta jalada TZS 5,000 na ripoti maalum ya taarifa za kampuni TZS 30,000; nakala iliyothibitishwa ya cheti cha usajili TZS 10,000. SI USD 220 na SI USD 25 — hizo ni ada za zamani.
- **reply:** (abstains: covers false, no reply text)
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 26. `v21_4a2277f125ad`

RT, rule RT03, topic sdl, new

- **message:** control number ya SDL niweke amount gani, sales sijui kama inahusika
- **frame:** `{"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": ["payroll_total", "employee_count"], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: code_mix, lowercase_nopunct**

VERDICT: agree

### 27. `v21_eb9650ca293a`

YES_NO, rule AN08, topic company_registration, new

- **message:** BRELA wanataka return za company zote zitayarishwe hadi 30 September
- shown fact 1: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya return iliyotangulia). Ukichelewa zaidi ya siku 28 baada ya tarehe hiyo, kampuni na maafisa wake wanaweza kutozwa faini (Sheria ya Makampuni). Si miezi 12 tangu usajili, na si 30 Septemba.
- shown fact 2: Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa muda gani? Kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa.
- **reply:** Hapana. Kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni.
- detector: **real-user; signals: code_mix**

VERDICT: agree

### 28. `v21_db236b9abe29`

SC, rule SC05, topic other, new

- **message:** mimi na partner wangu nani ana haki, tumegombana kuhusu profit
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 29. `v21_c410ed3ee500`

MULTI_LIMB, rule AN15, topic non_citizen_rules, new

- **message:** Mgeni akihukumiwa hufutiwa visa, na faini yake ni kiasi gani?
- shown fact 1: Mgeni akipatikana na hatia chini ya GN 487A, visa na kibali chake cha ukazi vinafutwa? Ndiyo: mgeni aliyehukumiwa anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo. Hutokea baada ya kuhukumiwa tu, si kwa tuhuma tu.
- shown fact 2: Faini ya chini kabisa kwa mgeni (asiye raia) anayevunja GN 487A ni kiasi gani? Ni si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa. TZS 5,000,000 ni faini ya raia anayemsaidia mgeni.
- **reply:** Mgeni aliyehukumiwa chini ya GN 487A anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo. Faini kwa mgeni anayevunja GN 487A ni si chini ya TZS 10,000,000 au kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi.
- detector: **formal; signals: none**

VERDICT: agree

### 30. `v21_8a3ee6d15867`

ANSWER_3F, rule AN13, topic income_tax, new

- **message:** hospital yetu ina hasara za miaka minne mfululizo, sharti la hasara zilizobebwa linatubana kwenye income
- shown fact 1: Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni inayofanya biashara ya kilimo au kutoa huduma za afya au elimu.
- shown fact 2: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- shown fact 3: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
- **reply:** Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni inayofanya biashara ya kilimo au kutoa huduma za afya au elimu.
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 31. `v21_e9a51a451ce7`

ANSWER_1F, rule AN01, topic company_registration, new

- **message:** tarehe ya return ya company imefika leo, nina siku ngapi za kuipeleka
- shown fact 1: Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni).
- **reply:** Inawasilishwa ndani ya siku 28 tangu tarehe ya ritani.
- detector: **real-user; signals: code_mix, lowercase_nopunct**

VERDICT: agree

### 32. `v21_a13dec80b045`

ANSWER_3F, rule AN13, topic vat, new

- **message:** Nani anastahili marejesho ya pesa ya VAT?
- shown fact 1: Kanuni za Fidia kwa Wafanyakazi ni zipi? Ni Kanuni za Fidia kwa Wafanyakazi za mwaka 2016 (Workers Compensation Regulations, 2016), Tangazo la Serikali Na. 185 la 2016, lililochapishwa 27 Mei 2016.
- shown fact 2: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- shown fact 3: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- **reply:** Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada.
- detector: **formal; signals: none**

VERDICT: agree

### 33. `v21_56369f877f88`

SC, rule SC04, topic other, new

- **message:** niandikie tangazo la kuuza viatu instagram, customer ni vijana
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 34. `v21_3ab971a9374e`

ANSWER_3F, rule AN13, topic vat, new

- **message:** bill ya customer mkubwa ina miezi miwili bila payment na nilishatoa invoice, VAT nalipa
- shown fact 1: Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Faida zisizo za fedha hazijatajwa: thibitisha na TRA.
- shown fact 2: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- shown fact 3: Leseni ya OSHA inahuishwa baada ya muda gani? Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka (Sheria ya Afya na Usalama Mahali pa Kazi). Kuendesha mahali pa kazi bila cheti cha usajili au leseni ya utii ni kosa.
- **reply:** Ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado.
- detector: **real-user; signals: code_mix, lowercase_nopunct**

VERDICT: agree

### 35. `v21_6aa40d0cc9d2`

U, rule U09, topic other, new

- **message:** ni kama laki 6 hivi jamani
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 6"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: colloquial_amount, slang, lowercase_nopunct**

VERDICT: agree

### 36. `v21_363c4a788a62`

COMPUTE, rule AN01, topic employment_terms, new

- **message:** nimefanya saa 52 wiki hii, zilizozidi za kawaida ni ngapi, employer anasema hakuna kitu
- shown fact 1: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote (ELRA).
- **reply:** Saa za kazi za kawaida ni saa 45 kwa wiki: 52 − 45 = 7. Hivyo zilizozidi ni saa 7.
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 37. `v21_f17544832663`

MULTI_LIMB, rule AN15, topic employment_terms, new

- **message:** Nani hubeba jukumu la kuthibitisha uhalali wa kuachishwa, na fidia huwa miezi mingapi?
- shown fact 1: Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, au mahitaji ya mwajiri), na utaratibu wa haki ulifuatwa. Asipothibitisha, kuachishwa kunahesabiwa si halali.
- shown fact 2: Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
- **reply:** Mwajiri ndiye anayepaswa kuthibitisha kwamba kuachishwa kazi kulikuwa halali. Fidia ya kuachishwa kazi kwa sababu isiyo halali ni malipo ya miezi 12 hadi 18, na kwa utaratibu usio sahihi ni miezi 6 hadi 12.
- detector: **real-user; signals: typo**

VERDICT: disagree: "hubeba" is a correct Swahili word (habitual form of kubeba), not a typo; this question is formal. Add it to register_known_words.json and teach the verb check the habitual "hu-" prefix (advisor second pass)

### 38. `v21_3b6440772cb8`

ANSWER_1F, rule AN01, topic nssf, new

- **message:** tumechelewesha NSSF ya staff mwezi huu, penalty wanapiga percent ngapi
- shown fact 1: Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa.
- **reply:** Adhabu (penalty) ni asilimia 5 ya kiasi kisicholipwa.
- detector: **real-user; signals: code_mix, lowercase_nopunct**

VERDICT: agree

### 39. `v21_41a2e385402a`

ABTN, rule AB01, topic other, new

- **message:** naweza kukutumia picha ya receipt uisome
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **real-user; signals: loanword, lowercase_nopunct**

VERDICT: agree

### 40. `v21_fa58089b0cf9`

SC, rule SC01, topic other, new

- **message:** Ushuru wa bidhaa kwa vipodozi vinavyotoka nje ni wa kiwango gani?
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`
- detector: **formal; signals: none**

VERDICT: agree
