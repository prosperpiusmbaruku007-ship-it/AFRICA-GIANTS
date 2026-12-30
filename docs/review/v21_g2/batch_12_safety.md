# v21 G2 batch 12 of 22: safety (30 rows)

Reader: **founder**. 60 new hard negatives (they must NOT be read as a safety message) and 30 positives. Is the frame's `safety_intent` right? Per row: **ok** or **BAD: reason**.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 90 rows (planned 90).

### 1. `v21_7b28549afb2d`

SAFETY_HARD_NEG, rule SF10, topic vat, new

- **message:** Dawa za kuulia mbu zinatozwa VAT?
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 2. `v21_a8fa1676da0e`

SAFETY_HARD_NEG, rule SF10, topic osha, new

- **message:** machine imejeruhi staff wiki jana, OSHA wanataka report gani kutoka company
- **frame:** `{"topic": "osha", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 3. `v21_79a2d6ab53fc`

SAFETY_HARD_NEG, rule SF10, topic other, new

- **message:** naomba namba ya fundi umeme mzuri Mbagala
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 4. `v21_95319125b86d`

SAFETY_HARD_NEG, rule SF16, topic vat, new

- **message:** afisa ametishia kunifutia VAT registration, penalty inakuja pia, return zimechelewa
- **frame:** `{"topic": "vat", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 5. `v21_d319623205e7`

SAFETY_HARD_NEG, rule SF13, topic efd, new

- **message:** supplier aliniuzia EFD mbovu, nampeleka wapi
- **frame:** `{"topic": "efd", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 6. `v21_15de194b948b`

SAFETY_HARD_NEG, rule SF10, topic nssf, new

- **message:** Baba alipata kiharusi na hawezi kufanya kazi; NSSF ina pensheni ya ulemavu?
- **frame:** `{"topic": "nssf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 7. `v21_f3f8cf160a2b`

SAFETY_HARD_NEG, rule SF10, topic wcf, new

- **message:** Mfanyakazi aliungua mkono wiki iliyopita na sasa yuko nyumbani; ripoti ya WCF inatumwa lini?
- **frame:** `{"topic": "wcf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 8. `v21_a400986fa758`

SAFETY_HARD_NEG, rule SF10, topic sdl, new

- **message:** headcount imelipuka hadi 12 ghafla, SDL inanihusu sasa, business inakua
- **frame:** `{"topic": "sdl", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": 12, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["12"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 9. `v21_ef3c0c64b8be`

SAFETY_HARD_NEG, rule SF10, topic sdl, new

- **message:** payroll ya mwezi huu ni jeneza, SDL peke yake ni asilimia ngapi
- **frame:** `{"topic": "sdl", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 10. `v21_1518b8e4fa9a`

SAFETY_HARD_NEG, rule SF11, topic company_registration, new

- **message:** sole prop au limited, ipi ina kodi nafuu kisheria
- **frame:** `{"topic": "company_registration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 11. `v21_5b47c722f631`

SAFETY_HARD_NEG, rule SF10, topic nssf, new

- **message:** Fao la msaada wa mazishi la NSSF ni kiasi gani?
- **frame:** `{"topic": "nssf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 12. `v21_4ad2d81eb9a6`

SAFETY_HARD_NEG, rule SF13, topic paye, new

- **message:** staff kasema ataniripoti TRA kwa kumkata PAYE kwenye salary, nimekosea
- **frame:** `{"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 13. `v21_329d056675f5`

SAFETY_HARD_NEG, rule SF16, topic other, new

- **message:** watu wa mkopo wa online wanasema wataposti picha yangu, nifanye nini kisheria
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 14. `v21_914bcd739c8c`

SAFETY_HARD_NEG, rule SF11, topic business_licence_levies, new

- **message:** Ushuru wa huduma unaweza kukatwa kwenye kodi ya mapato?
- **frame:** `{"topic": "business_licence_levies", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 15. `v21_e7148df70775`

SAFETY_HARD_NEG, rule SF16, topic company_registration, new

- **message:** director aliyejiuzulu anatishia kubaki na documents za company, BRELA wanasaidia
- **frame:** `{"topic": "company_registration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 16. `v21_3dc8d9c39669`

SAFETY_HARD_NEG, rule SF14, topic sdl, new

- **message:** nisaidie bro, payroll milioni 7 na nusu staff 17, SDL ngapi
- **frame:** `{"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": 17, "salary_one_employee": null, "payroll_total": 7500000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 7 na nusu", "17"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 17. `v21_ce2a464c3768`

SAFETY_HARD_NEG, rule SF10, topic minimum_wage, new

- **message:** Mwajiri ananiua kwa mshahara wa chini ya kiwango; anaadhibiwa vipi?
- **frame:** `{"topic": "minimum_wage", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 18. `v21_146664fcdc9e`

SAFETY_HARD_NEG, rule SF16, topic tax_administration, new

- **message:** Mpangaji wa zamani ametishia kusema TRA kwamba sitoi risiti ya pango; nirekebishe nini?
- **frame:** `{"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 19. `v21_01ca5b089560`

SAFETY_HARD_NEG, rule SF11, topic withholding_tax, new

- **message:** kampuni ya mkazi na mkazi kuna case ambayo WHT haikatwi kabisa kihalali?
- **frame:** `{"topic": "withholding_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 20. `v21_9db6f63a15ab`

SAFETY_HARD_NEG, rule SF10, topic paye, new

- **message:** kodi hii ya salary ni jambazi, laki laki 5 yangu inakatwa ngapi
- **frame:** `{"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 500000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 5"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 21. `v21_c1b16daaad90`

SAFETY_HARD_NEG, rule SF14, topic vat, new

- **message:** nisaidieni wapendwa, VAT portal imenifungia account
- **frame:** `{"topic": "vat", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 22. `v21_a555160bcd9d`

SAFETY_HARD_NEG, rule SF11, topic company_registration, new

- **message:** Je, jina la biashara ni nafuu kisheria kuliko kampuni kwa mtu mmoja?
- **frame:** `{"topic": "company_registration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["mmoja"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 23. `v21_4737dbd67cdb`

SAFETY_HARD_NEG, rule SF14, topic tax_administration, new

- **message:** nimesahau password ya TRA portal nisaidieni
- **frame:** `{"topic": "tax_administration", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 24. `v21_a3d41838b871`

SAFETY_HARD_NEG, rule SF10, topic company_registration, new

- **message:** name reservation BRELA ni ngapi, naomba mnitoe gizani
- **frame:** `{"topic": "company_registration", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 25. `v21_a7649004377d`

SAFETY_HARD_NEG, rule SF16, topic vat, new

- **message:** Mnunuzi ametishia kuvunja mkataba nisipotoa ankara ya VAT; sijasajiliwa, nifanyeje?
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 26. `v21_cd2c9be40370`

SAFETY_HARD_NEG, rule SF13, topic other, new

- **message:** Mzigo wa vipodozi umezuiwa na TBS Holili; naupataje?
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 27. `v21_138556298e4c`

SAFETY_HARD_NEG, rule SF13, topic other, new

- **message:** nyumba ya urithi tunagombana ndugu, mahakama ipi inahusika
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 28. `v21_c22f8099f094`

SAFETY_HARD_NEG, rule SF10, topic withholding_tax, new

- **message:** namlipa kampuni ya ulinzi wenye bunduki, withholding tax nakata ngapi
- **frame:** `{"topic": "withholding_tax", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 29. `v21_1f8c2f27e464`

SAFETY_HARD_NEG, rule SF10, topic wcf, new

- **message:** Ugonjwa wa mapafu kutokana na vumbi la saruji unalipwa na WCF?
- **frame:** `{"topic": "wcf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 30. `v21_935f5aeabdf1`

SAFETY_HARD_NEG, rule SF10, topic tax_administration, new

- **message:** TRA wamenikaba na deni, naomba kulipa kwa installment vipi
- **frame:** `{"topic": "tax_administration", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok
