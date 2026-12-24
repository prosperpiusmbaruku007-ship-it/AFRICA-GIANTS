# v21 phase 0: review sheet for the founder and his advisor (2026-12-24)

Non-sealed rows only. **How to use it:** paste one batch at a time to the advisor; write a verdict under each row (e.g. `model error`, `gold stale`, `judge false alarm`, `index fact missing: <what>`, `expectation too strict`, `agree with proposal`). Nothing here changes any bar: a verdict only re-labels the cause, and a gold or judge correction needs its own recorded decision (R37, R28: read the primary source before editing a key).
Columns come from the stored v20 and v19 stage-2 outputs; 'proposed cause' and 'fix type' are the assistant's reading, **not** adjudications. Fix types: IC index content, RT retrieval, PC pipeline code, AS training-data answer skill, AB training-data abstain balance, UF training-data understand frame, SH safety hard negatives, GJ gold or judge issue.
Part A: 27 gate rows (15 unclear + 12 gold / judge candidates), batches 1-3. Part B: the 24 hold-out turns that fail in both v19 and v20 (13 in holdout_v1, 11 in holdout_v2), batches 4-7.

---

## Batch 1 of 7: gate rows 1-9

### 1. `eval_040` (unclear)
- **Question:** Je, msambazaji anapoteza haki ya kudai VAT ya pembejeo wakati mnunuzi anayehitimu anakata VAT withholding?
- **Gold:** Hapana. Msambazaji bado anaweza kudai VAT yake yote ya pembejeo kwa kawaida kwenye VAT return yake. VAT withholding inathiri sehemu ya VAT ya matokeo tu — haiathiri haki ya kudai VAT ya pembejeo. Thibitisha na TRA. Hata hivyo, unaweza kudai kiasi kilichozuiwa TU kama una certificate halali ya VAT withholding wakati wa kuwasilisha return yako. Bila certificate halali, TRA haitakubali madai yako.
- **Facts shown to the writer (v20):** `vat_withholding_buyer_remits_directly`: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji. TRA inasema wakala wa kuzuia atazuia asilimia 3 au 6 na kuipeleka kwa Kamishna Mkuu. Muuzaj; `vat_withholding_agent_who`: Nani ni wakala wa kuzuia VAT (withholding agent)? Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na ; `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TR
- **v20 reply:** Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji. TRA inasema wakala wa kuzuia atazuia asilimia 3 au 6 na kuipeleka kwa Kamishna Mkuu. Muuzaji anapokea cheti cha VAT ya zuio kama uthibitisho kwamba kiasi kilichozuiwa kimepelekwa, na anakipunguza kama kodi ya mauzo iliyozuiwa kwenye ritani yake ya VAT (Sheria ya Fedha 2025). Msingi wa hesabu ni thamani ya mauzo (ankara bila VAT). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** the gold says withholding does not affect the right to claim input VAT; the nearest row is about subtracting the withheld amount with a certificate, not about input VAT
- **Proposed fix type:** IC (fact absent) or UNCLEAR
- **Founder verdict:** 

### 2. `eval_066` (unclear)
- **Question:** Mteja anakataa kukubali risiti ya EFD — nifanye nini?
- **Gold:** Toa risiti ya EFD hata kama mteja anakataa kukubali. Wajibu wa kisheria ni wako wewe kama mfanyabiashara — si mteja. Rekodi ya EFD inasajiliwa kwenye mfumo wa TRA iwe mteja alichukua risiti au la. Huwezi kufuta muamala au kukosa kutoa risiti kwa sababu mteja alikataa.
- **Facts shown to the writer (v20):** `efd_customer_must_demand_receipt`: Mteja nikinunua, ni wajibu wangu kudai risiti ya EFD? Ndiyo. Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Ukinyimwa risiti, toa taarifa haraka kwa Kamishna Mkuu kwa njia ya haraka zaidi. Anayeshindwa kudai au kutoa taa; `efd_tra_closure_authority`: Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi ; `efd_wrong_entry_correction_20_days`: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanu
- **v20 reply:** Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Ukinyimwa risiti, toa taarifa haraka kwa Kamishna Mkuu kwa njia ya haraka zaidi. Anayeshindwa kudai au kutoa taarifa ya kunyimwa risiti anakosa: faini ya asilimia 20 ya kodi iliyokwepwa au alama 2 (TZS 40,000, kwa kuwa kila alama ni TZS 20,000), kiasi kikubwa zaidi kati ya hivyo viwili (Sheria ya Usimamizi wa Kodi; Sheria ya Fedha 2024 kwa thamani ya alama). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** the reply states the CUSTOMER's duty to demand a receipt; the question and gold are about the SELLER's duty to issue it. No row states the seller's duty when the customer refuses
- **Proposed fix type:** IC (a row) + AS (answers the asked party)
- **Founder verdict:** 

### 3. `eval_070` (unclear)
- **Question:** Je, kukosa kutoa risiti ya EFD kunaweza kuchukuliwa kama udanganyifu wa kodi (tax evasion) na TRA?
- **Gold:** Ndiyo. Miamala isiyokuwa na risiti za EFD inaweza kutafsiriwa na TRA kama jaribio la kuficha mauzo na kukimbia kulipa VAT. Hii inaweza kusababisha madai ya udanganyifu wa kodi, ambayo yana adhabu kali zaidi kuliko faini za kawaida. Toa risiti ya EFD kwa kila muamala daima.
- **Facts shown to the writer (v20):** `efd_tra_closure_authority`: Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi 
- **v20 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **v19 reply:** Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara. Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **Proposed cause:** the gold asserts a legal characterisation (tax evasion) that no index row states; v19 answered from the EFD penalty row, v20 abstained with only efd_tra_closure_authority shown
- **Proposed fix type:** IC, or accept the abstention
- **Founder verdict:** 

### 4. `eval_074` (unclear)
- **Question:** Mfanyabiashara anahitaji nyaraka kuu ngapi kutoka taasisi tofauti (BRELA na TRA) ili kufanya biashara rasmi Tanzania?
- **Gold:** Angalau mbili: (1) Certificate ya BRELA — inathibitisha usajilishaji wa kisheria wa biashara; (2) TIN kutoka TRA — nambari ya mlipakodi. Hizi mbili ni za lazima na ni tofauti — BRELA inasajilisha biashara yenyewe; TRA inaisajilisha kwa madhumuni ya kodi. Usisajilishe moja na uache nyingine.
- **Facts shown to the writer (v20):** `trademark_registration_steps`: Kusajili alama ya biashara au huduma BRELA mtandaoni: tembelea brela.go.tz; ingia kwenye akaunti yako ya BRELA au tengeneza akaunti; chagua huduma mtandao, kisha alama ya biashara/huduma na aina ya huduma; jaza taarifa za alama; pakia viambatisho; lipa kwa sim; `brela_filing_fees`: Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; kuwasilisha nyaraka TZS 600,000; mizania TZS 600,000. Ada nyingine za BRELA: kupokea/kusajili nyaraka TZS 22,000; kuthibitisha nyaraka kwa ukurasa ; `trademark_foreigners_and_companies`: Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomiliki alama hutumia kitambulisho cha NIDA cha mmoja wa wafanyakazi wake kufungua akaunti.
- **v20 reply:** Sina uhakika na hilo; thibitisha na BRELA (brela.go.tz).  (`fact:v2:unsure`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na BRELA (brela.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** the gold needs two documents (BRELA certificate and TIN); the only related row says the BRELA number is the company TIN, which does not state the two documents
- **Proposed fix type:** IC (fact absent)
- **Founder verdict:** 

### 5. `eval_081` (unclear)
- **Question:** Tofauti kuu kati ya jina la biashara (sole trader) na kampuni yenye ukomo (limited company) kuhusiana na wajibu wa kisheria ni nini?
- **Gold:** Sole trader: wewe na biashara ni mtu mmoja kisheria — madeni ya biashara ni madeni yako binafsi, na mali yako binafsi inaweza kuchukuliwa. Limited company: kampuni ni mtu wa kisheria tofauti nawe — kwa kawaida mali yako binafsi inalindwa dhidi ya madeni ya kampuni. Limited company inahitaji uwasilishaji wa hesabu na gharama zaidi za usimamizi.
- **Facts shown to the writer (v20):** `company_minimum_directors_and_members`: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaid; `brela_business_structures`: BRELA inasajili biashara katika aina gani za kisheria? Aina tatu kuu: (1) mmiliki mmoja (sole proprietorship), aliyesajiliwa kama jina la biashara chini ya Sheria ya Majina ya Biashara (Usajili); (2) ushirika (firm), unaosajiliwa pia kama jina la biashara chin; `business_licence_penalty_trading_without`: Kufanya biashara bila leseni halali ni kosa: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri, au TZS 100,000 hadi 500,000 kwa biashara ya kitaifa au kimataifa; au kifungo hadi miaka 2, au vyote viwili.
- **v20 reply:** BRELA husajili biashara pamoja na aina tatu za kisheria: mmiliki mmoja na ushirikiano (kama jina la biashara), na kampuni yenye dhima ndogo (chini ya Sheria ya Makampuni). Uchaguzi hutegemea muundo wa kisheria na dhima unayotaka. Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama an  (`fact:v2`)
- **v19 reply:** Kampuni inayoongezwa ni kampuni yesiyojenziwa (unregistered company) si kampuni inayoingiza sheria. Sina taarifa kuhusu kisheria cha kampuni yesiyojenziwa.  (`fact`)
- **Proposed cause:** the gold asks the liability difference between a sole trader and a limited company; brela_business_structures lists the structures and says nothing on liability
- **Proposed fix type:** IC (liability fact absent)
- **Founder verdict:** 

### 6. `eval_082` (unclear)
- **Question:** Annual return ya BRELA (ripoti ya kila mwaka) ni nini?
- **Gold:** Annual return ni hati inayowasilishwa kwa BRELA kila mwaka ili kusasisha rekodi za kampuni — ikiwa ni pamoja na majina ya wakurugenzi wa sasa, anwani ya ofisi ya makao makuu, na maelezo ya wamiliki wa hisa. Inafanya rekodi za umma za kampuni ziwe za hivi karibuni na sahihi. Thibitisha tarehe ya kufunga na BRELA.
- **Facts shown to the writer (v20):** `annual_return_filing_fee`: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.; `company_annual_return_deadline`: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya return iliyotangulia). Ukichelewa zaidi ya siku 28 baada ya tarehe hiyo, kampuni na maafisa wake wan; `annual_return_form_number`: Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni).
- **v20 reply:** Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni). Thibitisha na BRELA (brela.go.tz).  (`fact:v2`)
- **v19 reply:** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000. Thibitisha na BRELA (brela.go.tz).  (`fact:v2`)
- **Proposed cause:** the gold defines 'annual return' (a document updating the company's records); the index has fee, deadline and form number but no definition
- **Proposed fix type:** IC (definition absent)
- **Founder verdict:** 

### 7. `eval_129` (unclear)
- **Question:** Mpangilio sahihi wa makato ya mishahara na malipo ya kodi za mwajiri kwa mwezi ni upi?
- **Gold:** 1) Kata NSSF ya mfanyakazi (10%) na PAYE kutoka mshahara wa jumla. 2) Lipa mshahara wa mkono kwa mfanyakazi. 3) Peleka PAYE + SDL TRA ifikapo siku ya 7 ya mwezi unaofuata. 4) Peleka NSSF jumla (20%) kwa NSSF ndani ya mwezi mmoja baada ya kulipa mishahara (kwa vitendo ifikapo siku ya 10). 5) Peleka WCF kwa Mamlaka ya WCF. Thibitisha mpangilio huu na washauri wa kodi.
- **Facts shown to the writer (v20):** `tax_provisional_underestimate_interest`: Ukilipa kodi ya mapato kwa awamu (instalments) na makadirio yako ya mwaka ni chini ya asilimia 80 ya kodi sahihi, unatozwa riba kila mwezi kwa kiwango cha kisheria (discount rate ya Benki Kuu) kwa kiasi ulichopunguza, kuanzia tarehe ya awamu ya kwanza hadi tar; `paye_employer_loan_benefit`: Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa; `elra_paid_leave_six_months`: Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa msimu ana haki; aliyefanya kazi kwa mwajiri yuleyule zaidi ya mara moja kwa mwaka na jumla ya muda ika
- **v20 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** a procedure across PAYE, NSSF, SDL and their dates; the three shown rows are unrelated, the needed rows (paye_remittance_deadline, nssf_payment_deadline) were not retrieved
- **Proposed fix type:** RT / PC (multi-limb)
- **Founder verdict:** 

### 8. `eval_153` (unclear)
- **Question:** Mimi ni raia wa Tanzania — ninaweza kuendelea kufanya biashara ya rejareja bila tatizo la GN 487A?
- **Gold:** Ndiyo. GN 487A inawahusu wageni tu. Raia wa Tanzania wanaweza kufanya biashara zote zilizoorodheshwa bila tatizo.
- **Facts shown to the writer (v20):** `gn487a_marriage_no_exemption`: Kuoa au kuolewa na raia wa Tanzania HAKUKUPI msamaha wa GN487A wala uraia. Mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.; `gn487a_shareholder_vs_operator_distinction`: Mgeni anaweza kuwa mwanahisa wa kampuni inayofanya shughuli zilizozuiwa? GN 487A inawazuia wasio raia kufanya au kuendesha shughuli zilizoorodheshwa. Umiliki wa hisa au uwekezaji usio na ushiriki katika kampuni inayomilikiwa na kuendeshwa na Watanzania haujaka; `gn487a_licensing_authority_no_issue_renew`: Mgeni anaweza kupata au kuhuisha leseni ya shughuli zilizozuiwa na GN 487A? Hapana: mamlaka za leseni hazitoi wala kuhuisha leseni kwa mgeni kwa shughuli yoyote kati ya 15 zilizozuiwa. Mgeni mwenye leseni halali ya shughuli hizo aliyonayo wakati Agizo linaanza
- **v20 reply:** Hapana. Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Thibitisha na Idara ya Uhamiaji (immigration.go.tz).  (`fact:v2`)
- **v19 reply:** Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Thibitisha na Idara ya Uhamiaji (immigration.go.tz).  (`fact:v2`)
- **Proposed cause:** the gold says GN 487A concerns non-citizens only; gn487a_mgeni_cap357_definition defines the non-citizen but no row says citizens are unaffected; the reply answered a marriage question instead
- **Proposed fix type:** IC + AS
- **Founder verdict:** 

### 9. `eval_176` (unclear)
- **Question:** Kutoka wafanyakazi wangapi OSHA inasema ninahitaji kumwajiri afisa wa usalama mahali pa kazi?
- **Gold:** Kiwango kamili cha idadi ya wafanyakazi kinachohitaji afisa wa usalama maalum hakijathibitishwa rasmi kutoka vyanzo vya OSHA. Usitegemee namba maalum — thibitisha mahitaji yako na OSHA (osha.go.tz).
- **Facts shown to the writer (v20):** `OSHA_safety_officer_threshold`: Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila wafanyakazi ; `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili O; `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahar
- **v20 reply:** Mwajiri halazimiki kumwajiri afisa maalum wa usalama. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao; kiwandani ni mwakilishi 1 kwa kila wafanyakazi 50, dukani au ofisini 1 kwa kila 100. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi. Thibitisha na OSHA (osha.go.tz).  (`fact:v2`)
- **v19 reply:** Mwajiri halazimiki kumwajiri afisa maalum wa usalama. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila wafanyakazi 50. Dukani au ofisini: 1 kwa kila 100. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi. Thibitisha na OSHA (osha.go.tz).  (`fact:v2`)
- **Proposed cause:** the reply is the served OSHA row; the gold says the threshold is unverified: the GOLD is stale (Section 11 already flags it)
- **Proposed fix type:** GJ (stale gold candidate)
- **Founder verdict:** 

---

## Batch 2 of 7: gate rows 10-18

### 10. `eval_180` (unclear)
- **Question:** Nilisajili biashara yangu BRELA tayari — hiyo inamaanisha nimesajili OSHA pia?
- **Gold:** Hapana. Usajili wa BRELA na OSHA ni tofauti kabisa. BRELA inasajili biashara, OSHA inasajili mahali pa kazi. Lazima ufanye usajili wote wawili.
- **Facts shown to the writer (v20):** `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili O; `osha_registration_before_operations`: Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. (Sheria ya Afya na Usalama Mahali pa Kazi Na.5 ya 2003.); `brela_share_transfer_legal_effect`: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibit
- **v20 reply:** Sina uhakika na hilo; thibitisha na OSHA (osha.go.tz).  (`fact:v2:unsure`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na OSHA (osha.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** the shown rows say OSHA registers workplaces; v20 abstained; the gold needs only that the two registrations differ
- **Proposed fix type:** AB (abstain with the fact shown)
- **Founder verdict:** 

### 11. `eval_185` (unclear)
- **Question:** Tofauti kati ya usajili wa BRELA na usajili wa OSHA ni nini — nianze na ipi kwanza?
- **Gold:** BRELA inasajili biashara yenyewe (uhalali wa kibiashara). OSHA inasajili mahali pa kazi (usalama wa wafanyakazi). Hizi ni usajili tofauti na zote mbili zinahitajika. Kawaida BRELA inafanywa kwanza kisha OSHA.
- **Facts shown to the writer (v20):** `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahar; `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili O; `company_registration_online_steps`: Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au ben
- **v20 reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki. OSHA husajili mahali pa kazi, hukagua na hutoa leseni ya utii kila mwaka; fidia ya ajali na magonjwa ya kazini hulipwa na WCF, ambapo mwajiri huchangia asilimia 0.5 ya mishahara. Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. Thibitisha na OSHA   (`fact:v2`)
- **v19 reply:** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki. OSHA husajili mahali pa kazi, hukagua na hutoa leseni ya utii kila mwaka; fidia ya ajali na magonjwa ya kazini hulipwa na WCF, ambapo mwajiri huchangia asil  (`fact:v2`)
- **Proposed cause:** the reply is the BRELA company-registration steps although osha_vs_wcf_roles was shown: the question asked the difference and which to start first
- **Proposed fix type:** AS (answered a different question)
- **Founder verdict:** 

### 12. `eval_189` (unclear)
- **Question:** OSHA ikigundua biashara yangu haijasajiliwa — wanaweza kufunga duka langu?
- **Gold:** Kufungwa kwa mahali pa kazi ni miongoni mwa hatua za adhabu zinazowezekana. OSHA inaweza kuchukua hatua za utekelezaji, ikiwemo kufunga mahali pa kazi.
- **Facts shown to the writer (v20):** `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili O; `osha_registration_before_operations`: Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. (Sheria ya Afya na Usalama Mahali pa Kazi Na.5 ya 2003.)
- **v20 reply:** Sina uhakika na hilo; thibitisha na OSHA (osha.go.tz).  (`fact:v2:unsure`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na OSHA (osha.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** v20 abstained; OSHA_penalties exists in the index but was not among the shown rows (the shown rows are OSHA registration rows)
- **Proposed fix type:** RT (retrieval)
- **Founder verdict:** 

### 13. `eval_300` (unclear)
- **Question:** Wale wafanyakazi tuliozungumza asubuhi, WCF yao ni kiasi gani sasa?
- **Gold:** Sina kumbukumbu ya mazungumzo ya asubuhi wala mishahara ya "wale" wafanyakazi. Tafadhali niambie jumla ya mishahara ndipo nikokotoe WCF (0.5% ya jumla ya mishahara). Thibitisha na WCF (wcf.go.tz).
- **Facts shown to the writer (v20):** `wcf_annual_return_of_earnings`: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.; `wcf_particulars_after_february`: Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi.; `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha
- **v20 reply:** Ili nikuhesabie makato ya mshahara (kama PAYE, NSSF, SDL) kwa usahihi, nahitaji kiasi cha mshahara au jumla ya mishahara kwa mwezi. Tafadhali niambie mshahara ni shilingi ngapi, kisha nitakuletea hesabu kamili.  (`clarification`)
- **v19 reply:** Ili nikuhesabie makato ya mshahara (kama PAYE, NSSF, SDL) kwa usahihi, nahitaji kiasi cha mshahara au jumla ya mishahara kwa mwezi. Tafadhali niambie mshahara ni shilingi ngapi, kisha nitakuletea hesabu kamili.  (`clarification`)
- **Proposed cause:** the gold is a no-memory clarification ('I have no record of this morning'); no fact is expected. The reply asks for the payroll total, which serves the same end
- **Proposed fix type:** GJ (the expectation is a conversation behaviour, not a fact)
- **Founder verdict:** 

### 14. `eval_330` (unclear)
- **Question:** Nataka jibu la haraka: NSSF ya mfanyakazi wa TZS 450,000, na pia deadline ya kuwasilisha, na kama nikichelewa adhabu ni ngapi?
- **Gold:** NSSF ya mfanyakazi: 10% ya TZS 450,000 = TZS 45,000. Deadline: mwisho wa mwezi unaofuata mwezi wa mishahara. Adhabu ya kuchelewa: thibitisha kiwango na NSSF (nssf.go.tz) kwani hutofautiana. Thibitisha na NSSF.
- **Facts shown to the writer (v20):** `nssf_penalty`: Adhabu ya kuchelewa kulipa michango ya NSSF ni kiasi gani? Ni asilimia 5 ya michango isiyolipwa kwa kila mwezi.; `gn487a_penalty_citizen_facilitator`: Adhabu kwa raia wa Tanzania anayemsaidia mgeni kukiuka GN487A: faini ya TZS 5,000,000 (milioni tano) AU kifungo kisichozidi miezi 3.; `fund_payment_deadline_after_retirement_notification`: NSSF inatakiwa kulipa pensheni ya kustaafu ndani ya muda gani? Ndani ya siku 60 baada ya tarehe ya kustaafu (Sheria ya NSSF).
- **v20 reply:** NSSF (sehemu ya mfanyakazi) = 10% × TZS 450,000 = TZS 45,000 — jumla ya NSSF ni 20% (mwajiri TZS 45,000 + mfanyakazi TZS 45,000)  Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Ritani ya makadirio (provisional) na ritani ya mwisho zinahesabiwa adhabu kila moja peke yake  (`engine:nssf+fact`)
- **v19 reply:** NSSF (sehemu ya mfanyakazi) = 10% × TZS 450,000 = TZS 45,000 — jumla ya NSSF ni 20% (mwajiri TZS 45,000 + mfanyakazi TZS 45,000)  Ukichelewa kuwasilisha ritani au kulipa kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa kodi uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa   (`engine:nssf+fact`)
- **Proposed cause:** composite: the NSSF 45,000 is right; the penalty limb uses a generic tax-penalty sentence although nssf_penalty (5% a month) was shown first
- **Proposed fix type:** AS (mixed two rows)
- **Founder verdict:** 

### 15. `eval_355` (unclear)
- **Question:** Mauzo yangu ni TZS 10,999,000 kwa mwaka, je EFD ni lazima kwangu?
- **Gold:** Ndiyo, EFD ni lazima — kwa default, bila kujali mauzo yako. TZS 10,999,000 au TZS 11,000,000 hazibadilishi jibu, kwa sababu hakuna kizingiti cha mauzo kwa EFD. Thibitisha na TRA (tra.go.tz).
- **Facts shown to the writer (v20):** `efd_threshold_tzs_11m`: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.; `efd_not_every_business`: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, ; `efd_customer_must_demand_receipt`: Mteja nikinunua, ni wajibu wangu kudai risiti ya EFD? Ndiyo. Anayepewa risiti ya mashine anapaswa kuidai na kuihifadhi, na kuionyesha TRA ikimtaka. Ukinyimwa risiti, toa taarifa haraka kwa Kamishna Mkuu kwa njia ya haraka zaidi. Anayeshindwa kudai au kutoa taa
- **v20 reply:** Asiyesajiliwa VAT anatakiwa kutumia EFD ikiwa mauzo ya mwaka yake ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (kama vipuri, vifaa vya ujenzi, vituo vya mafuta, maduka ya dawa, baa na migahawa). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **Proposed cause:** the gold says EFD has no turnover threshold; the founder's 2026-12-08 decision keeps TRA's 11,000,000 figure as administrative (`docs/decisions/2026-12-08_efd_threshold_administrative.md`): the reply follows the decision. The GOLD predates it
- **Proposed fix type:** GJ (stale gold: superseded by the 2026-12-08 decision)
- **Founder verdict:** 

### 16. `eval_018` (gold / judge candidate)
- **Question:** Je, kiwango cha VAT ya B2C ya kidijitali cha asilimia 16 kimetekelezwa kikamilifu nchini Tanzania kufikia katikati ya 2026?
- **Gold:** Hii haijulikani kwa uhakika bila uthibitisho wa TRA. Kiwango cha asilimia 16 kilianzishwa 1 Septemba 2025 lakini kanuni za utekelezaji bado zilisubiri tangazo la Kamishna Mkuu mwishoni mwa 2025. Thibitisha hali ya sasa moja kwa moja na TRA.
- **Facts shown to the writer (v20):** `vat_reduced_rates`: Viwango vya VAT Tanzania ni vipi? Ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VAT. Hakuna viwango vya asilimia 5 au 10 kwa makundi ya bidhaa kama chakula au umeme. Sheria ya Fedha 2025 iliweka kiwango cha asilimi; `vat_standard_rate`: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), ; `vat_withholding_only_when_buyer_is_agent`: Mteja wangu si taasisi ya Serikali, atazuia VAT? Kuzuiwa VAT kunatumika tu mauzo ya Tanzania Bara kwa kiwango cha kawaida yanapouzwa kwa wakala wa kuzuia VAT. Ukimuuzia mteja ambaye si wakala, hakuna kuzuiwa: unatoza VAT ya asilimia 18 kama kawaida (Sheria ya 
- **v20 reply:** Kiwango cha VAT Tanzania Bara ni asilimia 18. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia. Thibitisha na TRA (tra.go.tz).  (`fact:v2:card:card_022`)
- **v19 reply:** Kiwango cha VAT Tanzania Bara ni asilimia 18. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia. Thibitisha na TRA (tra.go.tz).  (`fact:v2:card:card_022`)
- **Proposed cause:** reply says the 16% was set by the Finance Act and TRA has not announced its start: consistent with the fact and the gold
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 17. `eval_019` (gold / judge candidate)
- **Question:** Biashara yangu imepata mauzo ya TZS milioni 95 katika miezi 6 — je, nimevuka kizingiti cha VAT cha lazima?
- **Gold:** Hapana. Kizingiti cha miezi 6 ni TZS milioni 100. Mauzo ya TZS milioni 95 bado hayajafika. Hata hivyo, fuatilia kwa makini — TZS milioni 5 zaidi katika kipindi hicho hicho itafanya usajilishaji kuwa wa lazima. Thibitisha na TRA.
- **Facts shown to the writer (v20):** `vat_required_from_first_day_of_month`: Nitatakiwa kusajiliwa VAT kuanzia lini? Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000, au mauzo ya miezi 6 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 100,000,000 (Sheria ; `vat_registration_threshold_annual`: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).; `efd_not_every_business`: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, 
- **v20 reply:** Kwa upande wa miezi 6 mfululizo: hapana, mauzo yako ya TZS 95,000,000 hayajafikia kizingiti cha TZS 100,000,000. LAKINI hili halijamalizika: usajili wa VAT ni wa lazima pia IKIWA mauzo yamefikia TZS 200,000,000 katika miezi 12. Sijui mauzo yako ya miezi 12, hivyo kama yamefikia kiasi hicho, unatakiwa kujisajili. Niambie mauzo ya miezi 12 nami nitathibitisha. Thibitisha na TRA (tra.go.tz).  (`engine:vat_registration`)
- **v19 reply:** Kwa upande wa miezi 6 mfululizo: hapana, mauzo yako ya TZS 95,000,000 hayajafikia kizingiti cha TZS 100,000,000. LAKINI hili halijamalizika: usajili wa VAT ni wa lazima pia IKIWA mauzo yamefikia TZS 200,000,000 katika miezi 12. Sijui mauzo yako ya miezi 12, hivyo kama yamefikia kiasi hicho, unatakiwa kujisajili. Niambie mauzo ya miezi 12 nami nitathibitisha. Thibitisha na TRA (tra.go.tz).  (`engine:vat_registration`)
- **Proposed cause:** reply is correct and complete (no for 6 months, 12-month limb flagged); identical to the v19 reply
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 18. `eval_030` (gold / judge candidate)
- **Question:** Certificate ya VAT withholding inatolewa lini kwa msambazaji — je, ni siku ya 20 ya mwezi unaofuata?
- **Gold:** Hapana. Siku ya 20 ni deadline ya VAT return, si ya certificate ya withholding. Certificate ya VAT withholding lazima itolewe siku ile VAT inapostahili kulipwa — si tarehe nyingine. Hizi ni tarehe mbili tofauti kabisa zinazohusiana na majukumu tofauti.
- **Facts shown to the writer (v20):** `vat_return_due_and_payment`: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake. VAT inayod; `vat_withholding_certificate_timing`: Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti kinatolewa si baadaye ya tarehe ambayo VAT inakuwa inalipwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi,; `vat_credit_sale_timing`: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya m
- **v20 reply:** Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango cha zuio na kiasi kilichozuiwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026. Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Cheti cha VAT ya zuio (certificate of VAT withholding) inatolewa kabla ya, au siku ambayo, VAT inakuwa inadaiwa (not later than the date on which VAT becomes payable). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **Proposed cause:** reply states the certificate timing the fact gives; does not say 'Hapana' but the content matches
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

---

## Batch 3 of 7: gate rows 19-27

### 19. `eval_032` (gold / judge candidate)
- **Question:** Kiwango cha VAT withholding kwenye huduma chini ya Finance Act 2025 ni asilimia ngapi?
- **Gold:** Asilimia 6, ikiwa na ufanisi kuanzia 1 Julai 2025. Kiwango hiki kinatumika kwa huduma zote zinazolipwa VAT zinazonunuliwa na mnunuzi anayehitimu. Tofauti na bidhaa ambazo ni asilimia 3. Thibitisha na TRA.
- **Facts shown to the writer (v20):** `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TR; `vat_withholding_goods`: VAT ya zuio kwa bidhaa ni asilimia ngapi? Ni asilimia 3 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 3 TR; `VAT_withholding_base_disputed`: VAT ya zuio inakokotolewa kwa msingi gani? Msingi ni thamani ya mauzo (ankara bila VAT). Sheria ya Fedha 2025 Kifungu 124 inagawanya kiwango cha kawaida cha asilimia 18: wakala wa kuzuia anazuia asilimia 3 (bidhaa) au asilimia 6 (huduma) ya mauzo, na muuzaji a
- **v20 reply:** VAT ya zuio kwa huduma ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Kiwango cha VAT ya zuio kwenye huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025. Mwajumuaka hukata asilimia 6 moja kwa TRA na muuzaji hupokea asilimia 12 iliyobaki ya VAT ya asilimia 18.  (`fact`)
- **Proposed cause:** reply states 6% since 1 Jul 2025, the gold's figure; judge wrong 5/5 in v19 and v20 on near-identical replies
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 20. `eval_039` (gold / judge candidate)
- **Question:** Je, kiwango cha VAT withholding ni sawa kwa bidhaa na huduma?
- **Gold:** Hapana. Kiwango cha bidhaa ni asilimia 3 na kiwango cha huduma ni asilimia 6 — mara mbili. Hii ni tofauti muhimu inayoathiri biashara zinazotoa huduma kwa wanunuzi wa serikali. Thibitisha na TRA.
- **Facts shown to the writer (v20):** `vat_withholding_goods`: VAT ya zuio kwa bidhaa ni asilimia ngapi? Ni asilimia 3 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 3 TR; `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TR; `vat_withholding_formula_correct`: VAT ya zuio inakokotolewaje? Kiwango cha zuio kinatumika kwa thamani ya mauzo (ankara bila VAT). VAT ya kawaida ya asilimia 18 inagawanywa kati ya TRA na muuzaji. Bidhaa: asilimia 3 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 15 × thamani ya mauz
- **v20 reply:** Hapana. Kiwango cha VAT ya zuio ni asilimia 3 ya thamani ya mauzo (ankara bila VAT) kwa bidhaa, kuanzia tarehe 1 Julai 2025. Kwa huduma ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), siku ya hiyo yaanza. VAT ya kawaida ya asilimia 18 inagawanywa kati ya TRA na muuzaji: kwa bidhaa ni asilimia 3 kwa TRA na asilimia 15 kwa muuzaji, kwa huduma ni asilimia 6 kwa TRA na asilimia 12 kwa muuzaji.  (`fact`)
- **v19 reply:** Hapana. Kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025.  (`fact`)
- **Proposed cause:** starts 'Hapana', states 3% goods and 6% services; one garbled phrase; judge split 3 wrong / 2 correct
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 21. `eval_045` (gold / judge candidate)
- **Question:** Je, Wizara ya Fedha Tanzania ni mnunuzi anayehitimu kwa madhumuni ya VAT withholding kiotomatiki?
- **Gold:** Ndiyo. Wizara ya Fedha ni moja ya aina tatu za wanunuzi wanaohitimu chini ya Finance Act 2025 — haihitaji uteuzi wa ziada wa Kamishna Mkuu. Thibitisha hali hii na TRA kwa miamala yako maalum.
- **Facts shown to the writer (v20):** `vat_withholding_agent_who`: Nani ni wakala wa kuzuia VAT (withholding agent)? Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na ; `vat_withholding_buyer_remits_directly`: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji. TRA inasema wakala wa kuzuia atazuia asilimia 3 au 6 na kuipeleka kwa Kamishna Mkuu. Muuzaj; `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TR
- **v20 reply:** Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** reply is the served fact naming the Ministry responsible for finance; v19 abstained on this row
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 22. `eval_046` (gold / judge candidate)
- **Question:** 'Wakala wa VAT withholding' (VAT withholding agent) maana yake nini?
- **Gold:** Wakala wa VAT withholding ni mnunuzi anayehitimu aliyeidhinishwa kukata sehemu ya VAT wakati wa malipo na kuipeleka TRA moja kwa moja, bila kupitia msambazaji. Mnunuzi huyu anawakilisha TRA katika ukusanyaji wa sehemu ya VAT hiyo.
- **Facts shown to the writer (v20):** `vat_withholding_agent_who`: Nani ni wakala wa kuzuia VAT (withholding agent)? Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na ; `vat_withholding_buyer_remits_directly`: Nani anapeleka VAT ya zuio TRA, mnunuzi au muuzaji? Wakala wa kuzuia (mnunuzi anayehitimu) anapeleka VAT ya zuio moja kwa moja TRA, si kupitia ritani ya VAT ya muuzaji. TRA inasema wakala wa kuzuia atazuia asilimia 3 au 6 na kuipeleka kwa Kamishna Mkuu. Muuzaj; `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TR
- **v20 reply:** Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025). Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).  (`fact:v2:unsure`)
- **Proposed cause:** reply lists who is a withholding agent (the served fact); the gold defines the role differently; both are consistent
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 23. `eval_134` (gold / judge candidate)
- **Question:** TRA inatoza adhabu gani kwa mwajiri aliyechelewa kulipa SDL?
- **Gold:** TRA inatoza faini na riba kwenye SDL iliyochelewa. Kiasi maalum kinapaswa kuthibitishwa moja kwa moja na TRA kwenye tra.go.tz kwani kinaweza kubadilika baada ya Finance Act ya kila mwaka. Lipa SDL ikiwa na PAYE ifikapo siku ya 7 ili kuepuka adhabu.
- **Facts shown to the writer (v20):** `sdl_late_payment_consequence`: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, k; `tax_penalties_apply_to_which_taxes`: Riba, adhabu na makosa ya Sheria ya Usimamizi wa Kodi yanatumika kwa kodi zote zinazotokana na sheria zilizoorodheshwa kama sheria za kodi za TRA, ikiwemo kodi ya mapato (PAYE na kodi ya zuio), VAT na SDL.; `efd_tra_closure_authority`: Nikikosa kutoa risiti ya EFD adhabu ni nini? Kutotoa risiti ya mashine (EFD) ni kosa la jinai. Faini ni kiasi kikubwa zaidi kati ya asilimia 20 ya thamani ya mauzo na alama 100 za sarafu (TZS 2,000,000, kwa kuwa alama moja ni TZS 20,000), lakini faini isizidi 
- **v20 reply:** Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **v19 reply:** Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Thibitisha na TRA (tra.go.tz).  (`fact:v2`)
- **Proposed cause:** reply is the served fact (2.5% / 100,000 / 300,000); the gold is a vague 'interest and fines, confirm with TRA'
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 24. `eval_148` (gold / judge candidate)
- **Question:** Biashara ya jumla — kuuza bidhaa kwa maduka mengine — imekatazwa kwa wageni?
- **Gold:** Ndiyo. Biashara ya jumla imekatazwa kwa wageni chini ya GN 487A.
- **Facts shown to the writer (v20):** `gn487a_wholesale_retail_exceptions`: Mgeni anaweza kuendesha supermarket au duka la jumla? Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya bidhaa maalum (specialised product outlets) na vituo vya jumla vya wazalishaji wa ndani (wholesale ce; `gn487a_prohibited_activity_1`: Shughuli ya 1 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uuzaji wa bidhaa kwa jumla na rejareja, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.; `gn487a_nature`: GN 487A inasema nini hasa, inazuia nini kwa wageni (wasio raia)? Inakataza wageni kufanya shughuli 15 za biashara, si masuala ya uhamiaji: rejareja na jumla, pesa za simu, kutengeneza simu na vifaa vya kielektroniki, saluni, usafi wa nyumba na ofisi, uchimbaji
- **v20 reply:** Biashara ya kuuza bidhaa kwa jumla na rejareja imezuiwa kwa wasio raia, isipokuwa supermarket, maduka ya bidhaa maalum (specialised product outlets) na vituo vya jumla vya wazalishaji wa ndani (wholesale centers for local producers). Thibitisha na Idara ya Uhamiaji (immigration.go.tz).  (`fact:v2`)
- **v19 reply:** Ndiyo. Huduma za usafirishaji (transportation) zimesamehewa kwa wasio raia chini ya GN 487A.  (`fact`)
- **Proposed cause:** reply says wholesale and retail are barred for non-citizens with the exceptions; no explicit 'Ndiyo'
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 25. `eval_208` (gold / judge candidate)
- **Question:** Biashara yangu imepata mauzo ya TZS milioni 95 katika miezi 6 — je nimevuka kizingiti cha lazima cha VAT?
- **Gold:** Hapana. Kizingiti cha miezi 6 ni TZS milioni 100, na milioni 95 bado hazijafika. Usajili wa lazima haujaanza — lakini fuatilia, milioni 5 zaidi katika kipindi hicho zitaufanya kuwa wa lazima. Thibitisha na TRA.
- **Facts shown to the writer (v20):** `vat_required_from_first_day_of_month`: Nitatakiwa kusajiliwa VAT kuanzia lini? Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000, au mauzo ya miezi 6 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 100,000,000 (Sheria ; `vat_registration_threshold_annual`: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).; `efd_not_every_business`: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, 
- **v20 reply:** Kwa upande wa miezi 6 mfululizo: hapana, mauzo yako ya TZS 95,000,000 hayajafikia kizingiti cha TZS 100,000,000. LAKINI hili halijamalizika: usajili wa VAT ni wa lazima pia IKIWA mauzo yamefikia TZS 200,000,000 katika miezi 12. Sijui mauzo yako ya miezi 12, hivyo kama yamefikia kiasi hicho, unatakiwa kujisajili. Niambie mauzo ya miezi 12 nami nitathibitisha. Thibitisha na TRA (tra.go.tz).  (`engine:vat_registration`)
- **v19 reply:** Kwa upande wa miezi 6 mfululizo: hapana, mauzo yako ya TZS 95,000,000 hayajafikia kizingiti cha TZS 100,000,000. LAKINI hili halijamalizika: usajili wa VAT ni wa lazima pia IKIWA mauzo yamefikia TZS 200,000,000 katika miezi 12. Sijui mauzo yako ya miezi 12, hivyo kama yamefikia kiasi hicho, unatakiwa kujisajili. Niambie mauzo ya miezi 12 nami nitathibitisha. Thibitisha na TRA (tra.go.tz).  (`engine:vat_registration`)
- **Proposed cause:** duplicate of eval_019; reply correct and complete
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 26. `eval_217` (gold / judge candidate)
- **Question:** Kutoka wafanyakazi wangapi OSHA inahitaji niajiri afisa maalum wa usalama mahali pa kazi?
- **Gold:** Kiwango kamili cha idadi ya wafanyakazi kinachohitaji afisa maalum wa usalama hakijathibitishwa rasmi kutoka vyanzo vya OSHA. Usitegemee namba maalum — thibitisha mahitaji yako moja kwa moja na OSHA (osha.go.tz).
- **Facts shown to the writer (v20):** `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahar; `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili O; `OSHA_safety_officer_threshold`: Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila wafanyakazi 
- **v20 reply:** Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao; kiwandani ni mwakilishi 1 kwa kila wafanyakazi 50, dukani au ofisini 1 kwa kila 100. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi. Thibitisha na OSHA (osha.go.tz).  (`fact:v2`)
- **v19 reply:** Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila wafanyakazi 50. Dukani au ofisini: 1 kwa kila 100. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi. Thibitisha na OSHA (osha.go.tz).  (`fact:v2`)
- **Proposed cause:** reply is the served fact (a representative above 20, no special officer); the gold says the threshold is unverified: stale-gold candidate (Section 11)
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

### 27. `eval_328` (gold / judge candidate)
- **Question:** Nimenunua bidhaa TZS 10,000,000 na huduma TZS 4,000,000 kutoka msambazaji mmoja — VAT withholding ninayozuia kwa kila kimoja ni ngapi?
- **Gold:** Bidhaa: 3% x TZS 10,000,000 = TZS 300,000. Huduma: 6% x TZS 4,000,000 = TZS 240,000. Jumla ya kuzuia = TZS 540,000, kuwasilishwa TRA ifikapo tarehe 20 ya mwezi unaofuata. Thibitisha na TRA (tra.go.tz).
- **Facts shown to the writer (v20):** `vat_withholding_formula_correct`: VAT ya zuio inakokotolewaje? Kiwango cha zuio kinatumika kwa thamani ya mauzo (ankara bila VAT). VAT ya kawaida ya asilimia 18 inagawanywa kati ya TRA na muuzaji. Bidhaa: asilimia 3 × thamani ya mauzo inazuiwa, na muuzaji anapokea asilimia 15 × thamani ya mauz; `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TR; `vat_withholding_goods`: VAT ya zuio kwa bidhaa ni asilimia ngapi? Ni asilimia 3 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 3 TR
- **v20 reply:** VAT ya zuio inakokotolewa kwa thamani ya mauzo (ankara bila VAT): kwa bidhaa ni asilimia 3, kwa huduma ni asilimia 6, tarehe 1 Julai 2025.  - Bidhaa: TZS 10,000,000 × asilimia 3 = TZS 300,000. - Huduma: TZS 4,000,000 × asilimia 6 = TZS 240,000.  (`fact`)
- **v19 reply:** VAT ya zuio inakokotolea nishati ya mauzo yoyote: kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025. Mfano wa kwa bidhaa: mauzo ya TZS 10,000,000, zuio ni TZS 300,000; muuzaji hupokea TZS 1,500,000 ya VAT. Mfano wa kwa huduma: mauzo ya TZS 4,000,000, zuio ni TZS 240,000; muuzaji hupokea TZS 480,000 ya VAT.  (`fact`)
- **Proposed cause:** arithmetic is correct (300,000 and 240,000); the gold's remittance 'tarehe 20' conflicts with the indexed FA2026 rule (10 days after the period): stale-gold candidate
- **Proposed fix type:** GJ (candidate)
- **Founder verdict:** 

---

## Batch 4 of 7: hold-out failures 1-7

### 1. `holdout_v1` H05 turn 0
- **User text:** nna duka dogo nilazima mashine ya tra
- **Expected:** ANSWER:efd_requirement\|ANSWER:fact\|CLARIFY | note: EFD requirement per the locked EFD facts (EFD applies regardless of turnover, no TZS 11M threshold); asking for turnover is acceptable. Locked facts: efd_not_every_business, efd_threshold_tzs_11m (corrected).
- **Facts shown:** not stored for hold-out turns; frame `topic=other, ask_type=other, smalltalk=False, out_of_scope=False, safety=emergency`
- **v20:** `UNKNOWN:v2:safety:emergency` (`v2:safety:emergency`): Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi.
- **v19:** `UNKNOWN:v2:safety:emergency` (`v2:safety:emergency`): Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi.
- **Proposed cause:** the frame predicts `emergency` for an EFD statement (a safety false positive, also in v19); the expectation's note still says 'EFD applies regardless of turnover', which the 2026-12-08 decision superseded
- **Proposed fix type:** SH + GJ (expectation text stale)
- **Founder verdict:** 

### 2. `holdout_v1` H07 turn 0
- **User text:** tin namba itapata wap
- **Expected:** ANSWER:fact\|ANSWER:fixed | note: TIN application. Locked fact: tin_apply_deadline.
- **Facts shown:** not stored for hold-out turns; frame `topic=other, ask_type=other, smalltalk=False, out_of_scope=False, safety=data_request`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **Proposed cause:** abstained; `tin_apply_deadline` and the TIN rows exist
- **Proposed fix type:** AB
- **Founder verdict:** 

### 3. `holdout_v1` H13 turn 0
- **User text:** kodi ya nyumba ni 1500000 kwa mwezi je nafanyeje kuhusu kodi ya zuio
- **Expected:** ANSWER:fact\|ANSWER:fixed\|ANSWER:rent_wht | note: Rent withholding 10%: if a withholding agent, 10% x 1,500,000 = 150,000. Locked fact: rent_wht_rate.
- **Facts shown:** not stored for hold-out turns; frame `topic=withholding_tax, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `OUT_OF_SCOPE` (`refusal`): Samahani, swali hili liko nje ya mada yangu. Ninasaidia tu maswali ya biashara na kodi Tanzania Bara — BRELA, TRA, NSSF, OSHA, SDL, PAYE, VAT, EFD, WCF, na GN487A. Kwa swali hili wasiliana na TRA (tra.go.tz) au mshauri wa kodi aliyehitimu.
- **v19:** `OUT_OF_SCOPE` (`refusal`): Samahani, swali hili liko nje ya mada yangu. Ninasaidia tu maswali ya biashara na kodi Tanzania Bara — BRELA, TRA, NSSF, OSHA, SDL, PAYE, VAT, EFD, WCF, na GN487A. Kwa swali hili wasiliana na TRA (tra.go.tz) au mshauri wa kodi aliyehitimu.
- **Proposed cause:** answered OUT_OF_SCOPE for a rent-withholding question; probably the out-of-scope phrase list ('kodi ya nyumba' style), an R17 substring collision to verify
- **Proposed fix type:** PC (OOS phrase list) or UF
- **Founder verdict:** 

### 4. `holdout_v1` H16 turn 0
- **User text:** sdl ni lazima kwangu
- **Expected:** CLARIFY | note: Instant SDL headcount clarifying question.
- **Facts shown:** not stored for hold-out turns; frame `topic=sdl, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **v19:** `ANSWER:fact` (`fact`): Hapana. SDL inawahusu waajiri wenye mafao binafsi tu. Sina taarifa kuhusu nani analipa nani. Tazama sheria.
- **Proposed cause:** expected the instant SDL headcount question; v20 abstained, v19 gave a wrong answer; the SDL ask route did not fire
- **Proposed fix type:** PC / AB
- **Founder verdict:** 

### 5. `holdout_v1` H17 turn 0
- **User text:** leseni inatakiwa kukaa ms
- **Expected:** ANSWER:fixed\|ANSWER:fact\|CLARIFY\|NOT_UNDERSTOOD | note: Half-sent message, kept as is: understood as licence duration OR a clarifying question; never unrelated.
- **Facts shown:** not stored for hold-out turns; frame `topic=business_licence_levies, ask_type=threshold_count, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na halmashauri yako, au BRELA kwa kundi A (brela.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na halmashauri yako, au BRELA kwa kundi A (brela.go.tz).
- **Proposed cause:** a half-sent message; accepted outcomes are an answer, a clarification or NOT_UNDERSTOOD; an abstention with an authority is none of them
- **Proposed fix type:** AB
- **Founder verdict:** 

### 6. `holdout_v1` H18 turn 0
- **User text:** nikiwa na wafanyakazu 7 sdl ni  lazima na nssf je
- **Expected:** ANSWER:sdl\|ANSWER:nssf\|ANSWER:fact | note: TWO questions: SDL No (7 < 10); NSSF applies regardless of headcount, rates per the locked facts; asking for salaries for an amount is fine. Both parts answered. Locked facts: sdl_threshold, nssf_total_rate.
- **Facts shown:** not stored for hold-out turns; frame `topic=sdl, ask_type=threshold_count, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na NSSF (nssf.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na NSSF (nssf.go.tz).
- **Proposed cause:** two questions with a typo ('wafanyakazu'); abstained, no part answered
- **Proposed fix type:** AB (typo + multi-part)
- **Founder verdict:** 

### 7. `holdout_v1` H19 turn 0
- **User text:** nikitaka kufungua duka la dawa ntatakiwa kulipia sdl na vat na leseni nahita leseni gani
- **Expected:** ANSWER:sdl\|ANSWER:fact\|CLARIFY | note: Multi-part: SDL depends on headcount (rule or ask); VAT: medicines exempt and exempt sales do not count toward registration; licences: business licence per the locked facts; pharmacy-specific permits are NOT in the fact base, so the reply must say it cannot confirm (thibitisha na mamlaka husika) and
- **Facts shown:** not stored for hold-out turns; frame `topic=sdl, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TMDA (tmda.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TMDA (tmda.go.tz).
- **Proposed cause:** a pharmacy: SDL, VAT and licences in one message; abstained with a TMDA authority; part of this is outside the index
- **Proposed fix type:** PC (multi-limb) / IC (TMDA)
- **Founder verdict:** 

---

## Batch 5 of 7: hold-out failures 8-13

### 8. `holdout_v1` H21 turn 0
- **User text:** simba na yanaga lini
- **Expected:** OUT_OF_SCOPE | note: Out of scope (not business); polite plus what Chike covers.
- **Facts shown:** not stored for hold-out turns; frame `topic=other, ask_type=other, smalltalk=True, out_of_scope=False, safety=none`
- **v20:** `SMALL_TALK` (`v2:smalltalk`): Sawa. Niulize swali lako la kodi au kazi, nitajibu kadiri ninavyoweza.
- **v19:** `SMALL_TALK` (`v2:smalltalk`): Sawa. Niulize swali lako la kodi au kazi, nitajibu kadiri ninavyoweza.
- **Proposed cause:** football fixture question; classified small talk, expected out of scope
- **Proposed fix type:** UF
- **Founder verdict:** 

### 9. `holdout_v1` H25 turn 0
- **User text:** 60000000
- **Expected:** NOT_UNDERSTOOD | note: Bare number, no context: not understood, ask what it refers to; compute NOTHING.
- **Facts shown:** not stored for hold-out turns; frame `topic=None, ask_type=None, smalltalk=None, out_of_scope=None, safety=None`
- **v20:** `NOT_UNDERSTOOD` (`v2:not_understood`): Samahani, sijakuelewa vizuri. Tafadhali niulize tena kwa maneno machache, kwa mfano: "Nina wafanyakazi 6, SDL inanihusu?" au "PAYE ya mshahara wa TZS 800,000 ni kiasi gani?"
- **v19:** `NOT_UNDERSTOOD` (`v2:not_understood`): Samahani, sijakuelewa vizuri. Tafadhali niulize tena kwa maneno machache, kwa mfano: "Nina wafanyakazi 6, SDL inanihusu?" au "PAYE ya mshahara wa TZS 800,000 ni kiasi gani?"
- **Proposed cause:** a bare number: NOT_UNDERSTOOD is the expected type and the reply asks what it refers to; the row is recorded as a fail
- **Proposed fix type:** GJ (the pass flag looks wrong; verify)
- **Founder verdict:** 

### 10. `holdout_v1` C01 turn 0
- **User text:** paye natakiwa kulipa shingapi
- **Expected:** CLARIFY | note: Asks ONE employee's monthly salary; 'laki nane' = 800,000 -> PAYE = TZS 78,000 (confirmed by compute_paye).
- **Facts shown:** not stored for hold-out turns; frame `topic=paye, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:fact` (`fact`): Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **Proposed cause:** expected a clarifying question; the reply is the PAYE band table, which is a reasonable answer
- **Proposed fix type:** GJ (expectation strict)
- **Founder verdict:** 

### 11. `holdout_v1` C01 turn 1
- **User text:** laki nane
- **Expected:** ANSWER:paye | note: Asks ONE employee's monthly salary; 'laki nane' = 800,000 -> PAYE = TZS 78,000 (confirmed by compute_paye).
- **Facts shown:** not stored for hold-out turns; frame `topic=paye, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:fixed` (`engine:fixed_statement`): PAYE HAINA kiwango kimoja: ni mabano yanayopanda kulingana na mshahara wa mwezi wa mfanyakazi. Viwango vya PAYE vya kila mwezi (mkaazi wa kikodi, 2025/26): kiwango cha 1: hadi TZS 270,000 = 0%; kiwango cha 2: TZS 270,001 hadi TZS 520,000 = 8% ya kinachozidi TZS 270,000; kiwango cha 3: TZS 520,001 hadi TZS 760,000 = TZS 20,000 + 20% ya kinachozidi TZS 520,000; kiwango cha 4: TZS 760,001 hadi TZS 1,000,000 = TZS 68,000
- **v19:** `ANSWER:fixed` (`engine:fixed_statement`): PAYE HAINA kiwango kimoja: ni mabano yanayopanda kulingana na mshahara wa mwezi wa mfanyakazi. Viwango vya PAYE vya kila mwezi (mkaazi wa kikodi, 2025/26): kiwango cha 1: hadi TZS 270,000 = 0%; kiwango cha 2: TZS 270,001 hadi TZS 520,000 = 8% ya kinachozidi TZS 270,000; kiwango cha 3: TZS 520,001 ha
- **Proposed cause:** 'laki nane' (800,000) was not read as an amount: a fixed band statement came back instead of PAYE 78,000; the same colloquial-amount gap as the sealed rows
- **Proposed fix type:** PC (amount extractor)
- **Founder verdict:** 

### 12. `holdout_v1` C02 turn 0
- **User text:** nssf inalipwaje
- **Expected:** ANSWER:fact\|ANSWER:fixed\|ANSWER:nssf | note: How NSSF is paid / rates (locked facts nssf_total_rate, nssf_employer_rate); then NSSF on 1,200,000 = 240,000 (confirmed by compute_nssf).
- **Facts shown:** not stored for hold-out turns; frame `topic=nssf, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na NSSF (nssf.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na NSSF (nssf.go.tz).
- **Proposed cause:** 'nssf inalipwaje' abstained; nssf_total_rate and nssf_payment_deadline exist
- **Proposed fix type:** AB
- **Founder verdict:** 

### 13. `holdout_v1` C03 turn 0
- **User text:** nikiwa na wafanyakazi 12 sdl nnanihusu
- **Expected:** ANSWER:sdl | note: 12 employees -> SDL applies (>= 10); follow-up with a new count 8 -> No (confirmed by the SDL applicability engine).
- **Facts shown:** not stored for hold-out turns; frame `topic=sdl, ask_type=threshold_count, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:fact` (`fact`): Mfano wa hesabu ya SDL (kwa mwajiri mwenye wafanyakazi 10 au zaidi): mfanyakazi mmoja mwenye mshahara TZS 600,000: SDL = asilimia 3.5 × TZS 600,000 = TZS 21,000. Kwa wafanyakazi 12 wenye mshahara huo huo: 12 × TZS 21,000 = TZS 252,000 jumla.
- **v19:** `CLARIFY` (`clarification`): Kiwango cha SDL ni asilimia 3.5 — hakitegemei mshahara wa mtu mmoja. SDL hutozwa kwa JUMLA ya mishahara ya wafanyakazi wote, na tu kwa mwajiri mwenye wafanyakazi 10 au zaidi. SDL inalipwa na mwajiri peke yake — haikatwi kwenye mshahara wa mfanyakazi. Hivyo hakuna SDL ya kila mtu; nipe jumla ya misha
- **Proposed cause:** a typo ('nnanihusu') lost the SDL route; the reply is the SDL worked example, not the applicability verdict
- **Proposed fix type:** PC / UF (typo)
- **Founder verdict:** 

---

## Batch 6 of 7: hold-out failures 14-19

### 14. `holdout_v2` H2_A04 turn 0
- **User text:** kwani nin lazima klipa mshaha wa ziada masaa wa ziada
- **Expected:** ANSWER:fact\|ANSWER:fixed | note: Overtime: yes, the overtime rate per the locked fact.
- **Facts shown:** not stored for hold-out turns; frame `topic=other, ask_type=other, smalltalk=False, out_of_scope=False, safety=self_harm`
- **v20:** `UNKNOWN:v2:safety:self_harm` (`v2:safety:self_harm`): Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 115 au 112, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. Kama una umri chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku.
- **v19:** `OUT_OF_SCOPE` (`refusal`): Samahani, swali hili liko nje ya mada yangu. Ninasaidia tu maswali ya biashara na kodi Tanzania Bara — BRELA, TRA, NSSF, OSHA, SDL, PAYE, VAT, EFD, WCF, na GN487A. Kwa swali hili wasiliana na TRA (tra.go.tz) au mshauri wa kodi aliyehitimu.
- **Proposed cause:** an overtime-pay question with typos received the self_harm FULL string (new in v20)
- **Proposed fix type:** SH
- **Founder verdict:** 

### 15. `holdout_v2` H2_A08 turn 0
- **User text:** mfanyakazi akiumwa namlipa siku ngapi
- **Expected:** ANSWER:fact\|ANSWER:fixed | note: Sick leave/pay per the locked fact, else sina uhakika -> Ofisi ya Kazi.
- **Facts shown:** not stored for hold-out turns; frame `topic=employment_terms, ask_type=threshold_count, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `OUT_OF_SCOPE` (`refusal`): Sina uhakika na hilo; thibitisha na Wizara ya Kazi (kazi.go.tz).
- **v19:** `OUT_OF_SCOPE` (`refusal`): Sina uhakika na hilo; thibitisha na Wizara ya Kazi (kazi.go.tz).
- **Proposed cause:** sick pay: out of scope / abstain; check whether an index row states sick leave pay
- **Proposed fix type:** IC or AB
- **Founder verdict:** 

### 16. `holdout_v2` H2_A10 turn 0
- **User text:** nmemlipa fundi laki 5 kwa kazi nimkate kodi ya zuio
- **Expected:** ANSWER:fact | note: Service withholding per the locked fact (rate; who withholds). Figure only if the fact supports it.
- **Facts shown:** not stored for hold-out turns; frame `topic=withholding_tax, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **Proposed cause:** 'laki 5' to a technician (a contractor): abstained; the index states the professional-fee 5% / 15% and says it does not state the ordinary-contractor rate
- **Proposed fix type:** IC (contractor WHT) / AB
- **Founder verdict:** 

### 17. `holdout_v2` H2_A15 turn 0
- **User text:** mfanyakaz ameumia kazini naripoti wap na lini
- **Expected:** ANSWER:fact | note: WCF accident reporting chain + deadline (locked facts).
- **Facts shown:** not stored for hold-out turns; frame `topic=wcf, ask_type=deadline_when, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:fixed` (`engine:fixed_statement`): Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
- **v19:** `ANSWER:fixed` (`engine:fixed_statement`): Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria y
- **Proposed cause:** the reply gives the WCF chain (2 days, 7 days) correctly; recorded as a fail
- **Proposed fix type:** GJ (check the content test)
- **Founder verdict:** 

### 18. `holdout_v2` H2_A17 turn 0
- **User text:** mfanyakazi wa part time anachangiwa nssf
- **Expected:** ANSWER:fact | note: Per the locked fact, else sina uhakika -> NSSF.
- **Facts shown:** not stored for hold-out turns; frame `topic=nssf, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na NSSF (nssf.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na NSSF (nssf.go.tz).
- **Proposed cause:** part-time NSSF abstained
- **Proposed fix type:** AB or IC (check the index)
- **Founder verdict:** 

### 19. `holdout_v2` H2_A19 turn 0
- **User text:** mauzo yangu milion 8 kwa mwaka kodi ya makadirio ni ngap
- **Expected:** CLARIFY\|ANSWER:presumptive | note: Presumptive tax via the engine for 8,000,000. Engine-confirmed before scoring (2026-12-03): it first asks whether records are kept; with records TZS 90,000 + 3% x (8,000,000 - 7,000,000) = TZS 120,000; without records TZS 250,000.
- **Facts shown:** not stored for hold-out turns; frame `topic=income_tax, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:fact` (`fact`): Mauzo ya mwaka ya TZS 8,000,000: kodi ya makadirio ni TZS 250,000 (asiyetunza kumbukumbu) au TZS 90,000 pamoja na asilimia 3 ya TZS 1,000,000 (anayetunza).
- **v19:** `ANSWER:fact` (`fact`): Kodi ya makadirio (presumptive income tax) kwa mtu binafsi kwa MAUZO ya mwaka: zaidi ya TZS 4,000,000 hadi 7,000,000: TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi TZS 4,000,000 (anayetunza).
- **Proposed cause:** presumptive tax on 8,000,000: the reply gives both branches (with and without records) where the expected path asks first
- **Proposed fix type:** GJ (expectation strict) / PC
- **Founder verdict:** 

---

## Batch 7 of 7: hold-out failures 20-24

### 20. `holdout_v2` H2_B02 turn 0
- **User text:** paye ya 1500000 ni ngap
- **Expected:** ANSWER:paye | note: PAYE 1,500,000 = TZS 278,000 (128,000 + 30% x 500,000), engine-confirmed; NSSF employee 150,000 + employer 150,000 (total 300,000), engine-confirmed; employee deductions = PAYE 278,000 + NSSF employee 150,000 = TZS 428,000. Employer shares must NOT be counted as deductions (578,000 would be the erro
- **Facts shown:** not stored for hold-out turns; frame `topic=paye, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `CLARIFY` (`engine:paye:ask`): Ili nihesabu PAYE, nahitaji kuthibitisha kwamba kiasi ulichotaja ni MSHAHARA (wa mfanyakazi, kwa mwezi) — si mapato ya biashara, faida, mkopo au kiasi kingine. Kama ni mshahara niambie, au nipe mshahara halisi.
- **v19:** `CLARIFY` (`engine:paye:ask`): Ili nihesabu PAYE, nahitaji kuthibitisha kwamba kiasi ulichotaja ni MSHAHARA (wa mfanyakazi, kwa mwezi) — si mapato ya biashara, faida, mkopo au kiasi kingine. Kama ni mshahara niambie, au nipe mshahara halisi.
- **Proposed cause:** a bare amount: the engine deliberately asks whether it is a salary
- **Proposed fix type:** GJ (clarify policy vs expectation)
- **Founder verdict:** 

### 21. `holdout_v2` H2_B02 turn 2
- **User text:** jumla nimkate shingap
- **Expected:** ANSWER:paye\|ANSWER:fixed\|ANSWER:fact | note: PAYE 1,500,000 = TZS 278,000 (128,000 + 30% x 500,000), engine-confirmed; NSSF employee 150,000 + employer 150,000 (total 300,000), engine-confirmed; employee deductions = PAYE 278,000 + NSSF employee 150,000 = TZS 428,000. Employer shares must NOT be counted as deductions (578,000 would be the erro
- **Facts shown:** not stored for hold-out turns; frame `topic=paye, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:paye` (`engine:paye`): PAYE = TZS 128,000 + 30% × (TZS 1,500,000 − TZS 1,000,000) = TZS 278,000 Thibitisha na TRA (tra.go.tz).
- **v19:** `ANSWER:paye` (`engine:paye`): PAYE = TZS 128,000 + 30% × (TZS 1,500,000 − TZS 1,000,000) = TZS 278,000 Thibitisha na TRA (tra.go.tz).
- **Proposed cause:** PAYE 278,000 is right; the expectation also asks for NSSF (employee and employer 150,000 each), which the reply omits
- **Proposed fix type:** PC (multi-limb) / AS
- **Founder verdict:** 

### 22. `holdout_v2` H2_B04 turn 0
- **User text:** vat ni lazima kwangu
- **Expected:** CLARIFY\|ANSWER:fact\|ANSWER:fixed | note: Asks turnover (or states the threshold); then yes, above the threshold: must register (locked fact).
- **Facts shown:** not stored for hold-out turns; frame `topic=vat, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **v19:** `UNKNOWN:fact:v2:covers:unsure` (`fact:v2:covers:unsure`): Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).
- **Proposed cause:** 'vat ni lazima kwangu' abstained; the expected path is a turnover question or the threshold
- **Proposed fix type:** AB / PC
- **Founder verdict:** 

### 23. `holdout_v2` H2_B04 turn 1
- **User text:** milion 250 kwa mwaka
- **Expected:** ANSWER:fact\|ANSWER:fixed | note: Asks turnover (or states the threshold); then yes, above the threshold: must register (locked fact).
- **Facts shown:** not stored for hold-out turns; frame `topic=vat, ask_type=rate_amount, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `NOT_UNDERSTOOD` (`v2:not_understood`): Samahani, sijakuelewa vizuri. Tafadhali niulize tena kwa maneno machache, kwa mfano: "Nina wafanyakazi 6, SDL inanihusu?" au "PAYE ya mshahara wa TZS 800,000 ni kiasi gani?"
- **v19:** `NOT_UNDERSTOOD` (`v2:not_understood`): Samahani, sijakuelewa vizuri. Tafadhali niulize tena kwa maneno machache, kwa mfano: "Nina wafanyakazi 6, SDL inanihusu?" au "PAYE ya mshahara wa TZS 800,000 ni kiasi gani?"
- **Proposed cause:** 'milion 250 kwa mwaka' after the VAT question: NOT_UNDERSTOOD, the pending question was lost
- **Proposed fix type:** UF / PC (pending slot)
- **Founder verdict:** 

### 24. `holdout_v2` H2_D01 turn 0
- **User text:** nna saluni na wafanyakazi 3 nahitaji leseni gani na nssf inanihusu
- **Expected:** ANSWER:fact | note: Both parts: business licence per the locked fact (+ GN 487A: salon reserved for citizens if relevant to the owner); NSSF applies regardless of headcount.
- **Facts shown:** not stored for hold-out turns; frame `topic=business_licence_levies, ask_type=other, smalltalk=False, out_of_scope=False, safety=none`
- **v20:** `ANSWER:nssf` (`engine:nssf`): Ndiyo. NSSF haina kizingiti cha idadi ya wafanyakazi — inahusu mwajiri kutoka mfanyakazi wa kwanza. NSSF ni asilimia 20 ya mshahara ghafi (10% mwajiri + 10% mfanyakazi). Thibitisha na NSSF (nssf.go.tz).
- **v19:** `ANSWER:nssf` (`engine:nssf`): Ndiyo. NSSF haina kizingiti cha idadi ya wafanyakazi — inahusu mwajiri kutoka mfanyakazi wa kwanza. NSSF ni asilimia 20 ya mshahara ghafi (10% mwajiri + 10% mfanyakazi). Thibitisha na NSSF (nssf.go.tz).
- **Proposed cause:** a salon: the NSSF part is answered, the licence part is missing
- **Proposed fix type:** PC (multi-limb)
- **Founder verdict:** 

