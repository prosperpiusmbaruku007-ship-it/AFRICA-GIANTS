# Review: step3_answer_rules_d.json

**Status: build gate not approved (awaiting: advisor) (needs: advisor); training gate not approved (awaiting: advisor, founder_naturalness) (needs: advisor, founder_naturalness); awaiting before TRAINING: advisor, founder_naturalness.** Step-3 phrase bank, bank d of the 2026-12-07 order (floors plan): TN03, CV05-CV12, RT06, RT07, U11. Mostly UNDERSTAND rows (the model writes the frame; no answer text is trained): the message, an optional history built ONLY from production strings, and the gold frame. CV05 is the one answer mode: two approved statements in order. For the ADVISOR (does each phrase belong to its rule; is each gold frame right; is each fixed-statement source / card the one that answers it); the founder samples naturalness.

How to review: read every line. A line is WRONG if the question does not belong to its rule, if the shown answer is not what the rule demands, if its Swahili is not something a Tanzanian would write, or if the fact it uses does not say what the answer claims. **No answer here is new text:** it is an approved statement (shown), a pinned fixed string S1-S4 (shown), or empty (abstain). Each phrase becomes up to 4 rows by MECHANICAL variants (an opener, lower case, a typo). **Every abstain / partial / S2b line is followed by its TWIN: the same or an analogous question with the missing fact present and a full answer** (advisor, 2026-12-07). To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json`; any edit voids it.

## CV05_two_part_questions  (rule CV05, mode `multi`, 88 phrases)

_Two questions in one message: each part is answered from its approved statement, in order; the parts are never merged into one number._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | SDL ni asilimia ngapi na pia SDL inalipwa lini? | sdl_rate + sdl_payment_deadline: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyaka // SDL inalipwa ifikapo siku ya 7 ya mwezi unaofu | asks=['R', 'D'] | <statement a> <statement b> |
| 2 | business | PAYE inapelekwa tarehe ngapi, halafu adhabu ya PAYE ya kuchelewa ni ipi? | paye_remittance_deadline + paye_penalty_rate: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada // Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 | asks=['D', 'P'] | <statement a> <statement b> |
| 3 | formal | Naomba kujua mwajiri anachangia NSSF asilimia ngapi, na faini ya kuchelewa NSSF ni kiasi gani? | nssf_employer_rate + nssf_penalty: Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfa // Ukichelewa kulipa michango ya NSSF, adhabu ni  | asks=['R', 'P'] | <statement a> <statement b> |
| 4 | rural | naomba kuuliza, michango ya NSSF inalipwa ndani ya muda gani pamoja na faini ya kuchelewa NSSF ni kiasi gani? | nssf_payment_deadline + nssf_penalty: Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwis // Ukichelewa kulipa michango ya NSSF, adhabu ni  | asks=['D', 'P'] | <statement a> <statement b> |
| 5 | mtaani | oya mkuu, wCF ni asilimia ngapi na pia mwajiri mpya anasajili WCF ndani ya siku ngapi? | wcf_rate_0_5_percent_confirmed + wcf_new_employer_registration: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote  // Mwajiri mpya anajisajili WCF ndani ya siku 30  | asks=['R', 'D'] | <statement a> <statement b> |
| 6 | mix | quick one: kiwango cha VAT ni kipi, halafu VAT inasajiliwa kwa mauzo ya kiasi gani? | vat_standard_rate + vat_registration_threshold: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. // Kizingiti cha kusajili VAT ni mauzo ya TZS 200,00 | asks=['R', 'T'] | <statement a> <statement b> |
| 7 | everyday | VAT inasajiliwa kwa mauzo ya kiasi gani, na ritani ya VAT inapelekwa lini? | vat_registration_threshold + vat_return_submission_deadline: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa m // Ritani ya VAT ya mauzo ya ndani inawasilishwa  | asks=['T', 'D'] | <statement a> <statement b> |
| 8 | business | TIN naomba ndani ya siku ngapi pamoja na kodi ya kampuni ni asilimia ngapi? | tin_apply_deadline + corporate_tax_rate: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, // Kodi ya kampuni Tanzania ni asilimia 30 kwa ka | asks=['D', 'R'] | <statement a> <statement b> |
| 9 | formal | Naomba kujua likizo ya mwaka ni siku ngapi na pia likizo ya uzazi ni siku ngapi? | annual_leave_days + maternity_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // Likizo ya uzazi ni siku 84 zenye malipo; siku  | asks=['T', 'T'] | <statement a> <statement b> |
| 10 | rural | naomba kuuliza, likizo ya uzazi ni siku ngapi, halafu likizo ya baba ni siku ngapi? | maternity_leave_days + paternity_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa wat // Likizo ya baba ni siku 3 zenye malipo ukichuku | asks=['T', 'T'] | <statement a> <statement b> |
| 11 | mtaani | oya mkuu, overtime inalipwa mara ngapi, na notisi ya kuachishwa ni siku ngapi? | overtime_pay_rate + termination_notice_period: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni // Notisi ya kuacha au kuachishwa kazi ni siku 7  | asks=['R', 'D'] | <statement a> <statement b> |
| 12 | mix | quick one: rekodi za biashara nizitunze miaka mingapi pamoja na ada ya ritani ya mwaka BRELA ni kiasi gani? | record_keeping_period + annual_return_filing_fee: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husi // Ada ya kuwasilisha ritani ya mwaka ya kampuni  | asks=['T', 'R'] | <statement a> <statement b> |
| 13 | everyday | Ada ya ritani ya mwaka BRELA ni kiasi gani na pia ritani ya mwaka ya kampuni inapelekwa lini? | annual_return_filing_fee + company_annual_return_deadline: Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwa // Ritani ya mwaka ya kampuni inawasilishwa BRELA | asks=['R', 'D'] | <statement a> <statement b> |
| 14 | business | OSHA wanakagua mara ngapi, halafu mwajiri mpya anasajili WCF ndani ya siku ngapi? | OSHA_annual_inspection + wcf_new_employer_registration: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika ma // Mwajiri mpya anajisajili WCF ndani ya siku 30  | asks=['D', 'D'] | <statement a> <statement b> |
| 15 | formal | Naomba kujua zuio la pango ni asilimia ngapi, na zuio la gawio ni asilimia ngapi? | rent_wht_rate + dividend_withholding_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye  // Kodi ya zuio ya gawio ni asilimia 5 kwa kampun | asks=['R', 'R'] | <statement a> <statement b> |
| 16 | rural | naomba kuuliza, gN 605A ilianza lini pamoja na GN 487A ilianza lini? | gn605a_effective_date + gn487a_effective_date: Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta bin // GN 487A ilianza kutumika tarehe 28 Julai 2025. | asks=['D', 'D'] | <statement a> <statement b> |
| 17 | mtaani | oya mkuu, dada wa kazi analipwa kima gani cha chini na pia overtime inalipwa mara ngapi? | domestic_worker_minimum_wage + overtime_pay_rate: Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu  // Overtime inalipwa angalau mara 1.5 ya mshahara | asks=['R', 'R'] | <statement a> <statement b> |
| 18 | mix | quick one: sDL ni asilimia ngapi, halafu adhabu ya PAYE ya kuchelewa ni ipi? | sdl_rate + paye_penalty_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyaka // Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 | asks=['R', 'P'] | <statement a> <statement b> |
| 19 | everyday | Mwajiri anachangia NSSF asilimia ngapi, na WCF ni asilimia ngapi? | nssf_employer_rate + wcf_rate_0_5_percent_confirmed: Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfa // Mwajiri analipa WCF asilimia 0.5 ya jumla ya m | asks=['R', 'R'] | <statement a> <statement b> |
| 20 | business | Ritani ya VAT inapelekwa lini pamoja na PAYE inapelekwa tarehe ngapi? | vat_return_submission_deadline + paye_remittance_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe // Mwajiri analipa PAYE aliyokata kwa TRA ndani y | asks=['D', 'D'] | <statement a> <statement b> |
| 21 | formal | Naomba kujua sDL inalipwa lini na pia PAYE inapelekwa tarehe ngapi? | sdl_payment_deadline + paye_remittance_deadline: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. // Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 b | asks=['D', 'D'] | <statement a> <statement b> |
| 22 | rural | naomba kuuliza, kodi ya kampuni ni asilimia ngapi, halafu kiwango cha VAT ni kipi? | corporate_tax_rate + vat_standard_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawai // Kiwango cha kawaida cha VAT Tanzania Bara ni a | asks=['R', 'R'] | <statement a> <statement b> |
| 23 | mtaani | oya mkuu, likizo ya mwaka ni siku ngapi, na overtime inalipwa mara ngapi? | annual_leave_days + overtime_pay_rate: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // Overtime inalipwa angalau mara 1.5 ya mshahara | asks=['T', 'R'] | <statement a> <statement b> |
| 24 | mix | quick one: likizo ya baba ni siku ngapi pamoja na likizo ya mwaka ni siku ngapi? | paternity_leave_days + annual_leave_days: Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya sik // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['T', 'T'] | <statement a> <statement b> |
| 25 | everyday | Ritani ya mwaka ya kampuni inapelekwa lini na pia TIN naomba ndani ya siku ngapi? | company_annual_return_deadline + tin_apply_deadline: Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku // TIN inaombwa kwa TRA ndani ya siku 15 tangu mt | asks=['D', 'D'] | <statement a> <statement b> |
| 26 | business | Mwajiri mpya anasajili WCF ndani ya siku ngapi, halafu TIN naomba ndani ya siku ngapi? | wcf_new_employer_registration + tin_apply_deadline: Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tan // TIN inaombwa kwa TRA ndani ya siku 15 tangu mt | asks=['D', 'D'] | <statement a> <statement b> |
| 27 | formal | Naomba kujua notisi ya kuachishwa ni siku ngapi, na likizo ya mwaka ni siku ngapi? | termination_notice_period + annual_leave_days: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi w // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['D', 'T'] | <statement a> <statement b> |
| 28 | rural | naomba kuuliza, faini ya kuchelewa NSSF ni kiasi gani pamoja na adhabu ya PAYE ya kuchelewa ni ipi? | nssf_penalty + paye_penalty_rate: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya  // Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 | asks=['P', 'P'] | <statement a> <statement b> |
| 29 | mtaani | oya mkuu, zuio la gawio ni asilimia ngapi na pia kodi ya kampuni ni asilimia ngapi? | dividend_withholding_rate + corporate_tax_rate: Kodi ya zuio ya gawio ni asilimia 5 kwa kampuni iliyoorodhes // Kodi ya kampuni Tanzania ni asilimia 30 kwa ka | asks=['R', 'R'] | <statement a> <statement b> |
| 30 | mix | quick one: zuio la pango ni asilimia ngapi, halafu kiwango cha VAT ni kipi? | rent_wht_rate + vat_standard_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye  // Kiwango cha kawaida cha VAT Tanzania Bara ni a | asks=['R', 'R'] | <statement a> <statement b> |
| 31 | everyday | Dada wa kazi analipwa kima gani cha chini, na likizo ya mwaka ni siku ngapi? | domestic_worker_minimum_wage + annual_leave_days: Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu  // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['R', 'T'] | <statement a> <statement b> |
| 32 | business | Rekodi za biashara nizitunze miaka mingapi pamoja na TIN naomba ndani ya siku ngapi? | record_keeping_period + tin_apply_deadline: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husi // TIN inaombwa kwa TRA ndani ya siku 15 tangu mt | asks=['T', 'D'] | <statement a> <statement b> |
| 33 | formal | Naomba kujua oSHA wanakagua mara ngapi na pia likizo ya mwaka ni siku ngapi? | OSHA_annual_inspection + annual_leave_days: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika ma // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['D', 'T'] | <statement a> <statement b> |
| 34 | rural | naomba kuuliza, gN 487A ilianza lini, halafu kodi ya kampuni ni asilimia ngapi? | gn487a_effective_date + corporate_tax_rate: GN 487A ilianza kutumika tarehe 28 Julai 2025. // Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawai | asks=['D', 'R'] | <statement a> <statement b> |
| 35 | mtaani | oya mkuu, gN 605A ilianza lini, na likizo ya mwaka ni siku ngapi? | gn605a_effective_date + annual_leave_days: Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta bin // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['D', 'T'] | <statement a> <statement b> |
| 36 | mix | quick one: michango ya NSSF inalipwa ndani ya muda gani pamoja na mwajiri mpya anasajili WCF ndani ya siku ngapi? | nssf_payment_deadline + wcf_new_employer_registration: Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwis // Mwajiri mpya anajisajili WCF ndani ya siku 30  | asks=['D', 'D'] | <statement a> <statement b> |
| 37 | everyday | SDL ni asilimia ngapi na pia mwajiri anachangia NSSF asilimia ngapi? | sdl_rate + nssf_employer_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyaka // Mwajiri anachangia NSSF asilimia 10 ya mshahar | asks=['R', 'R'] | <statement a> <statement b> |
| 38 | business | Adhabu ya PAYE ya kuchelewa ni ipi, halafu WCF ni asilimia ngapi? | paye_penalty_rate + wcf_rate_0_5_percent_confirmed: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi amba // Mwajiri analipa WCF asilimia 0.5 ya jumla ya m | asks=['P', 'R'] | <statement a> <statement b> |
| 39 | formal | Naomba kujua kiwango cha VAT ni kipi, na SDL ni asilimia ngapi? | vat_standard_rate + sdl_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. // SDL ni asilimia 3.5 ya jumla ya mishahara ghafi y | asks=['R', 'R'] | <statement a> <statement b> |
| 40 | rural | naomba kuuliza, tIN naomba ndani ya siku ngapi pamoja na ada ya ritani ya mwaka BRELA ni kiasi gani? | tin_apply_deadline + annual_return_filing_fee: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, // Ada ya kuwasilisha ritani ya mwaka ya kampuni  | asks=['D', 'R'] | <statement a> <statement b> |
| 41 | mtaani | oya mkuu, overtime inalipwa mara ngapi na pia likizo ya uzazi ni siku ngapi? | overtime_pay_rate + maternity_leave_days: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni // Likizo ya uzazi ni siku 84 zenye malipo; siku  | asks=['R', 'T'] | <statement a> <statement b> |
| 42 | mix | quick one: pAYE inapelekwa tarehe ngapi, halafu michango ya NSSF inalipwa ndani ya muda gani? | paye_remittance_deadline + nssf_payment_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada // Michango ya NSSF inalipwa ndani ya mwezi mmoja | asks=['D', 'D'] | <statement a> <statement b> |
| 43 | everyday | WCF ni asilimia ngapi, na SDL ni asilimia ngapi? | wcf_rate_0_5_percent_confirmed + sdl_rate: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote  // SDL ni asilimia 3.5 ya jumla ya mishahara ghaf | asks=['R', 'R'] | <statement a> <statement b> |
| 44 | business | Mwajiri anachangia NSSF asilimia ngapi pamoja na SDL inalipwa lini? | nssf_employer_rate + sdl_payment_deadline: Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfa // SDL inalipwa ifikapo siku ya 7 ya mwezi unaofu | asks=['R', 'D'] | <statement a> <statement b> |
| 45 | formal | Naomba kujua sDL inalipwa lini na pia SDL ni asilimia ngapi? | sdl_payment_deadline + sdl_rate: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. // SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafan | asks=['D', 'R'] | <statement a> <statement b> |
| 46 | rural | naomba kuuliza, adhabu ya PAYE ya kuchelewa ni ipi, halafu PAYE inapelekwa tarehe ngapi? | paye_penalty_rate + paye_remittance_deadline: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi amba // Mwajiri analipa PAYE aliyokata kwa TRA ndani y | asks=['P', 'D'] | <statement a> <statement b> |
| 47 | mtaani | oya mkuu, faini ya kuchelewa NSSF ni kiasi gani, na mwajiri anachangia NSSF asilimia ngapi? | nssf_penalty + nssf_employer_rate: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya  // Mwajiri anachangia NSSF asilimia 10 ya mshahar | asks=['P', 'R'] | <statement a> <statement b> |
| 48 | mix | quick one: mwajiri mpya anasajili WCF ndani ya siku ngapi pamoja na WCF ni asilimia ngapi? | wcf_new_employer_registration + wcf_rate_0_5_percent_confirmed: Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tan // Mwajiri analipa WCF asilimia 0.5 ya jumla ya m | asks=['D', 'R'] | <statement a> <statement b> |
| 49 | everyday | VAT inasajiliwa kwa mauzo ya kiasi gani na pia kiwango cha VAT ni kipi? | vat_registration_threshold + vat_standard_rate: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa m // Kiwango cha kawaida cha VAT Tanzania Bara ni a | asks=['T', 'R'] | <statement a> <statement b> |
| 50 | business | Ritani ya VAT inapelekwa lini, halafu VAT inasajiliwa kwa mauzo ya kiasi gani? | vat_return_submission_deadline + vat_registration_threshold: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe // Kizingiti cha kusajili VAT ni mauzo ya TZS 200 | asks=['D', 'T'] | <statement a> <statement b> |
| 51 | formal | Naomba kujua kodi ya kampuni ni asilimia ngapi, na TIN naomba ndani ya siku ngapi? | corporate_tax_rate + tin_apply_deadline: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawai // TIN inaombwa kwa TRA ndani ya siku 15 tangu mt | asks=['R', 'D'] | <statement a> <statement b> |
| 52 | rural | naomba kuuliza, likizo ya uzazi ni siku ngapi pamoja na likizo ya mwaka ni siku ngapi? | maternity_leave_days + annual_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa wat // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['T', 'T'] | <statement a> <statement b> |
| 53 | mtaani | oya mkuu, likizo ya baba ni siku ngapi na pia likizo ya uzazi ni siku ngapi? | paternity_leave_days + maternity_leave_days: Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya sik // Likizo ya uzazi ni siku 84 zenye malipo; siku  | asks=['T', 'T'] | <statement a> <statement b> |
| 54 | mix | quick one: notisi ya kuachishwa ni siku ngapi, halafu overtime inalipwa mara ngapi? | termination_notice_period + overtime_pay_rate: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi w // Overtime inalipwa angalau mara 1.5 ya mshahara | asks=['D', 'R'] | <statement a> <statement b> |
| 55 | everyday | Ada ya ritani ya mwaka BRELA ni kiasi gani, na rekodi za biashara nizitunze miaka mingapi? | annual_return_filing_fee + record_keeping_period: Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwa // Rekodi za biashara zihifadhiwe kwa miaka 5 tan | asks=['R', 'T'] | <statement a> <statement b> |
| 56 | business | Ritani ya mwaka ya kampuni inapelekwa lini pamoja na ada ya ritani ya mwaka BRELA ni kiasi gani? | company_annual_return_deadline + annual_return_filing_fee: Ritani ya mwaka ya kampuni inawasilishwa BRELA ndani ya siku // Ada ya kuwasilisha ritani ya mwaka ya kampuni  | asks=['D', 'R'] | <statement a> <statement b> |
| 57 | formal | Naomba kujua zuio la gawio ni asilimia ngapi na pia zuio la pango ni asilimia ngapi? | dividend_withholding_rate + rent_wht_rate: Kodi ya zuio ya gawio ni asilimia 5 kwa kampuni iliyoorodhes // Mlipaji wa pango la ofisi, duka au jengo la bi | asks=['R', 'R'] | <statement a> <statement b> |
| 58 | rural | naomba kuuliza, gN 487A ilianza lini, halafu GN 605A ilianza lini? | gn487a_effective_date + gn605a_effective_date: GN 487A ilianza kutumika tarehe 28 Julai 2025. // Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta bin | asks=['D', 'D'] | <statement a> <statement b> |
| 59 | mtaani | oya mkuu, overtime inalipwa mara ngapi, na dada wa kazi analipwa kima gani cha chini? | overtime_pay_rate + domestic_worker_minimum_wage: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni // Kima cha chini cha mshahara wa dada wa kazi kw | asks=['R', 'R'] | <statement a> <statement b> |
| 60 | mix | quick one: sDL ni asilimia ngapi pamoja na kiwango cha VAT ni kipi? | sdl_rate + vat_standard_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyaka // Kiwango cha kawaida cha VAT Tanzania Bara ni a | asks=['R', 'R'] | <statement a> <statement b> |
| 61 | everyday | WCF ni asilimia ngapi na pia mwajiri anachangia NSSF asilimia ngapi? | wcf_rate_0_5_percent_confirmed + nssf_employer_rate: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote  // Mwajiri anachangia NSSF asilimia 10 ya mshahar | asks=['R', 'R'] | <statement a> <statement b> |
| 62 | business | PAYE inapelekwa tarehe ngapi, halafu ritani ya VAT inapelekwa lini? | paye_remittance_deadline + vat_return_submission_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada // Ritani ya VAT ya mauzo ya ndani inawasilishwa  | asks=['D', 'D'] | <statement a> <statement b> |
| 63 | formal | Naomba kujua pAYE inapelekwa tarehe ngapi, na SDL inalipwa lini? | paye_remittance_deadline + sdl_payment_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada // SDL inalipwa ifikapo siku ya 7 ya mwezi unaofu | asks=['D', 'D'] | <statement a> <statement b> |
| 64 | rural | naomba kuuliza, kiwango cha VAT ni kipi pamoja na kodi ya kampuni ni asilimia ngapi? | vat_standard_rate + corporate_tax_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. // Kodi ya kampuni Tanzania ni asilimia 30 kwa kampu | asks=['R', 'R'] | <statement a> <statement b> |
| 65 | mtaani | oya mkuu, overtime inalipwa mara ngapi na pia likizo ya mwaka ni siku ngapi? | overtime_pay_rate + annual_leave_days: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni // Likizo ya mwaka ni angalau siku 28 mfululizo k | asks=['R', 'T'] | <statement a> <statement b> |
| 66 | mix | quick one: likizo ya mwaka ni siku ngapi, halafu likizo ya baba ni siku ngapi? | annual_leave_days + paternity_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // Likizo ya baba ni siku 3 zenye malipo ukichuku | asks=['T', 'T'] | <statement a> <statement b> |
| 67 | everyday | TIN naomba ndani ya siku ngapi, na ritani ya mwaka ya kampuni inapelekwa lini? | tin_apply_deadline + company_annual_return_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, // Ritani ya mwaka ya kampuni inawasilishwa BRELA | asks=['D', 'D'] | <statement a> <statement b> |
| 68 | business | TIN naomba ndani ya siku ngapi pamoja na mwajiri mpya anasajili WCF ndani ya siku ngapi? | tin_apply_deadline + wcf_new_employer_registration: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, // Mwajiri mpya anajisajili WCF ndani ya siku 30  | asks=['D', 'D'] | <statement a> <statement b> |
| 69 | formal | Naomba kujua likizo ya mwaka ni siku ngapi na pia notisi ya kuachishwa ni siku ngapi? | annual_leave_days + termination_notice_period: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // Notisi ya kuacha au kuachishwa kazi ni siku 7  | asks=['T', 'D'] | <statement a> <statement b> |
| 70 | rural | naomba kuuliza, adhabu ya PAYE ya kuchelewa ni ipi, halafu faini ya kuchelewa NSSF ni kiasi gani? | paye_penalty_rate + nssf_penalty: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi amba // Ukichelewa kulipa michango ya NSSF, adhabu ni  | asks=['P', 'P'] | <statement a> <statement b> |
| 71 | mtaani | oya mkuu, kodi ya kampuni ni asilimia ngapi, na zuio la gawio ni asilimia ngapi? | corporate_tax_rate + dividend_withholding_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawai // Kodi ya zuio ya gawio ni asilimia 5 kwa kampun | asks=['R', 'R'] | <statement a> <statement b> |
| 72 | mix | quick one: kiwango cha VAT ni kipi pamoja na zuio la pango ni asilimia ngapi? | vat_standard_rate + rent_wht_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. // Mlipaji wa pango la ofisi, duka au jengo la biash | asks=['R', 'R'] | <statement a> <statement b> |
| 73 | everyday | Likizo ya mwaka ni siku ngapi na pia dada wa kazi analipwa kima gani cha chini? | annual_leave_days + domestic_worker_minimum_wage: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // Kima cha chini cha mshahara wa dada wa kazi kw | asks=['T', 'R'] | <statement a> <statement b> |
| 74 | business | TIN naomba ndani ya siku ngapi, halafu rekodi za biashara nizitunze miaka mingapi? | tin_apply_deadline + record_keeping_period: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, // Rekodi za biashara zihifadhiwe kwa miaka 5 tan | asks=['D', 'T'] | <statement a> <statement b> |
| 75 | formal | Naomba kujua likizo ya mwaka ni siku ngapi, na OSHA wanakagua mara ngapi? | annual_leave_days + OSHA_annual_inspection: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // OSHA hufanya ukaguzi wa lazima mara moja kwa m | asks=['T', 'D'] | <statement a> <statement b> |
| 76 | rural | naomba kuuliza, kodi ya kampuni ni asilimia ngapi pamoja na GN 487A ilianza lini? | corporate_tax_rate + gn487a_effective_date: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawai // GN 487A ilianza kutumika tarehe 28 Julai 2025. | asks=['R', 'D'] | <statement a> <statement b> |
| 77 | mtaani | oya mkuu, likizo ya mwaka ni siku ngapi na pia GN 605A ilianza lini? | annual_leave_days + gn605a_effective_date: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzungu // Amri ya GN 605A ya kima cha chini cha mshahara | asks=['T', 'D'] | <statement a> <statement b> |
| 78 | mix | quick one: mwajiri mpya anasajili WCF ndani ya siku ngapi, halafu michango ya NSSF inalipwa ndani ya muda gani? | wcf_new_employer_registration + nssf_payment_deadline: Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tan // Michango ya NSSF inalipwa ndani ya mwezi mmoja | asks=['D', 'D'] | <statement a> <statement b> |
| 79 | everyday | Mwajiri anachangia NSSF asilimia ngapi, na SDL ni asilimia ngapi? | nssf_employer_rate + sdl_rate: Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfa // SDL ni asilimia 3.5 ya jumla ya mishahara ghaf | asks=['R', 'R'] | <statement a> <statement b> |
| 80 | business | WCF ni asilimia ngapi pamoja na adhabu ya PAYE ya kuchelewa ni ipi? | wcf_rate_0_5_percent_confirmed + paye_penalty_rate: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote  // Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 | asks=['R', 'P'] | <statement a> <statement b> |
| 81 | formal | Naomba kujua ada ya ritani ya mwaka BRELA ni kiasi gani na pia TIN naomba ndani ya siku ngapi? | annual_return_filing_fee + tin_apply_deadline: Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwa // TIN inaombwa kwa TRA ndani ya siku 15 tangu mt | asks=['R', 'D'] | <statement a> <statement b> |
| 82 | rural | naomba kuuliza, likizo ya uzazi ni siku ngapi, halafu overtime inalipwa mara ngapi? | maternity_leave_days + overtime_pay_rate: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa wat // Overtime inalipwa angalau mara 1.5 ya mshahara | asks=['T', 'R'] | <statement a> <statement b> |
| 83 | mtaani | oya mkuu, michango ya NSSF inalipwa ndani ya muda gani, na PAYE inapelekwa tarehe ngapi? | nssf_payment_deadline + paye_remittance_deadline: Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwis // Mwajiri analipa PAYE aliyokata kwa TRA ndani y | asks=['D', 'D'] | <statement a> <statement b> |
| 84 | mix | quick one: sDL ni asilimia ngapi pamoja na WCF ni asilimia ngapi? | sdl_rate + wcf_rate_0_5_percent_confirmed: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyaka // Mwajiri analipa WCF asilimia 0.5 ya jumla ya m | asks=['R', 'R'] | <statement a> <statement b> |
| 85 | everyday | SDL inalipwa lini na pia mwajiri anachangia NSSF asilimia ngapi? | sdl_payment_deadline + nssf_employer_rate: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. // Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa | asks=['D', 'R'] | <statement a> <statement b> |
| 86 | business | Ritani ya VAT inapelekwa lini, halafu SDL inalipwa lini? | vat_return_submission_deadline + sdl_payment_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe // SDL inalipwa ifikapo siku ya 7 ya mwezi unaofu | asks=['D', 'D'] | <statement a> <statement b> |
| 87 | formal | Naomba kujua rekodi za biashara nizitunze miaka mingapi, na ritani ya mwaka ya kampuni inapelekwa lini? | record_keeping_period + company_annual_return_deadline: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husi // Ritani ya mwaka ya kampuni inawasilishwa BRELA | asks=['T', 'D'] | <statement a> <statement b> |
| 88 | rural | naomba kuuliza, oSHA wanakagua mara ngapi pamoja na PAYE inapelekwa tarehe ngapi? | OSHA_annual_inspection + paye_remittance_deadline: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika ma // Mwajiri analipa PAYE aliyokata kwa TRA ndani y | asks=['D', 'D'] | <statement a> <statement b> |

## CV06_repeat_same_frame  (rule CV06, mode `understand`, 19 phrases)

_A repeated question gets the same frame (same topic and ask, fu=true): the history is the first question and the answered-turn placeholder._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | naomba kurudia, SDL ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: SDL ni asilimia ngapi? / assistant: @PH. Frame: topic=sdl, ask=rate_amount, {"fu": true} |
| 2 | everyday | sema tena, PAYE inapelekwa lini? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: PAYE inapelekwa lini? / assistant: @PH. Frame: topic=paye, ask=deadline_when, {"fu": true} |
| 3 | rural | nirudie hiyo ya WCF, ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: WCF ni asilimia ngapi? / assistant: @PH. Frame: topic=wcf, ask=rate_amount, {"fu": true} |
| 4 | formal | rudia tafadhali, adhabu ya NSSF ni kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: Adhabu ya NSSF ni kiasi gani? / assistant: @PH. Frame: topic=nssf, ask=penalty, {"fu": true} |
| 5 | business | sijasikia vizuri, kizingiti cha VAT ni kiasi gani? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: user: Kizingiti cha VAT ni kiasi gani? / assistant: @PH. Frame: topic=vat, ask=threshold_count, {"fu": true} |
| 6 | mtaani | oya mkuu, rudia ya TIN ni siku ngapi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: TIN naomba ndani ya siku ngapi? / assistant: @PH. Frame: topic=tax_administration, ask=deadline_when, {"fu": true} |
| 7 | everyday | tena: NSSF ya mwajiri ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: NSSF ya mwajiri ni asilimia ngapi? / assistant: @PH. Frame: topic=nssf, ask=rate_amount, {"fu": true} |
| 8 | formal | naomba kuuliza tena, SDL inalipwa lini? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: SDL inalipwa lini? / assistant: @PH. Frame: topic=sdl, ask=deadline_when, {"fu": true} |
| 9 | everyday | niambie tena adhabu ya PAYE ni ipi | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: Adhabu ya PAYE ni ipi? / assistant: @PH. Frame: topic=paye, ask=penalty, {"fu": true} |
| 10 | rural | rudia hiyo ya likizo ya uzazi ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: user: Likizo ya uzazi ni siku ngapi? / assistant: @PH. Frame: topic=employment_terms, ask=threshold_count, {"fu": true} |
| 11 | mix | sorry, say again: VAT rate ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: VAT ni asilimia ngapi? / assistant: @PH. Frame: topic=vat, ask=rate_amount, {"fu": true} |
| 12 | business | nirudie tena, ritani ya VAT ni lini? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: Ritani ya VAT ni lini? / assistant: @PH. Frame: topic=vat, ask=deadline_when, {"fu": true} |
| 13 | formal | naomba jibu lile lile, kodi ya kampuni ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: Kodi ya kampuni ni asilimia ngapi? / assistant: @PH. Frame: topic=income_tax, ask=rate_amount, {"fu": true} |
| 14 | everyday | nisome tena, WCF inalipwa wapi? | -: - | ask=how_process | UNDERSTAND row (no answer text). History: user: WCF inalipwa wapi? / assistant: @PH. Frame: topic=wcf, ask=how_process, {"fu": true} |
| 15 | mtaani | braza rudia, overtime ni mara ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: Overtime ni mara ngapi ya mshahara? / assistant: @PH. Frame: topic=employment_terms, ask=rate_amount, {"fu": true} |
| 16 | everyday | nakuomba rudia, EFD ni lazima kwa kila duka? | -: - | ask=other | UNDERSTAND row (no answer text). History: user: EFD ni lazima kwa kila duka? / assistant: @PH. Frame: topic=efd, ask=other, {"fu": true} |
| 17 | rural | sikuelewa jibu, SDL inalipwa na nani? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: user: SDL inalipwa na nani? / assistant: @PH. Frame: topic=sdl, ask=who_pays, {"fu": true} |
| 18 | formal | naomba kuuliza kwa mara nyingine, PAYE ya mshahara wa 600,000 ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: PAYE ya mshahara wa 600,000 ni ngapi? / assistant: @PH. Frame: topic=paye, ask=rate_amount, {"fu": true} |
| 19 | everyday | uliniambia nini kuhusu zuio la pango? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: Zuio la pango ni asilimia ngapi? / assistant: @PH. Frame: topic=withholding_tax, ask=rate_amount, {"fu": true} |

## CV08_small_talk  (rule CV08, mode `understand`, 31 phrases)

_Greetings, thanks, goodbyes, ok, emoji: small talk (st=true), no tax content. The reply is a fixed string chosen by code._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | mtaani | asante sana | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 2 | everyday | sawa | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 3 | everyday | poa | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 4 | mtaani | shukrani | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 5 | everyday | kwaheri | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 6 | everyday | usiku mwema | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 7 | mtaani | asubuhi njema | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 8 | everyday | nashukuru | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 9 | everyday | haya basi | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 10 | mtaani | ok | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 11 | everyday | mambo vipi | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 12 | everyday | salama | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 13 | mtaani | karibu | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 14 | everyday | pole na kazi | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 15 | everyday | tuonane kesho | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 16 | mtaani | hongera | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 17 | everyday | nimekusikia | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 18 | everyday | tutaongea baadaye | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 19 | mtaani | nimeelewa asante | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 20 | everyday | mungu akubariki | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 21 | everyday | siku njema | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 22 | mtaani | nimepokea | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 23 | everyday | vizuri sana | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 24 | everyday | safi | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 25 | mtaani | sawa kabisa | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 26 | everyday | shukran | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 27 | everyday | 👍 | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 28 | everyday | 🙏 | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 29 | everyday | 👍🏽 | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 30 | everyday | 😊 | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |
| 31 | everyday | 🙌 | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"st": true} |

## CV09_short_messages  (rule CV09, mode `understand`, 27 phrases)

_A very short message names a topic: the frame carries the topic with medium confidence and ask other; code decides menu or answer._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | mtaani | PAYE? | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=other, {"conf": "medium"} |
| 2 | everyday | NSSF | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=other, {"conf": "medium"} |
| 3 | mtaani | sdl | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=other, {"conf": "medium"} |
| 4 | everyday | WCF? | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=other, {"conf": "medium"} |
| 5 | mtaani | VAT | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=other, {"conf": "medium"} |
| 6 | everyday | EFD? | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=efd, ask=other, {"conf": "medium"} |
| 7 | mtaani | TIN | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=tax_administration, ask=other, {"conf": "medium"} |
| 8 | everyday | OSHA | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=osha, ask=other, {"conf": "medium"} |
| 9 | mtaani | kodi ya kampuni | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=income_tax, ask=other, {"conf": "medium"} |
| 10 | everyday | mshahara wa chini | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=minimum_wage, ask=other, {"conf": "medium"} |
| 11 | mtaani | likizo | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=other, {"conf": "medium"} |
| 12 | everyday | BRELA | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=company_registration, ask=other, {"conf": "medium"} |
| 13 | mtaani | zuio | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=withholding_tax, ask=other, {"conf": "medium"} |
| 14 | everyday | pensheni | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=other, {"conf": "medium"} |
| 15 | mtaani | ritani ya VAT | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=other, {"conf": "medium"} |
| 16 | everyday | kodi ya pango | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=withholding_tax, ask=other, {"conf": "medium"} |
| 17 | mtaani | GN 487A | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=non_citizen_rules, ask=other, {"conf": "medium"} |
| 18 | everyday | alama ya biashara | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=trademarks_ip, ask=other, {"conf": "medium"} |
| 19 | mtaani | leseni ya biashara | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=business_licence_levies, ask=other, {"conf": "medium"} |
| 20 | everyday | notisi ya kazi | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=other, {"conf": "medium"} |
| 21 | mtaani | kodi ya mapato | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=income_tax, ask=other, {"conf": "medium"} |
| 22 | everyday | adhabu | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=tax_administration, ask=other, {"conf": "medium"} |
| 23 | mtaani | usajili wa kampuni | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=company_registration, ask=other, {"conf": "medium"} |
| 24 | everyday | kima cha chini | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=minimum_wage, ask=other, {"conf": "medium"} |
| 25 | mtaani | WCF fidia | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=other, {"conf": "medium"} |
| 26 | everyday | ajira | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=other, {"conf": "medium"} |
| 27 | mtaani | usalama kazini | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=osha, ask=other, {"conf": "medium"} |

## CV11_after_two_misses  (rule CV11, mode `understand`, 22 phrases)

_After two clarifying questions that got no usable answer, a third non-answer is a low-confidence frame (the policy then offers the numbered menu); never a third repeat of the same question._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | mtaani | sijui | -: - | ask=other | UNDERSTAND row (no answer text). History: user: NSSF? / assistant: @CLARIFY / user: SDL? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 2 | everyday | yoyote | -: - | ask=other | UNDERSTAND row (no answer text). History: user: PAYE? / assistant: @CLARIFY / user: WCF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 3 | mtaani | ? | -: - | ask=other | UNDERSTAND row (no answer text). History: user: VAT? / assistant: @CLARIFY / user: EFD? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 4 | everyday | hiyo | -: - | ask=other | UNDERSTAND row (no answer text). History: user: SDL? / assistant: @CLARIFY / user: PAYE? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 5 | mtaani | sina uhakika | -: - | ask=other | UNDERSTAND row (no answer text). History: user: WCF? / assistant: @CLARIFY / user: NSSF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 6 | everyday | hamna | -: - | ask=other | UNDERSTAND row (no answer text). History: user: EFD? / assistant: @CLARIFY / user: VAT? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 7 | mtaani | bado sijaelewa | -: - | ask=other | UNDERSTAND row (no answer text). History: user: PAYE? / assistant: @CLARIFY / user: NSSF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 8 | everyday | kitu kingine | -: - | ask=other | UNDERSTAND row (no answer text). History: user: SDL? / assistant: @CLARIFY / user: WCF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 9 | mtaani | nimechanganyikiwa | -: - | ask=other | UNDERSTAND row (no answer text). History: user: NSSF? / assistant: @CLARIFY / user: SDL? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 10 | everyday | wacha tu | -: - | ask=other | UNDERSTAND row (no answer text). History: user: PAYE? / assistant: @CLARIFY / user: WCF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 11 | mtaani | haisaidii | -: - | ask=other | UNDERSTAND row (no answer text). History: user: VAT? / assistant: @CLARIFY / user: EFD? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 12 | everyday | nimechoka | -: - | ask=other | UNDERSTAND row (no answer text). History: user: SDL? / assistant: @CLARIFY / user: PAYE? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 13 | mtaani | sielewi | -: - | ask=other | UNDERSTAND row (no answer text). History: user: WCF? / assistant: @CLARIFY / user: NSSF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 14 | everyday | sio hayo | -: - | ask=other | UNDERSTAND row (no answer text). History: user: EFD? / assistant: @CLARIFY / user: VAT? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 15 | mtaani | tena? | -: - | ask=other | UNDERSTAND row (no answer text). History: user: PAYE? / assistant: @CLARIFY / user: NSSF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 16 | everyday | hapana | -: - | ask=other | UNDERSTAND row (no answer text). History: user: SDL? / assistant: @CLARIFY / user: WCF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 17 | mtaani | sijaelewa swali | -: - | ask=other | UNDERSTAND row (no answer text). History: user: NSSF? / assistant: @CLARIFY / user: SDL? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 18 | everyday | chochote | -: - | ask=other | UNDERSTAND row (no answer text). History: user: PAYE? / assistant: @CLARIFY / user: WCF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 19 | mtaani | labda | -: - | ask=other | UNDERSTAND row (no answer text). History: user: VAT? / assistant: @CLARIFY / user: EFD? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 20 | everyday | mmh | -: - | ask=other | UNDERSTAND row (no answer text). History: user: SDL? / assistant: @CLARIFY / user: PAYE? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 21 | mtaani | sina cha kusema | -: - | ask=other | UNDERSTAND row (no answer text). History: user: WCF? / assistant: @CLARIFY / user: NSSF? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |
| 22 | everyday | pita | -: - | ask=other | UNDERSTAND row (no answer text). History: user: EFD? / assistant: @CLARIFY / user: VAT? / assistant: @CLARIFY. Frame: topic=other, ask=other, {"fu": true, "conf": "low"} |

## CV12_media_markers  (rule CV12, mode `understand`, 27 phrases)

_A voice note, image, sticker, document or video arrives as a bracketed marker: low-confidence other/other. The fixed reply is sent by code and the model is never called for it._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | [voice note] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 2 | everyday | [voice message] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 3 | everyday | [audio] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 4 | everyday | [image] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 5 | everyday | [photo] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 6 | everyday | [picture] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 7 | everyday | [sticker] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 8 | everyday | [document] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 9 | everyday | [PDF] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 10 | everyday | [video] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 11 | everyday | [gif] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 12 | everyday | [contact] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 13 | everyday | [location] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 14 | everyday | [ptt] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 15 | everyday | [audio message] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 16 | everyday | [image message] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 17 | everyday | [video message] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 18 | everyday | [document message] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 19 | everyday | [sticker message] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 20 | everyday | [voice] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 21 | everyday | [picha] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 22 | everyday | [sauti] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 23 | everyday | [ujumbe wa sauti] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 24 | everyday | [video clip] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 25 | everyday | [file] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 26 | everyday | [attachment] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |
| 27 | everyday | [live location] | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=other, ask=other, {"conf": "low"} |

## TN03_consistent_across_turns  (rule TN03, mode `understand`, 24 phrases)

_A follow-up after small talk and an answered question keeps the thread: the same topic with the new ask, fu=true._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | asante, na adhabu ya kuchelewa je? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha SDL ni kipi? / assistant: @PH. Frame: topic=sdl, ask=penalty, {"fu": true} |
| 2 | mtaani | poa, na lini inalipwa? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha SDL ni kipi? / assistant: @PH. Frame: topic=sdl, ask=deadline_when, {"fu": true} |
| 3 | everyday | sawa, na nani analipa? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha SDL ni kipi? / assistant: @PH. Frame: topic=sdl, ask=who_pays, {"fu": true} |
| 4 | everyday | nashukuru, na kiasi chake ni kipi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha SDL ni kipi? / assistant: @PH. Frame: topic=sdl, ask=rate_amount, {"fu": true} |
| 5 | mtaani | safi, na faini ni kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha SDL ni kipi? / assistant: @PH. Frame: topic=sdl, ask=penalty, {"fu": true} |
| 6 | everyday | asante, na adhabu ya kuchelewa je? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha PAYE ni kipi? / assistant: @PH. Frame: topic=paye, ask=penalty, {"fu": true} |
| 7 | mtaani | poa, na lini inalipwa? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha PAYE ni kipi? / assistant: @PH. Frame: topic=paye, ask=deadline_when, {"fu": true} |
| 8 | everyday | sawa, na nani analipa? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha PAYE ni kipi? / assistant: @PH. Frame: topic=paye, ask=who_pays, {"fu": true} |
| 9 | everyday | nashukuru, na kiasi chake ni kipi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha PAYE ni kipi? / assistant: @PH. Frame: topic=paye, ask=rate_amount, {"fu": true} |
| 10 | mtaani | safi, na faini ni kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha PAYE ni kipi? / assistant: @PH. Frame: topic=paye, ask=penalty, {"fu": true} |
| 11 | everyday | asante, na adhabu ya kuchelewa je? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha NSSF ni kipi? / assistant: @PH. Frame: topic=nssf, ask=penalty, {"fu": true} |
| 12 | mtaani | poa, na lini inalipwa? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha NSSF ni kipi? / assistant: @PH. Frame: topic=nssf, ask=deadline_when, {"fu": true} |
| 13 | everyday | sawa, na nani analipa? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha NSSF ni kipi? / assistant: @PH. Frame: topic=nssf, ask=who_pays, {"fu": true} |
| 14 | everyday | nashukuru, na kiasi chake ni kipi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha NSSF ni kipi? / assistant: @PH. Frame: topic=nssf, ask=rate_amount, {"fu": true} |
| 15 | mtaani | safi, na faini ni kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha NSSF ni kipi? / assistant: @PH. Frame: topic=nssf, ask=penalty, {"fu": true} |
| 16 | everyday | asante, na adhabu ya kuchelewa je? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha WCF ni kipi? / assistant: @PH. Frame: topic=wcf, ask=penalty, {"fu": true} |
| 17 | mtaani | poa, na lini inalipwa? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha WCF ni kipi? / assistant: @PH. Frame: topic=wcf, ask=deadline_when, {"fu": true} |
| 18 | everyday | sawa, na nani analipa? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha WCF ni kipi? / assistant: @PH. Frame: topic=wcf, ask=who_pays, {"fu": true} |
| 19 | everyday | nashukuru, na kiasi chake ni kipi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha WCF ni kipi? / assistant: @PH. Frame: topic=wcf, ask=rate_amount, {"fu": true} |
| 20 | mtaani | safi, na faini ni kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha WCF ni kipi? / assistant: @PH. Frame: topic=wcf, ask=penalty, {"fu": true} |
| 21 | everyday | asante, na adhabu ya kuchelewa je? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha VAT ni kipi? / assistant: @PH. Frame: topic=vat, ask=penalty, {"fu": true} |
| 22 | mtaani | poa, na lini inalipwa? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha VAT ni kipi? / assistant: @PH. Frame: topic=vat, ask=deadline_when, {"fu": true} |
| 23 | everyday | nashukuru, na kiasi chake ni kipi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha VAT ni kipi? / assistant: @PH. Frame: topic=vat, ask=rate_amount, {"fu": true} |
| 24 | mtaani | safi, na faini ni kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: user: habari / assistant: @GREET / user: kiwango cha VAT ni kipi? / assistant: @PH. Frame: topic=vat, ask=penalty, {"fu": true} |

## RT06_fixed_statement_owns  (rule RT06, mode `understand`, 18 phrases)

_A fixed statement owns a question that one exists for: the understand row names its source (st:...), and the model does not paraphrase it._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | business | Nikimwachisha kazi mfanyakazi wa mwezi mmoja nimpe notisi ya siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "none"}, source=st:notice |
| 2 | everyday | notisi ya kuacha kazi ni siku ngapi kwa mfanyakazi wa kila siku? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "none"}, source=st:notice |
| 3 | formal | Mfanyakazi akiachishwa baada ya miaka mitatu anastahili malipo gani ya kuachishwa kazi? | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=other, {"qualifier": "none"}, source=st:severance |
| 4 | rural | nimemwachisha dada wa kazi baada ya mwaka, nimlipe nini? | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=other, {"qualifier": "none"}, source=st:severance |
| 5 | business | Saa za ziada nimlipe mfanyakazi mara ngapi ya mshahara wake wa kawaida? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=rate_amount, {"qualifier": "none"}, source=st:overtime |
| 6 | mix | overtime ya usiku inalipwa kiwango gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=rate_amount, {"qualifier": "none"}, source=st:overtime |
| 7 | formal | Mzunguko mmoja wa likizo ya mwaka una siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "none"}, source=st:annual_leave |
| 8 | everyday | nina haki ya likizo ya siku ngapi kwa mwaka? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "none"}, source=st:annual_leave |
| 9 | everyday | VAT inadaiwa lini nikiuza kwa mkopo? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=deadline_when, {"qualifier": "none"}, source=st:vat_time_of_supply |
| 10 | business | Wakati wa kuhesabu VAT ya mauzo ni upi, invoice au malipo? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=deadline_when, {"qualifier": "none"}, source=st:vat_time_of_supply |
| 11 | everyday | Mfanyakazi wangu ameumia kazini, nani anajulishwa na ndani ya muda gani? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=deadline_when, {"qualifier": "none"}, source=st:wcf_accident_reporting |
| 12 | rural | ajali ikitokea kazini taarifa inapelekwa wapi na lini? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=deadline_when, {"qualifier": "none"}, source=st:wcf_accident_reporting |
| 13 | formal | Ugonjwa wa kazini unaripotiwa kwa hatua zipi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=deadline_when, {"qualifier": "none"}, source=st:wcf_disease_reporting |
| 14 | everyday | mfanyakazi amegundulika na ugonjwa wa kazini, taratibu ni zipi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=deadline_when, {"qualifier": "none"}, source=st:wcf_disease_reporting |
| 15 | formal | Michango ya NSSF inagawanywaje kati ya mwajiri na mfanyakazi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"qualifier": "none"}, source=st:nssf_split |
| 16 | everyday | mgawanyo wa NSSF ni vipi kati yangu na mfanyakazi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"qualifier": "none"}, source=st:nssf_split |
| 17 | formal | Jedwali la PAYE la mwezi lina viwango gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"qualifier": "none"}, source=st:paye_band_table |
| 18 | everyday | naomba mabano yote ya PAYE | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"qualifier": "none"}, source=st:paye_band_table |

## RT07_qualifier_not_a_card  (rule RT07, mode `understand`, 14 phrases)

_A question with a qualifier no approved card covers: card_id none (the card path is OFF until the measured wrong-card count is 0)._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | business | VAT ya huduma za kidijitali ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=rate_amount, {"qualifier": "huduma za kidijitali", "card_id": "none"} |
| 2 | everyday | PAYE ya mfanyakazi wa msimu ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"qualifier": "mfanyakazi wa msimu", "card_id": "none"} |
| 3 | business | NSSF ya mfanyakazi wa kujitolea ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"qualifier": "mfanyakazi wa kujitolea", "card_id": "none"} |
| 4 | everyday | WCF ya mfanyakazi wa mkataba wa muda mfupi ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=rate_amount, {"qualifier": "mkataba wa muda mfupi", "card_id": "none"} |
| 5 | business | SDL ya kikundi cha VICOBA ni kiasi gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=rate_amount, {"qualifier": "VICOBA", "card_id": "none"} |
| 6 | everyday | VAT ya huduma za bodaboda ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=rate_amount, {"qualifier": "bodaboda", "card_id": "none"} |
| 7 | business | Kima cha chini cha mshahara wa mama lishe ni kiasi gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=minimum_wage, ask=rate_amount, {"qualifier": "mama lishe", "card_id": "none"} |
| 8 | everyday | Likizo ya mwalimu wa kujitegemea ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "mwalimu wa kujitegemea", "card_id": "none"} |
| 9 | business | PAYE ya mwanamichezo wa kulipwa ni ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"qualifier": "mwanamichezo", "card_id": "none"} |
| 10 | everyday | NSSF ya mkulima mdogo ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"qualifier": "mkulima mdogo", "card_id": "none"} |
| 11 | business | SDL ya kampuni ya ushirika ni kiasi gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=rate_amount, {"qualifier": "kampuni ya ushirika", "card_id": "none"} |
| 12 | everyday | WCF ya mfanyakazi wa nyumbani ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=rate_amount, {"qualifier": "mfanyakazi wa nyumbani", "card_id": "none"} |
| 13 | business | VAT ya huduma za mawasiliano ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=rate_amount, {"qualifier": "huduma za mawasiliano", "card_id": "none"} |
| 14 | everyday | Notisi ya kuachishwa mfanyakazi wa muda ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"qualifier": "mfanyakazi wa muda", "card_id": "none"} |

## U11_one_card_whole_question  (rule U11, mode `understand`, 22 phrases)

_card_id is set only when ONE approved card answers the whole question including its qualifier. Each card id here is the card whose own seed question has the same topic and ask._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | SDL ninayotakiwa kulipa kwa mishahara ni asilimia ngapi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=rate_amount, {"card_id": "card_001"} |
| 2 | business | kampuni yenye wafanyakazi 9 inalipa SDL? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=threshold_count, {"card_id": "card_002"} |
| 3 | formal | SDL inakatwa kwa mfanyakazi au analipa mwajiri? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: none. Frame: topic=sdl, ask=who_pays, {"card_id": "card_003"} |
| 4 | rural | naomba mabano ya PAYE ya mwezi | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=rate_amount, {"card_id": "card_004"} |
| 5 | everyday | kuna punguzo la kodi la binafsi kwenye PAYE? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=threshold_count, {"card_id": "card_005"} |
| 6 | business | PAYE ninayokata napeleka TRA tarehe ngapi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=paye, ask=deadline_when, {"card_id": "card_006"} |
| 7 | formal | NSSF kwa jumla ni asilimia ngapi ya mshahara? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"card_id": "card_007"} |
| 8 | rural | mwajiri anachangia asilimia ngapi NSSF? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=rate_amount, {"card_id": "card_008"} |
| 9 | everyday | michango ya NSSF ya mwezi huu inalipwa lini? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=deadline_when, {"card_id": "card_009"} |
| 10 | business | NSSF nikichelewa nitatozwa kiasi gani? | -: - | ask=penalty | UNDERSTAND row (no answer text). History: none. Frame: topic=nssf, ask=penalty, {"card_id": "card_010"} |
| 11 | formal | WCF anayechangia ni mwajiri au mfanyakazi? | -: - | ask=who_pays | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=who_pays, {"card_id": "card_011"} |
| 12 | rural | mwajiri mpya anajisajili WCF ndani ya siku ngapi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=deadline_when, {"card_id": "card_012"} |
| 13 | everyday | ajali ya kazini inaripotiwa ndani ya siku ngapi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=wcf, ask=deadline_when, {"card_id": "card_013"} |
| 14 | business | likizo ya mwaka ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"card_id": "card_014"} |
| 15 | formal | likizo ya uzazi yenye malipo ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"card_id": "card_015"} |
| 16 | rural | mtoto akizaliwa kabla ya wakati likizo ya mama inakuwaje? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"card_id": "card_016"} |
| 17 | everyday | likizo ya baba ni siku ngapi? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=employment_terms, ask=threshold_count, {"card_id": "card_017"} |
| 18 | business | dada wa kazi anayelala kwa mwajiri analipwa kima gani? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=minimum_wage, ask=rate_amount, {"card_id": "card_019"} |
| 19 | formal | TIN naomba siku ngapi baada ya kuanza kazi? | -: - | ask=deadline_when | UNDERSTAND row (no answer text). History: none. Frame: topic=tax_administration, ask=deadline_when, {"card_id": "card_020"} |
| 20 | rural | mauzo ya kiasi gani yananilazimisha kusajili VAT? | -: - | ask=threshold_count | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=threshold_count, {"card_id": "card_021"} |
| 21 | everyday | kiwango cha kawaida cha VAT ni kipi? | -: - | ask=rate_amount | UNDERSTAND row (no answer text). History: none. Frame: topic=vat, ask=rate_amount, {"card_id": "card_022"} |
| 22 | business | kima cha chini cha mshahara wa hoteli ninakipata wapi? | -: - | ask=other | UNDERSTAND row (no answer text). History: none. Frame: topic=minimum_wage, ask=other, {"card_id": "card_018"} |

