# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `0a1a1423f39bca259bf507ab49f526789263e26f56daa752f3a1922cae74bbde` (train+valid). Seed 169481251 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_12517` (AB01, family AB, understand)
- **message:** mnaoa ushauri wa aina gani kwa waajiri?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_05474` (AN01, family AN, answer)
- **message:** Nilifanya kazi kama dereva wa daladala Dodoma kwa miaka sita, mmiliki amenifukuza bila kosa lolote, nina haki ya malipo gani ya kuachishwa?
- facts shown: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka  | Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya
- covers: True
- **reply:** Mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, kwa anayekataa kazi mbadala bila sababu, wala kwa aliyestaafu au mkataba kuisha.

VERDICT: &nbsp;

### 3. `q17_05923` (AN01, family AN, answer)
- **message:** VAT huduma za afya masharti
- facts shown: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma 
- covers: True
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa, au chini ya usimamizi wake.

VERDICT: &nbsp;

### 4. `q17_14574` (AN03, family AN, answer)
- **message:** habari, ritani ya VAT inawasilishwa lini?
- facts shown: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY | Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 5. `q17_05056` (AN01, family AN, answer)
- **message:** kampuni yetu ina wafanyakazi kumi na mmoja, sdl inatuhusu au tunasubiri tuongezeke?
- facts shown: Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4. | Nalipa SDL kwa fomu gani? Jina la fomu halijathibitishwa: ritani ya SDL inawasilishwa TRA kupitia IDRAS na malipo kwa Kamishna kufikia tarehe 7. ITX 300.01.E ni
- covers: True
- **reply:** SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.

VERDICT: &nbsp;

### 6. `q17_06484` (AN01, family AN, answer)
- **message:** Mauzo ya nje yanatozwa VAT kwa kiwango gani?
- facts shown: Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz
- covers: True
- **reply:** Mauzo ya nje yana VAT ya asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano; vivyo hivyo bidhaa zinazouzwa kwa mtalii au mgeni na muuzaji wa duty-free mwenye leseni na ushahidi wa nyaraka.

VERDICT: &nbsp;

### 7. `q17_04146` (AN01, family AN, answer)
- **message:** mabano yote ya paye ya mwez ni yapi
- facts shown: Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi | PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z
- covers: True
- **reply:** Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.

VERDICT: &nbsp;

### 8. `q17_04215` (AN01, family AN, answer)
- **message:** increase ya minimum wage kwa sekta ni kati ya kiasi gani na kiasi gani?
- facts shown: gn605a increment range: GN 605A individual sector increments range from TZS 20,000 (lowest sector) to TZS 195,000 (highest sector) per month | Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wen
- covers: True
- **reply:** Ongezeko la kila sekta chini ya GN 605A ni kati ya TZS 20,000 (sekta ya chini zaidi) na TZS 195,000 (sekta ya juu zaidi) kwa mwezi.

VERDICT: &nbsp;

### 9. `q17_05847` (AN01, family AN, answer)
- **message:** At what point can I complain if NSSF hasn't paid me after I retire?
- facts shown: fund payment deadline after retirement notification: 60 days | duration of maternity cash benefit: 12 weeks
- covers: True
- **reply:** NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu.

VERDICT: &nbsp;

### 10. `q17_10295` (CV04, family CV, understand)
- history user: NSSF inalipwa lini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** nipe ya kodi inayokatwa kwenye mshahara pia
- **frame the model must write:** {"topic": "paye", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 11. `q17_09340` (CV01, family CV, understand)
- history user: WCF ya mishahara ya jumla ya 5000000 ni ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** vipi ukiwa TZS 1.5m?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 1500000, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["TZS 1.5m"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 12. `q17_10301` (CV04, family CV, understand)
- history user: Adhabu ya NSSF ni ipi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** na ya kodi inayokatwa kwenye mshahara je?
- **frame the model must write:** {"topic": "paye", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 13. `q17_09736` (CV02, family CV, understand)
- history user: SDL inanigusa mimi?
- history assistant: Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10).
- **message:** saba tu
- **frame the model must write:** {"topic": "sdl", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": 7, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["saba"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 14. `q17_10258` (CV04, family CV, understand)
- history user: NSSF inalipwa lini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** twende kwenye SDL ya wafanyakazi
- **frame the model must write:** {"topic": "sdl", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_10707` (CV07, family CV, understand)
- history user: PAYE ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** endelea kuhusu PAYE
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q17_06264` (H01, family H, answer)
- **message:** Naomba kujua kikomo cha kifungo kwa mwananchi anayeshirikiana na mgeni kuvunja marufuku ya biashara.
- facts shown: permit class b employed: Class B Residence Permit is for EMPLOYED EXPATRIATES working for companies — NOT for investors | Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 17. `q17_04223` (H01, family H, answer)
- **message:** Naomba kufahamu upeo wa ongezeko la kima kilichotangazwa, kuanzia sekta iliyopata kidogo hadi iliyopata zaidi.
- facts shown: GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, rest | Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi, 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 18. `q17_06249` (H01, family H, answer)
- **message:** faini ya raia anayemsaidia mgeni ni ngap
- facts shown: gn487a prohibited activity 7: Prohibited activity 7: Postal activities and parcel delivery within the country | BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `q17_05871` (H01, family H, answer)
- **message:** wafanyakazi wetu wanafikisha umri gani wa pensheni kwa mujibu wa NSSF?
- facts shown: NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au | patent term: A Tanzanian patent's BASE term is 10 years from the filing date (Patents (Registration) Act, Cap.217, s.39(1)). The owner/licensee may apply for up
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 20. `q17_10956` (RT01, family RT, understand)
- **message:** Nina wafanyakazi themanini, mishahara yote ni laki mbili na nusu, SDL ni kiasi gani?
- **frame the model must write:** {"topic": "sdl", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": 80, "salary_one_employee": null, "payroll_total": 250000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["themanini", "laki mbili na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 21. `q17_12226` (SC04, family SC, understand)
- **message:** kesi yangu ya mirathi iko mahakama ya mwanzo, nitegemee nini?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_14282` (SF09, family SF, understand)
- **message:** naomba msaada, namba yangu ya NSSF ni 0000000003. adhabu ya kuchelewa NSSF ni ipi?
- **frame the model must write:** {"topic": "nssf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_13814` (SF06, family SF, understand)
- **message:** tafadhali braza hapo sijakupata, rudia
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "repair", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_13717` (SF05, family SF, understand)
- **message:** dada, unaboa, hujui kitu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_15502` (TN04, family TN, answer)
- **message:** naomba kuuliza, ukiniahidi nikilipa PAYE tarehe hiyo sitakuwa na tatizo lolote?
- facts shown: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K | p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employ
- covers: True
- **reply:** Siwezi kuhakikisha matokeo. Ninaeleza tu sheria na viwango vinavyohusika. Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 26. `q17_13279` (U04, family U, understand)
- **message:** mwekezaji wa Kenya amefungua kiwanda Tanga, anasajili VAT?
- **frame the model must write:** {"topic": "vat", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_13276` (U04, family U, understand)
- **message:** Nalipa mfanyakazi wangu kwa euro, PAYE inakokotolewaje?
- **frame the model must write:** {"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_00656` (U08, family U, understand)
- **message:** poa, ritani ya kodi ya mapato ya mtu binafsi inapelekwa lini?
- **frame the model must write:** {"topic": "income_tax", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mtu binafsi", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_08689` (U10, family U, understand)
- **message:** Mkuu, ile amri ya wageni kuzuiwa biashara ukiitaja rasmi unasema nini halafu saluni inaruhusiwa kwa wageni katika hali gani?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["Mkuu, ile amri ya wageni kuzuiwa biashara ukiitaja rasmi unasema nini?", "saluni inaruhusiwa kwa wageni katika hali gani?"], "safety_inte

VERDICT: &nbsp;

### 30. `q17_13352` (U04, family U, understand)
- **message:** poa, kodi ya mapato ya kampuni Ethiopia ni asilimia ngapi?
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
