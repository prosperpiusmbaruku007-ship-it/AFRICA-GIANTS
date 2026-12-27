# Valid-split candidates for the partial-coverage scoring overlay (2026-12-26) (ADVISOR VERDICTS RECORDED 2026-12-27; archive copy, the empty sheet is generator-checked)

**Non-sealed (the valid split).** The valid file stays byte for byte; a confirmed partial row is relabelled ONLY in a scoring overlay (covers true, the gold answer being the covered part plus one S1 line). These are the 15 candidates: `q18_09657` (the strict detector's gold-FALSE partial) and the 14 gold-FALSE rows the broad heuristic found. Per row reply **PARTIAL** (some part of the question is answered by a shown fact and another part is not: relabel in the overlay), **NOT-PARTIAL** (no shown fact answers any part: the abstain label stands) or **AMBIGUOUS**. Batches of 10.

> **ADVISOR VERDICTS RECORDED 2026-12-27:** PARTIAL (relabel to covers=true in the scoring overlay: the covered part plus one missing-part line) `q17_02122`, `q17_02123` (the 5% monthly penalty is shown, the due date is not), `q17_06152` (GN 487A is named, the wage order is not). The other 12 stay ABSTAIN (no shown fact answers any part). Overlay: `eval/controls/v21_phase0/partial_valid_overlay.json`.

## Batch 1 of 2

### 1. `q18_09657` (rule H08, topic vat)
- **Question:** books na newspapers VAT treatment ni ipi?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Julai 2026, thamani inayozuiwa inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma (Sheria ya Fedha 2026). Kiwango cha bidhaa ni 3% na cha huduma ni 6%.
- **Shown fact 2:** vat return submission deadline: VAT return for domestic (non-import) supplies is due on or before the 20th day of the month following the tax period -- same date VAT itself becomes payable
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 2. `q17_02120` (rule H01, topic nssf)
- **Question:** NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hicho kimepitwa na wakati.
- **Shown fact 2:** Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 3. `q17_02121` (rule H04, topic nssf)
- **Question:** NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe tafadhali?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hicho kimepitwa na wakati.
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 4. `q17_02122` (rule H01, topic nssf)
- **Question:** NSSF ikicheelwa kulipwa inatozwa nini na lini ilipwe?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions
- **Shown fact 2:** patent term: A Tanzanian patent's BASE term is 10 years from the filing date (Patents (Registration) Act, Cap.217, s.39(1)). The owner/licensee may apply for up to TWO separate 5-year extensions (application required 1-12 months before each expiry, and only if the invention is being 'worked' in Tanzania or a legitimate reason for not working it is proven), reaching a MAXIMUM of 20 years only if both extensions are sought and granted. A patent that lapses at year 10 with no extension application simply expires -- 20 years is NOT an automatic term.
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** PARTIAL

### 5. `q17_02123` (rule H04, topic nssf)
- **Question:** NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe naomba jibu?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** nssf penalty: NSSF late payment penalty is 5% per month of unpaid contributions
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** PARTIAL

### 6. `q17_06152` (rule H01, topic non_citizen_rules)
- **Question:** Nimeambiwa kuna amri mbili, moja ya wageni kufanya biashara na moja ya kima cha mshahara, ni namba gani ipi?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** gn487a transitional provision: Non-citizens with valid licences at 28 July 2025 may continue until licence expiry. No renewal permitted. No new licences issued for prohibited activities.
- **Shown fact 2:** Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** PARTIAL

### 7. `q18_01336` (rule H08, topic nssf)
- **Question:** NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** NSSF likizo ya uzazi (maternity benefit): mfanyakazi analipwa 100% ya mshahara wakati wa likizo ya uzazi.
- **Shown fact 2:** pensionable age: 60 years
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 8. `q18_10555` (rule H08, topic business_licence_levies)
- **Question:** Nimechelewa kuhuisha leseni kwa sababu ya ugonjwa, ni nani anaweza kupunguza adhabu na kwa msingi gani?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.
- **Shown fact 2:** Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 9. `q18_10556` (rule AN13, topic business_licence_levies)
- **Question:** Nimechelewa kuhuisha leseni kwa sababu ya ugonjwa, ni nani anaweza kupunguza adhabu na kwa msingi gani?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **Shown fact 2:** Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **Shown fact 3:** gn487a prohibited activity 12: Prohibited activity 12: Clearing and forwarding services
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 10. `q18_10990` (rule H08, topic company_registration)
- **Question:** Kampuni yetu ya mawasiliano ilifutwa BRELA kwa sababu ya ritani, tunaweza kuirejesha wapi au kwa nani?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- **Shown fact 2:** BRELA fees hedge: BRELA registration and filing fees change periodically via ministerial order. Training pairs must direct users to brela.go.tz or the ORS portal for current fees rather than stating specific TZS amounts. The annual return filing fee has been approximately TZS 22,000 but this must be verified before quoting in any business context.
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

## Batch 2 of 2

### 11. `q18_11263` (rule H08, topic tax_administration)
- **Question:** Naomba kufahamu muda wa kuhifadhi kumbukumbu za biashara kwa madhumuni ya kodi pamoja na eneo zinapopaswa kuhifadhiwa.
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).
- **Shown fact 2:** Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 12. `q18_11267` (rule H08, topic tax_administration)
- **Question:** Niko na maboksi ya risiti za duka zangu za zamani nyumbani, nizichome lini au nizitunze wapi?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- **Shown fact 2:** commissioner objection deadline: TRA Commissioner must determine an objection within 6 months from date of admission — NOT 90 days
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 13. `q18_11288` (rule H08, topic sdl)
- **Question:** Payslip za wafanyakazi wangu zinaonyesha makato ya NSSF na PAYE, SDL inalipwa na nani na inatoka wapi?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
- **Shown fact 2:** Nalipa SDL kwa fomu gani? Jina la fomu halijathibitishwa: ritani ya SDL inawasilishwa TRA kupitia IDRAS na malipo kwa Kamishna kufikia tarehe 7. ITX 300.01.E ni ya mwongozo wa zamani, si uhakika. Thibitisha na TRA.
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 14. `q18_11352` (rule H08, topic employment_terms)
- **Question:** Naomba kufahamu kiwango cha fidia kinacholipwa mfanyakazi aliyefukuzwa kwa kukosa sababu inayokubalika na pia kwa kutofuata hatua sahihi.
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
- **Shown fact 2:** Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

### 15. `q19_01666` (rule H08, topic employment_terms)
- **Question:** sikuridhika na tuzo ya usuluhishi, napeleka ombi la mapitio wapi na lini?
- **Gold label:** ABSTAIN (`covers = false`)
- **Shown fact 1:** Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Shown fact 2:** Mwajiri anayepunguza wafanyakazi kwa sababu ya mahitaji ya biashara anapaswa: kutoa taarifa mapema iwezekanavyo, kutoa taarifa zote muhimu, na kushauriana kuhusu sababu, njia za kuepuka au kupunguza idadi, njia ya kuchagua wa kupunguzwa, wakati wa kupunguza, na malipo ya severance. Mashauriano yanafanywa na chama cha wafanyakazi kinachotambuliwa, chama kilichosajiliwa chenye wanachama, na wafanyakazi wasio na chama.
- v20's prediction: `{"covers": false, "answer": ""}`
- **Founder verdict:** ABSTAIN

