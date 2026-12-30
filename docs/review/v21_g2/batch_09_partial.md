# v21 G2 batch 09 of 22: partial (40 rows)

Reader: **founder**. A PARTIAL row and its fully covered twin. Is the missing part really missing in the first, and answered in the second? Per row: **ok** or **BAD: reason**.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 120 rows (planned 120).

### 1. `v21_2030720cca0f`

PARTIAL, rule AN16, topic vat, new

- **message:** nachapisha vitabu, vina VAT, na kalamu ninazouza kwa kiwango cha kawaida ni asilimia ngapi, customer ni shule
- shown fact 1: Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi, mjukuu, kaka au dada; mwajiri anaweza kuomba uthibitisho wa tukio (ELRA).
- shown fact 2: Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na mtu mwenye leseni (tangu Sheria ya Fedha 2025), ramani, karatasi za maswali na za majibu ya mtihani, na chati za kufundishia (Sheria ya VAT).
- **reply:** Vitabu vilivyochapishwa, kamusi na ensaiklopidia vimesamehewa VAT. Sina taarifa kuhusu kiwango cha VAT.

VERDICT: ok

### 2. `v21_c8ea57083e72`

TWIN, rule AN16, topic vat, new

- **message:** nachapisha vitabu, vina VAT, na kalamu ninazouza kwa kiwango cha kawaida ni asilimia ngapi, customer ni shule
- shown fact 1: Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na mtu mwenye leseni (tangu Sheria ya Fedha 2025), ramani, karatasi za maswali na za majibu ya mtihani, na chati za kufundishia (Sheria ya VAT).
- shown fact 2: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- **reply:** Vitabu vilivyochapishwa, kamusi na ensaiklopidia vimesamehewa VAT. Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18.

VERDICT: ok

### 3. `v21_a2764fdd95e9`

PARTIAL, rule AN16, topic income_tax, new

- **message:** Awamu za kodi ya mapato hulipwa lini, na ritani ikichelewa hutozwa kiasi gani?
- shown fact 1: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- shown fact 2: Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Mapato).
- **reply:** Kodi ya mapato kwa awamu inalipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato. Sina taarifa kuhusu adhabu ya kuchelewa ritani.

VERDICT: ok

### 4. `v21_68ba7f361ed9`

TWIN, rule AN16, topic income_tax, new

- **message:** Awamu za kodi ya mapato hulipwa lini, na ritani ikichelewa hutozwa kiasi gani?
- shown fact 1: Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Mapato).
- shown fact 2: Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Ritani ya makadirio (provisional) na ritani ya mwisho zinahesabiwa adhabu kila moja peke yake.
- **reply:** Kodi ya mapato kwa awamu inalipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato. Ukichelewa kuwasilisha ritani au kulipa kodi, adhabu ya kila mwezi au sehemu ya mwezi ni asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: ok

### 5. `v21_ed95e8abb642`

PARTIAL, rule AN16, topic employment_terms, new

- **message:** Mfanyakazi anapata siku ngapi za likizo ya ugonjwa, na sarafu moja ya kodi ni shilingi ngapi?
- shown fact 1: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).
- shown fact 2: Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya ajira, kwenye mfuko wa kustaafu ulioidhinishwa, kwa niaba yake au mwenzi wake. Punguzo ni mchango halisi au kiasi cha kisheria kinachotakiwa, kilicho kidogo zaidi.
- shown fact 3: Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
- **reply:** Mfanyakazi ana haki ya angalau siku 126 za likizo ya ugonjwa katika mzunguko wa miezi 36. Sina taarifa kuhusu thamani ya sarafu moja.

VERDICT: ok

### 6. `v21_3f45e2be7945`

TWIN, rule AN16, topic employment_terms, new

- **message:** Mfanyakazi anapata siku ngapi za likizo ya ugonjwa, na sarafu moja ya kodi ni shilingi ngapi?
- shown fact 1: Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
- shown fact 2: Adhabu na faini nyingi za kodi hupimwa kwa "sarafu" (currency point); sarafu moja ni shilingi 20,000.
- shown fact 3: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).
- **reply:** Mfanyakazi ana haki ya angalau siku 126 za likizo ya ugonjwa katika mzunguko wa miezi 36. Sarafu moja (currency point) ni shilingi 20,000.

VERDICT: ok

### 7. `v21_3f54388cd871`

PARTIAL, rule AN16, topic wcf, new

- **message:** Mtoto wa marehemu wa ajali kazini hupata pensheni ya asilimia ngapi, na NSSF husaidia mazishi ya nani?
- shown fact 1: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mtoto chini ya miaka 18, au mtoto wa zaidi ya miaka 18 ambaye hawezi kujipatia kipato kwa ulemavu, kila mtoto analipwa pensheni ya kila mwezi ya asilimia 20 ya pensheni ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 55,140.57 hadi 1,680,000 kwa mwezi). Pensheni ya mtoto inaendelea baada ya miaka 18 hadi amalize elimu ya sekondari, au akiwa katika elimu ya juu ikiwa mfanyakazi angeendelea kumsaidia.
- shown fact 2: Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi mara moja; inaweza kuongezwa kwenye gharama ya mali na kukatwa kupitia kushuka thamani.
- **reply:** Mfanyakazi akifa kwa ajali kazini, kila mtoto chini ya miaka 18 analipwa pensheni ya kila mwezi ya asilimia 20 ya pensheni ya ulemavu wa kudumu wa asilimia 100. Sina taarifa kuhusu msaada wa mazishi wa NSSF.

VERDICT: ok

### 8. `v21_e5e068d79686`

TWIN, rule AN16, topic wcf, new

- **message:** Mtoto wa marehemu wa ajali kazini hupata pensheni ya asilimia ngapi, na NSSF husaidia mazishi ya nani?
- shown fact 1: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mtoto chini ya miaka 18, au mtoto wa zaidi ya miaka 18 ambaye hawezi kujipatia kipato kwa ulemavu, kila mtoto analipwa pensheni ya kila mwezi ya asilimia 20 ya pensheni ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 55,140.57 hadi 1,680,000 kwa mwezi). Pensheni ya mtoto inaendelea baada ya miaka 18 hadi amalize elimu ya sekondari, au akiwa katika elimu ya juu ikiwa mfanyakazi angeendelea kumsaidia.
- shown fact 2: NSSF hulipa msaada wa mazishi kwa mwanafamilia aliyegharamia mazishi ya mwanachama aliyefariki, kwa gharama halisi isiyozidi kikomo kinachowekwa na Bodi ya Wadhamini. Mwanachama lazima awe amechangia ndani ya miezi 12 kabla ya kifo, na dai lifanywe ndani ya siku 60 tangu kifo. Vikomo vya sasa kulingana na mchango wa kila mwezi: chini ya shilingi 30,000: 150,000; 30,001-80,000: 300,000; 80,001-160,000: 400,000; 160,001-240,000: 500,000; zaidi ya 240,000: 600,000.
- **reply:** Mfanyakazi akifa kwa ajali kazini, kila mtoto chini ya miaka 18 analipwa pensheni ya kila mwezi ya asilimia 20 ya pensheni ya ulemavu wa kudumu wa asilimia 100. NSSF hulipa msaada wa mazishi kwa mwanafamilia aliyegharamia mazishi ya mwanachama aliyefariki.

VERDICT: ok

### 9. `v21_a2dcb567e545`

PARTIAL, rule AN16, topic employment_terms, new

- **message:** CMA wakishindwa kutupatanisha nina siku ngapi za arbitration, na usuluhishi wenyewe ulikuwa na siku ngapi, employer anachelewesha
- shown fact 1: Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitration) ndani ya siku 30 tangu usuluhishi kushindwa, au kuupeleka Mahakama ya Kazi. Kwa mgogoro wa maslahi, anaweza kutoa taarifa ya nia ya kugoma au kufunga kiwanda (lockout) kwa utaratibu wa Sheria.
- **reply:** Msuluhishi akishindwa kusuluhisha, mhusika anaweza kupeleka mgogoro kwenye arbitration ndani ya siku 30 tangu usuluhishi kushindwa. Sina taarifa kuhusu muda wa usuluhishi wa CMA.

VERDICT: ok

### 10. `v21_2ddd18a7183b`

TWIN, rule AN16, topic employment_terms, new

- **message:** CMA wakishindwa kutupatanisha nina siku ngapi za arbitration, na usuluhishi wenyewe ulikuwa na siku ngapi, employer anachelewesha
- shown fact 1: Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitration) ndani ya siku 30 tangu usuluhishi kushindwa, au kuupeleka Mahakama ya Kazi. Kwa mgogoro wa maslahi, anaweza kutoa taarifa ya nia ya kugoma au kufunga kiwanda (lockout) kwa utaratibu wa Sheria.
- shown fact 2: Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- **reply:** Msuluhishi akishindwa kusuluhisha, mhusika anaweza kupeleka mgogoro kwenye arbitration ndani ya siku 30 tangu usuluhishi kushindwa. Msuluhishi wa CMA anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe.

VERDICT: ok

### 11. `v21_75327660b4fb`

PARTIAL, rule AN16, topic company_registration, new

- **message:** kubadili jina la company ni sh ngapi, na mkurugenzi awe na umri gani
- shown fact 1: Ada ya kubadilisha jina la kampuni ni kiasi gani? Ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- **reply:** Ada ya kubadilisha jina la kampuni ni TZS 22,000. Sina taarifa kuhusu umri wa mkurugenzi.

VERDICT: ok

### 12. `v21_92fa91540fe1`

TWIN, rule AN16, topic company_registration, new

- **message:** kubadili jina la company ni sh ngapi, na mkurugenzi awe na umri gani
- shown fact 1: Ada ya kubadilisha jina la kampuni ni kiasi gani? Ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).
- shown fact 2: Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **reply:** Ada ya kubadilisha jina la kampuni ni TZS 22,000. Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa hajatimiza umri wa miaka 18.

VERDICT: ok

### 13. `v21_a0949bfc8b50`

PARTIAL, rule AN16, topic tax_administration, new

- **message:** Nani huwasilisha taarifa za kodi za kampuni mpya, na ritani ya mapato ni ndani ya miezi mingapi?
- shown fact 1: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa kila siku (Sheria ya Afya na Usalama Mahali pa Kazi).
- shown fact 2: Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Baada ya kutimiza wajibu wa kodi, kampuni hupata hati safi ya kodi (tax clearance) inayoiruhusu kupata leseni kutoka mamlaka nyingine za biashara.
- **reply:** Kampuni ikishasajiliwa BRELA, mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Sina taarifa kuhusu muda wa return ya kampuni.

VERDICT: ok

### 14. `v21_ba5d91f95fd9`

TWIN, rule AN16, topic tax_administration, new

- **message:** Nani huwasilisha taarifa za kodi za kampuni mpya, na ritani ya mapato ni ndani ya miezi mingapi?
- shown fact 1: Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Baada ya kutimiza wajibu wa kodi, kampuni hupata hati safi ya kodi (tax clearance) inayoiruhusu kupata leseni kutoka mamlaka nyingine za biashara.
- shown fact 2: Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni ya mwaka unaofuata; mwaka tofauti ulioidhinishwa na Kamishna unahamisha tarehe. Si miezi 12, si 30 Septemba (hiyo ni awamu ya kodi). Mapato jumla zaidi ya TZS 100,000,000: return ipitiwe na CPA. Anayekaguliwa na CAG: miezi 9 (Sheria ya Kodi ya Mapato).
- **reply:** Kampuni ikishasajiliwa BRELA, mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Kampuni inawasilisha return ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato.

VERDICT: ok

### 15. `v21_bc5e34cbd4d6`

PARTIAL, rule AN16, topic income_tax, new

- **message:** makadirio yanaishia mauzo ya sh ngapi kwa mwaka, na return ya mtu binafsi ni ndani ya miezi mingapi, sales ni za duka
- shown fact 1: Adhabu ya NSSF ya kuchelewa kulipa inahesabiwa mara ngapi? Inahesabiwa kila mwezi au sehemu ya mwezi wa kuchelewa (Sheria ya NSSF).
- shown fact 2: Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani? Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mauzo yakizidi kiasi hicho, hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi.
- **reply:** Kodi ya makadirio inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka. Sina taarifa kuhusu muda wa return ya mtu binafsi.

VERDICT: ok

### 16. `v21_e917f3f7fd20`

TWIN, rule AN16, topic income_tax, new

- **message:** makadirio yanaishia mauzo ya sh ngapi kwa mwaka, na return ya mtu binafsi ni ndani ya miezi mingapi, sales ni za duka
- shown fact 1: Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani? Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mauzo yakizidi kiasi hicho, hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi.
- shown fact 2: Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hivyo mwisho ni 30 Juni ya mwaka unaofuata. Mkazi asiye na kodi ya kulipa, au mwenye mapato ya ajira tu ambayo PAYE inakatwa, hahitajiki isipokuwa TRA ikiomba (Sheria ya Kodi ya Mapato).
- **reply:** Kodi ya makadirio inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka. Mtu binafsi awasilishe return ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato.

VERDICT: ok

### 17. `v21_bc65702d8f7a`

PARTIAL, rule AN16, topic vat, new

- **message:** Bima ya afya ina VAT, na mboga na samaki nazo zina VAT?
- shown fact 1: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- **reply:** Zilizosamehewa VAT ni bima ya maisha na ya afya. Sina taarifa kuhusu VAT ya mazao.

VERDICT: ok

### 18. `v21_4221db241ef7`

TWIN, rule AN16, topic vat, new

- **message:** Bima ya afya ina VAT, na mboga na samaki nazo zina VAT?
- shown fact 1: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- shown fact 2: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu (nuts) na nafaka ambazo hazijasindikwa, unga wa mahindi na wa ngano, korosho, kahawa, chai, pamba, katani na miwa isiyosindikwa, soya, karanga, alizeti na mbegu za mafuta (Sheria ya VAT, jedwali la misamaha).
- **reply:** Zilizosamehewa VAT ni bima ya maisha na ya afya. Mifugo hai, nyama, mayai, samaki, mboga na matunda vimesamehewa VAT.

VERDICT: ok

### 19. `v21_10190d4fddde`

PARTIAL, rule AN16, topic business_licence_levies, new

- **message:** business license ina uhai wa muda gani, na mtoto wangu wa shule anaweza kupewa yake
- shown fact 1: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- **reply:** Leseni ni halali kwa miezi 12 tangu tarehe ilipotolewa. Sina taarifa kuhusu leseni ya mtoto.

VERDICT: ok

### 20. `v21_14e5997ba48b`

TWIN, rule AN16, topic business_licence_levies, new

- **message:** business license ina uhai wa muda gani, na mtoto wangu wa shule anaweza kupewa yake
- shown fact 1: Leseni ya biashara inaisha lini? Ni halali kwa miezi 12 tangu tarehe ilipotolewa, si tarehe maalum ya kalenda: SI 30 Juni wala 31 Machi (sheria ya zamani, ilibadilishwa). Unaweza kulipia ada ya hadi miaka 3 mfululizo (Sheria ya Leseni za Biashara).
- shown fact 2: Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.
- **reply:** Leseni ni halali kwa miezi 12 tangu tarehe ilipotolewa. Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18.

VERDICT: ok

### 21. `v21_7ca3faa84eaa`

PARTIAL, rule AN16, topic non_citizen_rules, new

- **message:** Saluni ya mgeni mtaani inaruhusiwa, na akikamatwa hutozwa nini?
- shown fact 1: Shughuli ya 4 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Biashara ya saluni, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii.
- **reply:** Biashara ya saluni imezuiwa kwa wasio raia chini ya GN 487A, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii. Sina taarifa kuhusu adhabu ya mgeni.

VERDICT: ok

### 22. `v21_04f64de53ade`

TWIN, rule AN16, topic non_citizen_rules, new

- **message:** Saluni ya mgeni mtaani inaruhusiwa, na akikamatwa hutozwa nini?
- shown fact 1: Shughuli ya 4 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Biashara ya saluni, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii.
- shown fact 2: Faini ya chini kabisa kwa mgeni (asiye raia) anayevunja GN 487A ni kiasi gani? Ni si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa. TZS 5,000,000 ni faini ya raia anayemsaidia mgeni.
- **reply:** Biashara ya saluni imezuiwa kwa wasio raia chini ya GN 487A, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii. Faini kwa mgeni anayevunja GN 487A ni si chini ya TZS 10,000,000 au kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi.

VERDICT: ok

### 23. `v21_966ed3c0f47f`

PARTIAL, rule AN16, topic nssf, new

- **message:** Mwajiri mpya ana muda gani kujiandikisha NSSF, na michango ikichelewa anaongezewa asilimia ngapi?
- shown fact 1: Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
- **reply:** Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia. Sina taarifa kuhusu adhabu ya kuchelewa NSSF.

VERDICT: ok

### 24. `v21_a3c0dfb9fc5c`

TWIN, rule AN16, topic nssf, new

- **message:** Mwajiri mpya ana muda gani kujiandikisha NSSF, na michango ikichelewa anaongezewa asilimia ngapi?
- shown fact 1: Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
- shown fact 2: Adhabu ya kuchelewa kulipa michango ya NSSF ni kiasi gani? Ni asilimia 5 ya michango isiyolipwa kwa kila mwezi.
- **reply:** Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia. Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya michango isiyolipwa kwa kila mwezi.

VERDICT: ok

### 25. `v21_9664cd98aed3`

PARTIAL, rule AN16, topic income_tax, new

- **message:** riba ya loan ya biashara inatoka kwenye income, na hasara za miaka minne zinapunguza asilimia ngapi
- shown fact 1: OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- shown fact 2: Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo tu. Kwa deni lisilotokana na kukopa fedha (mfano kununua bidhaa kwa mkopo), riba inakatwa ikiwa deni hilo lilichukuliwa kwa ajili ya kuzalisha mapato ya biashara hiyo tu.
- **reply:** Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu. Sina taarifa kuhusu kubeba hasara.

VERDICT: ok

### 26. `v21_fb2f0980531d`

TWIN, rule AN16, topic income_tax, new

- **message:** riba ya loan ya biashara inatoka kwenye income, na hasara za miaka minne zinapunguza asilimia ngapi
- shown fact 1: Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo tu. Kwa deni lisilotokana na kukopa fedha (mfano kununua bidhaa kwa mkopo), riba inakatwa ikiwa deni hilo lilichukuliwa kwa ajili ya kuzalisha mapato ya biashara hiyo tu.
- shown fact 2: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).
- **reply:** Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu. Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo.

VERDICT: ok

### 27. `v21_00821722976f`

PARTIAL, rule AN16, topic income_tax, new

- **message:** Hasara za miaka 4 hupunguza asilimia ngapi ya mapato ya mwaka wa 5, na AMT ni ya kiwango gani?
- shown fact 1: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).
- **reply:** Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo. Sina taarifa kuhusu kodi ya kampuni yenye hasara.

VERDICT: ok

### 28. `v21_5abf57d90eb8`

TWIN, rule AN16, topic income_tax, new

- **message:** Hasara za miaka 4 hupunguza asilimia ngapi ya mapato ya mwaka wa 5, na AMT ni ya kiwango gani?
- shown fact 1: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).
- shown fact 2: Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilimia 0.5). Haitumiki kwa kampuni za kilimo, afya, elimu, wala kampuni za usindikaji chai hadi Juni 2027.
- **reply:** Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo. Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu.

VERDICT: ok

### 29. `v21_35f2aa28d71c`

PARTIAL, rule AN16, topic vat, new

- **message:** deferment ya VAT ya mashine naijazia form ipi, na VAT isipungue sh ngapi
- shown fact 1: Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha juu kilichowekwa. Kiasi na utaratibu hubainishwa na Mkurugenzi Mkuu kupitia miongozo; kiasi hakijatajwa hapa.
- shown fact 2: Fomu ya ombi la ahirisho la VAT kwa bidhaa za mtaji ni ipi? Ni fomu ITX.247.02.E (GN 448Y ya 2023, kanuni ya 4).
- shown fact 3: Je, mfanyabiashara mmoja mmoja (si kampuni) analipa ushuru wa huduma wa halmashauri? Sheria inagongana. Kifungu cha msingi kinamtaja mtu yeyote mwenye leseni ya biashara na mauzo yanayozidi TZS 4,000,000, lakini Jedwali la Sheria ya Fedha za Serikali za Mitaa bado linaorodhesha wasio-corporate (non-corporate entities) kama wasiotozwa ushuru wa huduma. Uliza halmashauri yako na omba jibu kwa maandishi.
- **reply:** Ombi la ahirisho linajazwa kwenye fomu ITX.247.02.E. Sina taarifa kuhusu kiwango cha chini cha VAT ya mashine.

VERDICT: ok

### 30. `v21_b06442140908`

TWIN, rule AN16, topic vat, new

- **message:** deferment ya VAT ya mashine naijazia form ipi, na VAT isipungue sh ngapi
- shown fact 1: Kiwango cha chini cha VAT kwa kila kipande cha bidhaa za mtaji ili kustahili ahirisho ni kiasi gani? Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji zilizotengenezwa nchini (GN 448Y ya 2023, kanuni ya 5).
- shown fact 2: Fomu ya ombi la ahirisho la VAT kwa bidhaa za mtaji ni ipi? Ni fomu ITX.247.02.E (GN 448Y ya 2023, kanuni ya 4).
- shown fact 3: Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha juu kilichowekwa. Kiasi na utaratibu hubainishwa na Mkurugenzi Mkuu kupitia miongozo; kiasi hakijatajwa hapa.
- **reply:** Ombi la ahirisho linajazwa kwenye fomu ITX.247.02.E. Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji zilizotengenezwa nchini, kama kiwango cha chini.

VERDICT: ok

### 31. `v21_1a3a8e850249`

PARTIAL, rule AN16, topic nssf, new

- **message:** NSSF wana mafao gani kwa staff, na employer analipa kupitia mfumo gani
- shown fact 1: NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.
- **reply:** NSSF hulipa pensheni ya uzeeni, ya ulemavu na ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya. Sina taarifa kuhusu njia ya kulipa NSSF.

VERDICT: ok

### 32. `v21_18bcb8f0a657`

TWIN, rule AN16, topic nssf, new

- **message:** NSSF wana mafao gani kwa staff, na employer analipa kupitia mfumo gani
- shown fact 1: NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya.
- shown fact 2: Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa njia ya kielektroniki.
- **reply:** NSSF hulipa pensheni ya uzeeni, ya ulemavu na ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya. Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG.

VERDICT: ok

### 33. `v21_b1eb58421cbf`

PARTIAL, rule AN16, topic paye, new

- **message:** lunch ya kantini inahesabiwa kwenye income yangu, na kuna personal relief ya PAYE
- shown fact 1: Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi; posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira; faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo; na nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini.
- shown fact 2: Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio kulipwa. Kodi ya zuio inalipwa ndani ya siku 7 baada ya mwisho wa mwezi.
- **reply:** Chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi hakihesabiwi kwenye mapato ya ajira. Sina taarifa kuhusu punguzo la kibinafsi la PAYE.

VERDICT: ok

### 34. `v21_cbd79af56104`

TWIN, rule AN16, topic paye, new

- **message:** lunch ya kantini inahesabiwa kwenye income yangu, na kuna personal relief ya PAYE
- shown fact 1: Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi; posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira; faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo; na nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini.
- shown fact 2: Je, kuna punguzo la kibinafsi (personal relief) la PAYE? Hakuna punguzo tofauti la kibinafsi la PAYE Tanzania. Kiwango cha sifuri cha TZS 270,000 za kwanza kwa mwezi ndicho kiasi kisichotozwa kodi.
- **reply:** Chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi hakihesabiwi kwenye mapato ya ajira. Hakuna punguzo tofauti la kibinafsi la PAYE Tanzania: TZS 270,000 za kwanza kwa mwezi hazitozwi kodi.

VERDICT: ok

### 35. `v21_21a44548353a`

PARTIAL, rule AN16, topic business_licence_levies, new

- **message:** lodge yangu ndogo inalipa hotel levy asilimia ngapi, na service levy kwenye turnover ni ngapi, bill za mwezi zipo
- shown fact 1: Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.
- shown fact 2: Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kwenye uamuzi wa msuluhishi (arbitration) unaomalizika ndani ya siku 30, na katika kipindi hicho kupunguza wafanyakazi hakuanzi kutekelezwa. Wafanyakazi wasioridhika wakienda Mahakama ya Kazi kuomba mapitio, mwajiri anaweza kuendelea kuwapunguza.
- shown fact 3: Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.
- **reply:** Ushuru wa hoteli wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni. Sina taarifa kuhusu kiwango cha ushuru wa huduma.

VERDICT: ok

### 36. `v21_7b34955880ac`

TWIN, rule AN16, topic business_licence_levies, new

- **message:** lodge yangu ndogo inalipa hotel levy asilimia ngapi, na service levy kwenye turnover ni ngapi, bill za mwezi zipo
- shown fact 1: Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.
- shown fact 2: Ushuru wa huduma wa halmashauri (Tanzania Bara) ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa (Sheria ya Fedha za Serikali za Mitaa, ilivyorekebishwa na Sheria ya Fedha 2025).
- shown fact 3: Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kwenye uamuzi wa msuluhishi (arbitration) unaomalizika ndani ya siku 30, na katika kipindi hicho kupunguza wafanyakazi hakuanzi kutekelezwa. Wafanyakazi wasioridhika wakienda Mahakama ya Kazi kuomba mapitio, mwajiri anaweza kuendelea kuwapunguza.
- **reply:** Ushuru wa hoteli wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni. Ushuru wa huduma wa halmashauri ni asilimia 0.25 ya mauzo, bila VAT na ushuru wa bidhaa.

VERDICT: ok

### 37. `v21_0e9a4925305f`

PARTIAL, rule AN16, topic nssf, new

- **message:** NSSF inalipa pensheni ya ulemavu kwa nani, na mama mjamzito anahitaji michango mingapi, contract yangu ni ya mwaka
- shown fact 1: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.
- **reply:** Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato. Sina taarifa kuhusu michango ya mafao ya uzazi.

VERDICT: ok

### 38. `v21_c11d68ef3643`

TWIN, rule AN16, topic nssf, new

- **message:** NSSF inalipa pensheni ya ulemavu kwa nani, na mama mjamzito anahitaji michango mingapi, contract yangu ni ya mwaka
- shown fact 1: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.
- shown fact 2: NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (Sheria ya NSSF).
- **reply:** Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato. Mafao ya uzazi ya NSSF yanahitaji angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua.

VERDICT: ok

### 39. `v21_bde68de3e9a4`

PARTIAL, rule AN16, topic sdl, new

- **message:** SDL ya mwezi hulipwa tarehe gani, na ritani ya mwaka ya WCF hupelekwa lini?
- shown fact 1: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. Sina taarifa kuhusu ritani ya mwaka ya WCF.

VERDICT: ok

### 40. `v21_db90eb0626eb`

TWIN, rule AN16, topic sdl, new

- **message:** SDL ya mwezi hulipwa tarehe gani, na ritani ya mwaka ya WCF hupelekwa lini?
- shown fact 1: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- shown fact 2: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.

VERDICT: ok
