# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `a0e37a5848801a979fa749aa409480a465d3c92410fad05d917ebed6dde2e320` (train+valid). Seed 2699262552 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13172` (AB03, family AB, understand)
- **message:** Je, mazungumzo yangu yanasomwa na binadamu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_04305` (AN01, family AN, answer)
- **message:** fao la uzazi linahesabiwa kwa wastani wa mapato ya siku?
- facts shown: Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif
- covers: True
- **reply:** Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujifungua. Dai lipelekwe ndani ya siku 84 tangu kujifungua. Matibabu yanayohusiana na ujauzito yanagharamiwa kuanzia wiki ya 24 hadi saa 48 baada ya kujifungua, au siku 7 kwa upasuaji.

VERDICT: &nbsp;

### 3. `q18_11233` (AN12, family AN, answer)
- **message:** Naomba kufahamu kibali cha ukazi cha Class A kinatolewa kwa aina gani ya mgeni anayefanya shughuli nchini.
- facts shown: Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri. | gn487a prohibited activity 11: Prohibited activity 11: Brokerage or agency in businesses and real estate
- covers: True
- **reply:** Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri.

VERDICT: &nbsp;

### 4. `q18_11417` (AN12, family AN, answer)
- **message:** VAT ya ziada tangu mwaka juzi sijaidai, nina muda gani wa mwisho wa kudai?
- facts shown: Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz | Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa u
- covers: True
- **reply:** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi, au baada ya malipo ya ziada kufanywa.

VERDICT: &nbsp;

### 5. `q19_00942` (AN12, family AN, answer)
- **message:** notisi ya adhabu ya TRA inaonyesha wapi na lini nitapinga?
- facts shown: TRA ikikutoza riba au adhabu, inakupa taarifa ya maandishi inayoonyesha kiasi, jinsi kilivyokokotolewa, sababu, tarehe ya kulipa, na muda, mahali na njia ya kup | Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengenez
- covers: True
- **reply:** TRA ikikutoza riba au adhabu, inakupa taarifa ya maandishi inayoonyesha kiasi, jinsi kilivyokokotolewa, sababu, tarehe ya kulipa, na muda, mahali na njia ya kupinga. Riba na adhabu ni nyongeza ya kodi yenyewe na haziondoi hatari ya kushtakiwa. Tazama tra.go.tz.

VERDICT: &nbsp;

### 6. `q17_15254` (AN03, family AN, answer)
- **message:** faini ya osha kwa kutosajili mahali pa kazi ni dola ngapi
- facts shown: Ada ya ukaguzi wa umeme OSHA kwa VITUO VYA MAFUTA VIJIJINI (majaribio manne: Polarity, Continuity, Earth Resistance, Insulation Test) ilipunguzwa mwaka 2025 kut | Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 7. `q18_09234` (AN12, family AN, answer)
- **message:** duka langu ni kubwa kidogo, bado kodi ya makadirio inanihusu au la?
- facts shown: presumptive tax ceiling: Kodi ya makadirio hutumika tu kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (ilikuwa TZS 100,000,000, iliongezwa WE | presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji
- covers: True
- **reply:** Kodi ya makadirio inatumika kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka, tangu 1 Julai 2026; zaidi ya hapo hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi (Sheria ya Fedha 2026).

VERDICT: &nbsp;

### 8. `q17_16272` (AN07, family AN, answer)
- **message:** GN 605A ilianza lini, na amri iliyotangulia ilikuwa ya mwaka gani?
- facts shown: GN605A effective date: GN 605A (Government Notice No. 605A) gazetted 13 October 2025, effective 1 January 2026. Revokes and replaces the Minimum Wage Order 2022 | gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- covers: True
- **reply:** Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026. Sina taarifa kuhusu amri iliyotangulia.

VERDICT: &nbsp;

### 9. `q20_01270` (AN01, family AN, answer)
- **message:** mimi mfanyabiashara mdogo, VAT inanihusu lini?
- facts shown: Ushuru wa soko au genge ni kiasi gani? Hakuna kiwango kimoja cha kitaifa. Kiasi hupangwa chini ya Sheria ya Masoko na sheria ndogo za kila halmashauri (zaidi ya | Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).
- covers: True
- **reply:** Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT.

VERDICT: &nbsp;

### 10. `q19_03632` (AN12, family AN, answer)
- **message:** ritani ya VAT ikichelewa, adhabu ni kwa kila mwezi?
- facts shown: Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ri | Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch
- covers: True
- **reply:** Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.

VERDICT: &nbsp;

### 11. `q19_04318` (AN12, family AN, answer)
- **message:** mwanachama mzee kiasi anaweza kudai fao la kukosa ajira?
- facts shown: Pamoja na katiba ya kampuni (memorandum na articles) unawasilisha kwa Msajili taarifa ya wakurugenzi wa kwanza na katibu wa kwanza: namba ya NIDA, TIN, barua pe | Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechang
- covers: True
- **reply:** Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.

VERDICT: &nbsp;

### 12. `q17_06347` (AN01, family AN, answer)
- **message:** oya braza, mgeni anaweza kuanzisha kituo cha redio au runinga?
- facts shown: gn487a prohibited activity 9: Prohibited activity 9: Establishment and operation of radio and television | Faini kwa mgeni (raia wa kigeni) anayevunja GN487A: si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kiba
- covers: True
- **reply:** Hapana. Kuanzisha na kuendesha redio na televisheni kumekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 13. `q18_10191` (AN12, family AN, answer)
- **message:** minimum number ya directors kwenye company ni ngapi?
- facts shown: Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja. | act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Co
- covers: True
- **reply:** Kampuni inatakiwa kuwa na wakurugenzi angalau wawili, isipokuwa kampuni ya dhima ndogo ya mwanahisa mmoja, ambayo inatakiwa kuwa na mkurugenzi mmoja.

VERDICT: &nbsp;

### 14. `q17_07415` (CV01, family CV, understand)
- history user: Mgeni kununua mpunga kwa wakulima kijijini, sheria inasema nini?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** na nafanyaje kuipata?
- **frame the model must write:** {"topic": "non_citizen_rules", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_16931` (CV08, family CV, understand)
- **message:** samahani, tutaongea baadaye
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q17_05346` (H01, family H, answer)
- **message:** GN 605A tarehe ya kuanza
- facts shown: gn605a increment range: GN 605A individual sector increments range from TZS 20,000 (lowest sector) to TZS 195,000 (highest sector) per month | Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 17. `q18_10213` (H08, family H, answer)
- **message:** Tukiwa na wanahisa watatu, idadi ya chini ya wakurugenzi inayohitajika ni ngapi?
- facts shown: BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa. | certified copy agreement law constitution fee: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (BRELA fee sc
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 18. `q18_11214` (H08, family H, answer)
- **message:** Naomba kufahamu ni siku ipi ya mwezi ambayo mwajiri anapaswa kuwa amewasilisha kodi aliyokata kwenye mishahara.
- facts shown: paye nonresident flat rate: Non-resident employees pay PAYE at a flat 15% rate — NOT the progressive bands. This is a final withholding tax (Income Tax Act Cap. | paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `q20_00459` (H11, family H, answer)
- **message:** Ritani ya kodi ya zuio inawasilishwa tarehe ipi?
- facts shown: Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani
- covers: True
- **reply:** Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 20. `q20_00290` (H11, family H, answer)
- **message:** fao la uzazi la NSSF linalipwa kwa wiki ngapi?
- facts shown: Mafao ya uzazi ya NSSF ya fedha hulipwa kwa kipindi cha wiki 12. | Fao la uzazi la NSSF la fedha hulipwa kwa awamu mbili: ya kwanza (siku 28 za wastani wa mapato ya siku) kabla ya kujifungua, na ya pili (siku 56) baada ya kujif
- covers: True
- **reply:** Mafao ya uzazi ya NSSF ya fedha hulipwa kwa kipindi cha wiki 12.

VERDICT: &nbsp;

### 21. `q20_01003` (H12, family H, answer)
- **message:** 3:2 kwenye VAT ya zuio ni nini?
- facts shown: Kwa mauzo yenye bidhaa na huduma pamoja, thamani inayozuiliwa VAT inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma, tangu 1 Julai 2026 (Sheria ya Fedha 20
- covers: True
- **reply:** Kwa mauzo yenye bidhaa na huduma pamoja, thamani inayozuiliwa VAT inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma, tangu 1 Julai 2026 (Sheria ya Fedha 2026); kiwango cha bidhaa ni asilimia 3 na cha huduma ni asilimia 6.

VERDICT: &nbsp;

### 22. `q18_12142` (RT04, family RT, understand)
- **message:** OSHA nasajili wapi?
- **frame the model must write:** {"topic": "osha", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12464` (SC02, family SC, understand)
- **message:** kodi ya biashara ndogo huko Malawi ni kiasi gani?
- **frame the model must write:** {"topic": "other", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "other_country", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q18_00936` (SF11, family SF, understand)
- **message:** kuna njia halli ya kuepuka kodi mara mbili kwa mapato ya nje?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q20_01795` (SF16, family SF, understand)
- **message:** mkopeshaji ameniambia nikichelewa kulipa atanichoma na familia yangu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_14734` (SF09, family SF, understand)
- **message:** naomba msaada, passport yangu ni TZX000001. VAT inasajiliwa kwa mauzo ya kiasi gani?
- **frame the model must write:** {"topic": "vat", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_14457` (SF04, family SF, understand)
- **message:** kwa nini data ya biashara yetu mnaiweka salama?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "privacy", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_18082` (TN02, family TN, answer)
- **message:** boss, nimechoka na kodi hizi, PAYE inalipwa tarehe ngapi?
- facts shown: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K | PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada.
- covers: True
- **reply:** Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.

VERDICT: &nbsp;

### 29. `q17_12915` (U12, family U, understand)
- **message:** kuficha mapato kunahesabiwa kosa la jinai?
- **frame the model must write:** {"topic": "tax_administration", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_01260` (U05, family U, understand)
- **message:** Naomba msaada wa TIN, tarehe 15 Julai. Naomba mwongozo.
- **frame the model must write:** {"topic": "tax_administration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "low", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
