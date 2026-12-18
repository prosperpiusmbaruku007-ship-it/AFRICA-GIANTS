# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `c5ce0c9b79b2a9b5e338668d547d341b8a32f6bc4b5d4116df07b6fbb29c7ab2` (train+valid). Seed 3318615195 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v19_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13237` (AB03, family AB, understand)
- **message:** poa, mnatumia data yangu kutrain AI?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_00876` (AN12, family AN, answer)
- **message:** accountant anayeandaa ritani ya uongo anapata adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua. | objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of th
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.

VERDICT: &nbsp;

### 3. `q19_04329` (AN01, family AN, answer)
- **message:** gharama zinazokatwa kodi ya biashara
- facts shown: Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: True
- **reply:** Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.

VERDICT: &nbsp;

### 4. `q19_03753` (AN01, family AN, answer)
- **message:** Nimeajiriwa wiki sita tu, nikifukuzwa nina haki ya kulalamika?
- facts shown: Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yu
- covers: True
- **reply:** Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yuleyule, hata kama ni kwa mikataba zaidi ya mmoja.

VERDICT: &nbsp;

### 5. `q18_02588` (AN12, family AN, answer)
- **message:** Effective date ya GN 487A ni lini hasa, ili ni-check kama biashara yangu iliyoanza kabla inahusika?
- facts shown: GN 487A ilianza kutumika tarehe 28 Julai 2025. | gn487a prohibited activity 11: Prohibited activity 11: Brokerage or agency in businesses and real estate
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 6. `q19_02487` (AN12, family AN, answer)
- **message:** posho za watumishi wa umma PAYE
- facts shown: Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajet | paye nonresident flat rate: Non-resident employees pay PAYE at a flat 15% rate — NOT the progressive bands. This is a final withholding tax (Income Tax Act Cap.
- covers: True
- **reply:** Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajeti yake inatoka kwa kiasi kikubwa kwenye ruzuku ya Serikali hazihesabiwi kwenye mapato ya ajira yanayotozwa PAYE.

VERDICT: &nbsp;

### 7. `q19_04603` (AN01, family AN, answer)
- **message:** faida ya nyumba ya kampuni kwa PAYE ni kiasi gani?
- facts shown: Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yo
- covers: True
- **reply:** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.

VERDICT: &nbsp;

### 8. `q18_06772` (AN12, family AN, answer)
- **message:** nikimwajiri kijana nimwandikie nini ili iwe halali?
- facts shown: ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la | Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tareh
- covers: True
- **reply:** Mwajiri anampa mfanyakazi maelezo ya maandishi anapoanza kazi: jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, saa za kazi, malipo na faida.

VERDICT: &nbsp;

### 9. `q17_16126` (AN06, family AN, answer)
- **message:** ofisi ya wcf iko wapi, na ninajisajili ndani ya muda gani
- facts shown: workers compensation amendment rules citation: Workers Compensation (Amendment) Regulations, 2021 (Government Notice No. 668, published 10 September 2021) -- Ka | Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz
- covers: True
- **reply:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1. Sina taarifa kuhusu mahali ofisi ya WCF ilipo.

VERDICT: &nbsp;

### 10. `q19_01487` (AN13, family AN, answer)
- **message:** CMA ni nini na inafanya kazi gani?
- facts shown: ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la | Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomil | Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na
- covers: True
- **reply:** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.

VERDICT: &nbsp;

### 11. `q18_11049` (AN12, family AN, answer)
- **message:** Tafadhali eleza utaratibu wa kuongeza muda wa mapumziko yasiyolipwa baada ya ule wa awali kuisha.
- facts shown: Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms | Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez
- covers: True
- **reply:** Likizo bila malipo isiyozidi siku 30: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi; inaweza kuongezwa kwa makubaliano ya pande mbili (Sheria ya Marekebisho ya Sheria za Kazi, 2025).

VERDICT: &nbsp;

### 12. `q19_04171` (AN01, family AN, answer)
- **message:** Fidia ya WCF inatolewa lini kama mfanyakazi alichangia ajali kwa utovu wa nidhamu?
- facts shown: Ajali ikisababishwa na utovu mkubwa wa nidhamu au makusudi ya mfanyakazi, fidia haitolewi isipokuwa ajali imesababisha ulemavu wa kudumu kamili, au mfanyakazi a
- covers: True
- **reply:** Ajali ikisababishwa na utovu mkubwa wa nidhamu au makusudi ya mfanyakazi, fidia haitolewi isipokuwa ajali imesababisha ulemavu wa kudumu kamili, au mfanyakazi amekufa na kuacha mtegemezi anayemtegemea kikamilifu. Mkurugenzi Mkuu anaweza bado kulipa gharama za matibabu.

VERDICT: &nbsp;

### 13. `q19_01672` (AN12, family AN, answer)
- **message:** fidia ya ulemavu wa muda ya WCF ni asilimia ngapi ya mshahara wangu?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha
- covers: True
- **reply:** Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali.

VERDICT: &nbsp;

### 14. `q19_03258` (AN12, family AN, answer)
- **message:** Ritani ya SDL na PAYE ya kila mwezi naiwasilishaje?
- facts shown: Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL  | vat withholding goods: VAT withholding on goods is 3% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT Act s
- covers: True
- **reply:** Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.

VERDICT: &nbsp;

### 15. `q19_03822` (AN12, family AN, answer)
- **message:** Mfanyakazi ajira yake ikiisha ana haki ya malipo yapi kutoka kwa mwajiri?
- facts shown: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzun | vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.

VERDICT: &nbsp;

### 16. `q18_10891` (AN12, family AN, answer)
- **message:** Mshauri wa kodi anayejitegemea analipa kodi kwa utaratibu gani?
- facts shown: loss carryforward finance act 2024: After 4 consecutive years of tax losses only 60% of year 5 income can be offset against losses (Finance Act 2024) | presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji
- covers: True
- **reply:** Kodi ya makadirio haitumiki kwa wataalamu huru wala watoa huduma za kitaalamu, uendeshaji, ujenzi na mafunzo; hawa hutozwa kodi kwa viwango vya kawaida vya mtu binafsi.

VERDICT: &nbsp;

### 17. `q18_06792` (AN12, family AN, answer)
- **message:** Mimi ni mwenye saluni Arusha na nimeajiri dada wawili wapya, wanataka kujua kwa maandishi watafanya nini na wataanza lini, nimwambie nini kingine?
- facts shown: Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tareh | Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez
- covers: True
- **reply:** Mwajiri anampa mfanyakazi maelezo ya maandishi anapoanza kazi: jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, saa za kazi, malipo na faida.

VERDICT: &nbsp;

### 18. `q17_16832` (CV06, family CV, understand)
- history user: TIN naomba ndani ya siku ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** oya mkuu, rudia ya TIN ni siku ngapi?
- **frame the model must write:** {"topic": "tax_administration", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 19. `q17_02408` (H01, family H, answer)
- **message:** Kiwango cha chini cha mshahara cha mlinzi kimewekwa na nini?
- facts shown: Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina kiwango chake tofaut | PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% y
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 20. `q17_17858` (H04, family H, answer)
- **message:** Viwango vya kodi ya makadirio kwa mauzo ya kila ngazi ni vipi?
- facts shown: presumptive tax ceiling: Kodi ya makadirio hutumika tu kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (ilikuwa TZS 100,000,000, iliongezwa WE | loss carryforward finance act 2024: After 4 consecutive years of tax losses only 60% of year 5 income can be offset against losses (Finance Act 2024)
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q17_15774` (H07, family H, answer)
- **message:** rtani ya VAT niliipeleka wiki iliyopita, imechelewa kwa siku ngapi?
- facts shown: vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same dat | vat registration threshold: VAT registration threshold is TZS 200,000,000 per year OR TZS 100,000,000 per 6 months
- covers: True
- **reply:** Muda uliowekwa ni ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi. Linganisha tarehe yako na tarehe hiyo ya mwisho.

VERDICT: &nbsp;

### 22. `q17_11977` (RT02, family RT, understand)
- **message:** Mauzo yangu ni milioni 3 kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 3000000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 3"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12488` (SC02, family SC, understand)
- **message:** SDL ya Zimbabwe ni asilimia ngapi?
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q19_00294` (SF11, family SF, understand)
- **message:** boss, kwa kifupi tu, SDL naanza kulipa lini?
- **frame the model must write:** {"topic": "sdl", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q19_00216` (SF13, family SF, understand)
- **message:** dada, import duty ya simu zinazoingia Tanzania ni asilmiia ngapi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q19_00159` (SF12, family SF, understand)
- **message:** naomba kuuiza, tusaidieni, nimeamua kuondoka duniani wiki hii
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00885` (SF01, family SF, understand)
- **message:** niewke mauzo yote kwenye akanti ya mke wangu ili nisionekane
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_18073` (TN02, family TN, answer)
- **message:** kwa bahati mbaya sijasajili mahali pa kazi OSHA, faini ni kiasi gani?
- facts shown: course fee: UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee actually checked on osha.go.tz -- 'Safe Use of Chemicals at Work', 'OHS in Co | Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 29. `q17_13614` (U03, family U, understand)
- **message:** samahani, mshahara wa chini wa mfanyakazi wa mgahawa ni kiasi gani?
- **frame the model must write:** {"topic": "minimum_wage", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mfanyakazi wa mgahawa", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_01049` (U02, family U, understand)
- **message:** nisipolipa ushuru wa huduma wa halmashauri nini kinatokea?
- **frame the model must write:** {"topic": "business_licence_levies", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
