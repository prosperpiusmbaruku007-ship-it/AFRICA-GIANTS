# v21 G1: the 13 sourceable missing facts, for the founder's and advisor's read (T1, 2026-12-28)

**STATUS: G1 VERDICTS RECORDED (the founder's, with the advisor, 2026-12-28): 10 approved as written, 3 edited then approved, 0 rejected, 0 deferred.** Pinned by sha256 (text and asking wordings) in `docs/answer_statements/approvals.json` batch 25; decision record `docs/decisions/2026-12-28_v21_g1_verdicts.md`. Nothing here is in `locked_facts.json` or the served index: that is the batched regen, after the replay bars pass.

How each fact was made: the primary instrument was read (edition asserted from `data/source_documents/MANIFEST.json` by `assert_edition`), the fact was authored Swahili-first with the asker's words in the lead, no consolidated-Act section number in the text (R44), and every quote below is **machine-checked to be in its cached source** (`python scripts/v21_g1_facts.py verify`). The gate QUESTION for each row was used only to know which fact was missing; no gate gold and no live answer was read or copied.

**Grades.** **A** = the text is stated in the primary instrument. **B** = the text is a composite or an inference from the instrument's structure, or rests on a page whose edition is weak; the note says exactly what is inferred.

**Not authored (plan C1, G0 decision b), no change:** 126 (minimum_wage: TZS 500,000 public-sector minimum is not GN 605A: instrument not located (R4)); 142/143/155 (GN 487A enforcement exercise 11 Sep-8 Oct 2025: no Immigration Services notice located; practitioner alerts are eval-family sources); 223 (Tier 1B EAC Simplified Trade Regime: Tier 1B not opened (G0 decision b)).


---
## BATCH 1 of 2 (7 facts)

### 1. `vat_unregistered_cannot_charge_vat`  (topic vat, gate row 016, grade **B**)

**Approved text** (296 chars):

> Biashara isiyosajiliwa VAT inaweza kuweka VAT ya 18% kwenye risiti au ankara na kuikusanya kwa wateja? Hapana: VAT hutozwa na mtu aliyesajiliwa VAT, na ni mtu aliyesajiliwa pekee anayetoa risiti au ankara ya VAT. Ukifikia kizingiti cha usajili, omba usajili ndani ya siku 30 (Sheria ya VAT; TRA).

**Asking wordings** (retrieval text only, never served):
- naweza kuweka VAT kwenye invoice yangu bila kusajiliwa
- sijasajiliwa VAT, nikate VAT kwa mteja?
- duka langu halina VAT number, naweza kuandika VAT 18% kwenye risiti
- biashara ndogo isiyo na VAT inaruhusiwa kutoza wateja VAT
- kutoza VAT bila usajili

**Source lines quoted** (edition asserted):

- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, VAT Act R.E.2023 s.90(1) (bracket note [s. 86]):
  > A registered person who makes a taxable supply shall, no later than the day on which value added tax becomes payable on the supply under section 15, issue a serially numbered true and correct fiscal receipts
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.2 definition:
  > "taxable person" means a registered person or a person who is required to be registered for value added tax under this Act;
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.30(1) (bracket note [s. 29]):
  > A person who is required to be registered for value added tax shall within thirty days from the date of such requirement, make application for registration to the Commissioner General.
- `tra/tra_vat_sw.txt`, **UNDECLARED**, tra.go.tz VAT page (Swahili); edition UNDECLARED, so corroboration only (corroboration only):
  > Kodi ya Ongezeko la Thamani anatozwa mtu aliyesajiliwa kulipa Kodi ya Ongezeko la Thamani tu.

**Note:** GRADE B. The Act has no clause that says in terms 'an unregistered person shall not charge VAT'; the answer rests on TRA's own sentence (VAT is charged to the person registered for VAT only, corroboration, undeclared edition) and on the Act's structure (only a registered person issues the VAT invoice/fiscal receipt; a person who IS required to register is already a 'taxable person'). I searched the VAT Act and the Tax Administration Act for an offence of charging VAT while unregistered and found none, so the fact states NO penalty. The text deliberately says 'aliyesajiliwa', and the 30-day line covers the person who has reached the threshold. Founder: is 'Hapana' acceptable on this basis?

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 2. `vat_output_tax_meaning`  (topic vat, gate row 023, grade **A**)

**Approved text** (298 chars):

> VAT ya matokeo (output VAT) ni nini? Ni VAT unayotakiwa kulipa kwa mauzo ya kodi uliyoyafanya (pamoja na huduma za nje ulizoagiza). VAT ya pembejeo (input VAT) ni VAT uliyotozwa kwa manunuzi yako. VAT unayolipa TRA kwa kipindi ni VAT ya matokeo ukitoa VAT ya pembejeo inayoruhusiwa (Sheria ya VAT).

**Asking wordings** (retrieval text only, never served):
- output VAT maana yake nini
- VAT ya mauzo na VAT ya manunuzi ni nini
- output tax na input tax tofauti yake
- VAT ninayolipa TRA inahesabiwaje
- VAT ya matokeo ni ipi

**Source lines quoted** (edition asserted):

- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.2 definition:
  > "output tax" in relation to a taxable person, means value added tax payable by the person in respect of- (a) a taxable supply made; and (b) a taxable supply of imported services acquired;
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.2 definition:
  > "input tax" in relation to a taxable person, means- (a) value added tax imposed on a taxable supply made to the person, including value added tax payable by the person on a taxable supply of imported services;
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.71(1)(a)-(b) (bracket note [s. 66]); FA2025 s.132 and FA2026 s.95 amend other limbs of s.71 only:
  > The net amount of value added tax payable by a taxable person in relation to a tax period shall be calculated by- (a) adding all output tax that becomes payable by the person in that tax period; (b) subtracting all input tax credits allowed in that tax period;

**Note:** GRADE A. The fact says 'ukitoa VAT ya pembejeo inayoruhusiwa' and omits the s.71(1)(c) adjustments (Finance Act 2025 s.132 added advance VAT paid and VAT withheld) on purpose: this is the meaning of the term, not the return computation.

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 3. `vat_rolling_twelve_months_meaning`  (topic vat, gate row 024, grade **A**)

**Approved text** (296 chars):

> Kipindi cha miezi 12 kinachozunguka (rolling 12-month) katika kizingiti cha VAT ni nini? Kila mwezi, mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita hulinganishwa na kizingiti. Mauzo ni thamani ya mauzo yote ya shughuli yako ya kiuchumi, bila mauzo ya mali ya mtaji (Sheria ya VAT).

**Asking wordings** (retrieval text only, never served):
- rolling 12 months VAT maana yake nini
- miezi 12 ya kizingiti cha VAT inaanza lini
- mauzo ya mwaka kwa VAT yanahesabiwaje, januari hadi desemba?
- turnover ya VAT inajumuisha nini
- kizingiti cha VAT kinapimwa kila mwezi au mwishoni mwa mwaka

**Source lines quoted** (edition asserted):

- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.28(2)(a) (bracket note [s. 25]):
  > A person is required, in respect of any month, to be registered for value added tax from the first day of that month if- (a) the person's turnover is equal to or greater than the registration threshold in the period of twelve months ending at the end of the previous month;
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.28(5)(a):
  > For purposes of this Part, a person's turnover shall be the sum of- (a) total value of supplies made, or to be made, by the person in the course of an economic activity carried out during that period;
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.28(6)(b):
  > (b) the value of a sale of a capital asset of the person;

**Note:** GRADE A. 'Rolling' is not the Act's word; the Act says 'in respect of any month' and 'twelve months ending at the end of the previous month', which is what the text states. s.28(5)(b) (imported services) and the other s.28(6) exclusions are left out for length. No figure is stated (the TZS 200,000,000 threshold is served by rows 97 and 361). Overlaps row 361 (the trigger); this row is the definition of the term.

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 4. `vat_withholding_none_when_no_vat_charged`  (topic vat, gate row 375, grade **B**)

**Approved text** (315 chars):

> Msambazaji hajasajiliwa VAT na hatozi VAT; nizuie VAT (withholding) kiasi gani? Hakuna cha kuzuia. Kuzuia VAT hufanywa na wakala wa kuzuia kwenye mauzo yanayotozwa VAT ya kiwango cha kawaida, na ni sehemu ya VAT iliyomo kwenye bei; msambazaji asiyetoza VAT hana VAT ya kuzuiwa (Sheria ya VAT; Sheria ya Fedha 2025).

**Asking wordings** (retrieval text only, never served):
- supplier hana VAT, withholding VAT ni ngapi
- nimenunua kwa mtu asiye na EFD wala VAT, nizuie 3%?
- VAT withholding kwa msambazaji ambaye hajasajiliwa
- ankara bila VAT, naweza kuzuia VAT
- mnunuzi anazuia VAT kwa msambazaji asiyetoza VAT

**Source lines quoted** (edition asserted):

- `tra/finance_act_2025_no11.pdf`, **Finance Act 2025 (No. 11)**, Finance Act 2025 s.124, adding VAT Act s.5(5); FA2026 s.91 amends only the rates in it:
  > Where the supply that is taxable at a standard rate is made in Mainland Tanzania to a withholding agent, the rate shall be eighteen percent but the withholding agent shall be required to withhold
- `tra/finance_act_2025_no11.pdf`, **Finance Act 2025 (No. 11)**, Finance Act 2025 s.134, adding VAT Act s.90B(1)(b)(iv):
  > the total consideration payable for the supply and the amount of value added tax included in that consideration;
- `tra/finance_act_2025_no11.pdf`, **Finance Act 2025 (No. 11)**, Finance Act 2025 s.123(b): 'withholding agent' means ...:
  > (c) a registered person as may be appointed by the Commissioner General by notice;
- `tra/vat_act_cap148_re2023.pdf`, **R.E. 2023**, s.2 definition:
  > "taxable supply" means- (a) a supply, other than an exempt supply, that is made in Mainland Tanzania by a taxable person

**Note:** GRADE B. The Act never says in terms 'no VAT is withheld on a supply that carries none'. It follows from s.5(5) (the withholding is a split of the VAT on a supply 'taxable at a standard rate'), from the withholding certificate's contents (s.90B states 'the amount of value added tax included in that consideration' and the supplier's VAT registration number) and from 'withholding agent' (a body, not every buyer). The edge NOT covered, on purpose: a supplier who IS required to register but has not (a 'taxable person' who should be charging VAT): that is a TRA compliance matter. No rate is stated (the rates changed again in Finance Act 2026 s.91(a)). The row-by-row gate answer for this question was wrong in the live v1 system, which is why it is on the list. Founder: is the mechanism sentence enough, or should the fact only say 'Hakuna cha kuzuia'?

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 5. `efd_transmits_to_tra_automatically`  (topic efd, gate row 061, grade **A**)

**Approved text** (325 chars):

> Mashine ya EFD inatuma taarifa za mauzo TRA yenyewe? Ndiyo: EFD hutuma taarifa za miamala kwa mfumo wa TRA kiotomatiki, na mtumiaji lazima aiunganishe na mfumo. Wewe bado unatoa risiti kwa kila mauzo, unaiweka mashine mahali panapofikika, na ikiharibika au ukikosea unaripoti ndani ya saa 24 (TRA; Kanuni za Utawala wa Kodi).

**Asking wordings** (retrieval text only, never served):
- EFD inatuma data TRA moja kwa moja
- mashine ya risiti inapeleka mauzo yangu TRA
- TRA wanaona mauzo yangu ya EFD
- EFD ikiwa haina mtandao inatuma TRA
- nikitumia EFD nifanye nini zaidi ya kutoa risiti

**Source lines quoted** (edition asserted):

- `tra/tra_page_know-about-e-fiscal-devices-efd_20261207T124843Z.html`, **E-Fiscal Devices (EFD) page at 2026-12-07**, TRA E-Fiscal Devices page, 'WHY EFDs is Preferred?':
  > Transmits tax information to TRA system automatically
- `tra/tra_page_know-about-e-fiscal-devices-efd_20261207T124843Z.html`, **E-Fiscal Devices (EFD) page at 2026-12-07**, same page, NOTE:
  > You are obliged to issue receipt or invoice on each sale and notify any changes/malfunctioning of the machine to Commissioner within 24 hours.
- `tra/tra_page_efd-vfd-suppliers_20261207T124843Z.html`, **EFD/VFD Suppliers page at 2026-12-07**, TRA EFD/VFD Suppliers page, 'Obligation to Acquire and Use':
  > User shall make sure that the EFD/VFD is available any time in his business premises and easily seen or accessible.
- `tra/tra_page_efd-vfd-suppliers_20261207T124843Z.html`, **EFD/VFD Suppliers page at 2026-12-07**, same page:
  > Where a user mistakenly enters an erroneous data into his EFD or Where EFD fails to operate for any reasons, the user shall within a period of twenty-four hours, report the incidence to the approved supplier and the Commissioner General.
- `tra/gn352j_2025_tax_administration_general_amendment_regulations.pdf`, **GN No. 352J**, GN 352J of 2025 reg 6(b), substituting reg 35(2) of GN 101 of 2016:
  > Every user shall connect his fiscal device or any billing system to the system referred to under regulation 34(1), and ensure that all business transactions are electronically transmitted into the system through the fiscal device.

**Note:** GRADE A. R28 caught here: GN 101/2016 reg 35(2) was SUBSTITUTED by GN 352J of 2025 reg 6(b); the quote is the amended text, not the original in the cached GN 101 .doc. The text says 'EFD' for the device the Regulations now call a 'fiscal device' (GN 352J reg 2(a) renames it everywhere). No penalty or turnover figure is stated: TRA's EFD page prints a fine of 200 to 300 currency points while the Tax Administration Act (R.E.2023, s.97(1)) says 20% of the value or 100 currency points, a discrepancy this fact avoids by not stating either (it should be recorded separately). FOUNDER 2026-12-28: the fine discrepancy is recorded as a separate finding in docs/decisions/2026-12-28_v21_g1_verdicts.md.

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 6. `efd_how_tra_finds_non_issuers`  (topic efd, gate row 067, grade **B**)

**Approved text** (389 chars):

> TRA inagunduaje biashara isiyotoa risiti za EFD? Sheria inaipa TRA njia hizi: kupitia mfumo wake unaopokea na kufuatilia taarifa za mauzo za mashine zilizounganishwa; kupitia wanunuzi, ambao wanatakiwa kudai risiti na kuripoti wanapokataliwa; na maafisa wa TRA, wanaoruhusiwa kuingia kwenye mahali pa biashara bila taarifa ya awali na kukagua nyaraka na mali (Sheria ya Usimamizi wa Kodi).

**Asking wordings** (retrieval text only, never served):
- TRA wanajuaje mfanyabiashara hatoi risiti
- kama sitoi risiti TRA wanagundua vipi
- ukaguzi wa TRA wa risiti za EFD unafanyikaje
- mteja akikataliwa risiti afanye nini
- TRA wakija dukani bila taarifa

**Source lines quoted** (edition asserted):

- `tra/gn101_2016_tax_administration_general_regulations.doc`, **GN No. 101 of 2016**, GN 101 of 2016 reg 34(1) (term 'Electronic Fiscal Device' replaced by 'fiscal device' by GN 352J reg 2(a)):
  > The Commissioner General shall establish an Electronic Fiscal Device Management system for transmission, receipt, storage and monitoring of information relating to sales transactions done by users in the course of their daily business
- `tra/tax_administration_act_cap438_re2023.pdf`, **R.E. 2023**, Tax Administration Act R.E.2023 s.97(4) (bracket note [s. 86]):
  > A person who fails to demand or report a denial of issuance of a fiscal receipt upon payment or receipt of goods or service, commits an offence
- `tra/tax_administration_act_cap438_re2023.pdf`, **R.E. 2023**, s.51(1) (bracket note [s. 42]):
  > The Commissioner General shall, without a prior notice, be granted free access to any premises, documents, goods, vessels, vehicles, aircrafts or any other assets-
- `tra/tra_page_efd-vfd-suppliers_20261207T124843Z.html`, **EFD/VFD Suppliers page at 2026-12-07**, TRA EFD/VFD Suppliers page:
  > enabling of real-time monitoring of business transaction
- `tra/tra_page_know-about-e-fiscal-devices-efd_20261207T124843Z.html`, **E-Fiscal Devices (EFD) page at 2026-12-07**, TRA E-Fiscal Devices page footer slogan:
  > Whenever you buy, demand receipt

**Note:** GRADE B and the weakest of the 13. No TRA page or instrument says 'this is how TRA finds non-issuers', and the plan's 'four methods' has no source (it is NOT written). The text lists only three mechanisms that exist in the law, each with its own source line; none of them is presented as TRA's own list of detection methods. The device-monitoring limb only covers businesses that HAVE a connected device; for a business with none, the other two limbs are what remain. Founder: publish as 'what the law provides', defer, or skip? Defer or skip leaves eval_067-type questions on ABSTAIN-with-authority. FOUNDER EDIT 2026-12-28: the answer now opens 'Sheria inaipa TRA njia hizi:'; published as what the law provides.

**VERDICT:** EDIT, THEN APPROVE (founder (with the advisor), 2026-12-28)

**Founder's edit:** lead with 'Sheria inaipa TRA njia hizi:' so the text is not presented as TRA's own list of detection methods

**Text before the edit:**

> TRA inagunduaje biashara isiyotoa risiti za EFD? Kupitia mfumo wake unaopokea na kufuatilia taarifa za mauzo za mashine zilizounganishwa; kupitia wanunuzi, ambao wanatakiwa kudai risiti na kuripoti wanapokataliwa; na maafisa wa TRA, wanaoruhusiwa kuingia kwenye mahali pa biashara bila taarifa ya awali na kukagua nyaraka na mali (Sheria ya Usimamizi wa Kodi).

### 7. `brela_search_name_before_registering`  (topic company_registration, gate row 077, grade **B**)

**Approved text** (395 chars):

> Naweza kutafuta jina la biashara kwenye tovuti ya BRELA kabla ya kusajili, kuona kama limechukuliwa? Ndiyo, BRELA ina huduma ya kutafuta (Search) majina ya biashara na kampuni zilizosajiliwa kwenye mfumo wake wa mtandaoni. Matokeo yanaonyesha tu majina yaliyosajiliwa au kusasishwa kupitia mfumo, kwa hiyo jina lisilotokea bado linaweza kuwa limechukuliwa; BRELA huamua unapotuma maombi (BRELA).

**Asking wordings** (retrieval text only, never served):
- nitajuaje kama jina la biashara limeshachukuliwa
- kuangalia jina la kampuni BRELA kabla ya kusajili
- Nitajuaje kama jina la kampuni bado halijachukuliwa BRELA?
- jina nililopenda linapatikana? nitaangaliaje
- kuhakiki jina la biashara kabla ya kusajili

**Source lines quoted** (edition asserted):

- `brela/ors-home_20261215T110051Z.html`, **ors.brela.go.tz at 2026-12-15**, ORS front page (older system page):
  > Here you can search for a Registration number of a business name or Incorporation /Compliance numuber of a company, address and current status free of charge.
- `brela/ors-home_20261215T110051Z.html`, **ors.brela.go.tz at 2026-12-15**, same page:
  > Please note that only business names and companies that have registered or updated information via ORS will be presented in searh result
- `brela/bos-home_20261215T110049Z.html`, **bos.brela.go.tz at 2026-12-15**, BOS front page (the system BRELA's 2026-12-07 pages name):
  > Search & Information Access comprehensive extracts, certificates, and detailed reports for registered entities, trademarks, and more.
- `brela/brela_faq_official.pdf`, **BRELA 'Maswali yanayoulizwa mara kwa mara' booklet**, BRELA FAQ booklet, company names:
  > Unaweza kuhifadhi jina la Kampuni kwa kutuma maombi ya jina linalopendekezwa kupitia kwenye mfumo wa ORS na baada ya jina kukubaliwa

**Note:** GRADE B. The ORS page that carries 'Free search' is flagged in the manifest as the OLDER system page (BRELA's own 2026-12-07 page names bos.brela.go.tz as the system), and the BOS page lists 'Search & Information' without saying what it returns or whether it is free. So 'search exists' is read; 'search is free' is read from the older page; 'the search shows only names registered or updated via ORS' is BRELA's own caveat. I did NOT write that the search proves a name is available, and I did not write a fee. NEEDS A PERSON: log in to bos.brela.go.tz and confirm the current search (it is not reachable by curl). If it cannot be confirmed, delete the words 'Free search' ni bila malipo'. FOUNDER EDIT 2026-12-28: the 'Free search' clause is removed. The text says nothing about a fee. The asking wording 'BRELA name search ni bure' was replaced the same day, on the founder's instruction, by one that makes no price claim.

**VERDICT:** EDIT, THEN APPROVE (founder (with the advisor), 2026-12-28)

**Founder's edit:** drop the 'Free search' ni bila malipo clause; it may be restored only if the founder confirms on bos.brela.go.tz

**Text before the edit:**

> Naweza kutafuta jina la biashara kwenye tovuti ya BRELA kabla ya kusajili, kuona kama limechukuliwa? Ndiyo, BRELA ina huduma ya kutafuta (Search) majina ya biashara na kampuni zilizosajiliwa kwenye mfumo wake wa mtandaoni; 'Free search' ni bila malipo. Matokeo yanaonyesha tu majina yaliyosajiliwa au kusasishwa kupitia mfumo, kwa hiyo jina lisilotokea bado linaweza kuwa limechukuliwa; BRELA huamua unapotuma maombi (BRELA).


---
## BATCH 2 of 2 (6 facts)

### 8. `brela_what_is_brela`  (topic company_registration, gate row 080, grade **A**)

**Approved text** (379 chars):

> BRELA ni nini na kazi yake kuu ni ipi? BRELA ni Wakala wa Usajili wa Biashara na Leseni, wakala wa Serikali ulioanzishwa chini ya Sheria ya Wakala za Serikali Na. 30 ya 1997. Kazi yake kuu ni kusimamia shughuli za kibiashara kwa mujibu wa sheria: husajili kampuni, majina ya biashara, alama za biashara na huduma, hataza, na hutoa leseni za biashara kundi A na leseni za viwanda.

**Asking wordings** (retrieval text only, never served):
- BRELA ni taasisi gani
- BRELA wanafanya kazi gani
- BRELA inahusika na nini, usajili au kodi
- nani anasajili kampuni na majina ya biashara Tanzania
- BRELA ina maana gani

**Source lines quoted** (edition asserted):

- `brela/brela_faq_official.pdf`, **BRELA 'Maswali yanayoulizwa mara kwa mara' booklet**, BRELA FAQ booklet, Dibaji:
  > Wakala wa Usajili Wa Biashara na Leseni (BRELA) ilianzishwa chini ya Sheria ya Wakala za Serikali Na. 30 ya mwaka 1997
- `brela/brela_faq_official.pdf`, **BRELA 'Maswali yanayoulizwa mara kwa mara' booklet**, same:
  > Jukumu la msingi la BRELA ni kusimamia shughuli za kibiashara nchini kwa kuzingatia sheria na kanuni zilizopo kwa lengo la kuweka mazingira mazuri ya kibiashara.
- `brela/brela_services_registration-of-business-names_20261216T0118Z.html`, **registration-of-business-names at 2026-12-16**, brela.go.tz services menu, captured 2026-12-16:
  > Huduma zetu Usajili wa Makampuni Usajili wa Majina ya Biashara Usajili wa Alama za Biashara na Huduma Utoaji wa Hataza Leseni Utoaji wa Leseni za Biashara kundi A Utoaji wa Leseni za Viwanda

**Note:** GRADE A for the content, but the BOOKLET is undated (written after mid-2022) and the founding Act is cited by its number as the booklet does, not by a chapter number (the Executive Agencies Act is a consolidated Act and I have not read it). The 'founded 1999' date and the parent ministry are left out: the ministry's name has changed. The row exists because eval_080 ('BRELA ni nini') had no definitional row at all in the index.

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 9. `nssf_employer_registration_documents`  (topic nssf, gate row 104, grade **A**)

**Approved text** (354 chars):

> Mwajiri anahitaji nyaraka gani kusajiliwa NSSF? Unajaza fomu NSSF/R.1 na kuambatisha nakala ya cheti cha usajili au kuanzishwa (incorporation), cheti cha TIN, leseni ya biashara na cheti cha jina la biashara. Baada ya hapo unasajili kila mfanyakazi bila kuchelewa kwa kutoa taarifa zake kwa NSSF; usajili hufanyika kabla ya kuanza kulipa michango (NSSF).

**Asking wordings** (retrieval text only, never served):
- nasajili biashara yangu NSSF nahitaji karatasi gani
- fomu ya kusajili mwajiri NSSF
- NSSF R1 form inaambatana na nini
- documents za kusajili kampuni NSSF
- nisajili wafanyakazi NSSF baada ya kusajili mwajiri

**Source lines quoted** (edition asserted):

- `nssf/nssf_page_employers_20261228T1515Z.html`, **nssf.go.tz/pages/employers**, nssf.go.tz/pages/employers, fetched live 2026-12-28 (HTTP 200):
  > All contributing employers are registered by filling form NSSF/R.1. The NSSF/R1 form shall be attached with a copy of Certificate of incorporation/registration, TIN Certificate, Business license and Certificate of Business name.
- `nssf/nssf_act_cap50_re2023.pdf`, **R.E. 2023**, NSSF Act R.E.2023 s.11(6) (bracket note [s. 6]):
  > A contributing employer who registers or is registered under the provisions of this section shall, without delay, register as an insured person every person who is or who subsequently becomes an employee in his service, by notifying the Director General of the particulars of such employees as may be prescribed.
- `nssf/nssf_go_registration.html`, **nssf.go.tz registration overview**, nssf.go.tz registration overview (cached 2026-07-01; the live page returned HTTP 500 on 2026-12-28):
  > Registration of an employer and employees must be done first before payment of contributions begins and the activity is accomplished at NSSF field offices.

**Note:** GRADE A. This is the fetch the plan asked for (R30): the live /pages/employers page was fetched on 2026-12-28, hashed and declared in the manifest, and it carries the same sentence as the older archive copy. The page lists four documents with no 'or'; the text states them as the page does. 'Business license' is the page's word; I wrote 'leseni ya biashara'. The sibling live page /pages/registration returned HTTP 500 (not kept), so the 'before contributions' and 'field offices' limbs come from the cached 2026-07-01 capture; the 'field offices' limb is left OUT of the text on purpose (the capture may have been superseded by online registration).

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 10. `nssf_director_liability_unpaid_contributions`  (topic nssf, gate row 109, grade **A**)

**Approved text** (387 chars):

> Mkurugenzi wa kampuni anaweza kuwajibika binafsi kwa michango ya NSSF isiyolipwa? Kutolipa michango ndani ya muda ni kosa. Kosa likitendwa kwa ufahamu au ushirikiano wa watu wenye udhibiti dhahiri wa kampuni, au likitokana na kitendo au uzembe wao, watu hao na kampuni wanahesabiwa kuwa wametenda kosa. Adhabu: faini hadi TZS 10,000,000 au kifungo hadi miaka 2 au vyote (Sheria ya NSSF).

**Asking wordings** (retrieval text only, never served):
- mkurugenzi akiwajibika NSSF kampuni ikishindwa kulipa
- kampuni haikulipa NSSF, mwenye kampuni anakamatwa?
- director personal liability NSSF
- nani anawajibika michango ya NSSF isiyolipwa, kampuni au mkurugenzi
- boss wa kampuni akishtakiwa NSSF

**Source lines quoted** (edition asserted):

- `nssf/nssf_act_cap50_re2023.pdf`, **R.E. 2023**, NSSF Act R.E.2023 s.83 'Liability for acts of association of persons' (bracket note [s. 78]):
  > Where an offence under this Act by any association of persons, whether corporate or unincorporated, is found to have been committed with the knowledge or connivance of, or is attributable to any act or default on the part of, any person or persons in apparent control of the association of persons, the person or persons in apparent control and the association of persons shall be deemed to have committed the offence.
- `nssf/nssf_act_cap50_re2023.pdf`, **R.E. 2023**, s.76(1)(d) (bracket note [s. 72]):
  > fails to pay to the Board within the prescribed period any contributions which he is liable to pay under this Act;
- `nssf/nssf_act_cap50_re2023.pdf`, **R.E. 2023**, s.76(1), closing words:
  > commits an offence and on conviction shall be liable to a fine not exceeding ten million shillings or to imprisonment for a term not exceeding two years or to both.

**Note:** GRADE A, and it answers a narrower question than the one asked: s.83 makes persons in apparent control a party to the OFFENCE. Nothing I read makes a director personally liable for the DEBT (the contributions themselves); the text says 'kosa', never 'deni'. The statute says 'persons in apparent control', not 'directors'; the question's word 'mkurugenzi' is answered by that phrase without equating them. The TZS 10,000,000 and two-year limits are the already-locked fine_limit / imprisonment_term_limit (R.E.2023 s.76(1), edition asserted).

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 11. `gn605a_underpayment_what_to_do`  (topic employment_terms, gate row 132, grade **A**)

**Approved text** (403 chars):

> Nimegundua nimelipa mishahara chini ya kima cha chini cha GN 605A tangu Januari 2026; nifanye nini? Lipa tofauti kwa kila mfanyakazi tangu Amri ilipoanza kutumika (1 Januari 2026): mfanyakazi aliyelipwa chini ya kima cha chini anaweza kudai tofauti hiyo mahakamani. Afisa kazi akikupa amri ya kutii (compliance order), unaitekeleza ndani ya muda ulioandikwa (Sheria ya Taasisi za Kazi; GN 605A ya 2025).

**Asking wordings** (retrieval text only, never served):
- nililipa mshahara chini ya minimum wage, nirekebishe vipi
- nimeshindwa kulipa kima cha chini cha mshahara tangu mwaka huu
- back pay ya mshahara wa chini GN 605A
- mfanyakazi alilipwa chini ya kiwango, tofauti nimlipe
- nimegundua nilikosea kulipa mshahara chini ya sheria

**Source lines quoted** (edition asserted):

- `labour/gn605a_2025_kazi_go_tz_official.pdf`, **GN No. 605A**, GN 605A of 2025 para 1:
  > shall come into force on the 1st day of January, 2026.
- `labour/gn605a_2025_kazi_go_tz_official.pdf`, **GN No. 605A**, para 2:
  > This Order shall apply to all employees and employers in the private sector.
- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, Labour Institutions Act s.41(1):
  > A wage order shall be binding on all employers and employees described in the notice.
- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, s.41(3):
  > Any worker who has been paid wages below the prescribed minimum wage may apply to the District Court or Resident Magistrates' Court for the recovery of the amount by which the worker was underpaid.
- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, s.46(5):
  > An employer shall comply with a compliance order issued in terms of subsection (1) within the period stated in the order.

**Note:** GRADE A for each sentence; 'lipa tofauti' is the consequence of s.41(3) (a worker may recover the amount by which they were underpaid), put as the step to take. EDITION RISK, stated: the cached Labour Institutions Act is 'Cap. 300 as at 30 November 2019 (Act 3 of 2020 not applied)'. I checked the Labour Laws (Amendments) Act 2025, which amends ss.45 and 45A of the Act and not ss.41, 46, 63 or 64, but I could NOT read Act 3 of 2020 (not cached). No figure and no limitation period is stated (none was found). The gate row's live v1 answer was wrong. Founder: please confirm Act 3 of 2020 did not touch s.41(3), or accept the stated risk. FOUNDER 2026-12-28: the stated edition risk (Act 3 of 2020 not read) is ACCEPTED; open verification item.

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)

### 12. `gn605a_underpayment_legal_consequences`  (topic employment_terms, gate row 133, grade **A**)

**Approved text** (362 chars):

> Matokeo ya kisheria ya mwajiri anayelipa chini ya kima cha chini cha GN 605A ni yapi? Mfanyakazi anaweza kudai tofauti mahakamani (Mahakama ya Wilaya au ya Hakimu Mkazi). Afisa kazi anaweza kutoa amri ya kutii (compliance order), na kutotii amri halali ya afisa kazi ni kosa: faini hadi TZS 10,000,000 au kifungo cha miezi 6 au vyote (Sheria ya Taasisi za Kazi).

**Asking wordings** (retrieval text only, never served):
- adhabu ya kulipa chini ya minimum wage
- mwajiri akilipa chini ya kiwango cha mshahara anachukuliwa hatua gani
- nikilipa mshahara chini ya GN 605A nini kinatokea
- kosa la kutolipa kima cha chini cha mshahara
- mfanyakazi anaweza kunishtaki nikimlipa chini ya kima cha chini

**Source lines quoted** (edition asserted):

- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, Labour Institutions Act s.41(3):
  > Any worker who has been paid wages below the prescribed minimum wage may apply to the District Court or Resident Magistrates' Court for the recovery of the amount by which the worker was underpaid.
- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, s.46(1):
  > A labour officer who has reasonable grounds to believe that an employer has not complied with a provision of the labour laws may issue a compliance order in the prescribed form.
- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, s.63(2)(e):
  > hinder, obstruct or disobey any lawful order issued by a person performing a function in terms of this Act or any other labour law.
- `labour/labour_institutions_act_cap300_2019_tanzlii.pdf`, **Cap. 300 as at 30 November 2019**, s.64(3):
  > (a) a fine not exceeding ten million shillings; (b) imprisonment for a period of 6 months; or (c) both a fine and imprisonment.

**Note:** GRADE A as far as it goes, and it stops where the text stops: I did NOT say that paying below the wage order is itself a criminal offence. s.63(1) makes it an offence to contravene 'sections 36, 49, 59 or any other section' of the Act, and s.41(1) says the wage order is binding, but the Act does not say in terms that underpayment is an offence, so the fact names only the two consequences the text states (recovery by the worker; the offence of disobeying a compliance order). Same Act 3 of 2020 edition risk as the previous fact. Sibling of gn605a_underpayment_what_to_do (same sources, different question). FOUNDER EDIT 2026-12-28: 'kifungo cha miezi 6' follows s.64(3)(b) 'for a period of 6 months'. The founder accepts the edition risk (Act 3 of 2020 not read); open verification item.

**VERDICT:** EDIT, THEN APPROVE (founder (with the advisor), 2026-12-28)

**Founder's edit:** the source says imprisonment 'for a period of 6 months': change 'kifungo hadi miezi 6' to 'kifungo cha miezi 6'

**Text before the edit:**

> Matokeo ya kisheria ya mwajiri anayelipa chini ya kima cha chini cha GN 605A ni yapi? Mfanyakazi anaweza kudai tofauti mahakamani (Mahakama ya Wilaya au ya Hakimu Mkazi). Afisa kazi anaweza kutoa amri ya kutii (compliance order), na kutotii amri halali ya afisa kazi ni kosa: faini hadi TZS 10,000,000 au kifungo hadi miezi 6 au vyote (Sheria ya Taasisi za Kazi).

### 13. `gn487a_wholesale_retail_meaning`  (topic non_citizen_rules, gate row 161, grade **A**)

**Approved text** (455 chars):

> Tofauti ya biashara ya jumla na rejareja katika GN 487A ni ipi? Amri ya GN 487A yenyewe haifafanui maneno hayo; inakataza wasio raia 'uuzaji wa bidhaa kwa jumla na rejareja', ukiondoa supermarkets, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani. Sheria ya Leseni za Biashara inafafanua: jumla ni uuzaji wa mara kwa mara wa bidhaa kwa mfanyabiashara ili auze tena; rejareja ni uuzaji wa mara kwa mara wa bidhaa moja kwa moja kwa mlaji.

**Asking wordings** (retrieval text only, never served):
- jumla na rejareja maana yake nini GN 487A
- wholesale na retail tofauti yake kisheria
- mgeni anaweza kuuza kwa jumla au rejareja tu
- GN 487A inakataza wholesale au retail
- biashara ya jumla ni ipi kisheria

**Source lines quoted** (edition asserted):

- `immigration/gn487a_official_gazette.pdf`, **GN No. 487A**, GN 487A Schedule, item 1:
  > The business of sale of goods on a wholesale and retail basis, excluding supermarkets, specialised product outlets, and wholesale centers for local producers.
- `immigration/gn487a_official_gazette.pdf`, **GN No. 487A**, para 2 (the Order's ONLY definition):
  > "non-citizen" has the meaning ascribed to it under the Tanzania Citizenship Act.
- `immigration/gn487a_official_gazette.pdf`, **GN No. 487A**, Order heading:
  > (Made under section 14A(2))
- `brela/business_licensing_act_cap101_re2023.pdf`, **R.E. 2023**, Business Licensing Act Cap.101 R.E.2023 s.2(1):
  > "retail" means the habitual sale of goods direct to the consumer;
- `brela/business_licensing_act_cap101_re2023.pdf`, **R.E. 2023**, s.2(1):
  > "wholesale" means the habitual sale of goods to a trader for the purposes of resale.

**Note:** FINDING: the plan's premise ('what wholesale and retail mean in the GN 487A Schedule') is not supported. GN 487A defines only 'non-citizen' and prints item 1 as one activity, 'wholesale and retail basis', with three exclusions; it never says whether 'and' means either or both. The definitions are in the Business Licensing Act, under which the Order was made (para 'Made under section 14A(2)'; in R.E.2023 that section is numbered 15, bracket note [s. 14A]: the renumbering trap, so the Order's own number is quoted as the Order prints it and none is put in the text, R44). The text states both facts and does NOT interpret 'and'. Gate row 161 asked for a difference; the honest answer is 'the Order does not define them; the Act does'.

**VERDICT:** APPROVE (founder (with the advisor), 2026-12-28)


---
## What happens next
Approved texts are in `scripts/v21_index_rows.json` (`scripts/v21_index_rows.py`), pinned by sha256 like `approvals.json`; only then does the retrieval-fix plan and the Kaggle CPU replay (`docs/decisions/2026-12-28_v21_c3_retrieval_plan.md`) run on them. A rejected or deferred fact is NOT written; its questions stay ABSTAIN-with-authority rows.
