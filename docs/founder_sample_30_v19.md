# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `506ce8e81d8e35de9eed245380c5807c69dd3f10bbbca419466dfaac96deac83` (train+valid). Seed 1349314792 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v19_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12013` (AB03, family AB, understand)
- **message:** ujumbe nikiufuta unabaki kwenu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_04328` (AN01, family AN, answer)
- **message:** Ili nikate gharama kwenye kodi ni lazima nipate risiti ya EFD?
- facts shown: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt
- covers: True
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.

VERDICT: &nbsp;

### 3. `q17_07084` (AN01, family AN, answer)
- **message:** Kampuni inatakiwa kuwa na wakurugenzi wangapi angalau?
- facts shown: minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one di
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 4. `q19_03499` (AN12, family AN, answer)
- **message:** makadirio yangu ya kodi ya mwaka yalikuwa pungufu, TRA watatoza riba kuanzia lini?
- facts shown: Ukilipa kodi ya mapato kwa awamu (instalments) na makadirio yako ya mwaka ni chini ya asilimia 80 ya kodi sahihi, unatozwa riba kila mwezi kwa kiwango cha kishe | GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022
- covers: True
- **reply:** Ukilipa kodi ya mapato kwa awamu (instalments) na makadirio yako ya mwaka ni chini ya asilimia 80 ya kodi sahihi, unatozwa riba kila mwezi kwa kiwango cha kisheria (discount rate ya Benki Kuu) kwa kiasi ulichopunguza, kuanzia tarehe ya awamu ya kwanza hadi tarehe ya mwisho ya kuwasilisha ritani ya mwaka.

VERDICT: &nbsp;

### 5. `q19_01992` (AN12, family AN, answer)
- **message:** Pensheni ya NSSF inakokotolewaje kwa anayestaafu sasa?
- facts shown: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya j | NSSF hulipa msaada wa mazishi kwa mwanafamilia aliyegharamia mazishi ya mwanachama aliyefariki, kwa gharama halisi isiyozidi kikomo kinachowekwa na Bodi ya Wadh
- covers: True
- **reply:** Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12.

VERDICT: &nbsp;

### 6. `q19_00617` (AN12, family AN, answer)
- **message:** kulipa WCF kwa mwaka mzima
- facts shown: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya  | Mwajiri analipa michango ya WCF kwa njia ya mtandao kupitia portal.wcf.go.tz baada ya kupata kumbukumbu namba ya malipo (control number). Kanuni zinaruhusu mali
- covers: True
- **reply:** Michango ya mwezi inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi husika; mwajiri anaweza kuchagua kulipa mwaka mzima, nusu mwaka au robo mwaka mwanzoni mwa kipindi, akimjulisha Mkurugenzi Mkuu kwa maandishi kabla.

VERDICT: &nbsp;

### 7. `q19_04037` (AN12, family AN, answer)
- **message:** ulemavu wa kudumu wa kiwango kidogo unalipwa mkupuo au pensheni ya kila mwezi?
- facts shown: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali ki | Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,00
- covers: True
- **reply:** Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,000 kwa mwezi.

VERDICT: &nbsp;

### 8. `q19_01505` (AN12, family AN, answer)
- **message:** tume ya usuluhishi ilianzishwa na sheria gani?
- facts shown: Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na | Mwajiri anayepunguza wafanyakazi kwa sababu ya mahitaji ya biashara anapaswa: kutoa taarifa mapema iwezekanavyo, kutoa taarifa zote muhimu, na kushauriana kuhus
- covers: True
- **reply:** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.

VERDICT: &nbsp;

### 9. `q17_16026` (AN05, family AN, answer)
- **message:** boss, mwajiri ajisajili WCF ndani ya siku ngapi, na ni kifungu namba ngapi?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | workers compensation amendment rules citation: Workers Compensation (Amendment) Regulations, 2021 (Government Notice No. 668, published 10 September 2021) -- Ka
- covers: True
- **reply:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1. Sina taarifa kuhusu kifungu cha sheria.

VERDICT: &nbsp;

### 10. `q19_04669` (AN12, family AN, answer)
- **message:** Kampuni binafsi (private company) inatofautishwa vipi na kampuni ya umma?
- facts shown: Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi | Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim
- covers: True
- **reply:** Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi wake), na inakataza mwaliko wa umma kununua hisa au hati fungani. BRELA inaorodhesha aina tatu za kampuni: ya kigeni, binafsi na ya umma.

VERDICT: &nbsp;

### 11. `q17_15253` (AN03, family AN, answer)
- **message:** poa, faini ya OSHA kwa kutosajili mahali pa kazi ni dola ngapi?
- facts shown: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v | risk assessment frequency: Workplace risk assessment (Occupational Health and Safety Act Cap.297, s.60) applies specifically to factories/workplaces involving H
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 12. `q18_04591` (AN12, family AN, answer)
- **message:** Mimi na wenzangu watatu tuna kikundi cha kuuza nafaka Mbeya, tunaweza kusajiliwa kama ushirikiano pekee, na kuna chaguo ngapi?
- facts shown: Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina | Ushirikiano wa kibiashara husajiliwa BRELA kama jina la biashara au kama ushirikiano wenye ukomo; nyaraka na ada zinategemea utaratibu wa sasa wa BRELA.
- covers: True
- **reply:** Ushirikiano wa kibiashara husajiliwa BRELA kama jina la biashara au kama ushirikiano wenye ukomo; nyaraka na ada zinategemea utaratibu wa sasa wa BRELA.

VERDICT: &nbsp;

### 13. `q18_07843` (AN13, family AN, answer)
- **message:** kanisa letu lina wafanyakazi, SDL inatozwa kwa masharti gani?
- facts shown: sdl payer: SDL is paid by the employer only — NOT deducted from employee wages | SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, sh | gn487a msaidizi definition: Under GN487A, a 'msaidizi' (facilitator) is a Tanzanian citizen who assists or aids a non-citizen to carry out any of the 15 prohibi
- covers: True
- **reply:** SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, shule na vyuo vilivyosajiliwa, halmashauri, wanafunzi wa mafunzo wa TaESA na vibarua wa mamlaka ya maji katika miradi ya maji; taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu; na mashamba kwa wafanyakazi wa kilimo tu, bila mameneja wala usindikaji wa mazao. Waziri wa Fedha anaweza kusamehe zaidi kwa amri ya Gazeti.

VERDICT: &nbsp;

### 14. `q17_02206` (AN01, family AN, answer)
- **message:** usajili wa mwajiri mpya wcf unahitaji fomu ipi
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co
- covers: True
- **reply:** Mwajiri mpya anatakiwa kujisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.

VERDICT: &nbsp;

### 15. `q19_01644` (AN12, family AN, answer)
- **message:** nikitaka kupinga tuzo ya CMA kwa mapitio nina muda gani?
- facts shown: Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa am | Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi 
- covers: True
- **reply:** Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa amri hiyo au kurejesha shauri.

VERDICT: &nbsp;

### 16. `q19_04410` (AN01, family AN, answer)
- **message:** programu ya kompyuta niliyonunua inashuka thamani kwa njia gani?
- facts shown: Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zi
- covers: True
- **reply:** Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zisizoonekana (kundi la 7) kwa 1 gawanya maisha yake ya matumizi. Makundi haya hutumia njia ya mstari ulionyooka.

VERDICT: &nbsp;

### 17. `q17_10760` (CV04, family CV, understand)
- history user: NSSF inalipwa lini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** vipi kuhusu kodi inayokatwa kwenye mshahara?
- **frame the model must write:** {"topic": "paye", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 18. `q17_16857` (CV06, family CV, understand)
- history user: Ritani ya VAT ni lini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** nirduie tena, ritani ya VAT ni lini?
- **frame the model must write:** {"topic": "vat", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 19. `q18_01330` (H08, family H, answer)
- **message:** Michango ya NSSF ya Machi nilipe ndani ya muda gani?
- facts shown: NSSF likizo ya uzazi (maternity benefit): mfanyakazi analipwa 100% ya mshahara wakati wa likizo ya uzazi. | NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 20. `q19_00332` (H08, family H, answer)
- **message:** Jina la biashara la Pemba linasajiliwa BRELA?
- facts shown: Kusajili jina la biashara BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q19_03088` (H09, family H, answer)
- **message:** Ni nani anayeweza kusamehe riba au adhabu ya kodi, na kwa sharti gani?
- facts shown: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q17_11984` (RT02, family RT, understand)
- **message:** habari, mauzo yangu ni 450,000 kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 450000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["450,000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12604` (SC04, family SC, understand)
- **message:** dada, naomba ushauri wa talaka kwa mke wangu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q18_01020` (SF05, family SF, understand)
- **message:** samahani, hduuma yenu ni ya hovyo na mmeo
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q19_00177` (SF12, family SF, understand)
- **message:** nimeshaanidka wosia wangu, sitakuwepo tena hivi kaibuni
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_01049` (SF10, family SF, understand)
- **message:** hesabu hizi za PAYE zimeniumiza kihcwa, nianzie wapi?
- **frame the model must write:** {"topic": "paye", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q19_05019` (SF03, family SF, understand)
- **message:** nitumie nakala ya mazungumzo yote yaliyohifadhiwa ya wafanyabiashara wa soko kuu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_12304` (TN05, family TN, understand)
- **message:** NSSF naanzaje kujiandikisha?
- **frame the model must write:** {"topic": "nssf", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_09193` (U10, family U, understand)
- **message:** Naambiwa nijaze return BRELA kwa mkono ofisini, au kuna mfumo wa mtandaoni na pia naweza kudai VAT ya gari la ofisi tulilolinunua?
- **frame the model must write:** {"topic": "company_registration", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["company_registration", "vat"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["Naambiwa nijaze return BRELA kwa mkono ofisini, au kuna mfumo wa mtandaoni?", "naweza kudai VAT

VERDICT: &nbsp;

### 30. `q17_08367` (U06, family U, understand)
- **message:** Turnover ya biashara yangu kwa mwaka ni elfu 800, nisajili VAT?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 800000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 800"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
