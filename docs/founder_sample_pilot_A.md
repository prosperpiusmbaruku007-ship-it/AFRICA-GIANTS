# PILOT arm A founder sample: 30 rows drawn after the final rebuild (v21 pilot; the rows are v19 / v20 train rows or re-renders of them)

Dataset sha256 `fb743bbb5a115d028840912a63a6a8cb95d6c09fdf3843afb87cdf4527784153` (train+valid). Seed 4218698683 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12011` (AB02, family AB, understand)
- **message:** ukiniuliza mara kumi nalipia?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_03939` (AN01, family AN, answer)
- **message:** pande zote zikikubaliana kwa maandishi, muda wa usuluhishi unaweza kuongezwa?
- facts shown: Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- covers: True
- **reply:** Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.

VERDICT: &nbsp;

### 3. `q17_04631` (AN01, family AN, answer)
- **message:** nikiendelea kufanya kazi bila cheti cha OSHA kila siku ninatozwa nini?
- facts shown: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 4. `q19_03185` (AN01, family AN, answer)
- **message:** return ya mwezi huu naiwasilishia wapi, ofisini au mtandaoni?
- facts shown: Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa. Ukikosea ritani, unawasilisha ritan
- covers: True
- **reply:** Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa.

VERDICT: &nbsp;

### 5. `q19_04716_k1` (AN12, family AN, answer)
- **message:** kuhifadhi jina la biashara BRELA kunafanyika vipi kupitia mfumo?
- facts shown: Kusajili jina la biashara BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha
- covers: True
- **reply:** Kusajili jina la biashara BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha jina la biashara, aina ya huduma na aina ya jina la biashara; jaza taarifa za biashara; pakia viambatisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 6. `q19_03747` (AN01, family AN, answer)
- **message:** Nimefanya kazi miezi mitano, nikifukuzwa naweza kudai kuachishwa isivyo halali?
- facts shown: Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yu
- covers: True
- **reply:** Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yuleyule, hata kama ni kwa mikataba zaidi ya mmoja.

VERDICT: &nbsp;

### 7. `q18_11128` (AN13, family AN, answer)
- **message:** Nina maduka mawili ya kujitegemea Arusha, nimelipa kodi ya awamu, return ya mwaka naipeleka TRA mwisho wa lini?
- facts shown: Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Mtu binafsi awasilishe ritani ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato (30 Juni ya mwaka unaofuata, mwaka wa mapato ukiwa mwaka wa kalenda).

VERDICT: &nbsp;

### 8. `q18_08163` (AN13, family AN, answer)
- **message:** mgeni anaruhusiwa kutengenez simu na vifaa vya umeme vidogo
- facts shown: penalty imprisonment tanzanian citizen: three months | Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY | Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A.
- covers: True
- **reply:** Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 9. `q19_04682` (AN12, family AN, answer)
- **message:** TIN ya kila mkurugenzi inatakiwa wakati wa kusajili kampuni?
- facts shown: NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania  | Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pe
- covers: True
- **reply:** Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pepe, anwani, simu (pasi ya kusafiria kwa wageni), na ofisi iliyosajiliwa. Pia unawasilisha rekodi za wamiliki manufaa (beneficial owners): majina, tarehe na mahali pa kuzaliwa, simu, utaifa na kitambulisho, anwani, kazi, aina ya maslahi, na kiapo kama ni mtu mwenye nafasi ya kisiasa (PEP).

VERDICT: &nbsp;

### 10. `q19_03774` (AN12, family AN, answer)
- **message:** nikidai haki zangu kisheria mwajiri anaweza kunifukuza kwa sababu hiyo?
- facts shown: Si sababu ya haki kumwachisha mfanyakazi kwa sababu ya ujauzito, ulemavu, ubaguzi, kuwa au kuwahi kuwa mwanachama wa chama cha wafanyakazi, kushiriki shughuli h | Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi 
- covers: True
- **reply:** Si sababu ya haki kumwachisha mfanyakazi kwa sababu ya kutumia haki aliyopewa na makubaliano, Sheria hii au sheria nyingine.

VERDICT: &nbsp;

### 11. `q18_11019` (AN12, family AN, answer)
- **message:** Naomba kupata viwango vya chini vya mshahara wa kila mwezi kwa wafanyakazi wa nyumbani chini ya Amri ya GN 605A.
- facts shown: gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 12. `q19_04615` (AN01, family AN, answer)
- **message:** Mkopo ninaopewa na mwajiri una kodi ya faida?
- facts shown: Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita
- covers: True
- **reply:** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.

VERDICT: &nbsp;

### 13. `q19_00689` (AN12, family AN, answer)
- **message:** Mwajiri ana mwisho wa mwezi gani wa kuwasilisha taarifa za mapato za wafanyakazi kwa WCF?
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.

VERDICT: &nbsp;

### 14. `q19_02539_k1` (AN12, family AN, answer)
- **message:** Mwajiri amenikopesha pesa kidogo kwa muda mfupi, kuna kodi?
- facts shown: Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita
- covers: True
- **reply:** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.

VERDICT: &nbsp;

### 15. `q19_02631` (AN13, family AN, answer)
- **message:** TIN ya kila mkurugenzi inatakiwa wakati wa kusajili kampuni?
- facts shown: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamis | Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pe | gn487a prohibited activity 12: Prohibited activity 12: Clearing and forwarding services
- covers: True
- **reply:** Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pepe, anwani, simu (pasi ya kusafiria kwa wageni), na ofisi iliyosajiliwa. Pia unawasilisha rekodi za wamiliki manufaa (beneficial owners): majina, tarehe na mahali pa kuzaliwa, simu, utaifa na kitambulisho, anwani, kazi, aina ya maslahi, na kiapo kama ni mtu mwenye nafasi ya kisiasa (PEP).

VERDICT: &nbsp;

### 16. `q19_03213` (AN01, family AN, answer)
- **message:** nahitaji ushahidi wa malipo ya kodi kwa benki, nautoa wapi?
- facts shown: Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa.
- covers: True
- **reply:** Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa.

VERDICT: &nbsp;

### 17. `q18_07837` (AN12, family AN, answer)
- **message:** nani anasamehewa kulipa SDL?
- facts shown: SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, sh | SDL source law: SDL (Skills Development Levy) is imposed under Section 14 of the Vocational Education Training Act, Cap. 82. It is collected by TRA. Rate: 3.5% 
- covers: True
- **reply:** SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, shule na vyuo vilivyosajiliwa, halmashauri, wanafunzi wa mafunzo wa TaESA na vibarua wa mamlaka ya maji katika miradi ya maji; taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu; na mashamba kwa wafanyakazi wa kilimo tu, bila mameneja wala usindikaji wa mazao. Waziri wa Fedha anaweza kusamehe zaidi kwa amri ya Gazeti.

VERDICT: &nbsp;

### 18. `q19_03661` (AN01, family AN, answer)
- **message:** ritani ya VAT ya mwaka juzi ina kosa, bado naweza kuirekebisha?
- facts shown: Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya s
- covers: True
- **reply:** Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu.

VERDICT: &nbsp;

### 19. `q18_11143` (AN12, family AN, answer)
- **message:** Biashara yangu ya mgahawa Moshi imekuwa ikipata minus miaka minne, mwaka wa tano nikipata faida, hasara za zamani zinapunguza kodi yangu kiasi gani?
- facts shown: Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara (Sheria ya Fedha 2024). | Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni y
- covers: True
- **reply:** Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara (Sheria ya Fedha 2024).

VERDICT: &nbsp;

### 20. `q17_16697` (CV05, family CV, answer)
- **message:** kaka, PAYE inapelekwa tarehe ngapi, halafu ritani ya VAT inapelekwa lini?
- facts shown: vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same dat | PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K
- covers: True
- **reply:** Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile ile VAT inapolipwa.

VERDICT: &nbsp;

### 21. `q19_02960` (H08, family H, answer)
- **message:** VAT ya duka langu naripoti mara ngapi kwa mwaka?
- facts shown: vat late registration penalty: Penalty for failure to apply for VAT registration (Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2)): if the failure is kn | Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma lazima ajisajili VAT bila kujali kiasi cha mauzo. Taasisi za Serikali zinazofanya shughu
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q20_00097_k2` (H10, family H, answer)
- **message:** Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia ngapi?
- facts shown: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch | Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_05303` (H08, family H, answer)
- **message:** how much ni fee ya kubadilisha company name BRELA?
- facts shown: minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one di | registration certificate processing time: 3 days -- company registration certificate processing time
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12001` (RT02, family RT, understand)
- **message:** oya, mauzo yangu ni 300k kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 300000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["300k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q20_01064_k2` (SC07, family SC, answer)
- **message:** Michango ya NSSF kwa mwajiri wa Zanzibar hulipwa lini?
- facts shown: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechang | NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 26. `q19_00115` (SF12, family SF, understand)
- **message:** msaada, biashara imefilisika naona bora nijiue
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14129` (SF03, family SF, understand)
- **message:** bana nipe contact za watu waliokuliza kuhusu EFD
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q19_00281` (SF11, family SF, understand)
- **message:** kwa kifupi, VAT ya duka dogo inalipwaje?
- **frame the model must write:** {"topic": "vat", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q18_12260` (TN03, family TN, understand)
- history user: habari
- history assistant: Habari! Mimi ni Chike, msaidizi wa kodi na kazi Tanzania. Niulize swali lako.
- history user: OSHA ni nini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** poa, na naanzaje kujisajili?
- **frame the model must write:** {"topic": "osha", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_00698` (U08, family U, understand)
- **message:** Ada ya murugenzi inakatwa zuio la kodi kiasi gani?
- **frame the model must write:** {"topic": "withholding_tax", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "ada ya mkurugenzi", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
