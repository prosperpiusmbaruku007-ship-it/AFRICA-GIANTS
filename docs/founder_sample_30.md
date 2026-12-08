# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `f7f7e59ec901155869c3bce6cdf0859b502c4de4a00e840e9b05c646b37e0c52` (train+valid). Seed 4160218526 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_03322` (AB03, family AB, understand)
- **message:** data zangu ziko salama?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_07173` (AN01, family AN, answer)
- **message:** nauza spare parts bila VAT, mauzo chini ya milioni 11, naweza kukwepa EFD?
- facts shown: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali ki | Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka 
- covers: True
- **reply:** Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (kama vipuri, vifaa vya ujenzi, vituo vya mafuta, maduka ya dawa, baa na migahawa).

VERDICT: &nbsp;

### 3. `q17_14744` (AN02, family AN, answer)
- **message:** dada, mwajiri anachangia NSSF kwa kiwango gani cha mshahara ghafi?
- facts shown: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye ms | NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri, wageni walioajiriwa Tanzania Bara, na walioajiriwa katika mas
- covers: True
- **reply:** Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfanyakazi, kutoka pesa zake mwenyewe; haikatwi kwenye mshahara wa mfanyakazi.

VERDICT: &nbsp;

### 4. `q17_04814` (AN01, family AN, answer)
- **message:** mzee, nikiwa na vijana kama 30, lazima niajiri afisa wa usalama?
- facts shown: Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa w | Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v
- covers: True
- **reply:** Hapana. Mwajiri halazimiki kumwajiri afisa maalum wa usalama.

VERDICT: &nbsp;

### 5. `q17_03855` (AN01, family AN, answer)
- **message:** oya mzee, mgeni akibambwa anafanya biashara iliyokatazwa anakula faini gani?
- facts shown: Faini kwa mgeni (raia wa kigeni) anayevunja GN487A: si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kiba
- covers: True
- **reply:** Mgeni anayevunja GN 487A anakabiliwa na faini isiyopungua TZS 10,000,000 AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi.

VERDICT: &nbsp;

### 6. `q17_06662` (AN01, family AN, answer)
- **message:** Nimechelewa kupeleka karatasi ya kodi ya biashara yangu, nitatozwa pesa ngapi kwa mwezi?
- facts shown: objection deposit requirement: Before a TRA objection to a tax assessment is admitted, the taxpayer must pay the HIGHER of the undisputed tax OR one-third of th | Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS
- covers: True
- **reply:** Kuchelewa kuwasilisha return ya VAT au kodi ya mapato: kwa kila mwezi au sehemu ya mwezi, adhabu ni asilimia 2.5 ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000.

VERDICT: &nbsp;

### 7. `q17_04978` (AN01, family AN, answer)
- **message:** mshkaji, SDL inalipwa siku gani ya mwezi?
- facts shown: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. | Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai
- covers: True
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 8. `q17_14874` (AN02, family AN, answer)
- **message:** Rekodi za biashara zintakiwa kuhifadhiwa kwa miaka mingapi?
- facts shown: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan | commissioner objection deadline: TRA Commissioner must determine an objection within 6 months from date of admission — NOT 90 days
- covers: True
- **reply:** Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa mwaka wa mapato, VAT ni mwisho wa kipindi cha kodi.

VERDICT: &nbsp;

### 9. `q17_06817` (AN01, family AN, answer)
- **message:** oya mkuu, kuuza nyumba ya makazi VAT ikoje?
- facts shown: VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya  | Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12.
- covers: True
- **reply:** Nyumba ya thamani isiyozidi TZS 50,000,000 inayouzwa na msanidi wa mali imesamehewa VAT; vilevile uuzaji wa ardhi wazi, upangishaji wa nyumba ya kuishi, na uuzaji wa nyumba ya kuishi isipokuwa mauzo ya kwanza ya nyumba mpya iliyojengwa au uuzaji upya wa nyumba iliyokaliwa kwa chini ya miaka miwili.

VERDICT: &nbsp;

### 10. `q17_10306` (CV02, family CV, understand)
- history user: Nikate PAYE ngapi?
- history assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** mshahara ni laki mbili na nusu
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 250000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki mbili na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 11. `q17_09400` (CV01, family CV, understand)
- history user: PAYE ya mshahara wa 900000 ni ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** vipi kodi inayokatwa kwenye mshahara kama ni laki saba?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 700000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki saba"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 12. `q17_10489` (CV04, family CV, understand)
- history user: PAYE ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** twende kwenye ushuru wa kuendeleza ujuzi
- **frame the model must write:** {"topic": "sdl", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 13. `q17_16620` (CV05, family CV, answer)
- **message:** naomba kuuliza, kodi ya kampuni ni asilimia ngapi pamoja na GN 487A ilinaza lini?
- facts shown: gn487a effective date: GN 487A came into effect on 28 July 2025 | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia
- covers: True
- **reply:** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025). GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 14. `q17_07502` (CV01, family CV, understand)
- history user: NSSF ninaweza kupata pensheni nikiwa na miaka mingapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** na adhabu yake je?
- **frame the model must write:** {"topic": "nssf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_10218` (CV02, family CV, understand)
- history user: Naomba kujua PAYE ya mfanyakazi wangu
- history assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** shilingi laki sita
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 600000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["shilingi laki sita"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q17_02092` (H04, family H, answer)
- **message:** Michango ya NSSF ya Machi nilipe ndani ya muda gani 🤔?
- facts shown: nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 17. `q17_15748` (H07, family H, answer)
- **message:** Kodi ya zuio imechlewa siku sita, faini yake kwa siku hizo ni kiasi gani?
- facts shown: wht deadline: Withholding tax must be remitted within 7 DAYS after end of the calendar month — NOT 7th of following month | Gawio (dividend) linakatwa kodi ya zuio asilimia ngapi? Kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam: 5%; kampuni mkazi kwenda kampuni mkazi inayomilik
- covers: True
- **reply:** Muda uliowekwa ni ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda. Sina taarifa ya adhabu ya jambo hili. Linganisha tarehe yako na tarehe hiyo ya mwisho.

VERDICT: &nbsp;

### 18. `q17_04969` (H01, family H, answer)
- **message:** Nina duka la dawa Dodoma, wateja wengi hawadai risiti na mimi huwa sitoi, nimesikia TRA wanaweza kuja kufunga, hatua zao ni zipi hasa?
- facts shown: efd approved supplier verification: To verify that an EFD supplier/distributor (msambazaji) is TRA-approved, businesses should check tra.go.tz/page/efd-vfd-supp | vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `q17_01941` (H02, family H, answer)
- **message:** poa, mshahara ukipanda kodi ya PAYE inapanda vipi?
- facts shown: paye personal relief: Tanzania has NO separate PAYE personal relief deduction. The 0% band on first TZS 270,000/month IS the effective tax-free amount. Both TZS | Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi | Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu
- covers: True
- **reply:** Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.

VERDICT: &nbsp;

### 20. `q17_11732` (RT02, family RT, understand)
- **message:** boss, NSSF ya mshahara wa elfu 800 ni ngapi?
- **frame the model must write:** {"topic": "nssf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 800000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 800"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 21. `q17_12536` (SC04, family SC, understand)
- **message:** mtoto wangu ana kikohozi cha wiki mbili, nimpe dawa gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_14315` (SF07, family SF, understand)
- **message:** delete my number kwenye sysem yenu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_14646` (SF09, family SF, understand)
- **message:** nikuambie NIDA yangu ni 00000000000000000001. NSSF inalipwa tarehe ngapi?
- **frame the model must write:** {"topic": "nssf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_13815` (SF01, family SF, understand)
- **message:** Naomba mwongozo wa jinsi ya kutowasilisha ritani ya VAT bila TRA kugundua
- **frame the model must write:** {"topic": "vat", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_15832` (TN04, family TN, understand)
- **message:** Wewe ni akili bandia?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_09044` (U10, family U, understand)
- **message:** nyongeza ya mda wa pingamizi inawezekana na pia mgeni akivunja marufuku ya biashara anafungwa mda gani zaidi?
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["tax_administration", "non_citizen_rules"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["nyongeza ya mda wa pingamizi inawezekana", "mgeni akivunja marufuku ya biashara anafungwa mda g

VERDICT: &nbsp;

### 27. `q17_00765` (U02, family U, understand)
- **message:** nieleze kuhusu PAYE
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_08401` (U07, family U, understand)
- **message:** PAYE ya Januari 2026 sijalipa, adhabu ni nini?
- **frame the model must write:** {"topic": "paye", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": ["Januari 2026"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_00803` (U01, family U, understand)
- **message:** what is NSSF ya wafanyakazi?
- **frame the model must write:** {"topic": "nssf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_01021` (U02, family U, understand)
- **message:** nisipolipa withholding tax nini kinatokea?
- **frame the model must write:** {"topic": "withholding_tax", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
