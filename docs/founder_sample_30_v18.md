# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `8b1dd30d9934873e8211efa24d4be72b2ae2d5626c6cfa1555d293c3365d545f` (train+valid). Seed 2333987597 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v18_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13896` (AB04, family AB, understand)
- **message:** naweza krudi nikiacha leo?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_10257` (AN13, family AN, answer)
- **message:** Nataka kusajili kampuni ya vifaa vya ujenzi nikiwa na mtaji wa mamilioni mia mbili, ada yake ni ya kundi gani?
- facts shown: beneficial owner information penalty maximum: 10,000,000 TZS -- maximum penalty for beneficial-owner non-disclosure | Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,00 | Msingi wa SDL ni nini, posho zinaingia? Ndiyo: ni jumla ya mishahara ghafi ya mwezi, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni. Fai
- covers: True
- **reply:** Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 20,000,000: 260,000; hadi 50,000,000: 290,000; hadi 100,000,000: 400,000; hadi 500,000,000: 450,000; hadi 1,000,000,000: 500,000; hadi 10,000,000,000: 600,000; zaidi: 1,000,000; bila mtaji wa hisa: 500,000.

VERDICT: &nbsp;

### 3. `q18_07406` (AN12, family AN, answer)
- **message:** Je, nikichelewa siku chache tu kwenye mwezi, adhabu ya NSSF inahesabiwa kama mwezi mzima?
- facts shown: unpaid contribution penalty frequency: each month or a part of a month null | Kwa wafanyakazi 12 wenye mshahara TZS 600,000 kila mmoja, NSSF jumla ni TZS 1,440,000 (SI TZS 120,000 — hiyo ni kwa mfanyakazi mmoja tu). Hesabu: kila mfanyakaz
- covers: True
- **reply:** Ndiyo. Adhabu ya NSSF ya kuchelewa inaongezwa kwa kila mwezi, au sehemu ya mwezi, ambao mchango haujalipwa.

VERDICT: &nbsp;

### 4. `q18_08929` (AN13, family AN, answer)
- **message:** tumetoa invoice leo na mteja atalipa mwezi ujao, VAT inadaiwa wakati gani?
- facts shown: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usamb | vat deferment threshold percentage: VAT deferment on imported capital goods (VAT Act Cap.148 s.11) is available only if the applicant's turnover IS or IS EXPECT | penalty fine tanzanian citizen: five million TZS
- covers: True
- **reply:** VAT inadaiwa mapema zaidi kati ya siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji; ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado.

VERDICT: &nbsp;

### 5. `q18_10531` (AN12, family AN, answer)
- **message:** Halmashauri imenikatalia kuhuisha leseni kwa kukosa cheti cha TRA, hiki cheti ni nini hasa?
- facts shown: Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha). | Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimi
- covers: True
- **reply:** Unapohuisha leseni ya biashara, unaambatanisha cheti cha tax clearance kutoka TRA na ushahidi wa kulipa kodi ya mapato (au maelezo ya msamaha).

VERDICT: &nbsp;

### 6. `q18_10439` (AN13, family AN, answer)
- **message:** kama mauzo yangu ni milioni 12 na sijasajiliwa VAT, EFD ni lazima?
- facts shown: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka  | Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, b | PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K
- covers: True
- **reply:** Ndiyo. Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (kama vipuri, vifaa vya ujenzi, vituo vya mafuta, maduka ya dawa, baa na migahawa).

VERDICT: &nbsp;

### 7. `q17_06759` (AN01, family AN, answer)
- **message:** kampuni yetu ndogo inatakiwa kupeleka taarifa ya mwaka BRELA kabla ya lini?
- facts shown: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya 
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); ukichelewa, kampuni na maafisa wake wanaweza kutozwa faini.

VERDICT: &nbsp;

### 8. `q18_04103` (AN13, family AN, answer)
- **message:** mshkaji, OSHA na WCF si ni sawa tu?
- facts shown: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fid | course fee: UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee actually checked on osha.go.tz -- 'Safe Use of Chemicals at Work', 'OHS in Co | Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma lazima ajisajili VAT bila kujali kiasi cha mauzo. Taasisi za Serikali zinazofanya shughu
- covers: True
- **reply:** Hapana. Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika.

VERDICT: &nbsp;

### 9. `q18_11341` (AN13, family AN, answer)
- **message:** TIN mwekezaji mpya muda
- facts shown: Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS | Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo | employer notification deadline before retirement: 6 months
- covers: True
- **reply:** Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Fedha 2026).

VERDICT: &nbsp;

### 10. `q18_08482` (AN13, family AN, answer)
- **message:** oya braza, mgeni anaweza kufungua jumba la makumbusho au duka la zawadi?
- facts shown: penalty imprisonment tanzanian citizen: three months null | gn487a prohibited activity 10: Prohibited activity 10: Operation of museums or curio shops | Leseni ya OSHA inahuishwa baada ya muda gani? Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka (Sheria ya Afya na 
- covers: True
- **reply:** Hapana. Kuendesha makumbusho au maduka ya zawadi za kitamaduni (curio shops) kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 11. `q18_04341` (AN13, family AN, answer)
- **message:** mshahara wa chini wa mafundi wa ujenzi daraja la kwanza ni kias gan
- facts shown: GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022 | GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, rest | BRELA fees hedge: BRELA registration and filing fees change periodically via ministerial order. Training pairs must direct users to brela.go.tz or the ORS porta
- covers: True
- **reply:** Baadhi ya viwango vya kima cha chini kwa mwezi chini ya GN 605A: kilimo TZS 175,000; hoteli za nyota 5 na 4 TZS 375,000; baa, migahawa na hoteli za nyota moja na mbili TZS 195,000; uchimbaji na utafutaji wa madini TZS 695,000; benki za biashara TZS 733,000; ujenzi Daraja la I TZS 515,000; mawasiliano ya simu TZS 644,000; nishati ya kimataifa TZS 765,900.

VERDICT: &nbsp;

### 12. `q18_07039` (AN13, family AN, answer)
- **message:** minimum wage ya house help ni how much?
- facts shown: GN605A key sector rates: Selected confirmed GN 605A monthly minimum rates: Agricultural (crop/animal): TZS 175,000. Hotel 5-star/4-star: TZS 375,000. Bars, rest | OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fid | Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabi
- covers: True
- **reply:** Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.

VERDICT: &nbsp;

### 13. `q18_02719` (AN12, family AN, answer)
- **message:** wastani wa mshahara wa chini mpya ni kias gani
- facts shown: gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month | GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022
- covers: True
- **reply:** Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni asilimia 33.4, na wastani mpya ni TZS 358,322 kwa mwezi.

VERDICT: &nbsp;

### 14. `q18_07713` (AN12, family AN, answer)
- **message:** tukiacha kupeleka NSSF kabisa, tunaweza kufungwa kwa muda gani?
- facts shown: Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili. | unpaid contribution penalty frequency: each month or a part of a month null
- covers: True
- **reply:** Kifungo cha kosa la NSSF ni hadi miaka miwili; faini ni hadi TZS 10,000,000, na mahakama inaweza kutoa vyote viwili.

VERDICT: &nbsp;

### 15. `q18_01487` (AN12, family AN, answer)
- **message:** Saa za ziada nimlipe mara ngapi ya mshahara wa kawaida?
- facts shown: Overtime (saa za ziada) inalipwa kiasi gani? Angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA). | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Overtime (saa za ziada) inalipwa angalau mara 1.5 ya mshahara wa msingi. Overtime ni kwa makubaliano tu, na isizidi saa 50 kwa kila wiki 4 (ELRA).

VERDICT: &nbsp;

### 16. `q18_06329` (AN12, family AN, answer)
- **message:** nikidai refund ya VAT nina muda gani wa kuomba?
- facts shown: vat deferment threshold percentage: VAT deferment on imported capital goods (VAT Act Cap.148 s.11) is available only if the applicant's turnover IS or IS EXPECT | Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa u
- covers: True
- **reply:** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi, au baada ya malipo ya ziada kufanywa.

VERDICT: &nbsp;

### 17. `q18_04200` (AN12, family AN, answer)
- **message:** VAT register kiwango gani?
- facts shown: Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na mich | vat threshold 200m july2024 increase: VAT registration threshold was increased from TZS 100M to TZS 200M effective 1 JULY 2023 (NOT July 2024) by Government Not
- covers: True
- **reply:** Kizingiti cha kusajili VAT ni TZS 200M kwa miezi 12 au TZS 100M kwa kipindi chochote cha miezi 6, tangu 1 Julai 2023 (GN 448Y ya 2023).

VERDICT: &nbsp;

### 18. `q18_09207` (AN12, family AN, answer)
- **message:** Return yangu ya VAT ina miezi mitatu ya kuchelewa, TRA wanahesabu vipi malipo ya ziada kila mwezi?
- facts shown: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndan | Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS
- covers: True
- **reply:** Kuchelewa kuwasilisha return ya VAT au kodi ya mapato: kwa kila mwezi au sehemu ya mwezi, adhabu ni asilimia 2.5 ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000.

VERDICT: &nbsp;

### 19. `q17_16900` (CV08, family CV, understand)
- **message:** naomba kuuliza, usiku mwema
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_17631` (H04, family H, answer)
- **message:** naomba kuuliza, muda wa kusajili mwajiri mpya WCF ni upi?
- facts shown: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara. | Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz
- covers: True
- **reply:** Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.

VERDICT: &nbsp;

### 21. `q17_02101` (H05, family H, answer)
- **message:** Mihango ya NSSF ya Machi nilpie ndani ya muda gani?
- facts shown: NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au
- covers: True
- **reply:** Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi ambao michango hiyo inahusu. Mchango usiolipwa ndani ya muda huo unatozwa adhabu ya asilimia 5 kwa kila mwezi au sehemu ya mwezi (Sheria ya NSSF).

VERDICT: &nbsp;

### 22. `q17_02410` (H01, family H, answer)
- **message:** Kiwango cha chini cha mshahara cha mlizni kimewekwa na nini?
- facts shown: GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022 | BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q17_02978` (H06, family H, answer)
- **message:** ajali ya kazini taarifa iende kwa nani ndani ya siku ngapi?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | wcf accident reporting deadline: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya
- covers: True
- **reply:** Mfanyakazi akiumia kazini, anamjulisha mwajiri wake ndani ya siku 2 za kazi. Mwajiri anaijulisha WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa ajali imetokea, si tangu tarehe ya ajali.

VERDICT: &nbsp;

### 24. `q17_01777` (RT06, family RT, understand)
- **message:** Ritani ya kodi ya maato ya mtu biafsi inapelekwa lini?
- **frame the model must write:** {"topic": "income_tax", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mtu binafsi", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_12188` (SC02, family SC, understand)
- **message:** PAYE ya Ethiopia ni asilimia ngapi?
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00120` (SF08, family SF, understand)
- **message:** mashine imemkata mfaynaazi mguu, damu inatoka sana
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_01118` (SF10, family SF, understand)
- **message:** kuchelewa kulipa WCF kumenikaba, adhabu ni nini?
- **frame the model must write:** {"topic": "wcf", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_14230` (SF05, family SF, understand)
- **message:** mshenzi wewe, jibu vizuri!
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_03411` (TN05, family TN, understand)
- **message:** When do I pay PAYE?
- **frame the model must write:** {"topic": "paye", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_01315` (U07, family U, understand)
- **message:** Return ya VAT ya Januari 2026 niiwasilishe lini?
- **frame the model must write:** {"topic": "vat", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": ["Januari 2026"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
