# v21 G2, round 3: every row changed by the final fix round of 2026-12-30 (16 rows)

Per row: **ok** or **BAD: reason**. The verdicts of all other rows stand, because their content is unchanged.

Drawn from the CANDIDATE train file `aa707b6df8c3` (not frozen).

### 1. `v21_abc8703e8c09`

ABSTAIN_GROUP, rule AN11, topic business_licence_levies, new

- **message:** nakaanga samaki jioni pale sokoni, market dues zangu ni sh ngapi kwa siku
- shown fact 1: Ushuru wa hoteli (hotel levy) wa Tanzania Bara ni asilimia 2 ya malipo ya nyumba ya wageni anayolipa mgeni.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 2. `v21_3beab1383897`

YES_NO, rule AN08, topic efd, new

- **message:** kuna kiwango cha sales za mwaka mzima ndipo nilazimike kununua machine ya EFD, shop ni mpya
- shown fact 1: Kiwango cha pili cha PAYE ni asilimia ngapi? Ni asilimia 8 kwa mapato ya kila mwezi kati ya TZS 270,001 na TZS 520,000.
- shown fact 2: Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.
- **reply:** Ndiyo. Asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT anatumia EFD bila kujali kiasi.

VERDICT: ok

### 3. `v21_61bf3576bb20`

ABSTAIN_H08, rule H08, topic employment_terms, new

- **message:** notice ya retrenchment kwa staff inatolewa siku ngapi kabla ya kikao cha kwanza
- shown fact 1: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 4. `v21_7cc71b6d1bfb`

ABSTAIN_H08, rule H08, topic employment_terms, new

- **message:** cma form ya kumpa mtu uwakilishi wangu inaandikwaje, order ya hearing ni kesho
- shown fact 1: Msuluhishi anapaswa kumaliza kusuluhisha mgogoro ndani ya siku 30 tangu mgogoro upelekwe, au muda mrefu zaidi ukikubaliwa na pande kwa maandishi.
- **reply:** (abstains: covers false, no reply text)

VERDICT: ok

### 5. `v21_af55a0d51d1a`

COMPUTE, rule AN01, topic income_tax, new

- **message:** baada ya loss za miaka 4 tumepata milioni 80 mwaka wa tano, kiasi gani kinabaki kutozwa tax hata kwa loss, company ya hardware
- shown fact 1: Mwajiri amenikata NSSF lakini hajapeleka, nitapoteza mafao? Mkurugenzi Mkuu wa NSSF akiridhika kwamba mchango wa mfanyakazi ulikatwa kutoka mapato yake lakini mwajiri hakuupeleka pamoja na mchango wa mwajiri, anaweza kuhesabu michango hiyo kama imelipwa kikamilifu au kwa sehemu kwa ajili ya madai ya mafao. Hilo halimzuii NSSF kuchukua hatua kumdai mwajiri kiasi hicho (Sheria ya NSSF).
- shown fact 2: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).
- shown fact 3: Ada ya kuwasilisha nakala iliyothibitishwa ya katiba ya kampuni ya nje kwa Msajili ni kiasi gani? Ni TZS 2,000,000 (jedwali la ada la BRELA, 5 Desemba 2026; Sheria ya Makampuni).
- **reply:** Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo: 60% × TZS 80,000,000 = TZS 48,000,000, kisha TZS 80,000,000 − TZS 48,000,000 = TZS 32,000,000. Hivyo kinabaki TZS 32,000,000.

VERDICT: ok

### 6. `v21_99cc9616ab6f`

ANSWER_1F, rule AN01, topic tax_administration, new

- **message:** nimenunua kiwanja cha milioni 12 na nabadilisha hati, stamp duty wanakata sh ngapi
- shown fact 1: Ushuru wa stempu wa kuhamisha ardhi au majengo ni kiasi gani? Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000 (Sheria ya Ushuru wa Stempu, Jedwali).
- **reply:** Ushuru wa stempu wa kuhamisha ardhi au majengo ni asilimia 0.5 kwa TZS 100,000 za kwanza: 0.5% × TZS 100,000 = TZS 500; kisha asilimia 1 kwa kinachozidi TZS 100,000: TZS 12,000,000 − TZS 100,000 = TZS 11,900,000, 1% × TZS 11,900,000 = TZS 119,000, TZS 500 + TZS 119,000 = TZS 119,500. Hivyo stamp duty wanakata TZS 119,500.

VERDICT: ok

### 7. `v21_5f8f6410a1a7`

ANSWER_1F, rule AN12, topic vat, reply renewed

- **message:** matibabu vat sharti gan
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 8. `v21_60d027abb535`

ANSWER_1F, rule AN01, topic vat, new

- **message:** Mganga wa tiba asili asiye na usajili wowote anaingia kwenye msamaha wa VAT wa huduma za afya?
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Msamaha wa VAT wa huduma za afya unahitaji taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 9. `v21_65b594844c39`

ANSWER_1F, rule AN01, topic vat, new

- **message:** Zahanati ya kata yenye kibali cha Serikali na tabibu aliyesajiliwa iweke VAT kwenye ada ya mgonjwa?
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 10. `v21_f748c0fdd264`

ANSWER_1F, rule AN01, topic vat, reply renewed

- **message:** msamaha wa VAT wa zahanati
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 11. `v21_fddadc5de725`

ANSWER_1F, rule AN01, topic vat, reply renewed

- **message:** VAT huduma za afya masharti
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 12. `v21_266c50f96ace`

ANSWER_2F, rule AN12, topic vat, reply renewed

- **message:** tunafungua zahanati ya binafsi, VAT kwenye huduma tunazotoa ikoje?
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- shown fact 2: Maombi ya kurejeshewa VAT yawasilishwe ndani ya miaka 3 baada ya mwisho wa kipindi cha kodi (au baada ya malipo ya ziada kufanywa). Kamishna ana siku 90 kutoa uamuzi kwa maandishi. VAT uliyolipa zaidi ya kiasi kwenye return pia hurejeshwa kwa ombi (Sheria ya VAT).
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 13. `v21_30d537d44930`

ANSWER_2F, rule AN12, topic vat, reply renewed

- **message:** Mgonjwa amenilalamikia kwamba amepewa risiti ya matibabu yenye VAT, sijui kama hospitali ilitakiwa kumtoza.
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- shown fact 2: Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 14. `v21_8a1d97b8137d`

ANSWER_2F, rule AN01, topic vat, reply renewed

- **message:** medical services zinasamehewa VAT kwa masharti yapi?
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- shown fact 2: Nimeuza kwa mkopo, VAT inalipwa lini? VAT inakuwa inadaiwa mapema zaidi kati ya: siku ya kutoa invoice, siku ya kupokea malipo (hata sehemu), au wakati wa usambazaji. Hivyo ukitoa invoice, VAT inadaiwa hata mteja asipolipa bado. Return ya VAT ni tarehe 20 ya mwezi unaofuata (Sheria ya VAT).
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 15. `v21_b77a3475a874`

ANSWER_2F, rule AN12, topic vat, reply renewed

- **message:** huduma za afya zina vat au la
- shown fact 1: Kiwango cha VAT unachoweka kwenye bei ya bidhaa au huduma zako ni asilimia 18 -- kiwango cha kawaida cha Tanzania Bara, tangu 2015 (VAT Act Cap.148 s.5(1)). SIYO 14%. Kuna ubaguzi finyu wa asilimia 16 kwa malipo ya kielektroniki kwa mteja wa kawaida (si VAT), kuanzia 1 Septemba 2025 (Finance Act 2025) -- hauhusu B2B, mauzo nje ya nchi, wala malipo taslimu.
- shown fact 2: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok

### 16. `v21_72e1fdbee850`

ANSWER_3F, rule AN12, topic vat, reply renewed

- **message:** Tukimtumia kampuni invoice ya matibabu ya wafanyakazi wake, VAT inaandikwa vipi?
- shown fact 1: Daktari au kliniki inatozwa VAT? Huduma za afya ni msamaha zikitolewa na taasisi iliyoidhinishwa na Serikali NA mtaalamu aliyesajiliwa. Kusajili VAT kwa huduma zilizosamehewa tu: haijathibitishwa, uliza TRA.
- shown fact 2: Maelezo ya maandishi ya ajira: mkataba wenye yote hayo unatosha, hakuna hati nyingine. Mwajiri ayahifadhi miaka 5 baada ya mfanyakazi kuacha kazi. Hayahitajiki kwa anayefanya kazi chini ya siku 6 kwa mwezi. Mwajiri asipoweza kuonyesha mkataba, yeye ndiye anayethibitisha masharti ya ajira (ELRA).
- shown fact 3: Fomu P45 inatumika Tanzania? Fomu P45 ni ya Uingereza. Tanzania ajira inapoisha, mwajiri humpa mfanyakazi cheti cha zuio (withholding certificate) ndani ya siku 30 tangu ajira iishe (Sheria ya Kodi ya Mapato).
- **reply:** Huduma za afya zimesamehewa VAT zikitolewa na taasisi iliyoidhinishwa na Serikali na mtaalamu aliyesajiliwa.

VERDICT: ok
