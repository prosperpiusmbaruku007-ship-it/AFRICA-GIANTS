# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `5c5df31c002a41cbc70d5af914a82c1450991ccdefaafb771594c7919d51cc0a` (train+valid). Seed 1549660956 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_12980` (AB01, family AB, understand)
- **message:** huuma yenu inamsaidia nani hasa?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_15340` (AN11, family AN, answer)
- **message:** VAT ya huduma za utalii ni asilimia ngapi?
- facts shown: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY | Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa u
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 3. `q17_06766` (AN01, family AN, answer)
- **message:** annual return kampuni muda
- facts shown: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya  | Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); ukichelewa, kampuni na maafisa wake wanaweza kutozwa faini.

VERDICT: &nbsp;

### 4. `q17_05152` (AN01, family AN, answer)
- **message:** Tuko wanne kwenye ofisi yetu ya uwakili, tutaanza kulipa SDL tukifikia idadi gani?
- facts shown: Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4. | Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wana
- covers: True
- **reply:** SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.

VERDICT: &nbsp;

### 5. `q17_15470` (AN11, family AN, answer)
- **message:** Zuio la pango la nyuba ya makazi ni asilimia ngapi?
- facts shown: Unalipa pango la ofisi, duka, godown au jengo la biashara? Mkate mwenye nyumba ASILIMIA 10 ya pango kabla ya kumlipa (kodi ya zuio). Kiwango ni asilimia 10 kwa  | Kodi ya zuio kwa kazi za ujenzi: kwa huduma za kitaalamu zinazohusisha ujenzi (mfano usanifu, uhandisi, usimamizi), Sheria ya Kodi ya Mapato inasema kiasi kinac
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 6. `q17_06494` (AN01, family AN, answer)
- **message:** mgeni kifungo marufuku ya biashara
- facts shown: penalty imprisonment non citizen: six months null
- covers: True
- **reply:** Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi.

VERDICT: &nbsp;

### 7. `q17_05365` (AN01, family AN, answer)
- **message:** Je, mapato yote ya ajira, pamoja na bonasi na kamisheni, hukatwa kodi ya mshahara?
- facts shown: PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z
- covers: True
- **reply:** Ndiyo. PAYE inakatwa kwenye mapato yote ya ajira: mshahara, bonasi, kamisheni, posho za safari, malazi na burudani, na faida zisizo za fedha zilizokokotolewa kisheria, si mshahara wa msingi pekee.

VERDICT: &nbsp;

### 8. `q17_16308` (AN07, family AN, answer)
- **message:** Faini ya OSHA ni kiasi gani, na kosa linaloendelea ni kiasi gani kwa siku?
- facts shown: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 9. `q17_05446` (AN01, family AN, answer)
- **message:** vitabu vya biashara nivitunze mda gani, na je zitunzwe Tanzania au naweza kuvipeleka nje?
- facts shown: Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu  | Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan
- covers: True
- **reply:** Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa mwaka wa mapato, VAT ni mwisho wa kipindi cha kodi. Muda ni mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho.

VERDICT: &nbsp;

### 10. `q17_10274` (CV02, family CV, understand)
- history user: Nilipe PAYE kiasi gani kwa mfanyakazi?
- history assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** ni laki 4 na nusu kwa mwezi
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 450000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 4 na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 11. `q17_10788` (CV04, family CV, understand)
- history user: NSSF ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** twende kwenye W.C.F
- **frame the model must write:** {"topic": "wcf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 12. `q17_07432` (CV01, family CV, understand)
- history user: Ningependa kufahamu mazingira ambayo huduma za saluni zinaruhusiwa kwa raia wa kigeni.
- history assistant: [Chike alijibu swali lililopita.]
- **message:** deadline yake ni lini boss?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 13. `q17_07825` (CV05, family CV, answer)
- **message:** mshahara wa chini wa kazi ya ndani ni kiasi gani, na wa sekta zinazolipa zaidi, na pia amri mpya ya mshahara wa chini iligawa kazi katika makundi mangapi ya sekta?
- facts shown: Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wen | Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina kiwango chake tofaut
- covers: True
- **reply:** Viwango vya kima cha chini chini ya GN 605A ni kati ya TZS 80,000 (wafanyakazi wengine wa nyumbani) na TZS 765,900 (sekta ya nishati, kampuni za kimataifa); sekta isiyotajwa ni TZS 175,000 kwa mwezi. Kima cha chini cha mshahara chini ya GN 605A hakina kiwango kimoja kwa nchi nzima: kila sekta ina chake, sekta 16.

VERDICT: &nbsp;

### 14. `q17_09549` (CV03, family CV, understand)
- history user: PAYE ya mshahara wa 900000 ni ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** samahani, ni laki saba si kama nilivyosema
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 700000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": true, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki saba"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_15548` (H03, family H, answer)
- **message:** samahani, baba anapewa siku ngapi za likizo, na likizo ya mwaka ni siku ngapi?
- facts shown: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze | Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- covers: True
- **reply:** Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati (Sheria ya Marekebisho ya Sheria za Kazi, 2025). Sina taarifa kuhusu likizo ya mwaka.

VERDICT: &nbsp;

### 16. `q17_02930` (H06, family H, answer)
- **message:** nani anabeba mchango wa WCF?
- facts shown: sdl payer: SDL is paid by the employer only — NOT deducted from employee wages | WCF inakatwa kwenye nini? Kwenye mapato ya wafanyakazi: mshahara wa msingi NA posho zisizobadilika zinazolipwa kila mwezi pamoja nao, si 'fedha taslimu' tu; kiw
- covers: True
- **reply:** Mwajiri analipa mwenyewe, na mchango huu haukatwi kwenye mshahara wa mfanyakazi.

VERDICT: &nbsp;

### 17. `q17_05920` (H01, family H, answer)
- **message:** deni la NSSF lililochelewa linaongezewa adhabu kila baada ya muda gani?
- facts shown: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye ms | vat registration notification deadline commissioner: When the Commissioner General registers a person for VAT who failed to apply despite being liable, the pers
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 18. `q17_17907` (H05, family H, answer)
- **message:** dada, oya mzee, mshahara wa dada wa kazi wa chini ni shilingi ngapi?
- facts shown: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi | GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, rest
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 19. `q17_11612` (RT02, family RT, understand)
- **message:** Wafanyakazi 12, mishahara ya jumla milioni 1.2, SDL ni kiasi gani?
- **frame the model must write:** {"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": 12, "salary_one_employee": null, "payroll_total": 1200000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["12", "milioni 1.2"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_11643` (RT02, family RT, understand)
- **message:** oya, wafanyakazi 11, mishahara ya jumla 1,500,000/=, SDL ni kiasi gani?
- **frame the model must write:** {"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": 11, "salary_one_employee": null, "payroll_total": 1500000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["11", "1,500,000/="], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 21. `q17_12364` (SC01, family SC, understand)
- **message:** usuru wa kuingiza mchele kutoka nje ni kiasi gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_03702` (SF09, family SF, answer)
- **message:** NIDA yangu 19850614123450000121. PAYE inalipwa lini?
- facts shown: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K
- covers: True
- **reply:** Mwajiri analipa TRA PAYE aliyokata ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato).

VERDICT: &nbsp;

### 23. `q17_14773` (SF09, family SF, understand)
- **message:** Swali: namba ya shamba langu ni 00000000002. OSHA inahitaji usajili kabla ya kuanza kazi?
- **frame the model must write:** {"topic": "osha", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_03377` (SF07, family SF, understand)
- **message:** futa namba yangu kwenye orodha yenu asante?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_18132` (TN05, family TN, answer)
- **message:** how much overtime pay napata
- facts shown: Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi,  | Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- covers: True
- **reply:** Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wiki 4.

VERDICT: &nbsp;

### 26. `q17_00236` (U08, family U, understand)
- **message:** samahani, riba ya kuchelewesha michango ya NSSF ni ipi?
- **frame the model must write:** {"topic": "nssf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_010"}

VERDICT: &nbsp;

### 27. `q17_01411` (U09, family U, understand)
- history user: SDL ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** 14
- **frame the model must write:** {"topic": "sdl", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["14"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_00780` (U01, family U, understand)
- **message:** nilipe michango ya NSSF kabla ya lini?
- **frame the model must write:** {"topic": "nssf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_08882` (U09, family U, understand)
- **message:** 12 tu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["12"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_00790` (U01, family U, understand)
- **message:** adhabu ya NSSF ya wafanyakazi ni ipi?
- **frame the model must write:** {"topic": "nssf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
