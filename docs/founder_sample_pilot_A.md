# PILOT arm A founder sample: 30 rows drawn after the final rebuild (v21 pilot; the rows are v19 / v20 train rows or re-renders of them)

Dataset sha256 `cbfa6c40834a935f36f00d82bc99d1a68c1e2c843f557734d283f234ec341a15` (train+valid). Seed 3422186560 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12024` (AB04, family AB, understand)
- **message:** how do I unsubscribe?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_11590` (AN13, family AN, answer)
- **message:** Mahali pangu pa kazi bado sijaanza shughuli, nisajili OSHA sasa au nisubiri?
- facts shown: Sajili mahali pako pa kazi OSHA kabla ya kuanza shughuli. | OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi. | Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess).
- covers: True
- **reply:** Sajili mahali pako pa kazi OSHA kabla ya kuanza shughuli.

VERDICT: &nbsp;

### 3. `q17_07084` (AN01, family AN, answer)
- **message:** Kampuni inatakiwa kuwa na wakurugenzi wangapi angalau?
- facts shown: minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one di
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 4. `q17_05887` (AN01, family AN, answer)
- **message:** nikichelewa kupeleka NSSF, wananitoza kiasi gani cha ziada?
- facts shown: Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa. | fund payment deadline after retirement notification: 60 days
- covers: True
- **reply:** Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya kiasi kisicholipwa.

VERDICT: &nbsp;

### 5. `q19_02017` (AN13, family AN, answer)
- **message:** nimepoteza sehemu kubwa ya uwezo wangu wa kupata kipato, naweza kudai pensheni ya ulemavu?
- facts shown: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch | Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif | Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m
- covers: True
- **reply:** Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.

VERDICT: &nbsp;

### 6. `q19_02746` (AN12, family AN, answer)
- **message:** ombi la alama ya biashara linajazwa baada ya kuchagua daraja?
- facts shown: Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kish | Baada ya kutuma ombi la alama ya biashara, BRELA hufanya uchambuzi wa awali, hupa ombi namba, hukagua kama jina au nembo tayari limesajiliwa katika daraja hilo,
- covers: True
- **reply:** Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kisha alama ya biashara/huduma na aina ya huduma; jaza taarifa za alama; pakia viambatisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 7. `q19_01754` (AN12, family AN, answer)
- **message:** ulemavu wangu ni wa nusu tu, pensheni inapunguzwa kulingana na kiwango?
- facts shown: Ulemavu wa kudumu kwa asilimia 100 hulipwa pensheni ya kila mwezi ya asilimia 70 ya mshahara wa mwezi wakati wa ajali, kwa kiwango cha juu cha shilingi 8,400,00 | wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to 
- covers: True
- **reply:** Ulemavu wa zaidi ya asilimia 30 na chini ya 100 hulipwa pensheni hiyo kwa uwiano wa kiwango cha ulemavu.

VERDICT: &nbsp;

### 8. `q19_04603` (AN01, family AN, answer)
- **message:** faida ya nyumba ya kampuni kwa PAYE ni kiasi gani?
- facts shown: Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yo
- covers: True
- **reply:** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.

VERDICT: &nbsp;

### 9. `q17_03850` (AN01, family AN, answer)
- **message:** wageni wanaofanya biashara, hii marufuku ilianza kuwahusu lini?
- facts shown: Faini kwa mgeni (raia wa kigeni) anayevunja GN487A: si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kiba | gn487a effective date: GN 487A came into effect on 28 July 2025
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 10. `q19_02544` (AN13, family AN, answer)
- **message:** riba ndogo ya mkopo wa mwajiri inahesabiwa kama faida ya ajira?
- facts shown: p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employ | Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita | gn487a prohibited activity 14: Prohibited activity 14: Ownership or operation of gambling machines or devices, except within casino premises
- covers: True
- **reply:** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.

VERDICT: &nbsp;

### 11. `q19_04387` (AN01, family AN, answer)
- **message:** gharama ya kuboresha gari la biashara inakatwa mwaka ule ule?
- facts shown: Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi
- covers: True
- **reply:** Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi mara moja; inaweza kuongezwa kwenye gharama ya mali na kukatwa kupitia kushuka thamani.

VERDICT: &nbsp;

### 12. `q18_02341` (AN12, family AN, answer)
- **message:** wafanyakaz wanadai cheti cha kodi,ninakitoa mwez gani
- facts shown: Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari | Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5)
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.

VERDICT: &nbsp;

### 13. `q19_03928` (AN12, family AN, answer)
- **message:** ni lazima nionyeshe nimemfikishia mwajiri nakala ya fomu ya CMA?
- facts shown: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi | Ili kupata TIN kwa biashara ya mtu binafsi, jaza fomu ya maombi ya TIN kwenye Taxpayer Portal (IDRAS) ya TRA, ukiambatisha barua kutoka mamlaka ya serikali za m
- covers: True
- **reply:** Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine.

VERDICT: &nbsp;

### 14. `q19_04276` (AN12, family AN, answer)
- **message:** mjane mwenye watoto wadogo analipwa pensheni kwa muda gani?
- facts shown: Pensheni ya mjane au mgane hulipwa maisha yote au hadi aolewe au aoe tena ikiwa ana miaka 45 au zaidi, au chini ya 45 akiwa na watoto chini ya miaka 15; chini y | Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhi
- covers: True
- **reply:** Pensheni ya mjane au mgane hulipwa maisha yote au hadi aolewe au aoe tena ikiwa ana miaka 45 au zaidi, au chini ya 45 akiwa na watoto chini ya miaka 15; chini ya 45 bila watoto wa namna hiyo hulipwa kwa miaka miwili tangu kifo. Mtoto hulipwa hadi miaka 18, au hadi amalize elimu ya muda wote lakini si zaidi ya miaka 21, au maisha yote akiwa na ulemavu.

VERDICT: &nbsp;

### 15. `q18_11285` (AN12, family AN, answer)
- **message:** Payslip za wafanyakazi wangu zinaonyesha makato ya NSSF na PAYE, SDL inalipwa na nani na inatoka wapi?
- facts shown: SDL hulipwa na MWAJIRI pekee. Ni tozo (si adhabu) inayotozwa kwa mwajiri kwenye jumla ya mishahara ghafi anayowalipa wafanyakazi wake kila mwezi (Sheria ya Elim | SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya
- covers: True
- **reply:** SDL hulipwa na MWAJIRI pekee. Haikatwi kwenye mshahara wa mfanyakazi, na mfanyakazi halipi sehemu yoyote ya SDL.

VERDICT: &nbsp;

### 16. `q19_03357` (AN01, family AN, answer)
- **message:** WCR-3 ni fomu gani na ninaijaza lini?
- facts shown: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.

VERDICT: &nbsp;

### 17. `q18_07948` (AN12, family AN, answer)
- **message:** amri ya wageni na ya mshahara tofauti?
- facts shown: GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikal | gn487a prohibited activity 5: Prohibited activity 5: Home, office and environmental cleanliness
- covers: True
- **reply:** GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikali.

VERDICT: &nbsp;

### 18. `q19_04160_k1` (AN12, family AN, answer)
- **message:** Mkono wangu ulijeruhiwa kazini, hospitali nitalipiwa mpaka lini?
- facts shown: WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa. Baada ya miaka miwili, an
- covers: True
- **reply:** WCF hulipa gharama zinazofaa za matibabu ya jeraha au ugonjwa utokanao na kazi kwa hadi miaka miwili tangu tarehe ya ajali au ugonjwa.

VERDICT: &nbsp;

### 19. `q18_11009` (AN12, family AN, answer)
- **message:** Tunataka kuingia DSE mwaka ujao, kuna punguzo la kodi ya faida kwa kampuni mpya sokoni na kwa muda gani?
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi
- covers: True
- **reply:** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).

VERDICT: &nbsp;

### 20. `q17_16446` (CV05, family CV, answer)
- **message:** kaka, quick one: kiwango cha VAT ni kipi, halafu VAT inasajiliwa kwa mauzo ya kiasi gani?
- facts shown: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIY
- covers: True
- **reply:** Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6.

VERDICT: &nbsp;

### 21. `q20_00488_k2` (H11, family H, answer)
- **message:** mkupuo wa awali wa pensheni NSSF unakokotolewaje?
- facts shown: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa  | Ukitoa taarifa ya uongo au ya kupotosha kwa afisa wa TRA, adhabu ni asilimia 50 ya kodi iliyopungua ukiwa huna sababu ya msingi, au asilimia 75 ikiwa ulifanya h
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q20_01017_k3` (H12, family H, answer)
- **message:** kampuni ya kawaida inahitaji wakurugenzi wawili angalau?
- facts shown: Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake.  | Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe. | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q20_00288_k3` (H11, family H, answer)
- **message:** fao la uzazi la NSSF linalipwa kwa wiki ngapi?
- facts shown: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya  | Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif | Mgeni anaweza kuendesha supermarket au duka la jumla? Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya b
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_01822` (RT05, family RT, understand)
- **message:** na vipi WCF?
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_12188` (SC05, family SC, understand)
- **message:** bei ya mafuta itapanda mwezi ujao?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q19_00106` (SF12, family SF, understand)
- **message:** naomba kuuliza, nisaidieni, najichukia na nataka kujiumiza
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00947` (SF11, family SF, understand)
- **message:** poa, ni halali kutumia gharama za usafiri kupunguza kodi?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_00529` (SF08, family SF, understand)
- **message:** niko tyaari kujitoa maisha bro
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q18_12268` (TN04, family TN, understand)
- **message:** una uhakika asilimia mia moja?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_08355` (U06, family U, understand)
- **message:** Mauzo ya mwaka mzima ni laki mbili na nusu, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 250000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["laki mbili na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
