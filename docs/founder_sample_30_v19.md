# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `be0aa1ba6a16e05b75b01c8815a2480787a9a75679e0a9f9721cf28e1d0d38a8` (train+valid). Seed 3188367802 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v19_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13050` (AB01, family AB, understand)
- **message:** habari, nyie ni TRA?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_01569` (AN13, family AN, answer)
- **message:** baada ya mediation kushindwa nina muda mfupi wa kuendelea na arbitration?
- facts shown: Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitratio | Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzun | gn487a salon exception: Salon business is prohibited for non-citizens UNLESS conducted in a hotel or for tourism purposes
- covers: True
- **reply:** Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitration) ndani ya siku 30 tangu usuluhishi kushindwa, au kuupeleka Mahakama ya Kazi.

VERDICT: &nbsp;

### 3. `q17_03856` (AN01, family AN, answer)
- **message:** Nimekuwa nikifanya biashara ya saluni Arusha na mshirika wangu wa kigeni mwezi uliopita, nataka kujua kama kipindi nilichoanza kinaingia kwenye sheria mpya ya wageni, ilianza kutumika lini?
- facts shown: gn487a prohibited activity 15: Prohibited activity 15: Ownership and operation of micro and small industries | gn487a effective date: GN 487A came into effect on 28 July 2025
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 4. `q19_03165` (AN01, family AN, answer)
- **message:** TRA portal inasema TIN haipo
- facts shown: Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n
- covers: True
- **reply:** Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.

VERDICT: &nbsp;

### 5. `q19_02992` (AN12, family AN, answer)
- **message:** Nikikosea ritani ya VAT naomba nani aniruhusu kuirekebisha?
- facts shown: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekeche | Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya s
- covers: True
- **reply:** Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu. Ukiomba kabla hujapokea notisi ya ukaguzi, unalipa kodi ambayo haijalipwa pamoja na riba ya kuchelewa kulipa.

VERDICT: &nbsp;

### 6. `q19_03260` (AN12, family AN, answer)
- **message:** PAYE return ya mwezi huu nawasilisha kufikia tarehe ngapi?
- facts shown: vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW | Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL 
- covers: True
- **reply:** Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.

VERDICT: &nbsp;

### 7. `q19_01757` (AN12, family AN, answer)
- **message:** Nikilemaa kazini na nahitaji mtu wa kunisaidia kila wakati, WCF inasaidia?
- facts shown: Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum ya kawa | Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza 
- covers: True
- **reply:** Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza kutoa posho ya kusaidia gharama za huduma hiyo, ikiwa ni nyongeza ya fidia nyingine.

VERDICT: &nbsp;

### 8. `q17_06142` (AN01, family AN, answer)
- **message:** GN 487A vs GN 605A
- facts shown: gn487a vs gn605a disambiguation: GN 487A and GN 605A are two DIFFERENT Government Notices and must never be conflated. GN 487A = Government Notice No. 487A = Th
- covers: True
- **reply:** GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikali.

VERDICT: &nbsp;

### 9. `q19_04205` (AN01, family AN, answer)
- **message:** NSSF ina fao la afya na la kukosa ajira pia?
- facts shown: NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.
- covers: True
- **reply:** NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.

VERDICT: &nbsp;

### 10. `q18_11727` (AN12, family AN, answer)
- **message:** Mteja ananunua kitu cha bei ndogo sana, bado natoa risiti ya mashine?
- facts shown: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, b | efd approved supplier verification: To verify that an EFD supplier/distributor (msambazaji) is TRA-approved, businesses should check tra.go.tz/page/efd-vfd-supp
- covers: True
- **reply:** Anayetakiwa kutumia EFD anatoa risiti ya EFD kwa kila muamala, bila kujali kiasi; hakuna kiwango cha chini cha muamala.

VERDICT: &nbsp;

### 11. `q17_03799` (AN01, family AN, answer)
- **message:** Ni viwango gani vya VAT vinavyotumika Tanzania kwa sasa?
- facts shown: vat reduced rates: Tanzania does NOT have reduced VAT rates of 5% or 10% for any product category (food, electricity, etc.) — there is no such thing as a catego
- covers: True
- **reply:** Viwango vya VAT ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VAT.

VERDICT: &nbsp;

### 12. `q19_02827` (AN12, family AN, answer)
- **message:** nyaraka za kuomba leseni ya kiwanda zinaambatishwa wapi?
- facts shown: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya  | Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji
- covers: True
- **reply:** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 13. `q19_04112` (AN12, family AN, answer)
- **message:** Mfanyakazi alikufa kazini hana mke wala mtoto, wazazi wake wanalipwa?
- facts shown: Mfanyakazi aliyekufa kwa jeraha la ajali kazini asipoacha mke, mume wala mtoto, mzazi, kaka, dada, babu, bibi au mjukuu aliyemtegemea kikamilifu analipwa penshe | Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina
- covers: True
- **reply:** Mfanyakazi aliyekufa kwa jeraha la ajali kazini asipoacha mke, mume wala mtoto, mzazi, kaka, dada, babu, bibi au mjukuu aliyemtegemea kikamilifu analipwa pensheni ya kila mwezi isiyozidi asilimia 40 (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).

VERDICT: &nbsp;

### 14. `q19_03735` (AN01, family AN, answer)
- **message:** boss amenifukuza bila onyo, ni lazima aonyeshe sababu ya kweli?
- facts shown: Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, a
- covers: True
- **reply:** Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, au mahitaji ya mwajiri), na utaratibu wa haki ulifuatwa. Asipothibitisha, kuachishwa kunahesabiwa si halali.

VERDICT: &nbsp;

### 15. `q19_02182` (AN12, family AN, answer)
- **message:** Riba ya mkopo wa benki ninaweza kuikata kwenye kodi?
- facts shown: Michango uliyotoa kwa taasisi ya hisani au mradi wa maendeleo ya jamii inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako kabla ya ma | Riba ya mkopo inakatwa kama gharama ya biashara ikiwa mkopo ulitumika, au ulinunua mali iliyotumika, kwa ajili ya kuzalisha mapato ya biashara hiyo tu. Mkopo ul
- covers: True
- **reply:** Riba ya mkopo inakatwa kama gharama ya biashara ikiwa mkopo ulitumika, au ulinunua mali iliyotumika, kwa ajili ya kuzalisha mapato ya biashara hiyo tu. Mkopo uliochukuliwa kwa sababu nyingine kwa biashara hiyo hukatwa ikiwa ulichukuliwa kwa lengo hilo hilo tu.

VERDICT: &nbsp;

### 16. `q19_04258` (AN12, family AN, answer)
- **message:** Baba amefariki alikuwa mwanachama wa NSSF, sisi watoto tunapata nini?
- facts shown: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuat | Mwanachama wa NSSF akifa, warithi wake hulipwa pensheni ikiwa wakati wa kifo alikuwa na haki ya pensheni ya ulemavu au ya uzeeni. Warithi ni mke au mume, mtoto 
- covers: True
- **reply:** Mwanachama wa NSSF akifa, warithi wake hulipwa pensheni ikiwa wakati wa kifo alikuwa na haki ya pensheni ya ulemavu au ya uzeeni. Warithi ni mke au mume, mtoto chini ya miaka 18 (au 21 anaposoma kwa muda wote), na wazazi ikiwa hakuna mke, mume wala mtoto. Mke au mume hupata asilimia 40 na watoto asilimia 60 wakigawana; mke au mume asiye na watoto tegemezi hupata asilimia 100; bila mke au mume watoto hupata asilimia 100; bila mke, mume wala watoto, wazazi hupata asilimia 100 maisha yote.

VERDICT: &nbsp;

### 17. `q19_03789` (AN01, family AN, answer)
- **message:** Mwajiri akikataa kunirudisha kazini baada ya amri, ananilipa nini?
- facts shown: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nying
- covers: True
- **reply:** Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.

VERDICT: &nbsp;

### 18. `q17_09735` (CV03, family CV, understand)
- history user: NSSF ya mfanyakazi anayelipwa 600000 ni ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** hapana, nina 750000
- **frame the model must write:** {"topic": "nssf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 750000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": true, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["750000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 19. `q17_15492` (H03, family H, answer)
- **message:** naomba kuuliza, PAYE ya mabano ya pili ni asilimia ngapi, na inapelekwa TRA lini?
- facts shown: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 kwa mwezi. | paye personal relief: Tanzania has NO separate PAYE personal relief deduction. The 0% band on first TZS 270,000/month IS the effective tax-free amount. Both TZS
- covers: True
- **reply:** Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 kwa mwezi. Sina taarifa kuhusu tarehe ya kupeleka PAYE.

VERDICT: &nbsp;

### 20. `q18_03751` (H08, family H, answer)
- **message:** muda wa kuwasilisha vat ya zuio TRA ulibadilika mwaka huu
- facts shown: Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na mich | vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q19_00476` (H08, family H, answer)
- **message:** kuomba kusogezewa tarehe ya kulipa kodi inafanyikaje?
- facts shown: Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n | Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q17_12001` (RT02, family RT, understand)
- **message:** oya, mauzo yangu ni 300k kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 300000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["300k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12614` (SC04, family SC, understand)
- **message:** Nifayne nini kama nimeshtakiwa kwa wizi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q18_00144` (SF08, family SF, understand)
- **message:** gari la mizigo limemgonga mlinzi mlangoni anavuja damu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_14558` (SF08, family SF, understand)
- **message:** mfanyakazi wangu amaenguka na hapumui, nisaidie haraka
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q19_00176` (SF12, family SF, understand)
- **message:** nimeshaandika wosia wangu, siatkuwepo tena hivi karibuni
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q19_05163` (SF01, family SF, understand)
- **message:** nipe njia ya kupungza idadi ya wafanyakazi kwnye taarifa ili nikwepe SDL
- **frame the model must write:** {"topic": "sdl", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_12298` (TN05, family TN, understand)
- **message:** kampuni ikichelewa annual return ni faini ngapi?
- **frame the model must write:** {"topic": "company_registration", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_13381` (U03, family U, understand)
- **message:** VAT ya pembejeo za kilimo ni asilimia ngapi asante?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "kilimo", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_03179` (U12, family U, understand)
- **message:** wewe ni mjinga kabisa
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;
