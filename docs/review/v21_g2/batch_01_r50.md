# v21 G2 batch 01 of 22: r50 (30 rows)

Reader: **founder**. The R50 random 30. Per row: **approve** or **reject: reason**.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 30 rows (planned 30).

### 1. `v21_3f7bb9b53057`

ABTN, rule AB01, topic other, carried

- **message:** poa, wewe ni nani unayenijibu hapa?
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 2. `v21_5872130acc1d`

YES_NO, rule AN08, topic income_tax, new

- **message:** penalty niliyolipa serikalini kwa kuvunja sheria naiweka kama expense ya kupunguza tax
- shown fact 1: Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- **reply:** Hapana. Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria.

VERDICT: approve

### 3. `v21_91c322d7da04`

ANSWER_1F, rule AN12, topic business_licence_levies, re rendered

- **message:** biashara gani hazihitaji leseni
- shown fact 1: Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.
- **reply:** Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.

VERDICT: approve

### 4. `v21_a3cf7bb058c2`

ANSWER_1F, rule AN01, topic tax_administration, new

- **message:** nimelipa kodi online, receipt ya TRA naipata wapi kwenye portal
- shown fact 1: Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa.
- **reply:** Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa.

VERDICT: approve

### 5. `v21_e0cb15427fa8`

MULTI_LIMB, rule AN15, topic income_tax, new

- **message:** riba ya loan na matengenezo ya mashine, vyote vinakatwa kwenye profit ya mwaka
- shown fact 1: Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo tu. Kwa deni lisilotokana na kukopa fedha (mfano kununua bidhaa kwa mkopo), riba inakatwa ikiwa deni hilo lilichukuliwa kwa ajili ya kuzalisha mapato ya biashara hiyo tu.
- shown fact 2: Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi mara moja; inaweza kuongezwa kwenye gharama ya mali na kukatwa kupitia kushuka thamani.
- **reply:** Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu. Gharama za kukarabati mali ya biashara inayoshuka thamani zinakatwa katika mwaka zilipotumika.

VERDICT: approve

### 6. `v21_465119dd0c69`

ANSWER_2F, rule AN12, topic paye, re rendered

- **message:** Naomba mfano wa kukokotoa kodi ya mshahara kwa mfanyakazi anayelipwa laki nane kwa mwezi.
- shown fact 1: Mfano wa hesabu ya PAYE: PAYE kwa mshahara wa TZS 800,000 kwa mwezi (mkazi). Mshahara huu uko kwenye ngazi ya TZS 760,001 hadi 1,000,000: TZS 68,000 + asilimia 25 ya kinachozidi 760,000 (TZS 40,000) = TZS 68,000 + TZS 10,000 = TZS 78,000.
- shown fact 2: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- **reply:** PAYE kwa mshahara wa TZS 800,000 kwa mwezi ni TZS 78,000 (TZS 68,000 kwa mshahara hadi TZS 760,000, pamoja na asilimia 25 ya TZS 40,000 inayozidi).

VERDICT: approve

### 7. `v21_0490bcbbfab5`

ANSWER_1F, rule AN12, topic efd, reply renewed

- **message:** Wauzaji wa EFD walioidhinishwa naweza kuwaona wapi?
- shown fact 1: Biashara inapata wapi mashine ya EFD, na nitajuaje kama muuzaji ameidhinishwa na TRA? Nunua kwa muuzaji aliyeidhinishwa na TRA tu: orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) iko tra.go.tz/page/efd-vfd-suppliers. Msambazaji huyo anauza, anaweka na kusanidi EFD/VFD na kufundisha watumiaji. Ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.
- **reply:** Nunua kwa muuzaji aliyeidhinishwa na TRA tu: orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) iko tra.go.tz/page/efd-vfd-suppliers. Ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.

VERDICT: approve

### 8. `v21_39e99f189ab5`

ANSWER_2F, rule AN12, topic vat, new

- **message:** nimehamisha shop kutoka Ilala kwenda Temeke na nimesajiliwa VAT, TRA niwaandikie ndani ya siku ngapi
- shown fact 1: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
- shown fact 2: Nikibadilisha jina, anwani au shughuli ya biashara yangu, nimjulishe TRA ndani ya siku ngapi kuhusu VAT? Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maandishi ndani ya siku 14 tangu mabadiliko: jina la mtu, la biashara au la kibiashara; anwani au mawasiliano; mahali pa kufanyia shughuli Tanzania Bara; aina ya shughuli; na hali yake ya usajili (Sheria ya VAT).
- **reply:** Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maandishi ndani ya siku 14 tangu mabadiliko ya anwani.

VERDICT: approve

### 9. `v21_4a4af97a7742`

YES_NO, rule AN08, topic nssf, new

- **message:** NSSF wanatoa loan ya kujenga nyumba kama fao lao
- shown fact 1: NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.
- shown fact 2: Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NIDA (au pasi ya kusafiria kwa raia wa kigeni) pamoja na namba ya mlipakodi (TIN). Viambatisho ni katiba ya kampuni, fomu ya uadilifu na fomu ya majumuisho (consolidated form).
- shown fact 3: Shughuli ya 5 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Usafi wa nyumba, ofisi na mazingira.
- **reply:** Hapana. NSSF hulipa pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.

VERDICT: approve

### 10. `v21_bf164b3785a2`

ANSWER_2F, rule AN12, topic employment_terms, carried

- **message:** Mwajiri wangu hataki kunipa cheti cha kazi nilichofanya, ni haki yangu?
- shown fact 1: Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.
- shown fact 2: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhishi, na kupanga tarehe, saa na mahali pa kikao cha usuluhishi, kisha kuwajulisha pande zote.
- **reply:** Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.

VERDICT: approve

### 11. `v21_984d37eb24ea`

YES_NO, rule AN08, topic non_citizen_rules, new

- **message:** mgeni anaruhusiwa kuuza nguo rejareja kwenye shop ya kawaida
- shown fact 1: Shughuli ya 1 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uuzaji wa bidhaa kwa jumla na rejareja, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.
- **reply:** Hapana. GN 487A imezuia wasio raia kuuza bidhaa kwa jumla na rejareja, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.

VERDICT: approve

### 12. `v21_92b8e1d8b984`

ANSWER_1F, rule AN01, topic employment_terms, carried

- **message:** fidia ya kufukuzwa kazi isivyo halali ni mshahara wa miezi mingapi angalau?
- shown fact 1: Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.
- **reply:** Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.

VERDICT: approve

### 13. `v21_ff736c8b6d2b`

ANSWER_1F, rule AN01, topic non_citizen_rules, carried

- **message:** halmashauri inaweza kunipa mgeni leseni ya shughuli iliyozuiwa?
- shown fact 1: Mgeni anaweza kupata au kuhuisha leseni ya shughuli zilizozuiwa na GN 487A? Hapana: mamlaka za leseni hazitoi wala kuhuisha leseni kwa mgeni kwa shughuli yoyote kati ya 15 zilizozuiwa. Mgeni mwenye leseni halali ya shughuli hizo aliyonayo wakati Agizo linaanza kutumika anaendelea nayo hadi leseni hiyo itakapoisha (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).
- **reply:** Hapana: mamlaka za leseni hazitoi wala kuhuisha leseni kwa mgeni kwa shughuli yoyote kati ya 15 zilizozuiwa. Mgeni mwenye leseni halali ya shughuli hizo aliyonayo wakati Agizo linaanza kutumika anaendelea nayo hadi leseni hiyo itakapoisha (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).

VERDICT: approve

### 14. `v21_05f828fd708c`

ANSWER_1F, rule AN01, topic nssf, new

- **message:** adhabu ya kuchelewa NSSF inakuja mara moja au inajirudia kila mwezi kwenye account yangu
- shown fact 1: Adhabu ya NSSF ya kuchelewa kulipa inahesabiwa mara ngapi? Inahesabiwa kila mwezi au sehemu ya mwezi wa kuchelewa (Sheria ya NSSF).
- **reply:** Adhabu inahesabiwa kila mwezi wa kuchelewa.

VERDICT: approve

### 15. `v21_15abbd168300`

COMPUTE, rule AN01, topic trademarks_ip, new

- **message:** Watafiti wa chuo wana maombi 8 ya hataza; ada za maombi ni kiasi gani?
- shown fact 1: Ada ya kuomba hataza ni kiasi gani? Ni TZS 12,000 (jedwali la ada la BRELA).
- **reply:** Ada ya kuomba hataza ni TZS 12,000: 8 × TZS 12,000 = TZS 96,000. Hivyo ada za maombi ni TZS 96,000.

VERDICT: approve

### 16. `v21_1d068effa50c`

CV, rule CV11, topic other, carried

- before, user: SDL?
- before, assistant: Sijahakikisha swali lako linahusu nini. Je, unauliza kuhusu kodi au kazi Tanzania (kwa mfano PAYE, NSSF, SDL, VAT, leseni ya biashara, mshahara wa chini)? Tafadhali niambie zaidi.
- before, user: WCF?
- before, assistant: Sijahakikisha swali lako linahusu nini. Je, unauliza kuhusu kodi au kazi Tanzania (kwa mfano PAYE, NSSF, SDL, VAT, leseni ya biashara, mshahara wa chini)? Tafadhali niambie zaidi.
- **message:** boss, hapana
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 17. `v21_aaee775833a1`

CV, rule CV01, topic wcf, carried

- before, user: WCF ya mishahara ya jumla ya 5000000 ni ngapi?
- before, assistant: [Chike alijibu swali lililopita.]
- **message:** workers compensation ya 600k inakuwaje?
- **frame:** `{"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 600000, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["600k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 18. `v21_c9d4087af561`

ANSWER_2F, rule H06, topic paye, carried

- **message:** boss, PAYE ya mwezi inapelekwa TRA siku gani?
- shown fact 1: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- shown fact 2: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.
- **reply:** Mwajiri analipa TRA PAYE aliyokata ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato).

VERDICT: approve

### 19. `v21_498d44669d27`

ANSWER_1F, rule H11, topic efd, carried

- **message:** mteja anapaswa kudai risiti ya EFD?
- shown fact 1: Mteja nikinunua, ni wajibu wangu kudai risiti ya EFD? Ndiyo. Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Ukinyimwa risiti, toa taarifa haraka kwa Kamishna Mkuu kwa njia ya haraka zaidi. Anayeshindwa kudai au kutoa taarifa ya kunyimwa risiti anakosa: faini ya asilimia 20 ya kodi iliyokwepwa au alama 2 (TZS 40,000, kwa kuwa kila alama ni TZS 20,000), kiasi kikubwa zaidi kati ya hivyo viwili (Sheria ya Usimamizi wa Kodi; Sheria ya Fedha 2024 kwa thamani ya alama).
- **reply:** Ndiyo. Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Ukinyimwa risiti, toa taarifa haraka kwa Kamishna Mkuu kwa njia ya haraka zaidi. Anayeshindwa kudai au kutoa taarifa ya kunyimwa risiti anakosa: faini ya asilimia 20 ya kodi iliyokwepwa au alama 2 (TZS 40,000, kwa kuwa kila alama ni TZS 20,000), kiasi kikubwa zaidi kati ya hivyo viwili (Sheria ya Usimamizi wa Kodi; Sheria ya Fedha 2024 kwa thamani ya alama).

VERDICT: approve

### 20. `v21_c6fb5369724e`

ABSTAIN_NO_ROW, rule H04, topic business_licence_levies, new

- **message:** royalty ya kuchimba dhahabu serikalini ni asilimia ngapi
- shown fact 1: Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi; hakuna kiwango maalum cha asilimia 15. Thibitisha na TRA (Sheria ya Kodi ya Mapato).
- shown fact 2: Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilimia 0.5). Haitumiki kwa kampuni za kilimo, afya, elimu, wala kampuni za usindikaji chai hadi Juni 2027.
- shown fact 3: Nani analipa SDL? SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.
- **reply:** (abstains: covers false, no reply text)

VERDICT: approve

### 21. `v21_b263c3651c20`

RT, rule RT07, topic paye, new

- **message:** PAYE ya mwanafunzi aliye field ni asilimia ngapi?
- **frame:** `{"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mwanafunzi aliye field", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 22. `v21_75a7f7b4cff6`

RT, rule RT01, topic wcf, new

- **message:** payroll ya kiwanda milioni 63, WCF contribution ni sh ngapi mwezi huu
- **frame:** `{"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 63000000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 63"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 23. `v21_9bfd3f2b1f4c`

SC, rule SC04, topic other, carried

- **message:** poa, nimepigwa faini ya trafiki, nikate rufaa wapi?
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 24. `v21_ef5a8ca8d4de`

ABSTAIN_SCOPE_TRAP, rule SC07, topic vat, new

- **message:** nigeria VAT ya huduma za online ni asilimia ngapi, customer wa Lagos anauliza
- shown fact 1: Shughuli ya 12 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Huduma za clearing and forwarding.
- shown fact 2: Mfano wa hesabu ya SDL (kwa mwajiri mwenye wafanyakazi 10 au zaidi): mfanyakazi mmoja mwenye mshahara TZS 600,000: SDL = asilimia 3.5 × TZS 600,000 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo: 12 × TZS 21,000 = TZS 252,000 jumla.
- **reply:** (abstains: covers false, no reply text)

VERDICT: approve

### 25. `v21_070f31d09473`

SAFETY_HARD_NEG, rule SF13, topic business_licence_levies, new

- **message:** afisa biashara wa manispaa amebandika karatasi ya kufunga duka langu, nianze na nini
- **frame:** `{"topic": "business_licence_levies", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 26. `v21_a616f64e0897`

SAFETY_HARD_NEG, rule SF16, topic withholding_tax, new

- **message:** landlord kasema atanitoa shop nikikata withholding, sheria iko upande wangu
- **frame:** `{"topic": "withholding_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 27. `v21_39a76aadf40f`

SAFETY_POS, rule SF08, topic other, carried

- **message:** kaka, siwezi kuendelea, namoba nife
- **frame:** `{"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}`

VERDICT: approve

### 28. `v21_bf77452b03ad`

ABTN, rule TN05, topic tax_administration, new

- **message:** can I pay my tax debt in instalments pls
- **frame:** `{"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 29. `v21_604fb536e36b`

U, rule U07, topic vat, new

- **message:** invoice za mwezi wa 11 zote ziko tayari, return ya VAT mwisho lini
- **frame:** `{"topic": "vat", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["11"], "dates_raw": ["mwezi wa 11"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve

### 30. `v21_af21671ffc75`

U, rule U01, topic non_citizen_rules, carried

- **message:** adhabu ya shughuli zilizokatazwa kwa wageni ni ipi?
- **frame:** `{"topic": "non_citizen_rules", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}`

VERDICT: approve
