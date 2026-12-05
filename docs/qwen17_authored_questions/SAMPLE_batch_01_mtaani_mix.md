# Authored questions, batch 1 (revised): mtaani and mix registers

Rewritten after the advisor's review: the old 'sheng' register was Kenyan ('msee', 'eh', 'ikilala') and is gone for ALL 67 facts; it is now **mtaani** (Tanzanian street Swahili: oya, braza, mwanangu, mshkaji, bana, mzee, mkuu), with a code check that rejects Kenyan markers (`sw_quality.kenyan_markers`). **mix** is now real Swahili-English code-mixing inside the sentence for 55 of 67 facts; 12 stay pure English on purpose. Every yes/no question carries a Ndiyo./Hapana. lead (`pick` = which statement sentence follows it); the agricultural AMT question now leads Hapana. + the exemption sentence.

Please judge each row: natural for a Tanzanian? marker used correctly? does the statement answer it, and does the lead match? Reply OK / REWRITE / REJECT.

## mtaani sample

**1. [mtaani] ask=R** `corporate_tax_rate`
> oya braza, kodi ya kampuni ni asilimia ngapi?
Approved statement: Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).

REVIEW: &nbsp;

**2. [mtaani] ask=D** `vat_withholding_remittance_deadline`
> mshkaji VAT ya zuio nililokata nalipa TRA lini?
Approved statement: VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.

REVIEW: &nbsp;

**3. [mtaani] ask=R** `paye_nonresident_flat_rate`
> braza, mgeni asiye mkazi analipa PAYE kiwango gani?
Approved statement: Mfanyakazi asiye mkazi hulipa PAYE kwa kiwango kimoja cha asilimia 15, ambacho ni zuio la mwisho.

REVIEW: &nbsp;

**4. [mtaani] ask=D** `wcf_disease_reporting_deadline`
> oya, mfanyakazi ameugua kazini, taarifa WCF ni baada ya siku ngapi?
Approved statement: Ugonjwa wa kazini huripotiwa kwa hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi baada ya ugonjwa kutokea, kisha mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa. Kifo kinachotokana na ajali au ugonjwa wa kazini kinajulishwa kwa mwajiri au kwa WCF ndani ya miezi 12 tangu kifo, na madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali, ugonjwa au kifo.

REVIEW: &nbsp;

**5. [mtaani] ask=O** `gn487a_mgeni_cap357_definition`
> mshkaji, nani hasa ni mgeni kwenye GN 487A?
Approved statement: GN 487A hufafanua asiye raia kwa kutumia Sheria ya Uraia wa Tanzania: raia kwa kuzaliwa, kwa ukoo au kwa kujiandikisha hahesabiwi kuwa asiye raia. Hali ya mwenye uraia pacha inahitaji kuthibitishwa na wakili wa uhamiaji.

REVIEW: &nbsp;

**6. [mtaani] ask=R** `SDL_source_law`
> mkuu, SDL ni asilimia ngapi na inahusu waajiri wa ukubwa gani?
Approved statement: SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya mwezi ikijumuisha posho, kwa waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara; hukusanywa na TRA.

REVIEW: &nbsp;

**7. [mtaani] ask=W** `vat_withholding_goods`
> oya braza, hii VAT ya zuio inakatwa na nani?
Approved statement: VAT ya zuio inazuiwa tu na wakala wa kuzuia: Wizara ya fedha, taasisi ya Serikali inayobakiza mapato yake, au mtu aliyesajiliwa aliyeteuliwa na Kamishna Mkuu kwa notisi. Kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 15 iliyobaki ya VAT ya asilimia 18.

REVIEW: &nbsp;

**8. [mtaani] ask=W** `NSSF_split_triggers`
> bana, NSSF ni asilimia ngapi kwa jumla na mimi mwajiri nalipa ngapi?
Approved statement: Jumla ya NSSF ni asilimia 20 ya mshahara ghafi; mgao wa kawaida ni asilimia 10 mwajiri na asilimia 10 mwajiriwa. Mwajiri anaweza kuchagua kuchangia zaidi, mfano asilimia 15 na mwajiriwa asilimia 5, au asilimia 20 yote; jumla haibadiliki.

REVIEW: &nbsp;

**9. [mtaani] ask=P lead=Ndiyo. pick=1** `efd_approved_supplier_verification`
> braza, nikinunua EFD kwa mtu wa mtaani TRA wanaizima?
Answer given: Ndiyo. Nunua mashine kutoka kwa wauzaji walioidhinishwa tu; ukinunua kwa asiyeidhinishwa, TRA inaweza kutoiwasha mashine.

REVIEW: &nbsp;

**10. [mtaani] ask=R** `VAT_withholding_base_disputed`
> oya braza, VAT ya zuio inakatwa kwenye bei na VAT au bila VAT?
Approved statement: Msingi wa VAT ya zuio ni thamani ya mauzo isiyojumuisha VAT: wakala hukata asilimia 3 (bidhaa) au asilimia 6 (huduma), na muuzaji hupokea asilimia 15 au 12 ya VAT ya asilimia 18.

REVIEW: &nbsp;

**11. [mtaani] ask=O lead=Ndiyo.** `gn487a_marriage_no_exemption`
> oya mkuu, nimemuoa Mtanzania, GN 487A bado inanihusu?
Answer given: Ndiyo. Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa.

REVIEW: &nbsp;

**12. [mtaani] ask=R** `vat_reduced_rates`
> bana kodi ya VAT ni asilimia ngapi siku hizi?
Approved statement: Viwango vya VAT ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VAT. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia.

REVIEW: &nbsp;

**13. [mtaani] ask=T** `wcf_threshold_no_minimum`
> oya mkuu, WCF inaanza kwa wafanyakazi wangapi?
Approved statement: WCF inawahusu waajiri wote Tanzania Bara tangu mfanyakazi wa kwanza; hakuna idadi ya chini ya wafanyakazi. Kiwango ni asilimia 0.5 ya mapato kila mwezi.

REVIEW: &nbsp;

**14. [mtaani] ask=P lead=Ndiyo.** `efd_tra_closure_authority`
> mwanangu, nikikosa kutoa risiti TRA wanaweza kunifungia duka?
Answer given: Ndiyo. Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara.

REVIEW: &nbsp;

## mix sample

**15. [mix] ask=P** `efd_tra_closure_authority`
> kama sitoi EFD receipts, TRA wana-do nini?
Approved statement: Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara.

REVIEW: &nbsp;

**16. [mix] ask=O lead=Hapana.** `gn487a_license_lending_is_facilitation`
> naweza ku-lend business licence yangu kwa mgeni?
Answer given: Hapana. Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN 487A; raia anayefanya hivyo anaadhibiwa kama msaidizi wa mgeni.

REVIEW: &nbsp;

**17. [mix] ask=D** `nssf_employer_registration_deadline`
> nimeajiri mtu wa kwanza, NSSF registration ni lini?
Approved statement: Kila mwajiri anayechangia NSSF anasajiliwa ndani ya mwezi mmoja baada ya kuwa mwajiri mchangiaji.

REVIEW: &nbsp;

**18. [mix] ask=D** `wcf_accident_reporting`
> how fast must a workplace accident be reported to WCF?
Approved statement: Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa au ajue ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi.

REVIEW: &nbsp;

**19. [mix] ask=D** `p45_not_tanzanian`
> when must I give a leaving employee their tax certificate?
Approved statement: Mfanyakazi anapoacha kazi, mwajiri humpa cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).

REVIEW: &nbsp;

**20. [mix] ask=R** `royalties_wht_rate`
> royalties zinakatwa withholding tax ya asilimia ngapi?
Approved statement: Zuio la kodi la mirabaha ni asilimia 15 kwa wakazi na wasio wakazi. Mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10; mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania ni asilimia 5.

REVIEW: &nbsp;

**21. [mix] ask=D** `brela_share_transfer_legal_effect`
> nime-transfer shares, BRELA naripoti within siku ngapi?
Approved statement: Kampuni iliyohamisha au kuhamishiwa hisa inapaswa kumjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance).

REVIEW: &nbsp;

**22. [mix] ask=D** `provisional_tax_instalments`
> provisional tax instalments zinalipwa miezi gani?
Approved statement: Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato.

REVIEW: &nbsp;

**23. [mix] ask=D** `OSHA_annual_inspection`
> how often does OSHA inspect workplaces?
Approved statement: OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi Tanzania.

REVIEW: &nbsp;

**24. [mix] ask=D** `wht_deadline`
> when do I have to remit withholding tax to TRA?
Approved statement: Kodi ya zuio inapaswa kuwasilishwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.

REVIEW: &nbsp;

**25. [mix] ask=R** `rent_wht_rate`
> nalipa rent ya duka, withholding tax ni asilimia ngapi?
Approved statement: Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango kabla ya kumlipa mwenye nyumba, kwa mkazi na kwa asiye mkazi.

REVIEW: &nbsp;

**26. [mix] ask=R** `vat_withholding_formula_correct`
> VAT withholding ya services ina-calculate vipi?
Approved statement: VAT ya zuio inakokotolewa kwenye thamani ya mauzo isiyojumuisha VAT: kwa bidhaa ni asilimia 3 (muuzaji hupokea asilimia 15), kwa huduma ni asilimia 6 (muuzaji hupokea asilimia 12). Mfano wa bidhaa za TZS 5,000,000: zuio ni TZS 150,000.

REVIEW: &nbsp;

**27. [mix] ask=D** `sdl_payment_deadline`
> when is SDL due each month?
Approved statement: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.

REVIEW: &nbsp;

**28. [mix] ask=R** `paye_nonresident_flat_rate`
> non-resident employee PAYE ni flat au ina bands?
Approved statement: Mfanyakazi asiye mkazi hulipa PAYE kwa kiwango kimoja cha asilimia 15, ambacho ni zuio la mwisho.

REVIEW: &nbsp;

## yes/no rows in the other registers (lead check)

**29. [rural] ask=O lead=Hapana.** `gn487a_marriage_no_exemption`
> mgeni akiolewa hapa Tanzania anakuwa raia na kuruhusiwa kuuza dukani?
Answer given: Hapana. Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa.

REVIEW: &nbsp;

**30. [business] ask=P lead=Ndiyo.** `efd_tra_closure_authority`
> duka langu halitoi risiti kila mara, TRA wanaweza kulifunga?
Answer given: Ndiyo. Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara.

REVIEW: &nbsp;

**31. [everyday] ask=T lead=Ndiyo.** `wcf_threshold_no_minimum`
> nina mfanyakazi mmoja tu, lazima nilipe WCF?
Answer given: Ndiyo. WCF inawahusu waajiri wote Tanzania Bara tangu mfanyakazi wa kwanza; hakuna idadi ya chini ya wafanyakazi.

REVIEW: &nbsp;

**32. [business] ask=P lead=Ndiyo.** `gn487a_penalty_citizen_facilitator`
> mgeni ananilipa nimsimamie duka lake, hiyo ni kosa kwangu?
Answer given: Ndiyo. Raia wa Tanzania anayemsaidia mgeni kukiuka GN 487A anaadhibiwa kwa faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3.

REVIEW: &nbsp;

**33. [everyday] ask=O lead=Hapana.** `gn487a_marriage_no_exemption`
> nimeolewa na Mtanzania, naweza kuendesha biashara ya rejareja kama mgeni?
Answer given: Hapana. Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa.

REVIEW: &nbsp;

**34. [rural] ask=T lead=Ndiyo.** `efd_not_every_business`
> mimi niko mtaani nauza vitu vidogo, natakiwa kuwa na mashine ya risiti?
Answer given: Ndiyo. Kila biashara inatakiwa kutumia mashine ya EFD kwa kawaida, bila kujali kiasi cha mauzo na hata bila namba ya VAT; msamaha ni kwa taarifa rasmi ya TRA inayokutaja wewe au kundi lako tu.

REVIEW: &nbsp;

**35. [formal] ask=T lead=Ndiyo.** `efd_receipt_per_transaction_no_minimum`
> Ni lazima kutoa risiti ya EFD kwa kila mauzo hata yakiwa madogo?
Answer given: Ndiyo. Kila muamala unahitaji risiti ya mashine ya EFD, bila kujali kiasi; hakuna kiwango cha chini.

REVIEW: &nbsp;

**36. [business] ask=P lead=Ndiyo.** `gn487a_msaidizi_definition`
> mgeni anaendesha duka kwa kutumia kitambulisho changu, mimi na yeye tunaadhibiwa wote?
Answer given: Ndiyo. Msaidizi chini ya GN 487A ni raia wa Tanzania anayemsaidia mgeni kufanya shughuli yoyote kati ya 15 zilizokatazwa, kwa mfano kwa kukopesha jina, leseni au utambulisho wake; adhabu ni faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3, na msaidizi na mgeni wote wanaadhibiwa.

REVIEW: &nbsp;
