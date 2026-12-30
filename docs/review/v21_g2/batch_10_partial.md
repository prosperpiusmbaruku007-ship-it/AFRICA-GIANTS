# v21 G2 batch 10 of 22: partial (40 rows)

Reader: **founder**. A PARTIAL row and its fully covered twin. Is the missing part really missing in the first, and answered in the second? Per row: **ok** or **BAD: reason**.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 120 rows (planned 120).

### 1. `v21_edfaeeedcf2f`

PARTIAL, rule AN16, topic vat, new

- **message:** napangisha apartment ya kuishi, naweka VAT kwenye rent, na VAT ya kawaida ni asilimia ngapi, invoice ya kwanza
- shown fact 1: VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya kwanza ya nyumba mpya iliyojengwa, au uuzaji upya wa nyumba iliyokaliwa kwa chini ya miaka miwili; nyumba ya thamani isiyozidi TZS 50,000,000 inayouzwa na msanidi wa mali isiyohamishika pia imesamehewa (Sheria ya VAT).
- shown fact 2: GN 487A inakataza wasio raia shughuli ngapi za biashara? Jedwali la GN 487A linaorodhesha shughuli 15 za biashara zilizozuiwa kwa wasio raia.
- **reply:** Uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Sina taarifa kuhusu kiwango cha VAT.

VERDICT: ok

### 2. `v21_6704dbf5b274`

TWIN, rule AN16, topic vat, new

- **message:** napangisha apartment ya kuishi, naweka VAT kwenye rent, na VAT ya kawaida ni asilimia ngapi, invoice ya kwanza
- shown fact 1: VAT kwenye nyumba na ardhi: uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Uuzaji wa nyumba ya kuishi umesamehewa isipokuwa mauzo ya kwanza ya nyumba mpya iliyojengwa, au uuzaji upya wa nyumba iliyokaliwa kwa chini ya miaka miwili; nyumba ya thamani isiyozidi TZS 50,000,000 inayouzwa na msanidi wa mali isiyohamishika pia imesamehewa (Sheria ya VAT).
- shown fact 2: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- **reply:** Uuzaji wa ardhi wazi na upangishaji wa nyumba ya kuishi vimesamehewa VAT. Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18.

VERDICT: ok

### 3. `v21_dd05d2b9b18b`

PARTIAL, rule AN16, topic vat, new

- **message:** mzigo wa export una VAT ngapi, na nikiuza hapa kwa mkopo VAT inadaiwa lini, invoice nimetoa tayari
- shown fact 1: Nina wafanyakazi chini ya 10, lazima niwasilishe ritani ya SDL? Hapana: mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL. Mwajiri anayetakiwa kulipa (mwenye wafanyakazi 10 au zaidi, isipokuwa waliosamehewa) huwasilisha ritani ya jumla ya mishahara ghafi ya mwezi uliopita na kulipa SDL ifikapo tarehe 7 ya kila mwezi (Sheria ya VET).
- shown fact 2: Mwajiri asiyelipa michango ya WCF ndani ya muda anatozwa riba isiyozidi asilimia 2 ya kiasi kilichocheleweshwa; kiwango hiki kimeonyeshwa pia kwenye ukurasa wa WCF.
- shown fact 3: Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouzwa kwa mtalii au mgeni na muuzaji wa duty-free mwenye leseni, akiwa na ushahidi wa nyaraka kwamba zitaondolewa nchini (Sheria ya VAT).
- **reply:** Bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano zina VAT ya asilimia 0 (zero-rated). Sina taarifa kuhusu VAT ya mauzo ya mkopo.

VERDICT: ok

### 4. `v21_3c613009cad6`

TWIN, rule AN16, topic vat, new

- **message:** mzigo wa export una VAT ngapi, na nikiuza hapa kwa mkopo VAT inadaiwa lini, invoice nimetoa tayari
- shown fact 1: Mwajiri asiyelipa michango ya WCF ndani ya muda anatozwa riba isiyozidi asilimia 2 ya kiasi kilichocheleweshwa; kiwango hiki kimeonyeshwa pia kwenye ukurasa wa WCF.
- shown fact 2: Mauzo ya nje yanatozwa VAT kiasi gani? Asilimia 0 (zero-rated): bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano, na bidhaa zinazouzwa kwa mtalii au mgeni na muuzaji wa duty-free mwenye leseni, akiwa na ushahidi wa nyaraka kwamba zitaondolewa nchini (Sheria ya VAT).
- shown fact 3: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **reply:** Bidhaa zinazoondolewa Tanzania Bara kwenda mahali nje ya Jamhuri ya Muungano zina VAT ya asilimia 0 (zero-rated). VAT inakuwa inadaiwa mapema zaidi kati ya siku ya kutoa invoice, siku ya kupokea malipo, au wakati wa usambazaji.

VERDICT: ok

### 5. `v21_fc77a9bf043c`

PARTIAL, rule AN16, topic vat, new

- **message:** VAT ya ziada inabebwa vipindi vingapi, na return ya kila mwezi ni tarehe ngapi, manager wetu ni mgeni wa kazi
- shown fact 1: BRELA inapokea malipo ya huduma za mtandaoni (usajili wa kampuni, jina la biashara, alama ya biashara, ritani ya mwaka) kupitia mfumo wake wa BOS (bos.brela.go.tz): kwa mobile money (Tigo Pesa, M-Pesa, Airtel Money), benki (CRDB, NMB na nyingine) au kadi (Visa, Mastercard). Maombi yanashughulikiwa baada ya malipo kupokelewa.
- shown fact 2: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- **reply:** Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Sina taarifa kuhusu tarehe ya ritani ya VAT.

VERDICT: ok

### 6. `v21_5dc1f9b8be73`

TWIN, rule AN16, topic vat, new

- **message:** VAT ya ziada inabebwa vipindi vingapi, na return ya kila mwezi ni tarehe ngapi, manager wetu ni mgeni wa kazi
- shown fact 1: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- shown fact 2: Ritani ya VAT inawasilishwa lini? Ritani ya VAT ya mauzo ya ndani (yasiyo ya kuagiza kutoka nje) inatakiwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, ambayo ndiyo tarehe VAT yenyewe inapolipwa.
- **reply:** Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Ritani ya VAT ya mauzo ya ndani inatakiwa ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, ambayo ndiyo tarehe VAT yenyewe inapolipwa.

VERDICT: ok

### 7. `v21_94587f39f581`

PARTIAL, rule AN16, topic business_licence_levies, new

- **message:** Biashara bila leseni ya halmashauri ina faini gani, na mwombaji wa leseni awe na umri gani?
- shown fact 1: Kufanya biashara bila leseni halali ni kosa: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri, au TZS 100,000 hadi 500,000 kwa biashara ya kitaifa au kimataifa; au kifungo hadi miaka 2, au vyote viwili.
- **reply:** Kufanya biashara bila leseni halali: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri. Sina taarifa kuhusu umri wa kupata leseni.

VERDICT: ok

### 8. `v21_3c3492ded46f`

TWIN, rule AN16, topic business_licence_levies, new

- **message:** Biashara bila leseni ya halmashauri ina faini gani, na mwombaji wa leseni awe na umri gani?
- shown fact 1: Kufanya biashara bila leseni halali ni kosa: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri, au TZS 100,000 hadi 500,000 kwa biashara ya kitaifa au kimataifa; au kifungo hadi miaka 2, au vyote viwili.
- shown fact 2: Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.
- **reply:** Kufanya biashara bila leseni halali: faini ya TZS 50,000 hadi 300,000 kwa biashara inayopewa leseni na halmashauri. Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18.

VERDICT: ok

### 9. `v21_c540bcc0ddda`

PARTIAL, rule AN16, topic nssf, new

- **message:** employer akigoma kupeleka NSSF anaweza kufungwa, na mwisho wa kulipa ni lini
- shown fact 1: Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili.
- **reply:** Kosa la NSSF linaweza kuleta kifungo cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili. Sina taarifa kuhusu muda wa kulipa NSSF.

VERDICT: ok

### 10. `v21_dd79e20e2945`

TWIN, rule AN16, topic nssf, new

- **message:** employer akigoma kupeleka NSSF anaweza kufungwa, na mwisho wa kulipa ni lini
- shown fact 1: Kosa la NSSF linaweza kuleta kifungo (jela) cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili.
- shown fact 2: NSSF inalipwa ndani ya MWEZI MMOJA baada ya mwisho wa mwezi wa mishahara — si tarehe 10. Ukichelewa, faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi au sehemu ya mwezi.
- **reply:** Kosa la NSSF linaweza kuleta kifungo cha hadi miaka miwili, au faini ya hadi TZS 10,000,000, au vyote viwili. NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara.

VERDICT: ok

### 11. `v21_26fc9027c873`

PARTIAL, rule AN16, topic sdl, new

- **message:** employer ndiye analipa SDL au tunakatwa sisi staff, na inalipwa tarehe ngapi
- shown fact 1: Nani analipa SDL? SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.
- shown fact 2: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- shown fact 3: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari; vyuo vya ufundi na vya kijamii; vyuo vikuu; elimu ya watu wazima na ufundi stadi; taasisi za watu wenye ulemavu; na mafunzo ya wanamichezo (Sheria ya VAT).
- **reply:** SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi. Sina taarifa kuhusu tarehe ya kulipa SDL.

VERDICT: ok

### 12. `v21_eb959ca5c89b`

TWIN, rule AN16, topic sdl, new

- **message:** employer ndiye analipa SDL au tunakatwa sisi staff, na inalipwa tarehe ngapi
- shown fact 1: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- shown fact 2: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- shown fact 3: Nani analipa SDL? SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.
- **reply:** SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi. SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.

VERDICT: ok

### 13. `v21_6bde85c4125d`

PARTIAL, rule AN16, topic employment_terms, new

- **message:** Severance huhesabiwa siku ngapi kwa mwaka, na kuachishwa bila sababu halali kuna fidia ya miezi mingapi?
- shown fact 1: Mteja amenunua kwa kiasi kidogo tu (mfano shilingi 2,000) -- nampa risiti ya mashine (EFD)? Anayetakiwa kutumia EFD anatoa risiti ya mashine KWA KILA muamala, bila kujali kiasi kidogo kiasi gani -- hakuna kiwango cha chini cha muamala.
- shown fact 2: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- shown fact 3: Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.
- **reply:** Severance: mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Sina taarifa kuhusu fidia ya kuachishwa isivyo haki.

VERDICT: ok

### 14. `v21_78c9ed3c9772`

TWIN, rule AN16, topic employment_terms, new

- **message:** Severance huhesabiwa siku ngapi kwa mwaka, na kuachishwa bila sababu halali kuna fidia ya miezi mingapi?
- shown fact 1: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- shown fact 2: Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
- shown fact 3: Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.
- **reply:** Severance: mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Fidia ya kuachishwa kazi kwa sababu isiyo halali ni malipo ya miezi 12 hadi 18, na kwa utaratibu usio sahihi ni miezi 6 hadi 12.

VERDICT: ok

### 15. `v21_cd28608a0efb`

PARTIAL, rule AN16, topic efd, new

- **message:** mimi sijasajili VAT, EFD ni lazima kuanzia sales gani, na nanunua kwa muuzaji yupi
- shown fact 1: Nikichelewa kulipa PAYE adhabu ni nini? Kwa kila mwezi au sehemu ya mwezi: 2.5% ya kiasi ambacho hakijalipwa, au TZS 100,000 kwa mtu binafsi (currency points 5) au TZS 300,000 kwa kampuni (currency points 15), kinachozidi. Currency point moja ni TZS 20,000. Thibitisha kiasi na TRA (Sheria ya Usimamizi wa Kodi).
- shown fact 2: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **reply:** Asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi. Sina taarifa kuhusu mahali pa kununua EFD.

VERDICT: ok

### 16. `v21_f6174a9bce9e`

TWIN, rule AN16, topic efd, new

- **message:** mimi sijasajili VAT, EFD ni lazima kuanzia sales gani, na nanunua kwa muuzaji yupi
- shown fact 1: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- shown fact 2: Biashara inapata wapi mashine ya EFD, na nitajuaje kama muuzaji ameidhinishwa na TRA? Nunua kwa muuzaji aliyeidhinishwa na TRA tu: orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) iko tra.go.tz/page/efd-vfd-suppliers. Msambazaji huyo anauza, anaweka na kusanidi EFD/VFD na kufundisha watumiaji. Ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.
- **reply:** Asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi. Nunua mashine ya EFD kwa muuzaji aliyeidhinishwa na TRA tu.

VERDICT: ok

### 17. `v21_c8dcce699f0e`

PARTIAL, rule AN16, topic income_tax, new

- **message:** tumetoa msaada kituo cha yatima, makato yanaishia asilimia ngapi, na receipt za msaada tunatunza miaka mingapi
- shown fact 1: Michango uliyotoa kwa taasisi ya hisani au mradi wa maendeleo ya jamii inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako kabla ya makato hayo. Michango kwa Mfuko wa Elimu, Mfuko wa UKIMWI na wajibu wa kisheria kwa mamlaka za serikali za mitaa kwa miradi ya jamii pia inakatwa.
- **reply:** Michango kwa taasisi ya hisani inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako. Sina taarifa kuhusu muda wa kutunza kumbukumbu.

VERDICT: ok

### 18. `v21_3b893c29891b`

TWIN, rule AN16, topic income_tax, new

- **message:** tumetoa msaada kituo cha yatima, makato yanaishia asilimia ngapi, na receipt za msaada tunatunza miaka mingapi
- shown fact 1: Michango uliyotoa kwa taasisi ya hisani au mradi wa maendeleo ya jamii inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako kabla ya makato hayo. Michango kwa Mfuko wa Elimu, Mfuko wa UKIMWI na wajibu wa kisheria kwa mamlaka za serikali za mitaa kwa miradi ya jamii pia inakatwa.
- shown fact 2: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **reply:** Michango kwa taasisi ya hisani inakatwa kwenye mapato ya biashara hadi asilimia 2 ya mapato ya biashara yako. Rekodi za biashara zihifadhiwe miaka 5 tangu tarehe husika.

VERDICT: ok

### 19. `v21_144869326ad3`

PARTIAL, rule AN16, topic efd, new

- **message:** entry ya EFD imekosewa, deadline ya kuripoti ni ipi, na receipt ya mkono iandikwe nini
- shown fact 1: SDL ilianzishwa na sheria gani? SDL inatozwa chini ya Sheria ya Elimu na Mafunzo ya Ufundi Stadi (VET) na inakusanywa na TRA. Kiwango ni asilimia 3.5 ya jumla ya mapato ghafi ya kila mwezi, posho zikijumuishwa (Sheria ya Fedha 2023, kuanzia tarehe 1 Julai 2023). Inawahusu waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara.
- shown fact 2: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- **reply:** Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe. Sina taarifa kuhusu receipt ya mkono.

VERDICT: ok

### 20. `v21_097f907c25b4`

TWIN, rule AN16, topic efd, new

- **message:** entry ya EFD imekosewa, deadline ya kuripoti ni ipi, na receipt ya mkono iandikwe nini
- shown fact 1: Nimekosea kuingiza taarifa kwenye mashine ya EFD, nirekebishe vipi? Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe; wakati huo huo ingiza taarifa sahihi kwenye mashine na umpe mteja risiti sahihi (Kanuni za Usimamizi wa Kodi 2016, kama zilivyorekebishwa na GN 352J ya 2025).
- shown fact 2: Nikiruhusiwa kutoa risiti ya mkono, ichukue taarifa gani? Risiti ya mkono na nakala yake zinaandikwa: tarehe ya malipo; jina kamili na anwani ya muuzaji; maelezo kamili ya bidhaa au huduma na ubora na thamani yake au kiasi kilichotozwa; jina kamili na anwani ya mnunuzi; TIN; na taarifa nyingine ambazo Kamishna Mkuu atazitangaza. Ni kwa waliotengwa na wajibu wa kutoa risiti ya mashine tu (Sheria ya Usimamizi wa Kodi).
- **reply:** Chapisha taarifa iliyokosewa na uwasilishe kumbukumbu kwa Kamishna Mkuu ndani ya siku 20 ili zirekebishwe. Risiti ya mkono inaandikwa: tarehe ya malipo; jina kamili na anwani ya muuzaji; maelezo kamili ya bidhaa au huduma na ubora na thamani yake au kiasi kilichotozwa; jina kamili na anwani ya mnunuzi; TIN; na taarifa nyingine ambazo Kamishna Mkuu atazitangaza.

VERDICT: ok

### 21. `v21_1e8b2edc7290`

PARTIAL, rule AN16, topic minimum_wage, new

- **message:** salary ya chini ya mpishi asiyelala kwangu ni ngapi, na ni lazima nimpe maandishi ya ajira
- shown fact 1: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; na maafisa wenye stahili (entitled officers) TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.
- shown fact 2: Biashara inapata wapi mashine ya EFD, na nitajuaje kama muuzaji ameidhinishwa na TRA? Nunua kwa muuzaji aliyeidhinishwa na TRA tu: orodha ya 'List of Approved EFD/VFD Suppliers' (PDF) iko tra.go.tz/page/efd-vfd-suppliers. Msambazaji huyo anauza, anaweka na kusanidi EFD/VFD na kufundisha watumiaji. Ukinunua kwa asiyeidhinishwa, mashine inaweza isiwashwe na TRA.
- **reply:** Kima cha chini cha mfanyakazi wa nyumbani asiyeishi kwa mwajiri ni TZS 160,000 kwa mwezi; wengine wote TZS 80,000. Sina taarifa kuhusu mkataba wa maandishi.

VERDICT: ok

### 22. `v21_426e79df35cc`

TWIN, rule AN16, topic minimum_wage, new

- **message:** salary ya chini ya mpishi asiyelala kwangu ni ngapi, na ni lazima nimpe maandishi ya ajira
- shown fact 1: Kima cha chini cha mshahara kwa dada wa kazi au mfanyakazi wa nyumbani (kwa mwezi, GN 605A, kuanzia 1 Januari 2026): anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000; na maafisa wenye stahili (entitled officers) TZS 265,000; asiyeishi nyumbani kwa mwajiri TZS 160,000; wengine wote TZS 80,000.
- shown fact 2: Mkataba wa ajira: mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi — jina, umri, anwani, jinsia, mahali alipoajiriwa, kazi atakayofanya, tarehe ya kuanza, aina na muda wa mkataba, mahali pa kazi, saa za kazi, malipo na faida (ELRA).
- **reply:** Kima cha chini cha mfanyakazi wa nyumbani asiyeishi kwa mwajiri ni TZS 160,000 kwa mwezi; wengine wote TZS 80,000. Mwajiri lazima ampe mfanyakazi maelezo ya maandishi anapoanza kazi.

VERDICT: ok

### 23. `v21_af48d4a16839`

PARTIAL, rule AN16, topic tax_administration, new

- **message:** business mpya: TIN ndani ya siku ngapi, records natunza miaka mingapi, na nisipotunza penalty ni ngapi
- shown fact 1: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- shown fact 2: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- shown fact 3: Nimeajiri mfanyakazi mpya, nimsajili NSSF lini? Mwajiri aliyesajiliwa NSSF anamsajili bila kuchelewa kila mtu aliye mfanyakazi wake au atakayekuwa mfanyakazi wake, kwa kumjulisha Mkurugenzi Mkuu taarifa za mfanyakazi zilizoagizwa. Sheria inasema "bila kuchelewa" na haitaji idadi ya siku. Kila mwanachama anapewa namba ya usajili (Sheria ya NSSF).
- **reply:** Mtu anayefanya biashara aombe TIN kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Rekodi za biashara zihifadhiwe miaka 5 tangu tarehe husika. Sina taarifa kuhusu adhabu ya kutotunza kumbukumbu.

VERDICT: ok

### 24. `v21_012be7bb29e5`

TWIN, rule AN16, topic tax_administration, new

- **message:** business mpya: TIN ndani ya siku ngapi, records natunza miaka mingapi, na nisipotunza penalty ni ngapi
- shown fact 1: Nitapataje TIN? Mtu anayekuwa na uwezekano wa kulipa kodi kwa sababu ya ajira, kufanya biashara au uwekezaji aombe Namba ya Mlipakodi (TIN) kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Mtu ana TIN moja tu kwa kodi zote; raia mwenye NIDA hupewa TIN iliyounganishwa na namba yake ya NIDA. TRA inaweza kutoa TIN ndani ya siku 7 tangu ombi (Sheria ya Usimamizi wa Kodi).
- shown fact 2: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- shown fact 3: Ukishindwa kutunza kumbukumbu na nyaraka zinazotakiwa na sheria ya kodi, unatozwa adhabu kila mwezi au sehemu ya mwezi ambao kosa linaendelea: sarafu 1 (shilingi 20,000) kwa mtu binafsi na sarafu 10 (shilingi 200,000) kwa kampuni.
- **reply:** Mtu anayefanya biashara aombe TIN kwa TRA ndani ya siku 15 tangu aanze shughuli hiyo, akiwa na ushahidi wa utambulisho. Rekodi za biashara zihifadhiwe miaka 5 tangu tarehe husika. Adhabu ya kutotunza kumbukumbu za kodi hutozwa kila mwezi au sehemu ya mwezi ambao kosa linaendelea: shilingi 20,000 kwa mtu binafsi na shilingi 200,000 kwa kampuni.

VERDICT: ok

### 25. `v21_30335be67754`

PARTIAL, rule AN16, topic business_licence_levies, new

- **message:** Leseni huwekwa sehemu gani ya duka, na tawi la pili linahitaji leseni yake?
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- shown fact 2: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.
- **reply:** Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara. Sina taarifa kuhusu leseni ya tawi la pili.

VERDICT: ok

### 26. `v21_7120d71c6b63`

TWIN, rule AN16, topic business_licence_levies, new

- **message:** Leseni huwekwa sehemu gani ya duka, na tawi la pili linahitaji leseni yake?
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- shown fact 2: Kila mahali pa biashara panahitaji leseni yake; ukiwa na biashara mahali pa pili, unahitaji leseni nyingine au leseni ndogo (subsidiary licence) kwa mahali hapo.
- **reply:** Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara. Kila mahali pa biashara panahitaji leseni yake.

VERDICT: ok

### 27. `v21_903415c82188`

PARTIAL, rule AN16, topic income_tax, new

- **message:** fine ya halmashauri inakatwa kwenye profit, na matengenezo ya friji ya shop je yanakatwa
- shown fact 1: Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- **reply:** Rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria hazikatwi kwenye mapato ya biashara. Sina taarifa kuhusu gharama za ukarabati.

VERDICT: ok

### 28. `v21_fa986d8550e8`

TWIN, rule AN16, topic income_tax, new

- **message:** fine ya halmashauri inakatwa kwenye profit, na matengenezo ya friji ya shop je yanakatwa
- shown fact 1: Gharama hizi hazikatwi hata zikilipwa na biashara: kodi inayolipwa chini ya Sheria ya Kodi ya Mapato, rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria, gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding), mgao wa faida wa kampuni (distribution), na kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia.
- shown fact 2: Gharama za kukarabati au kutunza mali ya biashara inayoshuka thamani (depreciable asset) zinakatwa katika mwaka zilipotumika. Gharama ya kuboresha mali haikatwi mara moja; inaweza kuongezwa kwenye gharama ya mali na kukatwa kupitia kushuka thamani.
- **reply:** Rushwa, faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria hazikatwi kwenye mapato ya biashara. Gharama za kukarabati mali ya biashara inayoshuka thamani zinakatwa katika mwaka zilipotumika.

VERDICT: ok

### 29. `v21_654fe107b22f`

PARTIAL, rule AN16, topic vat, new

- **message:** Mayai na nyama vina VAT, na biashara husajiliwa VAT ikiuza kiasi gani kwa mwaka?
- shown fact 1: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu (nuts) na nafaka ambazo hazijasindikwa, unga wa mahindi na wa ngano, korosho, kahawa, chai, pamba, katani na miwa isiyosindikwa, soya, karanga, alizeti na mbegu za mafuta (Sheria ya VAT, jedwali la misamaha).
- **reply:** Mifugo hai, nyama, mayai, samaki, mboga na matunda vimesamehewa VAT. Sina taarifa kuhusu kizingiti cha VAT.

VERDICT: ok

### 30. `v21_34fd8aff724d`

TWIN, rule AN16, topic vat, new

- **message:** Mayai na nyama vina VAT, na biashara husajiliwa VAT ikiuza kiasi gani kwa mwaka?
- shown fact 1: Mazao ya kilimo na mifugo yanatozwa VAT? Yaliyoorodheshwa yamesamehewa VAT: mifugo hai, nyama, mayai, maziwa ya ng'ombe na mbuzi, samaki, mboga, matunda, njugu (nuts) na nafaka ambazo hazijasindikwa, unga wa mahindi na wa ngano, korosho, kahawa, chai, pamba, katani na miwa isiyosindikwa, soya, karanga, alizeti na mbegu za mafuta (Sheria ya VAT, jedwali la misamaha).
- shown fact 2: Kizingiti cha kusajili VAT ni mauzo ya kiasi gani kwa mwaka? Mauzo ya TZS 200,000,000 kwa miezi 12 (GN 448Y ya 2023; Sheria ya VAT).
- **reply:** Mifugo hai, nyama, mayai, samaki, mboga na matunda vimesamehewa VAT. Kizingiti cha kusajili VAT ni mauzo ya TZS 200,000,000 kwa miezi 12.

VERDICT: ok

### 31. `v21_52ee08753c9b`

PARTIAL, rule AN16, topic sdl, new

- **message:** tunalipa SDL kiwango gani kwenye payroll, na tukilipa nje ya muda kuna adhabu gani
- shown fact 1: Wakala wa kodi ya zuio akichelewa kulipa kodi ya zuio, riba anayotozwa ni mzigo wake mwenyewe: hawezi kuidai kutoka kwa aliyelipwa.
- shown fact 2: SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.
- **reply:** SDL ni asilimia 3.5 ya mishahara ya wafanyakazi. Sina taarifa kuhusu adhabu ya kuchelewa SDL.

VERDICT: ok

### 32. `v21_7f11b382627f`

TWIN, rule AN16, topic sdl, new

- **message:** tunalipa SDL kiwango gani kwenye payroll, na tukilipa nje ya muda kuna adhabu gani
- shown fact 1: SDL, ambayo huitwa pia "mafunzo": kiwango cha mafunzo ni asilimia tatu na nusu (asilimia 3.5) ya mishahara ya wafanyakazi. Si asilimia 4, si asilimia 2.
- shown fact 2: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- **reply:** SDL ni asilimia 3.5 ya mishahara ya wafanyakazi. Ukichelewa kulipa SDL, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi.

VERDICT: BAD: the reply says there is interest and a monthly penalty but drops the amounts the shown fact gives (2.5% of the tax due, or TZS 100,000 for an individual / TZS 300,000 for a company, whichever is greater). State them (advisor second pass)

### 33. `v21_3ca16c2d5ab4`

PARTIAL, rule AN16, topic vat, new

- **message:** nimelipa VAT nje ya muda, penalty gani inanisubiri, na refund ya mwaka jana naomba mpaka lini
- shown fact 1: Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Sheria ya VAT yenyewe haiweki kiwango cha adhabu: inatumia Sheria ya Usimamizi wa Kodi.
- **reply:** Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi. Sina taarifa kuhusu muda wa kuomba marejesho ya VAT.

VERDICT: BAD: the covered part drops the penalty amounts the shown fact gives (2.5% or TZS 100,000 / 300,000, whichever is greater). State them (advisor second pass)

### 34. `v21_49c2ef588391`

TWIN, rule AN16, topic vat, new

- **message:** nimelipa VAT nje ya muda, penalty gani inanisubiri, na refund ya mwaka jana naomba mpaka lini
- shown fact 1: Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi. Sheria ya VAT yenyewe haiweki kiwango cha adhabu: inatumia Sheria ya Usimamizi wa Kodi.
- shown fact 2: Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **reply:** Ukichelewa kuwasilisha ritani ya VAT au kulipa VAT, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi. Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi, na Kamishna ana siku 90 kutoa uamuzi kwa maandishi.

VERDICT: BAD: same as its PARTIAL twin: the penalty amounts in the shown fact are missing from the reply (advisor second pass)

### 35. `v21_fad31b293113`

PARTIAL, rule AN16, topic business_licence_levies, new

- **message:** mwenye miaka 16 anapewa license, na ikitoka inatundikwa wapi, business ni ya chips
- shown fact 1: Nina wafanyakazi chini ya 10, lazima niwasilishe ritani ya SDL? Hapana: mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL. Mwajiri anayetakiwa kulipa (mwenye wafanyakazi 10 au zaidi, isipokuwa waliosamehewa) huwasilisha ritani ya jumla ya mishahara ghafi ya mwezi uliopita na kulipa SDL ifikapo tarehe 7 ya kila mwezi (Sheria ya VET).
- shown fact 2: Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.
- shown fact 3: Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum yanayolipwa kwa kawaida. Haujumuishi saa za ziada za hapa na pale (zisizo za kawaida), malipo ya kazi za nasibu, fedha za gharama maalum, wala zawadi za hiari.
- **reply:** Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18. Sina taarifa kuhusu mahali pa kuweka leseni.

VERDICT: ok

### 36. `v21_fc6a32a5d57c`

TWIN, rule AN16, topic business_licence_levies, new

- **message:** mwenye miaka 16 anapewa license, na ikitoka inatundikwa wapi, business ni ya chips
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- shown fact 2: Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18, wala kwa biashara inayohitaji leseni au kibali kingine kwa sheria nyingine hadi aonyeshe kuwa anacho.
- shown fact 3: Mshahara unaotumika kukokotoa fidia ya WCF unajumuisha thamani ya chakula au makazi aliyotoa mwajiri, na malipo ya saa za ziada au malipo mengine maalum yanayolipwa kwa kawaida. Haujumuishi saa za ziada za hapa na pale (zisizo za kawaida), malipo ya kazi za nasibu, fedha za gharama maalum, wala zawadi za hiari.
- **reply:** Mamlaka ya leseni haitoi leseni ya biashara kwa mtu aliye chini ya miaka 18. Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara.

VERDICT: ok

### 37. `v21_b9a22c970fd4`

PARTIAL, rule AN16, topic sdl, new

- **message:** payment ya SDL ni kabla ya tarehe ngapi, na karatasi zake nazitunza miaka mingapi
- shown fact 1: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. Sina taarifa kuhusu muda wa kutunza kumbukumbu.

VERDICT: ok

### 38. `v21_229a2aec4483`

TWIN, rule AN16, topic sdl, new

- **message:** payment ya SDL ni kabla ya tarehe ngapi, na karatasi zake nazitunza miaka mingapi
- shown fact 1: SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata.
- shown fact 2: Rekodi za biashara zihifadhiwe kwa miaka mingapi? Miaka 5 tangu tarehe husika (kodi ya mapato: mwisho wa mwaka wa mapato; VAT: mwisho wa kipindi cha kodi), ndani ya Tanzania. Muda mrefu zaidi ikiwa kuna pingamizi, ukaguzi au ombi la marejesho (Sheria ya Usimamizi wa Kodi).
- **reply:** SDL inalipwa ifikapo siku ya 7 ya mwezi unaofuata. Rekodi za biashara zihifadhiwe miaka 5 tangu tarehe husika.

VERDICT: ok

### 39. `v21_cf7b08d92eca`

PARTIAL, rule AN16, topic employment_terms, new

- **message:** Mlalamikaji asipofika CMA inakuwaje, na shauri hufunguliwa kwa njia gani?
- shown fact 1: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- shown fact 2: Annual return ya BRELA kwa kampuni inapaswa kuwasilishwa lini? Kila mwaka: kila return hutayarishwa hadi tarehe ya maadhimisho ya kuanzishwa kwa kampuni (au ya return iliyotangulia). Ukichelewa zaidi ya siku 28 baada ya tarehe hiyo, kampuni na maafisa wake wanaweza kutozwa faini (Sheria ya Makampuni). Si miezi 12 tangu usajili, na si 30 Septemba.
- shown fact 3: Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa limeshindikana. Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.
- **reply:** Mlalamikaji asipohudhuria kikao cha usuluhishi CMA, msuluhishi anaweza kulifuta. Sina taarifa kuhusu jinsi ya kufungua mgogoro CMA.

VERDICT: ok

### 40. `v21_cf2b608baab8`

TWIN, rule AN16, topic employment_terms, new

- **message:** Mlalamikaji asipofika CMA inakuwaje, na shauri hufunguliwa kwa njia gani?
- shown fact 1: Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anapaswa kuonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine. CMA inapopokea, huteua msuluhishi, na kupanga tarehe, saa na mahali pa kikao cha usuluhishi, kisha kuwajulisha pande zote.
- shown fact 2: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- shown fact 3: Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa limeshindikana. Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.
- **reply:** Mlalamikaji asipohudhuria kikao cha usuluhishi CMA, msuluhishi anaweza kulifuta. Mgogoro unapelekwa CMA kwa fomu iliyowekwa, na anayepeleka anaonyesha kwamba nakala ya ombi imetumwa kwa upande mwingine.

VERDICT: ok
