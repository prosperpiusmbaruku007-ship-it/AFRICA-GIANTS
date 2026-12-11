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

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# AN15 LEAD POLARITY (founder ruling, 2026-12-12, native speaker, row q18_01970). "Je, SDL si ya mwajiri?" means "SDL is the employer's, right?": a "si X?" / "si ni X?" / "siyo X?" / "sio X?" question asks to CONFIRM X.
# The lead is Ndiyo if the facts say X is true and Hapana if X is false. "Je, SDL haikatwi kwa mfanyakazi?" (a negative verb) also asks to confirm that negative statement. EVERY lead is followed at once by a short
# restatement that leaves no doubt ("Ndiyo, ni ya mwajiri." / "Hapana, haikatwi kwa mfanyakazi."), then the fact sentence. Each claim is declared ONCE here (X, whether the facts make X true, the restatement, and a pattern the
# answering fact must match so the restatement is grounded); the audit rule A11 re-derives the lead from this table, never from the question's wording.
# CLAIMS: id -> (sid, ask, x_true, restatement, supports (regex the fact must match), [question forms])
CLAIMS = {
    "sdl_employer": ("card_003", W, True, "ni ya mwajiri", r"mwajiri peke", ["Je, SDL ni ya mwajiri?", "SDL ni ya mwajiri, sivyo?", "Je, SDL si ya mwajiri?", "Je, SDL si ni ya mwajiri?", "Je, SDL siyo ya mwajiri?", "Je, SDL sio ya mwajiri?"]),
    "sdl_deducted": ("card_003", W, False, "haikatwi kwa mfanyakazi", r"Haikatwi kwenye mshahara", ["Je, SDL inakatwa kwa mfanyakazi?", "SDL inakatwa kwenye mshahara wa mfanyakazi, sivyo?", "Je, SDL si inakatwa kwa mfanyakazi?", "Je, mfanyakazi anakatwa SDL kwenye mshahara wake?"]),
    "sdl_not_deducted": ("card_003", W, True, "haikatwi kwa mfanyakazi", r"Haikatwi kwenye mshahara", ["Je, SDL haikatwi kwa mfanyakazi?", "Je, mfanyakazi hakatwi SDL kwenye mshahara wake?"]),
    "sdl_employee_pays": ("st:sdl_payer", W, False, "mfanyakazi halipi sehemu ya SDL", r"halipi sehemu", ["Je, mfanyakazi analipa sehemu ya SDL?", "SDL inalipwa na mfanyakazi pia, sivyo?", "Je, mfanyakazi si analipa sehemu ya SDL?"]),
    "sdl_employee_not_pay": ("st:sdl_payer", W, True, "mfanyakazi halipi sehemu ya SDL", r"halipi sehemu", ["Je, mfanyakazi halipi sehemu ya SDL?"]),
    "sdl_employer_only": ("st:sdl_payer", W, True, "ni ya mwajiri pekee", r"MWAJIRI pekee", ["Je, SDL ni ya mwajiri pekee?", "Je, SDL si ya mwajiri pekee?", "Je, SDL si ni ya mwajiri pekee?", "Je, SDL sio ya mwajiri pekee?"]),
    "paye_base_only": ("st:paye_base", O, False, "haikatwi kwenye mshahara wa msingi pekee", r"si mshahara wa msingi pekee", ["Je, PAYE inakatwa kwenye mshahara wa msingi pekee?", "PAYE ni ya mshahara wa msingi tu, sivyo?", "Je, PAYE si inakatwa kwenye mshahara wa msingi pekee?"]),
    "paye_not_base_only": ("st:paye_base", O, True, "haikatwi kwenye mshahara wa msingi pekee", r"si mshahara wa msingi pekee", ["Je, PAYE haikatwi kwenye mshahara wa msingi pekee?"]),
    "paye_all_employment": ("st:paye_base", O, True, "ni ya mapato yote ya ajira", r"MAPATO YA AJIRA", ["Je, PAYE ni ya mapato yote ya ajira?", "Je, PAYE si ya mapato yote ya ajira?", "Je, PAYE si ni ya mapato yote ya ajira?", "Je, PAYE siyo ya mapato yote ya ajira?"]),
    "paye_relief": ("card_005", T, False, "hakuna punguzo la kibinafsi kwenye PAYE", r"haina punguzo tofauti", ["Je, kuna punguzo la kibinafsi kwenye PAYE?", "PAYE ina punguzo la kibinafsi, sivyo?"]),
    "paye_no_relief": ("card_005", T, True, "hakuna punguzo la kibinafsi kwenye PAYE", r"haina punguzo tofauti", ["Je, hakuna punguzo la kibinafsi kwenye PAYE?"]),
    "sdl_all_employers": ("card_002", T, False, "haiwahusu waajiri wote", r"10 au zaidi", ["Je, SDL inawahusu waajiri wote bila kujali idadi ya wafanyakazi?", "SDL ni kwa waajiri wote bila kujali idadi, sivyo?"]),
    "sdl_not_small": ("card_002", T, True, "haiwahusu waajiri wenye wafanyakazi wachache", r"10 au zaidi", ["Je, SDL haiwahusu waajiri wenye wafanyakazi wachache?"]),
    "sdl_ten_plus": ("card_002", T, True, "ni kwa waajiri wenye wafanyakazi 10 au zaidi", r"10 au zaidi", ["Je, SDL ni kwa waajiri wenye wafanyakazi 10 au zaidi?", "Je, SDL si kwa waajiri wenye wafanyakazi 10 au zaidi?", "Je, SDL si ni kwa waajiri wenye wafanyakazi 10 au zaidi?"]),
    "vat_adviser_must": ("card_021", T, True, "anahitaji kusajili VAT hata mauzo yakiwa madogo", r"bila kujali kiasi", ["Je, mshauri mwenye leseni anahitaji kusajili VAT hata mauzo yakiwa madogo?", "Mshauri mwenye leseni lazima ajisajili VAT hata mauzo yakiwa madogo, sivyo?", "Je, mshauri mwenye leseni si lazima ajisajili VAT hata mauzo yakiwa madogo?", "Je, mshauri mwenye leseni si ni lazima ajisajili VAT hata mauzo yakiwa madogo?"]),
    "vat_adviser_not_need": ("card_021", T, False, "anahitaji kusajili VAT hata mauzo yakiwa madogo", r"bila kujali kiasi", ["Je, mshauri mwenye leseni hahitaji kusajili VAT mauzo yakiwa madogo?"]),
    "vat_engineer_must": ("st:vat_professional_services", T, True, "anahitaji kusajili VAT", r"bila kujali kiasi", ["Je, mhandisi mwenye leseni anahitaji kusajili VAT?", "Mhandisi mwenye leseni lazima ajisajili VAT, sivyo?", "Je, mhandisi mwenye leseni si lazima ajisajili VAT?", "Je, mhandisi mwenye leseni si ni lazima ajisajili VAT?"]),
    "vat_engineer_not_need": ("st:vat_professional_services", T, False, "anahitaji kusajili VAT", r"bila kujali kiasi", ["Je, mhandisi mwenye leseni hahitaji kusajili VAT?"]),
}


def claim_lead(cid):
    """The FULL lead of a claim: the verdict word and its restatement, e.g. 'Ndiyo, ni ya mwajiri.'"""
    c = CLAIMS[cid]
    return ("Ndiyo, " if c[2] else "Hapana, ") + c[3] + "."


# (sid, question, ask, lead, claim id): the pool the builder reads
AN15 = [(c[0], q, c[1], claim_lead(cid), cid) for cid, c in CLAIMS.items() for q in c[5]]
