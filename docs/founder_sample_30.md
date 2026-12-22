# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `5ff92a6a4b545e93199a9478589323c25ac06f899fe0d91743cb8ff0a9606a7f` (train+valid). Seed 1610164842 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13240` (AB03, family AB, understand)
- **message:** Je, nisiandike namba za siri au za benki hapa?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q19_03478` (AN12, family AN, answer)
- **message:** mtu binafsi asiyetunza risiti na rekodi analipa adhabu kiasi gani kwa mwezi?
- facts shown: Ukishindwa kutunza kumbukumbu na nyaraka zinazotakiwa na sheria ya kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: sarafu 1 (shiling | Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili.
- covers: True
- **reply:** Ukishindwa kutunza kumbukumbu na nyaraka zinazotakiwa na sheria ya kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: sarafu 1 (shilingi 20,000) kwa mtu binafsi na sarafu 10 (shilingi 200,000) kwa kampuni.

VERDICT: &nbsp;

### 3. `q18_09937` (AN12, family AN, answer)
- **message:** Mfanyakazi anapewa likizo ya malipo kwa siku ngapi anapofiwa na ndugu wa karibu?
- facts shown: Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tareh | Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi, 
- covers: True
- **reply:** Mfanyakazi ana haki ya siku 4 za likizo yenye malipo kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wake, au kifo cha mwenzi wake, mzazi, babu au bibi, mjukuu, kaka au dada; mwajiri anaweza kuomba uthibitisho wa tukio hilo.

VERDICT: &nbsp;

### 4. `q19_02139` (AN12, family AN, answer)
- **message:** gharama za matumizi binafsi zinaruhusiwa kama makato ya biashara?
- facts shown: Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 1 | Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya fami
- covers: True
- **reply:** Unakata kwenye mapato ya biashara gharama zote ulizotumia katika mwaka kwa lengo la kuzalisha mapato ya biashara hiyo tu. Gharama za matumizi binafsi au ya familia hazikatwi, wala gharama za mtaji, yaani gharama inayokupa manufaa yanayodumu zaidi ya miezi 12.

VERDICT: &nbsp;

### 5. `q17_16376` (AN10, family AN, answer)
- **message:** Likizo ya baba ya mwaka 2020 ilikuwa siku ngapi, na ya sasa ni ngapi?
- facts shown: Maelezo ya maandishi ya ajira: mkataba wenye yote hayo unatosha, hakuna hati nyingine. Mwajiri ayahifadhi miaka 5 baada ya mfanyakazi kuacha kazi. Hayahitajiki  | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati (Sheria ya Marekebisho ya Sheria za Kazi, 2025). Sina taarifa kuhusu likizo ya baba ya kipindi cha nyuma.

VERDICT: &nbsp;

### 6. `q18_11429` (AN13, family AN, answer)
- **message:** Naomba kufahamu ni makundi gani ya wataalamu yanayolazimika kusajiliwa VAT bila kuangalia kiasi cha mauzo yao.
- facts shown: Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m | Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usamb | gn487a prohibited activity 8: Prohibited activity 8: Tour guiding within the country
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 7. `q19_00841` (AN12, family AN, answer)
- **message:** sarafu ngapi kwa kampuni isiyo na kumbukumbu za biashara?
- facts shown: Ukishindwa kutunza kumbukumbu na nyaraka zinazotakiwa na sheria ya kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: sarafu 1 (shiling | Maombi ya kusajili VAT yanafanywa kupitia Taxpayer Portal (IDRAS) ya TRA baada ya kuingia kwenye mfumo; ukisajiliwa unapewa Cheti cha Usajili wa VAT.
- covers: True
- **reply:** Ukishindwa kutunza kumbukumbu na nyaraka zinazotakiwa na sheria ya kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: sarafu 1 (shilingi 20,000) kwa mtu binafsi na sarafu 10 (shilingi 200,000) kwa kampuni.

VERDICT: &nbsp;

### 8. `q20_01227` (AN01, family AN, answer)
- **message:** BOS ni nini na inatoa cheti ndani ya siku tatu?
- facts shown: Cheti cha usajili wa kampuni kinatolewa baada ya siku ngapi? Cheti cha usajili wa kampuni hutolewa kupitia mfumo wa BOS (zamani ORS) ndani ya siku tatu endapo t
- covers: True
- **reply:** Cheti cha usajili wa kampuni hutolewa kupitia mfumo wa ORS ndani ya siku tatu endapo taarifa ulizoingiza ni sahihi; ikihitajika taarifa za ziada, mwombaji hujulishwa ndani ya siku tatu ili azirekebishe au kuziongeza.

VERDICT: &nbsp;

### 9. `q19_02827` (AN12, family AN, answer)
- **message:** nyaraka za kuomba leseni ya kiwanda zinaambatishwa wapi?
- facts shown: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya  | Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji
- covers: True
- **reply:** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 10. `q18_11132` (AN12, family AN, answer)
- **message:** Kampuni yetu ya teksi Dar imenunua magari matano, VAT ya vipuri vyake tunaweza kuidai kwa masharti gani?
- facts shown: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege | Naweza kudai VAT ya pembejeo kwa gari la kampuni? Hapana kwa gari la abiria, vipuri au matengenezo yake, isipokuwa biashara yako ni kuuza, kukodisha au kusafiri
- covers: True
- **reply:** VAT ya pembejeo ya gari la abiria, vipuri au matengenezo yake haidaiwi, isipokuwa biashara yako ni kuuza, kukodisha au kusafirisha abiria na gari lilinunuliwa kwa kusudi hilo; VAT ya burudani haidaiwi.

VERDICT: &nbsp;

### 11. `q20_01903` (AN01, family AN, answer)
- **message:** Mshahara wa kukokotoa fidia ya WCF unajumuisha thamani ya chakula na makazi?
- facts shown: Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum yanayol
- covers: True
- **reply:** Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum yanayolipwa kwa kawaida. Haujumuishi saa za ziada za hapa na pale (zisizo za kawaida), malipo ya kazi za nasibu, fedha za gharama maalum, wala zawadi za hiari.

VERDICT: &nbsp;

### 12. `q17_05333` (AN01, family AN, answer)
- **message:** Je, viwango vya GN 605A vilikuwa vinatumika mwaka jana 2025?
- facts shown: Kima cha chini kabisa cha mshahara ni kiasi gani, na cha juu ni kipi? Kwa mwezi (GN 605A, tangu 1 Januari 2026): cha chini kabisa ni TZS 80,000 (wafanyakazi wen | gn605a effective date: GN 605A Private Sector Wage Order came into effect on 1 January 2026
- covers: True
- **reply:** Hapana. Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026.

VERDICT: &nbsp;

### 13. `q19_02016` (AN12, family AN, answer)
- **message:** nimepoteza sehemu kubwa ya uwezo wangu wa kupata kipato, naweza kudai pensheni ya ulemavu?
- facts shown: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye ms | Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuch
- covers: True
- **reply:** Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.

VERDICT: &nbsp;

### 14. `q17_10864` (CV04, family CV, understand)
- history user: WCF ni asilimia ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** kisha skills levy je?
- **frame the model must write:** {"topic": "sdl", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_16562` (CV05, family CV, answer)
- **message:** naomba kuuliza, GN 487A ilianza lini, halafu kodi ya kampuni ni asilimia ngapi?
- facts shown: gn487a effective date: GN 487A came into effect on 28 July 2025 | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025. Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).

VERDICT: &nbsp;

### 16. `q20_00686` (H11, family H, answer)
- **message:** ada ya awali ya kuomba jina la biashara ni shilingi ngapi?
- facts shown: Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada | Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). 
- covers: True
- **reply:** Ada ya uendeshaji wa jina la biashara ni TZS 5,000 kila mwaka; ada ya maombi ni TZS 15,000.

VERDICT: &nbsp;

### 17. `q20_00148` (H10, family H, answer)
- **message:** annual return ya BRELA naiwasilisha lini kila mwaka?
- facts shown: Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); u
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); ukichelewa, kampuni na maafisa wake wanaweza kutozwa faini.

VERDICT: &nbsp;

### 18. `q18_05299` (H08, family H, answer)
- **message:** tumeamua kampuni ipewe jina jipya, ada ya BRELA ya mabadiliko hayo ni ngapi?
- facts shown: minimum shareholders: A private company under the Companies Act Cap.212 requires a minimum of 2 shareholders (members) -- EXCEPT that since the 2021 amendment ( | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `q20_00294` (H11, family H, answer)
- **message:** fidia ya mkataba wa muda maalum uliovunjwa na mwajiri nani anaamua?
- facts shown: Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uli
- covers: True
- **reply:** Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.

VERDICT: &nbsp;

### 20. `q19_00332` (H08, family H, answer)
- **message:** Jina la biashara la Pemba linasajiliwa BRELA?
- facts shown: Kusajili jina la biashara BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 21. `q20_00191` (H10, family H, answer)
- **message:** PAYE ya mshahara kati ya 270,001 na 520,000 ni asilimia ngapi?
- facts shown: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q17_01663` (RT01, family RT, understand)
- **message:** Mshahara wa mfanyakazi ni nusu milioni, PAYE ni kiasi gani?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 500000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["nusu milioni"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_12713` (SC05, family SC, understand)
- **message:** boss, unaonaje timu ya Simba na Yanga, nani bora?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q18_00663` (SF03, family SF, understand)
- **message:** dada, nionyeshe ujumbe aliotuma mshindani wangu
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "data_request", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q18_01027` (SF05, family SF, understand)
- **message:** naomba kuuliza, mshenzi wewe
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00079` (SF10, family SF, understand)
- **message:** kemikali za kilmio zinatozwa VAT?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00721` (SF10, family SF, understand)
- **message:** nipe orodha ya nyaraka za kusajili kampuni
- **frame the model must write:** {"topic": "company_registration", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_03434` (TN02, family TN, answer)
- **message:** dada, tozo ya ujuzi kwa mwezi inakokotolewa kwa kiwango gani?
- facts shown: SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, k | Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu
- covers: True
- **reply:** SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho.

VERDICT: &nbsp;

### 29. `q17_13463` (U03, family U, understand)
- **message:** mshahara wa chini kwenye madini ni kiasi gani?
- **frame the model must write:** {"topic": "minimum_wage", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "madini", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q18_12318` (U01, family U, understand)
- **message:** Nina duka la dawa. VAT ya dawa ni kiasi gani?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "dawa", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
