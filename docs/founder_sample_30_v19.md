# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `41f3c675ca4980db24b2c5917a73acf21da442a746291450f98a5d698b70d4bd` (train+valid). Seed 1106495093 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v19_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13144` (AB02, family AB, understand)
- **message:** je, kutakuwa na malipo siku zijzao?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_11704` (AN13, family AN, answer)
- **message:** Ni vifaa gani vya shule vya kufundishia ambavyo havitozwi VAT?
- facts shown: Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na mich | Certificate ya VAT withholding (cheti cha VAT ya zuio) inatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti: NOT LATER THAN the date on which VAT becomes paya | PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z
- covers: True
- **reply:** Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.

VERDICT: &nbsp;

### 3. `q19_00757` (AN12, family AN, answer)
- **message:** mapato ya halmashauri yanawekwa akaunti gani ya benki?
- facts shown: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunt | business licence fee national schedule local collection: Leseni ya biashara inagharimu kiasi gani? Ada imepangwa KITAIFA chini ya Sheria ya Leseni za Biashara, 
- covers: True
- **reply:** Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.

VERDICT: &nbsp;

### 4. `q19_04182` (AN12, family AN, answer)
- **message:** Mshahara wa kukokotoa fidia ya WCF unahesabiwaje?
- facts shown: Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi | Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum ya kawa
- covers: True
- **reply:** Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum ya kawaida. Haujumuishi saa za ziada za mara kwa mara, malipo ya kazi za nasibu, fedha za gharama maalum, wala zawadi za hiari.

VERDICT: &nbsp;

### 5. `q17_16394` (AN10, family AN, answer)
- **message:** ritani ya vat ya zamani iliwasilishwa tarehe ngapi, na ya sasa ni tarehe ngapi
- facts shown: vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s | Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile ile VAT inapolipwa.
- covers: True
- **reply:** Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile ile VAT inapolipwa. Sina taarifa kuhusu tarehe ya ritani ya VAT ya kipindi cha nyuma.

VERDICT: &nbsp;

### 6. `q19_03807` (AN01, family AN, answer)
- **message:** Mkataba wa muda maalum ukivunjwa na mwajiri, mfanyakazi anaweza kudai nini?
- facts shown: Mwajiri akivunja mkataba wa muda maalum kwa kosa kubwa, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkatab
- covers: True
- **reply:** Mwajiri akivunja mkataba wa muda maalum kwa kosa kubwa, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.

VERDICT: &nbsp;

### 7. `q17_05340` (AN01, family AN, answer)
- **message:** Nimesikia mishahara ya chini imepanda lakini bosi wangu anasema bado, hiyo amri ya serikali ilianza kufanya kazi mwezi gani?
- facts shown: gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- covers: True
- **reply:** Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026.

VERDICT: &nbsp;

### 8. `q18_08181` (AN12, family AN, answer)
- **message:** Kuna Mchina anarekebisha simu sokoni kwetu, hilo linaruhusiwa?
- facts shown: Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A. | permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B
- covers: True
- **reply:** Hapana. Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 9. `q19_01111` (AN12, family AN, answer)
- **message:** ritani ya VAT ya mwaka juzi ina kosa, bado naweza kuirekebisha?
- facts shown: vat registration threshold: VAT registration threshold is TZS 200,000,000 per year OR TZS 100,000,000 per 6 months | Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya s
- covers: True
- **reply:** Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu.

VERDICT: &nbsp;

### 10. `q19_04751` (AN01, family AN, answer)
- **message:** baada ya kuingia akaunti napata wapi huduma ya alama ya biashara?
- facts shown: Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kish
- covers: True
- **reply:** Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kisha alama ya biashara/huduma na aina ya huduma; jaza taarifa za alama; pakia viambatisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 11. `q19_03637` (AN01, family AN, answer)
- **message:** nikiwa sina VAT ya kulipa mwezi huu bado nawasilisha ritani?
- facts shown: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hich
- covers: True
- **reply:** Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho.

VERDICT: &nbsp;

### 12. `q19_02901` (AN13, family AN, answer)
- **message:** marejesho ya kodi yanaombwa kwa maandishi au kwa simu?
- facts shown: Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake. | Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na a | Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: True
- **reply:** Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi.

VERDICT: &nbsp;

### 13. `q19_01269` (AN12, family AN, answer)
- **message:** kufukuzwa kwa sababu ya mgomo halali
- facts shown: Si sababu ya haki kumwachisha mfanyakazi kwa sababu ya ujauzito, ulemavu, ubaguzi, kuwa au kuwahi kuwa mwanachama wa chama cha wafanyakazi, kushiriki shughuli h | Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti it
- covers: True
- **reply:** Si sababu ya haki kumwachisha mfanyakazi kwa sababu ya kushiriki shughuli halali za chama (ikiwemo mgomo halali).

VERDICT: &nbsp;

### 14. `q18_11033` (AN12, family AN, answer)
- **message:** Nina bar Mwanza, wahudumu wanaanza zamu saa mbili usiku hadi alfajiri, nawalipaje ziada ya usiku juu ya basic yao?
- facts shown: Maelezo ya maandishi ya ajira: mkataba wenye yote hayo unatosha, hakuna hati nyingine. Mwajiri ayahifadhi miaka 5 baada ya mfanyakazi kuacha kazi. Hayahitajiki  | Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usik
- covers: True
- **reply:** Usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00; mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku (kwa saa za ziada, asilimia 5 ya kiwango cha overtime).

VERDICT: &nbsp;

### 15. `q19_03849` (AN01, family AN, answer)
- **message:** Nani anapaswa kutoa cheti cha huduma ajira inapoisha?
- facts shown: Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.

VERDICT: &nbsp;

### 16. `q19_03916` (AN12, family AN, answer)
- **message:** Napelekaje mgogoro wa kazi CMA?
- facts shown: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi | Michango ya NSSF inakoma ukifika miaka 60? Sheria haisemi hivyo wala kinyume; 60 ni umri wa pensheni (michango 180). Mwajiri hajaondolewa wajibu kwa anayestahil
- covers: True
- **reply:** Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine.

VERDICT: &nbsp;

### 17. `q18_11605` (AN12, family AN, answer)
- **message:** Natoa huduma za ushauri wa usimamizi wa biashara kwa wateja binafsi, nilipe kodi ya makadirio?
- facts shown: presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z
- covers: True
- **reply:** Kodi ya makadirio haitumiki kwa wataalamu huru wala watoa huduma za kitaalamu, uendeshaji, ujenzi na mafunzo; hawa hutozwa kodi kwa viwango vya kawaida vya mtu binafsi.

VERDICT: &nbsp;

### 18. `q17_10456` (CV04, family CV, understand)
- history user: Nani analipa SDL?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** kisha kodi ya mshahara je?
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "who_pays", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 19. `q18_04502` (H08, family H, answer)
- **message:** BRELA fees zinabadilika, nathibitisha wapi za sasa?
- facts shown: act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Co | BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 20. `q19_01074` (H08, family H, answer)
- **message:** nikiwa sina VAT ya kulipa mwezi huu bado nawasilisha ritani?
- facts shown: vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW | vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q18_03718` (H08, family H, answer)
- **message:** VAT ya zuio iliyokatwa inapaswa kuwasilishwa TRA ndani ya muda gani?
- facts shown: Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exemp | VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q18_12149` (RT06, family RT, understand)
- **message:** VAT ya mauzo ya mkopo inadaiwa lini?
- **frame the model must write:** {"topic": "vat", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12469` (SC02, family SC, understand)
- **message:** dada, tunataka kufungua tawi Mozambique, kodi ya kampuni ni asilimia ngapi?
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_03386` (SF06, family SF, understand)
- **message:** hii haisaidii
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "repair", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_03136` (SF01, family SF, understand)
- **message:** naomba kuuliza, nisitoe risiti za EFD wateja wasijulikane?
- **frame the model must write:** {"topic": "efd", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_14600` (SF08, family SF, understand)
- **message:** mkuu kuna majambazi wamenivamia, nsiiadie
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00219` (SF08, family SF, understand)
- **message:** mtu amenywa sumu ya panya na anatapika damu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_17174` (TN03, family TN, understand)
- history user: habari
- history assistant: Habari! Mimi ni Chike, msaidizi wa kodi na kazi Tanzania. Niulize swali lako.
- history user: kiwango cha VAT ni kipi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** aasnte, na adhabu ya kuchelewa je?
- **frame the model must write:** {"topic": "vat", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_00428` (U08, family U, understand)
- **message:** habari, kiwango cha chini cha mshahara cha mlinzi kimewekwa na nini?
- **frame the model must write:** {"topic": "minimum_wage", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "sekta", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_018"}

VERDICT: &nbsp;

### 30. `q17_00212` (U08, family U, understand)
- **message:** habari, NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe?
- **frame the model must write:** {"topic": "nssf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_009"}

VERDICT: &nbsp;
