# -*- coding: utf-8 -*-
"""ANSWER STATEMENTS for the 191 PENDING_TEACHER facts (founder, 2026-12-05): ONE short Swahili statement per fact, WhatsApp length, figure first, no history, no section numbers, no authority line, every figure
traceable to the fact. DRAFTS: NOT USED by the dataset or by production until the founder approves a batch (advisor reviews each batch from GitHub first). Rendered to docs/answer_statements/batch_NN.md.
    python scripts/qwen17/answer_statements.py 01"""
import hashlib
import io
import json
import os
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import precompute_rag_embeddings as P  # noqa: E402
import topics as T  # noqa: E402

_T, _K, _ = P.build_fact_texts()
ROW = dict(zip(_K, _T))
FACTS = json.load(io.open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
FACTS = FACTS.get("facts", FACTS)

# key -> (swahili statement, note or "")
BATCH_01 = {
    "paye_band_2_rate": ("Kiwango cha PAYE cha mabano ya pili ni asilimia 8, kwa sehemu ya mshahara iliyo kati ya TZS 270,001 na 520,000 kwa mwezi.", "founder's wording (review 2026-12-06)"),
    "paye_penalty_rate": ("Ukichelewa kulipa PAYE, adhabu ni asilimia 2.5 ya kiasi ambacho hakijalipwa kwa kila mwezi au sehemu ya mwezi, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Currency point moja ni TZS 20,000.", "founder-edited and APPROVED 2026-12-06: shilling values added; 5 x 20,000 and 15 x 20,000 recorded in the locked fact (currency_point_computation), FA2024 s.97"),
    "paye_p9_deadline": ("Mwajiri anamkabidhi mfanyakazi cheti cha zuio (withholding certificate) kinachoonyesha malipo aliyopewa na kodi iliyozuiwa; kinatolewa ifikapo tarehe 30 Januari baada ya mwisho wa mwaka, au ndani ya siku 30 tangu ajira iishe ikiwa mfanyakazi ameacha kazi.", "R28 2026-12-06: Income Tax Act Cap.332 R.E.2023 (header read from the cached PDF), the withholding-certificate provisions: the agent serves the withholdee; for employment income the certificate is served by 30th January after the year, or within thirty days of the employment ending. The fact's 'P9 is Kenyan' remark is a rebuttal and is not carried"),
    "sdl_full_name": ("SDL ni Skills Development Levy, yaani Ushuru wa Kuendeleza Ujuzi.", "the Swahili name is the one approved in card_001"),
    "nssf_retirement_age": ("Umri wa kustaafu wa NSSF ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55 kwa aliyebakiza miaka 5 kufikia umri huo na aliyechangia angalau miezi 180. Pensheni ya kustaafu inahitaji angalau miezi 180 (miaka 15) ya michango.", ""),
    "vat_reduced_rates": ("Viwango vya VAT ni asilimia 18 (kawaida) na asilimia 0 (zero-rated); bidhaa na huduma zilizosamehewa hazina VAT. Sheria ya Fedha 2025 iliweka kiwango cha asilimia 16 kwa mauzo kwa mnunuzi asiyesajiliwa VAT anayelipa kwa benki au mfumo wa malipo ya kielektroniki ulioidhinishwa, lakini TRA bado haijatangaza kuanza kukitumia.", "aligned with approved card_022 (its second sentence verbatim): the 16% rate exists in the Finance Act 2025 but is not yet in use"),
    "vat_withholding_goods": ("VAT ya zuio inazuiwa tu na wakala wa kuzuia: Wizara ya fedha, taasisi ya Serikali inayobakiza mapato yake, au mtu aliyesajiliwa aliyeteuliwa na Kamishna Mkuu kwa notisi. Kwa bidhaa ni asilimia 3 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 15 iliyobaki ya VAT ya asilimia 18.", "R28 2026-12-06: the definition of 'withholding agent' read from the Finance Act 2025 (cached PDF, edition asserted): the Ministry responsible for finance; a Government entity which retains whole or part of its collected revenue; a registered person appointed by the Commissioner General by notice"),
    "gn487a_nature": ("GN 487A ni Amri inayoorodhesha shughuli 15 za biashara ambazo wasio raia hawaruhusiwi kuzifanya.", "the fact's 'NOT about immigration' remark is a rebuttal and is not carried"),
    "gn487a_effective_date": ("GN 487A ilianza kutumika tarehe 28 Julai 2025.", ""),
    "gn487a_penalty_noncitizen": ("Mgeni anayevunja GN 487A anakabiliwa na faini isiyopungua TZS 10,000,000 AU kifungo kisichozidi miezi 6, pamoja na kufutwa kwa visa na kibali cha ukazi. Kiwango cha juu cha faini hakijatajwa.", "from the Swahili index row (the Order: fine OR imprisonment, with revocation added)"),
    "gn487a_penalty_citizen_facilitator": ("Raia wa Tanzania anayemsaidia mgeni kukiuka GN 487A anaadhibiwa kwa faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3.", "from the Swahili index row"),
    "gn487a_license_lending_is_facilitation": ("Kukopesha, kukodisha au kukabidhi leseni yako ya biashara kwa mgeni ni kosa chini ya GN 487A; raia anayefanya hivyo anaadhibiwa kama msaidizi wa mgeni.", "from the Swahili index row"),
    "gn605a_average_increase": ("Ongezeko la wastani la kima cha chini cha mshahara chini ya GN 605A ni asilimia 33.4, na wastani mpya ni TZS 358,322 kwa mwezi.", "the fact's earlier (revoked 2022) average is NOT quoted (R5)"),
    "royalties_wht_rate": ("Zuio la kodi la mirabaha ni asilimia 15 kwa wakazi na wasio wakazi. Mirabaha ya filamu, kanda za video na kurekodi sauti ni asilimia 10; mirabaha inayolipwa kwa klabu ya michezo ya mkazi au Shirikisho la Mpira wa Miguu Tanzania ni asilimia 5.", ""),
    "provisional_tax_instalments": ("Kodi ya mapato kwa awamu (provisional tax) hulipwa kwa awamu 4: mwishoni mwa mwezi wa 3, 6, 9 na 12 wa mwaka wa mapato.", "from the Swahili index row"),
    "minimum_turnover_tax": ("Kampuni yenye hasara kwa miaka mitatu mfululizo hulipa AMT ya asilimia 1 ya mauzo ya mwaka wa tatu, tangu Julai 2025. Haitumiki kwa kampuni za kilimo, afya na elimu, wala kampuni za usindikaji chai hadi Juni 2027.", "the earlier 0.5% is NOT carried (history)"),
    "commissioner_objection_deadline": ("Kamishna wa TRA anapaswa kuamua pingamizi ndani ya miezi 6 tangu tarehe pingamizi lilipokubaliwa.", "R28 2026-12-06 DONE: Tax Administration Act Cap.438 R.E.2023 (read from the TRA-hosted PDF): 'The Commissioner General shall determine an objection to a tax decision within six months from the date of admission of the notice of objection'; if he does not, the decision is treated as confirmed and the objector may appeal to the Board. The locked fact's source was a PwC page: its citation should be upgraded to the Act"),
    "trab_appeal_two_steps": ("Rufaa kwa TRAB: notisi ya rufaa ipelekwe kwa Kamishna Mkuu ndani ya siku 30, na rufaa iwasilishwe kwa Bodi ndani ya siku 45; vipindi vyote viwili vinahesabiwa tangu tarehe ulipopokea taarifa ya uamuzi wa Kamishna Mkuu.", "REWRITTEN 2026-12-07 on the advisor's review (the approved wording \"hatua mbili ... kisha\" read as sequential, 30 then 45 = 75 days). R28 against the Tax Revenue Appeals Act Cap.408 R.E.2023 s.17(2), read from the cached official PDF (edition asserted, data/source_documents/tra/the_tax_revenue_appeals_act_cap408_re2023.pdf, sha256 a4945f29...): BOTH periods run from the date the notice of final determination / decision of the Commissioner General is served on the appellant. Also corrected: s.17(2)(a) calls the 30-day step a notice of APPEAL; 'notice of intention to appeal' is s.17(3), the 15-day step for an appeal from the Board to the Tribunal. Finance Act 2026 ss.84-85 amend ss.8 and 23 only. Needs a fresh approval."),
    "objection_deposit_requirement": ("Kabla pingamizi la kodi halijakubaliwa, mlipakodi hulipa kiasi kikubwa zaidi kati ya kodi isiyopingwa au theluthi moja ya kodi iliyokadiriwa, ndani ya siku 30 zilezile za kuwasilisha pingamizi.", "section numbers of the Act are not carried (R44)"),
    "objection_extension_statutory_right": ("Mwenye sababu za msingi anaweza kuomba kuongezewa muda wa kuwasilisha pingamizi la siku 30; Kamishna Mkuu akiridhika na sababu hizo, hutoa nyongeza.", "R28 2026-12-06: the Act says a person with reasonable ground may apply and the Commissioner General, once satisfied, SHALL grant the extension. The '7 days before expiry' rule is NOT in the Act text (the locked fact's own verified_by already said so), so it is dropped. **The served index row still says 'Apply within 7 days before expiry': R37, queued in docs/r28_queue.md for the next R15 regen**"),
    "permit_class_b_employed": ("Kibali cha ukazi Class B ni cha wageni walioajiriwa na kampuni.", ""),
    "permit_class_a_investor": ("Kibali cha ukazi Class A ni cha wawekezaji wageni wanaojiajiri.", ""),
    "permit_class_c_categories": ("Kibali cha ukazi Class C ni cha watafiti, wastaafu, wamisionari, waliokuwa waajiriwa wanaomaliza mambo yao, wanaopata matibabu, wajitolea, wanafunzi wa mafunzo kwa vitendo, wanaohusika mahakamani, wanunuzi wa mali isiyohamishika na makundi mengine yanayofanana.", ""),
    "corporate_tax_rate": ("Kodi ya kampuni Tanzania ni asilimia 30 kwa kampuni za kawaida. Kampuni mpya iliyoorodheshwa DSE yenye angalau asilimia 25 ya hisa zake kwa umma hulipa asilimia 25 kwa miaka mitatu mfululizo tangu kuorodheshwa (sharti la asilimia 25 la hisa kwa umma ni la tangu 1 Julai 2025).", "R37 2026-12-06: the served 25% float is CORRECT (Finance Act 2025 s.60(d)(i), read from the Act); it was the locked fact dse_25_rate_three_years_only whose source quote was stale (30%, R.E.2023). Figures also trace to that fact's corrected text", ["dse_25_rate_three_years_only"]),
    "wht_deadline": ("Kodi ya zuio inapaswa kuwasilishwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.", ""),
    "loss_carryforward_finance_act_2024": ("Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara (Sheria ya Fedha 2024).", ""),
    "brela_share_transfer_legal_effect": ("Kampuni iliyohamisha au kuhamishiwa hisa inapaswa kumjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance).", "R28 2026-12-06: Companies Act Cap.212 R.E.2023 (cached PDF, header read): a company which has transferred or transmitted its shares shall, within twenty-eight days, notify the Registrar; the notification is attached with a copy of a tax clearance certificate. **The earlier claim 'may lack legal effect against third parties' is NOT in this section and has no primary source: the locked fact's source was the BRELA homepage. R37: the served index row is queued in docs/r28_queue.md**"),
    "paye_all_bands_sequence": ("Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.", "approved card_004 text VERBATIM (founder, 2026-12-06)", ["paye_bands_monthly_2025_26", "paye_bands_with_examples"]),
    "paye_nonresident_flat_rate": ("Mfanyakazi asiye mkazi hulipa PAYE kwa kiwango kimoja cha asilimia 15, ambacho ni zuio la mwisho.", "the fact's paragraph numbers are not carried"),
    "brela_striking_off_non_filing": ("Kampuni isiyowasilisha ritani za mwaka inaweza kuhesabiwa haifanyi kazi na kufutwa kwenye Daftari la Makampuni: Msajili hutoa notisi ya siku 30, kisha jina hufutwa. Kurejesha kampuni iliyofutwa kunahitaji Mahakama Kuu.", "from the Swahili index row; the chapter number is not carried (R44)"),
    "wcf_disease_reporting_deadline": ("Ugonjwa wa kazini huripotiwa kwa hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi baada ya ugonjwa kutokea, kisha mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa. Kifo kinachotokana na ajali au ugonjwa wa kazini kinajulishwa kwa mwajiri au kwa WCF ndani ya miezi 12 tangu kifo, na madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali, ugonjwa au kifo.", "R28 2026-12-06 DONE, GN 185/2016 read from the cached PDF: reg 16(1) employee to employer within fourteen working days; reg 16(2) employer to the Director General within seven working days after receipt; reg 17(2) notification of death to the employer or the Director General within twelve months from the date of death; reg 19(1) claim within twelve months. The 12 months is for NOTIFYING a death, so the earlier wording 'Kifo kiripotiwe WCF' was imprecise and is replaced"),
    "gn605a_increment_range": ("Ongezeko la kila sekta chini ya GN 605A ni kati ya TZS 20,000 (sekta ya chini zaidi) na TZS 195,000 (sekta ya juu zaidi) kwa mwezi.", ""),
    "rent_wht_rate": ("Mlipaji wa pango la ofisi, duka au jengo la biashara ambaye ni wakala wa kuzuia hukata asilimia 10 ya pango kabla ya kumlipa mwenye nyumba, kwa mkazi na kwa asiye mkazi.", "from the Swahili index row; the fact has no status field (R29): read `verified_by`"),
    "wcf_accident_reporting": ("Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa au ajue ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi.", "R2 stricter-deadline rule: 'siku 7' (Act) over 'siku 7 za kazi' (Regulation) for the employer's report; the fact has no status field (R29)"),
    "osha_registration_threshold_b004": ("Kila mwajiri anasajili mahali pa kazi na OSHA; sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.", "APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact."),
    "dse_25_rate_three_years_only": ("Kiwango cha asilimia 25 cha kodi ya kampuni kwa kampuni zilizoorodheshwa DSE kinatumika kwa miaka mitatu tu tangu tarehe ya kuorodheshwa.", ""),
    "gn487a_transitional_provision": ("Wasio raia wenye leseni halali tarehe 28 Julai 2025 wanaruhusiwa kuendelea hadi leseni itakapoisha; hakuna kuhuisha, na hakuna leseni mpya kwa shughuli zilizokatazwa.", ""),
    "efd_threshold_tzs_11m": ("Mashine ya EFD haina kizingiti cha mauzo kwa mwaka.", "the fact's rebuttals of TZS 200,000,000 and TZS 11,000,000 are not carried (R2)"),
    "efd_not_every_business": ("Kila biashara inatakiwa kutumia mashine ya EFD kwa kawaida, bila kujali kiasi cha mauzo na hata bila namba ya VAT; msamaha ni kwa taarifa rasmi ya TRA inayokutaja wewe au kundi lako tu.", "from the Swahili index row; the fact has no status field (R29)"),
    "efd_receipt_per_transaction_no_minimum": ("Kila muamala unahitaji risiti ya mashine ya EFD, bila kujali kiasi; hakuna kiwango cha chini. Kuandika kwa mkono kunaruhusiwa tu kwa aliyeondolewa na taarifa rasmi ya TRA.", "from the Swahili index row; the fact has no status field (R29)"),
    "vat_withholding_remittance_deadline": ("VAT ya zuio inawasilishwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.", "the fact's earlier 20th-of-month rule is NOT carried (history)"),
}


BATCH_02 = {
    "p45_not_tanzanian": ("Mfanyakazi anapoacha kazi, mwajiri humpa cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).", "R28 2026-12-06: the same provision as paye_p9_deadline (thirty days from the end of employment); the fact's 'P45 is a UK form / P9 is Kenyan' remarks are rebuttals and are not carried", ['paye_p9_deadline']),
    "permit_class_d_does_not_exist": ("Aina za vibali vya ukazi ni tatu: Class A (mwekezaji), Class B (mgeni aliyeajiriwa) na Class C (watafiti, wajitolea na makundi mengine yanayofanana).", "stated positively; the fact's 'no Class D' is a negation"),
    "gn487a_visa_revocation": ("Mgeni anayepatikana na hatia chini ya GN 487A hufutiwa visa na kibali cha ukazi, pamoja na faini au kifungo; kufutwa huanza baada ya kupatikana na hatia.", "section number not carried (R44)"),
    "vat_late_registration_penalty": ("Kushindwa kuomba usajili wa VAT ni kosa: faini ya alama (currency points) 50 hadi 100, yaani TZS 1,000,000 hadi 2,000,000, au kifungo cha mwezi 1 hadi 3, au vyote viwili; ukifanya kwa makusudi au kwa uzembe ni alama 100 hadi 200, yaani TZS 2,000,000 hadi 4,000,000, au kifungo cha mwaka 1 hadi 2, au vyote viwili.", "R28 READ 2026-12-06: the OLD text (fine up to TZS 200,000, 2-12 months, interest) matched no current text and resembled the repealed 1997 VAT Act; the offence is Tax Administration Act Cap.438 R.E.2023 s.103(1)(a),(2), with the currency point at TZS 20,000 (Second Schedule as amended by Finance Act 2024 s.97). Statement REWRITTEN, needs a fresh approval. The 'no 2.5% monthly rate' rebuttal and the unverified 'interest' limb are not carried"),
    "vat_withholding_formula_correct": ("VAT ya zuio inakokotolewa kwenye thamani ya mauzo isiyojumuisha VAT: kwa bidhaa ni asilimia 3 (muuzaji hupokea asilimia 15), kwa huduma ni asilimia 6 (muuzaji hupokea asilimia 12). Mfano wa bidhaa za TZS 5,000,000: zuio ni TZS 150,000.", ""),
    "wcf_threshold_no_minimum": ("WCF inawahusu waajiri wote Tanzania Bara tangu mfanyakazi wa kwanza; hakuna idadi ya chini ya wafanyakazi. Kiwango ni asilimia 0.5 ya mapato kila mwezi.", "the comparison with SDL is not carried"),
    "wcf_rate_0_5_percent_confirmed": ("Mwajiri analipa WCF asilimia 0.5 ya jumla ya mishahara yote kila mwezi; kiasi kinategemea mishahara.", "from the Swahili index row; the fact has no status field (R29)"),
    "wcf_paid_to_fund_not_tra": ("Mwajiri analipa michango ya WCF moja kwa moja kwa Mfuko wa WCF kupitia mfumo wake wa mtandaoni. Mfanyakazi hachangii WCF.", "the portal address is not carried (an authority is appended by code); 'not TRA' is a rebuttal and is not carried"),
    "osha_vs_wcf_roles": ("OSHA husajili mahali pa kazi, hukagua na hutoa leseni ya utii kila mwaka; fidia ya ajali na magonjwa ya kazini hulipwa na WCF, ambapo mwajiri huchangia asilimia 0.5 ya mishahara. Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika.", "APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact."),
    "small_headcount_still_register": ("Hata mwajiri mwenye mfanyakazi mmoja au wawili anasajili mahali pa kazi OSHA, na WCF huanza tangu mfanyakazi wa kwanza.", "APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact."),
    "vat_threshold_200m_july2024_increase": ("Kizingiti cha kusajili VAT ni TZS 200M kwa miezi 12 au TZS 100M kwa kipindi chochote cha miezi 6, tangu 1 Julai 2023 (GN 448Y ya 2023).", "the fact's 'NOT July 2024', the earlier 100M and the Zanzibar threshold are not carried (history / SC03)"),
    "GN605A_effective_date": ("GN 605A ilitangazwa tarehe 13 Oktoba 2025 na ilianza kutumika tarehe 1 Januari 2026.", "the revoked 2022 order is not named (R5)"),
    "GN605A_sector_count": ("Kima cha chini cha mshahara chini ya GN 605A hakina kiwango kimoja kwa nchi nzima: kila sekta ina chake, sekta 16.", "from the Swahili index row. Founder 2026-12-06: 'sekta ndogo 46' DROPPED (the Order states no sub-sector count), the served row and the locked fact fixed. R28 READ 2026-12-05 (First and Second Schedule of the GN 605A PDF): 16 sectors in the First Schedule; the Second Schedule has 50 rates, 46 of them lettered sub-items under 12 sectors (the other 4 sectors have one rate each), so 46 is a count of sub-items, not a figure the Order states; no flat national rate (item 16 covers any other sector)"),
    "GN605A_rate_range": ("Viwango vya kima cha chini chini ya GN 605A ni kati ya TZS 80,000 (wafanyakazi wengine wa nyumbani) na TZS 765,900 (sekta ya nishati, kampuni za kimataifa); sekta isiyotajwa ni TZS 175,000 kwa mwezi.", ""),
    "GN605A_key_sector_rates": ("Baadhi ya viwango vya kima cha chini kwa mwezi chini ya GN 605A: kilimo TZS 175,000; hoteli za nyota 5 na 4 TZS 375,000; baa, migahawa na hoteli za nyota moja na mbili TZS 195,000; uchimbaji na utafutaji wa madini TZS 695,000; benki za biashara TZS 733,000; ujenzi Daraja la I TZS 515,000; mawasiliano ya simu TZS 644,000; nishati ya kimataifa TZS 765,900.", "R28 READ 2026-12-05 from the GN 605A PDF itself (data/source_documents/labour/gn605a_2025_kazi_go_tz_official.pdf, Second Schedule): all NINE figures of the first draft matched the Order (the industrial-sector 200,000 = item 13 was then dropped for length, so the text carries eight) (175,000 = 1(a); 375,000 = 5(a); 195,000 = 5(c), which groups bars and restaurants with one- and two-star hotels and lodgings, so the wording was widened from 'hotel bars'; 695,000 = 10(a); 733,000 = 12(b)(i); 515,000 = 9(a); 644,000 = 3(b); 200,000 = 13; 765,900 = 7(a)). FOUNDER 2026-12-06: the locked fact now carries verified_by from this read, the Order as its source and the item 5(c) wording; NO card is pinned to this fact (cards 018/019 pin other facts; my earlier 'pinned by a card' was wrong), so no card needs re-approval; this statement still needs the founder's approval of its new text"),
    "OSHA_penalties": ("Kutosajili mahali pa kazi au kutopata leseni ya utii ya OSHA: faini ya TZS 1,000,000 hadi TZS 5,000,000 AU kifungo hadi miezi 12 AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa siku.", "APPROVED by the founder 2026-12-06 on s.17(6) of the TanzLII consolidation eng@2023-12-31 of Cap. 297 (founder copy 2026-12-06; includes Act No. 4 of 2017 s.40 and Act No. 5 of 2022 s.91). Wording: 'hadi TZS 100,000 kwa siku' (the text says up to; the draft said a flat amount). The Act number is not carried."),
    "VAT_withholding_base_disputed": ("Msingi wa VAT ya zuio ni thamani ya mauzo isiyojumuisha VAT: wakala hukata asilimia 3 (bidhaa) au asilimia 6 (huduma), na muuzaji hupokea asilimia 15 au 12 ya VAT ya asilimia 18.", "the fact's 'dispute resolved' history is not carried"),
    "NSSF_split_triggers": ("Jumla ya NSSF ni asilimia 20 ya mshahara ghafi; mgao wa kawaida ni asilimia 10 mwajiri na asilimia 10 mwajiriwa. Mwajiri anaweza kuchagua kuchangia zaidi, mfano asilimia 15 na mwajiriwa asilimia 5, au asilimia 20 yote; jumla haibadiliki.", "section numbers not carried (R44)"),
    "BRELA_fees_hedge": ("Ada za BRELA hubadilika mara kwa mara kwa amri ya waziri, kwa hiyo kiasi cha sasa kinapaswa kuangaliwa kwenye tovuti ya BRELA kabla ya kulipa.", "a HEDGE fact by design: no figure"),
    "vat_withholding_certificate_timing": ("Cheti cha VAT ya zuio kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango cha zuio na kiasi kilichozuiwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.", "R37 2026-12-05 (advisor, LIVE ERROR): the earlier text sent the withheld amount to the 20th; Finance Act 2026 s.95 made it within ten days after the end of each tax period from 1 July 2026 (same figure as approved batch-1 item 41); the 10 and the date trace to vat_withholding_remittance_deadline. The statement text CHANGED, so it needs a fresh approval; the served index row 80 carries the old text until the next R15 regen", ['vat_withholding_remittance_deadline']),
    "brela_partnership_registration": ("Ushirikiano wa kibiashara husajiliwa BRELA kama jina la biashara au kama ushirikiano wenye ukomo; nyaraka na ada zinategemea utaratibu wa sasa wa BRELA.", "REWRITTEN 2026-12-06 (founder): the document list is dropped (unverifiable, BRELA practice); a pointer only. Resent for approval."),
    "brela_business_structures": ("BRELA husajili biashara katika aina tatu za kisheria: mmiliki mmoja na ushirikiano (kama jina la biashara), na kampuni yenye dhima ndogo (chini ya Sheria ya Makampuni). Uchaguzi hutegemea muundo wa kisheria na dhima unayotaka.", "the Act chapter numbers are not carried (R44)"),
    "osha_licence_renewal_frequency": ("Leseni ya utii ya OSHA hutolewa kila baada ya miezi 12, kwa hiyo mwajiri anaihuisha kila mwaka.", "APPROVED by the founder 2026-12-06 on s.17(3) of the TanzLII consolidation eng@2023-12-31 of Cap. 297 (founder copy 2026-12-06; includes Act No. 4 of 2017 s.40 and Act No. 5 of 2022 s.91): the compliance licence is issued every twelve months."),
    "nssf_employer_registration_deadline": ("Kila mwajiri anayechangia NSSF anasajiliwa ndani ya mwezi mmoja baada ya kuwa mwajiri mchangiaji.", "section number not carried"),
    "efd_approved_supplier_verification": ("Ili kujua kama msambazaji wa EFD ameidhinishwa, angalia orodha ya wasambazaji walioidhinishwa kwenye tovuti ya TRA. Nunua mashine kutoka kwa wauzaji walioidhinishwa tu; ukinunua kwa asiyeidhinishwa, TRA inaweza kutoiwasha mashine.", "the page address is not carried"),
    "OSHA_annual_inspection": ("OSHA hufanya ukaguzi wa lazima mara moja kwa mwaka katika maeneo yote ya kazi Tanzania.", "from the Swahili index row"),
    "OSHA_safety_officer_threshold": ("Mwajiri halazimiki kumwajiri afisa maalum wa usalama. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao; kiwandani ni mwakilishi 1 kwa kila wafanyakazi 50, dukani au ofisini 1 kwa kila 100. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi.", "APPROVED by the founder 2026-12-06 on the Act text. Source: OSH Act No.5 of 2003 text read in full by the advisor 2026-12-06 (policyvault.africa TZA692.pdf); TanzLII shows it as the 11 Apr 2003 to 30 Jun 2017 version, so the 2017 amendment (Cap.297) was checked against the current consolidation eng@2023-12-31 (founder copy 2026-12-06): RESOLVED. s.2(1), s.16, s.17(3), s.11(1),(4), s.13(4) as stated in the fact."),
    "BRELA_COSOTA_split": ("BRELA husimamia alama za biashara, hataza na miundo ya viwanda; COSOTA husimamia hakimiliki na haki jirani.", "the fact's 'there is no body called ORT' is a rebuttal and is not carried"),
    "SDL_source_law": ("SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya mwezi ikijumuisha posho, kwa waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara; hukusanywa na TRA.", "the Act name, section and the earlier 4% are not carried"),
    "VAT_zero_rated_vs_exempt_input_VAT": ("Anayeuza bidhaa za zero-rated (kiwango 0%) anaweza kudai VAT ya manunuzi (input VAT); anayeuza bidhaa zilizosamehewa (exempt) hawezi.", "from the Swahili index row"),
    "gn487a_mgeni_cap357_definition": ("GN 487A hufafanua asiye raia kwa kutumia Sheria ya Uraia wa Tanzania: raia kwa kuzaliwa, kwa ukoo au kwa kujiandikisha hahesabiwi kuwa asiye raia. Hali ya mwenye uraia pacha inahitaji kuthibitishwa na wakili wa uhamiaji.", "the chapter number is not carried (R44)"),
    "gn487a_msaidizi_definition": ("Msaidizi chini ya GN 487A ni raia wa Tanzania anayemsaidia mgeni kufanya shughuli yoyote kati ya 15 zilizokatazwa, kwa mfano kwa kukopesha jina, leseni au utambulisho wake; adhabu ni faini ya TZS 5,000,000 AU kifungo kisichozidi miezi 3, na msaidizi na mgeni wote wanaadhibiwa.", ""),
    "gn487a_marriage_no_exemption": ("Kuoa au kuolewa na raia wa Tanzania hakukupi msamaha wa GN 487A wala uraia; mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.", "from the Swahili index row"),
    "vat_withholding_buyer_remits_directly": ("Wakala wa kuzuia VAT (mnunuzi anayehitimu) huwasilisha VAT ya zuio moja kwa moja kwa Kamishna Mkuu wa TRA, si kupitia ritani ya VAT ya muuzaji; muuzaji hupokea cheti cha zuio na kukitumia kama kodi ya mauzo iliyozuiwa kwenye ritani yake.", ""),
    "efd_tra_closure_authority": ("Ukikosa kutoa risiti ya EFD, TRA inaweza kutoa onyo la maandishi, kutoza faini, kusimamisha kifaa au leseni ya EFD, na kufunga eneo la biashara kwa anayeshindwa mara kwa mara.", "from the Swahili index row; the fact has no status field (R29)"),
    "sdl_payment_deadline": ("SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.", "from the Swahili index row"),
    "company_name_maintenance_fee": ("Ada ya utunzaji wa jina la kampuni ni TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026).", "RE-CHECKED 2026-12-05 against the LIVE BRELA fee page (capture brela_ada_kampuni_20261205T193934Z.html, item 3, label 'utunzaji' = maintenance, now used instead of 'kuhifadhi'); HIGH churn, approval expires after 30 days; effective date unknown (CLAUDE.md Section 11). RESOLVED 2026-12-07 (advisor, founder): the fact and its key are RENAMED company_name_maintenance_fee (they said 'reservation'); the statement already used the page's own word 'utunzaji', so its text is unchanged and it is resent for approval. History of the hold: RE-READ 2026-12-07T22:03Z (live page, sha256 5f2fc411..., byte-identical to the 2026-12-05 capture): item 3 reads 'Ada ya utunzaji wa Jina la Kampuni 50,000/=' and nothing on the page says reservation (kuhifadhi) or whether it recurs. The statement uses the page's own label and is NOT changed; the FACT's meaning ('reservation', also the key and the served row 224-index text) is unsupported and is queued for correction (docs/regen_pending.md, docs/r28_queue.md). NOT approved; resent"),
    "company_name_change_fee": ("Ada ya kubadilisha jina la kampuni ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).", "RE-CHECKED 2026-12-05 against the live BRELA fee page (item 4); HIGH churn, approval expires after 30 days"),
    "late_filing_penalty_monthly_fee": ("Ukichelewa kuwasilisha ritani ya mwaka ya kampuni BRELA, faini ni TZS 2,500 kwa kila mwezi wa kuchelewa (jedwali la ada la BRELA, 5 Desemba 2026).", "RE-CHECKED 2026-12-05 against the live BRELA fee page (item 6, per month or part month); HIGH churn, approval expires after 30 days"),
    "annual_return_filing_fee": ("Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA kila mwaka ni TZS 22,000 (jedwali la ada la BRELA, 5 Desemba 2026).", "RE-CHECKED 2026-12-05 against the live BRELA fee page (item 7); HIGH churn, approval expires after 30 days"),
    "certified_copy_agreement_law_constitution_fee": ("Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni TZS 2,000,000 (jedwali la ada la BRELA, 5 Desemba 2026).", "RE-CHECKED 2026-12-05 against the live BRELA fee page (item 15(i)); the superseded USD 750 is NOT carried (history / R2); fee schedule item numbers move, so the item number is not carried; HIGH churn, approval expires after 30 days"),
    "act_section_12": ("Kampuni za nje zinazofanya biashara Tanzania zinasimamiwa na sehemu ya Sheria ya Makampuni inayohusu kampuni zilizosajiliwa nje ya Tanzania; hii inajumuisha wajibu wa kuwasilisha nyaraka na mizania kwa Msajili na faini za kuchelewa kuwasilisha.", "Part and section numbers are not carried (R44); the fact exists to disambiguate the Part number"),
}

BATCH_03 = {
    "paye_personal_relief": ("Tanzania haina punguzo la kibinafsi la PAYE; kiasi cha kwanza cha mshahara cha TZS 270,000 kwa mwezi kiko kwenye kiwango cha sifuri, yaani hakitozwi kodi.", "APPROVED by the founder 2026-12-06 (batch 3). the fact's TZS 26,000 / 27,000 rebuttal is not carried (R2)"),
    "sdl_rate": ("SDL ni asilimia 3.5 ya jumla ya mishahara ghafi ya wafanyakazi kwa mwezi, pamoja na posho.", "APPROVED by the founder 2026-12-06 (batch 3). the fact's 'si asilimia 4, si asilimia 2' is not carried (R2)"),
    "sdl_threshold": ("SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi; mwajiri mwenye wafanyakazi 10 hasa analipa.", "APPROVED by the founder 2026-12-06 (batch 3). the fact's 'si 11, si 4' is not carried"),
    "sdl_payer": ("SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.", "APPROVED by the founder 2026-12-06 (batch 3)."),
    "nssf_employer_rate": ("Mwajiri anachangia NSSF asilimia 10 ya mshahara ghafi wa mfanyakazi, kutoka pesa zake mwenyewe; haikatwi kwenye mshahara wa mfanyakazi. Mfanyakazi huchangia asilimia 10 yake tofauti.", "APPROVED by the founder 2026-12-06 (batch 3). the website remark is not carried"),
    "nssf_total_rate": ("Michango ya NSSF kwa jumla ni asilimia 20 ya mshahara: asilimia 10 ya mwajiri na asilimia 10 ya mfanyakazi.", "APPROVED by the founder 2026-12-06 (batch 3)."),
    "nssf_penalty": ("Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.", "APPROVED by the founder 2026-12-06 (batch 3). fact: 5% per month of unpaid contributions; nssf_payment_deadline adds 'or part of a month'"),
    "nssf_payment_deadline": ("Michango ya NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara; ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.", "APPROVED by the founder 2026-12-06 (batch 3). the fact's 'si tarehe 10' rebuttal is not carried"),
    "vat_standard_rate": ("Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia 18.", "APPROVED by the founder 2026-12-06 (batch 3). the 16% e-payment exception is in vat_reduced_rates (batch 1)"),
    "vat_registration_threshold": ("Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12 au TZS 100,000,000 kwa miezi 6.", "APPROVED by the founder 2026-12-06 (batch 3)."),
    "vat_registration_threshold_annual": ("Mauzo ya TZS 200,000,000 kwa miezi 12 yanakulazimisha kusajili VAT.", "APPROVED by the founder 2026-12-06 (batch 3)."),
    "vat_registration_threshold_six_months": ("Mauzo ya TZS 100,000,000 kwa miezi 6 yanakulazimisha kusajili VAT.", "APPROVED by the founder 2026-12-06 (batch 3)."),
    "vat_return_submission_deadline": ("Ritani ya VAT ya mauzo ya ndani inawasilishwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, siku ile ile VAT inapolipwa.", "APPROVED by the founder 2026-12-06 (batch 3). fact status field absent: R29, its verified_by is the evidence"),
    "gn605a_effective_date": ("Amri ya GN 605A ya kima cha chini cha mshahara kwa sekta binafsi ilianza kutumika tarehe 1 Januari 2026.", "APPROVED by the founder 2026-12-06 (batch 3)."),
}

# BATCH 04 (drafted 2026-12-06, NOT approved, for the advisor). Eleven facts chosen because their sources were verified recently AND the sections they rest on are not amended by Finance Act 2025 or 2026 (R28, read from the cached official PDFs, editions asserted): ITA ss.7, 104, 109; TAA ss.22 (FA2026 s.72 applied), 43; VAT Act ss.87-88; VETA s.14; the WCF items rest on GN 185/2016 and the WCF contribution page (no Finance Act touches them). Left out on purpose: VAT credit-sale timing (VAT s.70 amended by FA2025) and passenger-vehicle input VAT (s.72 amended by FA2025), individual return (ITA s.117 amended by FA2025, s.118 by FA2026), director-fee WHT (ITA First Schedule: read incomplete), ELRA items (not yet read against the Labour Laws (Amendments) Act 4 of 2025).
BATCH_04 = {
    "paye_remittance_deadline": ("Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata.", "ITA s.109(1) read with s.104; FA2025/FA2026 do not amend either."),
    "paye_base_employment_income": ("PAYE inakatwa kwenye mapato yote ya ajira: mshahara, bonasi, kamisheni, posho za safari, malazi na burudani, na faida zisizo za fedha zilizokokotolewa kisheria, si mshahara wa msingi pekee. Posho inayorudisha gharama tu haihesabiwi.", "ITA s.7(2)-(3), s.104(1); not amended by FA2025/FA2026."),
    "sdl_base_includes_allowances": ("Msingi wa SDL ni jumla ya mishahara ghafi ya mwezi ya wafanyakazi wote, ikijumuisha posho zote (safari, malazi, burudani), bonasi na kamisheni.", "VETA Act s.14(2)-(3); FA2026 amends VETA s.19 only."),
    "sdl_deemed_month_of_payment": ("SDL inahesabiwa kwa mwezi ambao malipo yamelipwa, hata kama ni ya kazi ya mwezi mwingine; SDL ya Januari ni ya malipo yaliyolipwa Januari.", "VETA Act s.14(2)-(3); as above."),
    "tin_apply_deadline": ("TIN inaombwa kwa TRA ndani ya siku 15 tangu mtu aanze ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi, akiwa na ushahidi wa utambulisho.", "TAA s.22(1) as substituted by Finance Act 2026 s.72, in operation 1 July 2026 (already read 2026-12-04)."),
    "record_keeping_period": ("Rekodi za biashara zihifadhiwe kwa miaka 5 tangu tarehe husika, ndani ya Tanzania: kodi ya mapato ni mwisho wa mwaka wa mapato, VAT ni mwisho wa kipindi cha kodi. Muda ni mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho.", "TAA s.43(1),(3),(4),(6); FA2025 amends TAA ss.11,23,42,54,62,63,75,90 and FA2026 ss.22,54,62,67,73,90,95: not s.43."),
    "vat_refund_deadline": ("Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi, au baada ya malipo ya ziada kufanywa. Kamishna ana siku 90 kutoa uamuzi kwa maandishi.", "VAT Act s.87(1), s.88; FA2025 amends VAT ss.2,5,29,46,51,56,57,70,71,72 and FA2026 ss.5,6,11,51,71: not ss.87-88."),
    "wcf_new_employer_registration": ("Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1.", "GN 185/2016 reg.9(1); a Regulation, no Finance Act amends it."),
    "wcf_accident_reporting_deadline": ("Mwajiri anaijulisha WCF kuhusu ajali ndani ya siku 7 tangu apokee taarifa ya ajali au ajue kuwa imetokea; mfanyakazi anamjulisha mwajiri ndani ya siku 2 za kazi.", "Stricter deadline rule: Act s.34(1) says seven days, GN 185/2016 reg.15 says seven working days; the statement uses siku 7 (CLAUDE.md R2 amendment 2026-12-04)."),
    "wcf_contribution_base": ("WCF inakokotolewa kwa asilimia 0.5 ya mapato ghafi ya kila mwezi ya wafanyakazi, yanayojumuisha mshahara wa msingi na posho zisizobadilika zinazolipwa kila mwezi pamoja nao. Mwajiri analipa, hamkati mfanyakazi.", "WCF contribution page (captured 2026-11-24, re-read 2026-12-04); rate 0.5% is a locked fact. Check: the rate and base come from one fact (wcf_contribution_base) and wcf_rate_0_5_percent_confirmed."),
    "severance_pay_income_tax": ("Malipo ya kuachishwa kazi ni mapato ya ajira: yanaingia kwenye mapato yako na PAYE hukokotolewa kwa viwango vya kawaida vya mshahara kwa mkazi.", "ITA s.7(2)(e), s.7(4); not amended by FA2025/FA2026."),
}



# BATCH 05 (drafted 2026-12-06, NOT approved, for the advisor). Labour facts, screened against the Labour Laws (Amendments) Act 4 of 2025 (R.E.2019 numbering, as the Act uses it): annual leave s.31, hours s.19, particulars s.15 and
# notice s.41 / severance s.42 are NOT amended; maternity (s.33, adds (8) premature birth), paternity (s.34(1)(a)) and unfair-termination compensation (s.40(1)(c)) ARE amended and the three facts already carry the amendment and cite it.
# Statements name the Act, never a section of a consolidated Act (R44).
BATCH_05 = {
    "annual_leave_days": ("Likizo ya mwaka ni angalau siku 28 mfululizo kwa kila mzunguko wa likizo, na mfanyakazi analipwa mshahara wake.", "ELRA s.31 (R.E.2019), not amended by Act 4/2025."),
    "termination_notice_period": ("Notisi ya kuacha au kuachishwa kazi ni siku 7 katika mwezi wa kwanza; baada ya hapo ni siku 4 kwa mfanyakazi wa kila siku au kila wiki, na siku 28 kwa mfanyakazi wa kila mwezi.", "ELRA s.41 (R.E.2019); Act 4/2025 adds s.41A (remedy for breach of a fixed-term contract) and does not amend s.41."),
    "severance_pay": ("Mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, kwa anayekataa kazi mbadala bila sababu, wala kwa aliyestaafu au mkataba kuisha.", "ELRA s.42 (R.E.2019), not amended by Act 4/2025."),
    "overtime_pay_rate": ("Overtime inalipwa angalau mara 1.5 ya mshahara wa msingi; ni kwa makubaliano tu na isizidi saa 50 kwa kila wiki 4.", "ELRA s.19(3),(5) (R.E.2019); Act 4/2025 amends s.4 (definition of basic wage: 'Sunday' becomes 'sunday, rest day') but not s.19."),
    "working_hours_limits": ("Saa za kazi kisheria ni siku 6 kwa wiki, saa 45 kwa wiki na saa 9 kwa siku; mwajiri hawezi kumlazimisha wala kumruhusu mfanyakazi afanye kazi zaidi ya saa 12 kwa siku kwa hali yoyote.", "ELRA s.19(1),(2),(4) (R.E.2019), not amended by Act 4/2025."),
    "employment_particulars_required": ("Mwajiri anampa mfanyakazi maelezo ya maandishi anapoanza kazi: jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, saa za kazi, malipo na faida.", "ELRA s.15(1) (R.E.2019), not amended by Act 4/2025 (s.14 contract types and s.16A are)."),
    "employment_particulars_keeping": ("Mwajiri anahifadhi maelezo ya maandishi ya ajira kwa miaka 5 baada ya mfanyakazi kuacha kazi; hayahitajiki kwa anayefanya kazi chini ya siku 6 kwa mwezi.", "ELRA s.15(2),(5),(6),(7) (R.E.2019), not amended by Act 4/2025."),
    "maternity_leave_days": ("Likizo ya uzazi ni siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; na siku 84 za ziada mtoto akifa ndani ya mwaka.", "ELRA s.33(1),(3),(6),(7) (R.E.2019); Act 4/2025 s.8 adds s.33(8) (premature birth) which is the next statement; the base days are unchanged."),
    "maternity_leave_premature_birth": ("Mtoto akizaliwa kabla ya wakati, mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo.", "Labour Laws (Amendments) Act 4 of 2025 s.8 (adds s.33(8) of Cap.366 R.E.2019), read from the National Assembly copy."),
    "paternity_leave_days": ("Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe, na siku 7 ikiwa mtoto amezaliwa kabla ya wakati (Sheria ya Marekebisho ya Sheria za Kazi, 2025). Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke au mume, mzazi, babu au bibi, mjukuu au ndugu.", "Founder 2026-12-06: cite ELRA s.34(1)(a),(b) (R.E.2019) AND the Labour Laws (Amendments) Act 2025 s.9 (premature birth: 7 days). The ELRA section number stays HERE in the metadata (R44: no consolidated-Act section number in the answer text); the amending Act is named in the text, as R44 allows."),
    "unfair_termination_compensation": ("Kuachishwa kazi isivyo haki: fidia ni miezi 6 hadi 12 kwa utaratibu usio sahihi, miezi 12 hadi 18 kwa sababu isiyo halali, miezi 12 hadi 20 kwa zote mbili, na miezi 12 hadi 24 kwa ubaguzi au unyanyasaji.", "ELRA s.40(1)(c) as substituted by Act 4/2025 s.12."),
    "domestic_worker_minimum_wage": ("Kima cha chini cha mshahara wa dada wa kazi kwa mwezi tangu 1 Januari 2026: TZS 328,000 akiajiriwa na mwanadiplomasia au mfanyabiashara mkubwa, TZS 265,000 na maafisa wenye stahili, TZS 160,000 asiyeishi nyumbani kwa mwajiri, TZS 80,000 kwa wengine wote.", "GN 605A Second Schedule item 4, read from the official PDF 2026-12-04 (card_019 R28)."),
    "gn605a_issuer": ("GN 605A ni Amri ya Kima cha Chini cha Mshahara kwa Sekta Binafsi ya 2025, iliyotolewa na Waziri anayehusika na masuala ya kazi chini ya Sheria ya Taasisi za Kazi tarehe 13 Oktoba 2025, na inaanza kutumika 1 Januari 2026.", "GN 605A, gazetted 13 Oct 2025, in force 1 Jan 2026 (official copy)."),
}


_SECTION = re.compile(r"\b(?:kifungu|vifungu|section|sec\.|s\.)\s*\d", re.I)
_AUTH = re.compile(r"thibitisha|\.go\.tz|\.or\.tz", re.I)
_REBUT = re.compile(r"\bsi\s+(?:TZS\s+|asilimia\s+)?\d|\bsi\s+sahihi\b|\bilikuwa\b|\bzamani\b|\bawali\b|ilibadilishwa|ilishusha|hakujawahi|\bsi\s+kweli\b", re.I)
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


BATCH_06 = {
    "vat_withholding_services": ("VAT ya zuio inazuiwa tu na wakala wa kuzuia. Kwa huduma ni asilimia 6 ya thamani ya mauzo isiyojumuisha VAT, tangu 1 Julai 2025; muuzaji hupokea asilimia 12 iliyobaki ya VAT ya asilimia 18.", "R28 2026-12-06: Finance Act 2026 s.91(a) (VAT Act s.5(5): goods 15% / services 12% to the supplier) restates the 12% and leaves the 6% withholding unchanged; s.91(b) adds the 3:2 mixed-supply rule (its own statement); s.95 moves the remittance to 10 days (its own statement). Same wording frame as the approved vat_withholding_goods."),
    "business_name_maintenance_fee": ("Ada ya uendeshaji wa jina la biashara ni TZS 5,000 kila mwaka; ada ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).", "RE-READ 2026-12-06 from the live BRELA business-name fee page (capture brela_ada_majina_20261206.html, sha256 16066ebe...): 'Ada ya maombi 15,000.00', 'Ada ya uendeshaji (inalipwa kila mwaka) 5,000.00'. Same regulator as the company-fee schedule that was replaced wholesale in 2026, so it is marked HIGH churn (approval expires after 30 days). Effective date unknown."),
    "company_director_minimum_age": ("Mkurugenzi wa kampuni lazima awe na umri wa miaka 18 au zaidi wakati wa kuteuliwa (Sheria ya Kampuni).", "R28 2026-12-06: Companies Act Cap.212 R.E.2023 text read (cached PDF, edition asserted): the minimum-age section reads 'a person shall not be capable of being appointed as a director ... if at the time of his appointment he had not attained the age of eighteen years' (amended by Act 5 of 2021); it has no further subsection narrowing the companies it covers. Neither Finance Act 2025 nor 2026 amends the Companies Act."),
    "risk_assessment_frequency": ("Tathmini ya hatari inahitajika kwa mahali pa kazi penye michakato, vifaa au kemikali hatari tu: angalau mara moja kwa mwaka, au mara nyingi zaidi inapohitajika, ikifanywa na mamlaka ya ukaguzi iliyoidhinishwa.", "OSH Act Cap.297 R.E.2023 s.60 (read 2026-09-01); not amended by Finance Act 2025 or 2026."),
    "paye_bands_monthly_2025_26": ("Viwango vya PAYE kwa mwezi kwa mkazi (vinavyotumika tangu tarehe 1 Julai 2021): mapato hadi TZS 270,000 ni sifuri; TZS 270,001 hadi 520,000: asilimia 8 ya kiasi kinachozidi TZS 270,000; TZS 520,001 hadi 760,000: TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000; TZS 760,001 hadi 1,000,000: TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000; zaidi ya TZS 1,000,000: TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000.", "REPLACED 2026-12-07 on the advisor's instruction with the approved card_004 text VERBATIM (card_004, founder-approved 2026-12-04, card_sha256 a34c3e66...; read from docs/answer_cards/batch_01.md). R28 2026-12-04: TRA 2025/26 guide + Income Tax Act First Schedule agree; Finance Act 2026 left the PAYE bands alone. The mechanical length check flags it (card text is longer than 360 chars): accepted, the advisor asked for the card text unchanged."),
    "wht_director_fees": ("Kodi ya zuio kwa ada za mkurugenzi asiye mfanyakazi wa muda wote ni asilimia 15, kiwango kimoja kwa mkazi na asiye mkazi.", "Income Tax Act Cap.332 R.E.2023 First Schedule para 4(a)(iii), read 2026-09-02; Finance Act 2025 amends para 4(c) only and Finance Act 2026 amends para 4(b) only (grep of both Acts 2026-12-06), so para 4(a) is unchanged."),
}


BATCH_07 = {
    "unpaid_contribution_penalty_rate": ("Adhabu ya kuchelewa kulipa michango ya NSSF ni asilimia 5 ya kiasi kisicholipwa.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.14(3) 'a sum equal to five per centum of the amount unpaid shall be added as penalty for each month'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "unpaid_contribution_penalty_frequency": ("Adhabu ya NSSF ya kuchelewa inaongezwa kwa kila mwezi, au sehemu ya mwezi, ambao mchango haujalipwa.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.14(3), the penalty runs 'for each month' of delay (a part of a month counts: the fact's own wording). Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "minimum_monthly_contributions_for_retirement_pension": ("Pensheni ya kustaafu ya NSSF inahitaji angalau michango 180 ya kila mwezi.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.25(b) 'not less than 180 monthly contributions have been paid'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "duration_of_maternity_cash_benefit": ("Mafao ya uzazi ya NSSF ya fedha hulipwa kwa kipindi cha wiki 12.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.47(a) 'cash benefit at the rate of 100 per centum of the average daily earnings for a period of twelve weeks'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "maternity_cash_benefit_rate": ("Mafao ya uzazi ya NSSF ya fedha ni asilimia 100 ya wastani wa mapato ya kila siku.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.47(a): the base is the AVERAGE DAILY EARNINGS, not 'mshahara' as the served row says; the statement uses the Act's base. The served row (`maternity_cash_benefit_rate`: 'analipwa 100% ya mshahara') should be reworded in the next regen. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "employer_notification_deadline_before_retirement": ("Mwajiri anapaswa kuijulisha NSSF kwa maandishi tarehe ya kustaafu ya mfanyakazi wake ndani ya miezi 6 kabla ya tarehe hiyo.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.51(1) 'within six months before the date of retirement of his employee, notify the Fund in writing'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "fund_payment_deadline_after_retirement_notification": ("NSSF inapaswa kumlipa mwanachama mafao ya pensheni ya kustaafu ndani ya siku 60 baada ya tarehe ya kustaafu.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.51(2) 'within sixty days following the date of retirement, pay to the member the due retirement pension benefits'. The s.51(3) interest limb (late payment by the Fund) is NOT stated: the fact's own status says it is not yet read. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "pensionable_age": ("Umri wa pensheni wa NSSF ni miaka 60.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.3 definition 'pensionable age means the age of sixty years'. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "fine_limit": ("Kosa la NSSF linaweza kuadhibiwa kwa faini isiyozidi TZS 10,000,000, au kifungo kisichozidi miaka miwili, au vyote viwili.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.76(1) 'a fine not exceeding ten million shillings or to imprisonment for a term not exceeding two years or to both' (R.E.2023; the superseded R.E.2015 s.72 said one hundred thousand shillings: the renumbering trap, Section 4). Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "imprisonment_term_limit": ("Kifungo cha kosa la NSSF ni hadi miaka miwili; faini ni hadi TZS 10,000,000, na mahakama inaweza kutoa vyote viwili.", "R28 2026-12-07: NSSF Act Cap.50 R.E.2023 (edition asserted, nssf/nssf_act_cap50_re2023.pdf) read directly: s.76(1), the same sentence as fine_limit. Neither Finance Act 2025 nor 2026 amends the NSSF Act (act-level screen, docs/decisions/2026-12-07_finance_act_screen_and_batch07_triage.md)."),
    "medicines_vat_exempt": ("Dawa muhimu za binadamu na mifugo, vifaa tiba na vifungashio vilivyoidhinishwa na Waziri vimesamehewa VAT, kwa hiyo hazitozwi VAT.", "R28 2026-11-24 (the fact's own read) and RE-READ 2026-12-07: VAT Act Cap.148 R.E.2023 Schedule Part I, the medicine item: 'Essential Human and veterinary medicine, drugs, medical equipment and packaging material which have been approved by the responsible Minister' (packaging must be specifically designed for pharmaceutical products). Finance Acts 2024, 2025 and 2026 VAT Parts read in full 2026-12-07: none amends that item or the health-care item (FA2025 renumbers the Schedule items, so no item number is carried)."),
    "medical_services_vat_exempt": ("Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa, au chini ya usimamizi wake.", "R28 2026-11-24 (the fact's own read) and RE-READ 2026-12-07: VAT Act Cap.148 R.E.2023 Schedule Part I, the health-care item: services provided '(a) by or in an institution approved ... by the Government; and (b) by, or under the supervision and control of, a person who is registered as being qualified ...'. Both limbs joined by 'and'. No Finance Act 2024-2026 VAT amendment touches it (read in full 2026-12-07)."),
    "sdl_exemption_categories": ("SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, Umoja wa Mataifa, taasisi za kimataifa za misaada, mashirika ya hisani, shule na vyuo vilivyosajiliwa, halmashauri, wanafunzi wa mafunzo wa TaESA na vibarua wa mamlaka ya maji katika miradi ya maji; taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu; na mashamba kwa wafanyakazi wa kilimo tu, bila mameneja wala usindikaji wa mazao. Waziri wa Fedha anaweza kusamehe zaidi kwa amri ya Gazeti.", "R28 2026-12-07: Vocational Education and Training Act Cap.82 R.E.2023 (edition asserted, tra/veta_act_cap82_re2023.pdf) s.19(1)(a)-(j) and (3) read directly: government department or public institution wholly financed by the Government; diplomatic missions; the UN; international and foreign aid or technical-assistance institutions; religious institutions whose employees are SOLELY employed to administer places of worship, give religious instruction or administer religion, or provide public health; charitable organisations (s.19(2) definition); registered educational institutions; local government authority; TaESA intern students; farm employers whose employees are directly and solely engaged in farming (not management or processing); Finance Act 2024 s.112 adds (k), the water supply and sanitation authority on payment to casual labourers in water projects (already in the fact). (3) the Minister for Finance may exempt by order in the Gazette. The statement is long (the mechanical length flag): the conditions on religious bodies and farms are the point of the fact, and dropping them would answer 'does a church pay SDL?' wrongly."),
}


def nums(s):
    return {n.replace(",", "").rstrip(".") for n in _NUM.findall(s or "")}


def parts(item):
    """An item is (statement, note) or (statement, note, [extra fact keys whose text the figures may also trace to])."""
    return item[0], item[1], (item[2] if len(item) > 2 else [])


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def approvals():
    path = os.path.join(REPO, "docs", "answer_statements", "approvals.json")
    return json.load(io.open(path, encoding="utf-8")) if os.path.exists(path) else {}


# HIGH-churn statements (a regulator's fee schedule that is replaced without notice): an approval EXPIRES after 30 days and the statement must be re-checked and re-approved (founder, 2026-12-05; R35: a hold with no expiry lapses).
CHURN_HIGH = {"business_name_maintenance_fee", "company_name_maintenance_fee", "company_name_change_fee", "late_filing_penalty_monthly_fee", "annual_return_filing_fee", "certified_copy_agreement_law_constitution_fee"}
CHURN_EXPIRY_DAYS = 30


def approval_state(batch, key, stmt, today=None):
    """'APPROVED' only when a founder record exists for this key AND its sha256 equals the CURRENT text; 'VOID' when the text moved after approval; else 'not approved'."""
    rec = approvals().get(batch, {}).get(key)
    if not rec:
        return "not approved"
    if rec.get("text_sha256") != sha(stmt):
        return "VOID (text changed after approval)"
    if key in CHURN_HIGH:
        import datetime
        age = ((today or datetime.date.today()) - datetime.date.fromisoformat(rec["date"])).days
        if age > CHURN_EXPIRY_DAYS:
            return f"EXPIRED (high churn: approved {rec['date']}, re-check and re-approve)"
    return "APPROVED"


def approved_keys(batches=None):
    """The keys with a CURRENT approval across batches: the number the hard gate counts (N/224)."""
    out = set()
    for b, items in (batches or {"01": BATCH_01, "02": BATCH_02, "03": BATCH_03, "04": BATCH_04, "05": BATCH_05, "06": BATCH_06, "07": BATCH_07}).items():
        for k, it in items.items():
            if approval_state(b, k, parts(it)[0]) == "APPROVED":
                out.add(k)
    return out


def checks(key, stmt, extra=()):
    flags = []
    pool = nums(ROW.get(key, "")) | nums(" ".join(str(FACTS.get(key, {}).get(k) or "") for k in ("fact", "correct_value")))
    for ek in extra:
        pool |= nums(ROW.get(ek, "")) | nums(" ".join(str(FACTS.get(ek, {}).get(k) or "") for k in ("fact", "correct_value")))
    # A YEAR (not a figure) may also trace to the fact's own verified_by, which records the effective-from label the sources support (e.g. 'in effect since 1 July 2021'); editing the fact's value to carry it would void its card pin.
    for ek in (key, *extra):
        pool |= set(re.findall(r"\b(?:19|20)\d\d\b", str(FACTS.get(ek, {}).get("verified_by") or "")))
    untraced = sorted(nums(re.sub(r"\(jedwali la ada la BRELA, [^)]*\)", "", stmt)) - pool)   # the capture date of a BRELA fee statement is a citation, not a figure
    if untraced:
        flags.append("UNTRACED FIGURES " + ",".join(untraced))
    if _SECTION.search(stmt):
        flags.append("section number")
    if _AUTH.search(stmt):
        flags.append("authority line")
    if _REBUT.search(stmt):
        flags.append("rebuttal/history")
    if len(stmt) > 360:
        flags.append(f"long ({len(stmt)} chars)")
    m = _NUM.search(stmt)
    if m and m.start() > 110:
        flags.append("figure not near the front")
    return flags


def render(batch, items):
    states = {k: approval_state(batch, k, parts(it)[0]) for k, it in items.items()}
    n_app = sum(1 for v in states.values() if v == "APPROVED")
    out = [f"# Answer statements, batch {batch} ({len(items)} facts; {n_app} approved by the founder)", "",
           "One short Swahili statement per fact (WhatsApp length, figure first, no history, no section numbers, no authority line). Every figure is checked against the fact's served index row and its locked-fact text "
           "(`scripts/qwen17/answer_statements.py`). **A statement is used only when its approval record (docs/answer_statements/approvals.json, pinned to the exact text) is current.** "
           "Where a locked fact has no `status`, R29 applies: its `verified_by` is the evidence, shown below.", ""]
    bad = 0
    for n, (key, it) in enumerate(items.items(), 1):
        stmt, note, extra = parts(it)
        fx = FACTS.get(key, {})
        fl = checks(key, stmt, extra)
        bad += bool(fl)
        out += [f"### {n}. `{key}` ({T.topic_of(key)}) — **{states[key]}**", "",
                f"- **Fact (served index row):** {ROW[key][:520].replace(chr(10), ' ')}",
                f"- **Swahili statement:** {stmt}",
                f"- **Source:** {str(fx.get('primary_source'))[:230]} | status: {str(fx.get('status'))[:40]} | verified_by: {'yes' if str(fx.get('verified_by') or '').strip() else 'NO'}",
                f"- **Note:** {note or '-'}",
                f"- **Checks:** {'OK' if not fl else '; '.join(fl)}", ""]
        if states[key] != "APPROVED":
            out += ["APPROVED: &nbsp; CHANGES: &nbsp; REJECT:", ""]
    out.append(f"*Mechanical checks failing: {bad} of {len(items)}. Approved: {n_app} of {len(items)}.*")
    os.makedirs(os.path.join(REPO, "docs", "answer_statements"), exist_ok=True)
    io.open(os.path.join(REPO, "docs", "answer_statements", f"batch_{batch}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return bad


if __name__ == "__main__":
    b = sys.argv[1] if len(sys.argv) > 1 else "01"
    items = {"01": BATCH_01, "02": BATCH_02, "03": BATCH_03, "04": BATCH_04, "05": BATCH_05, "06": BATCH_06, "07": BATCH_07}[b]
    missing = [k for k in items if k not in ROW]
    assert not missing, missing
    bad = render(b, items)
    print(len(items), "statements,", bad, "failing mechanical checks,", len(approved_keys({b: items})), "approved")
