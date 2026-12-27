# Pilot arm A: abstain renders review, v2 (2026-12-26), ADVISOR VERDICTS RECORDED 2026-12-27: all 20 OK (the different-topic rule works)

> Archive copy with verdicts. The empty sheet `pilot_armA_abstain_renders_review_v2.md` is generator-checked and stays as generated.

> **ON HOLD (the pilot is not run or approved).** Non-sealed only. After the advisor's review of the first 102 renders (3 of 20 random un-replaced renders were bad: automatic same-topic distractor selection is about 85-90% reliable), **every ADDED fact of arm A's 235 abstain renders (P3 2-fact, P4 3-fact) is drawn from a DIFFERENT topic family than the question** (payroll / labour, tax, business / corporate; `scripts/qwen17/non_answering.py`), the original row's fact stays, and the base rows whose own fact was read BAD or AMBIGUOUS are dropped. This sheet is **20 random renders (seed 20261226) in 2 batches of 10**.

Per row reply **OK** (no shown fact answers the question) or **BAD: which fact**. An ADDED fact is marked.

## Batch 1 of 2

### `q20_00027_k2` (P3_abstain_k2, source row `q20_00027`)
- **Question:** nikikosa kutoa risiti ya EFD adhabu ni nini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Nikiruhusiwa kutoa risiti ya mkono, ichukue taarifa gani? Risiti ya mkono na nakala yake zinaandikwa: tarehe ya malipo; jina kamili na anwani ya muuzaji; maelezo kamili ya bidhaa au huduma na ubora na thamani yake au kiasi kilichotozwa; jina kamili na anwani ya mnunuzi; TIN; na taarifa nyingine ambazo Kamishna Mkuu atazitangaza. Ni kwa waliotengwa na wajibu wa kutoa risiti ya mashine tu (Sheria ya Usimamizi wa Kodi).
- **Fact 2 (ADDED, `council_pay_levies_channel`):** Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- **Founder verdict:** OK

### `q20_00032_k3` (P4_abstain_k3, source row `q20_00032`)
- **Question:** Ombi la kurejeshewa VAT linapaswa kuwasilishwa ndani ya muda gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `cma_non_attendance_consequences`):** Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa limeshindikana. Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.
- **Fact 2 (ADDED, `brela_foreign_late_filing_penalty`):** Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (kampuni za ndani hulipa TZS 2,500 kwa mwezi).
- **Fact 3 (the original row's fact):** Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- **Founder verdict:** OK

### `q20_00052_k2` (P3_abstain_k2, source row `q20_00052`)
- **Question:** Makato ya bidhaa za kuuza yanakokotolewaje kwa mwaka?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- **Fact 2 (ADDED, `maternity_leave_premature_birth`):** Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kilichoongezwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8).
- **Founder verdict:** OK

### `q20_00156_k2` (P3_abstain_k2, source row `q20_00156`)
- **Question:** nina vibanda viwili vya biashara, leseni moja inatosha?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Leseni za biashara za kitaifa na kimataifa (kundi A) hutolewa na BRELA; leseni za biashara nyingine hutolewa na halmashauri ya eneo la biashara.
- **Fact 2 (ADDED, `unfair_termination_compensation`):** Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
- **Founder verdict:** OK

### `q20_00236_k2` (P3_abstain_k2, source row `q20_00236`)
- **Question:** Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani cha juu?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `cma_what_it_is_and_does`):** Tume ya Usuluhishi na Uamuzi (CMA) ni chombo kilichoanzishwa na Sheria ya Taasisi za Kazi. Kazi yake ni kusuluhisha mgogoro wowote wa kazi unaopelekwa kwake, na kuamua kwa usuluhishi wa kisheria (arbitration) migogoro ambayo sheria ya kazi inataka iamuliwe hivyo, ambayo pande zinakubali iamuliwe hivyo, au ambayo Mahakama ya Kazi imeipeleka kwake.
- **Fact 2 (the original row's fact):** Kodi ya makadirio inawahusu wataalamu huru? Hapana: kodi ya makadirio haimhusu mtu binafsi mkazi ambaye mapato yake yanatokana na taaluma huru (independent professions) au huduma za kitaalamu (technical), uendeshaji (management), ujenzi (construction) na mafunzo (training) zenye chanzo Tanzania.
- **Founder verdict:** OK

### `q20_00257_k2` (P3_abstain_k2, source row `q20_00257`)
- **Question:** Rufaa kwa TRAB inafanyika kwa hatua zipi mbili?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `fine_limit`):** Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hicho kimepitwa na wakati.
- **Fact 2 (the original row's fact):** Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).
- **Founder verdict:** OK

### `q20_00261_k3` (P4_abstain_k3, source row `q20_00261`)
- **Question:** mashine ya EFD inagharimu shilingi ngapi kununua?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `annual_return_form_number`):** Ritani ya mwaka ya kampuni inawasilishwa kwa Fomu Na. 128, ndani ya siku 28 tangu tarehe ya ritani (Sheria ya Makampuni).
- **Fact 2 (ADDED, `company_name_maintenance_fee`):** Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Fact 3 (the original row's fact):** Ili kujua kama msambazaji wa EFD ameidhinishwa, angalia orodha ya wasambazaji walioidhinishwa kwenye tovuti ya TRA. Nunua mashine kutoka kwa wauzaji walioidhinishwa tu; ukinunua kwa asiyeidhinishwa, TRA inaweza kutoiwasha mashine.
- **Founder verdict:** OK

### `q20_00263_k2` (P3_abstain_k2, source row `q20_00263`)
- **Question:** Gharama zipi zinakatwa kwenye mapato ya biashara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `brela_foreign_late_filing_penalty`):** Kampuni ya kigeni (Companies Act Cap.212, Part XII, ss.437-447) ikichelewa kuwasilisha ritani ya mwaka: faini ni TZS 70,000 kwa kila mwezi au sehemu ya mwezi (kampuni za ndani hulipa TZS 2,500 kwa mwezi).
- **Fact 2 (the original row's fact):** Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- **Founder verdict:** OK

### `q20_00273_k3` (P4_abstain_k3, source row `q20_00273`)
- **Question:** fidia ya mazishi ya mfanyakazi aliyefia kazini naipata wapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Fact 2 (ADDED, `permit_class_d_does_not_exist`):** Je, kuna kibali cha ukazi Class D? Hakuna: Tanzania ina Class A (wawekezaji), Class B (wageni walioajiriwa) na Class C (watafiti na wajitolea) tu.
- **Fact 3 (ADDED, `efd_threshold_tzs_11m`):** Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **Founder verdict:** OK

### `q20_00323_k2` (P3_abstain_k2, source row `q20_00323`)
- **Question:** nafungua akaunti ya BRELA mtandaoni kwa namba gani?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `VAT_zero_rated_vs_exempt_input_VAT`):** Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- **Fact 2 (the original row's fact):** Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- **Founder verdict:** OK

## Batch 2 of 2

### `q20_00718_k2` (P3_abstain_k2, source row `q20_00718`)
- **Question:** mwezi wa kwanza wa ulemavu wa muda nani analipa, boss au WCF?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `efd_approved_supplier_verification`):** Nawezaje kuthibitisha msambazaji wa EFD ameidhinishwa na TRA? Angalia orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) kwenye tra.go.tz/page/efd-vfd-suppliers. TRA inamfafanua msambazaji aliyeidhinishwa kuwa taasisi iliyothibitishwa na Kamishna Mkuu kuingiza, kusambaza na kuuza EFD/VFD, kuweka, kusanidi, kuunganisha na kufundisha watumiaji, na kutoa msaada unaohusiana. Nunua mashine za EFD kutoka kwa wauzaji walioidhinishwa na TRA tu; ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.
- **Fact 2 (the original row's fact):** Ulemavu uliotokana na kazi ukimfanya mfanyakazi ashindwe kufanya mambo muhimu ya maisha bila msaada wa mtu mwingine kila wakati, Mkurugenzi Mkuu wa WCF anaweza kutoa posho ya kusaidia gharama za huduma hiyo, ikiwa ni nyongeza ya fidia nyingine.
- **Founder verdict:** OK

### `q20_00788_k2` (P3_abstain_k2, source row `q20_00788`)
- **Question:** nalipa WCF asilimia ngapi ya mishahara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `tra_return_due_dates`):** Ritani za SDL, PAYE na kodi ya zuio zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata. Ritani ya VAT inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata. Ritani ya kodi ya mapato ya kampuni inawasilishwa ndani ya miezi sita baada ya mwisho wa kipindi cha hesabu; ya mtu binafsi ifikapo tarehe 30 Juni ya mwaka unaofuata mwaka wa mapato.
- **Fact 2 (the original row's fact):** Mwajiri asiyelipa michango ya WCF ndani ya muda anatozwa riba isiyozidi asilimia 2 ya kiasi kilichocheleweshwa; kiwango hiki kimeonyeshwa pia kwenye ukurasa wa WCF.
- **Founder verdict:** OK

### `q20_00885_k3` (P4_abstain_k3, source row `q20_00885`)
- **Question:** nikibadilisha jina la biashara namjulisha Kamishna kwa maandishi lini?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `paye_base_employment_income`):** PAYE inakatwa kwenye nini, posho zinaingia? Kwenye MAPATO YA AJIRA yote: mshahara, bonasi, kamisheni, posho za safari/malazi/burudani na faida zisizo za fedha zilizokokotolewa kisheria; si mshahara wa msingi pekee. Posho ya kurudisha gharama tu haihesabiwi. Thibitisha na TRA.
- **Fact 2 (ADDED, `gn487a_prohibited_activity_15`):** Shughuli ya 15 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Umiliki na uendeshaji wa viwanda vidogo na vidogo sana (micro and small industries).
- **Fact 3 (the original row's fact):** Sharti kwamba hasara zilizobebwa zisipunguze mapato ya mwaka chini ya asilimia 40 ya mapato hayo baada ya miaka minne mfululizo ya hasara halitumiki kwa kampuni inayofanya biashara ya kilimo au kutoa huduma za afya au elimu.
- **Founder verdict:** OK

### `q20_00895_k2` (P3_abstain_k2, source row `q20_00895`)
- **Question:** compensation ya unfair termination ni miezi mingapi ya mshahara?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `gn487a_prohibited_activity_13`):** Shughuli ya 13 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Ununuzi wa mazao shambani (on-farm crop purchasing).
- **Fact 2 (the original row's fact):** Nani hatozwi SDL? Walioorodheshwa kisheria: Serikali (ruzuku), balozi, UN, misaada ya kimataifa, taasisi za dini, hisani, elimu iliyosajiliwa, halmashauri, wanafunzi wa TaESA, mashamba (wafanyakazi wa kilimo), mamlaka ya maji (vibarua wa miradi); Waziri wa Fedha anaweza kusamehe kwa Gazeti.
- **Founder verdict:** OK

### `q20_00917_k2` (P3_abstain_k2, source row `q20_00917`)
- **Question:** kampuni nyingine zinahitaji wakurugenzi wangapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ada ya ukaguzi wa umeme OSHA kwa VITUO VYA MAFUTA VIJIJINI (majaribio manne: Polarity, Continuity, Earth Resistance, Insulation Test) ilipunguzwa mwaka 2025 kutoka TZS 650,000 hadi TZS 150,000 ili kuhamasisha uwekezaji vijijini. Hii SI ada ya jumla ya ukaguzi wa umeme kwa maeneo yote ya kazi -- kila kiwanda/eneo la kazi linalotumia umeme linahitajika kukaguliwa KILA MWAKA chini ya Cap.297, kwa ada tofauti isiyothibitishwa (si TZS 650,000 wala 150,000).
- **Fact 2 (ADDED, `tax_late_payment_offence`):** Kuchelewa kulipa kodi ifikapo tarehe ya mwisho pia ni kosa la jinai. Kodi ikizidi sarafu 50 (shilingi 1,000,000), adhabu ni faini ya sarafu 25 hadi 100 (shilingi 500,000 hadi 2,000,000) au kifungo cha miezi mitatu hadi mwaka mmoja, au vyote viwili. Kwa kodi ndogo, faini ni sarafu 10 hadi 25 (shilingi 200,000 hadi 500,000) au kifungo cha mwezi mmoja hadi miezi mitatu, au vyote viwili.
- **Founder verdict:** OK

### `q20_00919_k2` (P3_abstain_k2, source row `q20_00919`)
- **Question:** biashara ya kimataifa leseni inatoka BRELA?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Fact 2 (ADDED, `gn605a_effective_date`):** GN 605A ilianza kutumika lini? Agizo la Kima cha Chini cha Mshahara kwa Sekta Binafsi (GN 605A) lilianza kutumika tarehe 1 Januari 2026.
- **Founder verdict:** OK

### `q20_00977_k2` (P3_abstain_k2, source row `q20_00977`)
- **Question:** ada ya wakili ya 2m, nakata zuio asilimia ngapi?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Riba inayopatikana kutokana na hati fungani za serikali za miaka mitatu au zaidi, zilizotolewa na kuorodheshwa kwenye Soko la Hisa la Dar es Salaam kuanzia 1 Julai 2021, haitozwi kodi ya mapato.
- **Fact 2 (ADDED, `retrenchment_no_agreement_route`):** Mashauriano ya kupunguza wafanyakazi yasipofikia makubaliano, jambo hupelekwa kwenye usuluhishi (mediation) chini ya Sheria. Usuluhishi ukishindwa, hupelekwa kwenye uamuzi wa msuluhishi (arbitration) unaomalizika ndani ya siku 30, na katika kipindi hicho kupunguza wafanyakazi hakuanzi kutekelezwa. Wafanyakazi wasioridhika wakienda Mahakama ya Kazi kuomba mapitio, mwajiri anaweza kuendelea kuwapunguza.
- **Founder verdict:** OK

### `q20_01001_k2` (P3_abstain_k2, source row `q20_01001`)
- **Question:** Kazi ya saa za ziada ni kwa makubaliano tu?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Mkopo wa mwajiri kwa mfanyakazi hauna faida inayotozwa kodi ikiwa muda wake ni chini ya miezi 12 na jumla ya mikopo hiyo wakati wowote katika miezi 12 iliyopita haizidi mshahara wa msingi wa miezi mitatu. Vinginevyo, faida ni tofauti kati ya riba ingelipwa kwa kiwango cha kisheria na riba uliyolipa.
- **Fact 2 (ADDED, `deduction_interest_when_allowed`):** Riba ya mkopo inakatwa kama gharama ya biashara ikiwa fedha za mkopo zilitumika kuzalisha mapato ya biashara hiyo tu, au kununua mali inayotumika kwa ajili hiyo tu. Kwa deni lisilotokana na kukopa fedha (mfano kununua bidhaa kwa mkopo), riba inakatwa ikiwa deni hilo lilichukuliwa kwa ajili ya kuzalisha mapato ya biashara hiyo tu.
- **Founder verdict:** OK

### `q20_01021_k2` (P3_abstain_k2, source row `q20_01021`)
- **Question:** VAT rate?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (ADDED, `osha_registration_before_operations`):** Umefungua karakana au sehemu mpya ya kazi? Usajili wa OSHA lazima ufanyike KABLA ya kuanza biashara — hakuna muda wa siku baada ya kufungua. (Sheria ya Afya na Usalama Mahali pa Kazi Na.5 ya 2003.)
- **Fact 2 (the original row's fact):** Kodi ya makadirio inawahusu wataalamu huru? Hapana: kodi ya makadirio haimhusu mtu binafsi mkazi ambaye mapato yake yanatokana na taaluma huru (independent professions) au huduma za kitaalamu (technical), uendeshaji (management), ujenzi (construction) na mafunzo (training) zenye chanzo Tanzania.
- **Founder verdict:** OK

### `q20_01049_k2` (P3_abstain_k2, source row `q20_01049`)
- **Question:** Ada ya mfululizo wa alama za biashara ni kiasi gani kwa alama za kwanza na zinazofuata?
- **Label:** ABSTAIN (`covers = false`)
- **Fact 1 (the original row's fact):** Ukichelewa kuchukua au kuhuisha leseni kwa zaidi ya siku 21 tangu leseni iliyopita kuisha (au tangu ulipoanza biashara), unalipa ada pamoja na adhabu ya asilimia 25 ya ada isiyolipwa; adhabu huongezeka kwa asilimia 2 kwa kila kipindi cha siku 30, au sehemu yake, kinachofuata. Mamlaka ya leseni inaweza kupunguza au kuondoa adhabu hiyo ikiona ni haki.
- **Fact 2 (ADDED, `tax_late_payment_interest`):** Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Benki Kuu ya Tanzania, inayokokotolewa kwa kuzidisha kila mwezi (compound). Kuongezewa muda wa kulipa hakuondoi riba: inahesabiwa kana kwamba muda haukuongezwa. Riba haisimami kwa sababu ya kesi mahakamani au mchakato wa kutatua mgogoro wa kodi.
- **Founder verdict:** OK

