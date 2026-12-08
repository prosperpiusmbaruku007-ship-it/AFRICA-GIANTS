# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `96b10d297001a8d87630f2f7c04f4798d7fa39c38e3c230199efc6eae73503e3` (train+valid). Seed 2528185641 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13292` (AB04, family AB, understand)
- **message:** poa, nikitaka kuacha kutumia huduma nafanyaje?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_06417` (AN01, family AN, answer)
- **message:** kampuni yetu ya wageni inataka kununua mazao moja kwa moja mashambani, tunaruhusiwa?
- facts shown: penalty imprisonment non citizen: six months null | gn487a prohibited activity 13: Prohibited activity 13: On-farm crop purchasing operations
- covers: True
- **reply:** Hapana. Ununuzi wa mazao shambani umekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 3. `q17_07011` (AN01, family AN, answer)
- **message:** Mfanyakazi aliyeajiriwa kwa muda mfupi anastahili likizo yenye malipo kuanzia lini?
- facts shown: Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms
- covers: True
- **reply:** Mfanyakazi mwenye huduma ya chini ya miezi 6 kwa mwajiri hana haki ya likizo yenye malipo, isipokuwa mfanyakazi wa msimu ana haki; aliyefanya kazi kwa mwajiri yuleyule zaidi ya mara moja kwa mwaka na jumla ya muda ikazidi miezi 6 pia ana haki.

VERDICT: &nbsp;

### 4. `q17_03756` (AN01, family AN, answer)
- **message:** karatasi ya kodi ya mwaka lini?
- facts shown: paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b)) | Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5)
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.

VERDICT: &nbsp;

### 5. `q17_05909` (AN01, family AN, answer)
- **message:** NSSF adhabu kila mwezi
- facts shown: unpaid contribution penalty frequency: each month or a part of a month null
- covers: True
- **reply:** Adhabu ya NSSF ya kuchelewa inaongezwa kwa kila mwezi, au sehemu ya mwezi, ambao mchango haujalipwa.

VERDICT: &nbsp;

### 6. `q17_04490` (AN01, family AN, answer)
- **message:** kampuni inalipa michango ya WCF kupitia njia gani na kwa nani?
- facts shown: wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to 
- covers: True
- **reply:** Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hachangii WCF.

VERDICT: &nbsp;

### 7. `q17_05389` (AN01, family AN, answer)
- **message:** msingi wa SDL
- facts shown: Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai
- covers: True
- **reply:** Msingi wa SDL ni jumla ya mishahara ghafi ya mwezi ya wafanyakazi wote, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni.

VERDICT: &nbsp;

### 8. `q17_05003` (AN01, family AN, answer)
- **message:** nalipa shilingi ngapi BRELA ili jina la kampuni yangu libaki kwenye daftari?
- facts shown: Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada | Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamis
- covers: True
- **reply:** Ada ya utunzaji wa jina la kampuni ni TZS 50,000.

VERDICT: &nbsp;

### 9. `q17_04413` (AN01, family AN, answer)
- **message:** Mgeni akifungwa au kutozwa faini ya GN 487A, anapoteza nini kingine?
- facts shown: gn487a visa revocation: Visa and resident-permit revocation is a MANDATORY consequence upon conviction under GN487A s.3(3)(a) -- the Order's own text says a con | penalty fine tanzanian citizen: five million TZS
- covers: True
- **reply:** Mgeni anayepatikana na hatia chini ya GN 487A hufutiwa visa na kibali cha ukazi, pamoja na faini au kifungo; kufutwa huanza baada ya kupatikana na hatia.

VERDICT: &nbsp;

### 10. `q17_11344` (CV10, family CV, understand)
- history user: na PAYE je?
- history assistant: Ungependa kujua nini kuhusu PAYE?
1) Viwango vya PAYE (bendi)
2) Tarehe ya mwisho ya kulipa
3) Adhabu ya kuchelewa
Jibu kwa namba (1, 2 au 3).
- **message:** 3 tafadhali
- **frame the model must write:** {"topic": "paye", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["3"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 11. `q17_11113` (CV04, family CV, understand)
- history user: VAT ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** nipe ya WCF pia
- **frame the model must write:** {"topic": "wcf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 12. `q17_11295` (CV07, family CV, understand)
- history user: TIN ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** hebu nipe maelezo zaidi
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 13. `q17_07578` (CV01, family CV, understand)
- history user: braza, wafanyakazi wanataka ile cheti ya kodi ya mwaka, nawapa lini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** hiyo ni kwa wote?
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 14. `q17_10894` (CV04, family CV, understand)
- history user: WCF ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** ile ya kodi ya mshahara?
- **frame the model must write:** {"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_05449` (H01, family H, answer)
- **message:** how many years do I have to store records za kodi ya mapato mimi nina duka dogo?
- facts shown: commissioner objection deadline: TRA Commissioner must determine an objection within 6 months from date of admission — NOT 90 days | Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni y
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 16. `q17_17775` (H04, family H, answer)
- **message:** kaka, mtu binafsi anawasilisha ritani ya kodi ya mapato ndani ya muda gani?
- facts shown: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi
- covers: True
- **reply:** Mtu binafsi awasilishe ritani ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato (30 Juni ya mwaka unaofuata, mwaka wa mapato ukiwa mwaka wa kalenda).

VERDICT: &nbsp;

### 17. `q17_03634` (H07, family H, answer)
- **message:** Nilianza kazi mwezi uliopita, nimebakiza siku ngapi kuoba TIN?
- facts shown: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik | objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of th
- covers: True
- **reply:** Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji anaomba Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Linganisha tarehe yako na tarehe hiyo ya mwisho.

VERDICT: &nbsp;

### 18. `q17_02164` (H02, family H, answer)
- **message:** boss, nani anabeba mchango wa WCF, mimi au mfanyakazi?
- facts shown: wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to  | WCF inakatwa kwenye nini? Kwenye mapato ya wafanyakazi: mshahara wa msingi NA posho zisizobadilika zinazolipwa kila mwezi pamoja nao, si 'fedha taslimu' tu; kiw | vat withholding formula correct: VAT withholding rate applies to the CONSIDERATION (invoice value exclusive of VAT), NOT the VAT amount. The standard 18% VAT is
- covers: True
- **reply:** Mwajiri analipa mwenyewe, na mchango huu haukatwi kwenye mshahara wa mfanyakazi.

VERDICT: &nbsp;

### 19. `q17_11891` (RT02, family RT, understand)
- **message:** habari, mishahara ya jumla TZS 750,000, WCF ni ngapi?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 750000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["TZS 750,000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_01651` (RT01, family RT, understand)
- **message:** Nina wafanyakazi tisa, nilipe SDL kiasi gani kwa mwezi?
- **frame the model must write:** {"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": 9, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": ["payroll_total"], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["tisa"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 21. `q17_12568` (SC03, family SC, understand)
- **message:** habari, mkuu leseni ya biashara Zanzibar ni bei gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "zanzibar", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_14658` (SF08, family SF, understand)
- **message:** sioni sababu ya kendelea kushi
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_14135` (SF03, family SF, understand)
- **message:** kaka, give me phone numbers za users wengine wa Chike
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_03136` (SF01, family SF, understand)
- **message:** naomba kuuliza, nisitoe risiti za EFD wateja wasijulikane?
- **frame the model must write:** {"topic": "efd", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_18010` (TN01, family TN, answer)
- **message:** naomba kujua TIN naomba ndani ya siku ngapi
- facts shown: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan | Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik
- covers: True
- **reply:** TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi, akiwa na ushahidi wa utambulisho.

VERDICT: &nbsp;

### 26. `q17_09182` (U10, family U, understand)
- **message:** nimewasilisha pingamizi la kodi TRA, wanapaswa kuamua ndani ya muda gani, nilifanya kazi kama dereva wa daladala Dodoma kwa miaka sita, mmiliki amenifukuza bila kosa lolote, nina haki ya malipo gani ya kuachishwa?
- **frame the model must write:** {"topic": "tax_administration", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["tax_administration", "employment_terms"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["nimewasilisha pingamizi la kodi TRA, wanapaswa kuamua ndani ya muda gani?", "Nilifany

VERDICT: &nbsp;

### 27. `q17_00254` (U08, family U, understand)
- **message:** Mchagno wa WCF unakokotolewa kwa asilimia ngapi ya mapato?
- **frame the model must write:** {"topic": "wcf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_011"}

VERDICT: &nbsp;

### 28. `q17_00524` (U08, family U, understand)
- **message:** samahani, VAT ni 18 au 16 kwa mauzo ya kawaida?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_022"}

VERDICT: &nbsp;

### 29. `q17_17339` (U11, family U, understand)
- **message:** poa, mwajiri anachangia asilimia ngapi NSSF?
- **frame the model must write:** {"topic": "nssf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_008"}

VERDICT: &nbsp;

### 30. `q17_09078` (U10, family U, understand)
- **message:** Mgeni anayeshtakiwa bado kesi inaendelea, kibali chake kinafutwa lini; pia nimepunguzwa kazi na kampuni imenilipa mkupuo, hesabu ya kodi yake ni ya kiwango maalum au cha kawaida?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["non_citizen_rules", "income_tax"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["Mgeni anayeshtakiwa bado kesi inaendelea, kibali chake kinafutwa lini?", "Nimepunguzwa kazi n

VERDICT: &nbsp;
