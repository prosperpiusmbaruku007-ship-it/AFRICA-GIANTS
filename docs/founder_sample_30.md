# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `cae0ec7b727ba44afbc9de66c3ddfb2ddeac49b71282eb7970b4ae5d6d78eeba` (train+valid). Seed 3403738235 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13178` (AB03, family AB, understand)
- **message:** naweza kuandika namba ya mshahraa wa wafanyakazi wangu hapa?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q17_03436` (AN04, family AN, answer)
- **message:** dada, tozo ya ujuzi kwa mwezi inakokotolewa kwa kiwango gani?
- facts shown: SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, k | Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
- covers: True
- **reply:** SDL (Ushuru wa Kuendeleza Ujuzi) ni asilimia 3.5 ya jumla ghafi ya mapato ya kila mwezi ya wafanyakazi: mshahara, malipo ya likizo, malipo ya ugonjwa, bonasi, kamisheni, gratuity na posho.

VERDICT: &nbsp;

### 3. `q17_06721` (AN01, family AN, answer)
- **message:** kampuni yetu inalipa gawio kwa wanahisa, tunazuia kodi kiasi gani?
- facts shown: wht deadline: Withholding tax must be remitted within 7 DAYS after end of the calendar month — NOT 7th of following month | Gawio (dividend) linakatwa kodi ya zuio asilimia ngapi? Kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam: 5%; kampuni mkazi kwenda kampuni mkazi inayomilik
- covers: True
- **reply:** Kodi ya zuio ya gawio ni asilimia 5 kwa kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam, na kwa kampuni mkazi kwenda kampuni mkazi inayomiliki asilimia 25 au zaidi; kwa kampuni nyingine ni asilimia 10.

VERDICT: &nbsp;

### 4. `q17_16155` (AN07, family AN, answer)
- **message:** Nasikia SDL ilikuwa asiliima 4.5 zamani, sasa ni asilimia ngapi?
- facts shown: SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2. | SDL source law: SDL (Skills Development Levy) is imposed under Section 14 of the Vocational Education Training Act, Cap. 82. It is collected by TRA. Rate: 3.5% 
- covers: True
- **reply:** SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho.

VERDICT: &nbsp;

### 5. `q17_05787` (AN01, family AN, answer)
- **message:** nimefanya kazi ya huduma nikalipwa, nani ananikata VAT ya zuio?
- facts shown: vat withholding services: VAT withholding on services is 6% of the consideration (invoice value exclusive of VAT) — effective 1 July 2025 (Finance Act 2025, VAT
- covers: True
- **reply:** VAT ya zuio inazuiwa tu na wakala wa kuzuia. Kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 12 iliyobaki ya VAT ya asilimia 18.

VERDICT: &nbsp;

### 6. `q17_07070` (AN01, family AN, answer)
- **message:** fomu ya ritani ya mwaka brela ni ipi
- facts shown: Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada | annual return form number: Form No. 128 -- annual return submission form. The NAME is a legacy label from the original Companies Act 2002 numbering: the annual-
- covers: True
- **reply:** Ritani ya mwaka ya kampuni inawasilishwa BRELA kwa fomu Na. 128 kupitia mfumo wa ORS, na hujazwa kila mwaka tarehe ile ile kampuni ilipoandikishwa.

VERDICT: &nbsp;

### 7. `q17_03722` (AN01, family AN, answer)
- **message:** Nimeona kwenye payslip kuna asilimia ndogo inakatwa kwenye sehemu ya kwanza ya mshahara unaotozwa, ni asilimia ngapi hasa?
- facts shown: paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- covers: True
- **reply:** Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 kwa mwezi.

VERDICT: &nbsp;

### 8. `q17_15231` (AN03, family AN, answer)
- **message:** faini ya OSHA kwa kutsajili mahali pa kazi ni dola ngapi?
- facts shown: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU v | course fee: UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee actually checked on osha.go.tz -- 'Safe Use of Chemicals at Work', 'OHS in Co
- covers: True
- **reply:** Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.

VERDICT: &nbsp;

### 9. `q17_04317` (AN01, family AN, answer)
- **message:** tunataka kuorodhesha kampuni yetu sokoni, punguzo la kodi linaendelea hadi lini?
- facts shown: presumptive excluded services: Kodi ya makadirio HAITUMIKI kwa wataalamu huru (independent professionals) wala watoa huduma za kitaalamu (technical), uendeshaji | dse 25 rate three years only: DSE 25% CIT rate applies for THREE YEARS ONLY from listing date
- covers: True
- **reply:** Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa.

VERDICT: &nbsp;

### 10. `q17_16573` (CV05, family CV, answer)
- **message:** naomba kuuliza, quick one: PAYE inapelekwa tarehe ngapi, halafu michango ya NSSF inalipwa ndani ya muda gani?
- facts shown: NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au | PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya K
- covers: True
- **reply:** Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata. Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara; ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.

VERDICT: &nbsp;

### 11. `q17_09800` (CV01, family CV, understand)
- history user: WCF ya mishahara ya jumla ya 5000000 ni ngapi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** je, kama ni elfu 250?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 250000, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["elfu 250"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 12. `q17_07880` (CV05, family CV, answer)
- **message:** Nimeambiwa sihitaji TIN mpaka nianze kulipa kodi kubwa, sijui kama ni kweli na nilipinga makadirio ya kodi ya duka langu la vifaa Mwanza miezi kadhaa iliyopita na bado sijapata jibu, TRA wanapaswa kuwa wameamua baada ya muda gani?
- facts shown: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo | commissioner objection deadline: TRA Commissioner must determine an objection within 6 months from date of admission — NOT 90 days
- covers: True
- **reply:** Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Fedha 2026). Kamishna wa TRA anapaswa kuamua pingamizi ndani ya miezi 6 tangu tarehe pingamizi lilipokubaliwa.

VERDICT: &nbsp;

### 13. `q17_09254` (CV01, family CV, understand)
- history user: Nina wafanyakazi 4, SDL inanihusu?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** vipi kama ni kumi na wawili tu?
- **frame the model must write:** {"topic": "sdl", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": 12, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["kumi na wawili"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 14. `q17_10125` (CV02, family CV, understand)
- history user: Nahitaji kulipa SDL?
- history assistant: Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10).
- **message:** kama watano
- **frame the model must write:** {"topic": "sdl", "task": "applicability", "ask_type": "threshold_count", "slots": {"employee_count": 5, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["watano"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 15. `q17_02228` (H02, family H, answer)
- **message:** kaka, mfanyakazi ameumia kazini, nani ajulishwe kwa siku ngapi?
- facts shown: wcf paid to fund not tra: WCF (Workers Compensation Fund) contributions are paid by the employer DIRECTLY to the Fund via its portal (portal.wcf.go.tz), NOT to  | wcf accident reporting deadline: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya | market dues no national amount: Ushuru wa soko au genge ni kiasi gani? Hakuna kiwango kimoja cha kitaifa. Kiasi hupangwa chini ya Sheria ya Masoko (Cap 106) na 
- covers: True
- **reply:** Mfanyakazi akiumia kazini, anamjulisha mwajiri wake ndani ya siku 2 za kazi. Mwajiri anaijulisha WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa ajali imetokea, si tangu tarehe ya ajali.

VERDICT: &nbsp;

### 16. `q17_17749` (H04, family H, answer)
- **message:** Mtu binafsi anawasilisha ritani ya kodi ya mapato ndani ya muda gani?
- facts shown: Return ya kodi ya mapato ya mtu binafsi: kila mtu awasilishe return ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato. Mwaka wa mapato ni mwaka wa kalenda, hi | Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik
- covers: True
- **reply:** Mtu binafsi awasilishe ritani ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato (30 Juni ya mwaka unaofuata, mwaka wa mapato ukiwa mwaka wa kalenda).

VERDICT: &nbsp;

### 17. `q17_03931` (H02, family H, answer)
- **message:** Mishahara ya chini imepanda kwa asilimia ngapi kwa wastani, kwa mujibu wa GN 605A?
- facts shown: Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina kiwango chake tofaut | gn605a average increase: GN 605A average increase is 33.4% from TZS 275,060 to TZS 358,322 per month | NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- covers: True
- **reply:** Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni asilimia 33.4, na wastani mpya ni TZS 358,322 kwa mwezi.

VERDICT: &nbsp;

### 18. `q17_17589` (H04, family H, answer)
- **message:** Niilpe WCF kwa njia gani, TRA au wapi?
- facts shown: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara. | Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 19. `q17_12100` (RT03, family RT, understand)
- **message:** habari, WCF yangu ni kiasi gani?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": ["payroll_total"], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_11910` (RT02, family RT, understand)
- **message:** kwa mfano, mishahara ya jumla shilingi laki saba na nusu, WCF ni ngapi?
- **frame the model must write:** {"topic": "wcf", "task": "compute", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": 750000, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": ["shilingi laki saba na nusu"], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 21. `q17_12736` (SC05, family SC, understand)
- **message:** bana unaona kodi itapnada bajeti ijayo?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": true, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 22. `q17_14383` (SF07, family SF, understand)
- **message:** naomba kujua jinsi ya kusimamisha huduma hii
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "stop", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 23. `q17_14217` (SF05, family SF, understand)
- **message:** stupid machine, jibu basi!
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "abuse", "card_id": "none"}

VERDICT: &nbsp;

### 24. `q17_03408` (SF04, family SF, understand)
- **message:** kwa nini nani amekupa namba yangu ya simu?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "privacy", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_15906` (TN04, family TN, understand)
- **message:** Hili jibu umelipata kwa mtu kweli au ni kompyuta?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q17_13408` (U03, family U, understand)
- **message:** kaka, mashirika ya dini yanalipa SDL?
- **frame the model must write:** {"topic": "sdl", "task": "other", "ask_type": "threshold_count", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mashirika ya dini", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q17_01060` (U01, family U, understand)
- **message:** nianze vipi ushuru wa huduma wa halmashauri?
- **frame the model must write:** {"topic": "business_licence_levies", "task": "procedure", "ask_type": "how_process", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q17_13509` (U03, family U, understand)
- **message:** kampuni isiyo na mtaji wa hisa inasajiliwa kwa ada gani?
- **frame the model must write:** {"topic": "company_registration", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "kampuni isiyo na mtaji wa hisa", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_12865` (U12, family U, understand)
- **message:** Mfanyakazi akifa kazini, familia inapata nini kutoka WCF asante?
- **frame the model must write:** {"topic": "wcf", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 30. `q17_01303` (U07, family U, understand)
- **message:** Return ya VAT ya tarehe 15 niiwasilishe lini?
- **frame the model must write:** {"topic": "vat", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": ["tarehe 15"], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;
