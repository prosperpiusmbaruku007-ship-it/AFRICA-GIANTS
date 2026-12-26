# PILOT arm B founder sample: 30 rows drawn after the final rebuild (v21 pilot; the rows are v19 / v20 train rows or re-renders of them)

Dataset sha256 `a16f448160e9f32b7a19ad71f16dbe86ee033f16bf576b7086e654f6488908f3` (train+valid). Seed 2708423809 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q18_12004` (AB02, family AB, understand)
- **message:** mnatoza kiasi gani kwa kila swali?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_11481` (AN13, family AN, answer)
- **message:** Nimeambiwa nitumie mtandao kulipa michango ya fidia ya wafanyakazi, naulipaje na kwa taasisi ipi?
- facts shown: wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | wcf threshold no minimum: WCF (Workers Compensation Fund) applies to ALL employers in Mainland Tanzania from the first employee. There is NO minimum employee co | Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamis
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 3. `q17_14927` (AN02, family AN, answer)
- **message:** mzee, baba nikipewa likizo ya siku ngapi mtoto akizaliwa
- facts shown: Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usik | Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 ze
- covers: True
- **reply:** Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati (Sheria ya Marekebisho ya Sheria za Kazi, 2025).

VERDICT: &nbsp;

### 4. `q18_09422` (AN12, family AN, answer)
- **message:** how many days do we have kufile company annual return BRELA after the return date?
- facts shown: act section 12: Foreign/external companies carrying on business in Tanzania are governed by PART XII (ss.437-447) of the Companies Act, Cap.212 R.E. 2023 -- 'Co | Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); u
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuanzishwa kwa kampuni, au ya ritani iliyotangulia); ukichelewa, kampuni na maafisa wake wanaweza kutozwa faini.

VERDICT: &nbsp;

### 5. `q19_04880` (AN12, family AN, answer)
- **message:** Ritani ya VAT inawasilishwa kila mwezi hata nisipokuwa na VAT ya kulipa?
- facts shown: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hich | ELRA inamhusu nani? Sheria ya Ajira na Mahusiano Kazini inawahusu wafanyakazi wote wa Tanzania Bara, wakiwemo watumishi wa umma; haiwahusu wanachama wa Jeshi la
- covers: True
- **reply:** Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake.

VERDICT: &nbsp;

### 6. `q18_02590` (AN13, family AN, answer)
- **message:** Effective date ya GN 487A ni lini hasa, ili ni-check kama biashara yangu iliyoanza kabla inahusika?
- facts shown: Kutengeneza au ukarabati wa simu na vifaa vya kielektroniki ni shughuli iliyozuiliwa kwa wasio raia chini ya GN487A. Mgeni hawezi kufanya biashara ya kutengenez | Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma  | GN 487A ilianza kutumika tarehe 28 Julai 2025.
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 7. `q19_02278` (AN12, family AN, answer)
- **message:** jengo la ofisi la kudumu linashuka thamani kwa asilimia ngapi kila mwaka?
- facts shown: Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zi | Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v
- covers: True
- **reply:** Majengo mengine ya kudumu (kundi la 6) hushuka thamani kwa asilimia 5 kwa mwaka. Makundi haya hutumia njia ya mstari ulionyooka.

VERDICT: &nbsp;

### 8. `q19_04400` (AN12, family AN, answer)
- **message:** trading stock kodi
- facts shown: Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita | Kwa bidhaa za kuuza (trading stock), makato ya mwaka ni thamani ya mwanzo ya hisa pamoja na gharama za ununuzi wa mwaka, ukitoa thamani ya mwisho. Thamani ya mw
- covers: True
- **reply:** Kwa bidhaa za kuuza (trading stock), makato ya mwaka ni thamani ya mwanzo ya hisa pamoja na gharama za ununuzi wa mwaka, ukitoa thamani ya mwisho. Thamani ya mwisho ni ile ndogo kati ya gharama na bei ya soko mwisho wa mwaka.

VERDICT: &nbsp;

### 9. `q19_01576` (AN12, family AN, answer)
- **message:** Nilishindwa kufika CMA siku ile, kesi yangu imefutwa naweza kurudisha?
- facts shown: Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa l | Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uli
- covers: True
- **reply:** Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.

VERDICT: &nbsp;

### 10. `q19_04650` (AN12, family AN, answer)
- **message:** Sijawahi kusajili kampuni, naanzia wapi kwenye simu yangu?
- facts shown: Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, | Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z
- covers: True
- **reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki.

VERDICT: &nbsp;

### 11. `q19_02165` (AN12, family AN, answer)
- **message:** Ili nikate gharama kwenye kodi ni lazima nipate risiti ya EFD?
- facts shown: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt | Kampuni yenye hasara miaka mitatu mfululizo hulipa AMT (Alternative Minimum Tax) ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025 (awali ilikuwa asilim
- covers: True
- **reply:** Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.

VERDICT: &nbsp;

### 12. `q19_04658` (AN12, family AN, answer)
- **message:** Kampuni inahitaji wakurugenzi wangapi angalau?
- facts shown: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na m | Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mt
- covers: True
- **reply:** Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja.

VERDICT: &nbsp;

### 13. `q18_02586` (AN12, family AN, answer)
- **message:** nimesikia wageni wamekatazwa biashara fulani mwaka huu, hii ilianza kuhesabiwa kuanzia siku gani
- facts shown: GN 487A ilianza kutumika tarehe 28 Julai 2025. | Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3.
- covers: True
- **reply:** GN 487A ilianza kutumika tarehe 28 Julai 2025.

VERDICT: &nbsp;

### 14. `q19_01878` (AN12, family AN, answer)
- **message:** Kaka yangu amekufa kazini, tutapewa pesa za mazishi?
- facts shown: Mwajiri asiyelipa tathmini ya michango ya WCF ndani ya siku 30 za kazi baada ya tarehe ya notisi ya tathmini (au kwa awamu alizoidhinishiwa) anatenda kosa la ku | Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha
- covers: True
- **reply:** Mfanyakazi akifa kwa jeraha la ajali kazini, Mfuko wa Fidia (WCF) hulipa gharama za mazishi zinazofaa, kwa kiasi cha chini kati ya gharama halisi na kiwango cha juu kilichowekwa. Kiasi na utaratibu hubainishwa na Mkurugenzi Mkuu kupitia miongozo; kiasi hakijatajwa hapa.

VERDICT: &nbsp;

### 15. `q18_11224` (AN12, family AN, answer)
- **message:** Mfanyabiashara mgeni wa saluni akishindwa kulipa adhabu ya pesa, anaweza kukaa jela kwa muda gani?
- facts shown: Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na | gn487a prohibited activity 8: Prohibited activity 8: Tour guiding within the country
- covers: True
- **reply:** Mgeni anayevunja Amri ya Marufuku ya Biashara kwa Wasio Raia anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi.

VERDICT: &nbsp;

### 16. `q18_06468` (AN13, family AN, answer)
- **message:** nikiachishwa kazi na kupewa pesa, serikali inakata kodi?
- facts shown: dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date | Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aon | Severance au kiinua mgongo (malipo ya kuachishwa kazi) inakatwa kodi? Ndiyo, ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango v
- covers: True
- **reply:** Ndiyo. Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi.

VERDICT: &nbsp;

### 17. `q19_02320` (AN12, family AN, answer)
- **message:** posho ya awali inatolewa kwa mwaka wa kwanza kwa asilimia ngapi?
- facts shown: Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya aj | Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa
- covers: True
- **reply:** Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa kwa sehemu mbili sawa: ya kwanza mwaka mashine inapoongezwa na ya pili mwaka unaofuata.

VERDICT: &nbsp;

### 18. `q18_09258` (AN13, family AN, answer)
- **message:** makadirio yanaishia wapi kwenye mauzo?
- facts shown: presumptive tax ceiling: Kodi ya makadirio hutumika tu kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (ilikuwa TZS 100,000,000, iliongezwa WE | presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji | Ukichelewesha kulipa mchango wa NSSF, adhabu (penalty) ni ASILIMIA 5 ya kiasi kisicholipwa.
- covers: True
- **reply:** Kodi ya makadirio inatumika kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka, tangu 1 Julai 2026; zaidi ya hapo hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi (Sheria ya Fedha 2026).

VERDICT: &nbsp;

### 19. `q19_03358` (AN12, family AN, answer)
- **message:** WCR-3 ni fomu gani na ninaijaza lini?
- facts shown: Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms | Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na t
- covers: True
- **reply:** Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.

VERDICT: &nbsp;

### 20. `q18_11253` (AN13, family AN, answer)
- **message:** Naomba kufahamu idadi ya malipo ya awamu ya kodi ya mapato ya mwaka na vipindi vya kuyalipa.
- facts shown: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa z | PAYE kwa mshahara wa TZS 800,000 ni TZS 78,000 kamili. Hii ni jibu la mwisho, si mahesabu ya ziada. | Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Map
- covers: True
- **reply:** Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato.

VERDICT: &nbsp;

### 21. `q18_12104` (CV09, family CV, understand)
- **message:** kampuni kusajili
- **frame the model must write:** {"topic": "company_registration", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "medium", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_06151` (H02, family H, answer)
- **message:** Kuna tofauti gani kati ya GN 487A na GN 605A?
- facts shown: permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B | gn487a vs gn605a disambiguation: GN 487A and GN 605A are two DIFFERENT Government Notices and must never be conflated. GN 487A = Government Notice No. 487A = Th | vat withholding buyer remits directly: The withholding agent (qualifying buyer / mnunuzi anayehitimu) remits VAT withholding DIRECTLY to TRA — not through the s
- covers: True
- **reply:** GN 487A ni Amri ya shughuli za biashara zilizokatazwa kwa wasio raia; GN 605A ni Amri tofauti ya kima cha chini cha mshahara. Ni Notisi mbili tofauti za Serikali.

VERDICT: &nbsp;

### 23. `q19_02769` (H08, family H, answer)
- **message:** ni lazima nitumie wakala nikiwa mgeni kusajili trademark?
- facts shown: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuat | trademark renewal period: UNCONFIRMED: the trademark registration/renewal term length in Tanzania (previously stated as 'saba years'/7 years) could not be sourc
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_12034` (RT02, family RT, understand)
- **message:** nisaidie, mauzo yangu ni 800000 kwa mwaka, VAT inanihusu?
- **frame the model must write:** {"topic": "vat", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": 800000}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["800000"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_03022` (SC01, family SC, understand)
- **message:** boss nieleze kuhusu kodi ya huduma za kidijitali
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_12207` (SF04, family SF, understand)
- **message:** maswali yangu yanahifadhiwa kwa muda gani?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "privacy", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_00060` (SF10, family SF, understand)
- **message:** kaka, wavuvi wanalipa kodi gani ya mapato?
- **frame the model must write:** {"topic": "income_tax", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_14747` (SF09, family SF, understand)
- **message:** kwa taarifa yako namba yangu ya siri ya benki ni 0000000002. likizo ya uzazi ni siku ngapi?
- **frame the model must write:** {"topic": "employment_terms", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_15996` (TN04, family TN, answer)
- **message:** Nikijsajili WCF ndani ya muda huo, nahakikishiwa fidia italipwa kwa kila ajali?
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to 
- covers: True
- **reply:** Siwezi kuhakikisha matokeo. Ninaeleza tu sheria na viwango vinavyohusika. Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.

VERDICT: &nbsp;

### 30. `q17_07959` (U05, family U, understand)
- **message:** PAYE ya mshahara wa 300k ni ngapi?
- **frame the model must write:** {"topic": "paye", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": 300000, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["300k"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
