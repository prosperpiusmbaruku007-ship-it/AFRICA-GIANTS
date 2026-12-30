# v21 G2 batch 18 of 22: topic vs reply (36 rows)

Reader: **advisor**. NEW and re-rendered answer rows. The gate flagged none, so these are a random sample of the same population. Does the reply answer the question from the shown fact? Per row: **ok** or **BAD: reason**.

Read by the advisor; verdicts as in `advisor_verdicts_2026-12-30.md`.

Drawn from the CANDIDATE train file `0c116ef85861` (not frozen); a rebuild voids this sheet. The category holds 145 rows (planned 145).

### 1. `v21_e79fb5cf5b33`

COMPUTE, rule AN01, topic income_tax, new

- **message:** baada ya hasara miaka 4 mfululizo mwaka wa 5 tumepata mapato ya milioni 50, hasara tupunguze hadi kiasi gani
- shown fact 1: Hasara za kodi zinapunguzwaje baada ya miaka 4 mfululizo ya hasara? Baada ya miaka 4 mfululizo ya hasara ya kodi, ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo (Sheria ya Fedha 2024).
- shown fact 2: Ajira inapoisha, mwajiri anapaswa kukupa cheti cha huduma kilichowekwa kisheria. Cheti kinaonyesha jina lako, nafasi uliyofanyia kazi, na tarehe ulizofanya kazi (kuanzia hadi), na kinasainiwa na mwajiri.
- **reply:** Baada ya miaka 4 mfululizo ya hasara ya kodi ni asilimia 60 tu ya mapato ya mwaka wa 5 inayoweza kupunguzwa kwa hasara hizo: 60% × TZS 50,000,000 = TZS 30,000,000. Hivyo inayoweza kupunguzwa ni TZS 30,000,000.

VERDICT: ok

### 2. `v21_745c67bd3471`

YES_NO, rule AN08, topic vat, new

- **message:** company imenunua Vanguard ya kutembelea, VAT yake tunaidai TRA
- shown fact 1: Naweza kudai VAT ya pembejeo kwa gari la kampuni? Hapana kwa gari la abiria, vipuri au matengenezo yake, isipokuwa biashara yako ni kuuza, kukodisha au kusafirisha abiria na gari lilinunuliwa kwa kusudi hilo. Burudani nayo haidaiwi (Sheria ya VAT).
- **reply:** Hapana. VAT ya pembejeo haidaiwi kwa gari la abiria, vipuri au matengenezo yake.

VERDICT: ok

### 3. `v21_ff0c9baa2a82`

ANSWER_2F, rule AN12, topic trademarks_ip, new

- **message:** kesi ya pingamizi la trademark ikisikilizwa BRELA payment yake ni sh ngapi
- shown fact 1: Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zisizoonekana (kundi la 7) kwa 1 gawanya maisha yake ya matumizi. Makundi haya hutumia njia ya mstari ulionyooka.
- shown fact 2: Ada za alama ya biashara (trademark) BRELA: kusajili alama moja TZS 60,000; kuhuisha (renewal) TZS 30,000; mfululizo wa alama — ya kwanza TZS 60,000, zinazofuata TZS 30,000; kuhuisha mfululizo — ya kwanza TZS 30,000, zinazofuata TZS 10,000; taarifa ya pingamizi TZS 60,000; kujibu pingamizi TZS 50,000; kusikiliza pingamizi TZS 70,000; maelezo ya uamuzi TZS 50,000; kusajili mmiliki mpya TZS 50,000; kubadili mmiliki au mtumiaji TZS 50,000; kubadili anwani ya biashara TZS 20,000; kuvunja ubia TZS 50,000; kurejeshewa ada TZS 30,000; ada ya nyongeza kanuni 54 TZS 30,000; kiingizo kingine chochote TZS 10,000.
- **reply:** Kusikiliza pingamizi ni TZS 70,000.

VERDICT: ok

### 4. `v21_43686538c95c`

ANSWER_3F, rule AN13, topic nssf, new

- **message:** Faini ya kosa la NSSF ina ukomo gani?
- shown fact 1: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- shown fact 2: Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili. SI TZS 100,000 — kiwango hicho kimepitwa na wakati.
- shown fact 3: Kipindi cha miezi 12 kinachozunguka (rolling 12-month) katika kizingiti cha VAT ni nini? Kila mwezi, mauzo yako ya miezi 12 iliyoishia mwishoni mwa mwezi uliopita hulinganishwa na kizingiti. Mauzo ni thamani ya mauzo yote ya shughuli yako ya kiuchumi, bila mauzo ya mali ya mtaji (Sheria ya VAT).
- **reply:** Faini ya juu kabisa kwa kosa la NSSF ni TZS 10,000,000 (shilingi milioni kumi), au kifungo cha hadi miaka miwili, au vyote viwili.

VERDICT: ok

### 5. `v21_c0a8465c74ea`

ANSWER_3F, rule AN13, topic nssf, new

- **message:** Pensheni ya kustaafu ya NSSF inahitaji michango ya miaka mingapi?
- shown fact 1: Nauza bidhaa na huduma pamoja (mfano mkandarasi anayetoa vifaa na kazi), VAT ya zuio inakatwaje? VAT ya zuio kwa mauzo yenye bidhaa na huduma pamoja: tangu 1 Julai 2026, thamani inayozuiwa inagawanywa kwa uwiano wa 3:2 kati ya bidhaa na huduma (Sheria ya Fedha 2026). Kiwango cha bidhaa ni 3% na cha huduma ni 6%.
- shown fact 2: Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- shown fact 3: Umri wa kustaafu wa NSSF ni miaka mingapi? Ni miaka 60. Kustaafu mapema kunawezekana kuanzia miaka 55 kwa mwanachama aliye ndani ya miaka 5 kabla ya umri wa pensheni na aliyelipa angalau michango 180 ya kila mwezi; hii ni kanuni ya jumla kwa wanachama wote. Pensheni ya kustaafu inahitaji angalau miezi 180 (miaka 15) ya michango (Sheria ya NSSF).
- **reply:** Pensheni ya kustaafu inahitaji angalau miezi 180 (miaka 15) ya michango.

VERDICT: ok

### 6. `v21_4dd4dc6f7a94`

ANSWER_1F, rule AN01, topic income_tax, new

- **message:** mtoto kapata scholarship ya ada ya chuo full time, TRA wanaikata income tax
- shown fact 1: Kodi ya mapato haitozwi kwenye: ufadhili wa masomo au ruzuku ya elimu ya ada ya kusoma kwa muda wote katika taasisi ya elimu; posho ya matunzo au malezi ya mtoto kwa amri ya mahakama au makubaliano ya maandishi; na zawadi, urithi au wosia, isipokuwa pale sheria inapohitaji uingizwe kwenye mapato ya ajira, biashara au uwekezaji.
- **reply:** Hapana, kodi ya mapato haitozwi kwenye ufadhili wa masomo wa ada ya kusoma kwa muda wote katika taasisi ya elimu.

VERDICT: ok

### 7. `v21_a809392fa72e`

TWIN, rule AN16, topic employment_terms, new

- **message:** Mwajiri ndiye huthibitisha uhalali wa kumfukuza mtu, na akikataa kumrudisha hulipa nini?
- shown fact 1: Mwajiri akikuachisha kazi, ni yeye anayepaswa kuthibitisha kwamba kuachishwa kulikuwa halali: sababu ni ya kweli na ya haki (tabia, uwezo, kutoelewana kazini, au mahitaji ya mwajiri), na utaratibu wa haki ulifuatwa. Asipothibitisha, kuachishwa kunahesabiwa si halali.
- shown fact 2: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.
- **reply:** Mwajiri ndiye anayepaswa kuthibitisha kwamba kuachishwa kazi kulikuwa halali. Mwajiri akiamriwa akurudishe kazini kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12.

VERDICT: ok

### 8. `v21_eb7123d894bc`

ANSWER_1F, rule AN12, topic trademarks_ip, re rendered

- **message:** bana, BRELA na COSOTA tofauti yao ni nini?
- shown fact 1: Hakimiliki inasajiliwa wapi, na alama za biashara wapi? Mali bunifu Tanzania inagawanywa kati ya taasisi mbili. BRELA (Wakala wa Usajili wa Biashara na Leseni) inasimamia alama za biashara, hataza na miundo ya viwanda. COSOTA (Copyright Society of Tanzania) inasimamia hakimiliki na haki jirani (haki za ubunifu na haki jirani).
- **reply:** BRELA husimamia alama za biashara, hataza na miundo ya viwanda; COSOTA husimamia hakimiliki na haki jirani.

VERDICT: ok

### 9. `v21_006e7fbb2c91`

YES_NO, rule AN08, topic income_tax, new

- **message:** Risiti ya EFD inahitajika ili gharama ikatwe kwenye mapato?
- shown fact 1: Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji, isipokuwa muuzaji ni mtu asiye mkazi asiye na ofisi ya kudumu Tanzania, au yuko kwenye orodha ya Kamishna Mkuu ya wasiotakiwa kutoa risiti ya fiscal.
- shown fact 2: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
- **reply:** Ndiyo. Gharama ya bidhaa au huduma unayotaka kuikata kwenye mapato inapaswa kuthibitishwa kwa risiti ya fiscal (EFD au VFD) kutoka kwa muuzaji.

VERDICT: ok

### 10. `v21_b193a9a5a675`

YES_NO, rule AN08, topic income_tax, new

- **message:** Return ya kampuni yenye mapato ya TZS 400,000,000 inahitaji kupitiwa na CPA?
- shown fact 1: Weka leseni ya biashara mahali panapoonekana wazi kwenye eneo la biashara; afisa wa mamlaka ya leseni anaweza kuingia na kukuomba uionyeshe.
- shown fact 2: Kampuni inawasilisha return ya kodi ya mapato lini? Ndani ya miezi 6 baada ya mwisho wa mwaka wa mapato: kampuni ya kawaida (mwaka wa kalenda) kufikia 30 Juni ya mwaka unaofuata; mwaka tofauti ulioidhinishwa na Kamishna unahamisha tarehe. Si miezi 12, si 30 Septemba (hiyo ni awamu ya kodi). Mapato jumla zaidi ya TZS 100,000,000: return ipitiwe na CPA. Anayekaguliwa na CAG: miezi 9 (Sheria ya Kodi ya Mapato).
- **reply:** Ndiyo. Kampuni yenye mapato jumla zaidi ya TZS 100,000,000: return ipitiwe na CPA.

VERDICT: ok

### 11. `v21_d1d93e3a4bd2`

COMPUTE, rule AN01, topic non_citizen_rules, new

- **message:** ndugu 3 wa kitanzania wote wamepatikana na kosa la kumsaidia mgeni kufanya biashara iliyozuiwa, fine zao jumla ni ngapi, shop ilikuwa yao
- shown fact 1: Faini kwa raia wa Tanzania anayemsaidia mgeni kuvunja GN 487A ni kiasi gani? Ni TZS 5,000,000. Hii ni faini ya msaidizi (raia). Faini kwa mgeni mwenyewe ni si chini ya TZS 10,000,000.
- **reply:** Faini kwa raia anayemsaidia mgeni kuvunja GN 487A ni TZS 5,000,000: 3 × TZS 5,000,000 = TZS 15,000,000. Hivyo fine zao jumla ni TZS 15,000,000.

VERDICT: ok

### 12. `v21_aca9f56f7ce1`

ANSWER_2F, rule AN12, topic employment_terms, new

- **message:** company inataka lalamiko lake lililofutwa CMA lirejeshwe, masharti ni yapi
- shown fact 1: Kwa malalamiko, mlalamikaji asipohudhuria kikao cha usuluhishi, msuluhishi anaweza kulifuta; upande mwingine usipohudhuria, msuluhishi anaweza kuliandika kuwa limeshindikana. Lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.
- shown fact 2: Gawio (dividend) linakatwa kodi ya zuio asilimia ngapi? Kampuni iliyoorodheshwa Soko la Hisa la Dar es Salaam: 5%; kampuni mkazi kwenda kampuni mkazi inayomiliki 25% au zaidi: 5%; kampuni nyingine: 10%. 15% si kiwango cha gawio; ni vilevile kwa mpokeaji asiye mkazi. Mkataba wa kodi mara mbili unaweza kubadilisha: thibitisha na TRA. Mtu binafsi anayelipa nje ya biashara hahusiki (Sheria ya Kodi ya Mapato).
- **reply:** Lalamiko lililofutwa linaweza kurejeshwa na CMA ikiwa ombi limetolewa kwa utaratibu na kuna sababu nzuri ya kutohudhuria.

VERDICT: ok

### 13. `v21_442e2af27087`

YES_NO, rule AN08, topic osha, new

- **message:** kukosa OSHA registration kunaweza kuniletea kifungo
- shown fact 1: Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii ni ipi? Faini ya TZS 1,000,000 hadi TZS 5,000,000, AU kifungo hadi miezi 12, AU vyote viwili; kosa linaloendelea ni faini ya hadi TZS 100,000 kwa kila siku (Sheria ya Afya na Usalama Mahali pa Kazi).
- shown fact 2: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- **reply:** Ndiyo. Kuendesha mahali pa kazi bila usajili wa OSHA au bila leseni ya utii: faini ya TZS 1,000,000 hadi TZS 5,000,000, au kifungo hadi miezi 12, au vyote viwili.

VERDICT: ok

### 14. `v21_8c8a5f1c9cd0`

ANSWER_3F, rule AN13, topic tax_administration, new

- **message:** shamba la milioni 20 likihamishwa jina, stamp duty yake ni ya asilimia gani
- shown fact 1: Ushuru wa stempu wa kuhamisha ardhi au majengo ni kiasi gani? Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000 (Sheria ya Ushuru wa Stempu, Jedwali).
- shown fact 2: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- shown fact 3: Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye. Mwajiri mpya anatakiwa kujisajili ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza (ukurasa wa WCF); na mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa zake kwa Fomu WCR-2 ndani ya siku saba za kazi (Kanuni za Fidia kwa Wafanyakazi, 2016).
- **reply:** Ushuru wa stempu wa kuhamisha ardhi au majengo ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000.

VERDICT: ok

### 15. `v21_16db3b31b323`

COMPUTE, rule AN01, topic income_tax, new

- **message:** sina VAT na nimenunua mashine ya EFD kwa laki 6, kwenye kodi ya mapato nakata ngapi, receipt ya supplier ninayo
- shown fact 1: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- shown fact 2: Gharama ya kununua EFD inakatwa vipi kwenye kodi ya mapato? Kwa mfanyabiashara asiyesajiliwa VAT, mashine ya EFD iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100. Kundi hilo lina pia mitambo ya kilimo kama mashine za upepo na jenereta, na vifaa vya kutafuta madini au mafuta.
- **reply:** Kwa mfanyabiashara asiyesajiliwa VAT, mashine ya EFD iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100: 100% × TZS 600,000 = TZS 600,000. Hivyo mashine ya EFD inakatwa TZS 600,000.

VERDICT: ok

### 16. `v21_50e406f7aaa6`

ANSWER_1F, rule AN01, topic company_registration, new

- **message:** nipe step za kusajili company online BRELA mimi mwenyewe bila lawyer
- shown fact 1: Kusajili kampuni BRELA mtandaoni: tembelea brela.go.tz au bos.brela.go.tz; ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki. Ombi linashughulikiwa baada ya malipo kupokelewa.
- **reply:** Ingia kwenye akaunti yako au tengeneza akaunti; chagua huduma mtandao, kisha kampuni, aina ya huduma na aina ya kampuni; jaza taarifa za kampuni; pakia viambatisho; lipa kwa simu au benki.

VERDICT: ok

### 17. `v21_f6ca86e421a1`

TWIN, rule AN18, topic trademarks_ip, new

- **message:** mgeni anasajili brand yake kupitia nani, na permit ya mwekezaji ni class gani, company bado haijafunguliwa
- shown fact 1: Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomiliki alama hutumia kitambulisho cha NIDA cha mmoja wa wafanyakazi wake kufungua akaunti.
- shown fact 2: Kibali cha ukazi Class A ni cha nani? Ni cha wawekezaji wa kigeni wanaojiajiri.
- **reply:** Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kibali cha ukazi Class A ni cha wawekezaji wa kigeni wanaojiajiri.

VERDICT: ok

### 18. `v21_5be509386b9f`

MULTI_LIMB, rule AN15, topic company_registration, new

- **message:** kiwanda cha milioni 60 ni kidogo au kikubwa kwa BRELA, na application inahitaji viambatisho gani
- shown fact 1: BRELA inaainisha viwanda kuwa vidogo (uwekezaji usiozidi shilingi 100,000,000) na vikubwa (uwekezaji unaozidi shilingi 100,000,000), na hutoa leseni ya kiwanda baada ya ombi la mtandaoni.
- shown fact 2: Gharama ya kununua gari la barabarani lisilo la kibiashara inayozidi shilingi milioni 30 haitambuliwi kwa kukokotoa kushuka thamani; ziada hiyo haikatwi.
- shown fact 3: Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- **reply:** Viwanda vidogo ni vya uwekezaji usiozidi shilingi 100,000,000. Pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho.

VERDICT: ok

### 19. `v21_8b45cb043b94`

YES_NO, rule AN08, topic employment_terms, new

- **message:** Likizo ya baba inalipwa mshahara?
- shown fact 1: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
- shown fact 2: Hazina VAT: vitabu vya picha na vya kuchora au kupaka rangi vya watoto, ramani na chati za bahari, karatasi za maswali na za majibu ya mtihani, na chati na michoro ya kufundishia.
- shown fact 3: Ukishalipa kodi kupitia Taxpayer Portal ya TRA, risiti ya malipo inatolewa kiotomatiki kwenye portal; unaweza pia kuichukua kwenye ofisi ya TRA baada ya kulipa.
- **reply:** Ndiyo. Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe.

VERDICT: ok

### 20. `v21_2978f7772062`

YES_NO, rule AN08, topic income_tax, new

- **message:** Majengo ya kudumu ya kilimo hushuka thamani kwa asilimia 20?
- shown fact 1: Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5; mali zisizoonekana (kundi la 7) kwa 1 gawanya maisha yake ya matumizi. Makundi haya hutumia njia ya mstari ulionyooka.
- shown fact 2: Likizo bila malipo: baada ya ombi la maandishi na kwa masharti ya kanuni, mwajiri anaweza kumpa mfanyakazi likizo bila malipo isiyozidi siku 30; inaweza kuongezwa kwa makubaliano ya pande mbili (Sheria ya Marekebisho ya Sheria za Kazi, 2025).
- **reply:** Ndiyo. Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka; majengo mengine ya kudumu (kundi la 6) asilimia 5.

VERDICT: ok

### 21. `v21_69a0a5506373`

ANSWER_3F, rule AN13, topic employment_terms, new

- **message:** nilikataa kazi mbadala ambayo employer alinipa wakati wa kupunguzwa, severance itanihusu
- shown fact 1: Mgeni hawezi kutuma maombi ya alama ya biashara moja kwa moja BRELA; anapitia wakala wa alama za biashara na huduma aliyepo nchini. Kampuni au shirika linalomiliki alama hutumia kitambulisho cha NIDA cha mmoja wa wafanyakazi wake kufungua akaunti.
- shown fact 2: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- shown fact 3: Shughuli ya 14 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Umiliki au uendeshaji wa mashine au vifaa vya kamari, isipokuwa ndani ya majengo ya kasino.
- **reply:** Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.

VERDICT: ok

### 22. `v21_9dadb30e6fee`

ANSWER_3F, rule AN13, topic business_licence_levies, new

- **message:** company ya kitaifa, license imeisha siku 5 tu, fine ya juu mahakamani ni sh ngapi
- shown fact 1: Pensheni ya ulemavu ya NSSF hulipwa kwa mwanachama aliye chini ya umri wa kustaafu mwenye ulemavu wa kudumu wa kupoteza theluthi mbili au zaidi ya uwezo wa kuchuma kipato, ikiwa amechangia miezi 180, au angalau miezi 36 kati yake 12 au zaidi zikiwa ndani ya miezi 36 kabla ulemavu kuanza. Kiwango ni asilimia 30 ya wastani wa mapato ya mwezi, na asilimia 1 zaidi kwa kila miezi 12 ya michango zaidi ya 180. Kiwango cha chini ni asilimia 80 ya kima cha chini cha mshahara cha taifa.
- shown fact 2: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- shown fact 3: Mahakamani, ukithibitisha kuwa kosa lilitokea ndani ya siku 21 tangu leseni ilipoisha (au tangu ulipoanza biashara), faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.
- **reply:** Faini ya juu ni TZS 10,000 kwa biashara ya halmashauri na TZS 50,000 kwa biashara ya kitaifa au kimataifa.

VERDICT: ok

### 23. `v21_639bf672d598`

YES_NO, rule AN08, topic minimum_wage, new

- **message:** GN 605A ilitolewa na company ya PKF
- shown fact 1: GN 605A ni nini na nani aliitoa? Ni Amri ya Kima cha Chini cha Mshahara kwa Sekta Binafsi, 2025, iliyotolewa na Waziri anayehusika na masuala ya kazi (Waziri wa Nchi, Ofisi ya Waziri Mkuu: Kazi, Vijana, Ajira na Watu Wenye Ulemavu) chini ya Sheria ya Taasisi za Kazi, 13 Oktoba 2025; inaanza 1 Januari 2026. Si PKF wala kampuni ya ushauri.
- **reply:** Hapana. GN 605A iliyotolewa na Waziri anayehusika na masuala ya kazi chini ya Sheria ya Taasisi za Kazi, 13 Oktoba 2025.

VERDICT: ok

### 24. `v21_9c35a209f770`

COMPUTE, rule AN01, topic tax_administration, new

- **message:** Kiwanja cha TZS 12,000,000 kinahamishwa kwa jina langu; stempu ni kiasi gani?
- shown fact 1: Kusajili kampuni gharama ya kuanzia ni TZS 95,000; kuhifadhi jina ni TZS 50,000. Ngazi za ada kwa mtaji wa hisa (share capital): hadi TZS 1,000,000 ni TZS 95,000; zaidi ya TZS 1,000,000 hadi TZS 5,000,000 ni TZS 175,000; zaidi ya TZS 5,000,000 hadi TZS 20,000,000 ni TZS 260,000; zaidi ya TZS 20,000,000 hadi TZS 50,000,000 ni TZS 290,000; zaidi ya TZS 50,000,000 hadi TZS 100,000,000 ni TZS 400,000; zaidi ya TZS 100,000,000 hadi TZS 500,000,000 ni TZS 450,000; zaidi ya TZS 500,000,000 hadi TZS 1,000,000,000 ni TZS 500,000; zaidi ya TZS 1,000,000,000 hadi TZS 10,000,000,000 ni TZS 600,000; zaidi ya TZS 10,000,000,000 ni TZS 1,000,000. Kampuni isiyo na mtaji wa hisa ni TZS 500,000. Kubadili jina ni TZS 22,000.
- shown fact 2: NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (Sheria ya NSSF).
- shown fact 3: Ushuru wa stempu wa kuhamisha ardhi au majengo ni kiasi gani? Ni wa ngazi: asilimia 0.5 kwa TZS 100,000 za kwanza za thamani au malipo, kisha asilimia 1 kwa kinachozidi TZS 100,000 (Sheria ya Ushuru wa Stempu, Jedwali).
- **reply:** Ushuru wa stempu wa kuhamisha ardhi au majengo ni asilimia 0.5 kwa TZS 100,000 za kwanza: 0.5% × TZS 100,000 = TZS 500; kisha asilimia 1 kwa kinachozidi TZS 100,000: TZS 12,000,000 − TZS 100,000 = TZS 11,900,000, 1% × TZS 11,900,000 = TZS 119,000, TZS 500 + TZS 119,000 = TZS 119,500. Hivyo ushuru wa stempu ni TZS 119,500.

VERDICT: ok

### 25. `v21_2c64ee3b7db6`

ANSWER_1F, rule AN12, topic vat, re rendered

- **message:** oya mkuu, ile cheti ya zuio la VAT mnunuzi anatoa lini?
- shown fact 1: Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti kinatolewa si baadaye ya tarehe ambayo VAT inakuwa inalipwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, kuanzia 1 Julai 2026 (Sheria ya Fedha 2026 Kifungu 95). Hizi ni tarehe mbili tofauti. Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.
- **reply:** Cheti cha VAT ya zuio kinatolewa kabla ya, au siku ambayo, VAT inakuwa inalipwa; kinaonyesha TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango cha zuio na kiasi kilichozuiwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, tangu 1 Julai 2026.

VERDICT: ok

### 26. `v21_fb2727190bb3`

ANSWER_2F, rule AN12, topic company_registration, re rendered

- **message:** Ningependa kujua ni vipengele vipi vinavyoongoza uchaguzi wa muundo wa usajili wa biashara.
- shown fact 1: BRELA inasajili biashara katika aina gani za kisheria? Aina tatu kuu: (1) mmiliki mmoja (sole proprietorship), aliyesajiliwa kama jina la biashara chini ya Sheria ya Majina ya Biashara (Usajili); (2) ushirika (firm), unaosajiliwa pia kama jina la biashara chini ya sheria hiyo, ambapo firm ni watu wawili au zaidi walio kwenye ushirika; (3) kampuni yenye dhima ndogo, inayoanzishwa chini ya Sheria ya Makampuni. Uchaguzi kati ya jina la biashara na kampuni unategemea muundo wa kisheria na dhima unayotaka, si idadi ya wafanyakazi wala kiasi cha mtaji; hakuna kiwango cha wafanyakazi au mtaji kinacholazimisha kuanzisha kampuni. BRELA pia inasimamia alama za biashara, hataza na miundo ya viwanda (mali bunifu); hizo si aina za muundo wa biashara.
- shown fact 2: Mwanachama aliyefikia umri wa kustaafu (miaka 60) na kustaafu, lakini hajatimiza michango ya miezi 180, hulipwa mkupuo maalum badala ya pensheni. Kiasi huwekwa kwa fomula iliyoainishwa kwenye kanuni; kwa mujibu wa NSSF ni jumla ya michango pamoja na riba.
- **reply:** BRELA husajili biashara katika aina tatu za kisheria: mmiliki mmoja na ushirikiano (kama jina la biashara), na kampuni yenye dhima ndogo (chini ya Sheria ya Makampuni). Uchaguzi hutegemea muundo wa kisheria na dhima unayotaka.

VERDICT: ok

### 27. `v21_302d0654176d`

MULTI_LIMB, rule AN15, topic osha, new

- **message:** staff zaidi ya wangapi ndio nateua mwakilishi wa usalama, na kima cha chini ni kimoja kwa wote
- shown fact 1: Kima cha chini cha mshahara (GN 605A): hakina kiwango kimoja kwa nchi nzima — kila sekta ina chake, sekta 16. Mkulima / sekta ya kilimo ina kiwango chake tofauti na sekta nyingine.
- shown fact 2: Faini kwa raia wa Tanzania anayemsaidia mgeni kuvunja GN 487A ni kiasi gani? Ni TZS 5,000,000. Hii ni faini ya msaidizi (raia). Faini kwa mgeni mwenyewe ni si chini ya TZS 10,000,000.
- shown fact 3: Afisa wa usalama kazini: HAPANA, mwajiri halazimiki kumwajiri afisa maalum. Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao -- ni kuteua, si kuajiri mtu mpya. Kiwandani: mwakilishi 1 kwa kila wafanyakazi 50. Dukani au ofisini: 1 kwa kila 100. Mkaguzi anaweza kuagiza uteuzi hata kwa wafanyakazi 4 au chini ya hapo. Kamati ya usalama inahitajika ukiwa na wawakilishi 2 au zaidi. (NOT a professionally hired/dedicated 'safety officer'.)
- **reply:** Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi wa usalama na afya kutoka kwa wafanyakazi ulio nao. GN 605A haina kiwango kimoja cha mshahara kwa nchi nzima: kila sekta ina chake.

VERDICT: ok

### 28. `v21_738bca7402c5`

ANSWER_3F, rule AN13, topic business_licence_levies, new

- **message:** nauza mahindi yangu niliyolima sokoni mara moja moja, ushuru wa soko nadaiwa na receipt
- shown fact 1: Nani hatozwi ushuru wa soko? Jedwali la Sheria ya Fedha za Serikali za Mitaa linakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara, magulio yanayosimamiwa na halmashauri za vijiji, na wauzaji wadogo wa vyakula vilivyopikwa kama maandazi na samaki wa kukaanga. Ukiwa katika makundi haya na unadaiwa, omba maelezo kwa maandishi.
- shown fact 2: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya juu kati ya miaka 10 ya mwisho. Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12. Pensheni ya chini ni asilimia 40 ya kima cha chini cha mshahara cha kisheria cha kisekta kilicho chini kabisa, na ya juu ni asilimia 72.5 ya mapato ya mwaka yanayokatwa pensheni.
- shown fact 3: Cheti cha VAT ya zuio (VAT withholding certificate) kinatolewa lini, na VAT iliyozuiwa inalipwa lini? Cheti kinatolewa si baadaye ya tarehe ambayo VAT inakuwa inalipwa. Kiasi kilichozuiwa kinalipwa TRA ndani ya siku 10 baada ya mwisho wa kila kipindi cha kodi, kuanzia 1 Julai 2026 (Sheria ya Fedha 2026 Kifungu 95). Hizi ni tarehe mbili tofauti. Cheti kina TIN, namba ya usajili, maelezo ya mauzo, thamani, kiwango na kiasi kilichozuiwa.
- **reply:** Sheria inakataza halmashauri kutoza wakulima wanaouza mazao yao mara kwa mara.

VERDICT: ok

### 29. `v21_b672ff68be21`

ANSWER_1F, rule AN12, topic minimum_wage, reply renewed

- **message:** Nina hoteli ya nyota nne Arusha na wahudumu 12, mshahara wa chini wa mwezi kwa kila mmoja ni kiasi gani?
- shown fact 1: Viwango vya chini vya mshahara kwa mwezi vya baadhi ya sekta chini ya GN 605A ni vipi? Kilimo (mazao na mifugo): TZS 175,000. Hoteli za nyota 5 na 4: TZS 375,000. Baa, migahawa na hoteli na nyumba za wageni za nyota moja na mbili (Jedwali la Pili, kipengele 5(c)): TZS 195,000. Uchimbaji madini (utafutaji): TZS 695,000. Nishati ya kimataifa: TZS 765,900. Benki za biashara: TZS 733,000. Ujenzi Daraja la I: TZS 515,000. Mawasiliano ya simu: TZS 644,000. Viwanda: TZS 200,000.
- **reply:** Kima cha chini kwa hoteli za nyota 5 na 4 ni TZS 375,000 kwa mwezi (GN 605A).

VERDICT: ok

### 30. `v21_8dfad1b6aba4`

COMPUTE, rule AN01, topic company_registration, new

- **message:** Majina 6 ya biashara yanatunzwa mwaka huu; ada yake yote ni kiasi gani?
- shown fact 1: Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- **reply:** Ada ya kutunza jina la biashara ni TZS 5,000 kila mwaka: 6 × TZS 5,000 = TZS 30,000. Hivyo ada ya kutunza majina yote ni TZS 30,000.

VERDICT: ok

### 31. `v21_e847722392ca`

MULTI_LIMB, rule AN15, topic company_registration, new

- **message:** company inahitaji directors wangapi, na umri wao wa chini ni miaka mingapi
- shown fact 1: Kampuni inahitaji wakurugenzi wangapi angalau? Wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja (Sheria ya Makampuni). Mkurugenzi ni mtu aliyeteuliwa kwenye bodi; si lazima awe mfanyakazi wa kampuni.
- shown fact 2: Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **reply:** Kampuni inahitaji wakurugenzi wasiopungua wawili. Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni kama hajatimiza umri wa miaka 18.

VERDICT: ok

### 32. `v21_85703b13efd7`

ANSWER_2F, rule AN12, topic employment_terms, new

- **message:** nina contract ya miaka miwili na company imekiuka masharti vibaya, naweza kulipwa nini
- shown fact 1: Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa kwa sehemu mbili sawa: ya kwanza mwaka mashine inapoongezwa na ya pili mwaka unaofuata.
- shown fact 2: Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.
- **reply:** Mwajiri akikiuka kwa kiasi kikubwa masharti ya mkataba wa muda maalum, msuluhishi au Mahakama ya Kazi inaweza kuamuru akulipe fidia sawa na mshahara wa muda uliobaki wa mkataba.

VERDICT: ok

### 33. `v21_722173412fd7`

ANSWER_1F, rule AN12, topic company_registration, re rendered

- **message:** umri mkurugenzi kampuni
- shown fact 1: Mkurugenzi wa kampuni anatakiwa kuwa na umri gani angalau? Mtu hawezi kuteuliwa kuwa mkurugenzi wa kampuni ikiwa wakati wa kuteuliwa hajatimiza umri wa miaka 18 (Sheria ya Makampuni).
- **reply:** Mkurugenzi wa kampuni lazima awe na umri wa miaka 18 au zaidi wakati wa kuteuliwa (Sheria ya Kampuni).

VERDICT: ok

### 34. `v21_431ec9505943`

ANSWER_1F, rule AN01, topic withholding_tax, new

- **message:** nimekata withholding ya kodi ya pango mwezi huu, naipeleka TRA mwisho lini
- shown fact 1: Zuio la kodi (WHT) linapelekwa lini? Linapelekwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.
- **reply:** Linapelekwa ndani ya siku 7 baada ya mwisho wa mwezi wa kalenda.

VERDICT: ok

### 35. `v21_79ae9573c0a6`

ANSWER_2F, rule AN12, topic wcf, new

- **message:** nina mfanyakazi mmoja tu dukani, WCF nayo ni lazima au hadi wawe kumi kama SDL kwenye payroll
- shown fact 1: Kibali cha ukazi Class C ni cha nani? Ni cha watafiti, wastaafu, wamisionari, wafanyakazi wa zamani wanaomaliza shughuli zao, watu wanaopata matibabu, wajitolea, wanafunzi wa mafunzo kwa vitendo (intern), wahusika au mashahidi mahakamani, wanunuzi wa mali isiyohamishika, na makundi mengine yanayofanana; si cha wafanyakazi wa kigeni walioajiriwa.
- shown fact 2: WCF inawahusu waajiri gani? Inawahusu waajiri wote wa Tanzania Bara kuanzia mfanyakazi wa kwanza; hakuna kiwango cha chini cha wafanyakazi. Mchango ni asilimia 0.5 ya mapato ya mfanyakazi ya kila mwezi, yaani mshahara wa msingi na posho zisizobadilika zinazolipwa pamoja na mshahara, na unalipwa kila mwezi tangu mfanyakazi wa kwanza. SDL ni asilimia 3.5 ya jumla ya mapato ghafi ya kila mwezi (posho zote zikijumuishwa), kuanzia mfanyakazi wa 10.
- **reply:** WCF inawahusu waajiri wote wa Tanzania Bara kuanzia mfanyakazi wa kwanza; hakuna kiwango cha chini cha wafanyakazi.

VERDICT: ok

### 36. `v21_7c93b947de7d`

ANSWER_1F, rule AN01, topic non_citizen_rules, new

- **message:** supermarket ya mwekezaji wa nje imeguswa na marufuku ya rejareja
- shown fact 1: Shughuli ya 1 iliyozuiwa kwa wasio raia chini ya GN 487A ni ipi? Uuzaji wa bidhaa kwa jumla na rejareja, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.
- **reply:** Uuzaji wa bidhaa kwa jumla na rejareja umezuiwa kwa wasio raia, ukiondoa supermarket, maduka ya bidhaa maalum na vituo vya jumla vya wazalishaji wa ndani.

VERDICT: ok
