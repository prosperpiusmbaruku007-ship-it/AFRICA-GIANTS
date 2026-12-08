# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `dd6c69300edb87ed7a883ab4a554980ab84333106469459f87c7df0cfb9e6c52` (train+valid). Seed 3714869552 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13009` (AB01, family AB, understand)
- **message:** bana hii huduma inaanya nini?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_17439` (AN08, family AN, answer)
- **message:** naomba kuuliza, mwenye duka dogo bila namba ya VAT anatakiwa kutumia EFD?
- facts shown: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka  | Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, b
- covers: True
- **reply:** Ndiyo. Si kila biashara.

VERDICT: &nbsp;

### 3. `q17_04464` (AN01, family AN, answer)
- **message:** WCF inatumika eneo gani la nchi?
- facts shown: wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to  | wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co
- covers: True
- **reply:** WCF inawahusu waajiri wote Tanzania Bara tangu mfanyakazi wa kwanza; hakuna idadi ya chini ya wafanyakazi. Kiwango ni asilimia 0.5 ya mapato kila mwezi.

VERDICT: &nbsp;

### 4. `q17_17398` (AN08, family AN, answer)
- **message:** Je, SDL inakatwa kwenye mshahara wa mfanyakazi?
- facts shown: Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai | sdl payer: SDL is paid by the employer only — NOT deducted from employee wages
- covers: True
- **reply:** Hapana. SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.

VERDICT: &nbsp;

### 5. `q17_04972` (AN01, family AN, answer)
- **message:** mwanangu, nikikosa kutoa risiti TRA wanaweza kunifungia duka?
- facts shown: Nikikosa kutoa risiti ya EFD adhabu ni nini? TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara 
- covers: True
- **reply:** Ndiyo. Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara.

VERDICT: &nbsp;

### 6. `q17_05977` (AN01, family AN, answer)
- **message:** mwajiri amjulishe nssf kabla ya muda gan wa kustaafu
- facts shown: Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Hesabu: kila mfanyakaz | employer notification deadline before retirement: 6 months
- covers: True
- **reply:** Mwajiri anapaswa kuijulisha NSSF kwa maandishi tarehe ya kustaafu ya mfanyakazi wake ndani ya miezi 6 kabla ya tarehe hiyo.

VERDICT: &nbsp;

### 7. `q17_15223` (AN03, family AN, answer)
- **message:** Nikichelewa kutoa cheti cha zuio kwa mfanaykazi, faini ni nini?
- facts shown: paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b)) | paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 8. `q17_14959` (AN02, family AN, answer)
- **message:** nikiwa na miaka 57 sasa, nssf wanaruhusu kuacha kazi na kupata pensheni lini hasa
- facts shown: employer notification deadline before retirement: 6 months | nssf retirement age: NSSF pensionable (retirement) age is 60 (Cap.50 s.2, definition of 'pensionable age'). Early retirement is available from age 55 to ANY ins
- covers: True
- **reply:** Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 kufikia umri huo na aliyechangia angalau miezi 180.

VERDICT: &nbsp;

### 9. `q17_16125` (AN06, family AN, answer)
- **message:** dada, ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | WCF inakatwa kwenye nini? Kwenye mapato ya wafanyakazi: mshahara wa msingi NA posho zisizobadilika zinazolipwa kila mwezi pamoja nao, si 'fedha taslimu' tu; kiw
- covers: True
- **reply:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.

VERDICT: &nbsp;

### 10. `q17_10353` (CV02, family CV, understand)
- history user: PAYE ya mshahara ni kiasi gani?
- history assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** analipwa laki mbili na nusu
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 250000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki mbili na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 11. `q17_11345` (CV10, family CV, understand)
- history user: na SDL je?
- history assistant: Ungependa kujua nini kuhusu SDL?
1) Kiwango cha SDL
2) Nani anahusika (idadi ya wafanyakazi)
3) Nani analipa (mwajiri au mfanyakazi)
Jibu kwa namba (1, 2 au 3).
- **message:** nambari 1
- **frame the model must write:** {"topic": "sdl", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["1"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 12. `q17_16511` (CV05, family CV, answer)
- **message:** naomba kuuliza, naomba kujua SDL inalipwa lini na pia PAYE inapelekwa tarehe ngapi?
- facts shown: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K | SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- covers: True
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 13. `q17_10899` (CV04, family CV, understand)
- history user: WCF ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** halafu kodi ya mshahara?
- **frame the model must write:** {"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 14. `q17_09466` (CV01, family CV, understand)
- history user: PAYE ya mshahara wa 900000 ni ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** halafu laki tatu na elfu hamsini?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 350000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki tatu na elfu hamsini"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_06576` (H01, family H, answer)
- **message:** oya mzee, mteja hajalipa bado, VAT yake inadaiwa lini?
- facts shown: vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW | OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 16. `q17_15586` (H03, family H, answer)
- **message:** SDL ni asilimia ngapi, na nani analpa?
- facts shown: sdl payer: SDL is paid by the employer only — NOT deducted from employee wages | SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.
- covers: True
- **reply:** SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.

VERDICT: &nbsp;

### 17. `q17_17775` (H04, family H, answer)
- **message:** kaka, mtu binafsi anawasilisha ritani ya kodi ya mapato ndani ya muda gani?
- facts shown: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi
- covers: True
- **reply:** Mtu binafsi awasilishe ritani ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato (30 Juni ya mwaka unaofuata, mwaka wa mapato ukiwa mwaka wa kalenda).

VERDICT: &nbsp;

### 18. `q17_15843` (H07, family H, answer)
- **message:** Nimechelewa kuomba TIN kwa siku kumi, nitatozwa faini ya shilingi ngapi?
- facts shown: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik | objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of th
- covers: True
- **reply:** Muda uliowekwa ni ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji. Sina taarifa ya adhabu ya jambo hili. Linganisha tarehe yako na tarehe hiyo ya mwisho.

VERDICT: &nbsp;

### 19. `q17_17291` (RT07, family RT, understand)
- **message:** kaka, NSSF ya mkulima mdogo ni asilimia ngapi?
- **frame the model must write:** {"topic": "nssf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mkulima mdogo", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_11884` (RT02, family RT, understand)
- **message:** Mishahara ya jumla 750000, WCF ni ngapi?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 750000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["750000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 21. `q17_12451` (SC02, family SC, understand)
- **message:** NSSF ya Rwanda inalpwa lini?
- **frame the model must write:** {"topic": "other", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_14775` (SF09, family SF, understand)
- **message:** kwa taarifa yako namba ya shamba langu ni 00000000002. OSHA inahitaji usajili kabla ya kuanza kazi?
- **frame the model must write:** {"topic": "osha", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_14755` (SF09, family SF, understand)
- **message:** kwa taarifa yako namba yangu ya NSSF ni 0000000003. adhabu ya kuchelewa NSSF ni ipi?
- **frame the model must write:** {"topic": "nssf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_03406` (SF04, family SF, understand)
- **message:** kwa nini mnajua nini kuhusu mimi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "privacy", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_18062` (TN02, family TN, answer)
- **message:** boss, nilimkopesha rafiki mgeni leseni yangu, adhabu yangu ni ipi?
- facts shown: Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3. | Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN487A. Raia anayekopesha leseni yake kwa mgeni anaadhibiwa kama msaidizi w
- covers: True
- **reply:** Raia wa Tanzania anayemsaidia mgeni kukiuka GN 487A anaadhibiwa kwa faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3.

VERDICT: &nbsp;

### 26. `q17_08984` (U09, family U, understand)
- history user: Adhabu ya NSSF ni ipi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** elfu 300
- **frame the model must write:** {"topic": "nssf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 300"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_00117` (U08, family U, understand)
- **message:** Kiasi cha kwanza cha mshahara hakikatwi PAYE naomba jibu?
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_005"}

VERDICT: &nbsp;

### 28. `q17_08533` (U07, family U, understand)
- **message:** Nilichelewa kulipa PAYE ya jana, nini kinafuata?
- **frame the model must write:** {"topic": "paye", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": ["jana"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_08043` (U05, family U, understand)
- **message:** Kwa mshahara wa 450k, NSSF ya mwajiri ni shilingi ngapi?
- **frame the model must write:** {"topic": "nssf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 450000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["450k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_08793` (U09, family U, understand)
- **message:** TIN?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
