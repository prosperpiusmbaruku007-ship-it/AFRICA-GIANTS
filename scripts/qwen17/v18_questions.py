# -*- coding: utf-8 -*-
"""v18 round 2 AUTHORED QUESTIONS for the writer rows (founder, 2026-12-10: 'author more questions per source ... qualifier-specific vs general'). Natural Swahili written by the project (no model wrote them); no answer figure is copied into a question; none is a sealed text (the builder drops any that touches
a sealed set). Three lists:
  QS    qualifier-specific questions: each names something (a type of person, an event, a later clause) that only ONE sentence of its source holds. `pick` is the index of THAT sentence (the author's declaration), `expect` a fragment that sentence must contain: the builder
        REFUSES a row whose answer lacks `expect` (an independent check of the author's pick, not of the code's choice).
  PARA  general paraphrases of the seed questions of a source (new wording, same ask): the answer follows the ask, as in v17.
  AN15  lead-polarity questions (positive, NEGATED premise, tag question) with the lead the answer must start with, declared per question from what the statement says.
Importing this module does nothing (R40)."""

R, D, W, P, T, H, O = "rate_amount", "deadline_when", "who_pays", "penalty", "threshold_count", "how_process", "other"

# (sid, question, ask, lead, pick, qual, expect)
QS = [
    ("card_021", "Mimi ni mhasibu mwenye leseni, nalazimika kusajili VAT hata mauzo yakiwa madogo?", T, "Ndiyo.", 1, "mtoa huduma wa kitaalamu", "bila kujali kiasi"),
    ("card_021", "Mkaguzi wa hesabu mwenye leseni anahitaji kuwa na VAT kabla ya kufikisha kizingiti?", T, "Ndiyo.", 1, "mtoa huduma wa kitaalamu", "bila kujali kiasi"),
    ("card_022", "VAT ya malipo ya kidijitali kwa mteja asiyesajiliwa VAT ni asilimia ngapi?", R, None, 1, "malipo ya kielektroniki", "asilimia 16"),
    ("card_013", "Mfanyakazi akiumia kazini amjulishe mwajiri ndani ya siku ngapi?", D, None, 0, "mfanyakazi", "siku 2 za kazi"),
    ("card_013", "Mwajiri aijulishe WCF kuhusu ajali ndani ya siku ngapi?", D, None, 1, "mwajiri", "siku 7"),
    ("card_011", "Mapato ghafi yanayotumika kuhesabu WCF yanajumuisha nini?", O, None, 1, "mapato ghafi", "mshahara wa msingi"),
    ("card_011", "Mchango wa WCF hukatwa kwenye mshahara wa mfanyakazi?", W, "Hapana.", 2, "haukatwi", "haukatwi kwenye mshahara"),
    ("card_011", "Mchango wa WCF wa mwezi hulipwa lini?", D, None, 3, "ndani ya mwezi", "ndani ya mwezi mmoja"),
    ("card_015", "Nikizaa watoto mapacha likizo yangu ya uzazi yenye malipo ni siku ngapi?", T, None, 1, "none", "siku 100"),
    ("card_015", "Nikijifungua nimpe mwajiri notisi ya miezi mingapi kabla?", T, None, 2, "none", "miezi 3 kabla"),
    ("card_017", "Mfanyakazi akifiwa na mtoto, ana likizo yenye malipo ya siku ngapi?", T, None, 1, "kifo cha mtoto", "siku 4 zenye malipo"),
    ("card_009", "Michango ya NSSF isipolipwa kwa wakati inatozwa nini?", P, None, 1, "none", "adhabu ya asilimia 5"),
    ("card_020", "Mtu anaweza kuwa na TIN mbili kwa kodi tofauti?", O, "Hapana.", 1, "none", "TIN moja tu"),
    ("card_020", "TRA inatoa TIN ndani ya siku ngapi tangu nitume ombi?", D, None, 2, "none", "siku 7 tangu ombi"),
    ("card_005", "Kiasi cha kwanza cha mshahara ambacho hakikatwi PAYE ni kipi?", T, None, 1, "none", "TZS 270,000"),
    ("card_018", "Nitajuaje kima cha chini cha mshahara cha sekta yangu?", H, None, 1, "none", "tazama Amri"),
    ("card_014", "Likizo ya mwaka inapangwa ichukuliwe ndani ya muda gani?", D, None, 1, "none", "ndani ya miezi 6"),
    ("st:notice", "Notisi ya kuacha kazi katika mwezi wa kwanza ni siku ngapi?", T, None, 0, "mwezi wa kwanza", "mwezi wa kwanza ni siku 7"),
    ("st:notice", "Mfanyakazi wa mshahara wa kila mwezi akiachishwa kazi anapewa notisi ya siku ngapi baada ya mwezi wa kwanza?", T, None, 1, "kila mwezi", "siku 28 kwa wa kila mwezi"),
    ("st:notice", "Mkataba unaweza kuweka notisi ndefu kuliko ya sheria?", T, "Ndiyo.", 2, "mkataba", "Mkataba unaweza kuweka muda mrefu"),
    ("st:director_fees_wht", "Mkurugenzi asiye mkaazi wa kikodi akikatwa asilimia 15, ni kodi ya mwisho?", R, "Ndiyo.", 2, "asiye mkaazi", "asiye mkaazi wa kikodi"),
    ("st:director_fees_wht", "Mkurugenzi mkaazi wa kikodi akikatwa asilimia 15, ni kodi ya mwisho?", R, "Hapana.", 3, "mkaazi wa kikodi", "si kodi ya mwisho"),
    ("st:sdl_base", "Posho zinaingia kwenye msingi wa SDL?", O, "Ndiyo.", 2, "posho", "posho ZIMO"),
    ("st:sdl_payer", "Mfanyakazi analipa sehemu yoyote ya SDL?", W, "Hapana.", 2, "none", "halipi sehemu yoyote"),
    ("st:severance", "Mfanyakazi aliyeachishwa kwa utovu wa nidhamu analipwa severance?", T, "Hapana.", 1, "utovu wa nidhamu", "utovu wa nidhamu"),
    ("st:vat_withholding_rates", "Muuzaji anapewa nini kama ushahidi wa VAT iliyozuiwa?", O, None, 3, "cheti", "cheti cha zuio"),
    ("st:vat_withholding_rates", "VAT ya zuio ni VAT yote ya muuzaji?", O, "Hapana.", 2, "none", "si VAT yote"),
    ("st:vat_professional_services", "Taasisi ya Serikali inayofanya biashara inasajiliwa VAT?", T, "Ndiyo.", 1, "taasisi za serikali", "Taasisi za Serikali"),
    ("st:business_licence_validity", "Leseni ya kundi A inatolewa na nani?", O, None, 1, "kundi A", "kundi A"),
    ("st:sdl_how_to_file_pay", "SDL inawasilishwa kwa TRA kupitia mfumo gani?", H, None, 1, "none", "IDRAS"),
    ("st:brela_annual_return_deadline", "Nikichelewa kuwasilisha annual return zaidi ya siku ngapi kuna faini?", P, None, 1, "none", "siku 28"),
    ("st:overtime", "Overtime isizidi saa ngapi kwa wiki nne?", T, None, 1, "none", "saa 50"),
]

# (sid, question, ask, lead or None)
PARA = [
    ("card_001", "SDL ni asilimia ngapi ya mishahara?", R, None), ("card_001", "Kiwango cha ushuru wa kuendeleza ujuzi kwa mwezi ni kipi?", R, None),
    ("card_002", "SDL inamhusu mwajiri mwenye wafanyakazi wangapi?", T, None), ("card_002", "Kuanzia wafanyakazi wangapi nalipa SDL?", T, None),
    ("card_003", "Nani analipa SDL?", W, None), ("card_003", "Mfanyakazi anakatwa SDL kwenye mshahara?", W, "Hapana."),
    ("card_004", "Viwango vya PAYE kwa mwezi ni vipi?", R, None), ("card_004", "PAYE inakatwa kwa asilimia ngapi kulingana na mshahara?", R, None),
    ("card_006", "PAYE inapelekwa TRA lini?", D, None), ("card_006", "Mwisho wa kulipa PAYE ya mwezi ni tarehe ngapi?", D, None),
    ("card_007", "NSSF ni asilimia ngapi kwa jumla?", R, None), ("card_007", "Michango ya NSSF ya mwajiri na mfanyakazi kwa pamoja ni kiasi gani?", R, None),
    ("card_008", "Mchango wa mwajiri wa NSSF ni asilimia ngapi?", R, None), ("card_008", "Mimi mwajiri nalipa NSSF kiasi gani cha mshahara?", R, None),
    ("card_010", "Nikichelewa kulipa NSSF kuna adhabu gani?", P, None), ("card_010", "Adhabu ya kuchelewesha michango ya NSSF ni kiasi gani?", P, None),
    ("card_011", "WCF ni asilimia ngapi ya mishahara?", R, None), ("card_011", "Mwajiri anachangia WCF kiasi gani?", R, None),
    ("card_014", "Likizo ya mwaka ni siku ngapi kwa mfanyakazi?", T, None), ("card_014", "Mfanyakazi ana haki ya siku ngapi za likizo kwa mzunguko?", T, None),
    ("card_015", "Likizo ya uzazi yenye malipo ni siku ngapi?", T, None), ("card_015", "Mama anayejifungua mtoto mmoja anapata siku ngapi za likizo?", T, None),
    ("card_017", "Likizo ya baba mtoto akizaliwa ni siku ngapi?", T, None), ("card_017", "Baba mwajiriwa anapewa siku ngapi za likizo ya uzazi?", T, None),
    ("card_019", "Dada wa kazi analipwa kima gani cha chini kwa mwezi?", R, None), ("card_019", "Mfanyakazi wa nyumbani ana kima gani cha chini cha mshahara?", R, None),
    ("card_020", "TIN naomba ndani ya muda gani?", D, None), ("card_020", "Nani anatakiwa kuomba TIN na lini?", D, None),
    ("card_021", "Nisajili VAT nikifikisha mauzo ya kiasi gani?", T, None), ("card_021", "Kizingiti cha kusajili VAT ni TZS ngapi kwa mwaka?", T, None),
    ("card_022", "VAT ya kawaida ni asilimia ngapi?", R, None), ("card_022", "Kiwango cha VAT kwa bidhaa za kawaida ni kipi?", R, None),
    ("st:notice", "Notisi ya kuachishwa kazi ni siku ngapi?", T, None), ("st:overtime", "Overtime inalipwa kiasi gani?", R, None), ("st:severance", "Severance pay inastahili baada ya muda gani?", T, None),
    ("st:sdl_payer", "SDL inalipwa na nani?", W, None), ("st:sdl_base", "SDL inahesabiwa kwenye nini?", O, None), ("st:sdl_how_to_file_pay", "SDL inawasilishwa lini?", D, None),
    ("st:paye_base", "PAYE inakatwa kwenye nini?", O, None), ("st:tin_apply_deadline", "TIN naomba ndani ya siku ngapi nikianza kazi?", D, None),
    ("st:vat_withholding_rates", "VAT ya zuio kwa bidhaa ni asilimia ngapi?", R, None), ("st:business_licence_validity", "Leseni ya biashara inalipiwa kwa muda gani?", T, None),
    ("st:director_fees_wht", "Ada ya mkurugenzi inakatwa zuio kiasi gani?", R, None), ("st:brela_annual_return_deadline", "Annual return inawasilishwa lini?", D, None),
    ("st:annual_leave", "Likizo ya mwaka ni siku ngapi?", T, None),
]

# (sid, question, ask, lead): positive premise, NEGATED premise, tag question. The lead is what the statement makes TRUE for that exact claim.
AN15 = [
    ("card_003", "Je, mfanyakazi anakatwa SDL kwenye mshahara wake?", W, "Hapana."), ("card_003", "Je, mfanyakazi hakatwi SDL kwenye mshahara wake?", W, "Ndiyo."), ("card_003", "SDL inakatwa kwenye mshahara wa mfanyakazi, sivyo?", W, "Hapana."),
    ("card_003", "SDL ni ya mwajiri peke yake, sivyo?", W, "Ndiyo."), ("card_003", "Je, SDL si ya mwajiri?", W, "Hapana."),
    ("st:sdl_payer", "Je, mfanyakazi analipa sehemu ya SDL?", W, "Hapana."), ("st:sdl_payer", "Je, mfanyakazi halipi sehemu ya SDL?", W, "Ndiyo."), ("st:sdl_payer", "SDL inalipwa na mfanyakazi pia, sivyo?", W, "Hapana."),
    ("st:vat_medicines", "Je, dawa za binadamu zinatozwa VAT?", R, "Hapana."), ("st:vat_medicines", "Je, dawa za binadamu hazitozwi VAT?", R, "Ndiyo."), ("st:vat_medicines", "Dawa za binadamu zinatozwa VAT, sivyo?", R, "Hapana."),
    ("st:vat_medical_services", "Je, huduma za hospitali zina VAT?", R, "Hapana."), ("st:vat_medical_services", "Je, huduma za hospitali hazina VAT?", R, "Ndiyo."), ("st:vat_medical_services", "Huduma za hospitali zinatozwa VAT, sivyo?", R, "Hapana."),
    ("st:paye_base", "Je, PAYE inakatwa kwenye mshahara wa msingi pekee?", O, "Hapana."), ("st:paye_base", "Je, PAYE haikatwi kwenye mshahara wa msingi pekee?", O, "Ndiyo."), ("st:paye_base", "PAYE ni ya mshahara wa msingi tu, sivyo?", O, "Hapana."),
    ("card_005", "Je, kuna punguzo la kibinafsi kwenye PAYE?", T, "Hapana."), ("card_005", "Je, hakuna punguzo la kibinafsi kwenye PAYE?", T, "Ndiyo."), ("card_005", "PAYE ina punguzo la kibinafsi, sivyo?", T, "Hapana."),
    ("card_002", "Je, SDL inawahusu waajiri wote bila kujali idadi ya wafanyakazi?", T, "Hapana."), ("card_002", "Je, SDL haiwahusu waajiri wenye wafanyakazi wachache?", T, "Ndiyo."), ("card_002", "SDL ni kwa waajiri wote bila kujali idadi, sivyo?", T, "Hapana."),
    ("card_021", "Je, mshauri mwenye leseni anahitaji kusajili VAT hata mauzo yakiwa madogo?", T, "Ndiyo."), ("card_021", "Je, mshauri mwenye leseni hahitaji kusajili VAT mauzo yakiwa madogo?", T, "Hapana."), ("card_021", "Mshauri mwenye leseni lazima ajisajili VAT bila kujali mauzo, sivyo?", T, "Ndiyo."),
    ("st:vat_professional_services", "Je, mhandisi mwenye leseni anahitaji kusajili VAT?", T, "Ndiyo."), ("st:vat_professional_services", "Je, mhandisi mwenye leseni hahitaji kusajili VAT?", T, "Hapana."), ("st:vat_professional_services", "Mhandisi mwenye leseni lazima ajisajili VAT, sivyo?", T, "Ndiyo."),
]
