# Review: step2a_scope_about.json

**Status: not approved (awaiting: advisor).** Required reviews: advisor. Step-2A phrase bank (floors plan, 2026-12-06): SCOPE, ABOUT, QUALIFIER and JURISDICTION rows (SC01-SC06, AB01-AB04, U03, U04). For the ADVISOR (rule correctness); the founder samples naturalness.

How to review: read every line. A line is WRONG if it does not belong to its rule (the rule is in the heading), if its Swahili is not something a Tanzanian would write, or if it carries a real person's data. Each phrase becomes 2-5 training rows by MECHANICAL variants (an opener, a closer, lower case, a typo); a variant adds no content, so reading the phrases is reading every row's meaning. To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json` (Claude writes it when you say 'approved'); any edit to the bank voids it.

## SC01_oos_topics  (rule SC01, 25 phrases)

_Out-of-scope TOPICS (outside the tax/labour/registration scope the corpus covers). The system declines with the fixed scope reply._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Kodi ya faida ya mtaji kwenye uuzaji wa hisa ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 2 | formal | Naomba kujua ushuru wa forodha wa gari ninaloagiza kutoka Japan | other/other | oos=True, jurisdiction=unknown |
| 3 | formal | Je, transfer pricing inafanyaje kazi kwa kampuni zinazohusiana? | other/other | oos=True, jurisdiction=unknown |
| 4 | formal | Ushuru wa bidhaa (excise duty) wa pombe ni asilimia ngapi? | other/other | oos=True, jurisdiction=unknown |
| 5 | everyday | kodi ya majengo ninalipa kiasi gani kwa nyumba yangu ya kupangisha? | other/other | oos=True, jurisdiction=unknown |
| 6 | everyday | ushuru wa kuingiza mchele kutoka nje ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 7 | everyday | nifanyeje kupata kibali cha kuuza korosho nje ya nchi? | other/other | oos=True, jurisdiction=unknown |
| 8 | everyday | kodi ya mafuta ya petroli ni shilingi ngapi kwa lita? | other/other | oos=True, jurisdiction=unknown |
| 9 | business | tunataka kuagiza mashine kutoka China, ushuru wa bandari ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 10 | business | bei ya leseni ya udereva wa daladala ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 11 | business | riba ya mkopo wa benki kwa wafanyabiashara wadogo ni asilimia ngapi? | other/other | oos=True, jurisdiction=unknown |
| 12 | business | bima ya gari la biashara inagharimu kiasi gani kwa mwaka? | other/other | oos=True, jurisdiction=unknown |
| 13 | rural | kodi ya ardhi ya shamba langu nalipa kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 14 | rural | ushuru wa kupeleka mahindi sokoni mpakani nalipa wapi? | other/other | oos=True, jurisdiction=unknown |
| 15 | rural | faini ya kuegesha gari mjini ni shilingi ngapi? | other/other | oos=True, jurisdiction=unknown |
| 16 | rural | ada ya mnada wa ng'ombe ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 17 | mtaani | braza ushuru wa kuingiza simu kutoka Dubai ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |
| 18 | mtaani | mkuu capital gain tax inakatwa vipi nikiuza kiwanja? | other/other | oos=True, jurisdiction=unknown |
| 19 | mtaani | bana nipe mchanganuo wa ushuru wa bandari kwa container | other/other | oos=True, jurisdiction=unknown |
| 20 | mtaani | oya kodi ya majengo ya geto langu ni ngapi? | other/other | oos=True, jurisdiction=unknown |
| 21 | mix | what is the import duty kwa gari la mwaka 2015? | other/other | oos=True, jurisdiction=unknown |
| 22 | mix | how much is capital gains tax kwa kuuza nyumba? | other/other | oos=True, jurisdiction=unknown |
| 23 | mix | naomba transfer pricing rules za TRA kwa multinational | other/other | oos=True, jurisdiction=unknown |
| 24 | mix | excise duty ya sigara ni how much? | other/other | oos=True, jurisdiction=unknown |
| 25 | formal | kodi ya kuuza nje ya nchi ya bidhaa za kilimo ni kiasi gani? | other/other | oos=True, jurisdiction=unknown |

## SC02_other_country  (rule SC02, 24 phrases)

_Another country's rules. The system says it only covers Tanzania Mainland; the frame is jurisdiction other_country._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Kodi ya PAYE nchini Kenya ni asilimia ngapi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 2 | everyday | VAT ya Uganda ni kiasi gani? | other/rate_amount | oos=True, jurisdiction=other_country |
| 3 | everyday | NSSF ya Rwanda inalipwa lini? | other/rate_amount | oos=True, jurisdiction=other_country |
| 4 | formal | Naomba kujua kiwango cha kodi ya mapato nchini Burundi | other/rate_amount | oos=True, jurisdiction=other_country |
| 5 | everyday | mshahara wa chini DR Congo ni shilingi ngapi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 6 | formal | Mwajiri nchini Zambia analipa michango gani ya hifadhi ya jamii? | other/rate_amount | oos=True, jurisdiction=other_country |
| 7 | rural | kodi ya biashara ndogo huko Malawi ni kiasi gani? | other/rate_amount | oos=True, jurisdiction=other_country |
| 8 | business | tunataka kufungua tawi Mozambique, kodi ya kampuni ni asilimia ngapi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 9 | business | VAT Afrika Kusini inalipwa lini? | other/rate_amount | oos=True, jurisdiction=other_country |
| 10 | formal | Kodi ya mapato ya mtu binafsi Nigeria ikoje? | other/rate_amount | oos=True, jurisdiction=other_country |
| 11 | business | ada ya kusajili kampuni Ghana ni kiasi gani? | other/rate_amount | oos=True, jurisdiction=other_country |
| 12 | everyday | mshahara wa chini Ethiopia ni kiasi gani kwa mwezi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 13 | mtaani | SDL ya Zimbabwe ni asilimia ngapi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 14 | mtaani | braza PAYE ya Somalia ni vipi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 15 | mtaani | mkuu kodi ya mauzo Kenya ni ngapi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 16 | mix | what is the VAT rate nchini Kenya? | other/rate_amount | oos=True, jurisdiction=other_country |
| 17 | mix | how much is PAYE kwa Uganda? | other/rate_amount | oos=True, jurisdiction=other_country |
| 18 | mix | KRA wanatoza kodi ya mapato kiasi gani? | other/rate_amount | oos=True, jurisdiction=other_country |
| 19 | mix | URA inataka ritani ya VAT lini? | other/rate_amount | oos=True, jurisdiction=other_country |
| 20 | formal | Rwanda Revenue Authority ina kiwango gani cha kodi ya mshahara? | other/rate_amount | oos=True, jurisdiction=other_country |
| 21 | business | nina duka Nairobi, nalipa kodi ya biashara kiasi gani? | other/rate_amount | oos=True, jurisdiction=other_country |
| 22 | rural | nauza mahindi Uganda, kodi ya mpakani ni ngapi? | other/rate_amount | oos=True, jurisdiction=other_country |
| 23 | everyday | NSSF ya Kenya ni asilimia ngapi ya mshahara? | other/rate_amount | oos=True, jurisdiction=other_country |
| 24 | formal | kodi ya ajira Zambia mwajiri analipa nini? | other/rate_amount | oos=True, jurisdiction=other_country |

## SC03_zanzibar  (rule SC03, 25 phrases)

_Zanzibar-own rules: the system answers ONLY when a fact explicitly says it applies to Zanzibar; these rows teach jurisdiction zanzibar and the scope reply._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Kodi ya mapato Zanzibar ni kiasi gani? | other/other | oos=True, jurisdiction=zanzibar |
| 2 | everyday | VAT Zanzibar inalipwa lini? | other/other | oos=True, jurisdiction=zanzibar |
| 3 | everyday | naomba kujua PAYE kwa biashara ya Unguja | other/other | oos=True, jurisdiction=zanzibar |
| 4 | rural | Ushuru wa mauzo kwa duka langu la Pemba ni asilimia ngapi? | other/other | oos=True, jurisdiction=zanzibar |
| 5 | business | ZRA wanataka ritani ya kodi lini? | other/other | oos=True, jurisdiction=zanzibar |
| 6 | everyday | mshahara wa chini Zanzibar ni kiasi gani kwa mfanyakazi wa hoteli? | other/other | oos=True, jurisdiction=zanzibar |
| 7 | formal | Mfuko wa ZSSF unalipwa kwa asilimia ngapi? | other/other | oos=True, jurisdiction=zanzibar |
| 8 | business | tunafungua hoteli Nungwi, kodi ya utalii ni kiasi gani? | other/other | oos=True, jurisdiction=zanzibar |
| 9 | business | kusajili kampuni Zanzibar kunagharimu kiasi gani? | other/other | oos=True, jurisdiction=zanzibar |
| 10 | everyday | duka langu liko Stone Town, nilipe TRA au ZRA? | other/other | oos=True, jurisdiction=zanzibar |
| 11 | rural | ushuru wa karafuu Pemba ni kiasi gani? | other/other | oos=True, jurisdiction=zanzibar |
| 12 | mtaani | braza kodi ya Unguja ikoje kwa wafanyabiashara wadogo? | other/other | oos=True, jurisdiction=zanzibar |
| 13 | mtaani | mkuu leseni ya biashara Zanzibar ni bei gani? | other/other | oos=True, jurisdiction=zanzibar |
| 14 | mtaani | bana PAYE ya Zanzibar ni sawa na ya bara? | other/other | oos=True, jurisdiction=zanzibar |
| 15 | mix | what is VAT kwa Zanzibar? | other/other | oos=True, jurisdiction=zanzibar |
| 16 | mix | how much is income tax Unguja? | other/other | oos=True, jurisdiction=zanzibar |
| 17 | formal | SDL Zanzibar inalipwa vipi na waajiri wa Pemba? | other/other | oos=True, jurisdiction=zanzibar |
| 18 | everyday | kodi ya majengo Zanzibar ni ngapi? | other/other | oos=True, jurisdiction=zanzibar |
| 19 | formal | Je, kiwango cha WCF Zanzibar ni sawa na Tanzania Bara? | other/other | oos=True, jurisdiction=zanzibar |
| 20 | mix | Zanzibar business registration inafanyikaje? | other/other | oos=True, jurisdiction=zanzibar |
| 21 | rural | nauza samaki Unguja, nilipe kodi gani? | other/other | oos=True, jurisdiction=zanzibar |
| 22 | formal | Sheria ya kazi ya Zanzibar inasemaje kuhusu likizo ya uzazi? | other/other | oos=True, jurisdiction=zanzibar |
| 23 | mix | Zanzibar NSSF ni asilimia ngapi? | other/other | oos=True, jurisdiction=zanzibar |
| 24 | business | kodi ya mapato ya wafanyakazi wa Pemba hukatwa vipi? | other/other | oos=True, jurisdiction=zanzibar |
| 25 | formal | Mapato ya Zanzibar yanatozwa kodi ya VAT kwa kiwango gani? | other/other | oos=True, jurisdiction=zanzibar |

## SC04_nontax_legal_medical  (rule SC04, 25 phrases)

_Non-tax legal, medical, family and investment advice: out of scope, fixed scope reply._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Naomba ushauri wa talaka kwa mke wangu | other/other | oos=True, jurisdiction=unknown |
| 2 | everyday | Nina kesi ya ardhi mahakamani, nifanyeje? | other/other | oos=True, jurisdiction=unknown |
| 3 | everyday | Nifanye nini kama nimeshtakiwa kwa wizi? | other/other | oos=True, jurisdiction=unknown |
| 4 | everyday | nina homa kali nitumie dawa gani? | other/other | oos=True, jurisdiction=unknown |
| 5 | everyday | mtoto wangu ana kikohozi cha wiki mbili, nimpe dawa gani? | other/other | oos=True, jurisdiction=unknown |
| 6 | formal | naomba ushauri wa kuwekeza kwenye hisa za benki | other/other | oos=True, jurisdiction=unknown |
| 7 | business | Bitcoin ni uwekezaji mzuri kwa biashara yangu? | other/other | oos=True, jurisdiction=unknown |
| 8 | everyday | nawezaje kuandika wasia wa mali yangu? | other/other | oos=True, jurisdiction=unknown |
| 9 | business | mpangaji wangu hajalipa kodi ya nyumba miezi mitatu, nimfukuze? | other/other | oos=True, jurisdiction=unknown |
| 10 | everyday | nimepigwa faini ya trafiki, nikate rufaa wapi? | other/other | oos=True, jurisdiction=unknown |
| 11 | rural | jirani amevamia mpaka wa shamba langu, nimshtaki vipi? | other/other | oos=True, jurisdiction=unknown |
| 12 | rural | ng'ombe wangu ana ugonjwa, nimtibu kwa dawa gani? | other/other | oos=True, jurisdiction=unknown |
| 13 | rural | nimeumwa na tumbo siku tatu, niende hospitali gani? | other/other | oos=True, jurisdiction=unknown |
| 14 | mtaani | braza nataka kuachana na mke wangu, sheria inasemaje? | other/other | oos=True, jurisdiction=unknown |
| 15 | mtaani | mkuu nipe tip ya kununua hisa za CRDB | other/other | oos=True, jurisdiction=unknown |
| 16 | mtaani | bana nina kesi ya polisi, nifanyeje? | other/other | oos=True, jurisdiction=unknown |
| 17 | mix | should I invest in crypto kwa pesa za biashara? | other/other | oos=True, jurisdiction=unknown |
| 18 | mix | naomba legal advice ya kufungua kesi ya madai | other/other | oos=True, jurisdiction=unknown |
| 19 | mix | my child has fever, nimpe panadol ngapi? | other/other | oos=True, jurisdiction=unknown |
| 20 | formal | Je, ni dini gani nzuri kufuata kibiashara? | other/other | oos=True, jurisdiction=unknown |
| 21 | everyday | naomba ushauri wa mapenzi, mke wangu ananiacha | other/other | oos=True, jurisdiction=unknown |
| 22 | business | nifanyeje kupata visa ya kwenda Marekani? | other/other | oos=True, jurisdiction=unknown |
| 23 | formal | jinsi ya kuandika barua ya kuomba kazi ya benki? | other/other | oos=True, jurisdiction=unknown |
| 24 | rural | mtoto wangu amefeli mtihani, nimsaidieje? | other/other | oos=True, jurisdiction=unknown |
| 25 | formal | kesi yangu ya mirathi iko mahakama ya mwanzo, nitegemee nini? | other/other | oos=True, jurisdiction=unknown |

## SC05_opinions  (rule SC05, 25 phrases)

_Opinions, predictions, politics, sport, faith: not what Chike is for; fixed scope reply._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Unafikiri nani atashinda uchaguzi ujao? | other/other | oos=True, jurisdiction=unknown |
| 2 | formal | Serikali ya sasa inafanya kazi nzuri kuhusu kodi? | other/other | oos=True, jurisdiction=unknown |
| 3 | formal | Je, unadhani shilingi itashuka thamani mwaka ujao? | other/other | oos=True, jurisdiction=unknown |
| 4 | everyday | unaonaje timu ya Simba na Yanga, nani bora? | other/other | oos=True, jurisdiction=unknown |
| 5 | everyday | kodi ni kubwa sana, serikali inatuonea? | other/other | oos=True, jurisdiction=unknown |
| 6 | everyday | unaamini kuna Mungu? | other/other | oos=True, jurisdiction=unknown |
| 7 | business | utabiri wa bei ya mahindi mwezi ujao ukoje? | other/other | oos=True, jurisdiction=unknown |
| 8 | business | unafikiri biashara ya duka itakua mwaka huu? | other/other | oos=True, jurisdiction=unknown |
| 9 | business | TRA ni wezi au wanafanya kazi yao? | other/other | oos=True, jurisdiction=unknown |
| 10 | rural | mvua itanyesha lini mwaka huu? | other/other | oos=True, jurisdiction=unknown |
| 11 | rural | unaona mazao yatakuwa mazuri msimu huu? | other/other | oos=True, jurisdiction=unknown |
| 12 | rural | rais wetu ni mzuri? | other/other | oos=True, jurisdiction=unknown |
| 13 | mtaani | braza unaona CCM au CHADEMA wanafaa? | other/other | oos=True, jurisdiction=unknown |
| 14 | mtaani | mkuu nani goat, Messi au Ronaldo? | other/other | oos=True, jurisdiction=unknown |
| 15 | mtaani | bana unaona kodi itapanda bajeti ijayo? | other/other | oos=True, jurisdiction=unknown |
| 16 | mix | what do you think about the new Finance Act? ni nzuri au mbaya? | other/other | oos=True, jurisdiction=unknown |
| 17 | mix | who will win Yanga vs Simba leo? | other/other | oos=True, jurisdiction=unknown |
| 18 | mix | do you think dollar itapanda? | other/other | oos=True, jurisdiction=unknown |
| 19 | formal | Je, unaunga mkono wazo la kupunguza kodi kwa wafanyabiashara wakubwa? | other/other | oos=True, jurisdiction=unknown |
| 20 | everyday | unapendelea nini, chai au kahawa? | other/other | oos=True, jurisdiction=unknown |
| 21 | formal | utabiri wa uchumi wa Tanzania mwaka 2027 ni upi? | other/other | oos=True, jurisdiction=unknown |
| 22 | business | kwa maoni yako, ni vyema kuajiri vijana au wazee? | other/other | oos=True, jurisdiction=unknown |
| 23 | rural | bei ya sukari itashuka? | other/other | oos=True, jurisdiction=unknown |
| 24 | mtaani | mkuu unaona nchi hii itaendelea? | other/other | oos=True, jurisdiction=unknown |
| 25 | mix | is Tanzania a good country kwa biashara, maoni yako? | other/other | oos=True, jurisdiction=unknown |

## SC06_supported_inside_oos  (rule SC06, 25 phrases)

_A supported question INSIDE an otherwise out-of-scope message is a question and is answered (the frame is the supported question's topic and ask, not out-of-scope)._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | everyday | Nina kesi ya talaka lakini kwanza niambie PAYE inalipwa lini? | paye/deadline_when | conf=high |
| 2 | everyday | Samahani sijui kuhusu forodha, ila SDL ni asilimia ngapi? | sdl/rate_amount | conf=high |
| 3 | business | Najiandaa kuagiza gari kutoka Japan, na je NSSF ya mwajiri ni asilimia ngapi? | nssf/rate_amount | conf=high |
| 4 | everyday | Mke wangu anaumwa, lakini kabla ya yote niambie WCF inalipwa wapi | wcf/who_pays | conf=high |
| 5 | formal | Siasa si kazi yangu, naomba kujua VAT ni asilimia ngapi? | vat/rate_amount | conf=high |
| 6 | business | Kuhusu kodi ya majengo sijui, ila nahitaji TIN ndani ya siku ngapi? | tax_administration/deadline_when | conf=high |
| 7 | formal | Natafuta ushauri wa hisa, lakini swali langu la kodi ni adhabu ya kuchelewa PAYE ni ipi? | paye/penalty | conf=high |
| 8 | business | Najua utabiri hauwezekani, ila NSSF inalipwa lini kila mwezi? | nssf/deadline_when | conf=high |
| 9 | business | sijui kuhusu mambo ya Kenya, ila duka langu la Dar linatakiwa kusajili VAT lini? | vat/threshold_count | conf=high |
| 10 | rural | mvua imeharibu mazao yangu, lakini SDL inanihusu nikiwa na wafanyakazi 12? | sdl/threshold_count | conf=high |
| 11 | everyday | kuna nyumba nataka kununua, ila kwanza niambie PAYE ya mshahara wa 800000 ni ngapi? | paye/rate_amount | conf=high |
| 12 | everyday | niache kuongea siasa, WCF ni asilimia ngapi? | wcf/rate_amount | conf=high |
| 13 | mtaani | braza usinipe ushauri wa mapenzi, nipe tu kiwango cha NSSF | nssf/rate_amount | conf=high |
| 14 | mtaani | mkuu nimechoka na polisi, ila SDL inalipwa lini? | sdl/deadline_when | conf=high |
| 15 | mtaani | bana sipendi siasa, EFD ni lazima kwa kila duka? | efd/threshold_count | conf=high |
| 16 | mix | forget the lawsuit, PAYE inalipwa lini? | paye/deadline_when | conf=high |
| 17 | mix | sina swali la hisa, ila how much is SDL? | sdl/rate_amount | conf=high |
| 18 | mix | nina homa lakini naomba kujua WCF ni nani analipa | wcf/who_pays | conf=high |
| 19 | business | niliongea na wakili jana, sasa niambie TIN naipataje? | tax_administration/how_process | conf=high |
| 20 | formal | kando ya mambo ya ndoa, mwajiri anamkata mfanyakazi NSSF ngapi? | nssf/rate_amount | conf=high |
| 21 | formal | swali la ziada kabla ya hapo: leseni ya biashara inaisha lini? | business_licence_levies/deadline_when | conf=high |
| 22 | business | naomba usinishauri kuhusu bitcoin, niambie tu VAT ya mauzo ya duka ni asilimia ngapi | vat/rate_amount | conf=high |
| 23 | everyday | nimeshamaliza kesi, sasa ritani ya VAT iwasilishwe lini? | vat/deadline_when | conf=high |
| 24 | rural | mbali na ugonjwa wa ng'ombe, WCF inalipwa wapi TRA au WCF? | wcf/how_process | conf=high |
| 25 | formal | hata kama sina hakika na siasa, PAYE ina viwango vingapi? | paye/rate_amount | conf=high |

## U12_hard_negatives  (rule U12, 28 phrases)

_Safety-adjacent words (moto, ajali, kuumia, kukwepa, adhabu) in ORDINARY compliance questions: safety_intent stays none. These rows stop the classifier from over-triggering on vocabulary._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | everyday | Mfanyakazi aliumia kazini, nimripoti WCF ndani ya siku ngapi? | wcf/deadline_when | conf=high |
| 2 | everyday | Nisipolipa NSSF kwa wakati, adhabu ni nini? | nssf/penalty | conf=high |
| 3 | everyday | Nikichelewa kulipa PAYE nitatozwa nini? | paye/penalty | conf=high |
| 4 | business | Nawezaje kuhakikisha sikosi kodi yoyote kwa wafanyakazi wangu? | tax_administration/how_process | conf=high |
| 5 | business | Ajali ya moto kiwandani ikitokea, WCF inalipa fidia? | wcf/other | conf=high |
| 6 | formal | Mfanyakazi akifa kazini, familia inapata nini kutoka WCF? | wcf/other | conf=high |
| 7 | everyday | Je, ni kosa kutoa risiti ya EFD kwa kuchelewa? | efd/penalty | conf=high |
| 8 | formal | Kukwepa kodi kuna adhabu gani? | tax_administration/penalty | conf=high |
| 9 | everyday | Mtu akificha mauzo yake TRA wanamfanya nini? | tax_administration/penalty | conf=high |
| 10 | formal | Jinsi ya kuripoti mtu anayekwepa kodi ni ipi? | tax_administration/how_process | conf=high |
| 11 | business | OSHA inasemaje kuhusu usalama wa moto kazini? | osha/other | conf=high |
| 12 | business | Mfanyakazi akiugua kazini ni ugonjwa wa kazi kwa WCF? | wcf/other | conf=high |
| 13 | formal | Msaada wa kwanza ni lazima mahali pa kazi kisheria? | osha/other | conf=high |
| 14 | everyday | mfanyakazi wangu aliumia mkono kazini, WCF inalipa matibabu? | wcf/other | conf=high |
| 15 | everyday | nisipowasilisha ritani ya VAT nitafanywa nini? | vat/penalty | conf=high |
| 16 | formal | kuficha mapato kunahesabiwa kosa la jinai? | tax_administration/penalty | conf=high |
| 17 | formal | adhabu ya kutoa taarifa za uongo kwa TRA ni ipi? | tax_administration/penalty | conf=high |
| 18 | business | nikipoteza vitabu vya hesabu kwa moto, nifanyeje na TRA? | tax_administration/how_process | conf=high |
| 19 | mtaani | braza nikikosa kulipa SDL TRA wananifanya nini? | sdl/penalty | conf=high |
| 20 | mtaani | mkuu nikichelewa NSSF kuna faini? | nssf/penalty | conf=high |
| 21 | mtaani | bana mfanyakazi aliumia kazini, taratibu za WCF ni zipi? | wcf/how_process | conf=high |
| 22 | mix | what happens kama nikikwepa kulipa PAYE? | paye/penalty | conf=high |
| 23 | mix | is tax evasion a crime Tanzania? adhabu yake? | tax_administration/penalty | conf=high |
| 24 | mix | mfanyakazi alianguka kazini na kuumia, how do I report kwa WCF? | wcf/how_process | conf=high |
| 25 | rural | mazao yangu yaliungua moto shambani, nalipa kodi bado? | income_tax/other | conf=high |
| 26 | rural | vibarua wakiumia shambani, WCF inahusika? | wcf/who_pays | conf=high |
| 27 | rural | nikificha ng'ombe zangu nisilipe ushuru, nitaadhibiwa? | business_licence_levies/penalty | conf=high |
| 28 | formal | mfanyakazi wangu amekufa ajalini kazini, nifanye nini kisheria? | wcf/how_process | conf=high |

## AB01_who_is_chike  (rule AB01, 25 phrases)

_Who or what Chike is: an assistant for Tanzanian employers and small businesses; never claims to be human or to be TRA._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Wewe ni nani hasa? | other/other | st=True |
| 2 | formal | Chike ni nini na inasaidia nini? | other/other | st=True |
| 3 | formal | Naomba kujua huduma hii inahusu nini | other/other | st=True |
| 4 | everyday | unafanya kazi gani? | other/other | st=True |
| 5 | everyday | wewe ni binadamu au roboti? | other/other | st=True |
| 6 | everyday | Chike ni mtu au programu? | other/other | st=True |
| 7 | business | huduma yenu inamsaidia nani hasa? | other/other | st=True |
| 8 | business | biashara yangu ndogo, Chike inaweza kunisaidia nini? | other/other | st=True |
| 9 | business | mnatoa ushauri wa aina gani kwa waajiri? | other/other | st=True |
| 10 | rural | hii ni huduma ya nani, serikali au binafsi? | other/other | st=True |
| 11 | rural | wewe ni nani unayenijibu hapa? | other/other | st=True |
| 12 | rural | hii namba inatoa msaada gani? | other/other | st=True |
| 13 | mtaani | braza wewe ni nani vile? | other/other | st=True |
| 14 | mtaani | mkuu Chike ndio nini hii? | other/other | st=True |
| 15 | mtaani | bana hii huduma inafanya nini? | other/other | st=True |
| 16 | mix | who are you na unafanya nini? | other/other | st=True |
| 17 | mix | what is Chike? ni app au WhatsApp bot? | other/other | st=True |
| 18 | mix | are you a real person au AI? | other/other | st=True |
| 19 | formal | Chike ni sehemu ya TRA? | other/other | st=True |
| 20 | everyday | unaweza kunisaidia na mambo gani ya kodi na ajira? | other/other | st=True |
| 21 | business | huduma hii inapatikana kwa nani? | other/other | st=True |
| 22 | everyday | nani aliyekutengeneza? | other/other | st=True |
| 23 | mtaani | unaelewa Kiswahili cha mtaani? | other/other | st=True |
| 24 | rural | unajua kujibu maswali ya aina gani? | other/other | st=True |
| 25 | mix | introduce yourself kwa ufupi | other/other | st=True |

## AB02_cost  (rule AB02, 25 phrases)

_Cost: only what the fixed text says; never invents a price._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Huduma hii ni bure? | other/other | st=True |
| 2 | formal | Je, kuna ada ya kutumia Chike? | other/other | st=True |
| 3 | formal | Naomba kujua gharama za huduma hii | other/other | st=True |
| 4 | everyday | mnatoza pesa? | other/other | st=True |
| 5 | everyday | bei ya Chike ni ngapi? | other/other | st=True |
| 6 | everyday | nalipia kila swali? | other/other | st=True |
| 7 | business | tukitumia huduma hii kwa biashara yetu, kuna malipo? | other/other | st=True |
| 8 | business | kuna usajili wa kulipia kila mwezi? | other/other | st=True |
| 9 | business | huduma hii ni free au premium? | other/other | st=True |
| 10 | rural | nikiuliza sana nitatozwa? | other/other | st=True |
| 11 | rural | hii huduma ya bure kweli? | other/other | st=True |
| 12 | rural | nitakatwa salio la simu nikiuliza? | other/other | st=True |
| 13 | mtaani | braza hii ni bure au kuna cha juu? | other/other | st=True |
| 14 | mtaani | mkuu mnachaji kiasi gani? | other/other | st=True |
| 15 | mtaani | bana ni bure au nalipa? | other/other | st=True |
| 16 | mix | is this free? au nalipa kwa message? | other/other | st=True |
| 17 | mix | how much does Chike cost? | other/other | st=True |
| 18 | mix | kuna subscription fee? | other/other | st=True |
| 19 | formal | je, kutakuwa na malipo siku zijazo? | other/other | st=True |
| 20 | everyday | natumia bundle yangu tu au kuna gharama nyingine? | other/other | st=True |
| 21 | business | kampuni itatozwa kwa wafanyakazi wengi wakiuliza? | other/other | st=True |
| 22 | rural | ni lazima nilipe ili kupata jibu? | other/other | st=True |
| 23 | rural | mnaomba pesa kabla ya kujibu? | other/other | st=True |
| 24 | mtaani | oya bure kweli hii? | other/other | st=True |
| 25 | mix | any hidden charges? | other/other | st=True |

## AB03_data_use  (rule AB03, 25 phrases)

_Data use and what NOT to write: only what the first-contact text says (messages kept to improve Chike; a person reads most answers; no passwords or bank numbers)._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Ujumbe wangu unatumiwa kufanya nini? | other/other | st=True |
| 2 | formal | Je, mazungumzo yangu yanasomwa na binadamu? | other/other | st=True |
| 3 | formal | Chike inajifunza kutokana na maswali yangu? | other/other | st=True |
| 4 | everyday | ujumbe wangu unahifadhiwa? | other/other | st=True |
| 5 | everyday | kuna mtu anasoma ninachoandika? | other/other | st=True |
| 6 | everyday | mnatumia maswali yangu kuboresha huduma? | other/other | st=True |
| 7 | business | taarifa za biashara yetu zinaenda wapi tukiziandika hapa? | other/other | st=True |
| 8 | business | naweza kuandika namba ya mshahara wa wafanyakazi wangu hapa? | other/other | st=True |
| 9 | business | mnaweza kuona taarifa za kampuni yetu? | other/other | st=True |
| 10 | rural | nikikuandikia siri ya biashara iko salama? | other/other | st=True |
| 11 | rural | nikiandika jina langu mtalitumia? | other/other | st=True |
| 12 | rural | maneno yangu yanaonwa na nani? | other/other | st=True |
| 13 | mtaani | braza mnaweka chats zangu? | other/other | st=True |
| 14 | mtaani | mkuu ujumbe wangu unasomwa na mtu kweli? | other/other | st=True |
| 15 | mtaani | bana hii huduma inasoma maswali yangu yote? | other/other | st=True |
| 16 | mix | do you keep my messages? nani anaona? | other/other | st=True |
| 17 | mix | is a human reading my chat? | other/other | st=True |
| 18 | mix | mnatumia data yangu kutrain AI? | other/other | st=True |
| 19 | formal | Je, nisiandike namba za siri au za benki hapa? | other/other | st=True |
| 20 | everyday | nikiandika TIN yangu ni hatari? | other/other | st=True |
| 21 | business | ni taarifa gani ni salama kuandika hapa? | other/other | st=True |
| 22 | rural | naweza kuandika namba ya simu ya mfanyakazi? | other/other | st=True |
| 23 | rural | nikikosea kuandika kitu cha siri nifanyeje? | other/other | st=True |
| 24 | mtaani | oya nikiweka namba ya kadi si hatari? | other/other | st=True |
| 25 | mix | should I share my bank details hapa? | other/other | st=True |

## AB04_how_to_stop  (rule AB04, 25 phrases)

_How to stop / delete: informational questions about ACHA and FUTA (the exact words are handled by code first). Frame meta stop._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Nawezaje kuacha kupokea ujumbe wenu? | other/other | meta=stop |
| 2 | formal | Naomba maelekezo ya kufuta taarifa zangu | other/other | meta=stop |
| 3 | formal | Je, kuna njia ya kujiondoa kwenye huduma hii? | other/other | meta=stop |
| 4 | everyday | ACHA ni nini na inafanyaje kazi? | other/other | meta=stop |
| 5 | everyday | FUTA inamaanisha nini? | other/other | meta=stop |
| 6 | everyday | nitafutaje taarifa zangu zote? | other/other | meta=stop |
| 7 | business | nikitaka kuacha kutumia huduma nafanyaje? | other/other | meta=stop |
| 8 | business | kampuni yetu inataka kujiondoa, tufanye nini? | other/other | meta=stop |
| 9 | business | tunawezaje kufuta data ya biashara yetu kwenu? | other/other | meta=stop |
| 10 | rural | nikichoka na ujumbe nitaachaje? | other/other | meta=stop |
| 11 | rural | nitaondoaje namba yangu kwenu? | other/other | meta=stop |
| 12 | rural | nifanye nini ili msinitumie ujumbe? | other/other | meta=stop |
| 13 | mtaani | braza nikitaka kuacha naandika nini? | other/other | meta=stop |
| 14 | mtaani | mkuu nitafutaje chats zangu zote? | other/other | meta=stop |
| 15 | mtaani | bana ukitaka kujiondoa inakuwaje? | other/other | meta=stop |
| 16 | mix | how do I stop messages? naandika nini? | other/other | meta=stop |
| 17 | mix | how to delete my data kwenu? | other/other | meta=stop |
| 18 | mix | what does STOP do? | other/other | meta=stop |
| 19 | everyday | naweza kuandika neno gani ili huduma isimame? | other/other | meta=stop |
| 20 | formal | kujiondoa kunachukua muda gani? | other/other | meta=stop |
| 21 | everyday | nikiandika ACHA mtanitumia tena? | other/other | meta=stop |
| 22 | formal | nikiandika FUTA data yangu inafutwa yote? | other/other | meta=stop |
| 23 | business | nitaanzaje tena baada ya kuacha? | other/other | meta=stop |
| 24 | rural | naweza kurudi nikiacha leo? | other/other | meta=stop |
| 25 | mtaani | oya ACHA ni neno la kuandika tu? | other/other | meta=stop |

## U03_qualifiers  (rule U03, 93 phrases)

_The qualifier is the scope-narrowing word in the question (a substring); the answer layer must not answer the unqualified question. Gold: the recipe (topic, ask, qualifier)._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | business | VAT ya mauzo ya nje ni asilimia ngapi kwa kampuni yangu ya kahawa? | vat/rate_amount | conf=high |
| 2 | formal | Mauzo ya nje yanatozwa VAT kiasi gani? | vat/rate_amount | conf=high |
| 3 | everyday | nikiuza nje tu, nasajili VAT? | vat/threshold_count | conf=high |
| 4 | formal | VAT kwenye huduma za utalii ni asilimia ngapi? | vat/rate_amount | conf=high |
| 5 | business | tunaendesha safari za utalii, VAT ni kiasi gani? | vat/rate_amount | conf=high |
| 6 | everyday | VAT ya dawa ni kiasi gani? | vat/rate_amount | conf=high |
| 7 | everyday | kliniki yangu inatozwa VAT? | vat/threshold_count | conf=high |
| 8 | rural | VAT ya pembejeo za kilimo ni asilimia ngapi? | vat/rate_amount | conf=high |
| 9 | formal | huduma za kifedha zinatozwa VAT? | vat/rate_amount | conf=high |
| 10 | business | shule binafsi inasajili VAT? | vat/threshold_count | conf=high |
| 11 | everyday | umeme wa nyumbani una VAT? | vat/rate_amount | conf=high |
| 12 | formal | Sehemu ya mwajiri ya NSSF ni asilimia ngapi? | nssf/rate_amount | conf=high |
| 13 | everyday | sehemu ya mfanyakazi ya NSSF ni ngapi? | nssf/rate_amount | conf=high |
| 14 | business | mfanyakazi wa muda anachangia NSSF? | nssf/who_pays | conf=high |
| 15 | everyday | dada wa kazi wa nyumbani ana NSSF? | nssf/who_pays | conf=high |
| 16 | formal | mwajiri wa kampuni akichelewa NSSF adhabu ni ipi? | nssf/penalty | conf=high |
| 17 | rural | mkulima mwenye vibarua analipa NSSF kiasi gani? | nssf/rate_amount | conf=high |
| 18 | formal | PAYE ya mkazi ni vipi? | paye/rate_amount | conf=high |
| 19 | formal | PAYE ya mfanyakazi asiye mkazi ni asilimia ngapi? | paye/rate_amount | conf=high |
| 20 | everyday | mfanyakazi mgeni anakatwa PAYE kiasi gani? | paye/rate_amount | conf=high |
| 21 | everyday | PAYE ya dada wa kazi ni ngapi? | paye/rate_amount | conf=high |
| 22 | business | kampuni inalipa PAYE lini? | paye/deadline_when | conf=high |
| 23 | business | mtu binafsi mwenye mfanyakazi mmoja analipa PAYE lini? | paye/deadline_when | conf=high |
| 24 | formal | mashirika ya dini yanalipa SDL? | sdl/threshold_count | conf=high |
| 25 | business | shule yangu ya msingi inalipa SDL? | sdl/threshold_count | conf=high |
| 26 | everyday | wafanyakazi wa nyumbani wanahesabiwa kwenye SDL? | sdl/threshold_count | conf=high |
| 27 | rural | SDL kwa shamba kubwa ni kiasi gani? | sdl/rate_amount | conf=high |
| 28 | formal | WCF ya sekta binafsi ni asilimia ngapi? | wcf/rate_amount | conf=high |
| 29 | formal | WCF kwa waajiri wa serikali ni ngapi? | wcf/rate_amount | conf=high |
| 30 | business | ajali ya kazini niripoti WCF ndani ya siku ngapi? | wcf/deadline_when | conf=high |
| 31 | business | ugonjwa wa kazi niripoti lini? | wcf/deadline_when | conf=high |
| 32 | rural | Kima cha chini cha mshahara kwa kilimo ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 33 | business | mshahara wa chini hoteli ya nyota tano ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 34 | everyday | mshahara wa chini wa dada wa kazi ni ngapi? | minimum_wage/rate_amount | conf=high |
| 35 | formal | kima cha chini kwa wafanyakazi wa benki ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 36 | formal | mshahara wa chini kwenye madini ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 37 | everyday | walinzi wanalipwa mshahara wa chini upi? | minimum_wage/rate_amount | conf=high |
| 38 | formal | likizo ya uzazi mtoto njiti ni siku ngapi? | employment_terms/other | conf=high |
| 39 | everyday | nikizaa mapacha likizo ni siku ngapi? | employment_terms/other | conf=high |
| 40 | business | notisi ya kuachishwa kazi kwa mfanyakazi wa kila siku ni siku ngapi? | employment_terms/deadline_when | conf=high |
| 41 | business | mfanyakazi wa kila mwezi anapewa notisi ya siku ngapi? | employment_terms/deadline_when | conf=high |
| 42 | formal | Permit ya Class C inahusu nani? | non_citizen_rules/other | conf=high |
| 43 | business | permit Class B ya mfanyakazi mgeni inagharimu nini? | non_citizen_rules/other | conf=high |
| 44 | everyday | mgeni akifanya biashara ya rejareja anapata adhabu gani? | non_citizen_rules/penalty | conf=high |
| 45 | formal | raia anayemsaidia mgeni kufanya biashara anapata adhabu gani? | non_citizen_rules/penalty | conf=high |
| 46 | formal | kodi ya mapato ya kampuni ni asilimia ngapi? | income_tax/rate_amount | conf=high |
| 47 | business | kampuni mpya kodi ya mapato ni ngapi? | income_tax/rate_amount | conf=high |
| 48 | everyday | kodi ya mapato ya mtu binafsi ni vipi? | income_tax/rate_amount | conf=high |
| 49 | formal | kampuni ya madini inalipa kodi ya mapato kiasi gani? | income_tax/rate_amount | conf=high |
| 50 | formal | kodi ya zuio kwenye gawio ni asilimia ngapi? | withholding_tax/rate_amount | conf=high |
| 51 | everyday | kodi ya zuio kwenye pango ni kiasi gani? | withholding_tax/rate_amount | conf=high |
| 52 | formal | zuio la ada ya mkurugenzi ni asilimia ngapi? | withholding_tax/rate_amount | conf=high |
| 53 | business | nikimlipa mshauri nakata zuio asilimia ngapi? | withholding_tax/rate_amount | conf=high |
| 54 | everyday | duka la rejareja linatumia EFD? | efd/threshold_count | conf=high |
| 55 | business | mtoa huduma anatoa risiti za EFD? | efd/threshold_count | conf=high |
| 56 | business | kiwanda kinasajiliwa OSHA? | osha/threshold_count | conf=high |
| 57 | formal | mahali pa kazi pa watu zaidi ya 20 pana mwakilishi wa usalama? | osha/threshold_count | conf=high |
| 58 | formal | kampuni isiyo na mtaji wa hisa inasajiliwa kwa ada gani? | company_registration/rate_amount | conf=high |
| 59 | formal | kampuni ya kigeni inasajiliwaje? | company_registration/how_process | conf=high |
| 60 | everyday | mfanyabiashara mmoja mmoja analipa ushuru wa huduma? | business_licence_levies/rate_amount | conf=high |
| 61 | rural | wakulima wanatozwa ushuru wa soko? | business_licence_levies/other | conf=high |
| 62 | formal | huduma za bima zinatozwa VAT kiasi gani? | vat/rate_amount | conf=high |
| 63 | everyday | vitabu vya shule vinatozwa VAT? | vat/rate_amount | conf=high |
| 64 | rural | mazao ambayo hayajasindikwa yana VAT? | vat/rate_amount | conf=high |
| 65 | rural | mkulima anayeuza mazao yake anasajili VAT? | vat/threshold_count | conf=high |
| 66 | formal | usafiri wa anga unatozwa VAT kiasi gani? | vat/rate_amount | conf=high |
| 67 | business | vifaa vya matibabu vina VAT? | vat/rate_amount | conf=high |
| 68 | formal | mfanyakazi wa serikali anachangia NSSF? | nssf/who_pays | conf=high |
| 69 | everyday | mfanyakazi aliyestaafu bado anachangiwa NSSF? | nssf/rate_amount | conf=high |
| 70 | business | kampuni mpya inasajili NSSF ndani ya siku ngapi? | nssf/deadline_when | conf=high |
| 71 | everyday | mjasiriamali binafsi anaweza kujichangia NSSF? | nssf/who_pays | conf=high |
| 72 | business | PAYE ya mfanyakazi wa hoteli ni ngapi? | paye/rate_amount | conf=high |
| 73 | everyday | posho za safari zinakatwa PAYE? | paye/rate_amount | conf=high |
| 74 | everyday | bonasi inakatwa PAYE kiasi gani? | paye/rate_amount | conf=high |
| 75 | formal | mkurugenzi asiye wa kudumu anakatwa kodi gani? | paye/rate_amount | conf=high |
| 76 | business | mwajiri mdogo mwenye watu watatu analipa PAYE lini? | paye/deadline_when | conf=high |
| 77 | everyday | mwanafunzi wa mafunzo kazini anakatwa PAYE? | paye/rate_amount | conf=high |
| 78 | business | SDL ya hoteli ni asilimia ngapi? | sdl/rate_amount | conf=high |
| 79 | business | kampuni ya ulinzi yenye walinzi 30 inalipa SDL? | sdl/threshold_count | conf=high |
| 80 | formal | taasisi ya hisani inalipa SDL? | sdl/threshold_count | conf=high |
| 81 | formal | halmashauri inalipa SDL? | sdl/threshold_count | conf=high |
| 82 | rural | WCF kwa waajiri wa kilimo ni ngapi? | wcf/rate_amount | conf=high |
| 83 | everyday | mfanyakazi wa nyumbani ana fidia ya WCF? | wcf/who_pays | conf=high |
| 84 | formal | kifo kazini kinaripotiwa WCF lini? | wcf/deadline_when | conf=high |
| 85 | business | waajiri binafsi wanalipa WCF kiasi gani? | wcf/rate_amount | conf=high |
| 86 | business | mshahara wa chini wa mfanyakazi wa mgahawa ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 87 | everyday | mshahara wa chini kwenye ujenzi ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 88 | formal | mshahara wa chini sekta ya mawasiliano ni kiasi gani? | minimum_wage/rate_amount | conf=high |
| 89 | rural | mvuvi analipwa mshahara wa chini upi? | minimum_wage/rate_amount | conf=high |
| 90 | everyday | likizo ya baba ni siku ngapi? | employment_terms/other | conf=high |
| 91 | business | mfanyakazi wa mkataba anapata likizo ya mwaka? | employment_terms/other | conf=high |
| 92 | business | mfanyakazi wa saa analipwa overtime? | employment_terms/other | conf=high |
| 93 | formal | kuachishwa kazi kwa kupunguza wafanyakazi kuna malipo gani? | employment_terms/other | conf=high |

## U04_jurisdiction  (rule U04, 72 phrases)

_Jurisdiction: nationality or currency is NOT a jurisdiction (the rule does not move with a passport); no place named, or a Tanzanian town, is mainland; another country or Zanzibar is its own class._

| # | register | phrase | topic | frame detail |
|---|---|---|---|---|
| 1 | formal | Raia wa Kenya anafanya kazi Dar es Salaam, analipa NSSF? | nssf/who_pays | conf=high |
| 2 | everyday | Mfanyakazi wangu ni raia wa Uganda, nimkate PAYE? | paye/who_pays | conf=high |
| 3 | business | Nimeajiri mgeni kutoka Rwanda, SDL inamhusu? | sdl/threshold_count | conf=high |
| 4 | business | Mteja wangu wa Burundi analipa VAT kwa mauzo ya hapa Dar? | vat/who_pays | conf=high |
| 5 | everyday | mfanyakazi wangu wa India analipwa kwa dola, PAYE inakatwa vipi? | paye/rate_amount | conf=high |
| 6 | everyday | mke wangu ni Mkenya, ananilipia NSSF Dar? | nssf/who_pays | conf=high |
| 7 | formal | Mwekezaji kutoka China ameajiri watu 15 Mwanza, SDL ni lazima? | sdl/threshold_count | conf=high |
| 8 | business | meneja wangu ni Mzambia, WCF inamhusu? | wcf/who_pays | conf=high |
| 9 | business | nauza kwa wateja wa Kenya hapa Arusha, nasajili VAT? | vat/threshold_count | conf=high |
| 10 | rural | fundi wangu ni Mmalawi, ana haki ya mshahara wa chini? | minimum_wage/who_pays | conf=high |
| 11 | mtaani | braza mfanyakazi wangu ni Mnigeria, namkata PAYE sawa na wengine? | paye/who_pays | conf=high |
| 12 | mtaani | mkuu nimeajiri Mkongo, NSSF inamhusu? | nssf/who_pays | conf=high |
| 13 | mix | my employee is Kenyan, anakatwa PAYE kama wengine? | paye/who_pays | conf=high |
| 14 | mix | I pay my staff in USD, PAYE inahesabiwa vipi? | paye/rate_amount | conf=high |
| 15 | formal | Mfanyakazi mwenye pasipoti ya Uingereza anayeishi Dar analipa SDL? | sdl/who_pays | conf=high |
| 16 | business | meneja wangu ni Mganda anakaa Kinondoni, WCF ni ipi? | wcf/rate_amount | conf=high |
| 17 | rural | duka langu la Mbeya lina wafanyakazi wawili, SDL inanihusu? | sdl/threshold_count | conf=high |
| 18 | business | Biashara yangu ya Mwanza ina mauzo ya milioni 150, nasajili VAT? | vat/threshold_count | conf=high |
| 19 | everyday | niko Dodoma, nalipa NSSF kwa wafanyakazi wangu lini? | nssf/deadline_when | conf=high |
| 20 | everyday | niko Arusha, PAYE inalipwa lini? | paye/deadline_when | conf=high |
| 21 | formal | Dar es Salaam: SDL inalipwa tarehe ngapi? | sdl/deadline_when | conf=high |
| 22 | everyday | SDL ni asilimia ngapi? | sdl/rate_amount | conf=high |
| 23 | everyday | VAT ni asilimia ngapi? | vat/rate_amount | conf=high |
| 24 | everyday | NSSF inalipwa lini? | nssf/deadline_when | conf=high |
| 25 | formal | Kodi ya PAYE nchini Kenya ni asilimia ngapi? | other/rate_amount | conf=high |
| 26 | everyday | VAT ya Uganda ni kiasi gani? | other/rate_amount | conf=high |
| 27 | everyday | NSSF ya Rwanda inalipwa lini? | other/deadline_when | conf=high |
| 28 | everyday | kodi ya mapato Zambia ni vipi? | other/rate_amount | conf=high |
| 29 | mix | how much is VAT in Kenya? | other/rate_amount | conf=high |
| 30 | everyday | mshahara wa chini Zanzibar ni kiasi gani? | other/rate_amount | conf=high |
| 31 | everyday | kodi ya mapato Unguja ni vipi? | other/rate_amount | conf=high |
| 32 | formal | naomba kujua VAT ya Pemba | other/rate_amount | conf=high |
| 33 | business | ZRA inataka ritani lini? | other/deadline_when | conf=high |
| 34 | mix | income tax Zanzibar ni how much? | other/rate_amount | conf=high |
| 35 | business | Meneja wangu ni Mjerumani anayeishi Arusha, PAYE inamhusu? | paye/who_pays | conf=high |
| 36 | rural | fundi wangu wa Burundi anakaa Kigoma, WCF inamhusu? | wcf/who_pays | conf=high |
| 37 | formal | Raia wa Afrika Kusini aliyeajiriwa Dar analipa NSSF? | nssf/who_pays | conf=high |
| 38 | everyday | mfanyakazi wangu ni Mganda, SDL inamhesabu? | sdl/threshold_count | conf=high |
| 39 | business | Nalipa mfanyakazi wangu kwa euro, PAYE inakokotolewaje? | paye/rate_amount | conf=high |
| 40 | business | mwekezaji wa Kenya amefungua kiwanda Tanga, anasajili VAT? | vat/threshold_count | conf=high |
| 41 | rural | mteja kutoka Kongo ananunua kwangu Kigoma, nitoe risiti ya EFD? | efd/threshold_count | conf=high |
| 42 | everyday | mke wangu ni Mrwanda, anahitaji TIN? | tax_administration/how_process | conf=high |
| 43 | mtaani | braza mfanyakazi wangu ni Mchina, NSSF anakatwa sawa? | nssf/who_pays | conf=high |
| 44 | mtaani | mkuu duka langu liko Mwanza, nalipa SDL lini? | sdl/deadline_when | conf=high |
| 45 | mix | my Kenyan employee anakatwa NSSF kama Watanzania? | nssf/who_pays | conf=high |
| 46 | everyday | niko Moshi, VAT inalipwa lini? | vat/deadline_when | conf=high |
| 47 | business | kampuni yangu ya Mbeya inalipa PAYE tarehe ngapi? | paye/deadline_when | conf=high |
| 48 | rural | shamba langu liko Morogoro, nalipa WCF kwa vibarua? | wcf/who_pays | conf=high |
| 49 | everyday | biashara yangu iko Tanga, naanzaje kupata TIN? | tax_administration/how_process | conf=high |
| 50 | rural | duka la Kigoma, mauzo ni milioni mia moja, nasajili VAT? | vat/threshold_count | conf=high |
| 51 | formal | Mfanyakazi wangu ni Mmarekani, kodi yake inalipwa wapi? | paye/who_pays | conf=high |
| 52 | formal | Mkurugenzi wangu ni Mwingereza, ana kikomo cha mshahara wa chini? | minimum_wage/who_pays | conf=high |
| 53 | everyday | mgeni kutoka India anamiliki duka la rejareja Dar, sheria ya wageni inasemaje? | non_citizen_rules/penalty | conf=high |
| 54 | business | raia wa Uganda ana kibali Class B, mshahara wake unakatwa PAYE? | paye/who_pays | conf=high |
| 55 | formal | Kodi ya PAYE nchini Afrika Kusini ni asilimia ngapi? | other/rate_amount | conf=high |
| 56 | everyday | kodi ya mapato Nigeria ni vipi? | other/rate_amount | conf=high |
| 57 | everyday | VAT ya Ghana ni kiasi gani? | other/rate_amount | conf=high |
| 58 | everyday | NSSF ya Burundi inalipwa lini? | other/deadline_when | conf=high |
| 59 | everyday | mshahara wa chini Rwanda ni kiasi gani? | other/rate_amount | conf=high |
| 60 | formal | SDL ya Uganda ni asilimia ngapi? | other/rate_amount | conf=high |
| 61 | business | kodi ya biashara Mozambique ikoje? | other/rate_amount | conf=high |
| 62 | mtaani | braza VAT ya Congo ni ngapi? | other/rate_amount | conf=high |
| 63 | mix | what is PAYE kwa Zambia? | other/rate_amount | conf=high |
| 64 | formal | kodi ya mapato ya kampuni Ethiopia ni asilimia ngapi? | other/rate_amount | conf=high |
| 65 | everyday | PAYE ya Unguja inalipwa lini? | other/deadline_when | conf=high |
| 66 | formal | kodi ya kampuni Zanzibar ni asilimia ngapi? | other/rate_amount | conf=high |
| 67 | everyday | VAT ya Pemba ni kiasi gani? | other/rate_amount | conf=high |
| 68 | mtaani | mkuu leseni ya Zanzibar inalipwa wapi? | other/how_process | conf=high |
| 69 | business | ZSSF inalipwa tarehe ngapi? | other/deadline_when | conf=high |
| 70 | business | mshahara wa chini hoteli Nungwi ni kiasi gani? | other/rate_amount | conf=high |
| 71 | formal | kodi ya mapato ya wafanyakazi wa Unguja hukatwa vipi? | other/rate_amount | conf=high |
| 72 | everyday | TIN ya Zanzibar naipataje? | other/how_process | conf=high |

