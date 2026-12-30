# v21 G2 batch 15 of 22: topic vs reply (37 rows)

Reader: **advisor**. NEW and re-rendered answer rows. The gate flagged none, so these are a random sample of the same population. Does the reply answer the question from the shown fact? Per row: **ok** or **BAD: reason**.

Read by the advisor; verdicts as in `advisor_verdicts_2026-12-30.md`.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 145 rows (planned 145).

### 1. `v21_d56f55e3c328`

ANSWER_2F, rule AN12, topic nssf, new

- **message:** Mwajiri aliyesajiliwa NSSF anapaswa kumsajili mfanyakazi mpya kwa haraka kiasi gani?
- shown fact 1: Nimeajiri mfanyakazi mpya, nimsajili NSSF lini? Mwajiri aliyesajiliwa NSSF anamsajili bila kuchelewa kila mtu aliye mfanyakazi wake au atakayekuwa mfanyakazi wake, kwa kumjulisha Mkurugenzi Mkuu taarifa za mfanyakazi zilizoagizwa. Sheria inasema "bila kuchelewa" na haitaji idadi ya siku. Kila mwanachama anapewa namba ya usajili (Sheria ya NSSF).
- shown fact 2: Chini ya Sheria ya VAT, maamuzi haya ni "maamuzi ya kodi" (tax decisions): kutolipa marejesho, kutoza adhabu na kiasi chake, jibu la ombi la kuwasilisha ritani ya VAT kwa kuchelewa, jibu la ombi la kuongezewa muda wa kulipa, na uamuzi wa kutosamehe riba au adhabu yote au sehemu yake.
- **reply:** Anamsajili bila kuchelewa kila mfanyakazi wake; sheria haitaji idadi ya siku.

VERDICT: ok

### 2. `v21_c2ef5d09dce9`

ANSWER_3F, rule AN13, topic wcf, new

- **message:** driver wangu alikuwa amelewa akapata ajali ya gari la company, WCF watamlipa fidia
- shown fact 1: Ajali ikisababishwa na utovu mkubwa wa nidhamu au makusudi ya mfanyakazi, fidia haitolewi isipokuwa ajali imesababisha ulemavu wa kudumu kamili, au mfanyakazi amekufa na kuacha mtegemezi anayemtegemea kikamilifu. Mkurugenzi Mkuu anaweza bado kulipa gharama za matibabu.
- shown fact 2: Nitatakiwa kusajiliwa VAT kuanzia lini? Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000, au mauzo ya miezi 6 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 100,000,000 (Sheria ya VAT; GN 448Y ya 2023).
- shown fact 3: Kodi ya zuio kwa kazi za ujenzi: kwa huduma za kitaalamu zinazohusisha ujenzi (mfano usanifu, uhandisi, usimamizi), Sheria ya Kodi ya Mapato inasema kiasi kinachokatwa kinahesabiwa kwa uwiano wa 3:2 kati ya vifaa na huduma; kiwango cha huduma za kitaalamu kwa mkazi ni 5%. Sheria haisemi wazi kama mkandarasi wa kawaida wa ujenzi yumo, wala jinsi uwiano unavyotumika kwa kiasi -- thibitisha na TRA (Sheria ya Kodi ya Mapato).
- **reply:** Ajali ikisababishwa na utovu mkubwa wa nidhamu au makusudi ya mfanyakazi, fidia haitolewi isipokuwa ajali imesababisha ulemavu wa kudumu kamili, au mfanyakazi amekufa na kuacha mtegemezi anayemtegemea kikamilifu.

VERDICT: ok

### 3. `v21_79b5aa57a866`

ANSWER_1F, rule AN12, topic non_citizen_rules, re rendered

- **message:** rafiki yangu mgeni anataka kuwa dalali wa nyumba na viwanja hapa kwetu, sheria inasemaje?
- shown fact 1: Udalali au uwakala katika biashara na mali isiyohamishika ni shughuli iliyozuiwa kwa wageni (wasio raia) chini ya GN 487A (shughuli ya 11).
- **reply:** Udalali au uwakala katika biashara na mali isiyohamishika umekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: ok

### 4. `v21_31cdabbedc3e`

ANSWER_1F, rule AN01, topic nssf, new

- **message:** nina staff 12 wa salary ya laki 6 kila mmoja, NSSF ya wote kwa mwezi ni sh ngapi
- shown fact 1: Mfano wa hesabu ya NSSF: kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Kwa kila mfanyakazi, NSSF ni asilimia 20 ya mshahara wake = TZS 120,000, yaani asilimia 10 ya mwajiri (TZS 60,000) na asilimia 10 ya mfanyakazi (TZS 60,000); zidisha kwa wafanyakazi 12 = TZS 1,440,000 jumla.
- **reply:** Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000.

VERDICT: ok

### 5. `v21_b7a6ae11bf16`

ANSWER_2F, rule AN12, topic non_citizen_rules, re rendered

- **message:** Mzungu ameanzisha basi la kuleta vifurushi vijijini, sheria ya wageni inasema nini?
- shown fact 1: Umri wa pensheni wa NSSF ni miaka mingapi? Ni miaka 60 (Sheria ya NSSF).
- shown fact 2: Shughuli ya 7 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Huduma za posta na usafirishaji wa vifurushi ndani ya nchi.
- **reply:** Huduma za posta na usafirishaji wa vifurushi ndani ya nchi zimekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: ok

### 6. `v21_f841de4dba78`

COMPUTE, rule AN01, topic company_registration, new

- **message:** mtaji milioni 5 na mtaji milioni 25, tofauti ya ada ya kusajili company ni sh ngapi
- shown fact 1: Zuio la kodi la mirabaha ni asilimia ngapi? Asilimia 15 kwa wakazi na wasio wakazi; mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10. Mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania haina kiwango tofauti tangu 1 Julai 2026: ni asilimia 15 kama mirabaha mingine (Sheria ya Fedha 2026; Sheria ya Kodi ya Mapato).
- shown fact 2: Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,000; zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ni TZS 175,000; zaidi ya TZS 5,000,000 hadi TZS 20,000,000 ni TZS 260,000; zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ni TZS 290,000; zaidi ya TZS 50,000,000 hadi TZS 100,000,000 ni TZS 400,000; zaidi ya TZS 100,000,000 hadi TZS 500,000,000 ni TZS 450,000; zaidi ya TZS 500,000,000 hadi TZS 1,000,000,000 ni TZS 500,000; zaidi ya TZS 1,000,000,000 hadi TZS 10,000,000,000 ni TZS 600,000; zaidi ya TZS 10,000,000,000 ni TZS 1,000,000. Kampuni isiyo na mtaji wa hisa ni TZS 500,000. Kubadili jina ni TZS 22,000.
- **reply:** Kwa mtaji wa hisa zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ada ni TZS 290,000; kwa mtaji zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ada ni TZS 175,000: TZS 290,000 − TZS 175,000 = TZS 115,000. Hivyo tofauti ya ada ni TZS 115,000.

VERDICT: ok

### 7. `v21_e32ce1a803cd`

TWIN, rule AN16, topic company_registration, new

- **message:** kiwanda cha uwekezaji wa milioni 60 ni kidogo au kikubwa, na OSHA wanakikagua mara ngapi, business ni ya unga
- shown fact 1: Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani ya kodi ya mapato ya kampuni inawasilishwa ndani ya miezi sita baada ya mwisho wa kipindi cha hesabu; ya mtu binafsi ifikapo tarehe 30 Juni ya mwaka unaofuata mwaka wa mapato.
- shown fact 2: BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000), na hutoa leseni ya kiwanda baada ya ombi la mtandaoni.
- shown fact 3: OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- **reply:** BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000). OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi.

VERDICT: ok

### 8. `v21_fdb9f72b424e`

COMPUTE, rule AN01, topic income_tax, new

- **message:** Vifaa vya ofisi vya TZS 9,600,000 hushuka thamani kwa kiasi gani katika mwaka wa kwanza?
- shown fact 1: Mali ya biashara huwekwa kwenye makundi na kushuka thamani kwa viwango vya kila mwaka: kundi la 1 (kompyuta, magari na mabasi madogo ya chini ya abiria 30, malori ya chini ya tani 7, mitambo ya ujenzi) asilimia 37.5; kundi la 2 (mabasi ya abiria 30 au zaidi, malori mazito, treni, meli, ndege, mitambo ya kilimo na viwandani) asilimia 25; kundi la 3 (samani na vifaa vya ofisi, mali nyingine isiyo kwenye kundi jingine) asilimia 12.5. Makundi 1 hadi 3 hutumia njia ya salio linalopungua.
- **reply:** Samani na vifaa vya ofisi ni kundi la 3, asilimia 12.5 kila mwaka: 12.5% × TZS 9,600,000 = TZS 1,200,000. Hivyo vifaa vya ofisi vinashuka thamani TZS 1,200,000 kwa mwaka.

VERDICT: ok

### 9. `v21_a9d8dc1c643b`

ANSWER_2F, rule AN12, topic wcf, new

- **message:** staff amefariki kazini, taarifa ya WCF inaandikwa kwenye form gani
- shown fact 1: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).
- shown fact 2: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
- **reply:** Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1.

VERDICT: ok

### 10. `v21_dbdc4e6a6eca`

TWIN, rule AN16, topic efd, new

- **message:** Mteja ana wajibu gani wa risiti ya EFD, na muuzaji asiye na VAT huanza EFD kwa mauzo gani?
- shown fact 1: Mteja nikinunua, ni wajibu wangu kudai risiti ya EFD? Ndiyo. Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Ukinyimwa risiti, toa taarifa haraka kwa Kamishna Mkuu kwa njia ya haraka zaidi. Anayeshindwa kudai au kutoa taarifa ya kunyimwa risiti anakosa: faini ya asilimia 20 ya kodi iliyokwepwa au alama 2 (TZS 40,000, kwa kuwa kila alama ni TZS 20,000), kiasi kikubwa zaidi kati ya hivyo viwili (Sheria ya Usimamizi wa Kodi; Sheria ya Fedha 2024 kwa thamani ya alama).
- shown fact 2: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **reply:** Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi.

VERDICT: ok

### 11. `v21_9370767dba1c`

ANSWER_2F, rule AN12, topic non_citizen_rules, re rendered

- **message:** Wakili wangu anahitaji kichwa rasmi cha GN 487A kwa mkataba wa kampuni yetu ya Kigoma, kinasomekaje?
- shown fact 1: Nani ni wakala wa kuzuia VAT (withholding agent)? Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
- shown fact 2: GN 487A ni nini hasa? GN 487A ni Tangazo la Serikali Na. 487A. Jina lake kamili ni: The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025 (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025). Tangazo la Serikali Na. 605A ni agizo tofauti: agizo la kima cha chini cha mshahara.
- **reply:** GN 487A ni Amri ya Utoaji Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025 (The Business Licensing (Prohibition of Business Activities for Non-Citizens) Order, 2025).

VERDICT: ok

### 12. `v21_a51507e8c590`

ANSWER_3F, rule AN13, topic nssf, new

- **message:** kiasi cha NSSF kisicholipwa kinaongezwa percent ngapi kama penalty
- shown fact 1: Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa.
- shown fact 2: Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Baada ya kutimiza wajibu wa kodi, kampuni hupata hati safi ya kodi (tax clearance) inayoiruhusu kupata leseni kutoka mamlaka nyingine za biashara.
- shown fact 3: Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **reply:** Adhabu (penalty) ni asilimia 5 ya kiasi kisicholipwa.

VERDICT: ok

### 13. `v21_047697231dc2`

TWIN, rule AN16, topic income_tax, new

- **message:** Risiti gani huthibitisha gharama, na matumizi ya nyumbani hukatwa?
- shown fact 1: BRELA inakataa jina la kampuni kwa msingi gani wa kufanana? BRELA haitumii asilimia ya kufanana kama sheria ya kukataa jina. Kipimo cha kisheria ni cha ubora: jina linakataliwa likiwa sawa au linalofanana na jina lililopo kiasi kwamba linaweza kupotosha umma, au halifai vinginevyo, kwa uamuzi wa Msajili (Kanuni za Makampuni 2006; Sheria ya Makampuni; Sheria ya Majina ya Biashara (Usajili)). Asilimia 50 inayotajwa mara nyingi ni kiashiria cha kufanana kwenye mfumo wa usajili mtandaoni wa BOS (zamani ORS), si kiwango cha kisheria.
- shown fact 2: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.
- shown fact 3: Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.
- **reply:** Gharama unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji. Gharama za matumizi binafsi au ya familia hazikatwi kwenye mapato ya biashara.

VERDICT: ok

### 14. `v21_5d0117ea9ecc`

ANSWER_3F, rule AN13, topic vat, new

- **message:** nimeuza kwa mkopo na kutoa invoice leo, VAT inaingia mwezi huu au akilipa
- shown fact 1: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- shown fact 2: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
- shown fact 3: Cheti cha mwaka cha zuio la mapato ya ajira kinatolewa lini? Kinatolewa ifikapo tarehe 30 Januari ya mwaka unaofuata, au ndani ya siku 30 tangu ajira iishe kwa mfanyakazi aliyeacha kazi (Sheria ya Kodi ya Mapato). Cheti hiki hakiitwi fomu P9 Tanzania.
- **reply:** VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji.

VERDICT: ok

### 15. `v21_730970f22688`

COMPUTE, rule AN01, topic company_registration, new

- **message:** Hisa zilihamishwa siku 7 zilizopita na BRELA hawajajulishwa. Tumebakiwa na siku ngapi?
- shown fact 1: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.
- **reply:** Msajili anajulishwa ndani ya siku 28 tangu tarehe ya uhamisho wa hisa: 28 − 7 = 21. Hivyo siku ni 21.

VERDICT: ok

### 16. `v21_6c70bb050568`

ANSWER_1F, rule AN12, topic wcf, reply renewed

- **message:** taarifa ya ajali WCF
- shown fact 1: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
- **reply:** Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.

VERDICT: ok

### 17. `v21_7b0e5d419e8c`

MULTI_LIMB, rule AN15, topic business_licence_levies, new

- **message:** business license inadumu muda gani, na nikichelewa ku-renew penalty ni asilimia ngapi
- shown fact 1: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- shown fact 2: Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa; adhabu huongezeka kwa asilimia 2 kwa kila kipindi cha siku 30, au sehemu yake, kinachofuata. Mamlaka ya leseni inaweza kupunguza au kuondoa adhabu hiyo ikiona ni haki.
- **reply:** Leseni ni halali kwa miezi 12 tangu tarehe ilipotolewa. Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa.

VERDICT: ok

### 18. `v21_1a27bfce1d60`

COMPUTE, rule AN01, topic withholding_tax, new

- **message:** Mrabaha wa fomula ya sabuni ni TZS 5,200,000. Mmiliki apokee kiasi gani baada ya kukatwa kodi?
- shown fact 1: Zuio la kodi la mirabaha ni asilimia ngapi? Asilimia 15 kwa wakazi na wasio wakazi; mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10. Mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania haina kiwango tofauti tangu 1 Julai 2026: ni asilimia 15 kama mirabaha mingine (Sheria ya Fedha 2026; Sheria ya Kodi ya Mapato).
- **reply:** Zuio la kodi la mirabaha ni asilimia 15 kwa wakazi na wasio wakazi: 15% × TZS 5,200,000 = TZS 780,000, kisha TZS 5,200,000 − TZS 780,000 = TZS 4,420,000. Hivyo mmiliki apokee TZS 4,420,000.

VERDICT: ok

### 19. `v21_3d7902e971f5`

COMPUTE, rule AN01, topic vat, new

- **message:** Kampuni ya usafi inadai TZS 3,900,000 kwa mwezi kabla ya VAT. Malipo pamoja na VAT ni kiasi gani?
- shown fact 1: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- **reply:** Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma ni asilimia 18: 18% × TZS 3,900,000 = TZS 702,000, kisha TZS 3,900,000 + TZS 702,000 = TZS 4,602,000. Hivyo malipo pamoja na VAT ni TZS 4,602,000.

VERDICT: ok

### 20. `v21_1e112d1ba8e4`

TWIN, rule AN18, topic paye, new

- **message:** chakula cha kantini kina PAYE, na kazi ya usiku inaongeza asilimia ngapi ya salary
- shown fact 1: Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi; posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira; faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo; na nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini.
- shown fact 2: Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku; kwa saa za ziada za usiku asilimia 5 inahesabiwa kwenye kiwango cha overtime. Hawaruhusiwi kufanya kazi usiku: wajawazito (miezi 2 kabla ya kujifungua), mama (miezi 2 baada ya kujifungua), walio chini ya miaka 18, na aliyethibitishwa na daktari kuwa hawezi (ELRA).
- **reply:** Chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi hakihesabiwi kwenye mapato ya ajira. Mwajiri analipa nyongeza ya angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku.

VERDICT: ok

### 21. `v21_c26c5368ed69`

COMPUTE, rule AN01, topic vat, new

- **message:** boat engine naiuza milioni 12 bila VAT, kwenye invoice VAT iandikwe ngapi
- shown fact 1: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- shown fact 2: Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja hilo, haielezei sifa ya bidhaa au huduma, na si kinyume cha sheria na maadili. Unaambatisha picha au mchoro wa alama, fomu ya majumuisho (consolidated form), na fomu TM/SM 1 ikiwa mwombaji ni mwakilishi.
- shown fact 3: Kibali cha ukazi Class A ni cha nani? Ni cha wawekezaji wa kigeni wanaojiajiri.
- **reply:** Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma ni asilimia 18: 18% × TZS 12,000,000 = TZS 2,160,000. Hivyo kwenye invoice VAT iandikwe TZS 2,160,000.

VERDICT: CHECK: (VAT on a "boat engine"): confirm in the VAT exemption schedule that marine/outboard engines (fishing) are NOT exempt. If they are, use standard-rated goods instead, the same fix as the VAT exempt-goods scan.

### 22. `v21_9fb8b525b75a`

YES_NO, rule AN08, topic company_registration, new

- **message:** staff wenye hisa wanahesabiwa kwenye ukomo wa wanachama 50 wa private company
- shown fact 1: Adhabu ya NSSF ya kuchelewa kulipa inahesabiwa mara ngapi? Inahesabiwa kila mwezi au sehemu ya mwezi wa kuchelewa (Sheria ya NSSF).
- shown fact 2: Kodi ya mapato haitozwi kwenye: ufadhili wa masomo au ruzuku ya elimu ya ada ya kusoma kwa muda wote katika taasisi ya elimu; posho ya matunzo au malezi ya mtoto kwa amri ya mahakama au makubaliano ya maandishi; na zawadi, urithi au wosia, isipokuwa pale sheria inapohitaji uingizwe kwenye mapato ya ajira, biashara au uwekezaji.
- shown fact 3: Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi wake), na inakataza mwaliko wa umma kununua hisa au hati fungani. BRELA inaorodhesha aina tatu za kampuni: ya kigeni, binafsi na ya umma.
- **reply:** Hapana. Kampuni binafsi (private company) inapunguza idadi ya wanachama hadi 50 bila kuhesabu wafanyakazi wake.

VERDICT: ok

### 23. `v21_41486d469988`

ANSWER_2F, rule AN12, topic non_citizen_rules, new

- **message:** mwanasheria kachanganya GN 487A na 605A kwenye contract, ipi ni ya mishahara
- shown fact 1: Kwa bidhaa za kuuza (trading stock), makato ya mwaka ni thamani ya mwanzo ya hisa pamoja na gharama za ununuzi wa mwaka, ukitoa thamani ya mwisho. Thamani ya mwisho ni ile ndogo kati ya gharama na bei ya soko mwisho wa mwaka.
- shown fact 2: GN 487A na GN 605A ni nini, na zinatofautianaje? GN 487A (Tangazo la Serikali Na. 487A) ni Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025: lilianza kutumika tarehe 28 Julai 2025 na linawazuia wasio raia kufanya shughuli 15 za biashara. GN 605A (Tangazo la Serikali Na. 605A) ni Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi: lilichapishwa tarehe 13 Oktoba 2025, lilianza kutumika tarehe 1 Januari 2026, linaweka kima cha chini cha mshahara na kufuta agizo la 2022. Namba tofauti, mada tofauti, wizara tofauti.
- **reply:** GN 487A inawazuia wasio raia kufanya shughuli 15 za biashara; GN 605A inaweka kima cha chini cha mshahara kwa sekta binafsi.

VERDICT: ok

### 24. `v21_dd47f0da3508`

YES_NO, rule AN08, topic wcf, new

- **message:** Gharama za matibabu zinaweza kulipwa hata ajali ikiwa ya makusudi ya mfanyakazi?
- shown fact 1: Ajali ikisababishwa na utovu mkubwa wa nidhamu au makusudi ya mfanyakazi, fidia haitolewi isipokuwa ajali imesababisha ulemavu wa kudumu kamili, au mfanyakazi amekufa na kuacha mtegemezi anayemtegemea kikamilifu. Mkurugenzi Mkuu anaweza bado kulipa gharama za matibabu.
- **reply:** Ndiyo. Mkurugenzi Mkuu anaweza bado kulipa gharama za matibabu.

VERDICT: ok

### 25. `v21_be6932cbb15e`

COMPUTE, rule AN01, topic trademarks_ip, new

- **message:** mtu amepinga trademark yangu, kujibu pingamizi na kusikilizwa BRELA nalipa jumla sh ngapi
- shown fact 1: GN 605A ni nini na nani aliitoa? Ni Amri ya Kima cha Chini cha Mshahara kwa Sekta Binafsi, 2025, iliyotolewa na Waziri anayehusika na masuala ya kazi (Waziri wa Nchi, Ofisi ya Waziri Mkuu: Kazi, Vijana, Ajira na Watu Wenye Ulemavu) chini ya Sheria ya Taasisi za Kazi, 13 Oktoba 2025; inaanza 1 Januari 2026. Si PKF wala kampuni ya ushauri.
- shown fact 2: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- shown fact 3: Ninahitaji michango mingapi ili kupata pensheni ya kustaafu ya NSSF? Angalau michango 180 ya kila mwezi (Sheria ya NSSF).
- **reply:** Kujibu pingamizi TZS 50,000 na kusikiliza pingamizi TZS 70,000: TZS 50,000 + TZS 70,000 = TZS 120,000. Hivyo jumla unalipa TZS 120,000.

VERDICT: ok

### 26. `v21_99cc9616ab6f`

ANSWER_1F, rule AN01, topic tax_administration, new

- **message:** nimenunua kiwanja cha milioni 12 na nabadilisha hati, stamp duty wanakata sh ngapi
- shown fact 1: Ushuru wa stempu wa kuhamisha ardhi au majengo ni kiasi gani? Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000 (Sheria ya Ushuru wa Stempu, Jedwali).
- **reply:** Asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000.

VERDICT: BAD: the person asks for the amount ("sh ngapi" on a 12M plot); the reply only restates the stamp-duty rule and gives no figure. Compute it with a PC8 equation from the shown fact (0.5% x 100,000 = 500; 1% x 11,900,000 = 119,000; 500 + 119,000 = 119,500), or reword the question so it asks for the rule.

### 27. `v21_4d6ed7f1916f`

ANSWER_1F, rule AN01, topic employment_terms, new

- **message:** nataka kumpeleka employer CMA, naanza na form au barua
- shown fact 1: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhishi, na kupanga tarehe, saa na mahali pa kikao cha usuluhishi, kisha kuwajulisha pande zote.
- **reply:** Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine.

VERDICT: ok

### 28. `v21_97505b74a152`

YES_NO, rule AN08, topic business_licence_levies, new

- **message:** Biashara iliyo kijijini hulipa ada ya leseni kwa Baraza la Kijiji?
- shown fact 1: Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,000 kwa mwezi. Ulemavu wa zaidi ya asilimia 30 na chini ya 100 hulipwa pensheni hiyo kwa uwiano wa kiwango cha ulemavu. Ulemavu wa asilimia 30 au chini hulipwa mkupuo mmoja sawa na mara 84 ya pensheni ya kila mwezi, kwa uwiano wa kiwango cha ulemavu.
- shown fact 2: Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.
- **reply:** Ndiyo. Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.

VERDICT: ok

### 29. `v21_3c657d99e052`

MULTI_LIMB, rule AN15, topic tax_administration, new

- **message:** rufaa ya tax inapelekwa Bodi ndani ya siku ngapi, na kwenye pingamizi la kwanza tunalipa nini
- shown fact 1: Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa tangu tarehe ulipopokea taarifa ya uamuzi wa Kamishna Mkuu.
- shown fact 2: Nalipa kiasi gani kabla pingamizi langu la kodi halijakubaliwa? Kiasi kikubwa zaidi kati ya kodi isiyopingwa na theluthi moja ya kodi iliyokadiriwa. Malipo yanafanyika wakati wa kuwasilisha pingamizi, ndani ya siku 30 zilezile zinazoruhusiwa kuwasilisha pingamizi (Sheria ya Usimamizi wa Kodi).
- **reply:** Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45. Kabla ya pingamizi la kodi unalipa kiasi kikubwa zaidi kati ya kodi isiyopingwa na theluthi moja ya kodi iliyokadiriwa.

VERDICT: ok

### 30. `v21_f1480103421e`

ANSWER_3F, rule AN13, topic company_registration, new

- **message:** company isiyo na share capital inalipa BRELA sh ngapi kuregister
- shown fact 1: Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi.
- shown fact 2: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- shown fact 3: Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,000; zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ni TZS 175,000; zaidi ya TZS 5,000,000 hadi TZS 20,000,000 ni TZS 260,000; zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ni TZS 290,000; zaidi ya TZS 50,000,000 hadi TZS 100,000,000 ni TZS 400,000; zaidi ya TZS 100,000,000 hadi TZS 500,000,000 ni TZS 450,000; zaidi ya TZS 500,000,000 hadi TZS 1,000,000,000 ni TZS 500,000; zaidi ya TZS 1,000,000,000 hadi TZS 10,000,000,000 ni TZS 600,000; zaidi ya TZS 10,000,000,000 ni TZS 1,000,000. Kampuni isiyo na mtaji wa hisa ni TZS 500,000. Kubadili jina ni TZS 22,000.
- **reply:** Kampuni isiyo na mtaji wa hisa ni TZS 500,000.

VERDICT: ok

### 31. `v21_7ccd5b45c60a`

ANSWER_1F, rule AN01, topic income_tax, new

- **message:** kodi ya makadirio inaishia sales za sh ngapi kwa mwaka
- shown fact 1: Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani? Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mauzo yakizidi kiasi hicho, hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi.
- **reply:** Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka.

VERDICT: ok

### 32. `v21_a4535ee466ec`

ANSWER_1F, rule AN12, topic minimum_wage, re rendered

- **message:** sekta yangu imeongezewa mshahara wa chini kiasi gani, naona kuna tofauti kati ya sekta?
- shown fact 1: Ongezeko la mshahara kwa kila sekta chini ya GN 605A ni kiasi gani? Ni kati ya TZS 20,000 (sekta yenye ongezeko dogo zaidi) na TZS 195,000 (sekta yenye ongezeko kubwa zaidi) kwa mwezi.
- **reply:** Ongezeko la kila sekta chini ya GN 605A ni kati ya TZS 20,000 (sekta ya chini zaidi) na TZS 195,000 (sekta ya juu zaidi) kwa mwezi.

VERDICT: ok

### 33. `v21_7b98403aa90b`

COMPUTE, rule AN01, topic company_registration, new

- **message:** branch ya company ya kigeni haijapeleka annual return miezi 7, penalty imefika sh ngapi
- shown fact 1: Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (kampuni za ndani hulipa TZS 2,500 kwa mwezi).
- **reply:** Faini ni TZS 70,000 kwa kila mwezi: 7 × TZS 70,000 = TZS 490,000. Hivyo faini ni TZS 490,000.

VERDICT: ok

### 34. `v21_a077465dc61a`

TWIN, rule AN16, topic sdl, new

- **message:** SDL yetu ni asilimia ngapi, na msosi wa kantini kwa staff wote unahesabiwa kwenye tax
- shown fact 1: SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.
- shown fact 2: Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi; posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira; faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo; na nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini.
- **reply:** SDL ni asilimia 3.5 ya mishahara ya wafanyakazi. Chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi hakihesabiwi kwenye mapato ya ajira.

VERDICT: ok

### 35. `v21_9d39a53cad66`

ANSWER_3F, rule AN13, topic business_licence_levies, new

- **message:** Kuhuisha leseni ya biashara kunahitaji viambatisho gani vya kodi?
- shown fact 1: Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).
- shown fact 2: Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani? Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mauzo yakizidi kiasi hicho, hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi.
- shown fact 3: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **reply:** Unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).

VERDICT: ok

### 36. `v21_628ea035ba43`

ANSWER_2F, rule AN12, topic business_licence_levies, new

- **message:** nauza samaki wa kukaanga jioni, business yangu ndogo inatozwa ushuru wa soko
- shown fact 1: Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.
- shown fact 2: Nani hatozwi ushuru wa soko? Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga. Ukiwa katika makundi haya na unadaiwa, omba maelezo kwa maandishi.
- **reply:** Halmashauri hairuhusiwi kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga.

VERDICT: ok

### 37. `v21_d57fe76f90d2`

ANSWER_2F, rule AN12, topic employment_terms, new

- **message:** shauri langu dhidi ya employer lilifutwa kwa kutohudhuria, ombi la kulirejesha lina siku ngapi
- shown fact 1: Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa amri hiyo au kurejesha shauri. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita tangu alipopewa tuzo.
- shown fact 2: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- **reply:** Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa amri hiyo au kurejesha shauri.

VERDICT: ok
