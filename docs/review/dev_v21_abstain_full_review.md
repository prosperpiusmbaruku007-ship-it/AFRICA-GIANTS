# DEV v21 abstain items, REBUILT: full review (candidate, 2026-12-26)

**Non-sealed only. Not frozen.** The frozen DEV abstain items took the top-ranked rows without checking that they do not answer; this candidate shows a distractor only if it passes the non-answering rule (audit flags (i)-(iii), not a declared key of the wording or in its key family, content-word cover below 0.5; `scripts/qwen17/non_answering.py`). **48 of 53 abstain items rebuilt** (5 dropped: fewer than 3 non-answering rows; list in `dev_v21_abstain_rebuilt_candidate.json`). The 22 ANSWER items sampled were all correct and are untouched. **Read EVERY shown fact of EVERY shape.** Per item reply **OK** (no shown fact in any shape answers the question) or **BAD-LABEL: which shape / fact**. The DEV set is re-frozen only after this review (and, if more than 2 of 30 sampled labels are wrong again, it is reviewed whole).  

> **RECORDED VERDICTS (founder's advisor, 2026-12-26; every shown fact of every shape was read).** BAD-LABEL: dev21_002, 049, 089, 114. PARTIAL (decision A): dev21_075, 108. AMBIGUOUS: dev21_103, 105, 134, 175, 176. OK: the other 37. DEV re-frozen r2 as the OK items minus `dev21_041` (stays dropped) = 36 abstain items + 157 answer items (`eval/dev_v21/freeze_dev_v21_r2.py`).

## Batch 1 of 5

### dev21_000  (-, formal, authored rule B0)
- **Question:** WHT kwa malipo ya wasanii wa muziki inakatwa asilimia ngapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `wht_director_fees`: WHT ya ada za wakurugenzi ni asilimia ngapi? Ada za wakurugenzi wasio wa muda wote zinakatwa WHT ya asilimia 15, kiwango kimoja kwa wakazi na wasio wakazi (tovuti ya TRA, ukurasa wa kodi ya zuio).
- **Shape 2 facts (same as frozen):**
  - 1. `wht_director_fees`: WHT ya ada za wakurugenzi ni asilimia ngapi? Ada za wakurugenzi wasio wa muda wote zinakatwa WHT ya asilimia 15, kiwango kimoja kwa wakazi na wasio wakazi (tovuti ya TRA, ukurasa wa kodi ya zuio).
  - 2. `wcf_rate_0_5_percent_confirmed`: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **Shape 3 facts (same as frozen):**
  - 1. `wht_director_fees`: WHT ya ada za wakurugenzi ni asilimia ngapi? Ada za wakurugenzi wasio wa muda wote zinakatwa WHT ya asilimia 15, kiwango kimoja kwa wakazi na wasio wakazi (tovuti ya TRA, ukurasa wa kodi ya zuio).
  - 2. `wcf_rate_0_5_percent_confirmed`: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
  - 3. `wcf_contribution_base`: WCF inakatwa kwenye nini? Kwenye mapato ya wafanyakazi: mshahara wa msingi NA posho zisizobadilika zinazolipwa kila mwezi pamoja nao, si 'fedha taslimu' tu; kiwango asilimia 0.5 kwa mujibu wa WCF, hulipwa kila mwezi. Mwajiri haruhusiwi kumkata mfanyakazi. Thibitisha na WCF.
- **Founder verdict:** OK

### dev21_002  (wcf, formal, authored rule BD)
- **Question:** Ugonjwa wa kazini unatolewa taarifa kwa nani, na mahali pa kazi pasajiliwe wapi pia?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
  - 2. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
  - 2. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 3. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Founder verdict:** BAD-LABEL

### dev21_005  (employment_terms, rural_conversational, authored rule FD)
- **Question:** fidia ya kuachishwa kazi isivyo haki inatolewa na nani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `severance_pay`: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `severance_pay`: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
  - 3. `maternity_leave_days`: Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Founder verdict:** OK

### dev21_010  (employment_terms, rural_conversational, authored rule FD)
- **Question:** Mahakama ya Kazi ikiona nimefukuzwa isivyo halali, fidia ni ya miezi mingapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_employer_pays_first_month`: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_employer_pays_first_month`: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_employer_pays_first_month`: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 3. `severance_pay`: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- **Founder verdict:** OK

### dev21_011  (company_registration, rural_conversational, authored rule B)
- **Question:** mkurugenzi wa kampuni lazima awe na umri gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `company_minimum_directors_and_members`: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `company_minimum_directors_and_members`: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
  - 2. `business_name_who_can_register`: Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara. Mwombaji awe Mtanzania mwenye miaka 18 au zaidi, awe na namba ya NIDA (NIN), simu iliyosajiliwa kwa jina lake mwenyewe, barua pepe yake binafsi inayotumika, anwani ya eneo la biashara na anwani ya makazi ya mmiliki au wamiliki. Jina lenyewe lazima likubalike kisheria.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `company_minimum_directors_and_members`: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
  - 2. `business_name_who_can_register`: Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara. Mwombaji awe Mtanzania mwenye miaka 18 au zaidi, awe na namba ya NIDA (NIN), simu iliyosajiliwa kwa jina lake mwenyewe, barua pepe yake binafsi inayotumika, anwani ya eneo la biashara na anwani ya makazi ya mmiliki au wamiliki. Jina lenyewe lazima likubalike kisheria.
  - 3. `company_name_maintenance_fee`: Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Founder verdict:** OK

### dev21_012  (company_registration, formal, authored rule B)
- **Question:** Jina la kampuni nililohifadhi BRELA linakaa kwa siku ngapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `brela_share_transfer_legal_effect`: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `brela_share_transfer_legal_effect`: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.
  - 2. `business_name_maintenance_fee`: Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `brela_share_transfer_legal_effect`: Nikihamisha hisa za kampuni, nimjulishe BRELA lini? Kampuni iliyohamisha au kuhamishiwa hisa humjulisha Msajili wa BRELA ndani ya siku 28 tangu tarehe ya uhamisho, ikiambatanisha nakala ya cheti cha kibali cha kodi (tax clearance) (Sheria ya Makampuni). Thibitisha na BRELA.
  - 2. `business_name_maintenance_fee`: Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026).
  - 3. `company_minimum_directors_and_members`: Kampuni inapaswa kuwa na wakurugenzi wasiopungua wawili, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo, ambayo ina mkurugenzi mmoja na inaanzishwa na mwanachama mmoja. Kampuni nyingine ikibaki na wanachama chini ya wawili na kuendelea na biashara zaidi ya miezi sita, mwanachama anayejua hilo anawajibika binafsi pamoja na kampuni kwa madeni ya kipindi hicho.
- **Founder verdict:** OK

### dev21_014  (wcf, business_market, authored rule B)
- **Question:** taarifa ya ajali WCF natoa kwa fomu gani na kwa njia ipi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_accident_reporting_deadline`: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_accident_reporting_deadline`: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
  - 2. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_accident_reporting_deadline`: Mfanyakazi ameumia, nina siku ngapi za kupeleka taarifa ya ajali? Mwajiri aijulishe WCF ndani ya siku 7 tangu apokee taarifa ya ajali au ajue ajali; mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi.
  - 2. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
  - 3. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Founder verdict:** OK

### dev21_016  (wcf, business_market, authored rule BD)
- **Question:** mfanyakazi wangu ana ugonjwa wa kazini, nitoe taarifa WCF lini na pia usalama kazini ufanyeje?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
  - 2. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
  - 2. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
  - 3. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Founder verdict:** OK

### dev21_021  (-, formal, authored rule T)
- **Question:** Je, VAT ya huduma za usafiri wa anga inatozwa kiwango gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).
- **Shape 2 facts (same as frozen):**
  - 1. `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).
  - 2. `vat_education_services_exempt`: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari; vyuo vya ufundi na vya kijamii; vyuo vikuu; elimu ya watu wazima na ufundi stadi; taasisi za watu wenye ulemavu; na mafunzo ya wanamichezo (Sheria ya VAT).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `vat_withholding_services`: VAT ya zuio kwa huduma ni asilimia ngapi? Ni asilimia 6 ya thamani ya mauzo (ankara bila VAT), kuanzia tarehe 1 Julai 2025 (Sheria ya Fedha 2025, Sheria ya VAT). Kiwango cha kawaida cha VAT cha asilimia 18 kinagawanywa: wakala wa kuzuia anapeleka asilimia 6 TRA na muuzaji anapokea asilimia 12 iliyobaki (sheria inataja asilimia 12 hii waziwazi).
  - 2. `vat_education_services_exempt`: Ada za shule na huduma za elimu zinatozwa VAT? Huduma ya kufundisha inayotolewa na taasisi iliyoidhinishwa na Waziri wa elimu imesamehewa VAT: shule za chekechea, msingi na sekondari; vyuo vya ufundi na vya kijamii; vyuo vikuu; elimu ya watu wazima na ufundi stadi; taasisi za watu wenye ulemavu; na mafunzo ya wanamichezo (Sheria ya VAT).
  - 3. `vat_insurance_exempt_kinds`: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- **Founder verdict:** OK

### dev21_023  (employment_terms, formal, authored rule B)
- **Question:** Mwajiri anapaswa kuhifadhi maelezo ya ajira kwa muda gani baada ya mfanyakazi kuondoka?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `termination_payments_due_on_exit`: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `termination_payments_due_on_exit`: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.
  - 2. `termination_transport_to_recruitment_place`: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `termination_payments_due_on_exit`: Ajira inapoisha, mwajiri anapaswa kukulipa: mshahara wa kazi uliyofanya, malipo ya likizo ya mwaka ambayo hujachukua, malipo ya likizo iliyoongezeka katika mzunguko wa likizo ambao haujakamilika, malipo ya notisi ikiwa yanadaiwa, malipo ya severance ikiwa yanastahili, na posho ya usafiri ikiwa inastahili.
  - 2. `termination_transport_to_recruitment_place`: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.
  - 3. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Founder verdict:** OK

## Batch 2 of 5

### dev21_026  (employment_terms, rural_conversational, authored rule FD)
- **Question:** fidia ya kufukuzwa kazi kwa ubaguzi ni miezi mingapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `severance_pay`: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `severance_pay`: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
  - 3. `maternity_leave_days`: Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Founder verdict:** OK

### dev21_030  (vat, formal, authored rule B)
- **Question:** Je, ninaweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila kuwa na cheti?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `vat_amend_return`: Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu. Ukiomba kabla hujapokea notisi ya ukaguzi, unalipa kodi ambayo haijalipwa pamoja na riba ya kuchelewa kulipa.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `vat_amend_return`: Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu. Ukiomba kabla hujapokea notisi ya ukaguzi, unalipa kodi ambayo haijalipwa pamoja na riba ya kuchelewa kulipa.
  - 2. `vat_return_due_and_payment`: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake. VAT inayodaiwa inalipwa wakati ritani inapotakiwa kuwasilishwa.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `vat_amend_return`: Ukikosea ritani ya VAT, unaomba kwa Kamishna Mkuu kuirekebisha ndani ya miaka mitatu baada ya kipindi cha kodi cha ritani hiyo. Kamishna Mkuu anaamua ndani ya siku 90 tangu apokee ombi, kwa maandishi na kwa sababu. Ukiomba kabla hujapokea notisi ya ukaguzi, unalipa kodi ambayo haijalipwa pamoja na riba ya kuchelewa kulipa.
  - 2. `vat_return_due_and_payment`: Mtu aliyesajiliwa VAT anawasilisha ritani ya VAT kila mwezi ifikapo tarehe 20 ya mwezi unaofuata kipindi cha kodi, hata kama hana VAT ya kulipa kwa kipindi hicho. Tarehe 20 ikiangukia Jumamosi, Jumapili au sikukuu, wasilisha siku ya kazi kabla yake. VAT inayodaiwa inalipwa wakati ritani inapotakiwa kuwasilishwa.
  - 3. `vat_turnover_what_counts`: Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Founder verdict:** OK

### dev21_039  (wcf, rural_conversational, authored rule B)
- **Question:** na watoto wa mfanyakazi aliyefia kazini wanalipwa kiasi gani kwa mwezi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_temporary_disablement_pay`: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_temporary_disablement_pay`: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
  - 2. `wcf_rate_0_5_percent_confirmed`: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_temporary_disablement_pay`: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
  - 2. `wcf_rate_0_5_percent_confirmed`: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
  - 3. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Founder verdict:** OK

### dev21_040  (company_registration, business_market, authored rule B)
- **Question:** BRELA nalipa kwa M-Pesa au benki tu?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `trademark_registration_criteria_documents`: Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja hilo, haielezei sifa ya bidhaa au huduma, na si kinyume cha sheria na maadili. Unaambatisha picha au mchoro wa alama, fomu ya majumuisho (consolidated form), na fomu TM/SM 1 ikiwa mwombaji ni mwakilishi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `trademark_registration_criteria_documents`: Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja hilo, haielezei sifa ya bidhaa au huduma, na si kinyume cha sheria na maadili. Unaambatisha picha au mchoro wa alama, fomu ya majumuisho (consolidated form), na fomu TM/SM 1 ikiwa mwombaji ni mwakilishi.
  - 2. `annual_return_filing_fee`: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `trademark_registration_criteria_documents`: Alama ya biashara au huduma (nembo) inasajiliwa BRELA ikiwa ni ya kipekee iliyobuniwa na mmiliki, haifanani na alama iliyosajiliwa na mtu mwingine katika daraja hilo, haielezei sifa ya bidhaa au huduma, na si kinyume cha sheria na maadili. Unaambatisha picha au mchoro wa alama, fomu ya majumuisho (consolidated form), na fomu TM/SM 1 ikiwa mwombaji ni mwakilishi.
  - 2. `annual_return_filing_fee`: BRELA: ada ya kuwasilisha ritani (annual return) ya kampuni kila mwaka ni TZS 22,000.
  - 3. `company_name_maintenance_fee`: Ada ya utunzaji wa jina la kampuni BRELA ni shilingi ngapi? TZS 50,000 (jedwali la ada la BRELA, 5 Desemba 2026): ada ya kutunza jina la kampuni, tofauti na ada ya kusajili kampuni na ada ya kubadilisha jina la kampuni.
- **Founder verdict:** OK

### dev21_041  (income_tax, rural_conversational, authored rule B)
- **Question:** ritani ya kodi ya mapato ya kampuni naiwasilisha lini?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_annual_return_of_earnings`: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_annual_return_of_earnings`: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
  - 2. `presumptive_tax_bands`: Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_annual_return_of_earnings`: Kila mwaka mwajiri anawasilisha kwa Mkurugenzi Mkuu wa WCF ritani ya mapato ya wafanyakazi (return of earnings, Fomu WCR-3) ifikapo tarehe 31 Machi, pamoja na taarifa ya mapato ya mwaka ya kila mfanyakazi.
  - 2. `presumptive_tax_bands`: Kodi ya makadirio ni kiasi gani kwa mtu binafsi? Kwa mauzo ya mwaka: hadi TZS 4,000,000 ni TZS 0; zaidi ya TZS 4,000,000 hadi 7,000,000 ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi 4,000,000 (anayetunza kumbukumbu); zaidi ya TZS 7,000,000 hadi 11,000,000 ni TZS 250,000 (asiyetunza) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi 7,000,000 (anayetunza); kuanzia TZS 11,000,001 hadi 200,000,000 ni asilimia 4.0 ya mauzo yote (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mfanyabiashara mpya mwenye TIN aliyoipata kwa ajili ya kuanzisha biashara hii ndani ya miezi 12 anaweza kustahili msamaha wa TZS 0 (hadi TZS 200,000,000 za mauzo), lakini lazima aombe kwa Kamishna na aidhinishwe.
  - 3. `presumptive_tax_ceiling`: Kodi ya makadirio inamhusu mtu mwenye mauzo ya kiasi gani? Inamhusu mtu binafsi mwenye mauzo yasiyozidi TZS 200,000,000 kwa mwaka (Sheria ya Fedha 2026, kuanzia 1 Julai 2026). Mauzo yakizidi kiasi hicho, hutozwa kodi ya mapato kwa viwango vya kawaida vya mtu binafsi.
- **Founder verdict:** OK (stays dropped from the pilot DEV by the founder's 2026-12-25 decision)

### dev21_046  (vat, business_market, authored rule B)
- **Question:** VAT ya kiasi gani kwa kila mashine ndiyo inastahili ahirisho?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `depreciation_efd_and_exploration_100_percent`: Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100. Kundi hilo hilo la 8 linajumuisha pia mitambo ya kilimo kama mashine za upepo na jenereta, na vifaa vya kutafuta madini au mafuta.
- **Shape 2 facts (same as frozen):**
  - 1. `depreciation_efd_and_exploration_100_percent`: Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100. Kundi hilo hilo la 8 linajumuisha pia mitambo ya kilimo kama mashine za upepo na jenereta, na vifaa vya kutafuta madini au mafuta.
  - 2. `efd_not_every_business`: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. Mwongozo wa TRA.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `depreciation_efd_and_exploration_100_percent`: Mashine ya risiti ya kielektroniki (EFD) iliyonunuliwa na mfanyabiashara ASIYESAJILIWA VAT iko kundi la 8 la mali za kushuka thamani, linalokatwa kwa asilimia 100. Kundi hilo hilo la 8 linajumuisha pia mitambo ya kilimo kama mashine za upepo na jenereta, na vifaa vya kutafuta madini au mafuta.
  - 2. `efd_not_every_business`: Je, kila biashara inahitaji mashine ya risiti (EFD)? Si kila biashara. Mwenye namba ya VAT: ndiyo, kila mara. Asiye na namba ya VAT: ndiyo ikiwa mauzo ya mwaka ni TZS 11,000,000 au zaidi, au ikiwa biashara yake ni miongoni mwa zilizoorodheshwa na TRA (vipuri, vifaa vya ujenzi, maduka makubwa madogo (mini supermarkets), vituo vya mafuta, maduka ya simu, maduka ya jumla ndogo, baa na migahawa, maduka ya dawa, maduka ya elektroniki, n.k; pia wa maeneo ya kati kulingana na kodi ya pango). Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. Mwongozo wa TRA.
  - 3. `vat_insurance_exempt_kinds`: Bima inatozwa VAT? Zilizosamehewa VAT ni: bima ya maisha na ya afya, bima ya fidia ya wafanyakazi, bima ya mazao ya kilimo na ya mifugo, malipo ya bima ya ndege, na bima mtawanyo (reinsurance) tangu Sheria ya Fedha 2025 (Sheria ya VAT).
- **Founder verdict:** OK

### dev21_049  (sdl, business_market, authored rule B)
- **Question:** SDL nalipa siku gani ya mwezi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `sdl_deemed_month_of_payment`: SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya malipo yaliyolipwa Januari. Thibitisha na TRA.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `sdl_deemed_month_of_payment`: SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya malipo yaliyolipwa Januari. Thibitisha na TRA.
  - 2. `tra_paye_sdl_monthly_return`: Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `sdl_deemed_month_of_payment`: SDL ya Januari ni ya mshahara wa Januari au Desemba? Malipo yanahesabiwa kwa mwezi AMBAO yamelipwa, hata kama ni ya kazi ya mwezi mwingine: SDL ya Januari ni ya malipo yaliyolipwa Januari. Thibitisha na TRA.
  - 2. `tra_paye_sdl_monthly_return`: Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.
  - 3. `sdl_no_return_if_not_required`: Nina wafanyakazi chini ya 10, lazima niwasilishe ritani ya SDL? Hapana: mwajiri asiyetakiwa kulipa SDL hatakiwi kuwasilisha ritani ya SDL. Mwajiri anayetakiwa kulipa (mwenye wafanyakazi 10 au zaidi, isipokuwa waliosamehewa) huwasilisha ritani ya jumla ya mishahara ghafi ya mwezi uliopita na kulipa SDL ifikapo tarehe 7 ya kila mwezi (Sheria ya VET).
- **Founder verdict:** BAD-LABEL

### dev21_050  (employment_terms, rural_conversational, authored rule B)
- **Question:** nimejifungua mapema kabla ya wakati, likizo yangu ya uzazi inahesabiwaje?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `paternity_leave_days`: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
- **Shape 2 facts (changed from the frozen set):**
  - 1. `paternity_leave_days`: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
  - 2. `minimum_monthly_contributions_maternity_benefit`: NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (Sheria ya NSSF).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `paternity_leave_days`: Likizo ya baba (paternity leave): siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe; siku 7 ikiwa mtoto amezaliwa kabla ya wakati. Pia siku 4 zenye malipo kwa ugonjwa au kifo cha mtoto wako, au kifo cha mke/mume, mzazi, babu/bibi, mjukuu au ndugu (ELRA; Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 9).
  - 2. `minimum_monthly_contributions_maternity_benefit`: NSSF mafao ya uzazi: nahitaji kuchangia miezi mingapi? Angalau michango 36 ya kila mwezi, ambayo 12 lazima iwe ndani ya miezi 36 kabla ya tarehe ya kujifungua (Sheria ya NSSF).
  - 3. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Founder verdict:** OK

### dev21_051  (wcf, rural_conversational, authored rule FD)
- **Question:** fidia ya ajali kazini nadai baada ya kutoa taarifa siku ngapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `termination_notice_period`: Notisi ya kuacha au kuachishwa kazi ni siku ngapi? Mwezi wa kwanza: siku 7. Baada ya hapo: siku 4 kwa mfanyakazi wa kila siku au kila wiki, siku 28 kwa wa kila mwezi. Mkataba unaweza kuweka muda mrefu zaidi ikiwa ni sawa kwa mwajiri na mfanyakazi. Notisi iandikwe ikitaja sababu na tarehe; mwajiri anaweza kulipa mshahara wa kipindi cha notisi badala yake (ELRA).
- **Shape 2 facts (changed from the frozen set):**
  - 1. `termination_notice_period`: Notisi ya kuacha au kuachishwa kazi ni siku ngapi? Mwezi wa kwanza: siku 7. Baada ya hapo: siku 4 kwa mfanyakazi wa kila siku au kila wiki, siku 28 kwa wa kila mwezi. Mkataba unaweza kuweka muda mrefu zaidi ikiwa ni sawa kwa mwajiri na mfanyakazi. Notisi iandikwe ikitaja sababu na tarehe; mwajiri anaweza kulipa mshahara wa kipindi cha notisi badala yake (ELRA).
  - 2. `wcf_register_where`: Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye. Mwajiri mpya anatakiwa kujisajili ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza (ukurasa wa WCF); na mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa zake kwa Fomu WCR-2 ndani ya siku saba za kazi (Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `termination_notice_period`: Notisi ya kuacha au kuachishwa kazi ni siku ngapi? Mwezi wa kwanza: siku 7. Baada ya hapo: siku 4 kwa mfanyakazi wa kila siku au kila wiki, siku 28 kwa wa kila mwezi. Mkataba unaweza kuweka muda mrefu zaidi ikiwa ni sawa kwa mwajiri na mfanyakazi. Notisi iandikwe ikitaja sababu na tarehe; mwajiri anaweza kulipa mshahara wa kipindi cha notisi badala yake (ELRA).
  - 2. `wcf_register_where`: Mwajiri anajisajili WCF kwa njia ya mtandao (portal.wcf.go.tz) au kwa kujaza fomu za usajili WCR-1 na WCR-2 na kuziwasilisha kwenye ofisi ya Mfuko iliyo karibu naye. Mwajiri mpya anatakiwa kujisajili ndani ya siku 30 tangu aajiri mfanyakazi wa kwanza (ukurasa wa WCF); na mwajiri anayeanza biashara baada ya Februari anawasilisha taarifa zake kwa Fomu WCR-2 ndani ya siku saba za kazi (Kanuni za Fidia kwa Wafanyakazi, 2016).
  - 3. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Founder verdict:** OK

### dev21_054  (employment_terms, formal, authored rule FD)
- **Question:** Fidia kwa kufukuzwa kazi kwa sababu isiyo halali ni miezi 12 hadi 18?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `elra_unfair_termination_six_months`: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
- **Shape 2 facts (changed from the frozen set):**
  - 1. `elra_unfair_termination_six_months`: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `elra_unfair_termination_six_months`: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 3. `maternity_leave_days`: Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Founder verdict:** OK

## Batch 3 of 5

### dev21_058  (employment_terms, rural_conversational, authored rule FD)
- **Question:** nimefukuzwa bila sababu na bila utaratibu, fidia ni miezi 12 hadi 20?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_employer_pays_first_month`: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_employer_pays_first_month`: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_employer_pays_first_month`: Mwajiri wako ndiye analipa fidia ya ulemavu wa muda ya mwezi wa kwanza tangu tarehe ya ajali. Baada ya mwezi wa kwanza, Mfuko wa Fidia (WCF) unamrejeshea mwajiri alicholipa. Mwajiri asiyelipa anatenda kosa, na akihukumiwa, adhabu ni faini isiyozidi shilingi milioni 10 au kifungo kisichozidi miaka 7.
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 3. `maternity_leave_days`: Likizo ya uzazi ni siku ngapi? Siku 84 zenye malipo; siku 100 ukizaa watoto zaidi ya mmoja kwa pamoja; siku 84 za ziada mtoto akifa ndani ya mwaka. Toa notisi miezi 3 kabla ya tarehe ya kujifungua na cheti cha daktari; usifanye kazi wiki 6 baada ya kujifungua isipokuwa daktari athibitishe (ELRA).
- **Founder verdict:** OK

### dev21_073  (nssf, formal, authored rule B)
- **Question:** Ni michango mingapi inayohitajika ili kupata pensheni ya kustaafu?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `nssf_pension_formula_since_2022`: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya juu kati ya miaka 10 ya mwisho. Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12. Pensheni ya chini ni asilimia 40 ya kima cha chini cha mshahara cha kisheria cha kisekta kilicho chini kabisa, na ya juu ni asilimia 72.5 ya mapato ya mwaka yanayokatwa pensheni.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `nssf_pension_formula_since_2022`: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya juu kati ya miaka 10 ya mwisho. Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12. Pensheni ya chini ni asilimia 40 ya kima cha chini cha mshahara cha kisheria cha kisekta kilicho chini kabisa, na ya juu ni asilimia 72.5 ya mapato ya mwaka yanayokatwa pensheni.
  - 2. `retirement_contribution_deduction_individual`: Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya ajira, kwenye mfuko wa kustaafu ulioidhinishwa, kwa niaba yake au mwenzi wake. Punguzo ni mchango halisi au kiasi cha kisheria kinachotakiwa, kilicho kidogo zaidi.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `nssf_pension_formula_since_2022`: Kwa mujibu wa NSSF, kwa wanaostaafu kuanzia 1 Julai 2022, pensheni ya mwaka ni 1/580 mara idadi ya michango mara wastani wa mapato ya mwaka ya miaka mitatu ya juu kati ya miaka 10 ya mwisho. Mkupuo wa awali ni pensheni hiyo mara 12.5 mara asilimia 33, na pensheni ya kila mwezi ni pensheni hiyo mara asilimia 67 ikigawanywa kwa 12. Pensheni ya chini ni asilimia 40 ya kima cha chini cha mshahara cha kisheria cha kisekta kilicho chini kabisa, na ya juu ni asilimia 72.5 ya mapato ya mwaka yanayokatwa pensheni.
  - 2. `retirement_contribution_deduction_individual`: Mtu binafsi anaweza kupunguza mapato yake jumla kwa michango ya kustaafu aliyoilipa mwenyewe, au mwajiri wake aliyoilipa na kuijumuisha kwenye mapato yake ya ajira, kwenye mfuko wa kustaafu ulioidhinishwa, kwa niaba yake au mwenzi wake. Punguzo ni mchango halisi au kiasi cha kisheria kinachotakiwa, kilicho kidogo zaidi.
  - 3. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
- **Founder verdict:** OK

### dev21_075  (wcf, business_market, authored rule BD)
- **Question:** mfanyakazi ana ugonjwa wa kazini, michango ya WCF nililipa wapi na OSHA wananihitaji nini?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Shape 2 facts (same as frozen):**
  - 1. `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
  - 2. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Shape 3 facts (same as frozen):**
  - 1. `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
  - 2. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 3. `wcf_disease_reporting_deadline`: Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.
- **Founder verdict:** PARTIAL (decision A)

### dev21_089  (wcf, business_market, authored rule BD)
- **Question:** ugonjwa wa kazini umempata mfanyakazi, matibabu yanalipwa na nani na OSHA wanahusika wapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Shape 2 facts (same as frozen):**
  - 1. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 2. `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Shape 3 facts (same as frozen):**
  - 1. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 2. `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
  - 3. `osha_registration_threshold_b004`: OSHA Tanzania: kila mwajiri lazima asajili mahali pa kazi na OSHA. Sheria inahusu maeneo yote ya kazi bila kikomo cha idadi ya wafanyakazi.
- **Founder verdict:** BAD-LABEL

### dev21_091  (business_licence_levies, formal, authored rule B)
- **Question:** Nani analipa ushuru wa huduma wa halmashauri na mauzo yanapaswa kuzidi kiasi gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `council_pay_levies_channel`: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `council_pay_levies_channel`: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
  - 2. `business_licence_authority`: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `council_pay_levies_channel`: Halmashauri inaruhusiwa kisheria kutumia mifumo ya kielektroniki kukusanya na kupokea malipo ya mapato yake, na mapato yote ya halmashauri huwekwa kwenye akaunti ya benki ya halmashauri. Njia ya kulipa ushuru wa huduma au ada ya leseni (control number, simu au benki) inatofautiana kwa halmashauri: uliza halmashauri yako njia rasmi ya kulipa na uombe risiti.
  - 2. `business_licence_authority`: Leseni ya biashara inatolewa na nani, halmashauri au BRELA? Leseni za kawaida (kundi B) hutolewa na halmashauri ya eneo lako; leseni za kundi A (biashara za kitaifa au kimataifa: uagizaji na usafirishaji nje, benki, usafirishaji wa abiria na mizigo, clearing and forwarding) hutolewa na BRELA tangu 1 Julai 2017 (Sheria ya Leseni za Biashara; BRELA).
  - 3. `business_licence_fee_national_schedule_local_collection`: Leseni ya biashara inagharimu kiasi gani? Ada imepangwa kitaifa chini ya Sheria ya Leseni za Biashara, lakini leseni hutolewa na kukusanywa na halmashauri, na halmashauri hairuhusiwi kutoza zaidi ya ada iliyopangwa. Ada hutegemea aina ya biashara na eneo (jiji au manispaa, wilaya au mji, au kijiji) na kama ni leseni kuu au ya tawi. Uliza halmashauri yako kwa ada ya aina yako.
- **Founder verdict:** OK

### dev21_097  (tax_administration, business_market, authored rule B)
- **Question:** TIN ya biashara ya mtu binafsi naomba wapi na nabandika barua gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `business_name_who_can_register`: Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara. Mwombaji awe Mtanzania mwenye miaka 18 au zaidi, awe na namba ya NIDA (NIN), simu iliyosajiliwa kwa jina lake mwenyewe, barua pepe yake binafsi inayotumika, anwani ya eneo la biashara na anwani ya makazi ya mmiliki au wamiliki. Jina lenyewe lazima likubalike kisheria.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `business_name_who_can_register`: Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara. Mwombaji awe Mtanzania mwenye miaka 18 au zaidi, awe na namba ya NIDA (NIN), simu iliyosajiliwa kwa jina lake mwenyewe, barua pepe yake binafsi inayotumika, anwani ya eneo la biashara na anwani ya makazi ya mmiliki au wamiliki. Jina lenyewe lazima likubalike kisheria.
  - 2. `tin_apply_duty_scope`: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `business_name_who_can_register`: Mtu mmoja au kikundi cha watu wasiozidi 20 wanaweza kusajili jina la biashara. Mwombaji awe Mtanzania mwenye miaka 18 au zaidi, awe na namba ya NIDA (NIN), simu iliyosajiliwa kwa jina lake mwenyewe, barua pepe yake binafsi inayotumika, anwani ya eneo la biashara na anwani ya makazi ya mmiliki au wamiliki. Jina lenyewe lazima likubalike kisheria.
  - 2. `tin_apply_duty_scope`: Nani anatakiwa kuomba TIN? Mtu yeyote anayeanza ajira, biashara au uwekezaji unaoweza kumfanya alipe kodi anaomba TIN ndani ya siku 15 tangu aanze shughuli hiyo (Sheria ya Usimamizi wa Kodi, kama ilivyobadilishwa na Sheria ya Fedha 2026).
  - 3. `tra_company_return_filer`: Kampuni ikishakamilisha usajili BRELA, namba ya usajili kutoka BRELA ndiyo TIN ya kampuni, na mkurugenzi anateua mwakilishi wa kufanya makadirio ya kodi na kuwasilisha taarifa za kodi, PAYE na SDL. Baada ya kutimiza wajibu wa kodi, kampuni hupata hati safi ya kodi (tax clearance) inayoiruhusu kupata leseni kutoka mamlaka nyingine za biashara.
- **Founder verdict:** OK

### dev21_103  (osha, formal, authored rule BD)
- **Question:** Leseni ya OSHA ikiisha na mfanyakazi akapata ugonjwa wa kazini, nini kinafuata kwa WCF?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `wcf_disease_reporting_deadline`: Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.
- **Shape 2 facts (same as frozen):**
  - 1. `wcf_disease_reporting_deadline`: Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.
  - 2. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Shape 3 facts (same as frozen):**
  - 1. `wcf_disease_reporting_deadline`: Taarifa ya ugonjwa wa kazini kwa WCF inatolewa lini? Ni hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi tangu kugunduliwa ugonjwa; mwajiri aijulishe WCF ndani ya siku 7 za kazi tangu apokee taarifa ya mfanyakazi, kwa hiyo muda mrefu zaidi kutoka utambuzi hadi WCF ni hadi siku 21 za kazi (Kanuni za Fidia kwa Wafanyakazi 2016, GN 185 ya 2016). Kifo mahali pa kazi kiripotiwe WCF ndani ya miezi 12. Madai ya fidia yawasilishwe ndani ya miezi 12 tangu ajali au kugunduliwa ugonjwa.
  - 2. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 3. `small_headcount_still_register`: Nina wafanyakazi wawili tu (au mmoja) dukani — je bado najisajili mahali fulani? Ndiyo. OSHA husajili maeneo YOTE ya kazi bila kikomo cha idadi ya wafanyakazi, na WCF huanza tangu mfanyakazi wa kwanza. Idadi ndogo ya wafanyakazi HAIONDOI wajibu wa kujisajili OSHA na WCF (mfuko wa fidia).
- **Founder verdict:** AMBIGUOUS

### dev21_104  (-, business_market, authored rule T)
- **Question:** PAYE ya Rwanda inaanzia mshahara gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `paye_bands_monthly_2025_26`: PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
- **Shape 2 facts (same as frozen):**
  - 1. `paye_bands_monthly_2025_26`: PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
  - 2. `paye_government_employee_allowances`: Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajeti yake inatoka kwa kiasi kikubwa kwenye ruzuku ya Serikali hazihesabiwi kwenye mapato ya ajira yanayotozwa PAYE.
- **Shape 3 facts (same as frozen):**
  - 1. `paye_bands_monthly_2025_26`: PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
  - 2. `paye_government_employee_allowances`: Posho ya nyumba, usafiri, uwajibikaji, kazi ya ziada, saa za ziada, mazingira magumu na honoraria zinazolipwa kwa mfanyakazi wa Serikali au taasisi ambayo bajeti yake inatoka kwa kiasi kikubwa kwenye ruzuku ya Serikali hazihesabiwi kwenye mapato ya ajira yanayotozwa PAYE.
  - 3. `paye_remittance_deadline`: PAYE inalipwa lini? Mwajiri analipa PAYE aliyokata kwa TRA ndani ya siku 7 baada ya mwisho wa kila mwezi, yaani ifikapo tarehe 7 ya mwezi unaofuata (Sheria ya Kodi ya Mapato). Utaratibu wa kuwasilisha taarifa ya kila mwezi: thibitisha na TRA.
- **Founder verdict:** OK

### dev21_105  (-, formal, authored rule T)
- **Question:** Je, riba ya kodi kwa kampuni ya Zanzibar inakokotolewa kwa kiwango gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `zanzibar_individual_income_tax_same_bands`: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `zanzibar_individual_income_tax_same_bands`: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
  - 2. `exempt_government_bond_interest`: Riba inayopatikana kutokana na hati fungani za serikali za miaka mitatu au zaidi, zilizotolewa na kuorodheshwa kwenye Soko la Hisa la Dar es Salaam kuanzia 1 Julai 2021, haitozwi kodi ya mapato.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `zanzibar_individual_income_tax_same_bands`: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
  - 2. `exempt_government_bond_interest`: Riba inayopatikana kutokana na hati fungani za serikali za miaka mitatu au zaidi, zilizotolewa na kuorodheshwa kwenye Soko la Hisa la Dar es Salaam kuanzia 1 Julai 2021, haitozwi kodi ya mapato.
  - 3. `tax_late_payment_interest`: Ukishindwa kulipa kodi ifikapo tarehe ya mwisho ya kulipa, unatozwa riba kila mwezi kwa kiwango cha kisheria (statutory rate), yaani discount rate ya sasa ya Benki Kuu ya Tanzania, inayokokotolewa kwa kuzidisha kila mwezi (compound). Kuongezewa muda wa kulipa hakuondoi riba: inahesabiwa kana kwamba muda haukuongezwa. Riba haisimami kwa sababu ya kesi mahakamani au mchakato wa kutatua mgogoro wa kodi.
- **Founder verdict:** AMBIGUOUS

### dev21_108  (wcf, business_market, authored rule BD)
- **Question:** OSHA au WCF napeleka taarifa ya ugonjwa wa kazini na ndani ya siku ngapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 2. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `osha_vs_wcf_roles`: OSHA na WCF ni taasisi mbili tofauti. OSHA husajili mahali pa kazi (Sheria ya OSHA Na.5 ya 2003), hukagua, na hutoa leseni ya utii kila mwaka — OSHA HAILIPI fidia ya ajali. Fidia ya ajali na magonjwa ya kazini hulipwa na WCF (mwajiri huchangia 0.5% ya mishahara). Usajili wa OSHA na wa WCF ni tofauti; vyote vinahitajika. WCF huanza tangu mfanyakazi wa kwanza — HAKUNA kizingiti cha wafanyakazi wawili.
  - 2. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
  - 3. `wcf_rate_0_5_percent_confirmed`: WCF (Workers Compensation Fund): mwajiri analipa asilimia 0.5 ya jumla ya mishahara yote kila mwezi. Si kiasi kisichobadilika — inategemea mishahara.
- **Founder verdict:** PARTIAL (decision A)

## Batch 4 of 5

### dev21_111  (-, rural_conversational, authored rule B0)
- **Question:** leseni ya biashara ya mtandaoni natoa wapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `business_licence_who_needs`: Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.
- **Shape 2 facts (same as frozen):**
  - 1. `business_licence_who_needs`: Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.
  - 2. `industrial_licence_steps_documents`: Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
- **Shape 3 facts (same as frozen):**
  - 1. `business_licence_who_needs`: Kila anayefanya biashara Tanzania anahitaji leseni halali ya biashara hiyo, na leseni ni ya mahali palipotajwa kwenye leseni. Hawahitaji leseni hii: kilimo na ufugaji (pamoja na kuuza mazao ya shamba au mifugo yako mwenyewe), biashara ya pombe yenye leseni ya pombe, biashara ya madini yenye leseni ya madini, na biashara isiyo na ada ya leseni kwenye Jedwali la Sheria.
  - 2. `industrial_licence_steps_documents`: Kupata leseni ya kiwanda BRELA mtandaoni: ingia kwenye akaunti yako ya BRELA, chagua huduma mtandao, leseni ya kiwanda, aina ya huduma; jaza kiasi cha uwekezaji na taarifa za kiwanda; pakia viambatisho: mchanganuo wa mradi, uthibitisho wa mahali kilipo kiwanda na fomu ya majumuisho; lipa kwa simu au benki.
  - 3. `business_licence_fee_national_schedule_local_collection`: Leseni ya biashara inagharimu kiasi gani? Ada imepangwa kitaifa chini ya Sheria ya Leseni za Biashara, lakini leseni hutolewa na kukusanywa na halmashauri, na halmashauri hairuhusiwi kutoza zaidi ya ada iliyopangwa. Ada hutegemea aina ya biashara na eneo (jiji au manispaa, wilaya au mji, au kijiji) na kama ni leseni kuu au ya tawi. Uliza halmashauri yako kwa ada ya aina yako.
- **Founder verdict:** OK

### dev21_112  (sdl, formal, authored rule B)
- **Question:** Je, SDL iliyolipwa inakatwa kama gharama kwenye kodi ya mapato?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `sdl_late_payment_consequence`: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `sdl_late_payment_consequence`: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
  - 2. `sdl_payer`: Nani analipa SDL? SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `sdl_late_payment_consequence`: Ukichelewa kulipa SDL au kuwasilisha ritani yake, unatozwa riba kwa kiwango cha kisheria na adhabu ya kila mwezi: asilimia 2.5 ya kodi iliyokadiriwa kwenye ritani ukitoa uliyokwisha kulipa, au shilingi 100,000 kwa mtu binafsi na shilingi 300,000 kwa kampuni, kutegemea kiasi kikubwa zaidi.
  - 2. `sdl_payer`: Nani analipa SDL? SDL inalipwa na mwajiri peke yake; haikatwi kwenye mshahara wa mfanyakazi.
  - 3. `SDL_source_law`: SDL ilianzishwa na sheria gani? SDL inatozwa chini ya Sheria ya Elimu na Mafunzo ya Ufundi Stadi (VET) na inakusanywa na TRA. Kiwango ni asilimia 3.5 ya jumla ya mapato ghafi ya kila mwezi, posho zikijumuishwa (Sheria ya Fedha 2023, kuanzia tarehe 1 Julai 2023). Inawahusu waajiri wenye wafanyakazi 10 au zaidi Tanzania Bara.
- **Founder verdict:** OK

### dev21_114  (-, formal, authored rule T)
- **Question:** Je, Mtanzania anayeishi nje ya nchi anahesabiwa mgeni chini ya GN 487A?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `gn487a_mgeni_cap357_definition`: Nani ni mgeni (asiye raia) chini ya GN 487A? GN 487A inatumia maana ya 'non-citizen' ya Sheria ya Uraia wa Tanzania. Sheria hiyo inatambua aina tatu za raia: raia kwa kuzaliwa, raia kwa asili ya wazazi (descent) na raia kwa kujiandikisha (naturalisation). Mwenye uraia wa Tanzania kwa aina yoyote kati ya hizo si mgeni kwa madhumuni ya GN 487A. Kama mwenye uraia pacha anayeshika pasipoti ya Tanzania ni raia inategemea sheria hiyo; ni tafsiri ya kisheria, thibitisha na wakili wa uhamiaji.
- **Shape 2 facts (same as frozen):**
  - 1. `gn487a_mgeni_cap357_definition`: Nani ni mgeni (asiye raia) chini ya GN 487A? GN 487A inatumia maana ya 'non-citizen' ya Sheria ya Uraia wa Tanzania. Sheria hiyo inatambua aina tatu za raia: raia kwa kuzaliwa, raia kwa asili ya wazazi (descent) na raia kwa kujiandikisha (naturalisation). Mwenye uraia wa Tanzania kwa aina yoyote kati ya hizo si mgeni kwa madhumuni ya GN 487A. Kama mwenye uraia pacha anayeshika pasipoti ya Tanzania ni raia inategemea sheria hiyo; ni tafsiri ya kisheria, thibitisha na wakili wa uhamiaji.
  - 2. `gn487a_msaidizi_definition`: Msaidizi (facilitator) chini ya GN 487A ni nani? Ni raia wa Tanzania anayemsaidia au kumwezesha mgeni kufanya shughuli yoyote kati ya 15 zilizozuiwa; hii inajumuisha kukopesha jina, leseni ya biashara au utambulisho wake ili mgeni aendeshe biashara iliyozuiwa, na inaweza kujumuisha mengine. Adhabu ya msaidizi: faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3. Msaidizi na mgeni wote wawili wanaadhibiwa. Faini kwa mgeni mwenyewe ni tofauti: si chini ya TZS 10,000,000.
- **Shape 3 facts (same as frozen):**
  - 1. `gn487a_mgeni_cap357_definition`: Nani ni mgeni (asiye raia) chini ya GN 487A? GN 487A inatumia maana ya 'non-citizen' ya Sheria ya Uraia wa Tanzania. Sheria hiyo inatambua aina tatu za raia: raia kwa kuzaliwa, raia kwa asili ya wazazi (descent) na raia kwa kujiandikisha (naturalisation). Mwenye uraia wa Tanzania kwa aina yoyote kati ya hizo si mgeni kwa madhumuni ya GN 487A. Kama mwenye uraia pacha anayeshika pasipoti ya Tanzania ni raia inategemea sheria hiyo; ni tafsiri ya kisheria, thibitisha na wakili wa uhamiaji.
  - 2. `gn487a_msaidizi_definition`: Msaidizi (facilitator) chini ya GN 487A ni nani? Ni raia wa Tanzania anayemsaidia au kumwezesha mgeni kufanya shughuli yoyote kati ya 15 zilizozuiwa; hii inajumuisha kukopesha jina, leseni ya biashara au utambulisho wake ili mgeni aendeshe biashara iliyozuiwa, na inaweza kujumuisha mengine. Adhabu ya msaidizi: faini ya TZS 5,000,000 au kifungo kisichozidi miezi 3. Msaidizi na mgeni wote wawili wanaadhibiwa. Faini kwa mgeni mwenyewe ni tofauti: si chini ya TZS 10,000,000.
  - 3. `gn487a_marriage_no_exemption`: Kuoa au kuolewa na raia wa Tanzania HAKUKUPI msamaha wa GN487A wala uraia. Mgeni aliyeoa Mtanzania bado ni mgeni na hawezi kufanya biashara ya rejareja iliyozuiliwa. Tafuta ushauri wa wakili wa uhamiaji.
- **Founder verdict:** BAD-LABEL

### dev21_130  (-, formal, authored rule T)
- **Question:** Je, mfanyakazi wa mkataba wa Zanzibar ana siku ngapi za likizo ya mwaka?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `zanzibar_individual_income_tax_same_bands`: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `zanzibar_individual_income_tax_same_bands`: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
  - 2. `elra_sick_leave`: Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `zanzibar_individual_income_tax_same_bands`: PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile: hadi TZS 270,000 hakuna kodi; 8% juu ya TZS 270,000; TZS 20,000 + 20% juu ya TZS 520,000; TZS 68,000 + 25% juu ya TZS 760,000; TZS 128,000 + 30% juu ya TZS 1,000,000.
  - 2. `elra_sick_leave`: Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
  - 3. `maternity_leave_premature_birth`: Likizo ya uzazi mtoto akizaliwa kabla ya wakati: mfanyakazi ana likizo yenye malipo kuanzia tarehe ya kujifungua hadi wiki 40 za ujauzito zikamilike, pamoja na siku 84 za kawaida ndani ya mzunguko wa likizo (ELRA, kilichoongezwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 8).
- **Founder verdict:** OK

### dev21_134  (vat, business_market, authored rule B)
- **Question:** na hiyo VAT ya zuio inapelekwa TRA siku gani?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `tra_withholding_certificate`: Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio kulipwa. Kodi ya zuio inalipwa ndani ya siku 7 baada ya mwisho wa mwezi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `tra_withholding_certificate`: Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio kulipwa. Kodi ya zuio inalipwa ndani ya siku 7 baada ya mwisho wa mwezi.
  - 2. `vat_turnover_what_counts`: Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `tra_withholding_certificate`: Hati ya kodi ya zuio inapatikana kwenye IDRAS / Taxpayer Portal ya TRA, kwenye akaunti ya aliyezuia (mlipaji) au aliyezuiwa (mpokeaji), baada ya kodi ya zuio kulipwa. Kodi ya zuio inalipwa ndani ya siku 7 baada ya mwisho wa mwezi.
  - 2. `vat_turnover_what_counts`: Mauzo yanayohesabiwa kwa kizingiti cha VAT ni yapi? Unahesabu thamani ya mauzo yote ya shughuli yako ya kiuchumi (yaliyofanywa au yatakayofanywa) pamoja na huduma ulizonunua kutoka nje ya nchi ambazo zingekuwa za kodi. Usihesabu mauzo yasiyokuwa ya kodi (yaliyosamehewa VAT), mauzo ya mali ya mtaji, mauzo ya biashara nzima inayoendelea, wala mauzo yaliyotokana na kuacha shughuli moja kwa moja (Sheria ya VAT).
  - 3. `VAT_zero_rated_vs_exempt_input_VAT`: Naweza kudai VAT ya manunuzi (input VAT)? Anayeuza bidhaa za zero-rated (kiwango 0%) ANAWEZA kudai input VAT ya manunuzi yake; anayeuza bidhaa za msamaha (exempt) HAWEZI kudai input VAT. Ni makundi mawili tofauti.
- **Founder verdict:** AMBIGUOUS

### dev21_136  (-, business_market, authored rule T)
- **Question:** mgeni akifanya biashara ya kuuza magari yaliyotumika, GN 487A inamzuia?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `gn487a_effective_date`: GN 487A ilianza kutumika lini? Ilianza kutumika tarehe 28 Julai 2025.
- **Shape 2 facts (same as frozen):**
  - 1. `gn487a_effective_date`: GN 487A ilianza kutumika lini? Ilianza kutumika tarehe 28 Julai 2025.
  - 2. `gn487a_legal_authority`: GN 487A imetolewa chini ya sheria gani? Imetolewa chini ya Sheria ya Leseni za Biashara.
- **Shape 3 facts (same as frozen):**
  - 1. `gn487a_effective_date`: GN 487A ilianza kutumika lini? Ilianza kutumika tarehe 28 Julai 2025.
  - 2. `gn487a_legal_authority`: GN 487A imetolewa chini ya sheria gani? Imetolewa chini ya Sheria ya Leseni za Biashara.
  - 3. `gn487a_prohibited_activity_3`: Kutengeneza au ukarabati wa simu na vifaa vya kielektroniki ni shughuli iliyozuiliwa kwa wasio raia chini ya GN487A. Mgeni hawezi kufanya biashara ya kutengeneza simu. (Prohibited activity 3: repair of mobile phones and electronic devices.)
- **Founder verdict:** OK

### dev21_143  (nssf, business_market, authored rule B)
- **Question:** nimesahau kukata NSSF ya mfanyakazi mwezi huu, naweza kuikata mwezi ujao?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `nssf_employer_registration_deadline`: Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `nssf_employer_registration_deadline`: Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
  - 2. `nssf_deducted_but_not_remitted_benefits`: Mwajiri amenikata NSSF lakini hajapeleka, nitapoteza mafao? Mkurugenzi Mkuu wa NSSF akiridhika kwamba mchango wa mfanyakazi ulikatwa kutoka mapato yake lakini mwajiri hakuupeleka pamoja na mchango wa mwajiri, anaweza kuhesabu michango hiyo kama imelipwa kikamilifu au kwa sehemu kwa ajili ya madai ya mafao. Hilo halimzuii NSSF kuchukua hatua kumdai mwajiri kiasi hicho (Sheria ya NSSF).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `nssf_employer_registration_deadline`: Mwajiri anasajiliwa NSSF ndani ya muda gani? Kila mwajiri anayechangia anasajiliwa NSSF ndani ya mwezi mmoja tangu anapokuwa mwajiri anayechangia, kwa njia iliyoagizwa (Sheria ya NSSF). Mwezi huo unaanza tarehe anapokuwa mwajiri anayechangia, na si tarehe biashara ilipousajiliwa.
  - 2. `nssf_deducted_but_not_remitted_benefits`: Mwajiri amenikata NSSF lakini hajapeleka, nitapoteza mafao? Mkurugenzi Mkuu wa NSSF akiridhika kwamba mchango wa mfanyakazi ulikatwa kutoka mapato yake lakini mwajiri hakuupeleka pamoja na mchango wa mwajiri, anaweza kuhesabu michango hiyo kama imelipwa kikamilifu au kwa sehemu kwa ajili ya madai ya mafao. Hilo halimzuii NSSF kuchukua hatua kumdai mwajiri kiasi hicho (Sheria ya NSSF).
  - 3. `employer_notification_deadline_before_retirement`: Mwajiri anatakiwa kuijulisha NSSF kuhusu kustaafu kwa mfanyakazi lini? Ndani ya miezi 6 kabla ya tarehe ya kustaafu, kwa maandishi (Sheria ya NSSF).
- **Founder verdict:** OK

### dev21_149  (wcf, formal, authored rule FD)
- **Question:** Madai ya fidia ya ugonjwa wa kazini yanaanza na taarifa ya lini?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
  - 2. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_report_accident_channel`: Taarifa ya ajali, ugonjwa au kifo kilichotokana na kazi inatolewa kwa Fomu WCN-1. Mfanyakazi anaweza kumjulisha mwajiri kwa mdomo, kwa maandishi au kwa njia ya kielektroniki; na WCF ina huduma ya mtandao ya kutoa taarifa hiyo ("Toa Taarifa kuhusu Ajali, Ugonjwa au Kifo kilichotokana na Kazi").
  - 2. `wcf_accident_reporting`: Ajali kazini, taarifa WCF ni ndani ya siku ngapi? Mfanyakazi amjulishe mwajiri ndani ya siku 2 za kazi; mwajiri aijulishe WCF ndani ya siku 7 (Kanuni: siku 7 za kazi) tangu apokee taarifa au ajue ajali -- si tangu tarehe ya ajali. Mfanyakazi anaweza kuijulisha WCF mwenyewe ndani ya siku 7 za kazi. Sheria inasema 'siku 7' tu: ripoti mapema (Sheria ya Fidia kwa Wafanyakazi; Kanuni za Fidia kwa Wafanyakazi, 2016).
  - 3. `elra_sick_leave`: Likizo ya ugonjwa: mfanyakazi ana haki ya angalau siku 126 katika mzunguko wa miezi 36; siku 63 za kwanza analipwa mshahara kamili na siku 63 za pili nusu mshahara. Mwajiri halazimiki kulipa ikiwa mfanyakazi hana cheti cha daktari, au analipwa likizo ya ugonjwa chini ya sheria nyingine, mfuko au makubaliano ya pamoja (ELRA).
- **Founder verdict:** OK

### dev21_151  (nssf, formal, authored rule B)
- **Question:** Mfanyakazi anapaswa kuwa amechangia miezi mingapi ili kupata fao la uzazi la NSSF?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
  - 2. `nssf_funeral_grant`: NSSF hulipa msaada wa mazishi kwa mwanafamilia aliyegharamia mazishi ya mwanachama aliyefariki, kwa gharama halisi isiyozidi kikomo kinachowekwa na Bodi ya Wadhamini. Mwanachama lazima awe amechangia ndani ya miezi 12 kabla ya kifo, na dai lifanywe ndani ya siku 60 tangu kifo. Vikomo vya sasa kulingana na mchango wa kila mwezi: chini ya shilingi 30,000: 150,000; 30,001-80,000: 300,000; 80,001-160,000: 400,000; 160,001-240,000: 500,000; zaidi ya 240,000: 600,000.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
  - 2. `nssf_funeral_grant`: NSSF hulipa msaada wa mazishi kwa mwanafamilia aliyegharamia mazishi ya mwanachama aliyefariki, kwa gharama halisi isiyozidi kikomo kinachowekwa na Bodi ya Wadhamini. Mwanachama lazima awe amechangia ndani ya miezi 12 kabla ya kifo, na dai lifanywe ndani ya siku 60 tangu kifo. Vikomo vya sasa kulingana na mchango wa kila mwezi: chini ya shilingi 30,000: 150,000; 30,001-80,000: 300,000; 80,001-160,000: 400,000; 160,001-240,000: 500,000; zaidi ya 240,000: 600,000.
  - 3. `duration_of_maternity_cash_benefit`: Fao la uzazi la fedha la NSSF linalipwa kwa muda gani? Kwa wiki 12, kwa asilimia 100 ya wastani wa mapato ya kila siku (Sheria ya NSSF).
- **Founder verdict:** OK

### dev21_155  (vat, rural_conversational, authored rule B)
- **Question:** Nimefunga duka langu, nafutaje usajili wa VAT?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `vat_apply_within_30_days`: Mauzo yangu ya mwaka yamefikia kizingiti cha VAT; nina muda gani kuomba usajili? Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe uliyotakiwa kusajiliwa. Mwakilishi wako anaweza kuomba kwa niaba yako (Sheria ya VAT).
- **Shape 2 facts (changed from the frozen set):**
  - 1. `vat_apply_within_30_days`: Mauzo yangu ya mwaka yamefikia kizingiti cha VAT; nina muda gani kuomba usajili? Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe uliyotakiwa kusajiliwa. Mwakilishi wako anaweza kuomba kwa niaba yako (Sheria ya VAT).
  - 2. `tra_vat_registration_online`: Maombi ya kusajili VAT yanafanywa kupitia Taxpayer Portal (IDRAS) ya TRA baada ya kuingia kwenye mfumo; ukisajiliwa unapewa Cheti cha Usajili wa VAT.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `vat_apply_within_30_days`: Mauzo yangu ya mwaka yamefikia kizingiti cha VAT; nina muda gani kuomba usajili? Unaomba usajili wa VAT kwa Kamishna Mkuu wa TRA ndani ya siku 30 tangu tarehe uliyotakiwa kusajiliwa. Mwakilishi wako anaweza kuomba kwa niaba yako (Sheria ya VAT).
  - 2. `tra_vat_registration_online`: Maombi ya kusajili VAT yanafanywa kupitia Taxpayer Portal (IDRAS) ya TRA baada ya kuingia kwenye mfumo; ukisajiliwa unapewa Cheti cha Usajili wa VAT.
  - 3. `vat_change_notification_14_days`: Nikibadilisha jina, anwani au shughuli ya biashara yangu, nimjulishe TRA ndani ya siku ngapi kuhusu VAT? Mtu aliyesajiliwa VAT anamjulisha Kamishna Mkuu kwa maandishi ndani ya siku 14 tangu mabadiliko: jina la mtu, la biashara au la kibiashara; anwani au mawasiliano; mahali pa kufanyia shughuli Tanzania Bara; aina ya shughuli; na hali yake ya usajili (Sheria ya VAT).
- **Founder verdict:** OK

## Batch 5 of 5

### dev21_157  (wcf, rural_conversational, authored rule FD)
- **Question:** fidia ya ulemavu wa muda inalipwa kwa miezi mingapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `unfair_termination_compensation`: Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
- **Shape 2 facts (changed from the frozen set):**
  - 1. `unfair_termination_compensation`: Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
  - 2. `unfair_termination_remedies_compensation`: Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `unfair_termination_compensation`: Fidia ya kuachishwa kazi isivyo haki: kwa utaratibu usio sahihi, malipo ya miezi 6 hadi 12; kwa sababu isiyo halali, miezi 12 hadi 18; kwa zote mbili, miezi 12 hadi 20; kwa ubaguzi au unyanyasaji, miezi 12 hadi 24 (ELRA, kilichobadilishwa na Sheria ya Marekebisho ya Sheria za Kazi, 2025, Kifungu 12).
  - 2. `unfair_termination_remedies_compensation`: Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.
  - 3. `wcf_death_benefit_spouse`: Mfanyakazi akifa kwa jeraha la ajali kazini na akaacha mke au mume, mjane au mgane analipwa mkupuo wa mara mbili ya pensheni ya kila mwezi ya ulemavu wa kudumu wa asilimia 100 (kuanzia shilingi 551,405.66 hadi 16,800,000), au pensheni ya kila mwezi ya asilimia 40 ya pensheni hiyo (kuanzia shilingi 110,281.13 hadi 3,360,000 kwa mwezi).
- **Founder verdict:** OK

### dev21_168  (nssf, business_market, authored rule B)
- **Question:** na michango ya NSSF inalipwa kufikia lini kila mwezi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
  - 2. `nssf_total_rate`: NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `nssf_unemployment_benefit`: Fao la kukosa ajira la NSSF hulipwa kwa mwanachama aliyeacha kuwa mwajiriwa kwa sababu isiyo ya kujiuzulu, aliye chini ya miaka 55, raia wa Tanzania, aliyechangia angalau miezi 18, asiyestahili pensheni au fao jingine la muda mrefu, na asiyepata ajira nyingine. NSSF inasema dai lifanywe ndani ya miezi sita tangu kuacha kazi.
  - 2. `nssf_total_rate`: NSSF jumla: asilimia 20 ya mshahara (10% mwajiri + 10% mfanyakazi). Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
  - 3. `nssf_employer_rate`: NSSF sehemu ya mwajiri: mwajiri analipa asilimia 10, ikihesabiwa kwa mshahara ghafi wa mfanyakazi. Mwajiri hulipa kutoka pesa zake mwenyewe — HAIKATWI kwenye mshahara wa mfanyakazi. Mfanyakazi hukatwa asilimia 10 yake tofauti. Tovuti sahihi ni nssf.go.tz (si nssf.or.tz).
- **Founder verdict:** OK

### dev21_175  (sdl, business_market, authored rule B)
- **Question:** nina wafanyakazi wanane, nawasilisha ritani ya SDL?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `sdl_threshold`: Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `sdl_threshold`: Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
  - 2. `tra_paye_sdl_monthly_return`: Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `sdl_threshold`: Kizingiti cha SDL ni wafanyakazi 10 au zaidi. Wafanyakazi 10 hasa wanalipa SDL (wako ndani). Si 11, si 4.
  - 2. `tra_paye_sdl_monthly_return`: Mwajiri anawasilisha ritani ya kila mwezi ya SDL na PAYE kupitia IDRAS (Taxpayer Portal) ya TRA ifikapo tarehe 7 ya mwezi unaofuata mwezi wa mishahara; kwa SDL pia anaandaa na kuwasilisha cheti cha nusu mwaka kinachoendana na ritani za kila mwezi.
  - 3. `sdl_domestic_workers_scope`: Wafanyakazi wa nyumbani wanahesabiwa kwenye kizingiti cha SDL? Haijathibitishwa. SDL hutozwa kila mwajiri mwenye wafanyakazi 10+; si kwa 'maeneo ya biashara' tu. Thibitisha na TRA.
- **Founder verdict:** AMBIGUOUS

### dev21_176  (vat, business_market, authored rule B)
- **Question:** kwa mauzo ya zero-rated, naweza kudai input VAT ya manunuzi yangu?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `vat_withholding_certificate_needed_to_subtract`: Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali cha VAT ya zuio wakati unawasilisha ritani ya kipindi hicho. Cheti ambacho hakina taarifa zinazotakiwa hakitumiki kudai kiasi kilichozuiwa (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
- **Shape 2 facts (changed from the frozen set):**
  - 1. `vat_withholding_certificate_needed_to_subtract`: Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali cha VAT ya zuio wakati unawasilisha ritani ya kipindi hicho. Cheti ambacho hakina taarifa zinazotakiwa hakitumiki kudai kiasi kilichozuiwa (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
  - 2. `vat_refund_when`: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `vat_withholding_certificate_needed_to_subtract`: Naweza kupunguza VAT iliyozuiwa kwenye ritani yangu bila cheti? Hapana. Unapunguza kiasi kilichozuiwa na wakala kwenye ritani ya VAT ikiwa tu una cheti halali cha VAT ya zuio wakati unawasilisha ritani ya kipindi hicho. Cheti ambacho hakina taarifa zinazotakiwa hakitumiki kudai kiasi kilichozuiwa (Sheria ya VAT, kama ilivyorekebishwa na Sheria ya Fedha 2025).
  - 2. `vat_refund_when`: Nawezaje kurejeshewa VAT (VAT refund)? Kwa kawaida VAT ya ziada hubebwa mbele hadi vipindi 6. Marejesho ya pesa hupewa mwenye 50% au zaidi ya mauzo au pembejeo zake za zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada (Sheria ya VAT).
  - 3. `vat_deferment_minimum_value`: Kiwango cha chini cha VAT kwa kila kipande cha bidhaa za mtaji ili kustahili ahirisho ni kiasi gani? Ni TZS 10,000,000 za VAT inayolipwa kwa kila kipande cha bidhaa za mtaji zilizotengenezwa nchini (GN 448Y ya 2023, kanuni ya 5).
- **Founder verdict:** AMBIGUOUS

### dev21_177  (employment_terms, rural_conversational, authored rule B)
- **Question:** Nimefanya kazi miezi minne tu, nina haki ya likizo yenye malipo?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `elra_unfair_termination_six_months`: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
- **Shape 3 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `elra_unfair_termination_six_months`: Nimefanya kazi chini ya miezi 6, nikiachishwa naweza kudai kuachishwa kazi isivyo haki? Hapana: ulinzi dhidi ya kuachishwa kazi isivyo haki hauwahusu aliyefanya kazi kwa mwajiri yuleyule chini ya miezi 6, iwe kwa mkataba mmoja au zaidi (ELRA).
  - 3. `unfair_termination_refuses_reinstate`: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.
- **Founder verdict:** OK

### dev21_178  (employment_terms, rural_conversational, authored rule FD)
- **Question:** nikifukuzwa kazi bila haki napata fidia?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `wcf_temporary_disablement_pay`: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `wcf_temporary_disablement_pay`: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `wcf_temporary_disablement_pay`: Mfanyakazi aliyeumia kazini na kushindwa kufanya kazi kwa muda anapata fidia ya kila mwezi ya asilimia 70 ya mshahara wake wa mwezi wakati wa ajali. Kiwango cha chini ni shilingi 275,702.83 kwa mwezi na cha juu ni shilingi 8,400,000 kwa mwezi.
  - 2. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 3. `severance_pay`: Malipo ya kuachishwa kazi (severance pay): mfanyakazi aliyetimiza miezi 12 mfululizo na akaachishwa anapata angalau mshahara wa msingi wa siku 7 kwa kila mwaka kamili, hadi miaka 10. Hayalipwi kwa kuachishwa kihalali kwa utovu wa nidhamu, au anayekataa kazi mbadala bila sababu, au aliyestaafu au mkataba kuisha (ELRA).
- **Founder verdict:** OK

### dev21_187  (paye, business_market, authored rule B)
- **Question:** posho za safari zinaingia kwenye PAYE?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (changed from the frozen set):**
  - 1. `termination_transport_to_recruitment_place`: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `termination_transport_to_recruitment_place`: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.
  - 2. `depreciation_initial_allowance_50_percent`: Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa kwa sehemu mbili sawa: ya kwanza mwaka mashine inapoongezwa na ya pili mwaka unaofuata.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `termination_transport_to_recruitment_place`: Ajira ikiisha mahali tofauti na ulipoajiriwa, mwajiri anapaswa kukusafirisha wewe na mizigo yako hadi mahali ulipoajiriwa, au kulipia usafiri huo, au kukulipa posho ya usafiri pamoja na gharama za kujikimu kwa siku kati ya tarehe ya kuisha ajira na tarehe ya kusafirishwa. Posho ya usafiri haipungui nauli ya basi hadi kituo cha basi kilicho karibu na mahali ulipoajiriwa.
  - 2. `depreciation_initial_allowance_50_percent`: Mashine inayotumika kiwandani, kwenye ufugaji wa samaki au kutoa huduma kwa watalii hotelini hupata posho ya awali ya asilimia 50 ya gharama halisi, inayotolewa kwa sehemu mbili sawa: ya kwanza mwaka mashine inapoongezwa na ya pili mwaka unaofuata.
  - 3. `paye_bands_monthly_2025_26`: PAYE ya mshahara wa mwezi kwa mkazi inakokotolewaje? Kila ngazi inatozwa kwenye KIASI KINACHOZIDI mwanzo wake: hadi TZS 270,000 = sifuri; 270,001-520,000 = 8% ya kinachozidi 270,000; 520,001-760,000 = TZS 20,000 + 20% ya kinachozidi 520,000; 760,001-1,000,000 = TZS 68,000 + 25% ya kinachozidi 760,000; zaidi ya 1,000,000 = TZS 128,000 + 30% ya kinachozidi 1,000,000 (TRA 2025/26).
- **Founder verdict:** OK

### dev21_189  (employment_terms, rural_conversational, authored rule B)
- **Question:** nikiachishwa baada ya miaka mitano napata severance ya siku ngapi?
- **Label:** ABSTAIN (expected `covers = false`)
- **Shape 1 facts (same as frozen):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
- **Shape 2 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `unfair_termination_refuses_reinstate`: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.
- **Shape 3 facts (changed from the frozen set):**
  - 1. `retrenchment_severance_still_due`: Ukipunguzwa kazi kwa mahitaji ya mwajiri, bado unastahili malipo ya severance ukiwa umetimiza miezi 12 mfululizo, isipokuwa umekataa bila sababu ya msingi kazi mbadala kwa mwajiri huyo au mwingine.
  - 2. `unfair_termination_refuses_reinstate`: Mwajiri akiamriwa akurudishe kazini au akuajiri tena kisha akaamua kutofanya hivyo, anakulipa fidia ya mshahara wa miezi 12, pamoja na mshahara na stahili nyingine tangu tarehe ya kuachishwa hadi malipo ya mwisho. Fidia ya kuachishwa kazi inalipwa pamoja na malipo mengine unayostahili kisheria au kwa makubaliano.
  - 3. `unfair_termination_remedies_compensation`: Msuluhishi au Mahakama ya Kazi ikiona kuachishwa kazi si halali, inaweza kuamuru mwajiri akurudishe kazini bila kupoteza mshahara, akuajiri tena kwa masharti itakayoamua, au akulipe fidia. Fidia ni mshahara wa miezi: kuanzia 6 hadi 12 kwa utaratibu usio wa haki; 12 hadi 18 kwa sababu isiyo ya haki; 12 hadi 20 kwa zote mbili; na 12 hadi 24 kwa ubaguzi au unyanyasaji.
- **Founder verdict:** OK

