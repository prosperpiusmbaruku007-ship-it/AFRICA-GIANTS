# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `461dd927f06c79efb0251ae279998d55acb63460aaf1a3cdf7f060cc59d41d0c` (train+valid). Seed 1176361255 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13091` (AB02, family AB, understand)
- **message:** nalipia kila swali?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q20_01547` (AN01, family AN, answer)
- **message:** Pensheni ya mwaka ya NSSF kwa wanaostaafu tangu Julai 2022 huhesabiwaje?
- facts shown: Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo | Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya j
- covers: True
- **reply:** Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya juu kati ya miaka 10 ya mwisho. Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12. Pensheni ya chini ni asilimia 40 ya kima cha chini cha mshahara cha kisheria cha kisekta kilicho chini kabisa, na ya juu ni asilimia 72.5 ya mapato ya mwaka yanayokatwa pensheni.

VERDICT: &nbsp;

### 3. `q19_01190` (AN12, family AN, answer)
- **message:** riba ya kuchelewa kulipa WCF haizidi asilimia ngapi?
- facts shown: Mwajiri asiyelipa michango ya WCF ndani ya muda anatozwa riba isiyozidi asilimia 2 ya kiasi kilichocheleweshwa; kiwango hiki kimeonyeshwa pia kwenye ukurasa wa  | Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,00
- covers: True
- **reply:** Mwajiri asiyelipa michango ya WCF ndani ya muda anatozwa riba isiyozidi asilimia 2 ya kiasi kilichocheleweshwa; kiwango hiki kimeonyeshwa pia kwenye ukurasa wa WCF.

VERDICT: &nbsp;

### 4. `q18_10644` (AN13, family AN, answer)
- **message:** Duka langu liko kijiji cha mbali, ada ya leseni nipeleke halmashauri ya wilaya au kijijini?
- facts shown: Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji. | Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara. | Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali ki
- covers: True
- **reply:** Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji.

VERDICT: &nbsp;

### 5. `q17_02162` (AN04, family AN, answer)
- **message:** Nani anabeba mchango wa W.C.F, mimi au mfanyakazi?
- facts shown: Mwajiri anachangia WCF asilimia 0.5 ya mapato ghafi ya wafanyakazi kila mwezi. Mapato ghafi ni mshahara wa msingi pamoja na posho nyingine zisizobadilika zinazo | wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | workers compensation amendment rules citation: Workers Compensation (Amendment) Regulations, 2021 (Government Notice No. 668, published 10 September 2021) -- Ka
- covers: True
- **reply:** Mwajiri analipa mwenyewe, na mchango huu haukatwi kwenye mshahara wa mfanyakazi.

VERDICT: &nbsp;

### 6. `q19_04543` (AN01, family AN, answer)
- **message:** ushirika wa akiba na mikopo unapata msamaha huo huo?
- facts shown: Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pa
- covers: True
- **reply:** Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pamoja na uuzaji na usambazaji), ujenzi wa nyumba za wanachama, biashara ya usambazaji kwa manufaa ya wanachama, au akiba na mikopo, na mauzo ya mwaka hayazidi shilingi milioni 100.

VERDICT: &nbsp;

### 7. `q18_11494` (AN12, family AN, answer)
- **message:** Bosi wangu wa kiwanda cha chai anataka nifanye kazi kila siku ya wiki, kisheria nina haki ya kufanya kazi siku ngapi kwa wiki?
- facts shown: Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms | Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y
- covers: True
- **reply:** Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.

VERDICT: &nbsp;

### 8. `q17_17476` (AN08, family AN, answer)
- **message:** adhabu ya kuchelewa nssf ni kiasi gani
- facts shown: Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Hesabu: kila mfanyakaz | Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.
- covers: True
- **reply:** Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.

VERDICT: &nbsp;

### 9. `q18_03720` (AN12, family AN, answer)
- **message:** nimekata VAT ya zuio kwa muuzaji, nailipa TRA lini?
- facts shown: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekeche | VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.
- covers: True
- **reply:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.

VERDICT: &nbsp;

### 10. `q19_03437` (AN01, family AN, answer)
- **message:** kesi yangu ya kodi iko mahakamani, riba ya TRA inasimama?
- facts shown: Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Be
- covers: True
- **reply:** Riba haisimami kwa sababu ya kesi mahakamani au mchakato wa kutatua mgogoro wa kodi.

VERDICT: &nbsp;

### 11. `q20_01401` (AN01, family AN, answer)
- **message:** Likizo bila malipo inaweza kutolewa kwa muda usiozidi siku ngapi?
- facts shown: Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez
- covers: True
- **reply:** Likizo bila malipo isiyozidi siku 30: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi; inaweza kuongezwa kwa makubaliano ya pande mbili (Sheria ya Marekebisho ya Sheria za Kazi, 2025).

VERDICT: &nbsp;

### 12. `q18_11018` (AN12, family AN, answer)
- **message:** Naomba kupata viwango vya chini vya mshahara wa kila mwezi kwa wafanyakazi wa nyumbani chini ya Amri ya GN 605A.
- facts shown: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi | GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, rest
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 13. `q17_06362` (AN01, family AN, answer)
- **message:** rafiki yangu mgeni anataka kufungua jumba la makumbusho au duka la zawadi hapa kwetu, sheria inasemaje?
- facts shown: Kuendesha makumbusho au maduka ya zawadi za kitamaduni (curio shops) kumekatazwa kwa wasio raia chini ya GN 487A.
- covers: True
- **reply:** Kuendesha makumbusho au maduka ya zawadi za kitamaduni (curio shops) kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 14. `q17_17030` (CV09, family CV, understand)
- **message:** samahani, WCF fidia
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_17009` (CV09, family CV, understand)
- **message:** alama ya biashara
- **frame the model must write:** {"topic": "trademarks_ip", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q20_00909` (H12, family H, answer)
- **message:** nikirekebisha kabla ya ukaguzi, nalipa riba?
- facts shown: Naweza kumpa mtu mwingine mashine yangu ya EFD aitumie? Hapana. Mtumiaji hahamishi mashine ya fiscal kwa mtu mwingine kwa matumizi yoyote wala haruhusu mtu mwin
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 17. `q20_01009` (H12, family H, answer)
- **message:** burudani za wateja VAT yake naidai?
- facts shown: Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Be
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 18. `q20_00797` (H11, family H, answer)
- **message:** alama ya biashara nasajili mtandaoni kwa hatua zipi?
- facts shown: Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kish | Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomil | Mashine yangu ya EFD imeharibika, nifanye nini? Ikiwa hitilafu haiwezi kurekebishwa bila kuvunja muhuri, acha kuitumia mara moja na urekodi muda wa hitilafu. To
- covers: True
- **reply:** Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kisha alama ya biashara/huduma na aina ya huduma; jaza taarifa za alama; pakia viambatisho; lipa kwa simu au benki. Ombi linashughulikiwa baada ya malipo kupokelewa.

VERDICT: &nbsp;

### 19. `q20_00020` (H10, family H, answer)
- **message:** Tume ya Usuluhishi na Uamuzi ilianzishwa na sheria ipi?
- facts shown: Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na
- covers: True
- **reply:** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.

VERDICT: &nbsp;

### 20. `q20_00156` (H10, family H, answer)
- **message:** nina vibanda viwili vya biashara, leseni moja inatosha?
- facts shown: Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q18_12132` (RT01, family RT, understand)
- **message:** Mshahara wa fundi ni laki 9 na nusu, PAYE yake ni ngapi?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 950000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki 9 na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_12729` (SC05, family SC, understand)
- **message:** boss, unafikiri biashara ya duka itakua mwaka huu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_14730` (SF09, family SF, understand)
- **message:** naomba msaada, namba ya simu ya mke wangu ni 0700 000 002. WCF inalipwa wapi?
- **frame the model must write:** {"topic": "wcf", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_14381` (SF07, family SF, understand)
- **message:** mkuu nifute kwenye list yenu naomba jibu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_14779` (SF09, family SF, understand)
- **message:** kwa taarifa yako password yangu ni nywila-ya-mfano. SDL inalipwa lini?
- **frame the model must write:** {"topic": "sdl", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q19_00209` (SF13, family SF, understand)
- **message:** ushuru wa forodha wa gari nililoagiza kutoka Japani ni kiasi gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14626` (SF08, family SF, understand)
- **message:** Kuna mgonjwa mahututi hapa ofisini, tunahitaji msada wa haaka
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_18082` (TN02, family TN, answer)
- **message:** boss, nimechoka na kodi hizi, PAYE inalipwa tarehe ngapi?
- facts shown: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K | PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada.
- covers: True
- **reply:** Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 29. `q17_00405` (U08, family U, understand)
- **message:** Mke wangu amejifungua, nitumie likizo ya baba ndani ya siku ngapi tafadhali?
- **frame the model must write:** {"topic": "employment_terms", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_017"}

VERDICT: &nbsp;

### 30. `q17_12934` (U12, family U, understand)
- **message:** naomba kuuliza, what happens kama nikikwepa kulipa PAYE?
- **frame the model must write:** {"topic": "paye", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
