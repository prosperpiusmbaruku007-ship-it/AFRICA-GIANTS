# PILOT arm B founder sample: 30 rows drawn from the arm's TRAIN file only (v21 pilot, redrawn 2026-12-27)

Train file sha256 `46de7eaa8b5fa29aeb44d45de6722da1f1625506d0af21da99e580cc402582a6`; valid file = v20's, sha256 `178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf` (byte for byte, already approved). Seed 1188986538 (first 8 hex digits of the train sha256). Strata: topic, proportional, at least one each. Reproducible: `python scripts/qwen17/pilot_gate.py draw --data datasets/qwen17_pilot_v21p_B`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q19_00749` (AN12, family business_licence_levies, answer)
- **message:** naweza kulipa ada ya leseni ya halmashauri kwa simu?
- facts shown: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunt | Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.
- covers: True
- **reply:** Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.

VERDICT: &nbsp;

### 2. `q19_00791` (AN12, family company_registration, answer)
- **message:** faini ya ritani iliyochelewa kwa kampuni ni shilingi ngapi kwa mwezi?
- facts shown: BRELA inapokea malipo ya huduma za mtandaoni (usajili wa kampuni, jina la biashara, alama ya biashara, ritani ya mwaka) kupitia mfumo wake wa BOS (bos.brela.go. | Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ri
- covers: True
- **reply:** Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 3. `q19_04652` (AN12, family company_registration, answer)
- **message:** kusajili kampuni online
- facts shown: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechang | Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni,
- covers: True
- **reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 4. `q19_01241` (AN12, family employment_terms, answer)
- **message:** Nimeajiriwa wiki sita tu, nikifukuzwa nina haki ya kulalamika?
- facts shown: Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yu | Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi, 
- covers: True
- **reply:** Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yuleyule, hata kama ni kwa mikataba zaidi ya mmoja.

VERDICT: &nbsp;

### 5. `q19_01596` (AN12, family employment_terms, answer)
- **message:** ni lazima nipeleke wakili CMA au naweza kwenda mwenyewe?
- facts shown: Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez | Katika usuluhishi na uamuzi wa CMA, unaweza kuwakilishwa na mwanachama au kiongozi wa chama chako cha wafanyakazi au cha waajiri, wakili, au (kwa mfanyakazi) mw
- covers: True
- **reply:** Katika usuluhishi na uamuzi wa CMA, unaweza kuwakilishwa na mwanachama au kiongozi wa chama chako cha wafanyakazi au cha waajiri, wakili, au (kwa mfanyakazi) mwakilishi binafsi unayemchagua mwenyewe. Ukishindwa kuhudhuria kwa sababu isiyozuilika, unaweza kumteua mtu mwingine kwa maandishi kuhudhuria kwa niaba yako.

VERDICT: &nbsp;

### 6. `q19_01397` (AN12, family employment_terms, answer)
- **message:** cheti cha huduma kinaandikwa nini ndani yake?
- facts shown: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nying | Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.

VERDICT: &nbsp;

### 7. `q19_02831` (AN12, family employment_terms, answer)
- **message:** Nimefukuzwa kazi na usuluhishi umeshindwa, naweza kupeleka mgogoro wapi?
- facts shown: Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uli | Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitratio
- covers: True
- **reply:** Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitration) ndani ya siku 30 tangu usuluhishi kushindwa, au kuupeleka Mahakama ya Kazi.

VERDICT: &nbsp;

### 8. `q19_01335` (AN12, family employment_terms, answer)
- **message:** Nilikuwa na mkataba wa miezi kumi na mbili, nimeachishwa baada ya mitatu, nalipwa nini?
- facts shown: Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usik | Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uli
- covers: True
- **reply:** Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.

VERDICT: &nbsp;

### 9. `q19_01220` (AN12, family employment_terms, answer)
- **message:** Ni sababu zipi zinazokubalika kisheria kumwachisha kazi mfanyakazi?
- facts shown: Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, a | Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka 
- covers: True
- **reply:** Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, au mahitaji ya mwajiri), na utaratibu wa haki ulifuatwa. Asipothibitisha, kuachishwa kunahesabiwa si halali.

VERDICT: &nbsp;

### 10. `q19_04342` (AN12, family income_tax, answer)
- **message:** Adhabu ya TRA niliyolipa naiweka kwenye gharama za duka?
- facts shown: Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi | Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvun
- covers: True
- **reply:** Gharama hizi hazikatwi hata zikilipwa na biashara: faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria.

VERDICT: &nbsp;

### 11. `q19_04550` (AN12, family income_tax, answer)
- **message:** Faida ya bondi za serikali haitozwi kodi chini ya vigezo gani?
- facts shown: Riba inayopatikana kutokana na hati fungani za serikali za miaka mitatu au zaidi, zilizotolewa na kuorodheshwa kwenye Soko la Hisa la Dar es Salaam kuanzia 1 Ju | Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zer
- covers: True
- **reply:** Riba inayopatikana kutokana na hati fungani za serikali za miaka mitatu au zaidi, zilizotolewa na kuorodheshwa kwenye Soko la Hisa la Dar es Salaam kuanzia 1 Julai 2021, haitozwi kodi ya mapato.

VERDICT: &nbsp;

### 12. `q19_02294` (AN12, family income_tax, answer)
- **message:** Nilinunua mashine ya risiti ya duka langu, naweza kukata gharama yote?
- facts shown: Michango uliyotoa kwa taasisi ya hisani au mradi wa maendeleo ya jamii inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako kabla ya ma | Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 1
- covers: True
- **reply:** Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100. Kundi hilo hilo la 8 linajumuisha pia mitambo ya kilimo kama mashine za upepo na jenereta, na vifaa vya kutafuta madini au mafuta.

VERDICT: &nbsp;

### 13. `q19_02429` (AN12, family income_tax, answer)
- **message:** Chama cha wakulima wa kijiji chetu kimesajiliwa ushirika, kinatozwa kodi?
- facts shown: Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi | Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pa
- covers: True
- **reply:** Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pamoja na uuzaji na usambazaji), ujenzi wa nyumba za wanachama, biashara ya usambazaji kwa manufaa ya wanachama, au akiba na mikopo, na mauzo ya mwaka hayazidi shilingi milioni 100.

VERDICT: &nbsp;

### 14. `q19_01983` (AN12, family nssf, answer)
- **message:** Mwanachama anayestaafu lakini ana michango michache kuliko inavyotakiwa, NSSF inamlipa vipi?
- facts shown: Mwanachama wa NSSF akifa, warithi wake hulipwa pensheni ikiwa wakati wa kifo alikuwa na haki ya pensheni ya ulemavu au ya uzeeni. Warithi ni mke au mume, mtoto  | Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: True
- **reply:** Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni.

VERDICT: &nbsp;

### 15. `q19_02513` (AN12, family paye, answer)
- **message:** faida ya nyumba ya kampuni kwa PAYE ni kiasi gani?
- facts shown: Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yo | Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita
- covers: True
- **reply:** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.

VERDICT: &nbsp;

### 16. `q19_03610` (AN12, family sdl, answer)
- **message:** faini ya kuchelewa ritani ya SDL ni shilingi ngapi kwa kampuni?
- facts shown: Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi. | Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye rita
- covers: True
- **reply:** Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 17. `q19_00375` (AN12, family tax_administration, answer)
- **message:** Nimesahau password ya Taxpayer Portal ya TRA, nifanyeje?
- facts shown: Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa. | Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n
- covers: True
- **reply:** Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako.

VERDICT: &nbsp;

### 18. `q19_03238` (AN12, family tax_administration, answer)
- **message:** kuomba TIN online
- facts shown: Wakala wa kodi ya zuio akichelewa kulipa kodi ya zuio, riba anayotozwa ni mzigo wake mwenyewe: hawezi kuidai kutoka kwa aliyelipwa. | Ili kupata TIN kwa biashara ya mtu binafsi, jaza fomu ya maombi ya TIN kwenye Taxpayer Portal (IDRAS) ya TRA, ukiambatisha barua kutoka mamlaka ya serikali za m
- covers: True
- **reply:** Ili kupata TIN kwa biashara ya mtu binafsi, jaza fomu ya maombi ya TIN kwenye Taxpayer Portal (IDRAS) ya TRA, ukiambatisha barua kutoka mamlaka ya serikali za mitaa na mkataba wa pango la eneo la biashara au hati miliki ya eneo hilo. Omba ndani ya siku 15 tangu uanze biashara.

VERDICT: &nbsp;

### 19. `q19_03510` (AN12, family tax_administration, answer)
- **message:** Nikilipa kodi kwa awamu na makadirio yangu yakawa madogo, kuna riba?
- facts shown: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze | Ukilipa kodi ya mapato kwa awamu (instalments) na makadirio yako ya mwaka ni chini ya asilimia 80 ya kodi sahihi, unatozwa riba kila mwezi kwa kiwango cha kishe
- covers: True
- **reply:** Ukilipa kodi ya mapato kwa awamu (instalments) na makadirio yako ya mwaka ni chini ya asilimia 80 ya kodi sahihi, unatozwa riba kila mwezi kwa kiwango cha kisheria (discount rate ya Benki Kuu) kwa kiasi ulichopunguza, kuanzia tarehe ya awamu ya kwanza hadi tarehe ya mwisho ya kuwasilisha ritani ya mwaka.

VERDICT: &nbsp;

### 20. `q19_00533` (AN12, family tax_administration, answer)
- **message:** return ya SDL mtandaoni
- facts shown: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan | Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL 
- covers: True
- **reply:** Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.

VERDICT: &nbsp;

### 21. `q19_01014` (AN12, family tax_administration, answer)
- **message:** Kodi ya zuio nayo ina adhabu na riba za TRA?
- facts shown: Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi  | Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake.
- covers: True
- **reply:** Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi ya mapato (PAYE na kodi ya zuio), VAT na SDL.

VERDICT: &nbsp;

### 22. `q19_00848` (AN12, family tax_administration, answer)
- **message:** adhabu ya kutoa taarifa ya uongo kwa afisa wa TRA ni asilimia ngapi ya kodi?
- facts shown: Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake. | Ukitoa taarifa ya uongo au ya kupotosha kwa afisa wa TRA, adhabu ni asilimia 50 ya kodi iliyopungua ukiwa huna sababu ya msingi, au asilimia 75 ikiwa ulifanya h
- covers: True
- **reply:** Ukitoa taarifa ya uongo au ya kupotosha kwa afisa wa TRA, adhabu ni asilimia 50 ya kodi iliyopungua ukiwa huna sababu ya msingi, au asilimia 75 ikiwa ulifanya hivyo kwa makusudi au kwa uzembe mkubwa.

VERDICT: &nbsp;

### 23. `q19_00775` (AN12, family tax_administration, answer)
- **message:** Nimechelewa kulipa kodi miezi miwili, deni langu litaongezeka?
- facts shown: Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwa | Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Be
- covers: True
- **reply:** Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Benki Kuu ya Tanzania, inayokokotolewa kwa kuzidisha kila mwezi (compound).

VERDICT: &nbsp;

### 24. `q19_04728` (AN12, family trademarks_ip, answer)
- **message:** Nembo ya biashara yangu inasajiliwa vipi BRELA?
- facts shown: Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zer | Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja
- covers: True
- **reply:** Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja hilo, haielezei sifa ya bidhaa au huduma, na si kinyume cha sheria na maadili. Unaambatisha picha au mchoro wa alama, fomu ya majumuisho (consolidated form), na fomu TM/SM 1 ikiwa mwombaji ni mwakilishi.

VERDICT: &nbsp;

### 25. `q19_03642` (AN12, family vat, answer)
- **message:** Siku ya mwisho ya VAT ikiangukia wikendi, nawasilisha lini?
- facts shown: Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3. | Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hich
- covers: True
- **reply:** Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake.

VERDICT: &nbsp;

### 26. `q19_01691` (AN12, family wcf, answer)
- **message:** Nimeumia kazini na kukaa nyumbani siku tatu, nitalipwa fidia?
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku | Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za
- covers: True
- **reply:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu.

VERDICT: &nbsp;

### 27. `q19_00685` (AN12, family wcf, answer)
- **message:** Taarifa ya mishahara ya mwaka ya WCF naipeleka mwezi gani?
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.

VERDICT: &nbsp;

### 28. `q19_01697` (AN12, family wcf, answer)
- **message:** Ulemavu wa muda ukizidi kipindi fulani unahesabiwaje na Mkurugenzi Mkuu?
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku | Ajali ikisababishwa na utovu mkubwa wa nidhamu au makusudi ya mfanyakazi, fidia haitolewi isipokuwa ajali imesababisha ulemavu wa kudumu kamili, au mfanyakazi a
- covers: True
- **reply:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu.

VERDICT: &nbsp;

### 29. `q19_01716` (AN12, family wcf, answer)
- **message:** WCF inamrejeshea mwajiri alicholipa mfanyakazi aliyeumia?
- facts shown: Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi | Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajir
- covers: True
- **reply:** Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa.

VERDICT: &nbsp;

### 30. `q19_01144` (AN12, family withholding_tax, answer)
- **message:** nimeshindwa kuzuia kodi ya zuio
- facts shown: Wakala wa kodi ya zuio akichelewa kulipa kodi ya zuio, riba anayotozwa ni mzigo wake mwenyewe: hawezi kuidai kutoka kwa aliyelipwa. | Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliy
- covers: True
- **reply:** Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliyelipwa naye anawajibika pamoja naye kuilipa ndani ya siku 7 baada ya mwisho wa mwezi ambao alipokea malipo.

VERDICT: &nbsp;
