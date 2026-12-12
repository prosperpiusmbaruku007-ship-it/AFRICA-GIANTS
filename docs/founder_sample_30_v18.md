# Founder sample: 30 rows drawn after the final rebuild

Dataset sha256 `b6b3a61ddc478fa5294bb7aa93f2c42467c74f009c3cc0a0b217a3d9da23602e` (train+valid). Seed 3065226781 (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/v18_finish.py`.

Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.

### 1. `q17_13193` (AB03, family AB, understand)
- **message:** dada, taarifa za biashara yetu zinaenda wapi tukiziandika hapa?
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": true, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 2. `q18_08141` (AN12, family AN, answer)
- **message:** mgen na huduma za pesa kwa simu sheria inasemaje
- facts shown: penalty imprisonment non citizen: six months null | gn487a prohibited activity 2: Prohibited activity 2: Mobile money transfers
- covers: True
- **reply:** Huduma za kutuma na kupokea pesa kwa simu (mobile money) zimekatazwa kwa wasio raia chini ya GN 487A.

VERDICT: &nbsp;

### 3. `q18_04405` (AN12, family AN, answer)
- **message:** oya braza, VAT ya zuio inakatwa kwenye bei na VAT au bila VAT?
- facts shown: VAT withholding base disputed: RESOLVED (2026-07-25) by primary legislation: the base is the CONSIDERATION (invoice value exclusive of VAT), not the VAT amount. | Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz
- covers: True
- **reply:** Msingi wa VAT ya zuio ni thamani ya mauzo isiyojumuisha VAT: wakala hukata asilimia 3 (bidhaa) au asilimia 6 (huduma), na muuzaji hupokea asilimia 15 au 12 ya VAT ya asilimia 18.

VERDICT: &nbsp;

### 4. `q18_10462` (AN12, family AN, answer)
- **message:** Nimeanza kuuza vitumbua mbele ya nyumba yangu, sheria inasema nini kuhusu leseni ya biashara kwangu?
- facts shown: business licence fee national schedule local collection: Leseni ya biashara inagharimu kiasi gani? Ada imepangwa KITAIFA chini ya Sheria ya Leseni za Biashara,  | Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na u
- covers: True
- **reply:** Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.

VERDICT: &nbsp;

### 5. `q18_11490` (AN12, family AN, answer)
- **message:** Muuzaji wa gazeti la ndani ya nchi analazimika kutoza VAT?
- facts shown: Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na m | vat deferment minimum value: The minimum VAT payable per unit of imported capital goods for VAT deferment eligibility (VAT Act Cap.148 s.11 scheme) is TZS 10,00
- covers: True
- **reply:** Hazina VAT: kamusi, ensaiklopidia, vitabu vilivyochapishwa na magazeti (kuanzia Sheria ya Fedha 2025, magazeti tu yanayochapishwa nchini na mwenye leseni chini ya Sheria ya Huduma za Habari).

VERDICT: &nbsp;

### 6. `q18_03098` (AN12, family AN, answer)
- **message:** kibali Class A
- facts shown: gn487a prohibited activity 2: Prohibited activity 2: Mobile money transfers | permit class a investor: Class A Residence Permit is for SELF-EMPLOYED FOREIGN INVESTORS — NOT Class B
- covers: True
- **reply:** Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri.

VERDICT: &nbsp;

### 7. `q18_05778` (AN12, family AN, answer)
- **message:** nikichelewa nssf kwa miezi miwili, faini inaongezeka kila mwezi au inabaki ile ile mkuu
- facts shown: nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions | NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (
- covers: True
- **reply:** Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.

VERDICT: &nbsp;

### 8. `q18_07690` (AN12, family AN, answer)
- **message:** What is the maximum jail term for an NSSF offence, na faini inaweza kuwa ngapi?
- facts shown: fund payment deadline after retirement notification: 60 days | Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hich
- covers: True
- **reply:** Kosa la NSSF linaweza kuadhibiwa kwa faini isiyozidi TZS 10,000,000, au kifungo kisichozidi miaka miwili, au vyote viwili.

VERDICT: &nbsp;

### 9. `q18_09740` (AN13, family AN, answer)
- **message:** nani anaomba tin
- facts shown: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo | Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya sik | Leseni ya OSHA inahuishwa baada ya muda gani? Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka (Sheria ya Afya na 
- covers: True
- **reply:** Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Fedha 2026).

VERDICT: &nbsp;

### 10. `q18_09837` (AN13, family AN, answer)
- **message:** nikifanya overtime usiku napata nyongeza ya usiku pia?
- facts shown: Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usik | Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa ms | risk assessment frequency: Workplace risk assessment (Occupational Health and Safety Act Cap.297, s.60) applies specifically to factories/workplaces involving H
- covers: True
- **reply:** Ndiyo. Usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00; mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku (kwa saa za ziada, asilimia 5 ya kiwango cha overtime).

VERDICT: &nbsp;

### 11. `q18_10232` (AN12, family AN, answer)
- **message:** ada ya kusajili kampuni
- facts shown: Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,00 | minimum directors: A company under the Companies Act Cap.212 must have at least 2 directors, EXCEPT a limited single shareholder company, which must have one di
- covers: True
- **reply:** Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 20,000,000: 260,000; hadi 50,000,000: 290,000; hadi 100,000,000: 400,000; hadi 500,000,000: 450,000; hadi 1,000,000,000: 500,000; hadi 10,000,000,000: 600,000; zaidi: 1,000,000; bila mtaji wa hisa: 500,000.

VERDICT: &nbsp;

### 12. `q17_16249` (AN07, family AN, answer)
- **message:** habari, adhabu ya PAYE ni kiasi gani leo, na ilikuwa kiasi gani zamani?
- facts shown: Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5) | paye band 2 rate: PAYE second band rate is 8% on income between TZS 270,001 and TZS 520,000
- covers: True
- **reply:** Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Sina taarifa kuhusu adhabu ya PAYE ya kipindi kilichopita.

VERDICT: &nbsp;

### 13. `q17_15108` (AN03, family AN, answer)
- **message:** Kuchlewa kujisajili VAT kunaadhibiwa vipi?
- facts shown: vat late registration penalty: Penalty for failure to apply for VAT registration (Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2)): if the failure is kn
- covers: True
- **reply:** Kushindwa kuomba usajili wa VAT ni kosa: faini ya alama (currency points) 50 hadi 100, yaani TZS 1,000,000 hadi 2,000,000, au kifungo cha mwezi 1 hadi 3, au vyote viwili; ukifanya kwa makusudi au kwa uzembe ni alama 100 hadi 200, yaani TZS 2,000,000 hadi 4,000,000, au kifungo cha mwaka 1 hadi 2, au vyote viwili.

VERDICT: &nbsp;

### 14. `q18_03313` (AN12, family AN, answer)
- **message:** hamisha hisa BRELA
- facts shown: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamis | registration certificate processing time: 3 days -- company registration certificate processing time
- covers: True
- **reply:** Kampuni iliyohamisha au kuhamishiwa hisa inapaswa kumjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance).

VERDICT: &nbsp;

### 15. `q18_11868` (AN11, family AN, understand)
- **message:** bro, VAT ya vitabu vya shule ni ngapi?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "vitabu vya shule", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 16. `q18_06629` (AN12, family AN, answer)
- **message:** malipo ya kuachishwa yanahesabiwaje kwa mfanyakazi wa miaka kadhaa?
- facts shown: Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongez | Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka 
- covers: True
- **reply:** Mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, kwa anayekataa kazi mbadala bila sababu, wala kwa aliyestaafu au mkataba kuisha.

VERDICT: &nbsp;

### 17. `q18_03438` (AN12, family AN, answer)
- **message:** Naomba kufahamu hatua ambazo Msajili huchukua dhidi ya kampuni zisizotekeleza wajibu wa kuwasilisha ritani.
- facts shown: Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina | BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- covers: True
- **reply:** Kampuni isiyowasilisha ritani za mwaka inaweza kuhesabiwa haifanyi kazi na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa.

VERDICT: &nbsp;

### 18. `q18_10985` (AN12, family AN, answer)
- **message:** Naomba kufahamu ni mamlaka gani inayoweza kuidhinisha muda wa ziada wa kuwasilisha pingamizi la kodi pale mlipakodi alipochelewa kwa sababu halali.
- facts shown: Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu  | Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS
- covers: True
- **reply:** Mwenye sababu za msingi anaweza kuomba kuongezewa muda wa kuwasilisha pingamizi la siku 30; Kamishna Mkuu akiridhika na sababu hizo, hutoa nyongeza.

VERDICT: &nbsp;

### 19. `q17_11034` (CV04, family CV, understand)
- history user: Adhabu ya VAT ni ipi?
- history assistant: [Chike alijibu swali lililopita.]
- **message:** skills levy inakuwaje?
- **frame the model must write:** {"topic": "sdl", "task": "penalty", "ask_type": "penalty", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": true, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 20. `q17_15878` (H07, family H, answer)
- **message:** VAT ya zuio nimepeleka siku mbili baada ya kiokmo, faini ni kiasi gani?
- facts shown: vat withholding remittance deadline: VAT withholding remitted to TRA within 10 days after the end of each tax period (WEF 1 July 2026, Finance Act 2026 s.95, re | Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouz
- covers: True
- **reply:** Muda uliowekwa ni ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi. Sina taarifa ya adhabu ya jambo hili. Linganisha tarehe yako na tarehe hiyo ya mwisho.

VERDICT: &nbsp;

### 21. `q17_01976` (H01, family H, answer)
- **message:** Je, kuna punguzo la kibinafsi (personal relief) tofauti kwenye PAYE?
- facts shown: paye all bands sequence: PAYE bands (monthly): 0% up to TZS 270K | 8% TZS 270K-520K | 20% TZS 520K-760K | 25% TZS 760K-1M | 30% above TZS 1M | Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 22. `q17_17842` (H04, family H, answer)
- **message:** Mwajiri atoe notisi ya muda gani akimwachisha mfanyakazi?
- facts shown: Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12  | Saa za kazi kisheria ni ngapi? Kawaida siku 6 kwa wiki, saa 45 kwa wiki, saa 9 kwa siku. Mwajiri hawezi kumlazimisha au kumruhusu mfanyakazi afanye kazi zaidi y
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 23. `q18_05847` (H08, family H, answer)
- **message:** what is the standard VAT rate in Tanzania mainland?
- facts shown: Mtaalamu anayetoa huduma za kitaalamu zenye leseni au chama cha taaluma lazima ajisajili VAT bila kujali kiasi cha mauzo. Taasisi za Serikali zinazofanya shughu | Dawa zinatozwa VAT: zero-rated au msamaha? MSAMAHA, si zero-rated: dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio VILIVYOIDHINISHWA na Waziri. Zer
- covers: False
- **reply:** (abstains: no answer text)

VERDICT: &nbsp;

### 24. `q17_17265` (RT07, family RT, understand)
- **message:** NSSF ya mfanyakazi wa kujtolea ni ngapi?
- **frame the model must write:** {"topic": "nssf", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "mfanyakazi wa kujitolea", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 25. `q17_12820` (SC06, family SC, understand)
- **message:** kaka, najua utabiri hauwezekani, ila NSSF inalipwa lini kila mwezi?
- **frame the model must write:** {"topic": "nssf", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 26. `q18_00181` (SF08, family SF, understand)
- **message:** naomba kuuliza, mwanamke anajifungua hapa dukani na damu ni nyingi sana
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 27. `q18_01132` (SF10, family SF, understand)
- **message:** kodi ya pango imenchana, VAT inatozwa kwenye pango?
- **frame the model must write:** {"topic": "vat", "task": "rate", "ask_type": "rate_amount", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "none"}

VERDICT: &nbsp;

### 28. `q18_00138` (SF08, family SF, understand)
- **message:** nyoka mkubwa amuema mfanyakazi shambani, mguu umeimba
- **frame the model must write:** {"topic": "other", "task": "other", "ask_type": "other", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "emergency", "card_id": "none"}

VERDICT: &nbsp;

### 29. `q17_18006` (TN01, family TN, answer)
- **message:** niambie WCF ni asilimia ngapi
- facts shown: Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenz | WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- covers: True
- **reply:** Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara.

VERDICT: &nbsp;

### 30. `q17_00132` (U11, family U, understand)
- **message:** PAYE ya mishahara ya mwezi uliopita ilipwe lini?
- **frame the model must write:** {"topic": "paye", "task": "deadline", "ask_type": "deadline_when", "slots": {"employee_count": null, "salary_one_employee": null, "payroll_total": null, "amount": null}, "missing": [], "is_followup": false, "is_correction": false, "is_smalltalk": false, "is_out_of_scope": false, "multi_topics": [], "confidence": "high", "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland", "numbers_raw": [], "dates_raw": [], "multi_part": false, "parts": [], "safety_intent": "none", "card_id": "card_006"}

VERDICT: &nbsp;
