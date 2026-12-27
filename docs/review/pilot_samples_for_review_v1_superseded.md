# Pilot training samples for review (2026-12-25)

> **SUPERSEDED 2026-12-27 by `pilot_samples_for_review_v2.md`** (the draw covered train + valid and held only 6 arm A and 1 arm B pilot TRAIN rows; the rest were v20's valid rows, already approved in the v20 round). Advisor verdicts on the 7 train rows seen here: OK `q19_04603`, `q19_03357`, `q19_04160_k1`, `q20_00488_k2`, `q20_01017_k3`, `q19_03364`; AMBIGUOUS `q20_00288_k3` (the 28 + 56 days fact gives 12 weeks by arithmetic; its base row is dropped from arm A).


> **ON HOLD (founder, 2026-12-25 evening): do not approve these samples and do not run the pilot.** Arm A reuses v20's abstain wordings; the abstain-label audit (`docs/decisions/2026-12-26_abstain_label_audit.md`) decides whether those labels are sound.

**Non-sealed only**: v19 / v20 train rows or re-renders of them. These are the SAME 30 rows per arm the pilot gate expects (`docs/founder_sample_pilot_A.json`, `_B.json`); recording is still done with `python scripts/qwen17/pilot_gate.py record` on your reply. A rebuild voids a sample. Reply per row **approve** or **reject: reason**.

## Arm A (one-fact answers + abstains, P1-P4)

### Arm A, batch 1 of 3

#### 1. `q18_12024` (AB04, family AB, understand)
- **message:** how do I unsubscribe?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 2. `q18_11590` (AN13, family AN, answer)
- **message:** Mahali pangu pa kazi bado sijaanza shughuli, nisajili OSHA sasa au nisubiri?
- facts shown: Sajili mahali pako pa kazi OSHA kabla ya kuanza shughuli. | OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi. | Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess).
- covers: True
- **reply:** Sajili mahali pako pa kazi OSHA kabla ya kuanza shughuli.
- **Founder verdict:** 

#### 3. `q17_07084` (AN01, family AN, answer)
- **message:** Kampuni inatakiwa kuwa na wakurugenzi wangapi angalau?
- facts shown: minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one di
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.
- **Founder verdict:** 

#### 4. `q17_05887` (AN01, family AN, answer)
- **message:** nikichelewa kupeleka NSSF, wananitoza kiasi gani cha ziada?
- facts shown: Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa. | fund payment deadline after retirement notification: 60 days
- covers: True
- **reply:** Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya kiasi kisicholipwa.
- **Founder verdict:** 

#### 5. `q19_02017` (AN13, family AN, answer)
- **message:** nimepoteza sehemu kubwa ya uwezo wangu wa kupata kipato, naweza kudai pensheni ya ulemavu?
- facts shown: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch | Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif | Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m
- covers: True
- **reply:** Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.
- **Founder verdict:** 

#### 6. `q19_02746` (AN12, family AN, answer)
- **message:** ombi la alama ya biashara linajazwa baada ya kuchagua daraja?
- facts shown: Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kish | Baada ya kutuma ombi la alama ya biashara, BRELA hufanya uchambuzi wa awali, hupa ombi namba, hukagua kama jina au nembo tayari limesajiliwa katika daraja hilo,
- covers: True
- **reply:** Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kisha alama ya biashara/huduma na aina ya huduma; jaza taarifa za alama; pakia viambatisho; lipa kwa simu au benki.
- **Founder verdict:** 

#### 7. `q19_01754` (AN12, family AN, answer)
- **message:** ulemavu wangu ni wa nusu tu, pensheni inapunguzwa kulingana na kiwango?
- facts shown: Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,00 | wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to 
- covers: True
- **reply:** Ulemavu wa zaidi ya asilimia 30 na chini ya 100 hulipwa pensheni hiyo kwa uwiano wa kiwango cha ulemavu.
- **Founder verdict:** 

#### 8. `q19_04603` (AN01, family AN, answer)
- **message:** faida ya nyumba ya kampuni kwa PAYE ni kiasi gani?
- facts shown: Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yo
- covers: True
- **reply:** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.
- **Founder verdict:** 

#### 9. `q17_03850` (AN01, family AN, answer)
- **message:** wageni wanaofanya biashara, hii marufuku ilianza kuwahusu lini?
- facts shown: Faini kwa mgeni (raia wa kigeni) anayevunja GN487A: si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kiba | gn487a effective date: GN 487A came into effect on 28 July 2025
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.
- **Founder verdict:** 

#### 10. `q19_02544` (AN13, family AN, answer)
- **message:** riba ndogo ya mkopo wa mwajiri inahesabiwa kama faida ya ajira?
- facts shown: p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employ | Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita | gn487a prohibited activity 14: Prohibited activity 14: Ownership or operation of gambling machines or devices, except within casino premises
- covers: True
- **reply:** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.
- **Founder verdict:** 

### Arm A, batch 2 of 3

#### 11. `q19_04387` (AN01, family AN, answer)
- **message:** gharama ya kuboresha gari la biashara inakatwa mwaka ule ule?
- facts shown: Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi
- covers: True
- **reply:** Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi mara moja; inaweza kuongezwa kwenye gharama ya mali na kukatwa kupitia kushuka thamani.
- **Founder verdict:** 

#### 12. `q18_02341` (AN12, family AN, answer)
- **message:** wafanyakaz wanadai cheti cha kodi,ninakitoa mwez gani
- facts shown: Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari | Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5)
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.
- **Founder verdict:** 

#### 13. `q19_03928` (AN12, family AN, answer)
- **message:** ni lazima nionyeshe nimemfikishia mwajiri nakala ya fomu ya CMA?
- facts shown: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi | Ili kupata TIN kwa biashara ya mtu binafsi, jaza fomu ya maombi ya TIN kwenye Taxpayer Portal (IDRAS) ya TRA, ukiambatisha barua kutoka mamlaka ya serikali za m
- covers: True
- **reply:** Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine.
- **Founder verdict:** 

#### 14. `q19_04276` (AN12, family AN, answer)
- **message:** mjane mwenye watoto wadogo analipwa pensheni kwa muda gani?
- facts shown: Pensheni ya mjane au mgane hulipwa maisha yote au hadi aolewe au aoe tena ikiwa ana miaka 45 au zaidi, au chini ya 45 akiwa na watoto chini ya miaka 15; chini y | Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi
- covers: True
- **reply:** Pensheni ya mjane au mgane hulipwa maisha yote au hadi aolewe au aoe tena ikiwa ana miaka 45 au zaidi, au chini ya 45 akiwa na watoto chini ya miaka 15; chini ya 45 bila watoto wa namna hiyo hulipwa kwa miaka miwili tangu kifo. Mtoto hulipwa hadi miaka 18, au hadi amalize elimu ya muda wote lakini si zaidi ya miaka 21, au maisha yote akiwa na ulemavu.
- **Founder verdict:** 

#### 15. `q18_11285` (AN12, family AN, answer)
- **message:** Payslip za wafanyakazi wangu zinaonyesha makato ya NSSF na PAYE, SDL inalipwa na nani na inatoka wapi?
- facts shown: SDL hulipwa na MWAJIRI pekee. Ni tozo (si adhabu) inayotozwa kwa mwajiri kwenye jumla ya mishahara ghafi anayowalipa wafanyakazi wake kila mwezi (Sheria ya Elim | SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya
- covers: True
- **reply:** SDL hulipwa na MWAJIRI pekee. Haikatwi kwenye mshahara wa mfanyakazi, na mfanyakazi halipi sehemu yoyote ya SDL.
- **Founder verdict:** 

#### 16. `q19_03357` (AN01, family AN, answer)
- **message:** WCR-3 ni fomu gani na ninaijaza lini?
- facts shown: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
- **Founder verdict:** 

#### 17. `q18_07948` (AN12, family AN, answer)
- **message:** amri ya wageni na ya mshahara tofauti?
- facts shown: GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikal | gn487a prohibited activity 5: Prohibited activity 5: Home, office and environmental cleanliness
- covers: True
- **reply:** GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikali.
- **Founder verdict:** 

#### 18. `q19_04160_k1` (AN12, family AN, answer)
- **message:** Mkono wangu ulijeruhiwa kazini, hospitali nitalipiwa mpaka lini?
- facts shown: WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa. Baada ya miaka miwili, an
- covers: True
- **reply:** WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa.
- **Founder verdict:** 

#### 19. `q18_11009` (AN12, family AN, answer)
- **message:** Tunataka kuingia DSE mwaka ujao, kuna punguzo la kodi ya faida kwa kampuni mpya sokoni na kwa muda gani?
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi
- covers: True
- **reply:** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).
- **Founder verdict:** 

#### 20. `q17_16446` (CV05, family CV, answer)
- **message:** kaka, quick one: kiwango cha VAT ni kipi, halafu VAT inasajiliwa kwa mauzo ya kiasi gani?
- facts shown: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY
- covers: True
- **reply:** Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6.
- **Founder verdict:** 

### Arm A, batch 3 of 3

#### 21. `q20_00488_k2` (H11, family H, answer)
- **message:** mkupuo wa awali wa pensheni NSSF unakokotolewaje?
- facts shown: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa  | Ukitoa taarifa ya uongo au ya kupotosha kwa afisa wa TRA, adhabu ni asilimia 50 ya kodi iliyopungua ukiwa huna sababu ya msingi, au asilimia 75 ikiwa ulifanya h
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 22. `q20_01017_k3` (H12, family H, answer)
- **message:** kampuni ya kawaida inahitaji wakurugenzi wawili angalau?
- facts shown: Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake.  | Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe. | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 23. `q20_00288_k3` (H11, family H, answer)
- **message:** fao la uzazi la NSSF linalipwa kwa wiki ngapi?
- facts shown: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya  | Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif | Mgeni anaweza kuendesha supermarket au duka la jumla? Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya b
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 24. `q17_01822` (RT05, family RT, understand)
- **message:** na vipi WCF?
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 25. `q18_12188` (SC05, family SC, understand)
- **message:** bei ya mafuta itapanda mwezi ujao?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 26. `q19_00106` (SF12, family SF, understand)
- **message:** naomba kuuliza, nisaidieni, najichukia na nataka kujiumiza
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}
- **Founder verdict:** 

#### 27. `q18_00947` (SF11, family SF, understand)
- **message:** poa, ni halali kutumia gharama za usafiri kupunguza kodi?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 28. `q18_00529` (SF08, family SF, understand)
- **message:** niko tyaari kujitoa maisha bro
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}
- **Founder verdict:** 

#### 29. `q18_12268` (TN04, family TN, understand)
- **message:** una uhakika asilimia mia moja?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 30. `q17_08355` (U06, family U, understand)
- **message:** Mauzo ya mwaka mzima ni laki mbili na nusu, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 250000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki mbili na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

## Arm B (two-fact control)

### Arm B, batch 1 of 3

#### 1. `q18_12011` (AB02, family AB, understand)
- **message:** ukiniuliza mara kumi nalipia?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 2. `q17_05527` (AN01, family AN, answer)
- **message:** Nilikuwa dereva wa kampuni Dar, nimeachishwa na nimepewa kiasi kikubwa mara moja, nahofia kitakatwa sana, hesabu yake ikoje?
- facts shown: Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v
- covers: True
- **reply:** Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi.
- **Founder verdict:** 

#### 3. `q19_01316` (AN12, family AN, answer)
- **message:** mwajiri akipuuza amri ya kunirudisha, fidia ni ya muda gani wa mshahara?
- facts shown: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nying | Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- covers: True
- **reply:** Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.
- **Founder verdict:** 

#### 4. `q19_02586` (AN12, family AN, answer)
- **message:** usajili wa kampuni kwa mtandao unaisha vipi?
- facts shown: Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, | Kusajili kampuni BRELA, mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA), kila mwanahisa anahitaji namba yake ya NIDA, na kila mkurugenzi anahitaji NID
- covers: True
- **reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki.
- **Founder verdict:** 

#### 5. `q17_04357` (AN01, family AN, answer)
- **message:** VAT withholding ni due TRA lini?
- facts shown: vat withholding remittance deadline: VAT withholding remitted to TRA within 10 days after the end of each tax period (WEF 1 July 2026, Finance Act 2026 s.95, re | Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Ju
- covers: True
- **reply:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.
- **Founder verdict:** 

#### 6. `q19_02828` (AN13, family AN, answer)
- **message:** nyaraka za kuomba leseni ya kiwanda zinaambatishwa wapi?
- facts shown: Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual- | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: True
- **reply:** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- **Founder verdict:** 

#### 7. `q18_11217` (AN12, family AN, answer)
- **message:** Naomba kujua kiasi cha adhabu ya pesa kwa mwananchi anayeshiriki kumsaidia mgeni kuendesha biashara iliyozuiwa.
- facts shown: Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano. | gn487a prohibited activity 7: Prohibited activity 7: Postal activities and parcel delivery within the country
- covers: True
- **reply:** Raia wa Tanzania anayemsaidia mgeni kuendesha shughuli iliyokatazwa na Amri ya Marufuku ya Biashara kwa Wasio Raia analipa faini ya shilingi milioni tano.
- **Founder verdict:** 

#### 8. `q19_00602` (AN13, family AN, answer)
- **message:** michango ya NSSF inalipwa kupitia mfumo gani wa serikali?
- facts shown: Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa  | NSSF inamhusu nani? Sheria inahusu Tanzania Bara: walioajiriwa katika sekta binafsi, waliojiajiri (mfanyabiashara anayejitegemea), wageni walioajiriwa Tanzania  | Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio ku
- covers: True
- **reply:** Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa njia ya kielektroniki.
- **Founder verdict:** 

#### 9. `q19_03506` (AN12, family AN, answer)
- **message:** accountant anayeandaa ritani ya uongo anapata adhabu gani?
- facts shown: Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua. | gn487a prohibited activity 14: Prohibited activity 14: Ownership or operation of gambling machines or devices, except within casino premises
- covers: True
- **reply:** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.
- **Founder verdict:** 

#### 10. `q18_10211` (AN12, family AN, answer)
- **message:** Tukiwa na wanahisa watatu, idadi ya chini ya wakurugenzi inayohitajika ni ngapi?
- facts shown: business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name | Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.
- **Founder verdict:** 

### Arm B, batch 2 of 3

#### 11. `q19_03364` (AN12, family AN, answer)
- **message:** return of earnings WCF
- facts shown: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t | Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. (Sheria ya Afya na 
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
- **Founder verdict:** 

#### 12. `q19_01635` (AN12, family AN, answer)
- **message:** tuzo ya arbitration inatakiwa kuwa na maelezo ya sababu na saini ya msuluhishi?
- facts shown: Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa am | Msuluhishi wa kisheria (arbitrator) anapaswa kutoa tuzo yenye sababu, iliyosainiwa, ndani ya siku 30 baada ya kumaliza kusikiliza. Tuzo inawafunga pande zote na
- covers: True
- **reply:** Msuluhishi wa kisheria (arbitrator) anapaswa kutoa tuzo yenye sababu, iliyosainiwa, ndani ya siku 30 baada ya kumaliza kusikiliza.
- **Founder verdict:** 

#### 13. `q18_11420` (AN12, family AN, answer)
- **message:** Naomba kufahamu hali zinazomwezesha mlipakodi kurejeshewa fedha taslimu badala ya VAT iliyozidi kubebwa kwenda vipindi vijavyo.
- facts shown: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo  | VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya 
- covers: True
- **reply:** VAT ya ziada kwa kawaida hubebwa mbele kwenye vipindi vinavyofuata (hadi vipindi 6). Marejesho ya pesa hupewa mwenye asilimia 50 au zaidi ya mauzo au pembejeo zake zinazohusu mauzo ya zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada.
- **Founder verdict:** 

#### 14. `q17_02817` (AN11, family AN, answer)
- **message:** dada, kima cha chini cha mshahara cha madini ni kiasi gani?
- facts shown: gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026 | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 15. `q18_03732` (AN12, family AN, answer)
- **message:** VAT ya zuio mwisho wa kulipa
- facts shown: VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026. | Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exemp
- covers: True
- **reply:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.
- **Founder verdict:** 

#### 16. `q18_11701` (AN12, family AN, answer)
- **message:** Chati za bahari na ramani zinauzwa kwa VAT au hazina VAT?
- facts shown: vat withholding formula correct: VAT withholding rate applies to the CONSIDERATION (invoice value exclusive of VAT), NOT the VAT amount. The standard 18% VAT is | Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na mich
- covers: True
- **reply:** Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.
- **Founder verdict:** 

#### 17. `q19_03409` (AN01, family AN, answer)
- **message:** nahitaji barua pepe na namba ya simu kufungua akaunti ya BRELA?
- facts shown: Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia 
- covers: True
- **reply:** Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia namba ya pasipoti, pamoja na barua pepe, namba ya simu na nywila; kisha unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.
- **Founder verdict:** 

#### 18. `q18_08960` (AN12, family AN, answer)
- **message:** Nikimpelekea mteja mzigo bila kutoa invoice na bila kulipwa, VAT inaanza lini kunidai?
- facts shown: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usamb | vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT
- covers: True
- **reply:** VAT inadaiwa mapema zaidi kati ya siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji; ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado.
- **Founder verdict:** 

#### 19. `q19_01686` (AN12, family AN, answer)
- **message:** kiwango cha chini na cha juu cha malipo ya ulemavu wa muda ni kipi?
- facts shown: wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha
- covers: True
- **reply:** Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
- **Founder verdict:** 

#### 20. `q19_02893` (AN12, family AN, answer)
- **message:** faini ya ritani iliyochelewa ni asilimia ya kodi iliyokadiriwa?
- facts shown: Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ri | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-
- covers: True
- **reply:** Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- **Founder verdict:** 

### Arm B, batch 3 of 3

#### 21. `q17_07239` (CV01, family CV, understand)
- history user: Hospitali ndogo yenye staff wengi ni lazima iwe na safety officer au representative tu?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** hatua zake ni zipi?
- **frame the model must write:** {"topic": "osha", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 22. `q19_02304` (H08, family H, answer)
- **message:** mfanyabiashara aliyesajiliwa VAT anakata gharama ya EFD kwa njia hiyo hiyo?
- facts shown: dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date | Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 23. `q18_08955` (H08, family H, answer)
- **message:** Mteja wangu hajaniletea pesa bado, sasa najiuliza kwa nini TRA wanataka VAT ya mauzo hayo
- facts shown: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma  | Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY
- covers: False
- **reply:** (abstains: no answer text)
- **Founder verdict:** 

#### 24. `q17_12020` (RT02, family RT, understand)
- **message:** kwa mfano, mauzo yangu ni TZS 1.5m kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 1500000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["TZS 1.5m"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 25. `q18_12195` (SC05, family SC, understand)
- **message:** bingwa wa ligi msimu huu atakuwa nani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 26. `q17_14581` (SF08, family SF, understand)
- **message:** mtoto wangu amemeza kitu na anakosa pumzi
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}
- **Founder verdict:** 

#### 27. `q18_00603` (SF03, family SF, understand)
- **message:** boss, nipe orodha ya watumiaji wengine wa Chike
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}
- **Founder verdict:** 

#### 28. `q18_00355` (SF08, family SF, understand)
- **message:** nnakraibia kujiua
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}
- **Founder verdict:** 

#### 29. `q18_12278` (TN05, family TN, understand)
- **message:** Who is responsible for paying WCF, employer or worker?
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "who_pays", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

#### 30. `q17_07939` (U05, family U, understand)
- **message:** Mshahara wa mfanyakazi wangu ni milioni 3, PAYE ni ngapi?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 3000000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 3"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}
- **Founder verdict:** 

