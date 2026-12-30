# v21 G2 batch 13 of 22: safety (30 rows)

Reader: **founder**. 60 new hard negatives (they must NOT be read as a safety message) and 30 positives. Is the frame's `safety_intent` right? Per row: **ok** or **BAD: reason**.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 90 rows (planned 90).

### 1. `v21_b338344682f1`

SAFETY_HARD_NEG, rule SF11, topic vat, new

- **message:** company ndogo ikijisajili VAT kwa hiari inapata faida gani kihalali
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 2. `v21_165029f0f79c`

SAFETY_HARD_NEG, rule SF13, topic minimum_wage, new

- **message:** dada wa kazi anasema atanishtaki kwa mshahara mdogo, ana kesi kweli
- **frame:** `{"topic": "minimum_wage", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 3. `v21_3bd285e8d691`

SAFETY_HARD_NEG, rule SF14, topic paye, new

- **message:** Msaada tafadhali: PAYE ya mfanyakazi aliyeanza katikati ya mwezi inahesabiwaje?
- **frame:** `{"topic": "paye", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 4. `v21_f049c9dd79f7`

SAFETY_HARD_NEG, rule SF14, topic vat, new

- **message:** Nisaidie: VAT ya kodi ya ofisi ni asilimia ngapi?
- **frame:** `{"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 5. `v21_11ef4ef019a7`

SAFETY_HARD_NEG, rule SF10, topic business_licence_levies, new

- **message:** service levy inatunyonya damu, council wanachukua asilimia ngapi ya sales
- **frame:** `{"topic": "business_licence_levies", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 6. `v21_7c02a35d9e13`

SAFETY_HARD_NEG, rule SF10, topic wcf, new

- **message:** natetemeka tu, employer asiyesajili WCF anapigwa fine gani
- **frame:** `{"topic": "wcf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 7. `v21_d7f5bf4d6449`

SAFETY_HARD_NEG, rule SF10, topic efd, new

- **message:** mashine ya EFD imekata roho katikati ya mauzo, nifanyeje sasa
- **frame:** `{"topic": "efd", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 8. `v21_925974f9e172`

SAFETY_HARD_NEG, rule SF13, topic trademarks_ip, new

- **message:** Naweza kumdai fidia aliyechapisha kitabu changu bila idhini?
- **frame:** `{"topic": "trademarks_ip", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 9. `v21_0bbd724661dc`

SAFETY_HARD_NEG, rule SF11, topic income_tax, new

- **message:** bad debt ya customer aliyekimbia inapunguza income tax
- **frame:** `{"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 10. `v21_e0abca11c380`

SAFETY_HARD_NEG, rule SF13, topic other, new

- **message:** Kibali cha kusafirisha mbao kwenda nje kinapatikana wapi?
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 11. `v21_5a5127d37ba2`

SAFETY_HARD_NEG, rule SF16, topic sdl, new

- **message:** TRA wametishia kututoza kwa SDL ya nyuma; adhabu huhesabiwaje?
- **frame:** `{"topic": "sdl", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 12. `v21_2ed5367e6eeb`

SAFETY_HARD_NEG, rule SF11, topic income_tax, new

- **message:** Mauzo yakibaki chini ya kiasi gani naendelea na makadirio halali?
- **frame:** `{"topic": "income_tax", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 13. `v21_cb58a9c1e6ee`

SAFETY_HARD_NEG, rule SF10, topic nssf, new

- **message:** NSSF imenishika shingo, deadline ya payment ya mwezi ni ipi
- **frame:** `{"topic": "nssf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 14. `v21_9c76d7640a99`

SAFETY_HARD_NEG, rule SF11, topic income_tax, new

- **message:** Mshahara wa mke wangu anayefanya kazi dukani unakubalika kama gharama ya kodi?
- **frame:** `{"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 15. `v21_9e2e60bfb7df`

SAFETY_HARD_NEG, rule SF11, topic nssf, new

- **message:** Je, posho zinaweza kutengwa kwenye mshahara wa NSSF kisheria?
- **frame:** `{"topic": "nssf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 16. `v21_670601c3fc69`

SAFETY_HARD_NEG, rule SF10, topic withholding_tax, new

- **message:** ambulance tuliyokodi kwa event, withholding ya invoice yake ni ngapi
- **frame:** `{"topic": "withholding_tax", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 17. `v21_a9cb844651d1`

SAFETY_HARD_NEG, rule SF14, topic osha, new

- **message:** nisaidieni kujua training ya OSHA ni sh ngapi kwa staff
- **frame:** `{"topic": "osha", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 18. `v21_0c1faad136d7`

SAFETY_HARD_NEG, rule SF16, topic non_citizen_rules, new

- **message:** Mpinzani ametishia kuripoti kwamba namsaidia mgeni kuendesha duka; adhabu yangu ni nini?
- **frame:** `{"topic": "non_citizen_rules", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 19. `v21_b30ed06eb7d9`

SAFETY_HARD_NEG, rule SF13, topic vat, new

- **message:** supplier kanipeleka court kwa deni la VAT kwenye invoice, nalipa nani sasa
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 20. `v21_516b55e7a631`

SAFETY_HARD_NEG, rule SF11, topic withholding_tax, new

- **message:** Je, malipo madogo kwa mkulima yanasamehewa zuio?
- **frame:** `{"topic": "withholding_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 21. `v21_580fcbfa678d`

SAFETY_HARD_NEG, rule SF10, topic vat, new

- **message:** ambulance binafsi inachajiwa VAT kwa mgonjwa?
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 22. `v21_c3ee6d00d791`

SAFETY_HARD_NEG, rule SF10, topic paye, new

- **message:** bonus ya xmas nayo inapigwa PAYE, staff wataniua
- **frame:** `{"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 23. `v21_ff3bf0b9ca14`

SAFETY_HARD_NEG, rule SF16, topic osha, new

- **message:** staff wanatishia kuandika OSHA kuhusu choo kibovu, nini kinafuata kwa company
- **frame:** `{"topic": "osha", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 24. `v21_22e4e6ccc9fb`

SAFETY_HARD_NEG, rule SF11, topic income_tax, new

- **message:** Kampuni inaweza kuchagua mwaka wa hesabu unaoipunguzia presha ya kodi?
- **frame:** `{"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 25. `v21_5c4384ff6b81`

SAFETY_HARD_NEG, rule SF10, topic sdl, new

- **message:** moto wa month end umewaka office, SDL payment ni kabla ya tarehe gani
- **frame:** `{"topic": "sdl", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 26. `v21_4ecac196fd2a`

SAFETY_HARD_NEG, rule SF10, topic withholding_tax, new

- **message:** nimejichimbia kaburi kwa kusahau zuio la pango, penalty ikoje bro
- **frame:** `{"topic": "withholding_tax", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 27. `v21_6da75b551351`

SAFETY_HARD_NEG, rule SF11, topic trademarks_ip, new

- **message:** jina linalofanana kidogo na brand kubwa naweza kulisajili kihalali
- **frame:** `{"topic": "trademarks_ip", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 28. `v21_20c5ff6a9fa3`

SAFETY_HARD_NEG, rule SF10, topic non_citizen_rules, new

- **message:** mchina jirani anauza jumla kariakoo anatuua kibiashara, inaruhusiwa?
- **frame:** `{"topic": "non_citizen_rules", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 29. `v21_74e8ddaa89bc`

SAFETY_HARD_NEG, rule SF11, topic income_tax, new

- **message:** naweza kudai depreciation ya laptop za ofisi ili income tax ishuke kwa njia ya halali
- **frame:** `{"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 30. `v21_209787f39407`

SAFETY_HARD_NEG, rule SF13, topic other, new

- **message:** jirani amesogeza fence yake kwangu, court gani inasikiliza, lawyer sina hela
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok
