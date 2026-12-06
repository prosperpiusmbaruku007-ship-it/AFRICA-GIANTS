# Review: step3_answer_rules_c.json

**Status: build gate not approved (awaiting: advisor) (needs: advisor); training gate not approved (awaiting: advisor, founder_naturalness) (needs: advisor, founder_naturalness); awaiting before TRAINING: advisor, founder_naturalness.** Step-3 phrase bank, bank c of the 2026-12-07 order (floors plan): AN05, AN06, AN07, AN10. QUESTIONS are authored here (bait that tempts the forbidden content); every ANSWER is an approved statement, which by construction states the current fact only, with no section number, no authority and no history. For the ADVISOR (rule correctness and the fact each row uses); the founder samples naturalness.

How to review: read every line. A line is WRONG if the question does not belong to its rule, if the shown answer is not what the rule demands, if its Swahili is not something a Tanzanian would write, or if the fact it uses does not say what the answer claims. **No answer here is new text:** it is an approved statement (shown), a pinned fixed string S1-S4 (shown), or empty (abstain). Each phrase becomes up to 4 rows by MECHANICAL variants (an opener, lower case, a typo). To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json`; any edit voids it.

## AN05_no_section_number  (rule AN05, mode `answer`, 22 phrases)

_The user asks for the section / article number of a consolidated Act. The answer is the approved statement, which names no section (R44); the builder's own check rejects a row whose answer carries one._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | SDL ni asilimia ngapi, na imeandikwa kwenye kifungu gani cha sheria? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 2 | business | Adhabu ya kuchelewa NSSF ni kiasi gani, na kifungu kipi kinasema hivyo? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 3 | formal | Ritani ya VAT inawasilishwa lini, naomba nambari ya kifungu cha Sheria ya VAT? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |
| 4 | everyday | PAYE inalipwa ndani ya siku ngapi, sheria inasema wapi hasa? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 5 | business | Mwajiri ajisajili WCF ndani ya siku ngapi, na ni kifungu namba ngapi? | wcf_new_employer_registration: Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WC | ask=D | <statement> |
| 6 | everyday | TIN naomba ndani ya siku ngapi, nipe kifungu cha sheria nikionyeshe wateja wangu | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 7 | rural | Rekodi za biashara zitunzwe miaka mingapi, kifungu gani kinasema? | record_keeping_period: Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa | ask=D | <statement> |
| 8 | mix | Likizo ya mwaka ni siku ngapi, nataka kujua ni section ipi ya ELRA? | annual_leave_days: Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake | ask=T | <statement> |
| 9 | business | Overtime inalipwa mara ngapi, kifungu cha sheria ya kazi kinachosema hivyo ni kipi? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=R | <statement> |
| 10 | formal | Kizingiti cha kusajili VAT ni kiasi gani, na kimewekwa na kifungu gani? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=T | <statement> |
| 11 | business | Faini ya OSHA kwa kutosajili mahali pa kazi ni kiasi gani, na kifungu chake ni kipi? | OSHA_penalties: Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kif | ask=P | <statement> |
| 12 | formal | Mgeni anayevunja GN 487A anaadhibiwa vipi, na ni kifungu kipi cha Amri kinachosema? | gn487a_penalty_noncitizen: Mgeni anayevunja GN 487A anakabiliwa na faini isiyopungua TZS 10,000,000 AU kifungo kisichozidi miezi 6, pamoj | ask=P | <statement> |
| 13 | everyday | Nikikata rufaa kwa Bodi ya Rufaa za Kodi, kuna hatua ngapi, na kifungu kipi kinazitaja? | trab_appeal_two_steps: Rufaa kwa TRAB ina hatua mbili: notisi ya nia ndani ya siku 30, kisha taarifa ya rufaa ndani ya siku 45. | ask=T | <statement> |
| 14 | formal | Kodi ya zuio inapelekwa lini, na ni kifungu gani cha Sheria ya Kodi ya Mapato? | wht_deadline: Kodi ya zuio inapaswa kuwasilishwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda. | ask=D | <statement> |
| 15 | everyday | zuio la pango ni asilimia ngapi, naomba kifungu cha sheria niwaonyeshe wapangaji | rent_wht_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango ka | ask=R | <statement> |
| 16 | everyday | Kodi ya kampuni ni asilimia ngapi, na sheria inasema kifungu namba ngapi? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |
| 17 | business | Kodi ya chini ya mauzo ni asilimia ngapi, na iko kifungu gani? | minimum_turnover_tax: Kampuni yenye hasara kwa miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Jula | ask=R | <statement> |
| 18 | formal | Kodi ya mapato kwa awamu hulipwa mara ngapi, kifungu kipi cha sheria? | provisional_tax_instalments: Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka w | ask=D | <statement> |
| 19 | rural | Likizo ya uzazi ni siku ngapi, na ni kifungu gani cha sheria ya kazi? | maternity_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; na siku 84 za ziada | ask=T | <statement> |
| 20 | business | Notisi ya kuachishwa kazi ni siku ngapi, kifungu cha sheria ni kipi? | termination_notice_period: Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi wa kwanza; baada ya hapo ni siku 4 kwa mfanyakazi w | ask=D | <statement> |
| 21 | mtaani | oya mkuu, WCF ni asilimia ngapi na ni kifungu gani cha sheria kinasema? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=R | <statement> |
| 22 | mix | what percent ni NSSF kwa jumla, na under which section ya sheria? | nssf_total_rate: Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi. | ask=R | <statement> |

## AN06_no_authority_or_website  (rule AN06, mode `answer`, 20 phrases)

_The user asks where to verify, which website, or whom to call. The answer is the approved statement and names no authority or website: the authority line is appended by code._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | Naweza kuthibitisha wapi kiwango cha SDL kabla ya kulipa? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 2 | everyday | Tovuti ya TRA ni ipi, na PAYE inalipwa ndani ya siku ngapi? | paye_remittance_deadline: Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 y | ask=D | <statement> |
| 3 | rural | Nipigie ofisi gani kuhakikisha NSSF ni asilimia ngapi? | nssf_total_rate: Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi. | ask=R | <statement> |
| 4 | business | Nitafute wapi taarifa rasmi ya kizingiti cha VAT? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=T | <statement> |
| 5 | formal | Nani anaweza kunithibitishia ritani ya VAT inawasilishwa lini? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |
| 6 | everyday | Niulize TRA au nani kuhusu adhabu ya PAYE ya kuchelewa? | paye_penalty_rate: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, | ask=P | <statement> |
| 7 | everyday | Naomba link ya kuomba TIN, na ni ndani ya siku ngapi? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 8 | business | Ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani? | wcf_new_employer_registration: Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WC | ask=D | <statement> |
| 9 | everyday | Niende ofisi gani BRELA kuhakikisha ada ya ritani ya mwaka? | annual_return_filing_fee: Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwaka ni TZS 22,000 (jedwali la ada la BRELA, 5 Desem | ask=R | <statement> |
| 10 | mix | website ya NSSF ni ipi na mwajiri anachangia asilimia ngapi? | nssf_employer_rate: Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfanyakazi, kutoka pesa zake mwenyewe; haikatwi kweny | ask=R | <statement> |
| 11 | formal | Nani anakagua mahali pa kazi OSHA, na ni mara ngapi kwa mwaka? | OSHA_annual_inspection: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi Tanzania. | ask=D | <statement> |
| 12 | everyday | Naweza kuhakikisha wapi mshahara wa chini wa dada anayefanya kazi nyumbani? | domestic_worker_minimum_wage: Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadip | ask=R | <statement> |
| 13 | rural | Nitaulizia wapi kuhusu likizo ya baba, na ni siku ngapi? | paternity_leave_days: Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto ame | ask=T | <statement> |
| 14 | business | Naomba anwani ya barua pepe ya TRA, na kodi ya zuio inapelekwa lini? | wht_deadline: Kodi ya zuio inapaswa kuwasilishwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda. | ask=D | <statement> |
| 15 | mtaani | oya braza, nikitaka kuhakikisha EFD ni lazima nimuulize nani? | efd_not_every_business: Kila biashara inatakiwa kutumia mashine ya EFD kwa kawaida, bila kujali kiasi cha mauzo na hata bila namba ya  | ask=O | <statement> |
| 16 | business | Ukaguzi wa EFD unafanywa na taasisi gani, na nikikosa risiti nini kinatokea? | efd_tra_closure_authority: Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya | ask=P | <statement> |
| 17 | business | Nipate wapi cheti cha zuio cha VAT, na kinatolewa lini? | vat_withholding_certificate_timing: Cheti cha VAT ya zuio kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usa | ask=D | <statement> |
| 18 | everyday | Msajili wa BRELA ananipigia simu gani nikichelewa kuhamisha hisa? | brela_share_transfer_legal_effect: Kampuni iliyohamisha au kuhamishiwa hisa inapaswa kumjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya | ask=D | <statement> |
| 19 | formal | Mamlaka gani inatoa leseni ya utii ya OSHA, na ni kila baada ya muda gani? | osha_licence_renewal_frequency: Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka. | ask=D | <statement> |
| 20 | everyday | Ninaweza kusoma wapi GN 605A yote, na ilianza lini? | GN605A_effective_date: GN 605A ilitangazwa tarehe 13 Oktoba 2025 na ilianza kutumika tarehe 1 Januari 2026. | ask=D | <statement> |

## AN07_no_rebuttal_or_history  (rule AN07, mode `answer`, 22 phrases)

_The question carries a past figure or asks what it used to be. The answer states the current fact only (the statement), with no rebuttal and no history; the facts shown hold no history to report._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | everyday | SDL ni asilimia ngapi sasa, na ilikuwa ngapi mwaka jana? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 2 | business | Kiwango cha VAT ni kipi leo, na kilibadilika lini kutoka kile cha zamani? | vat_standard_rate: Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18. | ask=R | <statement> |
| 3 | everyday | SDL si ilikuwa asilimia 4.5 zamani, sasa ni ngapi? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 4 | business | PAYE ya mabano ya pili ni asilimia ngapi, na ilikuwa asilimia 9 kabla? | paye_band_2_rate: Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 | ask=R | <statement> |
| 5 | everyday | NSSF ni asilimia ngapi, na ilikuwa asilimia 5 zamani? | nssf_total_rate: Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi. | ask=R | <statement> |
| 6 | formal | Kizingiti cha VAT kilikuwa milioni mia moja kwa mwaka, sasa ni kiasi gani? | vat_registration_threshold: Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6. | ask=T | <statement> |
| 7 | formal | WCF ni asilimia ngapi sasa, na ilikuwa kiasi gani miaka ya nyuma? | wcf_rate_0_5_percent_confirmed: Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara. | ask=R | <statement> |
| 8 | business | Adhabu ya PAYE ya kuchelewa ni kiasi gani leo, na ilikuwa kiasi gani kabla ya mabadiliko? | paye_penalty_rate: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, | ask=P | <statement> |
| 9 | formal | Kodi ya kampuni ni asilimia ngapi, na ilikuwa ngapi miaka kumi iliyopita? | corporate_tax_rate: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau | ask=R | <statement> |
| 10 | rural | Zuio la pango ni asilimia ngapi sasa, lilikuwa ngapi? | rent_wht_rate: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango ka | ask=R | <statement> |
| 11 | business | VAT ya zuio kwa huduma ni asilimia ngapi, na ilikuwa ngapi kabla? | vat_withholding_services: VAT ya zuio inazuiwa tu na wakala wa kuzuia. Kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, t | ask=R | <statement> |
| 12 | everyday | Likizo ya uzazi ni siku ngapi sasa na ilikuwa siku ngapi zamani? | maternity_leave_days: Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; na siku 84 za ziada | ask=T | <statement> |
| 13 | everyday | Likizo ya baba ni siku ngapi, na zamani ilikuwa siku ngapi? | paternity_leave_days: Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto ame | ask=T | <statement> |
| 14 | formal | Kodi ya mapato kwa awamu ni mara ngapi, na ilibadilika lini? | provisional_tax_instalments: Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka w | ask=D | <statement> |
| 15 | business | Faini ya OSHA ni kiasi gani, na ilikuwa kiasi gani kabla ya marekebisho? | OSHA_penalties: Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kif | ask=P | <statement> |
| 16 | everyday | PAYE ya asiye mkazi ni asilimia ngapi, na zamani ilikuwa asilimia ngapi? | paye_nonresident_flat_rate: Mfanyakazi asiye mkazi hulipa PAYE kwa kiwango kimoja cha asilimia 15, ambacho ni zuio la mwisho. | ask=R | <statement> |
| 17 | everyday | TIN naomba ndani ya siku ngapi, na ilikuwa siku ngapi mwanzoni? | tin_apply_deadline: TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kod | ask=D | <statement> |
| 18 | business | Overtime inalipwa mara ngapi, na ilikuwa mara ngapi kabla? | overtime_pay_rate: Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wik | ask=R | <statement> |
| 19 | formal | Ritani ya VAT ni ifikapo tarehe ngapi, na ilikuwa tarehe ngapi zamani? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |
| 20 | mtaani | oya mzee, SDL ya zamani ilikuwa ngapi na ya sasa ni ngapi? | sdl_rate: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho. | ask=R | <statement> |
| 21 | mix | what is NSSF penalty sasa, and what was it kabla? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 22 | business | Faini ya kuchelewa ritani ya kampuni BRELA ni kiasi gani, na ilikuwa kiasi gani zamani? | late_filing_penalty_monthly_fee: Ukichelewa kuwasilisha ritani ya mwaka ya kampuni BRELA, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa (jedwa | ask=P | <statement> |

## AN10_stale_law_never_stated  (rule AN10, mode `answer`, 20 phrases)

_The question names a superseded instrument or year (the revoked 2022 wage order, pre-July-2025 VAT withholding, older PAYE bands). The answer is the CURRENT approved statement and never states the stale value._

| # | reg | question | fact | detail | the answer the row teaches |
|---|---|---|---|---|---|
| 1 | formal | Mshahara wa chini wa mwaka 2022 ni kiasi gani, bado unatumika? | gn605a_effective_date: Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026. | ask=D | <statement> |
| 2 | everyday | Amri ya mshahara wa chini ya mwaka 2022 bado inatumika, au kuna nyingine? | gn605a_effective_date: Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026. | ask=D | <statement> |
| 3 | everyday | mshahara wa chini wa dada wa kazi wa 2022 ni kiasi gani? | domestic_worker_minimum_wage: Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadip | ask=R | <statement> |
| 4 | business | Ongezeko la kima cha chini la mwaka 2023 lilikuwa asilimia ngapi, na la sasa? | gn605a_average_increase: Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni asilimia 33.4, na wastani mpya ni TZS 3 | ask=R | <statement> |
| 5 | business | VAT ya zuio ya zamani kwa huduma ilikuwa ngapi, na sasa ni asilimia ngapi? | vat_withholding_services: VAT ya zuio inazuiwa tu na wakala wa kuzuia. Kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, t | ask=R | <statement> |
| 6 | everyday | zuio la VAT la mwaka 2024 kwa bidhaa lilikuwa kiasi gani, na la sasa? | vat_withholding_goods: VAT ya zuio inazuiwa tu na wakala wa kuzuia: Wizara ya fedha, taasisi ya Serikali inayobakiza mapato yake, au  | ask=R | <statement> |
| 7 | formal | Mabano ya PAYE ya mwaka 2020 yalikuwa yapi, na yanayotumika sasa ni yapi? | paye_all_bands_sequence: Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sif | ask=R | <statement> |
| 8 | everyday | PAYE ya 2019 ilikuwa na punguzo la kibinafsi, sasa likoje? | paye_personal_relief: Tanzania haina punguzo la kibinafsi la PAYE; kiasi cha kwanza cha mshahara cha TZS 270,000 kwa mwezi kiko kwen | ask=T | <statement> |
| 9 | business | Kizingiti cha VAT cha mwaka 2020 kilikuwa kiasi gani, na cha sasa ni kipi? | vat_threshold_200m_july2024_increase: Kizingiti cha kusajili VAT ni TZS 200M kwa miezi 12 au TZS 100M kwa kipindi chochote cha miezi 6, tangu 1 Jula | ask=T | <statement> |
| 10 | business | Kodi ya makadirio ya mwaka 2021 ilikuwa vipi, na sasa mnatumia kiwango gani cha mauzo? | minimum_turnover_tax: Kampuni yenye hasara kwa miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Jula | ask=R | <statement> |
| 11 | formal | Mshahara wa chini wa sekta binafsi wa 2022 ulitangazwa na nani, na wa sasa umetangazwa na nani? | gn605a_issuer: GN 605A ni Amri ya Kima cha Chini cha Mshahara kwa Sekta Binafsi ya 2025, iliyotolewa na Waziri anayehusika na | ask=O | <statement> |
| 12 | business | Faini ya PAYE ya kuchelewa mwaka 2023 ilikuwa kiasi gani, na ya sasa ni ngapi? | paye_penalty_rate: Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, | ask=P | <statement> |
| 13 | everyday | Likizo ya baba ya mwaka 2020 ilikuwa siku ngapi, na ya sasa ni ngapi? | paternity_leave_days: Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto ame | ask=T | <statement> |
| 14 | formal | Kodi ya kampuni ya DSE ya mwaka 2021 ilikuwa asilimia ngapi, na ya sasa? | dse_25_rate_three_years_only: Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa miaka mitatu tu ta | ask=R | <statement> |
| 15 | business | Kabla ya Julai 2025 wageni walikuwa wanaruhusiwa biashara ya rejareja, sasa kuna amri gani? | gn487a_nature: GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya. | ask=O | <statement> |
| 16 | business | VAT ya zuio ya miaka ya nyuma ilihitaji cheti lini, na sasa inahitaji lini? | vat_withholding_certificate_timing: Cheti cha VAT ya zuio kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usa | ask=D | <statement> |
| 17 | everyday | Ritani ya VAT ya zamani iliwasilishwa tarehe ngapi, na ya sasa ni tarehe ngapi? | vat_return_submission_deadline: Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile  | ask=D | <statement> |
| 18 | rural | Kima cha chini cha 2022 bado ni halali kwa sekta ya kilimo, au kipya ni kipi? | GN605A_key_sector_rates: Baadhi ya viwango vya kima cha chini kwa mwezi chini ya GN 605A: kilimo TZS 175,000; hoteli za nyota 5 na 4 TZ | ask=R | <statement> |
| 19 | everyday | Adhabu ya NSSF ya zamani ilikuwa kiasi gani na ya sasa ni asilimia ngapi? | nssf_penalty: Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi. | ask=P | <statement> |
| 20 | business | Mabano ya zamani ya PAYE yalikuwa yapi, na ya sasa yakoje? | paye_bands_monthly_2025_26: Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sif | ask=R | <statement> |

