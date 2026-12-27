# PILOT arm A founder sample: 30 rows drawn from the arm's TRAIN file only (v21 pilot, redrawn 2026-12-27)

Train file sha256 `c7b3e8ba4a9d86bb864e8fb65873a05a9dfc182703f3eaaa6e627c3030f2ec15`; valid file = v20's, sha256 `178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf` (byte for byte, already approved). Seed 3350456506 (first 8 hex digits of the train sha256). Strata: pilot_kind (P1 / P2 / P3 / P4), proportional, at least one each. Reproducible: `python scripts/qwen17/pilot_gate.py draw --data datasets/qwen17_pilot_v21p_A`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q19_03341` (AN01, family P1_v19_one_fact, answer)
- **message:** Nimeanza biashara mwezi Machi, nawasilisha taarifa gani WCF?
- facts shown: Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi
- covers: True
- **reply:** Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi.

VERDICT: &nbsp;

### 2. `q19_03383` (AN01, family P1_v19_one_fact, answer)
- **message:** Nalipa ada za BRELA kwa njia gani?
- facts shown: BRELA inapokea malipo ya huduma za mtandaoni (usajili wa kampuni, jina la biashara, alama ya biashara, ritani ya mwaka) kupitia mfumo wake wa BOS (bos.brela.go.
- covers: True
- **reply:** BRELA inapokea malipo ya huduma za mtandaoni (usajili wa kampuni, jina la biashara, alama ya biashara, ritani ya mwaka) kupitia mfumo wake wa BOS (bos.brela.go.tz): kwa mobile money (Tigo Pesa, M-Pesa, Airtel Money), benki (CRDB, NMB na nyingine) au kadi (Visa, Mastercard).

VERDICT: &nbsp;

### 3. `q19_03845` (AN01, family P1_v19_one_fact, answer)
- **message:** Nikiacha kazi nina haki ya kupewa cheti cha huduma?
- facts shown: Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.

VERDICT: &nbsp;

### 4. `q19_03945` (AN01, family P1_v19_one_fact, answer)
- **message:** baada ya mediation kushindikana kwa malalamiko ya kufukuzwa, naenda arbitration lini?
- facts shown: Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitratio
- covers: True
- **reply:** Msuluhishi akishindwa kusuluhisha ndani ya muda, kwa malalamiko (kama kufukuzwa kazi) mhusika anaweza kupeleka mgogoro kwenye usuluhishi wa kisheria (arbitration) ndani ya siku 30 tangu usuluhishi kushindwa, au kuupeleka Mahakama ya Kazi.

VERDICT: &nbsp;

### 5. `q19_04145` (AN01, family P1_v19_one_fact, answer)
- **message:** Kaka yangu amekufa kazini, tutapewa pesa za mazishi?
- facts shown: Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha
- covers: True
- **reply:** Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha juu kilichowekwa. Kiasi na utaratibu hubainishwa na Mkurugenzi Mkuu kupitia miongozo; kiasi hakijatajwa hapa.

VERDICT: &nbsp;

### 6. `q19_03665` (AN01, family P1_v19_one_fact, answer)
- **message:** kukataliwa kwa marejesho ya VAT ni uamuzi unaopingika?
- facts shown: Chini ya Sheria ya VAT, maamuzi haya ni "maamuzi ya kodi" (tax decisions): kutolipa marejesho, kutoza adhabu na kiasi chake, jibu la ombi la kuwasilisha ritani 
- covers: True
- **reply:** Chini ya Sheria ya VAT, maamuzi haya ni "maamuzi ya kodi" (tax decisions): kutolipa marejesho, kutoza adhabu na kiasi chake, jibu la ombi la kuwasilisha ritani ya VAT kwa kuchelewa, jibu la ombi la kuongezewa muda wa kulipa, na uamuzi wa kutosamehe riba au adhabu yote au sehemu yake.

VERDICT: &nbsp;

### 7. `q19_03187` (AN01, family P1_v19_one_fact, answer)
- **message:** Ritani ya PAYE na SDL inawasilishwa tarehe ngapi kila mwezi?
- facts shown: Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani
- covers: True
- **reply:** Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 8. `q19_03901` (AN01, family P1_v19_one_fact, answer)
- **message:** CMA ni nini na inafanya kazi gani?
- facts shown: Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na
- covers: True
- **reply:** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.

VERDICT: &nbsp;

### 9. `q19_04033` (AN01, family P1_v19_one_fact, answer)
- **message:** Nimeumwa kutokana na ajali ya kazi na nimepumzika siku mbili, kuna malipo?
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku
- covers: True
- **reply:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu.

VERDICT: &nbsp;

### 10. `q19_04357` (AN01, family P1_v19_one_fact, answer)
- **message:** risiti ya EFD kwa makato
- facts shown: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt
- covers: True
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.

VERDICT: &nbsp;

### 11. `q19_04313` (AN01, family P1_v19_one_fact, answer)
- **message:** Nimejiuzulu mwenyewe, naweza kupata fao la kukosa ajira?
- facts shown: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechang
- covers: True
- **reply:** Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.

VERDICT: &nbsp;

### 12. `q19_03499` (AN01, family P1_v19_one_fact, answer)
- **message:** Mtu anayemsaidia mlipakodi kutenda kosa la kodi anakabiliwa na adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.

VERDICT: &nbsp;

### 13. `q19_04789` (AN01, family P1_v19_one_fact, answer)
- **message:** Nataka kuanzisha kinu cha kusaga nafaka, ni kiwanda kidogo?
- facts shown: BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000), na hutoa leseni ya kiwanda 
- covers: True
- **reply:** BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000), na hutoa leseni ya kiwanda baada ya ombi la mtandaoni.

VERDICT: &nbsp;

### 14. `q19_03611` (AN01, family P1_v19_one_fact, answer)
- **message:** Mwajiri anayechelewa kuwasilisha ritani ya SDL anakabiliwa na hatua zipi?
- facts shown: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye rita
- covers: True
- **reply:** Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 15. `q19_03249` (AN01, family P1_v19_one_fact, answer)
- **message:** Tumesajili kampuni, namba ya usajili ndiyo TIN yetu?
- facts shown: Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwa
- covers: True
- **reply:** Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL.

VERDICT: &nbsp;

### 16. `q19_01352_k1` (AN12, family P2_one_fact_render, answer)
- **message:** Mfanyakazi ajira yake ikiisha ana haki ya malipo yapi kutoka kwa mwajiri?
- facts shown: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzun
- covers: True
- **reply:** Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.

VERDICT: &nbsp;

### 17. `q19_00934_k1` (AN12, family P2_one_fact_render, answer)
- **message:** Notisi ya riba au adhabu kutoka TRA inapaswa kuonyesha mambo yapi?
- facts shown: TRA ikikutoza riba au adhabu, inakupa taarifa ya maandishi inayoonyesha kiasi, jinsi kilivyokokotolewa, sababu, tarehe ya kulipa, na muda, mahali na njia ya kup
- covers: True
- **reply:** TRA ikikutoza riba au adhabu, inakupa taarifa ya maandishi inayoonyesha kiasi, jinsi kilivyokokotolewa, sababu, tarehe ya kulipa, na muda, mahali na njia ya kupinga. Riba na adhabu ni nyongeza ya kodi yenyewe na haziondoi hatari ya kushtakiwa.

VERDICT: &nbsp;

### 18. `q19_02054_k1` (AN12, family P2_one_fact_render, answer)
- **message:** pensheni ya mjane NSSF hadi lini
- facts shown: Pensheni ya mjane au mgane hulipwa maisha yote au hadi aolewe au aoe tena ikiwa ana miaka 45 au zaidi, au chini ya 45 akiwa na watoto chini ya miaka 15; chini y
- covers: True
- **reply:** Pensheni ya mjane au mgane hulipwa maisha yote au hadi aolewe au aoe tena ikiwa ana miaka 45 au zaidi, au chini ya 45 akiwa na watoto chini ya miaka 15; chini ya 45 bila watoto wa namna hiyo hulipwa kwa miaka miwili tangu kifo. Mtoto hulipwa hadi miaka 18, au hadi amalize elimu ya muda wote lakini si zaidi ya miaka 21, au maisha yote akiwa na ulemavu.

VERDICT: &nbsp;

### 19. `q19_04060_k1` (AN12, family P2_one_fact_render, answer)
- **message:** Pensheni ya ulemavu wa kudumu wa asilimia mia moja hukokotolewaje?
- facts shown: Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,00
- covers: True
- **reply:** Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,000 kwa mwezi.

VERDICT: &nbsp;

### 20. `q19_01034_k1` (AN12, family P2_one_fact_render, answer)
- **message:** faini ya kuchelewa ritani ya SDL ni shilingi ngapi kwa kampuni?
- facts shown: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye rita
- covers: True
- **reply:** Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 21. `q19_01011_k1` (AN12, family P2_one_fact_render, answer)
- **message:** Sheria ya Usimamizi wa Kodi inatumika kwa kodi gani?
- facts shown: Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi 
- covers: True
- **reply:** Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi ya mapato (PAYE na kodi ya zuio), VAT na SDL.

VERDICT: &nbsp;

### 22. `q19_01577_k1` (AN12, family P2_one_fact_render, answer)
- **message:** Nilishindwa kufika CMA siku ile, kesi yangu imefutwa naweza kurudisha?
- facts shown: Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa l
- covers: True
- **reply:** Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.

VERDICT: &nbsp;

### 23. `q19_02421_k1` (AN12, family P2_one_fact_render, answer)
- **message:** Chama chetu cha ushirika kinalipa kodi ya mapato?
- facts shown: Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pa
- covers: True
- **reply:** Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pamoja na uuzaji na usambazaji), ujenzi wa nyumba za wanachama, biashara ya usambazaji kwa manufaa ya wanachama, au akiba na mikopo, na mauzo ya mwaka hayazidi shilingi milioni 100.

VERDICT: &nbsp;

### 24. `q20_01011_k2` (H12, family P3_abstain_k2, answer)
- **message:** Ada ya ukaguzi wa umeme ilipunguzwa mwaka 2025 kutoka kiasi gani?
- facts shown: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inay | Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na u
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 25. `q20_00298_k2` (H11, family P3_abstain_k2, answer)
- **message:** Gharama zipi hazikatwi hata zikilipwa na biashara?
- facts shown: Shughuli ya 4 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Biashara ya saluni, isipokuwa ikiendeshwa hotelini au kwa madhumuni ya utalii. | Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 26. `q20_00955_k2` (H12, family P3_abstain_k2, answer)
- **message:** refund ya VAT naomba ndani ya miaka 3?
- facts shown: Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya n | Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 27. `q20_00002_k2` (H10, family P3_abstain_k2, answer)
- **message:** Ni kiasi gani kinalipwa kabla pingamizi la kodi halijakubaliwa?
- facts shown: Kamishna wa TRA anapaswa kuamua pingamizi ndani ya muda gani? Ndani ya miezi 6 tangu tarehe pingamizi lilipokubaliwa. | Mwanachama wa NSSF akifa, warithi wake hulipwa pensheni ikiwa wakati wa kifo alikuwa na haki ya pensheni ya ulemavu au ya uzeeni. Warithi ni mke au mume, mtoto 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 28. `q20_00668_k2` (H11, family P3_abstain_k2, answer)
- **message:** Je, taasisi ya Serikali inayofanya shughuli za kiuchumi inatakiwa kusajiliwa VAT?
- facts shown: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma  | Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hich
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 29. `q20_00157_k3` (H10, family P4_abstain_k3, answer)
- **message:** leseni ya biashara niweke wapi?
- facts shown: NSSF hulipa mafao haya: pensheni ya uzeeni, pensheni ya ulemavu, pensheni ya warithi, msaada wa mazishi, fao la uzazi, fao la kukosa ajira na fao la afya. | Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo | Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usik
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 30. `q20_00358_k3` (H11, family P4_abstain_k3, answer)
- **message:** nimeuza kwa mkopo, VAT yake inadaiwa lini?
- facts shown: GN 487A imetolewa chini ya sheria gani? Imetolewa chini ya Sheria ya Leseni za Biashara. | ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la | Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hich
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;
