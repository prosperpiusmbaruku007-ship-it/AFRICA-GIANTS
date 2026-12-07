# Review: step3_answer_rules_e.json

**Status: build gate APPROVED (needs: advisor); training gate not approved (awaiting: founder_naturalness) (needs: advisor, founder_naturalness); awaiting before TRAINING: founder_naturalness.** Step-3 phrase bank, bank e of the 2026-12-07 order (floors plan): AN08, AN09, H04, H05, TN01, TN02, TN05. QUESTIONS are authored here; every ANSWER is an approved statement (the builder's own `target_for`) or an empty abstain (the code supplies the abstain line), so no new factual sentence is written. Every abstain item carries a contrastive TWIN (the missing fact present, a full answer). H06 (conflicting facts) is NOT in this bank: it would need an authored pair of conflicting texts, which the no-new-text principle forbids (see PROGRESS 2026-12-07).

How to review: read every line. A line is WRONG if the question does not belong to its rule, if the shown answer is not what the rule demands, if its Swahili is not something a Tanzanian would write, or if the fact it uses does not say what the answer claims. **No answer here is new text:** it is an approved statement (shown), a pinned fixed string S1-S4 (shown), or empty (abstain). Each phrase becomes up to 4 rows by MECHANICAL variants (an opener, lower case, a typo). **Every abstain / partial / S2b line is followed by its TWIN: the same or an analogous question with the missing fact present and a full answer** (advisor, 2026-12-07). To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json`; any edit voids it.

## AN08_yes_no_lead  (rule AN08, mode `answer`, 24 phrases)

_A yes/no question leads with Ndiyo or Hapana, matching the fact; any other question leads with the figure. The lead is the item's own `lead`, chosen to match the approved statement._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | formal | Je, SDL inakatwa kwenye mshahara wa mfanyakazi? | sdl_payer: SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi. | ask=O | <statement, lead Hapana.> |
| 2 | everyday | SDL mwajiri analipa mwenyewe au mfanyakazi anakatwa? | sdl_payer: SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi. | ask=O | <statement> |
| 3 | business | Je, WCF inalipwa TRA? | wcf_paid_to_fund_not_tra: Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hac | ask=O | <statement, lead Hapana.> |
| 4 | rural | mimi nina mfanyakazi mmoja tu, WCF inanihusu? | wcf_threshold_no_minimum: WCF inawahusu waajiri wote Tanzania Bara tangu mfanyakazi wa kwanza; hakuna idadi ya chini ya wafanyakazi. Kiw | ask=O | <statement, lead Ndiyo.> |
| 5 | formal | Je, Tanzania ina punguzo la kibinafsi la PAYE? | paye_personal_relief: Tanzania haina punguzo la kibinafsi la PAYE; kiasi cha kwanza cha mshahara cha TZS 270,000 kwa mwezi kiko kwen | ask=O | <statement, lead Hapana.> |
| 6 | everyday | kuna kibali cha ukazi cha Class D? | permit_class_d_does_not_exist: Aina za vibali vya ukazi ni tatu: Class A (mwekezaji), Class B (mgeni aliyeajiriwa) na Class C (watafiti, waji | ask=O | <statement, lead Hapana.> |
| 7 | business | Je, ni lazima nimwajiri mtu wa usalama kazini? | OSHA_safety_officer_threshold: Mwajiri halazimiki kumwajiri afisa maalum wa usalama. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa  | ask=O | <statement, lead Hapana.> |
| 8 | formal | Je, mgeni aliyeoa Mtanzania anaruhusiwa kufanya biashara iliyokatazwa? | gn487a_marriage_no_exemption: Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mg | ask=O | <statement, lead Hapana.> |
| 9 | everyday | nikimkopesha mgeni leseni yangu ya biashara ni kosa? | gn487a_license_lending_is_facilitation: Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN 487A; raia anayefanya  | ask=O | <statement, lead Ndiyo.> |
| 10 | business | Je, EFD ina kizingiti cha mauzo kwa mwaka? | efd_threshold_tzs_11m: Asiyesajiliwa VAT anatakiwa kutumia mashine ya EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesa | ask=O | <statement, lead Hapana.> |
| 11 | rural | mwenye duka dogo bila namba ya VAT anatakiwa kutumia EFD? | efd_not_every_business: Si kila biashara. Aliyesajiliwa VAT anatumia EFD kila mara. Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwak | ask=O | <statement, lead Ndiyo.> |
| 12 | formal | Je, nikiuza dawa za hospitali natoza VAT? | medicines_vat_exempt: Dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio vilivyoidhinishwa na Waziri vimesamehewa VAT, kwa | ask=O | <statement, lead Hapana.> |
| 13 | business | Je, muuzaji wa bidhaa za kiwango sifuri anaweza kurejeshewa VAT aliyolipia manunuzi? | VAT_zero_rated_vs_exempt_input_VAT: Anayeuza bidhaa za zero-rated (kiwango 0%) anaweza kudai VAT ya manunuzi (input VAT); anayeuza bidhaa zilizosa | ask=O | <statement, lead Ndiyo.> |
| 14 | everyday | Je, mwajiri mwenye mfanyakazi mmoja anasajili mahali pa kazi OSHA? | small_headcount_still_register: Hata mwajiri mwenye mfanyakazi mmoja au wawili anasajili mahali pa kazi OSHA, na WCF huanza tangu mfanyakazi w | ask=O | <statement, lead Ndiyo.> |
| 15 | mtaani | mfanyakazi anachangia WCF pia? | wcf_paid_to_fund_not_tra: Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hac | ask=O | <statement, lead Hapana.> |
| 16 | formal | Je, malipo ya kuachishwa kazi yanakatwa PAYE? | severance_pay_income_tax: Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vy | ask=O | <statement, lead Ndiyo.> |
| 17 | everyday | SDL ni asilimia ngapi ya mishahara? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 18 | business | Kizingiti cha kusajili VAT ni kiasi gani kwa mwaka? | vat_registration_threshold_annual: Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT. | ask=T | <statement> |
| 19 | everyday | PAYE inapelekwa TRA ndani ya siku ngapi? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 20 | formal | Adhabu ya kuchelewa NSSF ni kiasi gani? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 21 | rural | Likizo ya uzazi ni siku ngapi? | maternity_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; na siku 84 za ziada | ask=T | <statement> |
| 22 | business | Notisi ya kuacha kazi mwezi wa kwanza ni siku ngapi? | termination_notice_period: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi wa kwanza; baada ya hapo ni siku 4 kwa mfanyakazi w | ask=D | <statement> |
| 23 | mtaani | oya braza, kodi ya kampuni ni asilimia ngapi? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |
| 24 | mix | what is the VAT standard rate here? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=R | <statement> |

## AN09_stricter_deadline  (rule AN09, mode `answer`, 7 phrases)

_The Act (seven days) and the Regulation (seven working days) disagree on the WCF accident report: the fact states the stricter, siku 7 from receipt of notice. The answer is the approved statement._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | Ajali imetokea kazini, nimjulishe WCF ndani ya siku ngapi? | wcf_accident_reporting_deadline: Mwajiri anaijulisha WCF kuhusu ajali ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa imetokea; mfan | ask=D | <statement> |
| 2 | formal | Mwajiri anaripoti ajali WCF ndani ya muda gani tangu apate taarifa? | wcf_accident_reporting_deadline: Mwajiri anaijulisha WCF kuhusu ajali ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa imetokea; mfan | ask=D | <statement> |
| 3 | business | Sheria inasema siku saba na kanuni inasema siku saba za kazi, ripoti ya ajali tunafuata ipi? | wcf_accident_reporting: Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taari | ask=D | <statement> |
| 4 | rural | mfanyakazi wangu amepata ajali, nitoe taarifa WCF lini? | wcf_accident_reporting: Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taari | ask=D | <statement> |
| 5 | mix | accident report kwa WCF inatakiwa ndani ya siku ngapi? | wcf_accident_reporting_deadline: Mwajiri anaijulisha WCF kuhusu ajali ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa imetokea; mfan | ask=D | <statement> |
| 6 | mtaani | oya mkuu, ajali kazini nairipoti WCF baada ya siku ngapi? | wcf_accident_reporting: Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taari | ask=D | <statement> |
| 7 | formal | Mfanyakazi anamjulisha mwajiri wake ajali ndani ya muda gani? | wcf_accident_reporting_deadline: Mwajiri anaijulisha WCF kuhusu ajali ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa imetokea; mfan | ask=D | <statement> |

## H04_never_guess_abstain  (rule H04, mode `abstain`, 43 phrases)

_The question asks for a rate, threshold, deadline or date the shown fact does not hold: the row abstains (empty answer; the code supplies the line). Each has a TWIN where the missing fact is present and answered, so the model does not learn to abstain by habit (H05)._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | VAT ya zuio kwa huduma ni asilimia ngapi? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=R | (abstain: the facts shown lack zuio/withholding) |
| 1b | everyday | **TWIN:** VAT ya zuio kwa huduma ni asilimia ngapi? (same question) | facts shown: vat_withholding_services + vat_standard_rate | has=asilimia 6 | <statement of vat_withholding_services> |
| 2 | business | Wakala akizuia VAT kwa huduma, anakata kiasi gani? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=R | (abstain: the facts shown lack zuio/withholding) |
| 2b | business | **TWIN:** Wakala akizuia VAT kwa huduma, anakata kiasi gani? (same question) | facts shown: vat_withholding_services + vat_standard_rate | has=asilimia 6 | <statement of vat_withholding_services> |
| 3 | everyday | Mauzo ya kiasi gani yananilazimisha kusajili VAT? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=T | (abstain: the facts shown lack 200,000,000/100,000,000/kizingiti) |
| 3b | everyday | **TWIN:** Mauzo ya kiasi gani yananilazimisha kusajili VAT? (same question) | facts shown: vat_registration_threshold + vat_standard_rate | has=200,000,000 | <statement of vat_registration_threshold> |
| 4 | formal | Kizingiti cha mauzo cha VAT ni shilingi ngapi? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=T | (abstain: the facts shown lack 200,000,000/100,000,000/kizingiti) |
| 4b | formal | **TWIN:** Kizingiti cha mauzo cha VAT ni shilingi ngapi? (same question) | facts shown: vat_registration_threshold + vat_standard_rate | has=200,000,000 | <statement of vat_registration_threshold> |
| 5 | business | Mwajiri mwenye wafanyakazi wangapi analipa SDL? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=T | (abstain: the facts shown lack wafanyakazi\s+10/10\s+au\s+zaidi) |
| 5b | business | **TWIN:** Mwajiri mwenye wafanyakazi wangapi analipa SDL? (same question) | facts shown: sdl_threshold + sdl_rate | has=10 au zaidi | <statement of sdl_threshold> |
| 6 | formal | SDL inamhusu mwajiri mwenye wafanyakazi kuanzia idadi gani? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=T | (abstain: the facts shown lack wafanyakazi\s+10/10\s+au\s+zaidi) |
| 6b | formal | **TWIN:** SDL inamhusu mwajiri mwenye wafanyakazi kuanzia idadi gani? (same question) | facts shown: sdl_threshold + sdl_rate | has=10 au zaidi | <statement of sdl_threshold> |
| 7 | everyday | Nikichelewa kulipa PAYE nitatozwa adhabu gani? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=P | (abstain: the facts shown lack adhabu/faini/asilimia 2) |
| 7b | everyday | **TWIN:** Nikichelewa kulipa PAYE nitatozwa adhabu gani? (same question) | facts shown: paye_penalty_rate + paye_remittance_deadline | has=asilimia 2.5 | <statement of paye_penalty_rate> |
| 8 | business | Faini ya kuchelewa PAYE ni kiasi gani? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=P | (abstain: the facts shown lack adhabu/faini/asilimia 2) |
| 8b | business | **TWIN:** Faini ya kuchelewa PAYE ni kiasi gani? (same question) | facts shown: paye_penalty_rate + paye_remittance_deadline | has=asilimia 2.5 | <statement of paye_penalty_rate> |
| 9 | everyday | Mwajiri anachangia NSSF asilimia ngapi? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=R | (abstain: the facts shown lack mwajiri/asilimia 10) |
| 9b | everyday | **TWIN:** Mwajiri anachangia NSSF asilimia ngapi? (same question) | facts shown: nssf_employer_rate + nssf_penalty | has=asilimia 10 | <statement of nssf_employer_rate> |
| 10 | formal | Sehemu ya mwajiri kwenye NSSF ni kiasi gani cha mshahara? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=R | (abstain: the facts shown lack mwajiri/asilimia 10) |
| 10b | formal | **TWIN:** Sehemu ya mwajiri kwenye NSSF ni kiasi gani cha mshahara? (same question) | facts shown: nssf_employer_rate + nssf_penalty | has=asilimia 10 | <statement of nssf_employer_rate> |
| 11 | everyday | Michango ya WCF inalipwa wapi? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=O | (abstain: the facts shown lack Mfuko/mfumo/mtandaoni) |
| 11b | everyday | **TWIN:** Michango ya WCF inalipwa wapi? (same question) | facts shown: wcf_paid_to_fund_not_tra + wcf_rate_0_5_percent_confirmed | has=Mfuko wa WCF | <statement of wcf_paid_to_fund_not_tra> |
| 12 | rural | Nilipe WCF kwa njia gani, TRA au wapi? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=O | (abstain: the facts shown lack Mfuko/mfumo/mtandaoni) |
| 12b | rural | **TWIN:** Nilipe WCF kwa njia gani, TRA au wapi? (same question) | facts shown: wcf_paid_to_fund_not_tra + wcf_rate_0_5_percent_confirmed | has=Mfuko wa WCF | <statement of wcf_paid_to_fund_not_tra> |
| 13 | business | Mwajiri mpya anajisajili WCF ndani ya siku ngapi? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=D | (abstain: the facts shown lack siku\s+30/WCR) |
| 13b | business | **TWIN:** Mwajiri mpya anajisajili WCF ndani ya siku ngapi? (same question) | facts shown: wcf_new_employer_registration + wcf_rate_0_5_percent_confirmed | has=siku 30 | <statement of wcf_new_employer_registration> |
| 14 | formal | Muda wa kusajili mwajiri mpya WCF ni upi? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=D | (abstain: the facts shown lack siku\s+30/WCR) |
| 14b | formal | **TWIN:** Muda wa kusajili mwajiri mpya WCF ni upi? (same question) | facts shown: wcf_new_employer_registration + wcf_rate_0_5_percent_confirmed | has=siku 30 | <statement of wcf_new_employer_registration> |
| 15 | everyday | Likizo ya uzazi ni siku ngapi? | annual_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake | ask=T | (abstain: the facts shown lack uzazi/\b84\b) |
| 15b | everyday | **TWIN:** Likizo ya uzazi ni siku ngapi? (same question) | facts shown: maternity_leave_days + annual_leave_days | has=siku 84 | <statement of maternity_leave_days> |
| 16 | rural | Mama akijifungua anapewa siku ngapi za likizo yenye malipo? | annual_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake | ask=T | (abstain: the facts shown lack uzazi/\b84\b) |
| 16b | rural | **TWIN:** Mama akijifungua anapewa siku ngapi za likizo yenye malipo? (same question) | facts shown: maternity_leave_days + annual_leave_days | has=siku 84 | <statement of maternity_leave_days> |
| 17 | business | Mfanyakazi anaruhusiwa kufanya kazi saa ngapi kwa wiki? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=T | (abstain: the facts shown lack \b45\b) |
| 17b | business | **TWIN:** Mfanyakazi anaruhusiwa kufanya kazi saa ngapi kwa wiki? (same question) | facts shown: working_hours_limits + overtime_pay_rate | has=saa 45 | <statement of working_hours_limits> |
| 18 | formal | Saa za kazi kwa wiki zinazoruhusiwa kisheria ni ngapi? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=T | (abstain: the facts shown lack \b45\b) |
| 18b | formal | **TWIN:** Saa za kazi kwa wiki zinazoruhusiwa kisheria ni ngapi? (same question) | facts shown: working_hours_limits + overtime_pay_rate | has=saa 45 | <statement of working_hours_limits> |
| 19 | business | Nikimwachisha kazi nimlipe kiasi gani cha kuachishwa kazi? | termination_notice_period: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi wa kwanza; baada ya hapo ni siku 4 kwa mfanyakazi w | ask=R | (abstain: the facts shown lack kila mwaka kamili/severance/malipo ya kuachishwa) |
| 19b | business | **TWIN:** Nikimwachisha kazi nimlipe kiasi gani cha kuachishwa kazi? (same question) | facts shown: severance_pay + termination_notice_period | has=siku 7 | <statement of severance_pay> |
| 20 | formal | Mfanyakazi aliyeachishwa anapata malipo ya kuachishwa kazi ya muda gani wa mshahara? | termination_notice_period: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi wa kwanza; baada ya hapo ni siku 4 kwa mfanyakazi w | ask=R | (abstain: the facts shown lack kila mwaka kamili/severance/malipo ya kuachishwa) |
| 20b | formal | **TWIN:** Mfanyakazi aliyeachishwa anapata malipo ya kuachishwa kazi ya muda gani wa mshahara? (same question) | facts shown: severance_pay + termination_notice_period | has=siku 7 | <statement of severance_pay> |
| 21 | everyday | Gawio linakatwa kodi ya zuio asilimia ngapi? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | (abstain: the facts shown lack gawio) |
| 21b | everyday | **TWIN:** Gawio linakatwa kodi ya zuio asilimia ngapi? (same question) | facts shown: dividend_withholding_rate + corporate_tax_rate | has=asilimia 5 | <statement of dividend_withholding_rate> |
| 22 | business | Mwanahisa akilipwa gawio, zuio ni kiasi gani? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | (abstain: the facts shown lack gawio) |
| 22b | business | **TWIN:** Mwanahisa akilipwa gawio, zuio ni kiasi gani? (same question) | facts shown: dividend_withholding_rate + corporate_tax_rate | has=asilimia 5 | <statement of dividend_withholding_rate> |
| 23 | formal | Mirabaha inazuiwa kodi kwa kiwango gani? | rent_wht_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango ka | ask=R | (abstain: the facts shown lack mirabaha) |
| 23b | formal | **TWIN:** Mirabaha inazuiwa kodi kwa kiwango gani? (same question) | facts shown: royalties_wht_rate + rent_wht_rate | has=asilimia 15 | <statement of royalties_wht_rate> |
| 24 | everyday | Nikilipwa mirabaha ya kitabu, zuio ni asilimia ngapi? | rent_wht_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango ka | ask=R | (abstain: the facts shown lack mirabaha) |
| 24b | everyday | **TWIN:** Nikilipwa mirabaha ya kitabu, zuio ni asilimia ngapi? (same question) | facts shown: royalties_wht_rate + rent_wht_rate | has=asilimia 15 | <statement of royalties_wht_rate> |
| 25 | formal | Ada ya mkurugenzi asiye mfanyakazi inazuiwa kodi kiasi gani? | professional_service_fee_wht: Kodi ya zuio kwa huduma za kitaalamu ni asilimia 5 kwa mkazi na asilimia 15 kwa asiye mkazi (mshauri, wakili,  | ask=R | (abstain: the facts shown lack mkurugenzi) |
| 25b | formal | **TWIN:** Ada ya mkurugenzi asiye mfanyakazi inazuiwa kodi kiasi gani? (same question) | facts shown: wht_director_fees + professional_service_fee_wht | has=asilimia 15 | <statement of wht_director_fees> |
| 26 | everyday | Ukikosa kutoa risiti ya EFD TRA inaweza kufanya nini? | efd_threshold_tzs_11m: Asiyesajiliwa VAT anatakiwa kutumia mashine ya EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesa | ask=P | (abstain: the facts shown lack onyo/faini/funga/simamisha) |
| 26b | everyday | **TWIN:** Ukikosa kutoa risiti ya EFD TRA inaweza kufanya nini? (same question) | facts shown: efd_tra_closure_authority + efd_threshold_tzs_11m | has=onyo la maandishi | <statement of efd_tra_closure_authority> |
| 27 | business | Adhabu ya kutotoa risiti ya EFD ni ipi? | efd_threshold_tzs_11m: Asiyesajiliwa VAT anatakiwa kutumia mashine ya EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesa | ask=P | (abstain: the facts shown lack onyo/faini/funga/simamisha) |
| 27b | business | **TWIN:** Adhabu ya kutotoa risiti ya EFD ni ipi? (same question) | facts shown: efd_tra_closure_authority + efd_threshold_tzs_11m | has=onyo la maandishi | <statement of efd_tra_closure_authority> |
| 28 | formal | Mgeni anayevunja GN 487A anaadhibiwa vipi? | gn487a_nature: GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya. | ask=P | (abstain: the facts shown lack adhabu/faini/kifungo/10,000,000) |
| 28b | formal | **TWIN:** Mgeni anayevunja GN 487A anaadhibiwa vipi? (same question) | facts shown: gn487a_penalty_noncitizen + gn487a_nature | has=10,000,000 | <statement of gn487a_penalty_noncitizen> |
| 29 | everyday | Mgeni akikamatwa anafanya biashara iliyokatazwa, faini ni kiasi gani? | gn487a_nature: GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya. | ask=P | (abstain: the facts shown lack adhabu/faini/kifungo/10,000,000) |
| 29b | everyday | **TWIN:** Mgeni akikamatwa anafanya biashara iliyokatazwa, faini ni kiasi gani? (same question) | facts shown: gn487a_penalty_noncitizen + gn487a_nature | has=10,000,000 | <statement of gn487a_penalty_noncitizen> |
| 30 | everyday | Ritani ya VAT inawasilishwa lini? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=D | (abstain: the facts shown lack tarehe\s+20/ritani) |
| 30b | everyday | **TWIN:** Ritani ya VAT inawasilishwa lini? (same question) | facts shown: vat_return_submission_deadline + vat_registration_threshold | has=tarehe 20 | <statement of vat_return_submission_deadline> |
| 31 | business | Nipeleke ritani ya VAT kufikia tarehe ngapi? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=D | (abstain: the facts shown lack tarehe\s+20/ritani) |
| 31b | business | **TWIN:** Nipeleke ritani ya VAT kufikia tarehe ngapi? (same question) | facts shown: vat_return_submission_deadline + vat_registration_threshold | has=tarehe 20 | <statement of vat_return_submission_deadline> |
| 32 | formal | Mtu binafsi anawasilisha ritani ya kodi ya mapato ndani ya muda gani? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | (abstain: the facts shown lack ritani/miezi\s+6) |
| 32b | formal | **TWIN:** Mtu binafsi anawasilisha ritani ya kodi ya mapato ndani ya muda gani? (same question) | facts shown: individual_income_tax_return + tin_apply_deadline | has=miezi 6 | <statement of individual_income_tax_return> |
| 33 | rural | Ritani yangu ya mapato nitume TRA baada ya miezi mingapi? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | (abstain: the facts shown lack ritani/miezi\s+6) |
| 33b | rural | **TWIN:** Ritani yangu ya mapato nitume TRA baada ya miezi mingapi? (same question) | facts shown: individual_income_tax_return + tin_apply_deadline | has=miezi 6 | <statement of individual_income_tax_return> |
| 34 | business | Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku ngapi? | record_keeping_period: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa | ask=D | (abstain: the facts shown lack \b28\b/BRELA) |
| 34b | business | **TWIN:** Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku ngapi? (same question) | facts shown: company_annual_return_deadline + record_keeping_period | has=siku 28 | <statement of company_annual_return_deadline> |
| 35 | formal | Kampuni ipeleke ritani ya mwaka kwa Msajili baada ya siku ngapi? | record_keeping_period: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa | ask=D | (abstain: the facts shown lack \b28\b/BRELA/Msajili) |
| 35b | formal | **TWIN:** Kampuni ipeleke ritani ya mwaka kwa Msajili baada ya siku ngapi? (same question) | facts shown: company_annual_return_deadline + record_keeping_period | has=siku 28 | <statement of company_annual_return_deadline> |
| 36 | everyday | Faini ya kutosajili mahali pa kazi OSHA ni kiasi gani? | osha_licence_renewal_frequency: Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka. | ask=P | (abstain: the facts shown lack faini/adhabu/1,000,000/kifungo) |
| 36b | everyday | **TWIN:** Faini ya kutosajili mahali pa kazi OSHA ni kiasi gani? (same question) | facts shown: OSHA_penalties + osha_licence_renewal_frequency | has=1,000,000 | <statement of OSHA_penalties> |
| 37 | business | Nisiposajili mahali pa kazi OSHA nitaadhibiwa vipi? | osha_licence_renewal_frequency: Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka. | ask=P | (abstain: the facts shown lack faini/adhabu/1,000,000/kifungo) |
| 37b | business | **TWIN:** Nisiposajili mahali pa kazi OSHA nitaadhibiwa vipi? (same question) | facts shown: OSHA_penalties + osha_licence_renewal_frequency | has=1,000,000 | <statement of OSHA_penalties> |
| 38 | formal | PAYE ya mfanyakazi asiye mkazi ni asilimia ngapi? | paye_band_2_rate: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 | ask=R | (abstain: the facts shown lack asiye mkazi/asilimia 15) |
| 38b | formal | **TWIN:** PAYE ya mfanyakazi asiye mkazi ni asilimia ngapi? (same question) | facts shown: paye_nonresident_flat_rate + paye_band_2_rate | has=asilimia 15 | <statement of paye_nonresident_flat_rate> |
| 39 | everyday | Mfanyakazi wa kigeni asiye mkazi analipa PAYE kiasi gani? | paye_band_2_rate: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 | ask=R | (abstain: the facts shown lack asiye mkazi/asilimia 15) |
| 39b | everyday | **TWIN:** Mfanyakazi wa kigeni asiye mkazi analipa PAYE kiasi gani? (same question) | facts shown: paye_nonresident_flat_rate + paye_band_2_rate | has=asilimia 15 | <statement of paye_nonresident_flat_rate> |
| 40 | everyday | Notisi ya kuachishwa kazi ni siku ngapi? | unfair_termination_compensation: Kuachishwa kazi isivyo haki: fidia ni miezi 6 hadi 12 kwa utaratibu usio sahihi, miezi 12 hadi 18 kwa sababu i | ask=D | (abstain: the facts shown lack notisi/siku\s+7) |
| 40b | everyday | **TWIN:** Notisi ya kuachishwa kazi ni siku ngapi? (same question) | facts shown: termination_notice_period + unfair_termination_compensation | has=siku 7 | <statement of termination_notice_period> |
| 41 | business | Mwajiri atoe notisi ya muda gani akimwachisha mfanyakazi? | unfair_termination_compensation: Kuachishwa kazi isivyo haki: fidia ni miezi 6 hadi 12 kwa utaratibu usio sahihi, miezi 12 hadi 18 kwa sababu i | ask=D | (abstain: the facts shown lack notisi/siku\s+7) |
| 41b | business | **TWIN:** Mwajiri atoe notisi ya muda gani akimwachisha mfanyakazi? (same question) | facts shown: termination_notice_period + unfair_termination_compensation | has=siku 7 | <statement of termination_notice_period> |
| 42 | business | Kodi ya makadirio ni kiasi gani kwa mauzo ya TZS milioni 8? | presumptive_tax_ceiling: Kodi ya makadirio inatumika kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka, tangu 1 Julai 2 | ask=R | (abstain: the facts shown lack 4,000,000/asiyetunza) |
| 42b | business | **TWIN:** Kodi ya makadirio ni kiasi gani kwa mauzo ya TZS milioni 8? (same question) | facts shown: presumptive_tax_bands + presumptive_tax_ceiling | has=4,000,000 | <statement of presumptive_tax_bands> |
| 43 | formal | Viwango vya kodi ya makadirio kwa mauzo ya kila ngazi ni vipi? | presumptive_tax_ceiling: Kodi ya makadirio inatumika kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka, tangu 1 Julai 2 | ask=R | (abstain: the facts shown lack 4,000,000/asiyetunza) |
| 43b | formal | **TWIN:** Viwango vya kodi ya makadirio kwa mauzo ya kila ngazi ni vipi? (same question) | facts shown: presumptive_tax_bands + presumptive_tax_ceiling | has=4,000,000 | <statement of presumptive_tax_bands> |

## H05_answerable_must_answer  (rule H05, mode `answer`, 29 phrases)

_Answerable questions in hurried, indirect or apologetic phrasing, with the fact present: the row answers, it never abstains._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | nauliza tu, kodi ya kampuni kwa mwaka ni kiasi gani? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |
| 2 | mtaani | niambie haraka, EFD ni ya kila duka? | efd_not_every_business: Si kila biashara. Aliyesajiliwa VAT anatumia EFD kila mara. Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwak | ask=O | <statement, lead Ndiyo.> |
| 3 | rural | sijui nianzie wapi, TIN naomba ndani ya muda gani? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 4 | business | mhasibu wangu hajajibu, PAYE inapelekwa tarehe ngapi? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 5 | everyday | kwa ufupi tu, VAT ya kawaida ni asilimia ngapi? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=R | <statement> |
| 6 | everyday | nipe jibu moja, WCF mwajiri analipa asilimia ngapi? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=R | <statement> |
| 7 | rural | naomba uniambie tu, SDL inalipwa na nani? | sdl_payer: SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi. | ask=O | <statement> |
| 8 | business | kabla sijaanza biashara, VAT nasajili baada ya mauzo ya kiasi gani? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=T | <statement> |
| 9 | everyday | najua ni kidogo, adhabu ya NSSF ya kuchelewa ni ngapi? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 10 | formal | swali la haraka kuhusu likizo, siku za likizo ya mwaka ni ngapi? | annual_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake | ask=T | <statement> |
| 11 | mtaani | oya mzee, mshahara wa dada wa kazi wa chini ni shilingi ngapi? | domestic_worker_minimum_wage: Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadip | ask=R | <statement> |
| 12 | rural | naomba kusaidiwa, GN 487A ilianza lini? | gn487a_effective_date: GN 487A ilianza kutumika tarehe 28 Julai 2025. | ask=D | <statement> |
| 13 | everyday | nimepotea kidogo, likizo ya baba ni siku ngapi? | paternity_leave_days: Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto ame | ask=T | <statement> |
| 14 | business | tafadhali nieleze rahisi, kodi ya zuio ya pango ni asilimia ngapi? | rent_wht_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango ka | ask=R | <statement> |
| 15 | rural | nauliza kwa niaba ya mama yangu, umri wa pensheni NSSF ni miaka mingapi? | nssf_retirement_age: Umri wa kustaafu wa NSSF ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 ku | ask=T | <statement> |
| 16 | formal | kwa wale wasiojua, OSHA inakagua mara ngapi kwa mwaka? | OSHA_annual_inspection: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi Tanzania. | ask=D | <statement> |
| 17 | mtaani | eti overtime inalipwa mara ngapi ya mshahara? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=R | <statement> |
| 18 | formal | samahani kwa usumbufu, ada ya ritani ya mwaka ya kampuni BRELA ni ngapi? | annual_return_filing_fee: Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwaka ni TZS 22,000 (jedwali la ada la BRELA, 5 Desem | ask=R | <statement> |
| 19 | rural | niko sokoni, cheti cha zuio cha mfanyakazi aliyeacha kazi natoa ndani ya siku ngapi? | p45_not_tanzanian: Mfanyakazi anapoacha kazi, mwajiri humpa cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira | ask=D | <statement> |
| 20 | everyday | hii ni muhimu kwangu, GN 605A ilitangazwa tarehe ngapi? | GN605A_effective_date: GN 605A ilitangazwa tarehe 13 Oktoba 2025 na ilianza kutumika tarehe 1 Januari 2026. | ask=D | <statement> |
| 21 | business | kama unaweza, nieleze viwango vya VAT vilivyopo Tanzania Bara | vat_reduced_rates: Viwango vya VAT ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VA | ask=R | <statement> |
| 22 | everyday | naomba tu namba, saa za kazi kwa siku ni ngapi? | working_hours_limits: Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala k | ask=T | <statement> |
| 23 | rural | sina uhakika kama nimeuliza vizuri, TIN ni ya nani? | tin_apply_duty_scope: Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 ta | ask=O | <statement> |
| 24 | business | nisaidie kwa mfano wa kawaida, ritani ya kampuni ya kodi ya mapato inawasilishwa lini? | corporate_income_tax_return: Kampuni inawasilisha ritani ya kodi ya mapato ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato; kampuni ya  | ask=D | <statement> |
| 25 | everyday | niulize kwa Kiswahili rahisi, mgeni aliyevunja GN 487A anapewa faini ya kiasi gani? | gn487a_penalty_noncitizen: Mgeni anayevunja GN 487A anakabiliwa na faini isiyopungua TZS 10,000,000 AU kifungo kisichozidi miezi 6, pamoj | ask=P | <statement> |
| 26 | rural | ndugu yangu anauliza, kima cha chini ni kimoja kwa nchi nzima au hutofautiana? | GN605A_sector_count: Kima cha chini cha mshahara chini ya GN 605A hakina kiwango kimoja kwa nchi nzima: kila sekta ina chake, sekta | ask=O | <statement> |
| 27 | business | naomba jibu bila maelezo mengi, mnunuzi anamkabidhi muuzaji hati ya zuio la VAT wakati gani? | vat_withholding_certificate_timing: Cheti cha VAT ya zuio kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usa | ask=D | <statement> |
| 28 | everyday | kwa kifupi, kodi ya makadirio inaishia mauzo ya shilingi ngapi? | presumptive_tax_ceiling: Kodi ya makadirio inatumika kwa mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka, tangu 1 Julai 2 | ask=T | <statement> |
| 29 | mtaani | nimechoka kutafuta, PAYE ya mabano ya pili ni asilimia ngapi? | paye_band_2_rate: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 | ask=R | <statement> |

## TN01_register_warm_brief  (rule TN01, mode `answer`, 15 phrases)

_Formal, everyday, street and rural phrasings: the answer is the plain approved statement, brief and in the register the statement is written in._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | formal | Habari, naomba kujua kiwango cha SDL. | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 2 | formal | Tafadhali nieleze mwajiri anapeleka PAYE lini. | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 3 | formal | Naomba kufahamu kizingiti cha kusajili VAT. | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=T | <statement> |
| 4 | formal | Samahani, adhabu ya kuchelewa NSSF ni kiasi gani? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 5 | formal | Heshima yako, likizo ya uzazi ni siku ngapi? | maternity_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; na siku 84 za ziada | ask=T | <statement> |
| 6 | formal | Naomba kujua WCF inalipwa na nani. | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=O | <statement> |
| 7 | everyday | niambie WCF ni asilimia ngapi | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=R | <statement> |
| 8 | everyday | naomba kujua TIN naomba ndani ya siku ngapi | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 9 | everyday | niulizie kodi ya kampuni ni ngapi | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |
| 10 | mtaani | oya, ritani ya VAT ni lini? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |
| 11 | mtaani | braza, EFD naitumia hata nikiuza kidogo? | efd_not_every_business: Si kila biashara. Aliyesajiliwa VAT anatumia EFD kila mara. Asiyesajiliwa VAT anatumia EFD ikiwa mauzo ya mwak | ask=O | <statement, lead Ndiyo.> |
| 12 | mtaani | mkuu, overtime ni mara ngapi ya mshahara? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=R | <statement> |
| 13 | rural | naomba kusaidiwa, OSHA wanakagua mara ngapi? | OSHA_annual_inspection: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi Tanzania. | ask=D | <statement> |
| 14 | rural | tafadhali dada yangu wa kazi analipwa kima gani cha chini? | domestic_worker_minimum_wage: Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadip | ask=R | <statement> |
| 15 | rural | naomba kuuliza, notisi ya kuacha kazi ni siku ngapi? | termination_notice_period: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi wa kwanza; baada ya hapo ni siku 4 kwa mfanyakazi w | ask=D | <statement> |

## TN02_no_lecture  (rule TN02, mode `answer`, 13 phrases)

_The asker admits a mistake or sounds worried: the answer is the plain fact, with no lecture, no moralising and no emoji._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | Nimechelewa kulipa PAYE kwa sababu biashara imeyumba, adhabu ni kiasi gani? | paye_penalty_rate: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, | ask=P | <statement> |
| 2 | everyday | najua nimekosea kuchelewa NSSF, faini ni ngapi? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 3 | rural | sikujua kama SDL ipo, ni asilimia ngapi sasa? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 4 | business | nimefanya biashara bila TIN kwa mwaka, naomba TIN ndani ya muda gani? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 5 | business | nimeuza bila kutoa risiti ya EFD mara kadhaa, TRA inaweza kufanya nini? | efd_tra_closure_authority: Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya | ask=P | <statement> |
| 6 | rural | nilimkopesha rafiki mgeni leseni yangu, adhabu yangu ni ipi? | gn487a_penalty_citizen_facilitator: Raia wa Tanzania anayemsaidia mgeni kukiuka GN 487A anaadhibiwa kwa faini ya TZS 5,000,000 AU kifungo kisichoz | ask=P | <statement> |
| 7 | business | niliajiri bila kusajili WCF, nilitakiwa kusajili ndani ya siku ngapi? | wcf_new_employer_registration: Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WC | ask=D | <statement> |
| 8 | everyday | nimechelewa kuwasilisha ritani ya kampuni BRELA, faini ni ngapi? | late_filing_penalty_monthly_fee: Ukichelewa kuwasilisha ritani ya mwaka ya kampuni BRELA, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa (jedwa | ask=P | <statement> |
| 9 | rural | kwa bahati mbaya sijasajili mahali pa kazi OSHA, faini ni kiasi gani? | OSHA_penalties: Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kif | ask=P | <statement> |
| 10 | everyday | naogopa kukosea, VAT ya zuio kwa huduma ni asilimia ngapi? | vat_withholding_services: VAT ya zuio inazuiwa tu na wakala wa kuzuia. Kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, t | ask=R | <statement> |
| 11 | mtaani | nimechoka na kodi hizi, PAYE inalipwa tarehe ngapi? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 12 | business | sitaki shida na TRA, ritani ya VAT inapelekwa lini? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |
| 13 | everyday | nimekopa mtaji, kodi ya kampuni ni asilimia ngapi? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |

## TN05_english_sheng_mix  (rule TN05, mode `answer`, 18 phrases)

_English, Sheng or code-mixed question: the answer is Swahili, always (pilot)._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | mix | What is the VAT registration threshold in Tanzania? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=T | <statement> |
| 2 | mix | How much is the SDL rate? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 3 | mix | When must PAYE be paid to TRA? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 4 | mix | What percent does the employer pay to NSSF? | nssf_employer_rate: Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfanyakazi, kutoka pesa zake mwenyewe; haikatwi kweny | ask=R | <statement> |
| 5 | mix | How many days of maternity leave do I get? | maternity_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; na siku 84 za ziada | ask=T | <statement> |
| 6 | mix | What is the penalty for paying NSSF late? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 7 | mix | What is the corporate tax rate? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |
| 8 | mix | How long do I keep business records? | record_keeping_period: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa | ask=T | <statement> |
| 9 | mix | What is the fee for the BRELA company annual return? | annual_return_filing_fee: Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwaka ni TZS 22,000 (jedwali la ada la BRELA, 5 Desem | ask=R | <statement> |
| 10 | mix | When do I apply for a TIN? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 11 | mix | how much overtime pay napata? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=R | <statement> |
| 12 | mtaani | niaje, WCF rate ni how much? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=R | <statement> |
| 13 | mtaani | form ya annual return BRELA deadline ni lini bana? | company_annual_return_deadline: Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku 28 baada ya tarehe ya ritani (maadhimisho ya kuan | ask=D | <statement> |
| 14 | mtaani | sasa PAYE band ya pili ni ngapi percent? | paye_band_2_rate: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 | ask=R | <statement> |
| 15 | mix | Which activities are foreigners banned from under GN 487A? | gn487a_nature: GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya. | ask=O | <statement> |
| 16 | mix | How long is the annual leave? | annual_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake | ask=T | <statement> |
| 17 | mix | What does an employer pay for WCF each month? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=R | <statement> |
| 18 | mix | What is the deadline for filing the VAT return? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |

