# Step 1 phrase banks (floors plan, 2026-12-06): for the advisor (rule correctness) and the founder (naturalness sample)

Every row's gold frame is the recipe that produced the phrase; a reviewer can only find a PHRASE wrong. Placeholders: {N} number form, {D} date phrase, {B} topic name, {HC}/{PAY} headcount/payroll form.


## Extra number forms (value in brackets)  (U05/U06/RT)

- 750000  [750,000]
- TZS 750,000  [750,000]
- shilingi laki saba na nusu  [750,000]
- elfu 800  [800,000]
- milioni 2.5  [2,500,000]
- 2.5m  [2,500,000]
- laki 6  [600,000]
- 600k  [600,000]
- laki saba  [700,000]
- 1,500,000/=  [1,500,000]
- milioni moja na nusu  [1,500,000]
- elfu 250  [250,000]
- shilingi 900,000  [900,000]
- 300k  [300,000]
- laki 2 na nusu  [250,000]
- milioni 3  [3,000,000]

## Extra headcount forms  (U05/U06/RT)

- saba  [7]
- 7  [7]
- tisa  [9]
- 9  [9]
- kumi na watano  [15]
- 15  [15]
- ishirini  [20]
- 20  [20]
- thelathini  [30]
- nane  [8]
- 8  [8]
- kumi na moja  [11]
- 11  [11]

## U05 templates: paye (rate_amount/compute, slot salary_one_employee)  (U05)

- Mshahara wa mfanyakazi wangu ni {N}, PAYE ni ngapi?
- Namlipa mfanyakazi {N} kwa mwezi, PAYE yake ni kiasi gani?
- PAYE ya mshahara wa {N} ni ngapi?
- Mshahara wake ni {N}, anakatwa PAYE kiasi gani?
- Dada analipwa {N}, PAYE inakuwaje?
- Kwa mshahara wa {N} kwa mwezi, kodi ya PAYE ni shilingi ngapi?

## U05 templates: nssf (rate_amount/compute, slot salary_one_employee)  (U05)

- Nina mfanyakazi analipwa {N}, NSSF yake ni kiasi gani?
- Mshahara ni {N}, mwajiri analipa NSSF ngapi?
- NSSF ya mshahara wa {N} ni ngapi?
- Namlipa mfanyakazi {N}, mchango wangu wa NSSF ni kiasi gani?
- Mfanyakazi wangu anapata {N} kwa mwezi, NSSF inakuwaje?
- Kwa mshahara wa {N}, NSSF ya mwajiri ni shilingi ngapi?

## U05 templates: wcf (rate_amount/compute, slot payroll_total)  (U05)

- Mishahara yote ya kampuni ni {N} kwa mwezi, WCF ni ngapi?
- Jumla ya mishahara tunayolipa ni {N}, WCF ni kiasi gani?
- Kwa mishahara ya jumla {N}, nalipa WCF shilingi ngapi?
- Payroll yetu ni {N} kwa mwezi, WCF ni ngapi?
- Mishahara ya wote kwa mwezi ni {N}, WCF yake ni kiasi gani?
- Tunalipa mishahara ya {N} kwa pamoja, WCF inakuwaje?

## U05 templates: vat (threshold_count/applicability, slot amount)  (U05)

- Mauzo yangu ya mwaka ni {N}, nisajili VAT?
- Nimefanya mauzo ya {N} kwa mwaka, VAT inanihusu?
- Turnover yangu ni {N} kwa mwaka, nahitaji kusajili VAT?
- Biashara yangu inauza {N} kwa mwaka, VAT ni lazima?
- Mauzo ya mwaka mzima ni {N}, nilipe VAT?
- Kwa mauzo ya {N} kwa mwaka, nasajili VAT au la?

## U06 binding 'headcount' -> employee_count (sdl)  (U06)

- Tuko {N} kazini, SDL inanihusu?
- Wafanyakazi wangu ni {N} tu
- Nina watu {N} wanaofanya kazi kwangu, SDL ni lazima?
- Kwenye biashara yangu tunafanya kazi {N}, nilipe SDL?
- Idadi ya wafanyakazi wangu ni {N}, SDL ipo?
- Nimeajiri {N}, SDL inahusu?

## U06 binding 'salary_one' -> salary_one_employee (paye)  (U06)

- Mshahara wa mfanyakazi mmoja ni {N}, PAYE ni ngapi?
- Dada wa kazi analipwa {N} kwa mwezi, PAYE yake ni ipi?
- Mfanyakazi wangu mmoja ana mshahara wa {N}, anakatwa PAYE kiasi gani?
- Huyu mmoja nampa {N} kila mwezi, PAYE ni kiasi gani?
- Mshahara wangu mimi ni {N}, PAYE ni ngapi?
- Mshahara wa fundi wangu ni {N}, PAYE inakuwaje?

## U06 binding 'payroll_total' -> payroll_total (wcf)  (U06)

- Jumla ya mishahara ya wote ni {N} kwa mwezi, WCF ni kiasi gani?
- Mishahara yote ya wafanyakazi wangu ni {N}, WCF inakuwaje?
- Kila mwezi tunalipa mishahara {N} kwa pamoja, WCF ni ngapi?
- Payroll ya kampuni yote ni {N}, WCF ni shilingi ngapi?
- Mishahara ya wafanyakazi wote kwa pamoja ni {N}, WCF ni ngapi?
- Tunatumia {N} kwa mishahara ya wote kwa mwezi, WCF ni kiasi gani?

## U06 binding 'turnover' -> amount (vat)  (U06)

- Mauzo ya mwaka mzima ni {N}, VAT inanihusu?
- Turnover ya biashara yangu kwa mwaka ni {N}, nisajili VAT?
- Nauza jumla ya {N} kwa mwaka, VAT ni lazima?
- Biashara yangu inaingiza {N} kwa mwaka, nilipe VAT?
- Mapato ya mauzo yangu kwa mwaka ni {N}, VAT ipo?
- Duka langu linauza {N} kwa mwaka, nisajili VAT?

## U07 date phrases (copied into dates_raw)  (U07)

- tarehe 7 Machi
- Julai mosi
- mwezi uliopita
- mwaka jana
- tarehe 15
- mwisho wa Juni
- wiki iliyopita
- Januari 2026
- tarehe 20 Aprili
- Februari mosi
- mwezi wa tano
- Disemba 2025
- jana
- juzi
- tarehe 30 Septemba
- mwanzoni mwa mwaka
- mwezi huu
- Oktoba 2026
- tarehe 1 Julai 2026
- robo ya pili
- mwishoni mwa mwezi uliopita
- Mei 2026
- tarehe 5
- Novemba mosi
- Agosti 2025
- tarehe 25 Juni
- wiki hii
- mwaka huu
- Juni 2026
- tarehe 10 Machi

## U07 templates (topic / ask)  (U07)

- [paye/deadline_when] Nilichelewa kulipa PAYE ya {D}, nini kinafuata?
- [paye/penalty] PAYE ya {D} sijalipa, adhabu ni nini?
- [nssf/penalty] Michango ya NSSF ya {D} sijalipa, adhabu ni nini?
- [nssf/deadline_when] Michango ya NSSF ya {D} nilipaswa kulipa lini?
- [tax_administration/deadline_when] Nilianza biashara {D}, naomba TIN lini?
- [vat/deadline_when] Return ya VAT ya {D} niiwasilishe lini?
- [wcf/deadline_when] Mfanyakazi aliumia {D}, nipeleke taarifa WCF lini?
- [sdl/penalty] SDL ya {D} nililipa kuchelewa, nini kinafuata?
- [sdl/deadline_when] SDL ya {D} inalipwa lini?
- [wcf/deadline_when] Nilimwajiri mfanyakazi wa kwanza {D}, nijisajili WCF lini?

## U09 context-free fragments (confidence low, not_understood)  (U09)

- 7
- 8
- 9
- 11
- 13
- 15
- 20
- 30
- 50
- 100
- elfu 5
- mia moja
- nne
- tano
- saba
- tisa
- kumi na tano
- ishirini
- arobaini
- hamsini
- ngapi?
- je?
- vipi?
- lini?
- nani?
- wapi?
- kwa nini
- kiasi gani?
- asilimia ngapi?
- tarehe ngapi?
- siku ngapi?
- miezi mingapi?
- kila mwezi?
- au?
- hiyo ni?
- hii je
- ile ile
- bado
- tena?
- TZS 500,000
- 500k
- laki 5
- elfu 50
- asilimia 5
- 5%
- 10%
- 3.5%
- milioni 2
- laki mbili
- elfu 300
- nusu milioni
- 1,200,000
- 26
- 28
- 45
- 60
- 84
- mia mbili
- 12.5
- kumi
- arobaini na tano
- ni ngapi
- ni lini
- inakuwaje?
- na?
- hapo?
- kama?
- basi nini?
- ina maana?
- yaani?
- mwezi?
- mwaka?
- wiki?
- kila mwaka?
- ngapi hizo?
- ni nani?
- wapi hapo?
- kwa kila mmoja?
- kwa wote?
- mara ngapi?
- TIN?
- namba?
- fomu?
- kodi?
- ushuru?
- faini?
- adhabu?
- kiwango?
- kizingiti?
- mchango?
- asilimia?
- malipo?
- cheti?
- leseni?
- usajili?

## U09 bare number after an answered question: prior question  (U09)

- [sdl] SDL ni asilimia ngapi?
- [sdl] Nani analipa SDL?
- [paye] PAYE ni asilimia ngapi?
- [paye] PAYE inalipwa lini?
- [nssf] NSSF ni asilimia ngapi?
- [wcf] WCF ni asilimia ngapi?
- [nssf] Adhabu ya NSSF ni ipi?
- [wcf] WCF inalipwa na nani?

## U10 joins between two real authored questions  (U10)

- ' na pia '
- ', '
- ' halafu '
- ' tena '
- ' pamoja na '
- '; pia '

## CV01 follow-up patterns  (CV01)

- na kama ni {N}?
- vipi ukiwa {N}?
- je, kama ni {N}?
- ikiwa ni {N} je?
- na {N} je?
- ukiwa {N} inakuwaje?
- sasa ni {N}, vipi?
- na ikiwa nina {N}?
- vipi kama ni {N} tu?
- halafu {N}?

## CV02 pending-slot answer wrappers  (CV02)

- hc: {N}
- hc: tuko {N}
- hc: ni {N}
- hc: wafanyakazi {N}
- hc: tunafanya kazi {N}
- hc: {N} tu
- hc: nina watu {N}
- hc: kama {N}
- num: {N}
- num: mshahara ni {N}
- num: analipwa {N}
- num: ni {N} kwa mwezi
- num: {N} kila mwezi
- num: anapata {N}
- num: mshahara wake {N}
- num: {N} tu
- pay: {N}
- pay: mishahara yote ni {N}
- pay: jumla ni {N}
- pay: ni {N} kwa mwezi
- pay: {N} kwa pamoja
- pay: tunalipa {N}
- pay: payroll ni {N}
- pay: {N} tu

## CV02 first questions that lead to the pending ask  (CV02)

- [sdl] Je, SDL inanihusu biashara yangu?
- [sdl] Naomba kujua kama nalipa SDL
- [sdl] SDL ni lazima kwangu?
- [sdl] Nahitaji kulipa SDL?
- [sdl] Biashara yangu inalipa SDL?
- [sdl] SDL inanigusa mimi?
- [paye] PAYE yangu ni ngapi?
- [paye] Nilipe PAYE kiasi gani kwa mfanyakazi?
- [paye] Naomba kujua PAYE ya mfanyakazi wangu
- [paye] PAYE ya mshahara ni kiasi gani?
- [paye] Nikate PAYE ngapi?
- [wcf] WCF ni kiasi gani?
- [wcf] Nalipa WCF shilingi ngapi?
- [wcf] WCF yangu ya mwezi ni ngapi?
- [wcf] Nahesabuje WCF?

## CV03 corrections  (CV03)

- hapana, nina {N}
- sorry nimekosea, ni {N}
- samahani, ni {N} si kama nilivyosema
- nimekosea, ni {N}
- aah hapana ni {N}
- hapana hapana, ni {N}
- pole, nilimaanisha {N}
- ngoja, ni {N}
- kumbe ni {N}
- nimekosea namba, ni {N}
- hebu rekebisha, ni {N}
- nilikosea kuandika, ni {N}

## CV04 topic-switch patterns  (CV04)

- na ya {B} je?
- vipi kuhusu {B}?
- na {B} ni ipi?
- ile ya {B}?
- sasa {B} je?
- twende kwenye {B}
- nipe ya {B} pia
- na {B} vipi?
- halafu {B}?
- kisha {B} je?
- na {B} pia?
- {B} inakuwaje?

## CV07 continue  (CV07)

- endelea
- zaidi
- eleza zaidi
- niambie zaidi
- endelea tafadhali
- bado, eleza zaidi
- nieleze kwa undani
- na zaidi?
- ongeza maelezo
- endelea basi
- nielewe zaidi
- tafadhali endelea
- nipe maelezo zaidi
- zidi kuelezea
- endelea kuhusu {S}
- eleza zaidi kuhusu {S}
- niambie zaidi kuhusu {S}
- maelezo zaidi ya {S}
- zaidi ya {S} je?
- bado kuhusu {S}, endelea
- ''
- 'tafadhali '
- 'basi '
- 'sasa '
- 'hebu '

## CV01 topic-bound follow-ups / CV03 topic-bound corrections  (CV01/CV03)

- {S} je, ukiwa {N}?
- vipi {S} kama ni {N}?
- {S} ya {N} inakuwaje?
- na {S} ikiwa ni {N}?
- kwa {N}, {S} ni ngapi?
- hapana, {S} ni ya {N}
- nimekosea, kwa {S} ni {N}
- samahani, {S} nilikuwa nahesabu {N}
- hebu rekebisha {S}, ni {N}

## CV04 prior questions before a switch (the ask carries over)  (CV04)

- [sdl/rate_amount] SDL ni asilimia ngapi?
- [sdl/deadline_when] SDL inalipwa lini?
- [sdl/who_pays] Nani analipa SDL?
- [paye/rate_amount] PAYE ni asilimia ngapi?
- [paye/deadline_when] PAYE inalipwa lini?
- [paye/penalty] Adhabu ya PAYE ni ipi?
- [nssf/rate_amount] NSSF ni asilimia ngapi?
- [nssf/deadline_when] NSSF inalipwa lini?
- [nssf/penalty] Adhabu ya NSSF ni ipi?
- [wcf/rate_amount] WCF ni asilimia ngapi?
- [wcf/deadline_when] WCF inalipwa lini?
- [wcf/who_pays] Nani analipa WCF?
- [vat/rate_amount] VAT ni asilimia ngapi?
- [vat/deadline_when] VAT inalipwa lini?
- [vat/penalty] Adhabu ya VAT ni ipi?

## U09 fragment wrappers around a number form  (U09)

- {N}?
- ni {N}
- {N} tu
- {N} hivi
- ni {N} je?

## CV10 menu openers and digit wrappers  (CV10)

- [nssf] na NSSF je?
- [nssf] NSSF?
- [nssf] vipi kuhusu NSSF?
- [nssf] nssf vipi?
- [nssf] je, NSSF?
- [paye] vipi kuhusu PAYE?
- [paye] PAYE?
- [paye] na PAYE je?
- [paye] paye vipi?
- [paye] je, PAYE?
- [sdl] na SDL je?
- [sdl] SDL?
- [sdl] vipi kuhusu SDL?
- [sdl] sdl vipi?
- [sdl] je, SDL?
- [wcf] na WCF je?
- [wcf] WCF?
- [wcf] vipi kuhusu WCF?
- [wcf] wcf vipi?
- [wcf] je, WCF?
- {D}
- namba {D}
- nambari {D}
- ya {D}
- chagua {D}
- naomba {D}
- ile ya {D}
- {D} tafadhali

## RT01 both-figure SDL asks  (RT01)

- Nina wafanyakazi {HC}, mishahara yote ni {PAY}, SDL ni kiasi gani?
- Tuko {HC} kazini na mishahara ya wote ni {PAY} kwa mwezi, SDL ni shilingi ngapi?
- SDL yangu ni kiasi gani, wafanyakazi {HC} na mishahara {PAY} kwa jumla?

## RT01/RT02 compute asks  (RT01/RT02)

- [sdl] Nina wafanyakazi {N}, nilipe SDL kiasi gani kwa mwezi?
- [sdl] Wafanyakazi {N}, SDL ya mwezi ni kiasi gani?
- [paye] Mshahara wa mfanyakazi ni {N}, PAYE ni kiasi gani?
- [paye] PAYE ya {N} kwa mwezi ni shilingi ngapi?
- [nssf] Mfanyakazi analipwa {N}, NSSF ya mwajiri ni ngapi?
- [nssf] NSSF ya mwajiri kwa mshahara wa {N} ni kiasi gani?
- [wcf] Mshahara wa jumla wa kampuni ni {N}, WCF ni ngapi?
- [wcf] WCF kwa mishahara ya jumla {N} ni kiasi gani?

## RT02 applicability vs compute vs rate-statement (topic / ask / task)  (RT02)

- [sdl/threshold_count/applicability] Niko na wafanyakazi {HC}, SDL inanihusu?
- [sdl/rate_amount/compute] Wafanyakazi {HC}, mishahara ya jumla {PAY}, SDL ni kiasi gani?
- [sdl/rate_amount/rate] SDL ni asilimia ngapi?
- [sdl/rate_amount/rate] Kiwango cha SDL ni kipi?
- [paye/rate_amount/compute] Mshahara ni {PAY}, PAYE ni kiasi gani?
- [paye/rate_amount/rate] PAYE ni asilimia ngapi?
- [paye/rate_amount/rate] Viwango vya PAYE ni vipi?
- [nssf/rate_amount/compute] NSSF ya mshahara wa {PAY} ni ngapi?
- [nssf/rate_amount/rate] NSSF ni asilimia ngapi?
- [nssf/other/applicability] Je, NSSF ni lazima kwa mfanyakazi wangu?
- [wcf/rate_amount/compute] Mishahara ya jumla {PAY}, WCF ni ngapi?
- [wcf/rate_amount/rate] WCF ni asilimia ngapi?
- [wcf/other/applicability] Je, WCF inanihusu nikiwa na mfanyakazi mmoja?
- [vat/threshold_count/applicability] Mauzo yangu ni {PAY} kwa mwaka, VAT inanihusu?
- [vat/rate_amount/rate] VAT ni asilimia ngapi?
- [vat/rate_amount/rate] Kiwango cha kawaida cha VAT ni kipi?

## RT03 questions with a missing required figure (the system asks ONE question)  (RT03)

- [sdl] Je, nalipa SDL?
- [sdl] SDL inanihusu mimi?
- [paye] PAYE yangu ni ngapi?
- [paye] Nilipe PAYE kiasi gani kwa mfanyakazi?
- [sdl] Nahitaji kujua nalipa SDL kiasi gani
- [paye] Naomba kujua PAYE ya mfanyakazi wangu
- [wcf] WCF yangu ni kiasi gani?
- [sdl] Biashara yangu inahusika na SDL?
- [paye] Mfanyakazi akate PAYE ngapi?
- [wcf] Nalipa WCF shilingi ngapi?

## RT04 complete questions (the system answers)  (RT04)

- [paye/deadline_when] Tarehe ya mwisho ya kulipa PAYE ni ipi?
- [sdl/how_process] SDL inalipwa kwa kupitia wapi?
- [nssf/penalty] Adhabu ya NSSF ni ipi?
- [wcf/rate_amount] WCF ni asilimia ngapi?
- [sdl/who_pays] Nani analipa SDL?
- [paye/other] PAYE ina mabano mangapi?
- [nssf/deadline_when] NSSF inalipwa lini?
- [wcf/who_pays] Nani analipa WCF?
- [vat/rate_amount] Kiwango cha VAT ni asilimia ngapi?
- [paye/penalty] Adhabu ya kuchelewa PAYE ni ipi?

## RT03/RT04 prefixes  (RT03/RT04)

- ''
- 'habari, '
- 'samahani, '
- 'boss, '
- 'oya, '
- 'naomba kujua: '
- 'swali: '
- 'kwa mfano, '
- 'mambo, '
- 'nisaidie, '

## RT05 short topic openers  (RT05)

- na {X} je?
- vipi kuhusu {X}?
- {X}?
- je, {X}?
- na vipi {X}?
- {X} pia?
- kuhusu {X}
- {X} tafadhali
- swali la {X}
- naomba {X}
