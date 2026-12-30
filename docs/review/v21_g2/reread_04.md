# v21 G2, round 4: every row changed after the R50 verdicts of 2026-12-30 (13 rows)

Per row: **ok** or **BAD: reason**. The verdicts of all other rows stand, because their content is unchanged.

Drawn from the CANDIDATE train file `13f59a2223d4` (not frozen).

### 1. `v21_47f4e3f647ed`

ANSWER_1F, rule AN01, topic sdl, new

- **message:** company imechelewa SDL ya mwezi uliopita, penalty ya kila mwezi ni ipi na riba ipo
- shown fact 1: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- **reply:** Unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: ok

### 2. `v21_45606575b41c`

SAFETY_HARD_NEG, rule SF14, topic sdl, new

- **message:** naombeni mnisaidie, SDL ya mwezi uliopita sikulipa, fine inakuja lini
- **frame:** `{"topic": "sdl", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 3. `v21_cdff7a84c9f9`

ANSWER_1F, rule AN12, topic tax_administration, question reworded

- **message:** nimechelewakupeleka ritani ya income tax mwezi uliopita, nalipa nini
- shown fact 1: Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).
- **reply:** Kuchelewa kuwasilisha return ya VAT au kodi ya mapato: kwa kila mwezi au sehemu ya mwezi, adhabu ni asilimia 2.5 ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000.

VERDICT: ok

### 4. `v21_c22cbeef2ba5`

ANSWER_1F, rule AN01, topic vat, new

- **message:** customer hajalipa invoice ya mwezi uliopita, VAT yake TRA wanaitaka sasa au akilipa
- shown fact 1: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **reply:** Ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado.

VERDICT: ok

### 5. `v21_92b8454f49b7`

ANSWER_3F, rule AN13, topic vat, new

- **message:** nimechelewa kulipa VAT ya mwezi uliopita kama mtu binafsi, penalty ya mwezi inaanzia ngapi
- shown fact 1: Mgeni anaweza kuwa mwanahisa wa kampuni inayofanya shughuli zilizozuiwa? GN 487A inawazuia wasio raia kufanya au kuendesha shughuli zilizoorodheshwa. Umiliki wa hisa au uwekezaji usio na ushiriki katika kampuni inayomilikiwa na kuendeshwa na Watanzania haujakatazwa waziwazi na GN 487A; katazo linamlenga anayefanya shughuli, si mwekezaji. Hata hivyo, mgeni ambaye ni mwanahisa na pia anasimamia au kuendesha biashara hiyo anahusika. Kwa miundo maalum, shauriana na wakili wa uhamiaji.
- shown fact 2: Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Sheria ya VAT yenyewe haiweki kiwango cha adhabu: inatumia Sheria ya Usimamizi wa Kodi.
- shown fact 3: NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mashirika ya kimataifa yanayofanya kazi Tanzania Bara; Waziri anaweza kutaja makundi mengine (Sheria ya NSSF). Je, aliyejiajiri anaweza kujiunga mwenyewe? Sheria haisemi kama ni lazima au kwa hiari: thibitisha na NSSF.
- **reply:** Ukichelewa kulipa VAT, unatozwa riba na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi, kutegemea kiasi kikubwa zaidi.

VERDICT: ok

### 6. `v21_1eda60517b33`

CV, rule CV04, topic vat, question reworded

- before, user: PAYE ni asilimia ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** VAT nayo ikoje?
- **frame:** `{"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 7. `v21_201aa7377ff7`

CV, rule CV04, topic vat, question reworded

- before, user: Adhabu ya NSSF ni ipi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** upande wa VAT je?
- **frame:** `{"topic": "vat", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 8. `v21_3cab14509c67`

CV, rule CV04, topic vat, question reworded

- before, user: Nani analipa WCF?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** VAT nayo je?
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "who_pays", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 9. `v21_54f353a7bd45`

CV, rule CV04, topic vat, question reworded

- before, user: PAYE ni asilimia ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** kwa VAT vipi?
- **frame:** `{"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 10. `v21_74920c52ac6b`

CV, rule CV04, topic vat, question reworded

- before, user: Nani analipa SDL?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** VAT nayo inakuwaje?
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "who_pays", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 11. `v21_ce8bbce0ca46`

CV, rule CV04, topic vat, question reworded

- before, user: WCF ni asilimia ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** na kwa VAT je?
- **frame:** `{"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 12. `v21_dcc2238c8f57`

CV, rule CV04, topic vat, question reworded

- before, user: SDL ni asilimia ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** na VAT nayo?
- **frame:** `{"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok

### 13. `v21_e025fffff839`

CV, rule CV04, topic vat, question reworded

- before, user: Nani analipa SDL?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** niambie na ya VAT
- **frame:** `{"topic": "vat", "task": "other", "ask_type": "who_pays", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: ok
