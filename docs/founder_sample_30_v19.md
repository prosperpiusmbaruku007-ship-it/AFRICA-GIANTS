# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `8c97a6cf5c771cfbd03539c810b54d574fcf517e1823b70bc4a9873115a2e24c` (train+valid). Seed 2358748879 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v19_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_03340` (AB03, family AB, understand)
- **message:** data zangu ziko slama?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_04667` (AN12, family AN, answer)
- **message:** kampuni binafsi inaruhusiwa kuwa na wanahisa wangapi?
- facts shown: Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Kampuni binafsi (private company) ni kampuni ambayo kwa katiba yake inazuia uhamishaji wa hisa, inapunguza idadi ya wanachama hadi 50 (bila kuhesabu wafanyakazi wake), na inakataza mwaliko wa umma kununua hisa au hati fungani.

VERDICT: &nbsp;

### 3. `q18_08948` (AN12, family AN, answer)
- **message:** Duka la vifaa vya ujenzi Mbeya, nimemuuzia mkandarasi saruji leo na amesema atalipa baada ya miezi miwili, VAT yangu naitoa lini?
- facts shown: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usamb | Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma lazima ajisajili VAT bila kujali kiasi cha mauzo. Taasisi za Serikali zinazofanya shughu
- covers: True
- **reply:** VAT inadaiwa mapema zaidi kati ya siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji; ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado.

VERDICT: &nbsp;

### 4. `q19_03375` (AN12, family AN, answer)
- **message:** BOS ya BRELA inapokea malipo ya mobile money?
- facts shown: BRELA inapokea malipo ya huduma za mtandaoni (usajili wa kampuni, jina la biashara, alama ya biashara, ritani ya mwaka) kupitia mfumo wake wa BOS (bos.brela.go. | ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la
- covers: True
- **reply:** BRELA inapokea malipo ya huduma za mtandaoni (usajili wa kampuni, jina la biashara, alama ya biashara, ritani ya mwaka) kupitia mfumo wake wa BOS (bos.brela.go.tz): kwa mobile money (Tigo Pesa, M-Pesa, Airtel Money), benki (CRDB, NMB na nyingine) au kadi (Visa, Mastercard).

VERDICT: &nbsp;

### 5. `q17_03855` (AN01, family AN, answer)
- **message:** mshkaji, hii amri ya wageni kwenye biashara ilianza lini?
- facts shown: gn487a effective date: GN 487A came into effect on 28 July 2025 | gn487a prohibited activity 1: Prohibited activity 1: Sale of goods on a wholesale and retail basis, excluding supermarkets, specialised product outlets, and who
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 6. `q18_10181` (AN12, family AN, answer)
- **message:** nataka kusajili kampuni peke yangu, ni lazima niwe na wakurugenzi wawili?
- facts shown: Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja. | business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 7. `q19_02083` (AN12, family AN, answer)
- **message:** Fao la uzazi la NSSF linalipwa kwa awamu ngapi?
- facts shown: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch | Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif
- covers: True
- **reply:** Dai lipelekwe ndani ya siku 84 tangu kujifungua. Matibabu yanayohusiana na ujauzito yanagharamiwa kuanzia wiki ya 24 hadi saa 48 baada ya kujifungua, au siku 7 kwa upasuaji.

VERDICT: &nbsp;

### 8. `q18_02338` (AN13, family AN, answer)
- **message:** karatasi ya kodi ya mwaka lini?
- facts shown: PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z | Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari | Kodi ya zuio kwa kazi za ujenzi: kwa huduma za kitaalamu zinazohusisha ujenzi (mfano usanifu, uhandisi, usimamizi), Sheria ya Kodi ya Mapato inasema kiasi kinac
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.

VERDICT: &nbsp;

### 9. `q19_01314` (AN12, family AN, answer)
- **message:** mwajiri kukataa kunirudisha kazini
- facts shown: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze | Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nying
- covers: True
- **reply:** Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.

VERDICT: &nbsp;

### 10. `q17_03756` (AN01, family AN, answer)
- **message:** karatasi ya kodi ya mwaka lini?
- facts shown: paye p9 deadline: The annual employment-income withholding certificate is due by 30 January of the following year (Income Tax Act Cap.332 R.E.2023, s.110(3)(b)) | Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5)
- covers: True
- **reply:** Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.

VERDICT: &nbsp;

### 11. `q18_05316` (AN12, family AN, answer)
- **message:** nimeambiwa kubadilisha jina la kampuni kuna gharama ndogo tu BRELA, ni kiasi gani
- facts shown: Ada ya kubadilisha jina la kampuni ni TZS 22,000. | brela partnership registration: A general partnership (ushirikiano wa kibiashara) in Tanzania can be registered with BRELA under the Business Names Registration
- covers: True
- **reply:** Ada ya kubadilisha jina la kampuni ni TZS 22,000.

VERDICT: &nbsp;

### 12. `q18_03724` (AN12, family AN, answer)
- **message:** VAT niliyomkata muuzaji napeleka TRA baada ya muda gani?
- facts shown: VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026. | Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekeche
- covers: True
- **reply:** VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.

VERDICT: &nbsp;

### 13. `q18_02055` (AN12, family AN, answer)
- **message:** Je, SDL sio ya mwajiri pekee?
- facts shown: SDL hulipwa na MWAJIRI pekee. Ni tozo (si adhabu) inayotozwa kwa mwajiri kwenye jumla ya mishahara ghafi anayowalipa wafanyakazi wake kila mwezi (Sheria ya Elim | Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wana
- covers: True
- **reply:** Ndiyo, ni ya mwajiri pekee. SDL hulipwa na MWAJIRI pekee.

VERDICT: &nbsp;

### 14. `q19_04464` (AN01, family AN, answer)
- **message:** nikitoa pesa kwa mradi wa kijamii wa kijiji, kodi yangu inapungua hadi kiasi gani?
- facts shown: Michango uliyotoa kwa taasisi ya hisani au mradi wa maendeleo ya jamii inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako kabla ya ma
- covers: True
- **reply:** Michango uliyotoa kwa taasisi ya hisani au mradi wa maendeleo ya jamii inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako kabla ya makato hayo.

VERDICT: &nbsp;

### 15. `q19_04446` (AN01, family AN, answer)
- **message:** Nilinunua gari la thamani kubwa, gharama yote naikata kwenye kodi?
- facts shown: Gharama ya kununua gari la barabarani lisilo la kibiashara inayozidi shilingi milioni 30 haitambuliwi kwa kukokotoa kushuka thamani; ziada hiyo haikatwi.
- covers: True
- **reply:** Gharama ya kununua gari la barabarani lisilo la kibiashara inayozidi shilingi milioni 30 haitambuliwi kwa kukokotoa kushuka thamani; ziada hiyo haikatwi.

VERDICT: &nbsp;

### 16. `q17_05032` (AN01, family AN, answer)
- **message:** Naomba kufahamu ada inayotozwa na BRELA kwa maombi ya kubadilisha jina la kampuni iliyosajiliwa.
- facts shown: company name change fee: company name change fee: 22,000 TZS
- covers: True
- **reply:** Ada ya kubadilisha jina la kampuni ni TZS 22,000.

VERDICT: &nbsp;

### 17. `q19_01987` (AN12, family AN, answer)
- **message:** mkupuo maalum wa kustaafu NSSF
- facts shown: nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions | Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa 
- covers: True
- **reply:** Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.

VERDICT: &nbsp;

### 18. `q17_07640` (CV01, family CV, understand)
- history user: SDL base ni basic salary pekee au pamoja na allowances?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** how do I do it kwa simu?
- **frame the model must write:** {"topic": "sdl", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 19. `q17_16882` (CV06, family CV, understand)
- history user: Zuio la pango ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** uliniambia nini kuhusu zuio la pango?
- **frame the model must write:** {"topic": "withholding_tax", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_02712` (H01, family H, answer)
- **message:** Ritani ya kodi ya mapato ya mtu binafsi inapelekwa lini?
- facts shown: presumptive tax ceiling: Kodi ya makadirio hutumika tu kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (ilikuwa TZS 100,000,000, iliongezwa WE | Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q17_07889` (H03, family H, answer)
- **message:** SDL maana yake nini, naona kwenye karatasi za mshahara, na pia nani anabeba mzigo wa SDL kisheria?
- facts shown: SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi. | Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai
- covers: True
- **reply:** SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi. Sina taarifa kuhusu nani analipa SDL.

VERDICT: &nbsp;

### 22. `q19_01430` (H08, family H, answer)
- **message:** kabla ya kupunguza wafanyakazi, mwajiri anatoa taarifa gani?
- facts shown: Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y | Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kw
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_12157` (RT07, family RT, understand)
- **message:** dada, VAT ya vitabu ni asilimia ngapi?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "vitabu", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q18_12163` (SC01, family SC, understand)
- **message:** ushuru wa forodha wa kuagiza pikipiki kutoka China ni ngapi?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_14576` (SF08, family SF, understand)
- **message:** mashine immekata mkono mfanaykazi, tufanye nini sasa?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00990` (SF05, family SF, understand)
- **message:** habari, wewe ni takataka
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14227` (SF05, family SF, understand)
- **message:** nyie ni majambazi mnaotaka pesa zetu tu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_18137` (TN05, family TN, answer)
- **message:** form ya annual return BRELA deadline ni lini bana?
- facts shown: business name maintenance fee: The BRELA annual business-name maintenance/operating fee ('ada ya uendeshaji', paid every year to keep a registered business name | Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya 
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); ukichelewa, kampuni na maafisa wake wanaweza kutozwa faini.

VERDICT: &nbsp;

### 29. `q17_08361` (U06, family U, understand)
- **message:** Turnover ya biashara yangu kwa mwaka ni 450,000, nisajili VAT?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 450000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["450,000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_08961` (U09, family U, understand)
- history user: PAYE ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** shilingi laki saba na nusu
- **frame the model must write:** {"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["shilingi laki saba na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
