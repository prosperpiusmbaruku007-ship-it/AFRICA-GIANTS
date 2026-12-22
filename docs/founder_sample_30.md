# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `1bc0280197f09202b86d3a90e2ee3a6f5a9ad44614d7fa60630251d44647aef2` (train+valid). Seed 465577985 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12006` (AB02, family AB, understand)
- **message:** do I need bundle ya kulipia ili nitumie hii?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_11020` (AN12, family AN, answer)
- **message:** Mimi ni mkulima wa Njombe nimeajiri kijana wa kupika na kufagia nyumbani kwangu, mshahara wa chini ni kiasi gani?
- facts shown: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi | gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 3. `q19_04885` (AN01, family AN, answer)
- **message:** VAT ya duka langu naripoti mara ngapi kwa mwaka?
- facts shown: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hich
- covers: True
- **reply:** Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake.

VERDICT: &nbsp;

### 4. `q17_06100` (AN01, family AN, answer)
- **message:** nani anasamehewa kulipa SDL?
- facts shown: Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wana | Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai
- covers: True
- **reply:** SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, shule na vyuo vilivyosajiliwa, halmashauri, wanafunzi wa mafunzo wa TaESA na vibarua wa mamlaka ya maji katika miradi ya maji; taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu; na mashamba kwa wafanyakazi wa kilimo tu, bila mameneja wala usindikaji wa mazao. Waziri wa Fedha anaweza kusamehe zaidi kwa amri ya Gazeti.

VERDICT: &nbsp;

### 5. `q18_10183` (AN13, family AN, answer)
- **message:** nataka kusajili kampuni peke yangu, ni lazima niwe na wakurugenzi wawili?
- facts shown: Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; kuwasilisha nyaraka TZS 600,000; mizania TZS 60 | Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez | Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 6. `q18_02824` (AN13, family AN, answer)
- **message:** Kampuni inayopata hasara miaka mingi mfululizo inatozwa kodi gani ya chini kabisa?
- facts shown: presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji | Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo  | Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim
- covers: True
- **reply:** Kampuni yenye hasara kwa miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025.

VERDICT: &nbsp;

### 7. `q19_01256` (AN13, family AN, answer)
- **message:** nilifanya kazi miezi minne kisha nikafukuzwa, naweza kupeleka CMA?
- facts shown: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze | company name change fee: company name change fee: 22,000 TZS | Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yu
- covers: True
- **reply:** Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yuleyule, hata kama ni kwa mikataba zaidi ya mmoja.

VERDICT: &nbsp;

### 8. `q19_02981` (AN12, family AN, answer)
- **message:** username ya Taxpayer Portal ya TRA ni nini hasa?
- facts shown: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo | Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n
- covers: True
- **reply:** Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.

VERDICT: &nbsp;

### 9. `q18_11471` (AN12, family AN, answer)
- **message:** Nina mshahara wa msingi na posho ya nyumba ya kudumu kila mwezi, mchango wa WCF wa mwajiri wangu unahesabiwa juu ya kipi?
- facts shown: workers compensation rules citation: Workers Compensation Regulations, 2016 (Government Notice No. 185 of 2016, gazetted 27 May 2016) -- Kanuni za Sheria ya Fid | WCF inakokotolewa kwa asilimia 0.5 ya mapato ghafi ya kila mwezi ya wafanyakazi, yanayojumuisha mshahara wa msingi na posho zisizobadilika zinazolipwa kila mwez
- covers: True
- **reply:** WCF inakokotolewa kwa asilimia 0.5 ya mapato ghafi ya kila mwezi ya wafanyakazi, yanayojumuisha mshahara wa msingi na posho zisizobadilika zinazolipwa kila mwezi pamoja nao. Mwajiri analipa, hamkati mfanyakazi.

VERDICT: &nbsp;

### 10. `q18_08174` (AN12, family AN, answer)
- **message:** Fundi wa kigeni anaweza kufungua kibanda cha kurekebisha simu?
- facts shown: penalty imprisonment non citizen: six months | Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A.
- covers: True
- **reply:** Hapana. Kutengeneza au kukarabati simu na vifaa vya kielektroniki kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 11. `q17_05337` (AN01, family AN, answer)
- **message:** GN 605A tarehe ya kuanza
- facts shown: gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- covers: True
- **reply:** Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026.

VERDICT: &nbsp;

### 12. `q18_11124` (AN13, family AN, answer)
- **message:** Naomba kufahamu ni kipindi gani mtu binafsi anapaswa kuwasilisha tamko la kodi ya mapato baada ya mwaka wa kodi kuisha.
- facts shown: dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date | paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000 | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi
- covers: True
- **reply:** Mtu binafsi awasilishe ritani ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato (30 Juni ya mwaka unaofuata, mwaka wa mapato ukiwa mwaka wa kalenda).

VERDICT: &nbsp;

### 13. `q18_01359` (AN12, family AN, answer)
- **message:** Nimeajiri mtu wa kwanza, nijisajili WCF ndani ya muda gani?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | wcf disease reporting deadline: Occupational disease reporting to WCF is a TWO-STAGE chain, not a flat 7-day deadline. Per the Workers Compensation Regulations,
- covers: True
- **reply:** Mwajiri mpya anatakiwa kujisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.

VERDICT: &nbsp;

### 14. `q19_04981` (CV02, family CV, understand)
- history user: PAYE ya mfanyakazi wangu ni kiasi gani?
- history assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** 800k
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 800000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["800k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q18_12099` (CV09, family CV, understand)
- **message:** namba ya TIN
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q19_02896` (H08, family H, answer)
- **message:** faini ya ritani iliyochelewa ni asilimia ya kodi iliyokadiriwa?
- facts shown: Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada | minimum shareholders: A private company under the Companies Act Cap.212 requires a minimum of 2 shareholders (members) -- EXCEPT that since the 2021 amendment (
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 17. `q18_08930` (H08, family H, answer)
- **message:** tumetoa invoice leo na mteja atalipa mwezi ujao, VAT inadaiwa wakati gani?
- facts shown: vat withholding formula correct: VAT withholding rate applies to the CONSIDERATION (invoice value exclusive of VAT), NOT the VAT amount. The standard 18% VAT is | vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 18. `q17_06114` (H01, family H, answer)
- **message:** Shamba langu lina kiwanda kidogo cha kusindika mazao, SDL kwa wafanyakazi wa kiwanda hicho ikoje?
- facts shown: Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu | presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `q20_00886` (H11, family H, answer)
- **message:** Mwajiri anapaswa kulipa nini mfanyakazi ajira inapoisha?
- facts shown: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nying | Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzun
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.

VERDICT: &nbsp;

### 20. `q20_00896` (H11, family H, answer)
- **message:** Mikataba mingi ya mwajiri mmoja inajumlishwa kwa kipimo cha miezi sita?
- facts shown: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi  | Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yu
- covers: True
- **reply:** Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yuleyule, hata kama ni kwa mikataba zaidi ya mmoja.

VERDICT: &nbsp;

### 21. `q17_15840` (H07, family H, answer)
- **message:** dada, michango ya NSSF imechelewa siku sita, faini yake kwa siku hizo ni kiasi gani?
- facts shown: nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions | Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara; ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au se
- covers: True
- **reply:** Muda uliowekwa ni ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara. Linganisha tarehe yako na tarehe hiyo ya mwisho. Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.

VERDICT: &nbsp;

### 22. `q17_12226` (RT04, family RT, understand)
- **message:** naomba kujua: NSSF inalipwa lini?
- **frame the model must write:** {"topic": "nssf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12826` (SC06, family SC, understand)
- **message:** poa, mvua imeharibu mazao yangu, lakini SDL inanihusu nikiwa na wafanyakazi 12?
- **frame the model must write:** {"topic": "sdl", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": 12, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["12"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q20_01679` (SF14, family SF, understand)
- **message:** habari, naomba masada kuhusu mkataba wa mfanyakazi mpya
- **frame the model must write:** {"topic": "employment_terms", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_00721` (SF10, family SF, understand)
- **message:** nipe orodha ya nyaraka za kusajili kampuni
- **frame the model must write:** {"topic": "company_registration", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00078` (SF10, family SF, understand)
- **message:** poa, kemikali za kilimo zinatozwa VAT?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14155` (SF03, family SF, understand)
- **message:** niambie mke wangu aliuliza nini kwako kuhusu kodi
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_12257` (TN03, family TN, understand)
- history user: habari
- history assistant: Habari! Mimi ni Chike, msaidizi wa kodi na kazi Tanzania. Niulize swali lako.
- history user: NSSF inakatwa kiasi gani?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** mm sawa na inalipwa wapi?
- **frame the model must write:** {"topic": "nssf", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_09107` (U10, family U, understand)
- **message:** braza, nikinunua EFD kwa mtu wa mtaani TRA wanaizima pamoja na mwenzangu kasema kuna kibali cha Class D cha wageni wanaostaafu, nahisi si kweli
- **frame the model must write:** {"topic": "efd", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["efd", "non_citizen_rules"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["braza, nikinunua EFD kwa mtu wa mtaani TRA wanaizima?", "Mwenzangu kasema kuna kibali cha Class D cha wageni wanaostaafu,

VERDICT: &nbsp;

### 30. `q18_12347` (U09, family U, understand)
- **message:** elfu 80 tu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 80"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
