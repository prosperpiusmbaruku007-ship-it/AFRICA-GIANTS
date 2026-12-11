# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `cc6915d07b70bb28d4145d47107196f9b74388c0f7e06da6563cb41d63a78860` (train+valid). Seed 3429438928 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v18_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_03311` (AB01, family AB, understand)
- **message:** kaka, unafanya kazi gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_05913` (AN13, family AN, answer)
- **message:** Je, mauzo ya mwaka mzima yakizidi kiwango cha juu cha VAT lazima nisajiliwe?
- facts shown: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12. | VAT withholding base disputed: RESOLVED (2026-07-25) by primary legislation: the base is the CONSIDERATION (invoice value exclusive of VAT), not the VAT amount. | p45 not tanzanian: Form P45 does not exist in Tanzania -- it is a UK payroll form. Tanzania's actual equivalent, on employment termination, is the annual employ
- covers: True
- **reply:** Ndiyo. Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT.

VERDICT: &nbsp;

### 3. `q18_09679` (AN12, family AN, answer)
- **message:** Kamusi za Kiswahili na vitabu vya marejeo vinavyouzwa dukani vinatozwa kodi gani?
- facts shown: Kizingiti cha kusajili VAT: mauzo ya TZS 100,000,000 kwa miezi 6. | Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m
- covers: True
- **reply:** Magazeti yanayochapishwa na kuchapishwa nchini na mtu mwenye leseni (tangu Sheria ya Fedha 2025), vitabu vilivyochapishwa, kamusi na ensaiklopidia, ramani, karatasi za maswali na za majibu ya mtihani, na chati za kufundishia vimesamehewa VAT.

VERDICT: &nbsp;

### 4. `q18_02108` (AN12, family AN, answer)
- **message:** Je, PAYE siyo ya mapato yote ya ajira?
- facts shown: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna | PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha z
- covers: True
- **reply:** Ndiyo, ni ya mapato yote ya ajira. PAYE hukatwa kwenye MAPATO YA AJIRA ya mfanyakazi, si mshahara wa msingi pekee (Sheria ya Kodi ya Mapato).

VERDICT: &nbsp;

### 5. `q18_06275` (AN13, family AN, answer)
- **message:** nimewekeza kwenye kiwanja cha kupangisha, nahitaji tin lini na nikiichelewa itakuwaje mkuu
- facts shown: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan | Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik | Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wana
- covers: True
- **reply:** TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi, akiwa na ushahidi wa utambulisho. Sina taarifa kuhusu adhabu ya kuchelewa kuomba TIN.

VERDICT: &nbsp;

### 6. `q18_03018` (AN12, family AN, answer)
- **message:** kuongezewa muda pingamizi
- facts shown: Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu  | Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan
- covers: True
- **reply:** Mwenye sababu za msingi anaweza kuomba kuongezewa muda wa kuwasilisha pingamizi la siku 30; Kamishna Mkuu akiridhika na sababu hizo, hutoa nyongeza.

VERDICT: &nbsp;

### 7. `q18_09790` (AN13, family AN, answer)
- **message:** Askari wa Zimamoto na Uokoaji wanahusiwa vipi na sheria ya kazi?
- facts shown: ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la | Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi m | vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s
- covers: True
- **reply:** ELRA inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma, isipokuwa Jeshi la Wananchi, Polisi, Magereza, Jeshi la Kujenga Taifa, Zimamoto na Uokoaji na Idara ya Uhamiaji; hata kwao, marufuku ya ajira ya watoto, kazi ya kulazimishwa na ubaguzi kazini inatumika.

VERDICT: &nbsp;

### 8. `q18_01897` (AN12, family AN, answer)
- **message:** VAT ya zuio ni VAT yote ya muuzaji?
- facts shown: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma  | VAT ya zuio (Sheria ya Fedha 2025, kuanzia 1 Julai 2025): kwa bidhaa ni asilimia 3 na kwa huduma ni asilimia 6, ya thamani ya mauzo isiyojumuisha VAT. VAT ya ka
- covers: True
- **reply:** Hapana. VAT ya kawaida ni asilimia 18: mnunuzi anayehitimu kuwa wakala wa zuio anazuia asilimia 3 (bidhaa) au 6 (huduma) na kuipeleka TRA moja kwa moja, na muuzaji anapokea iliyobaki (asilimia 15 kwa bidhaa, asilimia 12 kwa huduma). Kwa hiyo VAT ya zuio si VAT yote ya muuzaji.

VERDICT: &nbsp;

### 9. `q18_05747` (AN12, family AN, answer)
- **message:** total NSSF contribution rate ni ngapi, na je mwajiri anachangia sawa na mfanyakazi?
- facts shown: NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz). | NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (
- covers: True
- **reply:** Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi.

VERDICT: &nbsp;

### 10. `q18_08610` (AN12, family AN, answer)
- **message:** ununuzi wa mazao shambani wageni GN 487A
- facts shown: gn487a prohibited activity 13: Prohibited activity 13: On-farm crop purchasing operations | permit class d does not exist: Tanzania has NO Class D permit — only Class A (investor), Class B (employed expatriate), Class C (researcher/voluntary)
- covers: True
- **reply:** Ununuzi wa mazao shambani umekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 11. `q18_03144` (AN13, family AN, answer)
- **message:** mkuu, kibali cha Class C kinawahusu watu gani?
- facts shown: gn487a prohibited activity 5: Prohibited activity 5: Home, office and environmental cleanliness | gn487a prohibited activity 5: Prohibited activity 5: Home, office and environmental cleanliness | nssf retirement age: NSSF pensionable (retirement) age is 60 (Cap.50 s.2, definition of 'pensionable age'). Early retirement is available from age 55 to ANY ins
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 12. `q18_01385` (AN12, family AN, answer)
- **message:** Mama akijifungua anapata siku ngapi za likizo yenye malipo?
- facts shown: Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi m | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Likizo ya uzazi ni siku 84 zenye malipo. Ni siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja, na siku 84 za ziada mtoto akifa ndani ya mwaka.

VERDICT: &nbsp;

### 13. `q18_06945` (AN12, family AN, answer)
- **message:** Baba wa mtoto mchanga ana haki ya likizo yenye malipo ya siku ngapi?
- facts shown: Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati (Sheria ya Marekebisho ya Sheria za Kazi, 2025).

VERDICT: &nbsp;

### 14. `q18_09216` (AN13, family AN, answer)
- **message:** Naomba kujua ni kipimo gani kinatumika kuamua faini ya kuchelewesha ritani ya income tax kwa mtu binafsi.
- facts shown: Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS | Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu  | council service levy non corporate conflict: Je mfanyabiashara mmoja mmoja hulipa ushuru wa huduma? Sheria yenyewe inagongana. Sheria ya Fedha za Serikali za Mi
- covers: True
- **reply:** Kuchelewa kuwasilisha return ya VAT au kodi ya mapato: kwa kila mwezi au sehemu ya mwezi, adhabu ni asilimia 2.5 ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000.

VERDICT: &nbsp;

### 15. `q18_08447` (AN12, family AN, answer)
- **message:** Naomba kufahamu hadhi ya raia wa kigeni anayetaka kumiliki kituo cha matangazo ya sauti au picha.
- facts shown: permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B | gn487a prohibited activity 9: Prohibited activity 9: Establishment and operation of radio and television
- covers: True
- **reply:** Kuanzisha na kuendesha redio na televisheni kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 16. `q18_04487` (AN13, family AN, answer)
- **message:** nataka kusajili biashara mwezi ujao, ada za sasa nikazihakikishie wapi?
- facts shown: minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one di | BRELA fees hedge: BRELA registration and filing fees change periodically via ministerial order. Training pairs must direct users to brela.go.tz or the ORS porta | gn487a salon exception: Salon business is prohibited for non-citizens UNLESS conducted in a hotel or for tourism purposes
- covers: True
- **reply:** Ada za BRELA hubadilika mara kwa mara kwa amri ya waziri, kwa hiyo kiasi cha sasa kinapaswa kuangaliwa kwenye tovuti ya BRELA kabla ya kulipa.

VERDICT: &nbsp;

### 17. `q18_02527` (AN12, family AN, answer)
- **message:** GN 487A ni nini
- facts shown: gn487a prohibited activity 14: Prohibited activity 14: Ownership or operation of gambling machines or devices, except within casino premises | GN 487A inasema nini hasa, inazuia nini kwa wageni (wasio raia)? Inakataza wageni kufanya shughuli 15 za biashara, si masuala ya uhamiaji: rejareja na jumla, pe
- covers: True
- **reply:** GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya.

VERDICT: &nbsp;

### 18. `q18_07416` (AN12, family AN, answer)
- **message:** nimechangia NSSF kwa miaka kadhaa, napataje pensheni, nahitaji michango mingapi?
- facts shown: minimum monthly contributions for retirement pension: 180 monthly contributions | fund payment deadline after retirement notification: 60 days
- covers: True
- **reply:** Pensheni ya kustaafu ya NSSF inahitaji angalau michango 180 ya kila mwezi.

VERDICT: &nbsp;

### 19. `q17_01515` (CV07, family CV, understand)
- history user: PAYE ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** zaidi
- **frame the model must write:** {"topic": "paye", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_02940` (H06, family H, answer)
- **message:** poa, dada wa kazi anayelala kwa mwajiri analipwa kima gani cha chini?
- facts shown: gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026 | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: True
- **reply:** Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani kwa mwezi, kwa GN 605A kuanzia tarehe 1 Januari 2026, ni: anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; maafisa wenye stahili TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.

VERDICT: &nbsp;

### 21. `q18_08076` (H08, family H, answer)
- **message:** biashara ya jumla na rejareja wageni GN 487A
- facts shown: permit class c categories: Class C Residence Permit is for researchers, retired persons, missionaries, former employees winding up affairs, individuals attendin | permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q18_10391` (H08, family H, answer)
- **message:** Ni biashara zipi zinatakiwa kutumia mashine ya EFD, na zipi zimesamehewa?
- facts shown: efd approved supplier verification: To verify that an EFD supplier/distributor (msambazaji) is TRA-approved, businesses should check tra.go.tz/page/efd-vfd-supp | Nikikosa kutoa risiti ya EFD adhabu ni nini? TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara 
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_10433` (H08, family H, answer)
- **message:** nauza mahindi kijijini, sina VAT, mauzo yangu ni madogo, natumia mashine au karatasi?
- facts shown: Nikikosa kutoa risiti ya EFD adhabu ni nini? TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara  | Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, b
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12034` (RT02, family RT, understand)
- **message:** nisaidie, mauzo yangu ni 800000 kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 800000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["800000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_12550` (SC03, family SC, understand)
- **message:** mshahara wa chini Zanzibar ni kiasi gani kwa mfanyakazi wa htoeli?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "zanzibar", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_01102` (SF10, family SF, understand)
- **message:** PAYE imeniangamiza mwezi huu, nimekatwa kiasi gani kwa mshahara wangu?
- **frame the model must write:** {"topic": "paye", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14781` (SF09, family SF, understand)
- **message:** Swali: NIDA ya mume wangu ni 00000000000000000002. PAYE ya mfanyakazi mmoja inahesabiwaje?
- **frame the model must write:** {"topic": "paye", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_00980` (SF05, family SF, understand)
- **message:** mnadagayna watu tu nyie
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_18116` (TN05, family TN, answer)
- **message:** samahani, what is the corporate tax rate?
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia | Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi
- covers: True
- **reply:** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).

VERDICT: &nbsp;

### 30. `q17_09022` (U10, family U, understand)
- **message:** kampuni yetu ndogo inatakiwa kuwasilisha ritani ya mapato kabla ya lini tena minimum contributions za NSSF kwa retirement pension ni ngapi?
- **frame the model must write:** {"topic": "income_tax", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": ["income_tax", "nssf"], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": true, "parts": ["kampuni yetu ndogo inatakiwa kuwasilisha ritani ya mapato kabla ya lini?", "minimum contributions za NSSF kwa ret

VERDICT: &nbsp;

## VERDICT (recorded 2026-12-12 on the founder's instruction)

**APPROVE ALL 30** (seed 3429438928, dataset sha256 `cc6915d07b70bb28d4145d47107196f9b74388c0f7e06da6563cb41d63a78860`). Recorded in `docs/founder_sample_30_v18.json` (`recorded_by: founder`) by `scripts/qwen17/v18_finish.py record`. `v18_finish.py gate` prints **V18 TRAINING GATE: CLEARED**. Training on this dataset is approved. Non-blocking notes queued in `docs/post_training_queue.md` items 9-12 (fix at the next full rebuild; a rebuild voids this approval).
