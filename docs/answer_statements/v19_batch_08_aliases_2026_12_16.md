# v19 batch 8: everyday-wording aliases for the 118 English `key: value` rows (2026-12-16), for the founder's approval

**STATUS: APPROVED by the founder 2026-12-16 EXCEPT the aliases for `brave_search_blocked_tanzania`, which are DROPPED (117 rows, 468 aliases). The check of Swahili-lead rows for a missing everyday term moves to v20.** NOT YET IN THE SERVED INDEX (enters at the regen). Nothing here is in `locked_facts.json`, the served index, an approval pin or any training row until approved. Separation rules unchanged (no eval result, sealed item, diagnosis, judge400, holdout, conversation suite or valid split read; nothing chosen or checked against them).

## What this batch is, and is not
- **Population:** the 118 rows listed in `docs/v19_index_coverage_matrix.md` ("Existing rows that need everyday-wording aliases"), keyed by `key` and checked against the prospective index built by `build_fact_texts()` (254 rows; **118 of 118 row numbers and keys match**; row 133, `gn487a_prohibited_activity_3`, is already a Swahili-first row and is not in the population).
- **Aliases are RETRIEVAL TEXT ONLY.** They are never served, never shown to a user and never a target; each is 3 to 5 short Swahili (some code-switched) phrases the way an owner types the topic. **An alias asserts nothing beyond what its row already states.** Where a phrase could read as a claim, it is written as a question ("Class D permit ipo?"). An alias carries no figure the row does not carry. Three-to-five per row; 472 in all.
- **No new fact, no new source.** The row's own text and its source are unchanged; this batch changes nothing about any figure, rate or deadline.
- **How they would be used (R48, nothing now):** at the planned regen the aliases for approved rows are appended to the embedded text of the same row (retrieval text), the rank of each row is re-measured before and after (CLAUDE.md step zero), and any row whose rank falls is reverted.

## Rows deliberately given aliases despite being low-value or hedge rows
- `brave_search_blocked_tanzania` (row 41): an internal-tool note, not a user topic; aliases are minimal. **Decision 2 below.**
- `course_fee`, `trademark_renewal_period`, `minimum_contribution_months_health_insurance`: the row states "UNCONFIRMED" or "NOT SETTLEABLE"; aliases only route the question to that hedge row.
- The `p45` / `P9` rows (rows 3, 4): the aliases use Tanzania's own wording ("cheti cha mapato ya ajira cha mwaka"), plus the foreign form names a user might type.

## The aliases (row, key, aliases)
| row | key | aliases (retrieval text only) |
|---|---|---|
| 0 | `paye_band_2_rate` | kodi ya mshahara kiwango cha pili; PAYE ya mshahara wa 400,000; asilimia ya kodi ya mshahara juu ya 270,000; kodi ya mshahara daraja la pili |
| 2 | `paye_personal_relief` | punguzo la kodi ya mshahara; msamaha wa kwanza wa kodi kwa mfanyakazi; personal relief PAYE; kiwango cha mshahara kisichokatwa kodi |
| 3 | `paye_p9_deadline` | cheti cha kodi ya mshahara cha mwaka; fomu ya P9 ya mfanyakazi; mwajiri atoe cheti cha PAYE lini; cheti cha mapato ya ajira cha mwaka |
| 4 | `p45_not_tanzanian` | fomu ya P45 Tanzania; cheti nikiacha kazi cha kodi; P45 ya mfanyakazi aliyeacha kazi; karatasi ya kodi ya mwisho ya mshahara |
| 6 | `sdl_full_name` | SDL inamaanisha nini; SDL ni kodi gani; kodi ya mafunzo ya ufundi; ada ya SDL ni nini |
| 8 | `sdl_payer` | SDL anakatwa nani; SDL inakatwa kwenye mshahara wa mfanyakazi?; mfanyakazi alipe SDL?; mwajiri analipa SDL peke yake? |
| 11 | `nssf_penalty` | adhabu ya kuchelewa kulipa NSSF; nikichelewa kupeleka michango ya NSSF; faini ya NSSF kwa mwezi; riba ya michango ya NSSF |
| 12 | `nssf_retirement_age` | umri wa kustaafu NSSF; nitastaafu NSSF nikiwa na miaka mingapi; kustaafu mapema NSSF; pensheni ya NSSF kuanzia umri gani |
| 14 | `vat_reduced_rates` | VAT ya asilimia 5 au 10; chakula kina VAT ndogo?; bidhaa zenye VAT nafuu; VAT ya asilimia 16 |
| 15 | `vat_registration_threshold` | mauzo kiasi gani nisajiliwe VAT; kiwango cha kusajili VAT; lini nianze kulipa VAT; kizingiti cha VAT cha mauzo ya mwaka |
| 16 | `vat_withholding_goods` | VAT ya zuio kwa bidhaa; mnunuzi akate VAT asilimia 3; kuzuia VAT kwenye ununuzi wa bidhaa; withholding VAT bidhaa |
| 17 | `vat_withholding_services` | VAT ya zuio kwa huduma; kukata VAT asilimia 6 kwenye huduma; withholding VAT huduma; mnunuzi wa huduma akate VAT |
| 19 | `gn487a_effective_date` | amri ya wageni kufanya biashara ilianza lini; GN 487A ilianza lini; marufuku ya biashara kwa wageni tangu lini; tarehe ya kuanza kwa amri ya biashara za wageni |
| 23 | `gn605a_effective_date` | kima cha chini kipya cha mshahara kilianza lini; mshahara mpya wa chini unaanza lini; amri ya mshahara wa chini 2026; kima cha chini cha mshahara Januari 2026 |
| 24 | `gn605a_average_increase` | mshahara wa chini umeongezeka kwa asilimia ngapi; ongezeko la kima cha chini cha mshahara; mshahara wa chini wastani mpya; ongezeko la mishahara la sekta binafsi |
| 28 | `commissioner_objection_deadline` | TRA wajibu pingamizi baada ya muda gani; pingamizi la kodi litaamuliwa lini; TRA wanachukua muda gani kujibu pingamizi; muda wa Kamishna kuamua pingamizi |
| 29 | `trab_appeal_two_steps` | nakata rufaa baraza la rufaa za kodi; TRAB rufaa hatua zipi; rufaa ya kodi siku ngapi; baraza la rufaa za kodi taarifa ya nia |
| 30 | `objection_deposit_requirement` | napinga makadirio ya TRA nalipa kiasi gani kwanza; amana ya pingamizi la kodi; kupinga tathmini ya TRA kunahitaji malipo; theluthi ya kodi iliyokadiriwa |
| 32 | `stamp_duty_property_transfer` | ushuru wa stempu wa kuhamisha kiwanja; stamp duty ya kuuza nyumba; ushuru wa stempu wa hati ya kuhamisha ardhi; kuhamisha umiliki wa nyumba gharama za stempu |
| 33 | `permit_class_b_employed` | kibali cha kufanya kazi mgeni aliyeajiriwa; work permit ya mfanyakazi wa kigeni; Class B kibali cha ukaazi; kibali cha mgeni aliyeajiriwa na kampuni |
| 34 | `permit_class_a_investor` | kibali cha mwekezaji mgeni; Class A kibali cha ukaazi; kibali cha mgeni anayejiajiri; kibali cha ukaazi cha mwekezaji |
| 35 | `permit_class_c_categories` | kibali cha mtafiti au mmishonari; Class C kibali cha ukaazi; kibali cha mgeni mstaafu; kibali cha mgeni mtu wa kujitolea |
| 37 | `wht_deadline` | kodi ya zuio inapelekwa lini; withholding tax deadline; tarehe ya kulipa kodi ya zuio; kuwasilisha kodi ya zuio baada ya mwezi |
| 38 | `loss_carryforward_finance_act_2024` | hasara ya miaka iliyopita inapunguza kodi; kubeba hasara za biashara miaka minne; hasara ya biashara kodi ya mapato mwaka wa tano; kukata hasara za zamani |
| 40 | `tmda_replaces_tfda` | TFDA ni nini sasa; TMDA ni nini; mamlaka ya dawa na vifaa tiba; TFDA imebadilishwa jina |
| 42 | `paye_all_bands_sequence` | viwango vyote vya kodi ya mshahara; PAYE ya mshahara wa 1,500,000; kodi ya mshahara kwa kila kiwango; jedwali la PAYE la mwezi |
| 43 | `paye_nonresident_flat_rate` | mfanyakazi mgeni anakatwa kodi ngapi; PAYE ya asiye mkazi; mfanyakazi wa kigeni asilimia 15; kodi ya mshahara kwa asiye mkazi |
| 46 | `wcf_disease_reporting_deadline` | ugonjwa wa kazini nitoe taarifa lini; kuripoti ugonjwa wa kazini WCF; siku za kuarifu ugonjwa unaotokana na kazi; taarifa ya ugonjwa kazini kwa mwajiri |
| 47 | `gn605a_increment_range` | ongezeko la mshahara wa chini kwa sekta; sekta iliyopata ongezeko kubwa zaidi; mshahara wa chini umeongezeka shilingi ngapi; ongezeko dogo na kubwa la mishahara |
| 49 | `wht_director_fees` | kodi ya zuio ya posho ya bodi; ada ya mkurugenzi inakatwa kodi ngapi; malipo ya wakurugenzi withholding; posho ya kikao cha bodi kodi |
| 52 | `wcf_accident_reporting_deadline` | nimeumia kazini nitoe taarifa lini; ajali kazini taarifa siku ngapi; mwajiri ajulishe WCF ajali lini; kuripoti ajali ya kazini |
| 54 | `dse_25_rate_three_years_only` | kampuni iliyoorodheshwa DSE kodi ya asilimia 25; kodi ndogo ya kampuni ya soko la hisa; kupunguziwa kodi ya kampuni baada ya kuorodheshwa; DSE punguzo la kodi miaka mitatu |
| 55 | `permit_class_d_does_not_exist` | kibali Class D; Class D permit ipo?; aina za vibali vya ukaazi; vibali vya kuishi Tanzania ni vingapi |
| 56 | `gn487a_transitional_provision` | mgeni mwenye leseni ya zamani aendelee; leseni ya mgeni kabla ya Julai 2025; kuhuisha leseni ya mgeni; wageni waliopewa leseni kabla ya amri |
| 60 | `gn487a_visa_revocation` | mgeni akihukumiwa viza yake inafutwa; kufutiwa kibali cha ukaazi kwa kosa la biashara; adhabu ya mgeni kufanya biashara iliyokatazwa; kufutwa kwa viza ya mgeni |
| 61 | `vat_withholding_remittance_deadline` | VAT ya zuio inapelekwa TRA lini; kuwasilisha VAT ya zuio siku ngapi; mwisho wa kulipa VAT ya zuio; withholding VAT remittance |
| 62 | `vat_late_registration_penalty` | adhabu ya kutosajili VAT; nimechelewa kusajiliwa VAT faini; kutosajili VAT kosa la jinai; faini ya kukwepa kusajili VAT |
| 65 | `vat_withholding_formula_correct` | VAT ya zuio inakokotolewa kwa nini; asilimia 3 ya bei bila VAT; msambazaji anapokea kiasi gani baada ya zuio la VAT; mfano wa kukokotoa VAT ya zuio |
| 66 | `wcf_threshold_no_minimum` | WCF mwajiri mmoja mwenye mfanyakazi mmoja; WCF inahitajika wafanyakazi wangapi; nina mfanyakazi mmoja nilipe WCF; WCF na SDL tofauti ya idadi ya wafanyakazi |
| 68 | `wcf_paid_to_fund_not_tra` | WCF nalipa TRA au wapi; michango ya WCF inalipwa wapi; WCF portal malipo; mfuko wa fidia unalipwa kwa nani |
| 71 | `vat_threshold_200m_july2024_increase` | kizingiti cha VAT kimepanda lini; VAT milioni 100 hadi milioni 200; kiwango kipya cha kusajili VAT; mauzo ya kusajili VAT yamebadilika |
| 72 | `GN605A_effective_date` | amri mpya ya mshahara wa chini inaanza lini; mshahara wa chini wa 2022 bado unatumika?; kima cha chini kipya kuanzia lini; amri ya mshahara wa chini ya zamani imefutwa |
| 75 | `GN605A_key_sector_rates` | mshahara wa chini wa kilimo; mshahara wa chini wa hoteli na mabaa; kima cha chini cha mfanyakazi wa mgahawa; mshahara wa chini kwa sekta |
| 77 | `VAT_withholding_base_disputed` | VAT ya zuio inakatwa kwenye bei au kwenye VAT; msingi wa kukokotoa VAT ya zuio; kokotoa VAT ya zuio ya ankara; zuio la VAT linahesabiwa vipi |
| 78 | `NSSF_split_triggers` | NSSF mwajiri anaweza kuchangia zaidi ya asilimia 10; NSSF asilimia 20 inagawanywaje; makato ya NSSF kwenye mshahara; mchango wa mwajiri na mfanyakazi NSSF |
| 79 | `BRELA_fees_hedge` | ada za BRELA ni kiasi gani; gharama za kusajili BRELA; ada ya ritani ya mwaka BRELA; BRELA ada hubadilika |
| 81 | `brela_partnership_registration` | kusajili ushirika wa kibiashara; ubia wa biashara BRELA; partnership deed ni nini; kusajili biashara ya watu wawili |
| 82 | `brela_business_structures` | aina za biashara BRELA; biashara ya mtu mmoja au kampuni; jina la biashara au kampuni nichague lipi; biashara ya ubia au kampuni ndogo |
| 84 | `nssf_employer_registration_deadline` | nimeajiri mfanyakazi nisajili NSSF lini; mwajiri kujisajili NSSF muda gani; kusajili kampuni NSSF mwezi mmoja; kuandikisha mwajiri NSSF |
| 85 | `efd_approved_supplier_verification` | msambazaji wa mashine ya EFD aliyeidhinishwa; ninunue EFD kwa nani; orodha ya wasambazaji wa EFD wa TRA; nijuaje muuzaji wa EFD ni halali |
| 88 | `BRELA_COSOTA_split` | hakimiliki naenda wapi BRELA au COSOTA; alama ya biashara na hakimiliki ni sawa?; COSOTA na BRELA tofauti yake; kulinda wimbo wangu usajili wapi |
| 89 | `SDL_source_law` | SDL inatokana na sheria ipi; kiwango cha SDL asilimia ngapi; SDL inakusanywa na nani; kodi ya SDL ya asilimia 3.5 |
| 91 | `gn487a_mgeni_cap357_definition` | mgeni ni nani kwa mujibu wa amri; raia wa Tanzania kwa kuzaliwa au kuasiliwa; nani anahesabiwa si raia; mtu aliyepewa uraia anafanya biashara |
| 92 | `gn487a_msaidizi_definition` | Mtanzania anayemsaidia mgeni kufanya biashara; kumkopesha mgeni jina langu la biashara; kutumia leseni yangu kwa mgeni; msaidizi wa mgeni kwenye biashara |
| 94 | `vat_withholding_buyer_remits_directly` | mnunuzi apeleke VAT ya zuio TRA mwenyewe; VAT ya zuio inalipwa kupitia ritani ya muuzaji?; nani anapeleka VAT ya zuio; withholding agent VAT |
| 98 | `company_name_change_fee` | gharama ya kubadilisha jina la kampuni; ada ya kubadili jina la kampuni; kubadili jina la kampuni BRELA; nataka kubadili jina la kampuni yangu |
| 101 | `certified_copy_agreement_law_constitution_fee` | ada ya nakala ya katiba ya kampuni ya nje; kampuni ya kigeni nakala iliyothibitishwa BRELA; gharama ya kuwasilisha katiba ya kampuni ya kigeni; kampuni ya nje ada ya hati ya msingi |
| 102 | `act_section_12` | kampuni ya kigeni inayofanya biashara Tanzania; kusajili tawi la kampuni ya nje; sehemu ya 12 ya Sheria ya Kampuni; kampuni iliyosajiliwa nje ya nchi Tanzania |
| 103 | `risk_assessment_frequency` | tathmini ya hatari kazini; OSHA risk assessment lini; kiwanda chenye kemikali hatari tathmini; ukaguzi wa hatari mahali pa kazi |
| 106 | `vat_registration_notification_deadline_commissioner` | TRA wamenisajili VAT bila kuomba; nimesajiliwa VAT na Kamishna nijulishwe lini; kusajiliwa VAT na TRA bila ombi; siku 14 za kujulishwa VAT |
| 107 | `vat_return_submission_deadline` | ritani ya VAT lini; mwisho wa kuwasilisha VAT; tarehe 20 VAT; VAT ya mwezi inalipwa lini |
| 109 | `workers_compensation_rules_citation` | kanuni za fidia kwa wafanyakazi 2016; GN 185 ya 2016; kanuni za WCF; sheria ya fidia kwa wafanyakazi kanuni |
| 110 | `workers_compensation_amendment_rules_citation` | marekebisho ya kanuni za fidia 2021; GN 668 ya 2021; kanuni za WCF zilizorekebishwa; WCF kanuni mpya ya 2021 |
| 111 | `minimum_directors` | wakurugenzi wangapi kwenye kampuni; kampuni ya mkurugenzi mmoja; idadi ya wakurugenzi BRELA; mkurugenzi ni mfanyakazi? |
| 112 | `minimum_shareholders` | wanahisa wangapi kusajili kampuni; kampuni ya mwanahisa mmoja; naweza kusajili kampuni peke yangu; idadi ya wanahisa kampuni binafsi |
| 113 | `registration_certificate_processing_time` | cheti cha kampuni kinapatikana baada ya siku ngapi; kusajili kampuni inachukua muda gani; BRELA wanatoa cheti baada ya muda gani; muda wa kupata cheti cha usajili |
| 114 | `annual_return_form_number` | fomu ya ritani ya mwaka ya kampuni; form namba 128 BRELA; annual return ya kampuni fomu gani; kujaza ritani ya mwaka BRELA |
| 115 | `beneficial_owner_information_penalty_maximum` | faini ya kutotaja wamiliki manufaa; adhabu ya kutoripoti beneficial owner; kosa la kuficha mmiliki halisi wa kampuni; taarifa za wamiliki manufaa BRELA faini |
| 116 | `business_name_maintenance_fee` | ada ya kila mwaka ya jina la biashara; ada ya uendeshaji wa jina la biashara; kuhuisha jina la biashara kila mwaka; gharama ya kuendeleza jina la biashara BRELA |
| 117 | `name_similarity_threshold` | jina la kampuni linafanana na lingine; BRELA wanakataaje jina la biashara; jina langu limekataliwa kwa kufanana; jina la biashara linalokubalika |
| 118 | `trademark_renewal_period` | alama ya biashara inahuishwa baada ya miaka mingapi; kuhuisha nembo ya biashara; usajili wa nembo unaisha lini; ada ya kuhuisha alama ya biashara |
| 119 | `application_fee_patent` | ada ya kuomba hataza; gharama ya kuomba hati miliki ya uvumbuzi; kusajili uvumbuzi BRELA ada; hataza ya uvumbuzi wangu |
| 120 | `patent_term` | hataza hudumu miaka mingapi; hati miliki ya uvumbuzi inaisha lini; kuongeza muda wa hataza; ulinzi wa uvumbuzi muda gani |
| 121 | `company_director_minimum_age` | umri wa chini wa mkurugenzi; kijana wa miaka 17 mkurugenzi wa kampuni; mkurugenzi awe na miaka mingapi; mtoto kuwa mkurugenzi |
| 122 | `course_fee` | ada ya mafunzo ya OSHA; gharama ya kozi ya usalama kazini; mafunzo ya afya na usalama kazini bei; kozi ya OSHA ni shilingi ngapi |
| 123 | `vat_deferment_limit_date` | kuahirisha VAT ya mashine zinazoagizwa; VAT deferment ya vifaa vya mtaji; VAT ya mitambo ya kuagiza inaahirishwa tena; lini VAT deferment iliisha |
| 124 | `vat_deferment_threshold_percentage` | masharti ya kuahirisha VAT ya mitambo; asilimia ya mauzo yanayotozwa VAT deferment; nani anastahili VAT deferment; VAT deferment kustahili |
| 125 | `vat_deferment_minimum_value` | thamani ya chini ya VAT deferment; VAT ya kuahirisha kiasi cha chini; kuahirisha VAT ya mashine ya shilingi milioni 10; kiwango cha chini cha VAT deferment |
| 126 | `vat_deferment_form_number` | fomu ya kuomba VAT deferment; ITX 247.02.E; kuomba kuahirisha VAT mtandaoni; maombi ya VAT deferment TanESW |
| 127 | `gn487a_full_legal_name` | amri ya marufuku ya biashara kwa wasio raia; GN 487A ni nini; jina kamili la amri ya wageni biashara; Business Licensing Order ya wasio raia |
| 128 | `gn487a_vs_gn605a_disambiguation` | GN 487A na GN 605A tofauti; amri ya wageni au ya mshahara; 487A ni kuhusu nini; 605A ni kuhusu nini |
| 129 | `gn487a_legal_authority` | amri ya wageni imetolewa chini ya sheria ipi; Sheria ya Leseni za Biashara na amri ya wageni; mamlaka ya amri ya wageni biashara; waziri alitoa amri ya wageni kwa sheria gani |
| 130 | `gn487a_salon_exception` | mgeni kufungua saluni; saluni ya mgeni hotelini; saluni ya wageni Tanzania; mgeni kufanya biashara ya saluni utalii |
| 131 | `gn487a_prohibited_activity_1` | mgeni kuuza bidhaa duka la rejareja; wageni wa jumla na rejareja; mgeni kufungua duka; biashara ya reja reja kwa mgeni |
| 132 | `gn487a_prohibited_activity_2` | mgeni kufanya huduma za pesa kwa simu; wakala wa M-Pesa mgeni; mgeni kutuma pesa kwa simu kama biashara; huduma ya mobile money kwa wageni |
| 134 | `gn487a_prohibited_activity_4` | mgeni kufungua saluni ya nywele; saluni isipokuwa hotelini; mgeni na biashara ya urembo; wageni na saluni |
| 135 | `gn487a_prohibited_activity_5` | mgeni kufanya usafi wa nyumba na ofisi; kampuni ya usafi ya mgeni; mgeni kusafisha mazingira kama biashara; huduma ya usafi kwa wageni |
| 136 | `gn487a_prohibited_activity_6` | mgeni kuchimba madini kidogo kidogo; mchimbaji mdogo mgeni; wageni na uchimbaji mdogo wa madini; madini ya wachimbaji wadogo mgeni |
| 137 | `gn487a_prohibited_activity_7` | mgeni kupeleka vifurushi ndani ya nchi; huduma ya posta na mizigo kwa mgeni; mgeni kufanya kazi ya courier; uwasilishaji wa vifurushi kwa wageni |
| 138 | `gn487a_prohibited_activity_8` | mgeni kuwa mwongoza watalii; tour guide mgeni ndani ya nchi; wageni kuongoza watalii; mwongoza utalii asiye raia |
| 139 | `gn487a_prohibited_activity_9` | mgeni kuanzisha redio au televisheni; kituo cha redio cha mgeni; wageni na vituo vya TV; mgeni kumiliki redio |
| 140 | `gn487a_prohibited_activity_10` | mgeni kufungua jumba la makumbusho; duka la zawadi na sanaa kwa mgeni; mgeni na curio shop; wageni na maduka ya vinyago |
| 141 | `gn487a_prohibited_activity_11` | mgeni kuwa dalali wa nyumba; udalali wa biashara kwa wageni; wakala wa mali isiyohamishika mgeni; wageni na biashara ya udalali |
| 142 | `gn487a_prohibited_activity_12` | mgeni kufanya clearing and forwarding; huduma ya kuondoa mizigo bandarini kwa mgeni; wageni na wakala wa forodha; clearing agent asiye raia |
| 143 | `gn487a_prohibited_activity_13` | mgeni kununua mazao shambani; wageni na ununuzi wa mazao kwa wakulima; mgeni kununua mazao kutoka shambani; mnunuzi wa mazao shambani mgeni |
| 144 | `gn487a_prohibited_activity_14` | mgeni kumiliki mashine za kamari; mashine za bahati nasibu kwa mgeni; wageni na gaming machines; kamari nje ya kasino mgeni |
| 145 | `gn487a_prohibited_activity_15` | mgeni kuendesha kiwanda kidogo; wageni na viwanda vidogo na vya kati; kiwanda kidogo cha mgeni; mgeni na biashara ya viwanda vidogo |
| 146 | `gn487a_total_prohibited_activities` | biashara zilizokatazwa kwa wageni ni ngapi; orodha ya biashara 15 za wageni; shughuli za marufuku kwa wageni; wageni hawaruhusiwi kufanya biashara gani |
| 148 | `unpaid_contribution_penalty_frequency` | adhabu ya michango ya NSSF kila mwezi; riba ya NSSF inatozwa mara ngapi; kuchelewa NSSF mwezi mmoja au sehemu yake; faini ya NSSF kwa kila mwezi |
| 149 | `minimum_monthly_contributions_for_retirement_pension` | michango ya NSSF kupata pensheni; miezi mingapi ya michango ili nipate pensheni; NSSF miezi 180; pensheni ya NSSF masharti ya michango |
| 150 | `minimum_contribution_months_health_insurance` | bima ya afya ya NSSF michango ya miezi mitatu; NSSF matibabu masharti ya michango; fao la afya la NSSF; kutibiwa kwa NSSF nahitaji michango mingapi |
| 152 | `duration_of_maternity_cash_benefit` | fao la uzazi NSSF wiki ngapi; likizo ya uzazi malipo ya NSSF; nitalipwa wiki ngapi nikijifungua; maternity benefit NSSF muda |
| 154 | `employer_notification_deadline_before_retirement` | mwajiri ajulishe NSSF kabla ya mfanyakazi kustaafu; taarifa ya kustaafu kwa NSSF miezi sita; ninastaafu mwajiri anatakiwa kufanya nini; kuarifu NSSF kustaafu |
| 155 | `fund_payment_deadline_after_retirement_notification` | NSSF inalipa pensheni baada ya siku ngapi; malipo ya mstaafu yanachukua muda gani; siku 60 za NSSF kulipa; nimestaafu NSSF itanilipa lini |
| 156 | `pensionable_age` | umri wa pensheni NSSF; kustaafu miaka 60; umri wa kupata pensheni; pensionable age ni nini |
| 159 | `penalty_imprisonment_non_citizen` | mgeni anayekiuka amri afungwe miezi mingapi; kifungo cha mgeni kwa biashara iliyokatazwa; adhabu ya jela kwa mgeni; miezi sita jela kwa mgeni |
| 160 | `penalty_fine_tanzanian_citizen` | Mtanzania anayemsaidia mgeni faini ni kiasi gani; faini ya shilingi milioni 5 kwa msaidizi wa mgeni; adhabu ya raia anayemkopesha mgeni leseni; faini kwa mwenyeji anayesaidia mgeni |
| 161 | `penalty_imprisonment_tanzanian_citizen` | Mtanzania anayemsaidia mgeni kifungo cha miezi mingapi; jela kwa msaidizi wa mgeni; kifungo cha raia anayemsaidia mgeni; miezi mitatu jela msaidizi wa mgeni |
| 162 | `gn487a_shareholder_vs_operator_distinction` | mgeni kuwa mwanahisa wa kampuni ya Mtanzania; mgeni kuwekeza kwenye biashara ya mwenyeji; mgeni kununua hisa na kutoendesha biashara; mwekezaji mgeni asiyeendesha biashara |
| 167 | `presumptive_tax_bands` | kodi ya makadirio kwa mauzo ya mwaka; kodi ya duka dogo; kodi ya biashara ndogo mauzo milioni 20; kiasi cha kodi ya makadirio kwa mfanyabiashara mdogo |
| 168 | `presumptive_tax_ceiling` | kodi ya makadirio mauzo yakizidi milioni 200; kikomo cha kodi ya makadirio; mauzo kiasi gani siyo tena makadirio; makadirio hadi mauzo ya shilingi ngapi |
| 169 | `presumptive_excluded_services` | mshauri na kodi ya makadirio; mwalimu wa kujitegemea kodi ya makadirio; wataalamu wanalipa kodi ya makadirio?; mkandarasi na kodi ya makadirio |
| 173 | `council_service_levy_is_a_cap_not_a_rate` | ushuru wa huduma wa halmashauri asilimia ngapi; kikomo cha ushuru wa huduma ya biashara; ushuru wa halmashauri wa mauzo; ushuru wa huduma asilimia 0.3 ya mauzo |
| 174 | `council_service_levy_non_corporate_conflict` | mfanyabiashara mdogo analipa ushuru wa huduma; ushuru wa huduma kwa mtu binafsi; duka langu linalipa service levy; ushuru wa halmashauri kwa wasio kampuni |
| 175 | `market_dues_no_national_amount` | ushuru wa soko ni shilingi ngapi; ada ya genge sokoni; ushuru wa soko kwa siku; kiwango cha ushuru wa soko halmashauri |
| 176 | `market_dues_exemptions` | nani hatozwi ushuru wa soko; mkulima anauza mazao yake hatozwi ushuru; msamaha wa ushuru wa soko; wakulima na ushuru wa soko |
| 177 | `business_licence_fee_national_schedule_local_collection` | leseni ya biashara ni shilingi ngapi; ada ya leseni ya biashara halmashauri; bei ya leseni ya duka; ada ya leseni inakusanywa wapi |

## Decisions for the founder
1. **Approve the whole alias set as drafted (118 rows, 472 aliases)**, or name the rows to cut or reword. The aliases are retrieval text only and assert nothing; the only risk is a retrieval-rank change, which is measured at the regen and reverted per row.
2. **`brave_search_blocked_tanzania` (row 41)**: keep its aliases, or drop the row from the alias batch (it is not an owner topic)?
3. **Rows with a Swahili ask-aligned lead that lack the everyday term** (matrix note): this batch gave aliases to the 118 English rows only. If you want the Swahili-lead rows checked row by row for a missing everyday term ("kodi ya mshahara", "mashine ya risiti", "kiinua mgongo"), say so and I will list them separately (not in this batch).

## After approval (nothing is done before it)
Approved aliases are recorded as a sidecar (`docs/answer_statements/v19_batch_08_aliases_2026_12_16.json`, key to aliases) and queued in `docs/regen_pending.md` (R48): no regen, no deploy; the served text of every row is unchanged. Probe check at the regen: the rank of each of the 118 rows for its own aliases, before and after.
