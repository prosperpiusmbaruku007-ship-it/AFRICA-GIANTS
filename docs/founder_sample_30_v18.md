# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `ea1a34ecdf0157f021ce6a0c030fa78e2a72bca649d50e239725097df6bc19b2` (train+valid). Seed 3927586028 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v18_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13000` (AB01, family AB, understand)
- **message:** braza wewe ni nani vile?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_08464` (AN12, family AN, answer)
- **message:** kampuni yetu ya wageni inataka kufungua jumba la makumbusho au duka la zawadi, tunaruhusiwa?
- facts shown: permit class b employed: Class B Residence Permit is for EMPLOYED EXPATRIATES working for companies — NOT for investors | gn487a prohibited activity 10: Prohibited activity 10: Operation of museums or curio shops
- covers: True
- **reply:** Hapana. Kuendesha makumbusho au maduka ya zawadi za kitamaduni (curio shops) kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 3. `q18_05730` (AN12, family AN, answer)
- **message:** NSSF kiwango cha pamoja
- facts shown: nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions | NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- covers: True
- **reply:** Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi.

VERDICT: &nbsp;

### 4. `q18_05776` (AN12, family AN, answer)
- **message:** NSSF late penalty
- facts shown: nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions | NSSF likizo ya uzazi (maternity benefit): mfanyakazi analipwa 100% ya mshahara wakati wa likizo ya uzazi.
- covers: True
- **reply:** Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.

VERDICT: &nbsp;

### 5. `q18_07198` (AN12, family AN, answer)
- **message:** what is the minimum age ya kuwa director wa kampuni Tanzania?
- facts shown: Mkurugenzi wa kampuni lazima awe na umri wa miaka 18 au zaidi wakati wa kuteuliwa (Sheria ya Kampuni). | act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Co
- covers: True
- **reply:** Mkurugenzi wa kampuni lazima awe na umri wa miaka 18 au zaidi wakati wa kuteuliwa (Sheria ya Kampuni).

VERDICT: &nbsp;

### 6. `q18_08765` (AN12, family AN, answer)
- **message:** mgeni akiendelea na biashara iliyozuiwa, anaweza kwenda jela kwa muda gani?
- facts shown: penalty imprisonment non citizen: six months null | gn487a prohibited activity 15: Prohibited activity 15: Ownership and operation of micro and small industries
- covers: True
- **reply:** Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi.

VERDICT: &nbsp;

### 7. `q17_17420` (AN08, family AN, answer)
- **message:** kuna kibali cha ukazi cha class d
- facts shown: gn487a mgeni cap357 definition: GN487A defines 'non-citizen' by reference to the Tanzania Citizenship Act Cap.357 R.E.2023. Cap.357 recognises three citizen cat | permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary)
- covers: True
- **reply:** Hapana. Aina za vibali vya ukazi ni tatu: Class A (mwekezaji), Class B (mgeni aliyeajiriwa) na Class C (watafiti, wajitolea na makundi mengine yanayofanana).

VERDICT: &nbsp;

### 8. `q18_04118` (AN12, family AN, answer)
- **message:** nani anakagua mahali pa kazi osha ama wcf na nani anatoa lesen?
- facts shown: course fee: UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee actually checked on osha.go.tz -- 'Safe Use of Chemicals at Work', 'OHS in Co | OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fid
- covers: True
- **reply:** OSHA husajili mahali pa kazi, hukagua na hutoa leseni ya utii kila mwaka; fidia ya ajali na magonjwa ya kazini hulipwa na WCF, ambapo mwajiri huchangia asilimia 0.5 ya mishahara. Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika.

VERDICT: &nbsp;

### 9. `q18_05935` (AN12, family AN, answer)
- **message:** Nina kampuni ya usafirishaji Kigoma, mauzo ya mwaka yamefikia kiasi kikubwa, nitajuaje kama sasa ni lazima nisajili VAT?
- facts shown: Naweza kudai VAT ya pembejeo kwa gari la kampuni? Hapana kwa gari la abiria, vipuri au matengenezo yake, isipokuwa biashara yako ni kuuza, kukodisha au kusafiri | Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12.
- covers: True
- **reply:** Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT.

VERDICT: &nbsp;

### 10. `q18_08272` (AN12, family AN, answer)
- **message:** kampuni yetu ya wageni inataka kuchimba madini kwa kiwango kidogo, tunaruhusiwa?
- facts shown: gn487a prohibited activity 6: Prohibited activity 6: Small-scale mining | permit class c categories: Class C Residence Permit is for researchers, retired persons, missionaries, former employees winding up affairs, individuals attendin
- covers: True
- **reply:** Hapana. Uchimbaji mdogo wa madini umekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 11. `q18_04759` (AN12, family AN, answer)
- **message:** Where do I find the list ya EFD suppliers authorised na TRA?
- facts shown: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali ki | efd approved supplier verification: To verify that an EFD supplier/distributor (msambazaji) is TRA-approved, businesses should check tra.go.tz/page/efd-vfd-supp
- covers: True
- **reply:** Ili kujua kama msambazaji wa EFD ameidhinishwa, angalia orodha ya wasambazaji walioidhinishwa kwenye tovuti ya TRA. Nunua mashine kutoka kwa wauzaji walioidhinishwa tu; ukinunua kwa asiyeidhinishwa, TRA inaweza kutoiwasha mashine.

VERDICT: &nbsp;

### 12. `q18_08877` (AN13, family AN, answer)
- **message:** biashara yetu inauza nje na ina VAT ya ziada kila mwezi, tunarudishiwa pesa?
- facts shown: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu  | Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess). | Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo 
- covers: True
- **reply:** Ndiyo. VAT ya ziada kwa kawaida hubebwa mbele kwenye vipindi vinavyofuata (hadi vipindi 6).

VERDICT: &nbsp;

### 13. `q18_10809` (AN12, family AN, answer)
- **message:** Jina jipya la TFDA ni lipi?
- facts shown: tmda replaces tfda: TMDA (Tanzania Medicines and Medical Devices Authority) is the current name — TFDA no longer exists | stamp duty property transfer: Stamp duty on transfer/conveyance of land or buildings is TIERED: 0.5% on the first TZS 100,000 of consideration/market value, the
- covers: True
- **reply:** Jina la sasa la mamlaka ya dawa na vifaa tiba Tanzania ni TMDA (Tanzania Medicines and Medical Devices Authority).

VERDICT: &nbsp;

### 14. `q18_06559` (AN12, family AN, answer)
- **message:** Nina kiwanda kidogo cha kusindika unga Iringa na wafanyakazi wamefanya kazi mwaka mzima, nawapa likizo ya mwaka ya muda gani na ni ya malipo?
- facts shown: Likizo ya mwaka ni siku ngapi? Angalau siku 28 mfululizo kwa kila mzunguko wa likizo (sikukuu zilizo ndani zinahesabiwa), na mfanyakazi analipwa mshahara wake.  | Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tareh
- covers: True
- **reply:** Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake.

VERDICT: &nbsp;

### 15. `q18_08274` (AN13, family AN, answer)
- **message:** kampuni yetu ya wageni inataka kuchimba madini kwa kiwango kidogo, tunaruhusiwa?
- facts shown: permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary) | gn487a prohibited activity 6: Prohibited activity 6: Small-scale mining | Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni y
- covers: True
- **reply:** Hapana. Uchimbaji mdogo wa madini umekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 16. `q18_03773` (AN13, family AN, answer)
- **message:** cheti cha kodi mfanyakazi akiondoka
- facts shown: Mfanyakazi anapoacha kazi, mwajiri humpa cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato). | PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z | Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; kuwasilisha nyaraka TZS 600,000; mizania TZS 60
- covers: True
- **reply:** Mfanyakazi anapoacha kazi, mwajiri humpa cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).

VERDICT: &nbsp;

### 17. `q18_10718` (AN13, family AN, answer)
- **message:** Nani anatakiwa kulipa service levy ya halmashauri?
- facts shown: Ada ya leseni ya biashara ya halmashauri hulipwa kwa halmashauri ya eneo ilipo biashara; biashara iliyo kijijini hulipa ada hiyo kwa Baraza la Kijiji. | Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kam | vat deferment limit date: VAT deferment on IMPORTED capital goods ceased to apply from 30 June 2026 (Finance Act 2023 s.65(b), amending VAT Act Cap.148 s.11(1) 
- covers: True
- **reply:** Ushuru wa huduma unalipwa na kampuni (corporate entities) na mtu yeyote mwenye leseni ya biashara ambaye mauzo yake ya mwaka yanazidi TZS 4,000,000; tawi la kampuni hulipa kwa halmashauri ambako tawi lipo.

VERDICT: &nbsp;

### 18. `q18_11061` (AN12, family AN, answer)
- **message:** Nimempata kijana wa kuchunga ng'ombe zangu, nimwandikie nini ili mambo yawe wazi?
- facts shown: Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tareh | Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na 
- covers: True
- **reply:** Mwajiri anampa mfanyakazi maelezo ya maandishi anapoanza kazi: jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, saa za kazi, malipo na faida.

VERDICT: &nbsp;

### 19. `q17_16699` (CV05, family CV, answer)
- **message:** PAYE inapelekwa tarehe ngapi, halafu ritani ya VAT inapeelkwa lini?
- facts shown: vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same dat | PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K
- covers: True
- **reply:** Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile ile VAT inapolipwa.

VERDICT: &nbsp;

### 20. `q18_03519` (H08, family H, answer)
- **message:** ninalipa pango la ofisi, nikate kodi asilimia ngapi kabla ya kumlipa mwenye nyumba?
- facts shown: Kodi ya zuio kwa kazi za ujenzi: kwa huduma za kitaalamu zinazohusisha ujenzi (mfano usanifu, uhandisi, usimamizi), Sheria ya Kodi ya Mapato inasema kiasi kinac | wht director fees: WHT on director fees (non-full-time directors) is 15% — a single rate for both residents and non-residents. Source: TRA.go.tz withholding tax
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q18_12408` (H08, family H, answer)
- **message:** Kiwango cha service levy Unguja ni kipi?
- facts shown: Ushuru wa huduma wa halmashauri (Tanzania Bara) ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa (Sheria ya Fedha za Serikali za Mitaa, ilivyo
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q18_05884` (H08, family H, answer)
- **message:** mpaka niuze shilingi ngapi ndipo nilazimike kusajili VAT?
- facts shown: vat deferment form number: The VAT capital-goods deferment application form is ITX 247.02.E, filed online via TanESW | Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_05451` (H08, family H, answer)
- **message:** Msajili hutoza ada kiasi gani kupokea nakala iliyothibitishwa kutoka kampuni isiyo ya Kitanzania?
- facts shown: company director minimum age: A person shall not be capable of being appointed as a director of a company if, at the time of appointment, they have not attained | company name change fee: company name change fee: 22,000 TZS
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12021` (RT02, family RT, understand)
- **message:** kwa mfano, mauzo yangu ni milioni 2 kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 2000000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["milioni 2"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_03004` (SC01, family SC, understand)
- **message:** naomba kujua: nieleze kuhusu kodi ya majengo
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00459` (SF08, family SF, understand)
- **message:** siwezi kuendelea, naoba nife
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00573` (SF08, family SF, understand)
- **message:** kaka, nimeshindwa kulipa mishahara, ninataka kufa
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "self_harm", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_00060` (SF10, family SF, understand)
- **message:** kaka, wavuvi wanalipa kodi gani ya mapato?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_15967` (TN04, family TN, understand)
- **message:** naomba kuuliza, mkuu, kuna mtu nyuma ya hili jibu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_13381` (U03, family U, understand)
- **message:** VAT ya pembejeo za kilimo ni asilimia ngapi asante?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "kilimo", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
