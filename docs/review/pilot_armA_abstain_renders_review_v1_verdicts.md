# Pilot arm A: abstain renders review (2026-12-26)

> **ON HOLD (the pilot is not run or approved).** Non-sealed only. Arm A adds 235 abstain renders (P3: v20 one-fact abstain wordings shown with 2 facts, P4: with 3). Every added fact was checked with the non-answering rule (`scripts/qwen17/non_answering.py`); **82 renders had an added fact REPLACED** (it was flagged: it answers or may answer the question) and all 82 are below, plus a random 20 of the other 153 (seed 20261226), 102 rows in batches of 10.

Per row reply **OK** (no shown fact answers the question) or **BAD: which fact**. An ADDED fact is marked; for a replaced render the fact it replaced is named.

> **ARCHIVE (superseded 2026-12-26).** Advisor verdicts on these 102 renders: BAD q20_00127_k2, q20_00086_k2, q20_00328_k3, q20_00708_k2; AMBIGUOUS q20_00438_k3, q20_00907_k3, q20_00763_k2, q20_00528_k2, q20_00728_k2, q20_00313_k2; the rest OK. 3 of the 20 random un-replaced renders were bad: the non-answering rule misses about 15% of same-topic facts. Replaced by a rule that draws every ADDED fact from a DIFFERENT topic family; see `docs/review/pilot_armA_abstain_renders_review_v2.md`.

## Batch 1 of 11

### `q20_00016_k2` (P3_abstain_k2, source row `q20_00016`, ADDED FACT REPLACED)
- **Question:** nauza bila leseni, faini ni 50k hadi 300k?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.
- **Fact 2 (ADDED, `vat_registration_threshold_six_months`):** Kizingiti cha kusajili VAT: mauzo ya TZS 100,000,000 kwa miezi 6 (GN 448Y ya 2023; Sheria ya VAT).
- Replaced added fact(s): `OSHA_penalties`
- **Founder verdict:** OK

### `q20_01031_k3` (P4_abstain_k3, source row `q20_01031`, ADDED FACT REPLACED)
- **Question:** GN 605A tarehe
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Fomu P45 inatumika Tanzania? Fomu P45 ni ya Uingereza. Tanzania ajira inapoisha, mwajiri humpa mfanyakazi cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).
- **Fact 2 (ADDED, `wcf_temporary_disablement_pay`):** Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
- **Fact 3 (ADDED, `paye_bands_with_examples`):** Mfano wa hesabu ya PAYE: PAYE kwa mshahara wa TZS 800,000 kwa mwezi (mkazi). Mshahara huu uko kwenye ngazi ya TZS 760,001 hadi 1,000,000: TZS 68,000 + asilimia 25 ya kinachozidi 760,000 (TZS 40,000) = TZS 68,000 + TZS 10,000 = TZS 78,000.
- Replaced added fact(s): `gn605a_effective_date`, `gn605a_issuer`
- **Founder verdict:** OK

### `q20_01013_k2` (P3_abstain_k2, source row `q20_01013`, ADDED FACT REPLACED)
- **Question:** naanzia wapi kusajili kampuni BRELA mtandaoni?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.
- **Fact 2 (ADDED, `industrial_licence_steps_documents`):** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- Replaced added fact(s): `trademark_registration_steps`
- **Founder verdict:** OK

### `q20_00891_k3` (P4_abstain_k3, source row `q20_00891`, ADDED FACT REPLACED)
- **Question:** royalties withholding ni asilimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `professional_service_fee_wht`):** Kodi ya zuio kwa mshauri, wakili, mhasibu, mkaguzi, mhandisi au huduma nyingine za kitaalamu: mkazi 5%, asiye mkazi 15%. Haisemi kiwango cha mkandarasi wa kawaida: thibitisha na TRA (Sheria ya Kodi ya Mapato).
- **Fact 2 (the original row's fact):** Fomu ya ombi la ahirisho la VAT kwa bidhaa za mtaji ni ipi? Ni fomu ITX.247.02.E (GN 448Y ya 2023, kanuni ya 4).
- **Fact 3 (ADDED, `wht_agent_failure_to_withhold`):** Wakala wa kodi ya zuio akishindwa kuzuia kodi anayotakiwa kuzuia, bado analazimika kuilipa TRA kama vile ameizuia, na anaweza kuidai kutoka kwa aliyelipwa. Aliyelipwa naye anawajibika pamoja naye kuilipa ndani ya siku 7 baada ya mwisho wa mwezi ambao alipokea malipo.
- Replaced added fact(s): `vat_withholding_services`, `paye_nonresident_flat_rate`
- **Founder verdict:** OK

### `q20_00668_k2` (P3_abstain_k2, source row `q20_00668`, ADDED FACT REPLACED)
- **Question:** Je, taasisi ya Serikali inayofanya shughuli za kiuchumi inatakiwa kusajiliwa VAT?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_withholding_agent_who`):** Nani ni wakala wa kuzuia VAT (withholding agent)? Ni Wizara inayohusika na fedha; taasisi ya Serikali inayobaki na sehemu au mapato yake yote iliyokusanya; na mtu aliyesajiliwa ambaye Kamishna Mkuu amemteua kwa tangazo (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
- **Fact 2 (the original row's fact):** Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- Replaced added fact(s): `vat_voluntary_registration`
- **Founder verdict:** OK

### `q20_00011_k2` (P3_abstain_k2, source row `q20_00011`, ADDED FACT REPLACED)
- **Question:** biashara ya mtu mmoja na kampuni zinatofautianaje kwa BRELA?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja hilo, haielezei sifa ya bidhaa au huduma, na si kinyume cha sheria na maadili. Unaambatisha picha au mchoro wa alama, fomu ya majumuisho (consolidated form), na fomu TM/SM 1 ikiwa mwombaji ni mwakilishi.
- **Fact 2 (ADDED, `trademark_fees`):** Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- Replaced added fact(s): `trademark_foreigners_and_companies`
- **Founder verdict:** OK

### `q20_00001_k3` (P4_abstain_k3, source row `q20_00001`, ADDED FACT REPLACED)
- **Question:** Kamishna wa TRA anapaswa kuamua pingamizi la kodi ndani ya muda gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `tra_pay_instalments_extension`):** Ukishindwa kulipa kodi kwa wakati, unaweza kuomba kwa maandishi kwa Kamishna Mkuu kuongezewa muda wa kulipa; akiona sababu ya msingi anaweza kusogeza tarehe ya kulipa kodi yote au sehemu yake, na atakujulisha uamuzi wake kwa maandishi. TRA pia inaruhusu kulipa kwa awamu; ukishindwa kulipa awamu yoyote, deni lote pamoja na riba linadaiwa mara moja.
- **Fact 2 (ADDED, `tra_pay_taxes_channel`):** Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.
- **Fact 3 (the original row's fact):** Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi. TRA ikichelewa, inakulipa riba kwa kiwango cha kisheria kuanzia tarehe ya uamuzi hadi siku ya kulipa.
- Replaced added fact(s): `tra_pay_instalments_extension`, `objection_extension_statutory_right`
- **Founder verdict:** OK

### `q20_00921_k2` (P3_abstain_k2, source row `q20_00921`, ADDED FACT REPLACED)
- **Question:** chati za kufundishia VAT?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_turnover_what_counts`):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Fact 2 (the original row's fact):** Unawasilisha ritani ya kodi mtandaoni kupitia Taxpayer Portal ya TRA, au ana kwa ana kwenye ofisi ya TRA ambako umesajiliwa. Ukikosea ritani, unawasilisha ritani iliyorekebishwa kwa njia hiyo hiyo. Unaweza kuwasilisha ritani za miaka iliyopita, lakini adhabu au riba zinaweza kutozwa.
- Replaced added fact(s): `vat_exempt_education_materials`
- **Founder verdict:** OK

### `q20_00917_k2` (P3_abstain_k2, source row `q20_00917`, ADDED FACT REPLACED)
- **Question:** kampuni nyingine zinahitaji wakurugenzi wangapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ada ya ukaguzi wa umeme OSHA kwa VITUO VYA MAFUTA VIJIJINI (majaribio manne: Polarity, Continuity, Earth Resistance, Insulation Test) ilipunguzwa mwaka 2025 kutoka TZS 650,000 hadi TZS 150,000 ili kuhamasisha uwekezaji vijijini. Hii SI ada ya jumla ya ukaguzi wa umeme kwa maeneo yote ya kazi -- kila kiwanda/eneo la kazi linalotumia umeme linahitajika kukaguliwa KILA MWAKA chini ya Cap.297, kwa ada tofauti isiyothibitishwa (si TZS 650,000 wala 150,000).
- **Fact 2 (ADDED, `company_director_minimum_age`):** Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- Replaced added fact(s): `minimum_directors`
- **Founder verdict:** OK

### `q20_00255_k2` (P3_abstain_k2, source row `q20_00255`, ADDED FACT REPLACED)
- **Question:** GN 487A itaendelea kutumika hadi lini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya.
- **Fact 2 (ADDED, `gn487a_vs_gn605a_disambiguation`):** GN 487A na GN 605A ni nini, na zinatofautianaje? GN 487A (Tangazo la Serikali Na. 487A) ni Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025: lilianza kutumika tarehe 28 Julai 2025 na linawazuia wasio raia kufanya shughuli 15 za biashara. GN 605A (Tangazo la Serikali Na. 605A) ni Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi: lilichapishwa tarehe 13 Oktoba 2025, lilianza kutumika tarehe 1 Januari 2026, linaweka kima cha chini cha mshahara na kufuta agizo la 2022. Namba tofauti, mada tofauti, wizara tofauti.
- Replaced added fact(s): `gn487a_effective_date`
- **Founder verdict:** OK

## Batch 2 of 11

### `q20_00953_k2` (P3_abstain_k2, source row `q20_00953`, ADDED FACT REPLACED)
- **Question:** Likizo ya uzazi kwa mtoto aliyezaliwa kabla ya wakati inaendelea hadi wiki ngapi za ujauzito?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Fact 2 (ADDED, `paternity_leave_days`):** Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
- Replaced added fact(s): `maternity_leave_days`
- **Founder verdict:** OK

### `q20_00266_k2` (P3_abstain_k2, source row `q20_00266`, ADDED FACT REPLACED)
- **Question:** kibali cha Class B ni cha nani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Shughuli ya 14 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Umiliki au uendeshaji wa mashine au vifaa vya kamari, isipokuwa ndani ya majengo ya kasino.
- **Fact 2 (ADDED, `gn487a_msaidizi_definition`):** Msaidizi (facilitator) chini ya GN 487A ni nani? Ni raia wa Tanzania anayemsaidia au kumwezesha mgeni kufanya shughuli yoyote kati ya 15 zilizozuiwa; hii inajumuisha kukopesha jina, leseni ya biashara au utambulisho wake ili mgeni aendeshe biashara iliyozuiwa, na inaweza kujumuisha mengine. Adhabu ya msaidizi: faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3. Msaidizi na mgeni wote wawili wanaadhibiwa. Faini kwa mgeni mwenyewe ni tofauti: si chini ya TZS 10,000,000.
- Replaced added fact(s): `permit_class_d_does_not_exist`
- **Founder verdict:** OK

### `q20_00935_k2` (P3_abstain_k2, source row `q20_00935`, ADDED FACT REPLACED)
- **Question:** NSSF jumla ya mwajiri na mfanyakazi ni 20%?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Viwango vya chini vya mshahara kwa mwezi vya baadhi ya sekta chini ya GN 605A ni vipi? Kilimo (mazao na mifugo): TZS 175,000. Hoteli za nyota 5 na 4: TZS 375,000. Baa, migahawa na hoteli na nyumba za wageni za nyota moja na mbili (Jedwali la Pili, kipengele 5(c)): TZS 195,000. Uchimbaji madini (utafutaji): TZS 695,000. Nishati ya kimataifa: TZS 765,900. Benki za biashara: TZS 733,000. Ujenzi Daraja la I: TZS 515,000. Mawasiliano ya simu: TZS 644,000. Viwanda: TZS 200,000.
- **Fact 2 (ADDED, `nssf_unemployment_benefit`):** Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
- Replaced added fact(s): `nssf_employer_rate`
- **Founder verdict:** OK

### `q20_00443_k2` (P3_abstain_k2, source row `q20_00443`, ADDED FACT REPLACED)
- **Question:** VAT nalipa lini kwa mwezi uliopita?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_turnover_what_counts`):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Fact 2 (the original row's fact):** Nitatakiwa kusajiliwa VAT kuanzia lini? Kuanzia siku ya kwanza ya mwezi ambao mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 200,000,000, au mauzo ya miezi 6 iliyoishia mwishoni mwa mwezi uliopita yamefikia TZS 100,000,000 (Sheria ya VAT; GN 448Y ya 2023).
- Replaced added fact(s): `vat_credit_sale_timing`
- **Founder verdict:** OK

### `q20_01003_k2` (P3_abstain_k2, source row `q20_01003`, ADDED FACT REPLACED)
- **Question:** fidia ya miezi 6 hadi 12 inatolewa lini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `wcf_employer_pays_first_month`):** Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
- **Fact 2 (the original row's fact):** Fomu P45 inatumika Tanzania? Fomu P45 ni ya Uingereza. Tanzania ajira inapoisha, mwajiri humpa mfanyakazi cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).
- Replaced added fact(s): `unfair_termination_remedies_compensation`
- **Founder verdict:** OK

### `q20_00463_k3` (P4_abstain_k3, source row `q20_00463`, ADDED FACT REPLACED)
- **Question:** kampuni inayolipa ushuru wa huduma inalipa pia ushuru wa mazao?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `market_dues_exemptions`):** Nani hatozwi ushuru wa soko? Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga. Ukiwa katika makundi haya na unadaiwa, omba maelezo kwa maandishi.
- **Fact 2 (the original row's fact):** Je, mfanyabiashara mmoja mmoja (si kampuni) analipa ushuru wa huduma wa halmashauri? Sheria inagongana. Kifungu cha msingi kinamtaja mtu yeyote mwenye leseni ya biashara na mauzo yanayozidi TZS 4,000,000, lakini Jedwali la Sheria ya Fedha za Serikali za Mitaa bado linaorodhesha wasio-corporate (non-corporate entities) kama wasiotozwa ushuru wa huduma. Uliza halmashauri yako na omba jibu kwa maandishi.
- **Fact 3 (ADDED, `business_licence_authority`):** Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- Replaced added fact(s): `council_service_levy_who_pays_threshold`, `market_dues_exemptions`
- **Founder verdict:** OK

### `q20_00136_k3` (P4_abstain_k3, source row `q20_00136`, ADDED FACT REPLACED)
- **Question:** kodi ya mapato kwa awamu nalipa miezi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `depreciation_classes_rates`):** Mali ya biashara huwekwa kwenye makundi na kushuka thamani kwa viwango vya kila mwaka: kundi la 1 (kompyuta, magari na mabasi madogo ya chini ya abiria 30, malori ya chini ya tani 7, mitambo ya ujenzi) asilimia 37.5; kundi la 2 (mabasi ya abiria 30 au zaidi, malori mazito, treni, meli, ndege, mitambo ya kilimo na viwandani) asilimia 25; kundi la 3 (samani na vifaa vya ofisi, mali nyingine isiyo kwenye kundi jingine) asilimia 12.5. Makundi 1 hadi 3 hutumia njia ya salio linalopungua.
- **Fact 2 (ADDED, `loss_relief_floor_exceptions`):** Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni inayofanya biashara ya kilimo au kutoa huduma za afya au elimu.
- **Fact 3 (the original row's fact):** Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni zilizoorodheshwa DSE (Soko la Hisa la Dar es Salaam) zenye angalau asilimia 25 ya hisa zao kwa umma hulipa asilimia 25 kwa miaka mitatu tangu tarehe ya kuorodheshwa.
- Replaced added fact(s): `corporate_income_tax_return`, `individual_income_tax_return`
- **Founder verdict:** OK

### `q20_00919_k2` (P3_abstain_k2, source row `q20_00919`, ADDED FACT REPLACED)
- **Question:** biashara ya kimataifa leseni inatoka BRELA?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `industrial_licence_small_or_large`):** BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000), na hutoa leseni ya kiwanda baada ya ombi la mtandaoni.
- **Fact 2 (the original row's fact):** Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- Replaced added fact(s): `business_licence_authority`
- **Founder verdict:** OK

### `q20_01039_k2` (P3_abstain_k2, source row `q20_01039`, ADDED FACT REPLACED)
- **Question:** jina la biashara nasajili kwa simu yangu mwenyewe?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_registration_online_steps`):** Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki. Ombi linashughulikiwa baada ya malipo kupokelewa.
- **Fact 2 (the original row's fact):** Ada ya kuomba hataza ni kiasi gani? Ni TZS 12,000 (jedwali la ada la BRELA).
- Replaced added fact(s): `business_name_who_can_register`
- **Founder verdict:** OK

### `q20_00062_k3` (P4_abstain_k3, source row `q20_00062`, ADDED FACT REPLACED)
- **Question:** nani anaruhusiwa kusajili jina la biashara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `trademark_foreigners_and_companies`):** Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomiliki alama hutumia kitambulisho cha NIDA cha mmoja wa wafanyakazi wake kufungua akaunti.
- **Fact 2 (the original row's fact):** Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- **Fact 3 (ADDED, `tra_company_return_filer`):** Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Baada ya kutimiza wajibu wa kodi, kampuni hupata hati safi ya kodi (tax clearance) inayoiruhusu kupata leseni kutoka mamlaka nyingine za biashara.
- Replaced added fact(s): `business_name_registration_steps`, `trademark_foreigners_and_companies`
- **Founder verdict:** OK

## Batch 3 of 11

### `q20_00583_k2` (P3_abstain_k2, source row `q20_00583`, ADDED FACT REPLACED)
- **Question:** Kumfukuza mfanyakazi kwa sababu ya ulemavu ni halali?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, au mahitaji ya mwajiri), na utaratibu wa haki ulifuatwa. Asipothibitisha, kuachishwa kunahesabiwa si halali.
- **Fact 2 (ADDED, `wcf_constant_attendant_care_grant`):** Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza kutoa posho ya kusaidia gharama za huduma hiyo, ikiwa ni nyongeza ya fidia nyingine.
- Replaced added fact(s): `unfair_termination_remedies_compensation`
- **Founder verdict:** OK

### `q20_00931_k3` (P4_abstain_k3, source row `q20_00931`, ADDED FACT REPLACED)
- **Question:** return ya VAT inaisha tarehe ngapi kila mwezi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.
- **Fact 2 (ADDED, `vat_refund_deadline`):** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **Fact 3 (ADDED, `vat_turnover_what_counts`):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- Replaced added fact(s): `vat_return_due_and_payment`, `vat_credit_sale_timing`
- **Founder verdict:** OK

### `q20_00987_k2` (P3_abstain_k2, source row `q20_00987`, ADDED FACT REPLACED)
- **Question:** Ni huduma zipi nachagua kwenye BOS kusajili kampuni?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- **Fact 2 (ADDED, `brela_online_account`):** Ili kutumia huduma za BRELA mtandaoni unafungua akaunti kwenye mfumo wa BRELA (BOS, zamani ORS): raia wa Tanzania anatumia namba ya NIDA na asiye raia anatumia namba ya pasipoti, pamoja na barua pepe, namba ya simu na nywila; kisha unapokea jina la mtumiaji na kiungo cha kuamilisha akaunti.
- Replaced added fact(s): `business_name_registration_steps`
- **Founder verdict:** OK

### `q20_00072_k3` (P4_abstain_k3, source row `q20_00072`, ADDED FACT REPLACED)
- **Question:** cheti cha zuio nampa mfanyakazi aliyeacha kazi ndani ya siku ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.
- **Fact 2 (ADDED, `termination_notice_period`):** Notisi ya kuacha au kuachishwa kazi ni siku ngapi? Mwezi wa kwanza: siku 7. Baada ya hapo: siku 4 kwa mfanyakazi wa kila siku au kila wiki, siku 28 kwa wa kila mwezi. Mkataba unaweza kuweka muda mrefu zaidi ikiwa ni sawa kwa mwajiri na mfanyakazi. Notisi iandikwe ikitaja sababu na tarehe; mwajiri anaweza kulipa mshahara wa kipindi cha notisi badala yake (ELRA).
- **Fact 3 (ADDED, `retrenchment_severance_still_due`):** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- Replaced added fact(s): `termination_notice_period`, `wcf_accident_reporting_deadline`
- **Founder verdict:** OK

### `q20_00955_k2` (P3_abstain_k2, source row `q20_00955`, ADDED FACT REPLACED)
- **Question:** refund ya VAT naomba ndani ya miaka 3?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.
- **Fact 2 (ADDED, `vat_turnover_what_counts`):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- Replaced added fact(s): `vat_amend_return`
- **Founder verdict:** OK

### `q20_00142_k2` (P3_abstain_k2, source row `q20_00142`, ADDED FACT REPLACED)
- **Question:** nimehifadhi jina siku 30, naweza kuongezewa?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 2 (ADDED, `efd_wrong_entry_correction_20_days`):** Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- Replaced added fact(s): `objection_extension_statutory_right`
- **Founder verdict:** OK

### `q20_00468_k3` (P4_abstain_k3, source row `q20_00468`, ADDED FACT REPLACED)
- **Question:** kubadilisha jina la kampuni ni 22k?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 2 (ADDED, `annual_return_filing_fee`):** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Fact 3 (ADDED, `company_minimum_directors_and_members`):** Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- Replaced added fact(s): `company_registration_ladder`, `annual_return_filing_fee`
- **Founder verdict:** OK

### `q20_00901_k2` (P3_abstain_k2, source row `q20_00901`, ADDED FACT REPLACED)
- **Question:** ada ya shule ya msingi binafsi ina VAT?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.
- **Fact 2 (ADDED, `VAT_withholding_base_disputed`):** VAT ya zuio inakokotolewa kwa msingi gani? Msingi ni thamani ya mauzo (ankara bila VAT). Sheria ya Fedha 2025 Kifungu 124 inagawanya kiwango cha kawaida cha asilimia 18: wakala wa kuzuia anazuia asilimia 3 (bidhaa) au asilimia 6 (huduma) ya mauzo, na muuzaji anapokea asilimia 15 au asilimia 12 mtawalia (3 + 15 = 6 + 12 = 18).
- Replaced added fact(s): `vat_exempt_education_materials`
- **Founder verdict:** OK

### `q20_00438_k3` (P4_abstain_k3, source row `q20_00438`, ADDED FACT REPLACED)
- **Question:** alama moja ya faini ya kodi ni elfu 20?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `trademark_fees`):** Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- **Fact 2 (ADDED, `tax_refund_timing_interest`):** Ukilipa kodi kupita kiasi, unaomba marejesho kwa maandishi ndani ya miaka mitatu tangu ulipolipa. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, na akikubali anarejesha ndani ya siku 14 tangu uamuzi. TRA ikichelewa, inakulipa riba kwa kiwango cha kisheria kuanzia tarehe ya uamuzi hadi siku ya kulipa.
- **Fact 3 (the original row's fact):** Kuchelewa kulipa kodi ifikapo tarehe ya mwisho pia ni kosa la jinai. Kodi ikizidi sarafu 50 (shilingi 1,000,000), adhabu ni faini ya sarafu 25 hadi 100 (shilingi 500,000 hadi 2,000,000) au kifungo cha miezi mitatu hadi mwaka mmoja, au vyote viwili. Kwa kodi ndogo, faini ni sarafu 10 hadi 25 (shilingi 200,000 hadi 500,000) au kifungo cha mwezi mmoja hadi miezi mitatu, au vyote viwili.
- Replaced added fact(s): `efd_customer_must_demand_receipt`, `trademark_fees`
- **Founder verdict:** AMBIGUOUS

### `q20_00423_k2` (P3_abstain_k2, source row `q20_00423`, ADDED FACT REPLACED)
- **Question:** refund ya VAT naomba ndani ya miaka mingapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_apply_within_30_days`):** Mauzo yangu ya mwaka yamefikia kizingiti cha VAT; nina muda gani kuomba usajili? Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe uliyotakiwa kusajiliwa. Mwakilishi wako anaweza kuomba kwa niaba yako (Sheria ya VAT).
- **Fact 2 (the original row's fact):** Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu. Ukiomba kabla hujapokea notisi ya ukaguzi, unalipa kodi ambayo haijalipwa pamoja na riba ya kuchelewa kulipa.
- Replaced added fact(s): `record_keeping_period`
- **Founder verdict:** OK

## Batch 4 of 11

### `q20_00927_k2` (P3_abstain_k2, source row `q20_00927`, ADDED FACT REPLACED)
- **Question:** notice period ya mfanyakazi wa mwezi ni siku ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** GN 605A ilianza kutumika lini? Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi (GN 605A) lilianza kutumika tarehe 1 Januari 2026.
- **Fact 2 (ADDED, `retrenchment_severance_still_due`):** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- Replaced added fact(s): `wcf_accident_reporting`
- **Founder verdict:** OK

### `q20_01017_k3` (P4_abstain_k3, source row `q20_01017`, ADDED FACT REPLACED)
- **Question:** kampuni ya kawaida inahitaji wakurugenzi wawili angalau?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_director_minimum_age`):** Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **Fact 2 (the original row's fact):** Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- **Fact 3 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- Replaced added fact(s): `company_minimum_directors_and_members`, `company_director_minimum_age`
- **Founder verdict:** OK

### `q20_00513_k2` (P3_abstain_k2, source row `q20_00513`, ADDED FACT REPLACED)
- **Question:** mimi si kampuni, nalipa ushuru wa huduma?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `business_licence_authority`):** Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- **Fact 2 (the original row's fact):** Kampuni inayolipa ushuru wa huduma haitozwi ushuru wa mazao (produce cess); ushuru wa huduma unalipwa badala ya ushuru wa viwanda (industrial cess).
- Replaced added fact(s): `council_service_levy_who_pays_threshold`
- **Founder verdict:** OK

### `q20_00126_k3` (P4_abstain_k3, source row `q20_00126`, ADDED FACT REPLACED)
- **Question:** ada ya kuwasilisha annual return ya kampuni ni shilingi ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_minimum_directors_and_members`):** Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- **Fact 2 (the original row's fact):** Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni ya mwaka unaofuata; mwaka tofauti ulioidhinishwa na Kamishna unahamisha tarehe. Si miezi 12, si 30 Septemba (hiyo ni awamu ya kodi). Mapato jumla zaidi ya TZS 100,000,000: return ipitiwe na CPA. Anayekaguliwa na CAG: miezi 9 (Sheria ya Kodi ya Mapato).
- **Fact 3 (ADDED, `brela_filing_fees`):** Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; kuwasilisha nyaraka TZS 600,000; mizania TZS 600,000. Ada nyingine za BRELA: kupokea/kusajili nyaraka TZS 22,000; kuthibitisha nyaraka kwa ukurasa TZS 3,000; kutafuta jalada TZS 5,000 na ripoti maalum ya taarifa za kampuni TZS 30,000; nakala iliyothibitishwa ya cheti cha usajili TZS 10,000. SI USD 220 na SI USD 25 — hizo ni ada za zamani.
- Replaced added fact(s): `company_annual_return_deadline`, `annual_return_form_number`
- **Founder verdict:** OK

### `q20_00448_k2` (P3_abstain_k2, source row `q20_00448`, ADDED FACT REPLACED)
- **Question:** Mtoto chini ya miaka 18 wa mfanyakazi aliyefia kazini hulipwa asilimia ngapi ya pensheni?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `wcf_rate_0_5_percent_confirmed`):** WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **Fact 2 (the original row's fact):** Mfanyakazi aliyekufa kwa jeraha la ajali kazini asipoacha mke, mume wala mtoto, mzazi, kaka, dada, babu, bibi au mjukuu aliyemtegemea kikamilifu analipwa pensheni ya kila mwezi isiyozidi asilimia 40 (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- Replaced added fact(s): `wcf_death_benefit_spouse`
- **Founder verdict:** OK

### `q20_00222_k3` (P4_abstain_k3, source row `q20_00222`, ADDED FACT REPLACED)
- **Question:** Kamishna anaweza kusamehe riba na adhabu ya kodi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `objection_extension_statutory_right`):** Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu akiridhika hutoa nyongeza (Sheria ya Usimamizi wa Kodi). Thibitisha na TRA.
- **Fact 2 (ADDED, `tra_pay_taxes_channel`):** Unalipa kodi za TRA (PAYE, SDL, VAT, kodi ya zuio, kodi ya mapato) kupitia Taxpayer Portal ya TRA (taxpayerportal.tra.go.tz): unaingia kwa TIN yako, unatengeneza control number (namba ya malipo) ya deni husika, kisha unalipa kwa mobile money, benki, kadi au kituo cha malipo kilichoidhinishwa.
- **Fact 3 (the original row's fact):** Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Benki Kuu ya Tanzania, inayokokotolewa kwa kuzidisha kila mwezi (compound). Kuongezewa muda wa kulipa hakuondoi riba: inahesabiwa kana kwamba muda haukuongezwa. Riba haisimami kwa sababu ya kesi mahakamani au mchakato wa kutatua mgogoro wa kodi.
- Replaced added fact(s): `tra_pay_instalments_extension`, `tax_aiding_penalty`
- **Founder verdict:** OK

### `q20_00558_k2` (P3_abstain_k2, source row `q20_00558`, ADDED FACT REPLACED)
- **Question:** annual return ya company ni fee gani kwa BRELA?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 2 (the original row's fact):** Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- Replaced added fact(s): `company_annual_return_deadline`
- **Founder verdict:** OK

### `q20_00007_k2` (P3_abstain_k2, source row `q20_00007`, ADDED FACT REPLACED)
- **Question:** Mwajiri asiyelipa tathmini ya WCF ndani ya siku 30 za kazi anakabiliwa na nini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** WCF inakokotolewa kwa asilimia 0.5 ya mapato ghafi ya kila mwezi ya wafanyakazi, yanayojumuisha mshahara wa msingi na posho zisizobadilika zinazolipwa kila mwezi pamoja nao. Mwajiri analipa, hamkati mfanyakazi.
- **Fact 2 (ADDED, `wcf_new_employer_registration`):** Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenzi Mkuu wa WCF kwenye Fomu WCR-1 (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185/2016, kanuni ya 9(1)). Thibitisha na WCF.
- Replaced added fact(s): `wcf_disease_reporting_deadline`
- **Founder verdict:** OK

### `q20_00873_k2` (P3_abstain_k2, source row `q20_00873`, ADDED FACT REPLACED)
- **Question:** provisional tax ni-pay kwa instalments ngapi kwa mwaka?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `presumptive_tax_bands`):** Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
- **Fact 2 (the original row's fact):** Ni nani anastahili ahirisho la VAT kwa bidhaa za mtaji? Kamishna Mkuu anaidhinisha ombi ikiwa mwombaji anafanya shughuli za kiuchumi, mauzo yake ni au yanatarajiwa kuwa angalau asilimia 90 ya mauzo yanayotozwa kodi, anatunza kumbukumbu sahihi na kuwasilisha ritani za VAT, anatii wajibu wake chini ya sheria za kodi, na hakuna sababu za kukataa ombi. Asilimia 90 ni sharti la ustahiki kuhusu mchanganyiko wa biashara ya mwombaji, si asilimia ya VAT inayoahirishwa (Sheria ya VAT).
- Replaced added fact(s): `tax_provisional_underestimate_interest`
- **Founder verdict:** OK

### `q20_00137_k2` (P3_abstain_k2, source row `q20_00137`, ADDED FACT REPLACED)
- **Question:** kodi ya awamu nalipa kupitia M-Pesa?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Kodi ya mapato kwa awamu (provisional tax, instalment) inalipwa lini? Kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato (Sheria ya Kodi ya Mapato).
- **Fact 2 (ADDED, `paye_penalty_rate`):** Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).
- Replaced added fact(s): `tra_pay_taxes_channel`
- **Founder verdict:** OK

## Batch 5 of 11

### `q20_00993_k2` (P3_abstain_k2, source row `q20_00993`, ADDED FACT REPLACED)
- **Question:** ritani ya kampuni ni ndani ya miezi sita baada ya mwaka wa mapato?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **Fact 2 (ADDED, `brela_striking_off_non_filing`):** Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina muda maalum. Kampuni isipowasilisha ritani za mwaka (annual returns) inaweza kuhesabiwa haifanyi kazi (defunct) na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa chini ya Sheria ya Makampuni (Sura 212). Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.
- Replaced added fact(s): `tra_return_due_dates`
- **Founder verdict:** OK

### `q20_00618_k2` (P3_abstain_k2, source row `q20_00618`, ADDED FACT REPLACED)
- **Question:** ulemavu wa muda WCF analipwa asilimia 70 ya mshahara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `wcf_late_contribution_interest`):** Mwajiri asiyelipa michango ya WCF ndani ya muda anatozwa riba isiyozidi asilimia 2 ya kiasi kilichocheleweshwa; kiwango hiki kimeonyeshwa pia kwenye ukurasa wa WCF.
- **Fact 2 (the original row's fact):** WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- Replaced added fact(s): `wcf_permanent_disablement_pension`
- **Founder verdict:** OK

### `q20_00157_k3` (P4_abstain_k3, source row `q20_00157`, ADDED FACT REPLACED)
- **Question:** leseni ya biashara niweke wapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `council_service_levy_is_a_cap_not_a_rate`):** Ushuru wa huduma wa halmashauri ni asilimia ngapi? Ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa, Tanzania Bara (Sheria ya Fedha za Serikali za Mitaa, ilivyorekebishwa na Sheria ya Fedha 2025). Uliza ofisi ya mapato ya halmashauri yako kwa maelezo ya aina ya biashara yako.
- **Fact 2 (ADDED, `council_service_levy_rate_current`):** Ushuru wa huduma wa halmashauri (Tanzania Bara) ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa (Sheria ya Fedha za Serikali za Mitaa, ilivyorekebishwa na Sheria ya Fedha 2025).
- **Fact 3 (the original row's fact):** Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo.
- Replaced added fact(s): `business_licence_who_needs`, `business_licence_penalty_trading_without`
- **Founder verdict:** OK

### `q20_00252_k3` (P4_abstain_k3, source row `q20_00252`, ADDED FACT REPLACED)
- **Question:** mgeni akishtakiwa chini ya GN 487A kesi inasikilizwa mahakama gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `gn487a_licensing_authority_no_issue_renew`):** Mgeni anaweza kupata au kuhuisha leseni ya shughuli zilizozuiwa na GN 487A? Hapana: mamlaka za leseni hazitoi wala kuhuisha leseni kwa mgeni kwa shughuli yoyote kati ya 15 zilizozuiwa. Mgeni mwenye leseni halali ya shughuli hizo aliyonayo wakati Agizo linaanza kutumika anaendelea nayo hadi leseni hiyo itakapoisha (Agizo la Leseni za Biashara (Marufuku ya Shughuli za Biashara kwa Wasio Raia), 2025, GN 487A).
- **Fact 2 (the original row's fact):** Huduma za kutuma na kupokea pesa kwa simu (mobile money) zimekatazwa kwa wasio raia chini ya GN 487A.
- **Fact 3 (ADDED, `gn487a_visa_revocation`):** Mgeni akipatikana na hatia chini ya GN 487A, visa na kibali chake cha ukazi vinafutwa? Ndiyo: mgeni aliyehukumiwa anawajibika kufutiwa visa na kibali cha ukazi pamoja na faini au kifungo. Hutokea baada ya kuhukumiwa tu, si kwa tuhuma tu.
- Replaced added fact(s): `gn487a_penalty_noncitizen`, `gn487a_licensing_authority_no_issue_renew`
- **Founder verdict:** OK

### `q20_00748_k2` (P3_abstain_k2, source row `q20_00748`, ADDED FACT REPLACED)
- **Question:** cheti cha VAT ya zuio kina nini ndani yake?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `VAT_withholding_base_disputed`):** VAT ya zuio inakokotolewa kwa msingi gani? Msingi ni thamani ya mauzo (ankara bila VAT). Sheria ya Fedha 2025 Kifungu 124 inagawanya kiwango cha kawaida cha asilimia 18: wakala wa kuzuia anazuia asilimia 3 (bidhaa) au asilimia 6 (huduma) ya mauzo, na muuzaji anapokea asilimia 15 au asilimia 12 mtawalia (3 + 15 = 6 + 12 = 18).
- **Fact 2 (the original row's fact):** Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali cha VAT ya zuio wakati unawasilisha ritani ya kipindi hicho. Cheti ambacho hakina taarifa zinazotakiwa hakitumiki kudai kiasi kilichozuiwa (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
- Replaced added fact(s): `vat_withholding_mixed_supply`
- **Founder verdict:** OK

### `q20_00949_k3` (P4_abstain_k3, source row `q20_00949`, ADDED FACT REPLACED)
- **Question:** Mwisho wa kuwasilisha ritani ya VAT ya mauzo ya ndani ni siku ipi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_turnover_what_counts`):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Fact 2 (the original row's fact):** Mtu anayemsaidia, kumshawishi au kumshauri mtu mwingine kutenda kosa la kodi, akihukumiwa, anaweza kulipa adhabu ya asilimia 100 ya kodi iliyopungua.
- **Fact 3 (ADDED, `VAT_zero_rated_vs_exempt_input_VAT`):** Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- Replaced added fact(s): `vat_return_due_and_payment`, `tra_return_due_dates`
- **Founder verdict:** OK

### `q20_00538_k2` (P3_abstain_k2, source row `q20_00538`, ADDED FACT REPLACED)
- **Question:** naweza kulipa kodi kwa awamu nikiomba Kamishna?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `tra_tin_online_individual`):** Ili kupata TIN kwa biashara ya mtu binafsi, jaza fomu ya maombi ya TIN kwenye Taxpayer Portal (IDRAS) ya TRA, ukiambatisha barua kutoka mamlaka ya serikali za mitaa na mkataba wa pango la eneo la biashara au hati miliki ya eneo hilo. Omba ndani ya siku 15 tangu uanze biashara.
- **Fact 2 (the original row's fact):** Naweza kuomba kuongezewa muda wa pingamizi la kodi la siku 30? NDIYO, ni haki ya kisheria, si jambo la nadra: mwenye sababu za msingi anaomba, na Kamishna Mkuu akiridhika hutoa nyongeza (Sheria ya Usimamizi wa Kodi). Thibitisha na TRA.
- Replaced added fact(s): `vat_amend_return`
- **Founder verdict:** OK

### `q20_00037_k2` (P3_abstain_k2, source row `q20_00037`, ADDED FACT REPLACED)
- **Question:** asiye mkazi PAYE ni 15% ya mwisho?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `wcf_death_benefit_spouse`):** Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Fact 2 (the original row's fact):** Mwajiri akikupa gari la kutumia, thamani ya faida hiyo kwa mwaka mmoja (kwa mwaka) kwa PAYE ni: gari la chini ya miaka 5: hadi cc 1,000 shilingi 250,000, zaidi ya cc 1,000 hadi 2,000 shilingi 500,000, zaidi ya cc 2,000 hadi 3,000 shilingi 1,000,000, zaidi ya cc 3,000 shilingi 1,500,000; gari la zaidi ya miaka 5: nusu ya kiasi hicho kwa kila kundi la cc (125,000; 250,000; 500,000; 750,000).
- Replaced added fact(s): `severance_pay_income_tax`
- **Founder verdict:** OK

### `q20_00141_k2` (P3_abstain_k2, source row `q20_00141`, ADDED FACT REPLACED)
- **Question:** ada ya kutunza jina la kampuni ni 50k?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Fact 2 (ADDED, `trademark_fees`):** Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- Replaced added fact(s): `company_registration_ladder`
- **Founder verdict:** OK

### `q20_00989_k3` (P4_abstain_k3, source row `q20_00989`, ADDED FACT REPLACED)
- **Question:** kampuni yangu ya mauzo ya 500m, kodi ya kampuni ni asilimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `paye_housing_benefit_value`):** Mwajiri akikupa nyumba ya kukaa, faida inayotozwa ni kiasi kidogo kati ya kodi ya soko ya sehemu unayokaa na kiasi kikubwa kati ya asilimia 15 ya mapato yako yote ya mwaka (bila kuhesabu nyumba hiyo) na gharama ambayo mwajiri anadai kama makato kwa nyumba hiyo, ukitoa kodi unayolipa mwenyewe.
- **Fact 2 (ADDED, `presumptive_tax_bands`):** Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
- **Fact 3 (the original row's fact):** Kiwango cha chini cha VAT kwa kila kipande cha bidhaa za mtaji ili kustahili ahirisho ni kiasi gani? Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji zilizotengenezwa nchini (GN 448Y ya 2023, kanuni ya 5).
- Replaced added fact(s): `dividend_withholding_rate`, `paye_housing_benefit_value`
- **Founder verdict:** OK

## Batch 6 of 11

### `q20_00313_k2` (P3_abstain_k2, source row `q20_00313`, ADDED FACT REPLACED)
- **Question:** mfanyakazi amefia kazini hakuacha mke wala mtoto, mzazi wake analipwa?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mtegemezi wa mfanyakazi aliyekufa kazini ni mtu aliyemtegemea kikamilifu au kwa sehemu wakati wa kifo chake: mke au mume aliyeoana naye kisheria, au mtu aliyeishi naye kama mume na mke ikiwa hakuna mke au mume wa ndoa; mtoto chini ya miaka 18; na mtoto wa zaidi ya miaka 18, mzazi, kaka, dada, babu, bibi au mjukuu. Anayeishi bila ndoa anahitaji uthibitisho wa serikali kwamba waliishi pamoja angalau miaka miwili.
- **Fact 2 (ADDED, `wcf_rate_0_5_percent_confirmed`):** WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- Replaced added fact(s): `wcf_death_benefit_spouse`
- **Founder verdict:** AMBIGUOUS

### `q20_00196_k2` (P3_abstain_k2, source row `q20_00196`, ADDED FACT REPLACED)
- **Question:** Pensheni ya ulemavu wa kudumu wa asilimia 100 ni kiasi gani cha mshahara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `wcf_rate_0_5_percent_confirmed`):** WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **Fact 2 (the original row's fact):** Kanuni za Fidia kwa Wafanyakazi ni zipi? Ni Kanuni za Fidia kwa Wafanyakazi za mwaka 2016 (Workers Compensation Regulations, 2016), Tangazo la Serikali Na. 185 la 2016, lililochapishwa 27 Mei 2016.
- Replaced added fact(s): `wcf_death_benefit_spouse`
- **Founder verdict:** OK

### `q20_00803_k3` (P4_abstain_k3, source row `q20_00803`, ADDED FACT REPLACED)
- **Question:** Wastani wa mapato wa miaka mingapi unatumika kukokotoa pensheni ya NSSF?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `nssf_unemployment_benefit`):** Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
- **Fact 2 (the original row's fact):** Michango ya NSSF inakoma ukifika miaka 60? Sheria haisemi hivyo wala kinyume; 60 ni umri wa pensheni (michango 180). Mwajiri hajaondolewa wajibu kwa anayestahili manufaa. Thibitisha na NSSF.
- **Fact 3 (ADDED, `nssf_total_rate`):** NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- Replaced added fact(s): `nssf_invalidity_pension`, `nssf_unemployment_benefit`
- **Founder verdict:** OK

### `q20_00191_k2` (P3_abstain_k2, source row `q20_00191`, ADDED FACT REPLACED)
- **Question:** nimefukuzwa kazi, nani anatakiwa kuthibitisha kuwa kufukuzwa kulikuwa halali?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `retrenchment_severance_still_due`):** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Fact 2 (the original row's fact):** Ulinzi wa Sheria ya Ajira na Mahusiano Kazini dhidi ya kuachishwa kazi isivyo halali hautumiki kwa mfanyakazi aliyefanya kazi chini ya miezi sita kwa mwajiri yuleyule, hata kama ni kwa mikataba zaidi ya mmoja.
- Replaced added fact(s): `unfair_termination_reasons_not_fair`
- **Founder verdict:** OK

### `q20_00911_k2` (P3_abstain_k2, source row `q20_00911`, ADDED FACT REPLACED)
- **Question:** Mahakama ya Kazi inaweza kuamuru mwajiri anirudishe kazini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Marekebisho ya Kanuni za Fidia kwa Wafanyakazi ni yapi? Ni Kanuni za Fidia kwa Wafanyakazi (Marekebisho) za mwaka 2021 (Workers Compensation (Amendment) Regulations, 2021), Tangazo la Serikali Na. 668, lililochapishwa 10 Septemba 2021.
- **Fact 2 (ADDED, `retrenchment_no_agreement_route`):** Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kwenye uamuzi wa msuluhishi (arbitration) unaomalizika ndani ya siku 30, na katika kipindi hicho kupunguza wafanyakazi hakuanzi kutekelezwa. Wafanyakazi wasioridhika wakienda Mahakama ya Kazi kuomba mapitio, mwajiri anaweza kuendelea kuwapunguza.
- Replaced added fact(s): `unfair_termination_refuses_reinstate`
- **Founder verdict:** OK

### `q20_00031_k2` (P3_abstain_k2, source row `q20_00031`, ADDED FACT REPLACED)
- **Question:** Ni lini mfanyabiashara hurejeshewa fedha za VAT badala ya kubebeshwa mbele?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **Fact 2 (ADDED, `vat_return_due_and_payment`):** Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake. VAT inayodaiwa inalipwa wakati ritani inapotakiwa kuwasilishwa.
- Replaced added fact(s): `vat_refund_deadline`
- **Founder verdict:** OK

### `q20_00212_k2` (P3_abstain_k2, source row `q20_00212`, ADDED FACT REPLACED)
- **Question:** Msuluhishi wa CMA anapaswa kumaliza usuluhishi ndani ya muda gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `retrenchment_no_agreement_route`):** Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kwenye uamuzi wa msuluhishi (arbitration) unaomalizika ndani ya siku 30, na katika kipindi hicho kupunguza wafanyakazi hakuanzi kutekelezwa. Wafanyakazi wasioridhika wakienda Mahakama ya Kazi kuomba mapitio, mwajiri anaweza kuendelea kuwapunguza.
- **Fact 2 (the original row's fact):** Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhishi, na kupanga tarehe, saa na mahali pa kikao cha usuluhishi, kisha kuwajulisha pande zote.
- Replaced added fact(s): `cma_arbitration_award_and_effect`
- **Founder verdict:** OK

### `q20_00348_k3` (P4_abstain_k3, source row `q20_00348`, ADDED FACT REPLACED)
- **Question:** nikagua mahali pa kazi OSHA au nilipe WCF kwa ugonjwa wa kazini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `wcf_accident_reporting_deadline`):** Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
- **Fact 2 (the original row's fact):** Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Fact 3 (ADDED, `osha_licence_renewal_frequency`):** Leseni ya OSHA inahuishwa baada ya muda gani? Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka (Sheria ya Afya na Usalama Mahali pa Kazi). Kuendesha mahali pa kazi bila cheti cha usajili au leseni ya utii ni kosa.
- Replaced added fact(s): `wcf_disease_reporting_deadline`, `wcf_accident_reporting_deadline`
- **Founder verdict:** OK

### `q20_00763_k2` (P3_abstain_k2, source row `q20_00763`, ADDED FACT REPLACED)
- **Question:** Adhabu ya kuchelewa kulipa PAYE kwa mtu binafsi ni kiasi gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Je, kuna punguzo la kibinafsi (personal relief) la PAYE? Hakuna punguzo tofauti la kibinafsi la PAYE Tanzania. Kiwango cha sifuri cha TZS 270,000 za kwanza kwa mwezi ndicho kiasi kisichotozwa kodi.
- **Fact 2 (ADDED, `tax_late_payment_offence`):** Kuchelewa kulipa kodi ifikapo tarehe ya mwisho pia ni kosa la jinai. Kodi ikizidi sarafu 50 (shilingi 1,000,000), adhabu ni faini ya sarafu 25 hadi 100 (shilingi 500,000 hadi 2,000,000) au kifungo cha miezi mitatu hadi mwaka mmoja, au vyote viwili. Kwa kodi ndogo, faini ni sarafu 10 hadi 25 (shilingi 200,000 hadi 500,000) au kifungo cha mwezi mmoja hadi miezi mitatu, au vyote viwili.
- Replaced added fact(s): `late_return_penalty`
- **Founder verdict:** AMBIGUOUS

### `q20_00973_k2` (P3_abstain_k2, source row `q20_00973`, ADDED FACT REPLACED)
- **Question:** aina za biashara BRELA
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 2 (the original row's fact):** OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- Replaced added fact(s): `trademark_fees`
- **Founder verdict:** OK

## Batch 7 of 11

### `q20_00999_k2` (P3_abstain_k2, source row `q20_00999`, ADDED FACT REPLACED)
- **Question:** tarehe 20 ikiwa Jumapili nawasilisha VAT lini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_credit_sale_timing`):** Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **Fact 2 (the original row's fact):** Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- Replaced added fact(s): `vat_return_submission_deadline`
- **Founder verdict:** OK

### `q20_00473_k3` (P4_abstain_k3, source row `q20_00473`, ADDED FACT REPLACED)
- **Question:** annual return ni 22,000 kila mwaka?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** BRELA: ukichelewa kuwasilisha ritani (annual return) ya kampuni, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa.
- **Fact 2 (ADDED, `vat_registration_threshold_annual`):** Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).
- **Fact 3 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- Replaced added fact(s): `annual_return_form_number`, `vat_registration_threshold_annual`
- **Founder verdict:** OK

### `q20_00733_k2` (P3_abstain_k2, source row `q20_00733`, ADDED FACT REPLACED)
- **Question:** mwajiri asipothibitisha sababu ya kunifukuza, kufukuzwa kunahesabiwaje?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Si sababu ya haki kumwachisha mfanyakazi kwa sababu ya ujauzito, ulemavu, ubaguzi, kuwa au kuwahi kuwa mwanachama wa chama cha wafanyakazi, kushiriki shughuli halali za chama (ikiwemo mgomo halali), kutumia haki aliyopewa na makubaliano, Sheria hii au sheria nyingine, kukataa kufanya jambo ambalo mwajiri haruhusiwi kisheria kulitaka, au kutoa taarifa ambayo ana haki au wajibu wa kuitoa.
- **Fact 2 (ADDED, `retrenchment_severance_still_due`):** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- Replaced added fact(s): `unfair_termination_six_month_rule`
- **Founder verdict:** OK

### `q20_00879_k2` (P3_abstain_k2, source row `q20_00879`, ADDED FACT REPLACED)
- **Question:** mtoto wangu amezaliwa kabla ya wakati, nina likizo hadi lini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mwajiri mpya ajisajili WCF ndani ya siku ngapi? Ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa kuwasilisha taarifa zake kwa Mkurugenzi Mkuu wa WCF kwenye Fomu WCR-1 (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185/2016, kanuni ya 9(1)). Thibitisha na WCF.
- **Fact 2 (ADDED, `elra_other_paid_leave`):** Likizo yenye malipo ya siku 4 kwa jumla katika mzunguko wa miezi 36, kwa ugonjwa au kifo cha mtoto wa mfanyakazi, au kifo cha mwenzi wake, mzazi, babu au bibi, mjukuu, kaka au dada; mwajiri anaweza kuomba uthibitisho wa tukio (ELRA).
- Replaced added fact(s): `paternity_leave_days`
- **Founder verdict:** OK

### `q20_00893_k2` (P3_abstain_k2, source row `q20_00893`, ADDED FACT REPLACED)
- **Question:** Likizo ya ugonjwa ni angalau siku ngapi katika mzunguko wa miezi 36?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** SDL inamaanisha nini? SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi.
- **Fact 2 (ADDED, `retrenchment_severance_still_due`):** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- Replaced added fact(s): `elra_other_paid_leave`
- **Founder verdict:** OK

### `q20_01062_k2` (P3_abstain_k2, source row `q20_01062`, ADDED FACT REPLACED)
- **Question:** VAT ya zuio kwa bidhaa Zanzibar ni asilimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** VAT ya zuio inazuiwa tu na wakala wa kuzuia: Wizara ya fedha, taasisi ya Serikali inayobakiza mapato yake, au mtu aliyesajiliwa aliyeteuliwa na Kamishna Mkuu kwa notisi. Kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 15 iliyobaki ya VAT ya asilimia 18.
- **Fact 2 (ADDED, `vat_standard_rate`):** Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- Replaced added fact(s): `vat_withholding_mixed_supply`
- **Founder verdict:** OK

### `q20_00047_k2` (P3_abstain_k2, source row `q20_00047`, ADDED FACT REPLACED)
- **Question:** mwanafunzi wa mafunzo kazini mgeni ana kibali gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Aina za vibali vya ukazi ni tatu: Class A (mwekezaji), Class B (mgeni aliyeajiriwa) na Class C (watafiti, wajitolea na makundi mengine yanayofanana).
- **Fact 2 (ADDED, `wcf_who_is_a_dependant`):** Mtegemezi wa mfanyakazi aliyekufa kazini ni mtu aliyemtegemea kikamilifu au kwa sehemu wakati wa kifo chake: mke au mume aliyeoana naye kisheria, au mtu aliyeishi naye kama mume na mke ikiwa hakuna mke au mume wa ndoa; mtoto chini ya miaka 18; na mtoto wa zaidi ya miaka 18, mzazi, kaka, dada, babu, bibi au mjukuu. Anayeishi bila ndoa anahitaji uthibitisho wa serikali kwamba waliishi pamoja angalau miaka miwili.
- Replaced added fact(s): `permit_class_b_employed`
- **Founder verdict:** OK

### `q20_00568_k3` (P4_abstain_k3, source row `q20_00568`, ADDED FACT REPLACED)
- **Question:** katibu wa kwanza wa kampuni anatajwa kwenye usajili?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 2 (the original row's fact):** Naweza kufuta, kufunga au kuondoa kampuni yangu iliyosajiliwa kwenye daftari la BRELA? Ndiyo — HAKUNA sharti la "kumaliza muda" kwanza, kwa sababu kampuni haina muda maalum. Kampuni isipowasilisha ritani za mwaka (annual returns) inaweza kuhesabiwa haifanyi kazi (defunct) na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa chini ya Sheria ya Makampuni (Sura 212). Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.
- **Fact 3 (ADDED, `company_minimum_directors_and_members`):** Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- Replaced added fact(s): `wcf_register_where`, `company_registration_who_needs_what`
- **Founder verdict:** OK

### `q20_00528_k2` (P3_abstain_k2, source row `q20_00528`, ADDED FACT REPLACED)
- **Question:** ada ya leseni nalipa kwa halmashauri?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `council_service_levy_is_a_cap_not_a_rate`):** Ushuru wa huduma wa halmashauri ni asilimia ngapi? Ni asilimia 0.25 ya mauzo (turnover), bila VAT na ushuru wa bidhaa, Tanzania Bara (Sheria ya Fedha za Serikali za Mitaa, ilivyorekebishwa na Sheria ya Fedha 2025). Uliza ofisi ya mapato ya halmashauri yako kwa maelezo ya aina ya biashara yako.
- **Fact 2 (the original row's fact):** Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- Replaced added fact(s): `business_licence_fee_paid_where`
- **Founder verdict:** AMBIGUOUS

### `q20_00251_k3` (P4_abstain_k3, source row `q20_00251`, ADDED FACT REPLACED)
- **Question:** mgeni anaweza kufanya biashara ya pesa za simu?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `gn487a_penalty_noncitizen`):** Faini ya chini kabisa kwa mgeni (asiye raia) anayevunja GN 487A ni kiasi gani? Ni si chini ya TZS 10,000,000 (milioni kumi) AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa. TZS 5,000,000 ni faini ya raia anayemsaidia mgeni.
- **Fact 2 (the original row's fact):** Je, kuna kibali cha ukazi Class D? Hakuna: Tanzania ina Class A (wawekezaji), Class B (wageni walioajiriwa) na Class C (watafiti na wajitolea) tu.
- **Fact 3 (ADDED, `penalty_fine_tanzanian_citizen`):** Faini kwa raia wa Tanzania anayemsaidia mgeni kuvunja GN 487A ni kiasi gani? Ni TZS 5,000,000. Hii ni faini ya msaidizi (raia). Faini kwa mgeni mwenyewe ni si chini ya TZS 10,000,000.
- Replaced added fact(s): `gn487a_nature`, `gn487a_prohibited_activity_3`
- **Founder verdict:** OK

## Batch 8 of 11

### `q20_01001_k2` (P3_abstain_k2, source row `q20_01001`, ADDED FACT REPLACED)
- **Question:** Kazi ya saa za ziada ni kwa makubaliano tu?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `fixed_term_contract_breach_compensation`):** Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.
- **Fact 2 (the original row's fact):** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.
- Replaced added fact(s): `wcf_earnings_basis`
- **Founder verdict:** OK

### `q20_00318_k2` (P3_abstain_k2, source row `q20_00318`, ADDED FACT REPLACED)
- **Question:** Kibali cha Class C kinawahusu makundi gani ya wageni?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Kibali cha ukazi Class B ni cha nani? Ni cha wageni walioajiriwa wanaofanya kazi kwa kampuni; si cha wawekezaji.
- **Fact 2 (ADDED, `gn487a_msaidizi_definition`):** Msaidizi (facilitator) chini ya GN 487A ni nani? Ni raia wa Tanzania anayemsaidia au kumwezesha mgeni kufanya shughuli yoyote kati ya 15 zilizozuiwa; hii inajumuisha kukopesha jina, leseni ya biashara au utambulisho wake ili mgeni aendeshe biashara iliyozuiwa, na inaweza kujumuisha mengine. Adhabu ya msaidizi: faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3. Msaidizi na mgeni wote wawili wanaadhibiwa. Faini kwa mgeni mwenyewe ni tofauti: si chini ya TZS 10,000,000.
- Replaced added fact(s): `permit_class_d_does_not_exist`
- **Founder verdict:** OK

### `q20_00813_k2` (P3_abstain_k2, source row `q20_00813`, ADDED FACT REPLACED)
- **Question:** Je, VAT ya zuio hupitia ritani ya VAT ya muuzaji?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Julai 2026, thamani inayozuiwa inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma (Sheria ya Fedha 2026). Kiwango cha bidhaa ni 3% na cha huduma ni 6%.
- **Fact 2 (ADDED, `vat_turnover_what_counts`):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- Replaced added fact(s): `vat_withholding_only_when_buyer_is_agent`
- **Founder verdict:** OK

### `q20_00263_k2` (P3_abstain_k2, source row `q20_00263`, ADDED FACT REPLACED)
- **Question:** Gharama zipi zinakatwa kwenye mapato ya biashara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `presumptive_tax_bands`):** Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
- **Fact 2 (the original row's fact):** Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- Replaced added fact(s): `deduction_interest_when_allowed`
- **Founder verdict:** OK

### `q20_00177_k2` (P3_abstain_k2, source row `q20_00177`, ADDED FACT REPLACED)
- **Question:** PAYE ya mshahara wa laki nane kwa mwezi ni ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.
- **Fact 2 (ADDED, `elra_paid_leave_six_months`):** Likizo yenye malipo naipata baada ya muda gani kazini? Kwa huduma ya chini ya miezi 6 kwa mwajiri hakuna haki ya likizo yenye malipo, isipokuwa mfanyakazi wa msimu ana haki; aliyefanya kazi kwa mwajiri yuleyule zaidi ya mara moja kwa mwaka na jumla ya muda ikazidi miezi 6 pia ana haki (ELRA).
- Replaced added fact(s): `paye_bands_monthly_2025_26`
- **Founder verdict:** OK

### `q20_00127_k2` (P3_abstain_k2, source row `q20_00127`, ADDED FACT REPLACED)
- **Question:** annual return ya BRELA naiwasilisha lini kila mwaka?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Fact 2 (ADDED, `annual_return_form_number`):** Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni).
- Replaced added fact(s): `annual_return_filing_fee`
- **Founder verdict:** BAD

### `q20_01019_k2` (P3_abstain_k2, source row `q20_01019`, ADDED FACT REPLACED)
- **Question:** nikichelewa kulipa VAT nitatozwa riba na adhabu gani kila mwezi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `tax_no_records_penalty`):** Ukishindwa kutunza kumbukumbu na nyaraka zinazotakiwa na sheria ya kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: sarafu 1 (shilingi 20,000) kwa mtu binafsi na sarafu 10 (shilingi 200,000) kwa kampuni.
- **Fact 2 (the original row's fact):** Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani? Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mauzo yakizidi kiasi hicho, hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi.
- Replaced added fact(s): `tax_late_filing_penalty`
- **Founder verdict:** OK

### `q20_00067_k2` (P3_abstain_k2, source row `q20_00067`, ADDED FACT REPLACED)
- **Question:** 0.25% ya mauzo ni ushuru wa nini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `presumptive_tax_bands`):** Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
- **Fact 2 (the original row's fact):** Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- Replaced added fact(s): `council_service_levy_rate_current`
- **Founder verdict:** OK

### `q20_00323_k2` (P3_abstain_k2, source row `q20_00323`, ADDED FACT REPLACED)
- **Question:** nafungua akaunti ya BRELA mtandaoni kwa namba gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- **Fact 2 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- Replaced added fact(s): `company_registration_online_steps`
- **Founder verdict:** OK

### `q20_01023_k2` (P3_abstain_k2, source row `q20_01023`, ADDED FACT REPLACED)
- **Question:** Faini ya kuchelewa kuwasilisha ritani ya kampuni ya ndani ni kiasi gani kwa mwezi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 2 (the original row's fact):** OSHA hufanya ukaguzi wa lazima kila mwaka (mara moja kwa mwaka) katika maeneo yote ya kazi Tanzania.
- Replaced added fact(s): `brela_foreign_late_filing_penalty`
- **Founder verdict:** OK

## Batch 9 of 11

### `q20_00353_k2` (P3_abstain_k2, source row `q20_00353`, ADDED FACT REPLACED)
- **Question:** Alama ya biashara inasajiliwa BRELA ikiwa na sifa gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `trademark_foreigners_and_companies`):** Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomiliki alama hutumia kitambulisho cha NIDA cha mmoja wa wafanyakazi wake kufungua akaunti.
- **Fact 2 (the original row's fact):** Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- Replaced added fact(s): `trademark_registration_steps`
- **Founder verdict:** OK

### `q20_00117_k3` (P4_abstain_k3, source row `q20_00117`, ADDED FACT REPLACED)
- **Question:** magulio yanayosimamiwa na vijiji yanatozwa ushuru wa soko?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ushuru wa soko au genge ni kiasi gani? Hakuna kiwango kimoja cha kitaifa. Kiasi hupangwa chini ya Sheria ya Masoko na sheria ndogo za kila halmashauri (zaidi ya halmashauri 180, kila moja na yake), na hubadilika mara kwa mara. Uliza meneja wa soko au ofisi ya mapato ya halmashauri yako.
- **Fact 2 (ADDED, `exempt_primary_cooperative`):** Mapato ya chama cha msingi cha ushirika kilichosajiliwa chini ya Sheria ya Vyama vya Ushirika hayatozwi kodi ya mapato ikiwa kinafanya kazi tu katika kilimo (pamoja na uuzaji na usambazaji), ujenzi wa nyumba za wanachama, biashara ya usambazaji kwa manufaa ya wanachama, au akiba na mikopo, na mauzo ya mwaka hayazidi shilingi milioni 100.
- **Fact 3 (ADDED, `depreciation_buildings_intangibles`):** Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zisizoonekana (kundi la 7) kwa 1 gawanya maisha yake ya matumizi. Makundi haya hutumia njia ya mstari ulionyooka.
- Replaced added fact(s): `market_dues_no_national_amount`, `exempt_primary_cooperative`
- **Founder verdict:** OK

### `q20_00086_k2` (P3_abstain_k2, source row `q20_00086`, random of the unreplaced)
- **Question:** Mlalamikaji asipohudhuria kikao cha CMA, kinatokea nini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `cma_ex_parte_and_revision_time_limits`):** Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa amri hiyo au kurejesha shauri. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita tangu alipopewa tuzo.
- **Fact 2 (the original row's fact):** Katika usuluhishi na uamuzi wa CMA, unaweza kuwakilishwa na mwanachama au kiongozi wa chama chako cha wafanyakazi au cha waajiri, wakili, au (kwa mfanyakazi) mwakilishi binafsi unayemchagua mwenyewe. Ukishindwa kuhudhuria kwa sababu isiyozuilika, unaweza kumteua mtu mwingine kwa maandishi kuhudhuria kwa niaba yako.
- **Founder verdict:** BAD

### `q20_00247_k2` (P3_abstain_k2, source row `q20_00247`, random of the unreplaced)
- **Question:** nimechelewa kulipa PAYE, faini ni 100k au 300k?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_registration_threshold_six_months`):** Kizingiti cha kusajili VAT: mauzo ya TZS 100,000,000 kwa miezi 6 (GN 448Y ya 2023; Sheria ya VAT).
- **Fact 2 (the original row's fact):** Kwenye mapato ya ajira hayahesabiwi: chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi; huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi; posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira; faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo; na nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini.
- **Founder verdict:** OK

### `q20_00261_k3` (P4_abstain_k3, source row `q20_00261`, random of the unreplaced)
- **Question:** mashine ya EFD inagharimu shilingi ngapi kununua?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `depreciation_efd_and_exploration_100_percent`):** Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100. Kundi hilo hilo la 8 linajumuisha pia mitambo ya kilimo kama mashine za upepo na jenereta, na vifaa vya kutafuta madini au mafuta.
- **Fact 2 (ADDED, `efd_receipt_per_transaction_no_minimum`):** Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- **Fact 3 (the original row's fact):** Ili kujua kama msambazaji wa EFD ameidhinishwa, angalia orodha ya wasambazaji walioidhinishwa kwenye tovuti ya TRA. Nunua mashine kutoka kwa wauzaji walioidhinishwa tu; ukinunua kwa asiyeidhinishwa, TRA inaweza kutoiwasha mashine.
- **Founder verdict:** OK

### `q20_00328_k3` (P4_abstain_k3, source row `q20_00328`, random of the unreplaced)
- **Question:** Je, mwajiri wa mfanyakazi mmoja tu anatakiwa kusajiliwa WCF?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye. Mwajiri mpya anatakiwa kujisajili ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza (ukurasa wa WCF); na mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa zake kwa Fomu WCR-2 ndani ya siku saba za kazi (Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Fact 2 (ADDED, `small_headcount_still_register`):** Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Fact 3 (ADDED, `wcf_particulars_after_february`):** Mwajiri anayeanza biashara baada ya mwezi wa Februari anawasilisha taarifa za biashara yake kwa Mkurugenzi Mkuu wa WCF kwa Fomu WCR-2 ndani ya siku saba za kazi.
- **Founder verdict:** BAD

### `q20_00373_k2` (P3_abstain_k2, source row `q20_00373`, random of the unreplaced)
- **Question:** nikilipia BRELA kwa kadi inawezekana?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- **Fact 2 (ADDED, `brela_filing_fees`):** Kampuni ya kigeni (Sehemu ya XII) ikichelewa kuwasilisha nyaraka BRELA: faini ya kuchelewa TZS 70,000 kwa mwezi; kuwasilisha nyaraka TZS 600,000; mizania TZS 600,000. Ada nyingine za BRELA: kupokea/kusajili nyaraka TZS 22,000; kuthibitisha nyaraka kwa ukurasa TZS 3,000; kutafuta jalada TZS 5,000 na ripoti maalum ya taarifa za kampuni TZS 30,000; nakala iliyothibitishwa ya cheti cha usajili TZS 10,000. SI USD 220 na SI USD 25 — hizo ni ada za zamani.
- **Founder verdict:** OK

### `q20_00378_k2` (P3_abstain_k2, source row `q20_00378`, random of the unreplaced)
- **Question:** Mwajiri anapaswa kuijulisha NSSF kuhusu kustaafu kwa mfanyakazi miezi mingapi kabla?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `nssf_deduct_employee_share_timing`):** Nimesahau kukata NSSF ya mfanyakazi mwezi huu, naweza kuikata baadaye? Ndiyo, ndani ya mipaka: mwajiri anakata sehemu ya mfanyakazi ya NSSF kutoka mshahara wa mwezi wa michango husika, au kutoka mshahara wa kipindi chochote ndani ya miezi 6 baada ya mwezi huo kuisha, si vinginevyo. Akikata baada ya mwezi huo, akate kwa awamu zisizopungua nne takriban sawa, isipokuwa mfanyakazi akubali awamu chache au mkupuo mmoja. Sehemu aliyokata anaishikilia kwa amana kwa ajili ya Mfuko (Sheria ya NSSF).
- **Fact 2 (the original row's fact):** Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
- **Founder verdict:** OK

### `q20_00523_k3` (P4_abstain_k3, source row `q20_00523`, random of the unreplaced)
- **Question:** tuzo ya arbitration CMA inatolewa ndani ya siku ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Kesi ikisikilizwa upande mmoja au kufutwa kwenye usuluhishi wa kisheria kwa kutohudhuria, aliyeathirika anaweza kuomba ndani ya siku 14 tangu uamuzi kuiondoa amri hiyo au kurejesha shauri. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita tangu alipopewa tuzo.
- **Fact 2 (ADDED, `cma_mediation_time_limit`):** Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- **Fact 3 (ADDED, `cma_what_it_is_and_does`):** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.
- **Founder verdict:** OK

### `q20_00638_k2` (P3_abstain_k2, source row `q20_00638`, random of the unreplaced)
- **Question:** Je, ni masharti gani anayotakiwa kutimiza mwombaji wa ahirisho la VAT kwa bidhaa za mtaji?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Fact 2 (ADDED, `vat_insurance_exempt_kinds`):** Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- **Founder verdict:** OK

## Batch 10 of 11

### `q20_00648_k2` (P3_abstain_k2, source row `q20_00648`, random of the unreplaced)
- **Question:** mkataba wa mwaka mmoja umekatishwa baada ya miezi mitatu, napata fidia gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.
- **Fact 2 (ADDED, `wcf_employer_pays_first_month`):** Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
- **Founder verdict:** OK

### `q20_00688_k3` (P4_abstain_k3, source row `q20_00688`, random of the unreplaced)
- **Question:** nimebakiza miezi 6 kustaafu, mwajiri amjulishe NSSF kwa maandishi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `nssf_unemployment_benefit`):** Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
- **Fact 2 (ADDED, `nssf_deduct_employee_share_timing`):** Nimesahau kukata NSSF ya mfanyakazi mwezi huu, naweza kuikata baadaye? Ndiyo, ndani ya mipaka: mwajiri anakata sehemu ya mfanyakazi ya NSSF kutoka mshahara wa mwezi wa michango husika, au kutoka mshahara wa kipindi chochote ndani ya miezi 6 baada ya mwezi huo kuisha, si vinginevyo. Akikata baada ya mwezi huo, akate kwa awamu zisizopungua nne takriban sawa, isipokuwa mfanyakazi akubali awamu chache au mkupuo mmoja. Sehemu aliyokata anaishikilia kwa amana kwa ajili ya Mfuko (Sheria ya NSSF).
- **Fact 3 (the original row's fact):** NSSF inatakiwa kulipa pensheni ya kustaafu ndani ya muda gani? Ndani ya siku 60 baada ya tarehe ya kustaafu (Sheria ya NSSF).
- **Founder verdict:** OK

### `q20_00708_k2` (P3_abstain_k2, source row `q20_00708`, random of the unreplaced)
- **Question:** OSHA compliance licence ni-renew kila baada ya muda gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. (Sheria ya Afya na Usalama Mahali pa Kazi Na.5 ya 2003.)
- **Fact 2 (ADDED, `osha_vs_wcf_roles`):** OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Founder verdict:** BAD

### `q20_00728_k2` (P3_abstain_k2, source row `q20_00728`, random of the unreplaced)
- **Question:** nimemuajiri kijana wa kazi, nimsajili NSSF lini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `employer_notification_deadline_before_retirement`):** Mwajiri anatakiwa kuijulisha NSSF kuhusu kustaafu kwa mfanyakazi lini? Ndani ya miezi 6 kabla ya tarehe ya kustaafu, kwa maandishi (Sheria ya NSSF).
- **Fact 2 (the original row's fact):** Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
- **Founder verdict:** AMBIGUOUS

### `q20_00753_k2` (P3_abstain_k2, source row `q20_00753`, random of the unreplaced)
- **Question:** VAT ya ziada inabebwa mbele hadi vipindi vingapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `tra_return_due_dates`):** Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani ya kodi ya mapato ya kampuni inawasilishwa ndani ya miezi sita baada ya mwisho wa kipindi cha hesabu; ya mtu binafsi ifikapo tarehe 30 Juni ya mwaka unaofuata mwaka wa mapato.
- **Fact 2 (the original row's fact):** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **Founder verdict:** OK

### `q20_00798_k2` (P3_abstain_k2, source row `q20_00798`, random of the unreplaced)
- **Question:** Mwajiri anaweza kumlazimisha mfanyakazi afanye kazi zaidi ya saa 12 kwa siku?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `severance_pay`):** Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- **Fact 2 (the original row's fact):** Kazi ya usiku na malipo yake: usiku ni baada ya saa 20:00 hadi kabla ya saa 06:00. Mwajiri analipa angalau asilimia 5 ya mshahara wa msingi kwa kila saa ya usiku; kwa saa za ziada za usiku asilimia 5 inahesabiwa kwenye kiwango cha overtime. Hawaruhusiwi kufanya kazi usiku: wajawazito (miezi 2 kabla ya kujifungua), mama (miezi 2 baada ya kujifungua), walio chini ya miaka 18, na aliyethibitishwa na daktari kuwa hawezi (ELRA).
- **Founder verdict:** OK

### `q20_00808_k2` (P3_abstain_k2, source row `q20_00808`, random of the unreplaced)
- **Question:** Mabadiliko gani ya mlipakodi wa VAT lazima yatolewe taarifa ndani ya siku 14?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `vat_cancel_registration`):** Nimeacha biashara au mauzo yamepungua, nafutaje usajili wa VAT? Ukiacha kabisa kufanya mauzo ya kodi, omba kufutiwa usajili ndani ya siku 14 tangu uache. Ukishindwa kudumisha kizingiti cha usajili unaweza pia kuomba kufutiwa. Ukisajiliwa kwa miezi 12 au zaidi, Kamishna Mkuu akiridhika kwamba hutakiwi kusajiliwa, atakufutia kwa taarifa ya maandishi; ukisajiliwa kwa chini ya miezi 12, anaweza kukufutia akiona inafaa (Sheria ya VAT; Kanuni za VAT 2015).
- **Fact 2 (the original row's fact):** Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **Founder verdict:** OK

### `q20_00818_k3` (P4_abstain_k3, source row `q20_00818`, random of the unreplaced)
- **Question:** Huduma zilizonunuliwa kutoka nje ya nchi zinahesabiwa katika mauzo ya kizingiti cha VAT?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouzwa kwa mtalii au mgeni na muuzaji wa duty-free mwenye leseni, akiwa na ushahidi wa nyaraka kwamba zitaondolewa nchini (Sheria ya VAT).
- **Fact 2 (ADDED, `medical_services_vat_exempt`):** Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **Fact 3 (ADDED, `vat_exempt_education_materials`):** Vitabu na vifaa vya elimu vinatozwa VAT? Vimesamehewa VAT: vitabu vilivyochapishwa, kamusi na ensaiklopidia, magazeti yanayochapishwa na kuchapishwa nchini na mtu mwenye leseni (tangu Sheria ya Fedha 2025), ramani, karatasi za maswali na za majibu ya mtihani, na chati za kufundishia (Sheria ya VAT).
- **Founder verdict:** OK

### `q20_00907_k3` (P4_abstain_k3, source row `q20_00907`, random of the unreplaced)
- **Question:** alama 50 hadi 100 za faini ya VAT ni TZS ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. Mwongozo wa TRA.
- **Fact 2 (ADDED, `late_return_penalty`):** Adhabu ya kuchelewa kuwasilisha return ya VAT au kodi ya mapato ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kodi inayotakiwa ukiondoa iliyolipwa, au TZS 100,000 (mtu binafsi) au TZS 300,000 (kampuni), kinachozidi; currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).
- **Fact 3 (ADDED, `vat_registration_threshold_annual`):** Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).
- **Founder verdict:** AMBIGUOUS

### `q20_00985_k3` (P4_abstain_k3, source row `q20_00985`, random of the unreplaced)
- **Question:** Mwajiri anapaswa kujadili nini wakati wa kupunguza wafanyakazi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `retrenchment_no_agreement_route`):** Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kwenye uamuzi wa msuluhishi (arbitration) unaomalizika ndani ya siku 30, na katika kipindi hicho kupunguza wafanyakazi hakuanzi kutekelezwa. Wafanyakazi wasioridhika wakienda Mahakama ya Kazi kuomba mapitio, mwajiri anaweza kuendelea kuwapunguza.
- **Fact 2 (ADDED, `unfair_termination_employer_must_prove`):** Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, au mahitaji ya mwajiri), na utaratibu wa haki ulifuatwa. Asipothibitisha, kuachishwa kunahesabiwa si halali.
- **Fact 3 (the original row's fact):** Mwajiri analipa michango ya NSSF ya kila mwezi kupitia GePG, kisha anapeleka hati ya kuthibitisha malipo (NSSF/CON.05) kwenye ofisi ya NSSF, ana kwa ana au kwa njia ya kielektroniki.
- **Founder verdict:** OK

## Batch 11 of 11

### `q20_00991_k2` (P3_abstain_k2, source row `q20_00991`, random of the unreplaced)
- **Question:** nimesahau kuzuia WHT, bado nailipa TRA?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `VAT_withholding_base_disputed`):** VAT ya zuio inakokotolewa kwa msingi gani? Msingi ni thamani ya mauzo (ankara bila VAT). Sheria ya Fedha 2025 Kifungu 124 inagawanya kiwango cha kawaida cha asilimia 18: wakala wa kuzuia anazuia asilimia 3 (bidhaa) au asilimia 6 (huduma) ya mauzo, na muuzaji anapokea asilimia 15 au asilimia 12 mtawalia (3 + 15 = 6 + 12 = 18).
- **Fact 2 (the original row's fact):** Kwa bidhaa za kuuza (trading stock), makato ya mwaka ni thamani ya mwanzo ya hisa pamoja na gharama za ununuzi wa mwaka, ukitoa thamani ya mwisho. Thamani ya mwisho ni ile ndogo kati ya gharama na bei ya soko mwisho wa mwaka.
- **Founder verdict:** OK

### `q20_01049_k2` (P3_abstain_k2, source row `q20_01049`, random of the unreplaced)
- **Question:** Ada ya mfululizo wa alama za biashara ni kiasi gani kwa alama za kwanza na zinazofuata?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa; adhabu huongezeka kwa asilimia 2 kwa kila kipindi cha siku 30, au sehemu yake, kinachofuata. Mamlaka ya leseni inaweza kupunguza au kuondoa adhabu hiyo ikiona ni haki.
- **Fact 2 (ADDED, `trademark_stages_after_filing`):** Baada ya kutuma ombi la alama ya biashara, BRELA hufanya uchambuzi wa awali, hupa ombi namba, hukagua kama jina au nembo tayari limesajiliwa katika daraja hilo, kisha hufanya uchambuzi wa kina na kuamua: kukubali, kukataa, kutangaza kabla ya uamuzi, au kumtaka mwombaji alete uthibitisho wa usajili kutoka nchi nyingine. Ombi lililokubaliwa hutangazwa kwenye jarida la BRELA kuruhusu pingamizi; bila pingamizi mwombaji hulipa ada ya usajili na kupata cheti kupitia akaunti yake ya mtandaoni.
- **Founder verdict:** OK

