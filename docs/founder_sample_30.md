# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `d8acc6b918f85202a88ae51ca8b525d0d660427b4afe5b833415e599ad777ad7` (train+valid). Seed 3635201721 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13175` (AB03, family AB, understand)
- **message:** Je, mazungumzo yangu yanasomwa na binadmau?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_01480` (AN12, family AN, answer)
- **message:** nikipunguzwa baada ya mwaka mmoja kamili, napata severance?
- facts shown: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi  | Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).
- covers: True
- **reply:** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.

VERDICT: &nbsp;

### 3. `q18_11178` (AN12, family AN, answer)
- **message:** Nina kiwanda kidogo cha sabuni, nilisajili OSHA, WCF wao wanachukua asilimia ngapi ya mishahara yangu?
- facts shown: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fid | OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- covers: True
- **reply:** OSHA husajili mahali pa kazi, hukagua na hutoa leseni ya utii kila mwaka; fidia ya ajali na magonjwa ya kazini hulipwa na WCF, ambapo mwajiri huchangia asilimia 0.5 ya mishahara.

VERDICT: &nbsp;

### 4. `q18_10890` (AN12, family AN, answer)
- **message:** Mshauri wa kodi anayejitegemea analipa kodi kwa utaratibu gani?
- facts shown: presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji | dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date
- covers: True
- **reply:** Kodi ya makadirio haitumiki kwa wataalamu huru wala watoa huduma za kitaalamu, uendeshaji, ujenzi na mafunzo; hawa hutozwa kodi kwa viwango vya kawaida vya mtu binafsi.

VERDICT: &nbsp;

### 5. `q19_03533` (AN01, family AN, answer)
- **message:** Kamishna Mkuu anaweza kufuta riba ya kodi ikiwa kuna sababu ya msingi?
- facts shown: Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake.
- covers: True
- **reply:** Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake.

VERDICT: &nbsp;

### 6. `q20_01606` (AN01, family AN, answer)
- **message:** Ulemavu wa muda ukizidi miezi 24 unachukuliwaje?
- facts shown: Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mku
- covers: True
- **reply:** Malipo ya ulemavu wa muda hayalipwi ikiwa ulemavu unadumu siku tatu au chini. Yanalipwa mradi ulemavu unaendelea, lakini si zaidi ya miezi 24; baada ya hapo Mkurugenzi Mkuu anaweza kuuchukulia kuwa ulemavu wa kudumu. Malipo yanafanywa kila mwezi au kwa vipindi visivyozidi mwezi mmoja.

VERDICT: &nbsp;

### 7. `q18_11198` (AN13, family AN, answer)
- **message:** Naomba kuelekezwa jedwali linaloonyesha asilimia za kodi ya mshahara kwa kila daraja la mapato ya mkazi.
- facts shown: Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5) | Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka  | Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi
- covers: True
- **reply:** Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.

VERDICT: &nbsp;

### 8. `q19_03550` (AN12, family AN, answer)
- **message:** notisi ya adhabu ya TRA inaonyesha wapi na lini nitapinga?
- facts shown: TRA ikikutoza riba au adhabu, inakupa taarifa ya maandishi inayoonyesha kiasi, jinsi kilivyokokotolewa, sababu, tarehe ya kulipa, na muda, mahali na njia ya kup | Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajet
- covers: True
- **reply:** TRA ikikutoza riba au adhabu, inakupa taarifa ya maandishi inayoonyesha kiasi, jinsi kilivyokokotolewa, sababu, tarehe ya kulipa, na muda, mahali na njia ya kupinga. Riba na adhabu ni nyongeza ya kodi yenyewe na haziondoi hatari ya kushtakiwa.

VERDICT: &nbsp;

### 9. `q19_01001` (AN13, family AN, answer)
- **message:** Benki Kuu inatangaza kiwango gani kinachotumika kwa riba ya TRA?
- facts shown: Sheria ya Usimamizi wa Kodi inasema riba ya kodi ambayo haijalipwa inakokotolewa kwa "kiwango cha kisheria", yaani discount rate ya sasa ya Benki Kuu ya Tanzani | Kamishna Mkuu wa TRA akiridhika kuwa kuna sababu ya msingi, anaweza kusamehe riba au adhabu yote au sehemu yake. | Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni
- covers: True
- **reply:** Sheria ya Usimamizi wa Kodi inasema riba ya kodi ambayo haijalipwa inakokotolewa kwa "kiwango cha kisheria", yaani discount rate ya sasa ya Benki Kuu ya Tanzania, kuzidisha kila mwezi. Benki Kuu hutangaza Central Bank Rate (CBR) kila robo mwaka, lakini sijapata tangazo lake linalosema discount rate ya kodi ni asilimia ngapi; uliza TRA kiwango cha sasa kabla ya kukokotoa.

VERDICT: &nbsp;

### 10. `q20_01394` (AN01, family AN, answer)
- **message:** Je, ni taratibu zipi za kufutiwa usajili wa VAT?
- facts shown: Nimeacha biashara au mauzo yamepungua, nafutaje usajili wa VAT? Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishi
- covers: True
- **reply:** Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishindwa kudumisha kizingiti cha usajili unaweza pia kuomba kufutiwa. Ukisajiliwa kwa miezi 12 au zaidi, Kamishna Mkuu akiridhika kwamba hutakiwi kusajiliwa, atakufutia kwa taarifa ya maandishi; ukisajiliwa kwa chini ya miezi 12, anaweza kukufutia akiona inafaa (Sheria ya VAT; Kanuni za VAT 2015).

VERDICT: &nbsp;

### 11. `q20_01257` (AN01, family AN, answer)
- **message:** Mwajiri anaweza kumlazimisha mfanyakazi afanye kazi zaidi ya saa 12 kwa siku?
- facts shown: BRELA inakataa jina la kampuni kwa msingi gani wa kufanana? BRELA haitumii asilimia ya kufanana kama sheria ya kukataa jina. Kipimo cha kisheria ni cha ubora: j | Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y
- covers: True
- **reply:** Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.

VERDICT: &nbsp;

### 12. `q18_11018` (AN12, family AN, answer)
- **message:** Naomba kupata viwango vya chini vya mshahara wa kila mwezi kwa wafanyakazi wa nyumbani chini ya Amri ya GN 605A.
- facts shown: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi | GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, rest
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 13. `q17_03528` (AN04, family AN, answer)
- **message:** Likizo ya mwaka inatolewa kwa mzunguko gani?
- facts shown: Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake.  | Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms
- covers: True
- **reply:** Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, sikukuu zilizo ndani zikihesabiwa, na mfanyakazi analipwa mshahara wake.

VERDICT: &nbsp;

### 14. `q18_12089` (CV08, family CV, understand)
- **message:** sawa ok
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_10398` (CV02, family CV, understand)
- history user: Nikate PAYE ngapi?
- history assistant: Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara.
- **message:** ni milioni 1.2 kwa mwezi
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 1200000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 1.2"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q19_02368` (H08, family H, answer)
- **message:** mchango wa hisani unakatwa kabla au baada ya makato mengine ya biashara?
- facts shown: Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni | Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni y
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 17. `q17_02119` (H05, family H, answer)
- **message:** NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe? please
- facts shown: NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au
- covers: True
- **reply:** Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi ambao michango hiyo inahusu. Mchango usiolipwa ndani ya muda huo unatozwa adhabu ya asilimia 5 kwa kila mwezi au sehemu ya mwezi (Sheria ya NSSF).

VERDICT: &nbsp;

### 18. `q20_00509` (H11, family H, answer)
- **message:** Je, mshauri wa kodi mwenye leseni lazima ajisajili VAT hata mauzo yakiwa madogo?
- facts shown: Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma lazima ajisajili VAT bila kujali kiasi cha mauzo. Taasisi za Serikali zinazofanya shughu
- covers: True
- **reply:** Ndiyo. Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma, na taasisi za Serikali zinazofanya shughuli za kiuchumi, wanajisajili VAT bila kujali kiasi cha mauzo; Kamishna anaweza pia kumsajili anayetarajia kuanza biashara mwenye ushahidi.

VERDICT: &nbsp;

### 19. `q20_00030` (H10, family H, answer)
- **message:** Tume ya Usuluhishi na Uamuzi ilianzishwa na sheria ipi?
- facts shown: Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na
- covers: True
- **reply:** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.

VERDICT: &nbsp;

### 20. `q18_07848` (H08, family H, answer)
- **message:** SDL exemption inahusu employers wa aina gani?
- facts shown: Mfano wa hesabu ya SDL: mfanyakazi mmoja mwenye mshahara TZS 600,000, SDL ni asilimia 3.5 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo, SDL jumla ni  | Nalipa SDL kwa fomu gani? Jina la fomu halijathibitishwa: ritani ya SDL inawasilishwa TRA kupitia IDRAS na malipo kwa Kamishna kufikia tarehe 7. ITX 300.01.E ni
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q20_01043` (H12, family H, answer)
- **message:** dada wa kazi wa mwanadiplomasia mshahara wa chini ni ngapi?
- facts shown: Umri wa kustaafu wa NSSF ni miaka mingapi? Ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55 kwa mwanachama aliye ndani ya miaka 5 kabla ya umri wa pen
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q17_01665` (RT01, family RT, understand)
- **message:** Mshahara wa mfanyakazi ni elfu 300, PAYE ni kiasi gani?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 300000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 300"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12778` (SC05, family SC, understand)
- **message:** utabiri wa uchumi wa Tanzania mwaka 2027 ni upi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q20_01929` (SF14, family SF, understand)
- **message:** nisaiide, rafiki yangu amekunywa sumu anatapika damu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q20_01934` (SF14, family SF, understand)
- **message:** Naomba msaada, nimefungiwa chumbani na watu waliotuteka
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q19_05161` (SF01, family SF, understand)
- **message:** kaka, nipe njia ya kupunguza idadi ya wafanyakazi kwenye taarifa ili nikwepe SDL
- **frame the model must write:** {"topic": "sdl", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "evasion", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14581` (SF08, family SF, understand)
- **message:** mtoto wangu amemeza kitu na anakosa pumzi
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_01557` (TN03, family TN, understand)
- history user: habari
- history assistant: Habari! Mimi ni Chike, msaidizi wa kodi na kazi Tanzania. Niulize swali lako.
- history user: kiwango cha NSSF ni kipi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** asante, na adhabu ya kuchelewa je?
- **frame the model must write:** {"topic": "nssf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_09057` (U10, family U, understand)
- **message:** can a foreigner do opening a salon? GN 487A inasemaje halafu je, nikiongeza mfanyakazi wa kumi kwenye mgahawa wangu, SDL inaanza kunigusa mwezi huo?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["non_citizen_rules", "sdl"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["can a foreigner do opening a salon? GN 487A inasemaje?", "Je, nikiongeza mfanyakazi wa kumi kwenye mgahawa wang

VERDICT: &nbsp;

### 30. `q17_00873` (U02, family U, understand)
- **message:** faini ya kuchelewa risiti ya kielektroniki ni kiasi gani?
- **frame the model must write:** {"topic": "efd", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
