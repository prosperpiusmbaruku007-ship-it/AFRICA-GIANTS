# -*- coding: utf-8 -*-
"""FLOORS PLAN STEP 1 (2026-12-06, founder: "step 1 (mechanical) now"): U05, U06, U07, U09, U10, CV01-CV04, CV07, CV10, RT01-RT05.

MECHANICAL = every row's gold frame is the RECIPE that produced the phrase (a number form carries its integer, a date phrase is copied into `dates_raw`, a fragment is `confidence: low`),
never a model's guess. The banks below are the only thing a reviewer can find wrong, so they are plain data at the top of this file and are printed, one per rule, by
`python scripts/qwen17/gen_floors_step1.py --review` into docs/qwen17_phrase_banks/REVIEW_step1.md for the advisor (rule correctness) and the founder (naturalness sample).

Rows go through the SAME helpers and the SAME check_row/dedupe/sealed-overlap guards as every other generator (B.add_understand), so nothing here bypasses a gate.
`generate(B)` is called by build_dataset.build(); B is the builder module (its frame/add_understand/RNG/L/C/POL/F).
"""
import itertools
import json
import os
import sys

# ---------------------------------------------------------------- BANKS (data; reviewed)
NUM_EXTRA = [("750000", 750000), ("TZS 750,000", 750000), ("shilingi laki saba na nusu", 750000), ("elfu 800", 800000), ("milioni 2.5", 2500000), ("2.5m", 2500000),
             ("laki 6", 600000), ("600k", 600000), ("laki saba", 700000), ("1,500,000/=", 1500000), ("milioni moja na nusu", 1500000), ("elfu 250", 250000),
             ("shilingi 900,000", 900000), ("300k", 300000), ("laki 2 na nusu", 250000), ("milioni 3", 3000000)]
HC_EXTRA = [("saba", 7), ("7", 7), ("tisa", 9), ("9", 9), ("kumi na watano", 15), ("15", 15), ("ishirini", 20), ("20", 20), ("thelathini", 30), ("nane", 8), ("8", 8), ("kumi na moja", 11), ("11", 11)]

U05_TPL = {   # topic -> (ask, task, slot, [templates])
    "paye": ("rate_amount", "compute", "salary_one_employee", ["Mshahara wa mfanyakazi wangu ni {N}, PAYE ni ngapi?", "Namlipa mfanyakazi {N} kwa mwezi, PAYE yake ni kiasi gani?", "PAYE ya mshahara wa {N} ni ngapi?",
             "Mshahara wake ni {N}, anakatwa PAYE kiasi gani?", "Dada analipwa {N}, PAYE inakuwaje?", "Kwa mshahara wa {N} kwa mwezi, kodi ya PAYE ni shilingi ngapi?"]),
    "nssf": ("rate_amount", "compute", "salary_one_employee", ["Nina mfanyakazi analipwa {N}, NSSF yake ni kiasi gani?", "Mshahara ni {N}, mwajiri analipa NSSF ngapi?", "NSSF ya mshahara wa {N} ni ngapi?",
             "Namlipa mfanyakazi {N}, mchango wangu wa NSSF ni kiasi gani?", "Mfanyakazi wangu anapata {N} kwa mwezi, NSSF inakuwaje?", "Kwa mshahara wa {N}, NSSF ya mwajiri ni shilingi ngapi?"]),
    "wcf": ("rate_amount", "compute", "payroll_total", ["Mishahara yote ya kampuni ni {N} kwa mwezi, WCF ni ngapi?", "Jumla ya mishahara tunayolipa ni {N}, WCF ni kiasi gani?", "Kwa mishahara ya jumla {N}, nalipa WCF shilingi ngapi?",
            "Payroll yetu ni {N} kwa mwezi, WCF ni ngapi?", "Mishahara ya wote kwa mwezi ni {N}, WCF yake ni kiasi gani?", "Tunalipa mishahara ya {N} kwa pamoja, WCF inakuwaje?"]),
    "vat": ("threshold_count", "applicability", "amount", ["Mauzo yangu ya mwaka ni {N}, nisajili VAT?", "Nimefanya mauzo ya {N} kwa mwaka, VAT inanihusu?", "Turnover yangu ni {N} kwa mwaka, nahitaji kusajili VAT?",
            "Biashara yangu inauza {N} kwa mwaka, VAT ni lazima?", "Mauzo ya mwaka mzima ni {N}, nilipe VAT?", "Kwa mauzo ya {N} kwa mwaka, nasajili VAT au la?"]),
}
U06_BIND = {  # binding -> (topic, ask, task, slot, [templates], conf)
    "headcount": ("sdl", "threshold_count", "applicability", "employee_count", ["Tuko {N} kazini, SDL inanihusu?", "Wafanyakazi wangu ni {N} tu", "Nina watu {N} wanaofanya kazi kwangu, SDL ni lazima?",
                  "Kwenye biashara yangu tunafanya kazi {N}, nilipe SDL?", "Idadi ya wafanyakazi wangu ni {N}, SDL ipo?", "Nimeajiri {N}, SDL inahusu?"], "medium"),
    "salary_one": ("paye", "rate_amount", "compute", "salary_one_employee", ["Mshahara wa mfanyakazi mmoja ni {N}, PAYE ni ngapi?", "Dada wa kazi analipwa {N} kwa mwezi, PAYE yake ni ipi?",
                   "Mfanyakazi wangu mmoja ana mshahara wa {N}, anakatwa PAYE kiasi gani?", "Huyu mmoja nampa {N} kila mwezi, PAYE ni kiasi gani?", "Mshahara wangu mimi ni {N}, PAYE ni ngapi?",
                   "Mshahara wa fundi wangu ni {N}, PAYE inakuwaje?"], "high"),
    "payroll_total": ("wcf", "rate_amount", "compute", "payroll_total", ["Jumla ya mishahara ya wote ni {N} kwa mwezi, WCF ni kiasi gani?", "Mishahara yote ya wafanyakazi wangu ni {N}, WCF inakuwaje?",
                      "Kila mwezi tunalipa mishahara {N} kwa pamoja, WCF ni ngapi?", "Payroll ya kampuni yote ni {N}, WCF ni shilingi ngapi?", "Mishahara ya wafanyakazi wote kwa pamoja ni {N}, WCF ni ngapi?",
                      "Tunatumia {N} kwa mishahara ya wote kwa mwezi, WCF ni kiasi gani?"], "high"),
    "turnover": ("vat", "threshold_count", "applicability", "amount", ["Mauzo ya mwaka mzima ni {N}, VAT inanihusu?", "Turnover ya biashara yangu kwa mwaka ni {N}, nisajili VAT?", "Nauza jumla ya {N} kwa mwaka, VAT ni lazima?",
                 "Biashara yangu inaingiza {N} kwa mwaka, nilipe VAT?", "Mapato ya mauzo yangu kwa mwaka ni {N}, VAT ipo?", "Duka langu linauza {N} kwa mwaka, nisajili VAT?"], "high"),
}
DATES = ["tarehe 7 Machi", "Julai mosi", "mwezi uliopita", "mwaka jana", "tarehe 15", "mwisho wa Juni", "wiki iliyopita", "Januari 2026", "tarehe 20 Aprili", "Februari mosi", "mwezi wa tano", "Disemba 2025",
         "jana", "juzi", "tarehe 30 Septemba", "mwanzoni mwa mwaka", "mwezi huu", "Oktoba 2026", "tarehe 1 Julai 2026", "robo ya pili", "mwishoni mwa mwezi uliopita", "Mei 2026", "tarehe 5", "Novemba mosi",
         "Agosti 2025", "tarehe 25 Juni", "wiki hii", "mwaka huu", "Juni 2026", "tarehe 10 Machi"]
U07_TPL = [  # (topic, ask, template)
    ("paye", "deadline_when", "Nilichelewa kulipa PAYE ya {D}, nini kinafuata?"), ("paye", "penalty", "PAYE ya {D} sijalipa, adhabu ni nini?"), ("nssf", "penalty", "Michango ya NSSF ya {D} sijalipa, adhabu ni nini?"),
    ("nssf", "deadline_when", "Michango ya NSSF ya {D} nilipaswa kulipa lini?"), ("tax_administration", "deadline_when", "Nilianza biashara {D}, naomba TIN lini?"), ("vat", "deadline_when", "Return ya VAT ya {D} niiwasilishe lini?"),
    ("wcf", "deadline_when", "Mfanyakazi aliumia {D}, nipeleke taarifa WCF lini?"), ("sdl", "penalty", "SDL ya {D} nililipa kuchelewa, nini kinafuata?"), ("sdl", "deadline_when", "SDL ya {D} inalipwa lini?"),
    ("wcf", "deadline_when", "Nilimwajiri mfanyakazi wa kwanza {D}, nijisajili WCF lini?"),
]
FRAGMENTS = ["7", "8", "9", "11", "13", "15", "20", "30", "50", "100", "elfu 5", "mia moja", "nne", "tano", "saba", "tisa", "kumi na tano", "ishirini", "arobaini", "hamsini", "ngapi?", "je?", "vipi?", "lini?", "nani?",
             "wapi?", "kwa nini", "kiasi gani?", "asilimia ngapi?", "tarehe ngapi?", "siku ngapi?", "miezi mingapi?", "kila mwezi?", "au?", "hiyo ni?", "hii je", "ile ile", "bado", "tena?", "TZS 500,000", "500k", "laki 5",
             "elfu 50", "asilimia 5", "5%", "10%", "3.5%", "milioni 2", "laki mbili", "elfu 300", "nusu milioni", "1,200,000", "26", "28", "45", "60", "84", "mia mbili", "12.5", "kumi", "arobaini na tano", "ni ngapi", "ni lini",
             "inakuwaje?", "na?", "hapo?", "kama?", "basi nini?", "ina maana?", "yaani?", "mwezi?", "mwaka?", "wiki?", "kila mwaka?", "ngapi hizo?", "ni nani?", "wapi hapo?", "kwa kila mmoja?", "kwa wote?", "mara ngapi?",
             "TIN?", "namba?", "fomu?", "kodi?", "ushuru?", "faini?", "adhabu?", "kiwango?", "kizingiti?", "mchango?", "asilimia?", "malipo?", "cheti?", "leseni?", "usajili?"]
BARE_NUM_PRIOR = [  # (topic, prior user question, ask, forms key)
    ("sdl", "SDL ni asilimia ngapi?", "threshold_count", "hc"), ("sdl", "Nani analipa SDL?", "threshold_count", "hc"), ("paye", "PAYE ni asilimia ngapi?", "rate_amount", "num"), ("paye", "PAYE inalipwa lini?", "rate_amount", "num"),
    ("nssf", "NSSF ni asilimia ngapi?", "rate_amount", "num"), ("wcf", "WCF ni asilimia ngapi?", "rate_amount", "num"), ("nssf", "Adhabu ya NSSF ni ipi?", "rate_amount", "num"), ("wcf", "WCF inalipwa na nani?", "rate_amount", "num"),
]
FOLLOW_NUM = ["na kama ni {N}?", "vipi ukiwa {N}?", "je, kama ni {N}?", "ikiwa ni {N} je?", "na {N} je?", "ukiwa {N} inakuwaje?", "sasa ni {N}, vipi?", "na ikiwa nina {N}?", "vipi kama ni {N} tu?", "halafu {N}?"]
FOLLOW_NUM_T = ["{S} je, ukiwa {N}?", "vipi {S} kama ni {N}?", "{S} ya {N} inakuwaje?", "na {S} ikiwa ni {N}?", "kwa {N}, {S} ni ngapi?"]
CORRECT_T = ["hapana, {S} ni ya {N}", "nimekosea, kwa {S} ni {N}", "samahani, {S} nilikuwa nahesabu {N}", "hebu rekebisha {S}, ni {N}"]
CONTINUE_T = ["endelea kuhusu {S}", "eleza zaidi kuhusu {S}", "niambie zaidi kuhusu {S}", "maelezo zaidi ya {S}", "zaidi ya {S} je?", "bado kuhusu {S}, endelea"]
CONTINUE_PRE = ["", "tafadhali ", "basi ", "sasa ", "hebu "]
CORRECTIONS = ["hapana, nina {N}", "sorry nimekosea, ni {N}", "samahani, ni {N} si kama nilivyosema", "nimekosea, ni {N}", "aah hapana ni {N}", "hapana hapana, ni {N}", "pole, nilimaanisha {N}", "ngoja, ni {N}",
               "kumbe ni {N}", "nimekosea namba, ni {N}", "hebu rekebisha, ni {N}", "nilikosea kuandika, ni {N}"]
SWITCH = ["na ya {B} je?", "vipi kuhusu {B}?", "na {B} ni ipi?", "ile ya {B}?", "sasa {B} je?", "twende kwenye {B}", "nipe ya {B} pia", "na {B} vipi?", "halafu {B}?", "kisha {B} je?", "na {B} pia?", "{B} inakuwaje?"]
CONTINUE = ["endelea", "zaidi", "eleza zaidi", "niambie zaidi", "endelea tafadhali", "bado, eleza zaidi", "nieleze kwa undani", "na zaidi?", "ongeza maelezo", "endelea basi", "nielewe zaidi", "tafadhali endelea", "nipe maelezo zaidi", "zidi kuelezea"]
PEND_WRAP = {"hc": ["{N}", "tuko {N}", "ni {N}", "wafanyakazi {N}", "tunafanya kazi {N}", "{N} tu", "nina watu {N}", "kama {N}"],
             "num": ["{N}", "mshahara ni {N}", "analipwa {N}", "ni {N} kwa mwezi", "{N} kila mwezi", "anapata {N}", "mshahara wake {N}", "{N} tu"],
             "pay": ["{N}", "mishahara yote ni {N}", "jumla ni {N}", "ni {N} kwa mwezi", "{N} kwa pamoja", "tunalipa {N}", "payroll ni {N}", "{N} tu"]}
PEND_Q = {"sdl": ["Je, SDL inanihusu biashara yangu?", "Naomba kujua kama nalipa SDL", "SDL ni lazima kwangu?", "Nahitaji kulipa SDL?", "Biashara yangu inalipa SDL?", "SDL inanigusa mimi?"],
          "paye": ["PAYE yangu ni ngapi?", "Nilipe PAYE kiasi gani kwa mfanyakazi?", "Naomba kujua PAYE ya mfanyakazi wangu", "PAYE ya mshahara ni kiasi gani?", "Nikate PAYE ngapi?"],
          "wcf": ["WCF ni kiasi gani?", "Nalipa WCF shilingi ngapi?", "WCF yangu ya mwezi ni ngapi?", "Nahesabuje WCF?"]}
MENU_OPENERS = {"nssf": ["na NSSF je?", "NSSF?", "vipi kuhusu NSSF?", "nssf vipi?", "je, NSSF?"], "paye": ["vipi kuhusu PAYE?", "PAYE?", "na PAYE je?", "paye vipi?", "je, PAYE?"],
                "sdl": ["na SDL je?", "SDL?", "vipi kuhusu SDL?", "sdl vipi?", "je, SDL?"], "wcf": ["na WCF je?", "WCF?", "vipi kuhusu WCF?", "wcf vipi?", "je, WCF?"]}
SWITCH_PRIOR = {"sdl": [("SDL ni asilimia ngapi?", "rate_amount"), ("SDL inalipwa lini?", "deadline_when"), ("Nani analipa SDL?", "who_pays")],
                "paye": [("PAYE ni asilimia ngapi?", "rate_amount"), ("PAYE inalipwa lini?", "deadline_when"), ("Adhabu ya PAYE ni ipi?", "penalty")],
                "nssf": [("NSSF ni asilimia ngapi?", "rate_amount"), ("NSSF inalipwa lini?", "deadline_when"), ("Adhabu ya NSSF ni ipi?", "penalty")],
                "wcf": [("WCF ni asilimia ngapi?", "rate_amount"), ("WCF inalipwa lini?", "deadline_when"), ("Nani analipa WCF?", "who_pays")],
                "vat": [("VAT ni asilimia ngapi?", "rate_amount"), ("VAT inalipwa lini?", "deadline_when"), ("Adhabu ya VAT ni ipi?", "penalty")]}
FRAG_WRAP = ["{N}?", "ni {N}", "{N} tu", "{N} hivi", "ni {N} je?"]
MENU_ASKS = {"nssf": ["rate_amount", "deadline_when", "penalty"], "paye": ["rate_amount", "deadline_when", "penalty"], "sdl": ["rate_amount", "threshold_count", "who_pays"], "wcf": ["deadline_when", "deadline_when", "how_process"]}
DIGIT_WRAP = ["{D}", "namba {D}", "nambari {D}", "ya {D}", "chagua {D}", "naomba {D}", "ile ya {D}", "{D} tafadhali"]
RT_BOTH = ["Nina wafanyakazi {HC}, mishahara yote ni {PAY}, SDL ni kiasi gani?", "Tuko {HC} kazini na mishahara ya wote ni {PAY} kwa mwezi, SDL ni shilingi ngapi?", "SDL yangu ni kiasi gani, wafanyakazi {HC} na mishahara {PAY} kwa jumla?"]
RT_COMPUTE = [("sdl", "Nina wafanyakazi {N}, nilipe SDL kiasi gani kwa mwezi?", "employee_count", "hc"), ("sdl", "Wafanyakazi {N}, SDL ya mwezi ni kiasi gani?", "employee_count", "hc"),
              ("paye", "Mshahara wa mfanyakazi ni {N}, PAYE ni kiasi gani?", "salary_one_employee", "num"), ("paye", "PAYE ya {N} kwa mwezi ni shilingi ngapi?", "salary_one_employee", "num"),
              ("nssf", "Mfanyakazi analipwa {N}, NSSF ya mwajiri ni ngapi?", "salary_one_employee", "num"), ("nssf", "NSSF ya mwajiri kwa mshahara wa {N} ni kiasi gani?", "salary_one_employee", "num"),
              ("wcf", "Mshahara wa jumla wa kampuni ni {N}, WCF ni ngapi?", "payroll_total", "num"), ("wcf", "WCF kwa mishahara ya jumla {N} ni kiasi gani?", "payroll_total", "num")]
RT_MISSING = [("sdl", "Je, nalipa SDL?"), ("sdl", "SDL inanihusu mimi?"), ("paye", "PAYE yangu ni ngapi?"), ("paye", "Nilipe PAYE kiasi gani kwa mfanyakazi?"), ("sdl", "Nahitaji kujua nalipa SDL kiasi gani"),
              ("paye", "Naomba kujua PAYE ya mfanyakazi wangu"), ("wcf", "WCF yangu ni kiasi gani?"), ("sdl", "Biashara yangu inahusika na SDL?"), ("paye", "Mfanyakazi akate PAYE ngapi?"), ("wcf", "Nalipa WCF shilingi ngapi?")]
RT_PRE = ["", "habari, ", "samahani, ", "boss, ", "oya, ", "naomba kujua: ", "swali: ", "kwa mfano, ", "mambo, ", "nisaidie, "]
RT_COMPLETE = [("paye", "Tarehe ya mwisho ya kulipa PAYE ni ipi?", "deadline_when"), ("sdl", "SDL inalipwa kwa kupitia wapi?", "how_process"), ("nssf", "Adhabu ya NSSF ni ipi?", "penalty"), ("wcf", "WCF ni asilimia ngapi?", "rate_amount"),
               ("sdl", "Nani analipa SDL?", "who_pays"), ("paye", "PAYE ina mabano mangapi?", "other"), ("nssf", "NSSF inalipwa lini?", "deadline_when"), ("wcf", "Nani analipa WCF?", "who_pays"),
               ("vat", "Kiwango cha VAT ni asilimia ngapi?", "rate_amount"), ("paye", "Adhabu ya kuchelewa PAYE ni ipi?", "penalty")]
MENU_SHORT = ["na {X} je?", "vipi kuhusu {X}?", "{X}?", "je, {X}?", "na vipi {X}?", "{X} pia?", "kuhusu {X}", "{X} tafadhali", "swali la {X}", "naomba {X}"]
RT02_TASKS = [  # (topic, ask, task, template, slot kind): applicability vs compute vs rate-statement are DISTINCT tasks for the same levy
    ("sdl", "threshold_count", "applicability", "Niko na wafanyakazi {HC}, SDL inanihusu?", "hc"), ("sdl", "rate_amount", "compute", "Wafanyakazi {HC}, mishahara ya jumla {PAY}, SDL ni kiasi gani?", "both"),
    ("sdl", "rate_amount", "rate", "SDL ni asilimia ngapi?", None), ("sdl", "rate_amount", "rate", "Kiwango cha SDL ni kipi?", None),
    ("paye", "rate_amount", "compute", "Mshahara ni {PAY}, PAYE ni kiasi gani?", "sal"), ("paye", "rate_amount", "rate", "PAYE ni asilimia ngapi?", None), ("paye", "rate_amount", "rate", "Viwango vya PAYE ni vipi?", None),
    ("nssf", "rate_amount", "compute", "NSSF ya mshahara wa {PAY} ni ngapi?", "sal"), ("nssf", "rate_amount", "rate", "NSSF ni asilimia ngapi?", None), ("nssf", "other", "applicability", "Je, NSSF ni lazima kwa mfanyakazi wangu?", None),
    ("wcf", "rate_amount", "compute", "Mishahara ya jumla {PAY}, WCF ni ngapi?", "pay"), ("wcf", "rate_amount", "rate", "WCF ni asilimia ngapi?", None), ("wcf", "other", "applicability", "Je, WCF inanihusu nikiwa na mfanyakazi mmoja?", None),
    ("vat", "threshold_count", "applicability", "Mauzo yangu ni {PAY} kwa mwaka, VAT inanihusu?", "amt"), ("vat", "rate_amount", "rate", "VAT ni asilimia ngapi?", None), ("vat", "rate_amount", "rate", "Kiwango cha kawaida cha VAT ni kipi?", None),
]
RT02_SLOT = {"hc": "employee_count", "sal": "salary_one_employee", "pay": "payroll_total", "amt": "amount"}
JOINS = [" na pia ", ", ", " halafu ", " tena ", " pamoja na ", "; pia "]

NEED_COUNTS = {}


def _forms(B):
    num = list(B.L.NUMBER_FORMS) + NUM_EXTRA
    hc = list(B.L.HEADCOUNT_FORMS)
    for f in HC_EXTRA:
        if f not in hc:
            hc.append(f)
    return num, hc


def _reg(B, i):
    return B.reg_of(i)


def generate(B):
    num, hc = _forms(B)
    rng = B.RNG
    add = B.add_understand
    fr = B.frame
    PH_ = B.F.ANSWER_PLACEHOLDER
    C = B.C

    # ---- U05: number forms x 6 templates per topic (every combination is a different sentence)
    n = 0
    for topic, (ask, task, slot, tpls) in U05_TPL.items():
        for ti, tpl in enumerate(tpls):
            for fi, (txt, val) in enumerate(num):
                if (fi + ti) % 3:                                           # a third of the full product: distinct sentences, not a flood of one shape
                    continue
                add("U05", ["U06"], "C02", [], tpl.format(N=txt), fr(topic, ask, task=task, slots={slot: val}, numbers_raw=[txt]), surface="clean", register=_reg(B, n), number_form=txt, template=f"num2:{topic}:{ti}", length="sentence")
                n += 1

    # ---- U06: a figure is bound to what it describes
    n = 0
    for bind, (topic, ask, task, slot, tpls, conf) in U06_BIND.items():
        forms = hc if slot == "employee_count" else num
        for ti, tpl in enumerate(tpls):
            for fi, (txt, val) in enumerate(forms):
                if (fi + ti) % 3 != 1:
                    continue
                add("U06", ["U05"], "C02", [], tpl.format(N=txt), fr(topic, ask, task=task, slots={slot: val}, numbers_raw=[txt], conf=conf), surface="clean", register=_reg(B, n), number_form=txt, template=f"bind:{bind}:{ti}", length="sentence")
                n += 1

    # ---- U07: dates are captured, never invented
    n = 0
    for di, d in enumerate(DATES):
        for ti, (topic, ask, tpl) in enumerate(U07_TPL):
            add("U07", [], "C02", [], tpl.format(D=d), fr(topic, ask, dates_raw=[d]), surface="clean", register=_reg(B, n), template=f"date2:{topic}:{ti}", length="sentence")
            n += 1

    # ---- U09: a fragment with no context is low-confidence; a bare number after an answered numeric question is a topic-bound fragment
    for i, frag in enumerate(FRAGMENTS):
        add("U09", [], "C03", [], frag, fr("other", "other", conf="low", numbers_raw=[frag] if any(c.isdigit() for c in frag) else []), surface="fragment", register="business_market", template="frag2:" + str(i), turn_pos="first", length="1-3 words")
    for wi, wrap in enumerate(FRAG_WRAP):
        for fi, (txt, val) in enumerate(num + hc):
            if (fi + wi) % 2:
                continue
            add("U09", [], "C03", [], wrap.format(N=txt), fr("other", "other", conf="low", numbers_raw=[txt]), surface="fragment", register="business_market", template=f"frag3:{wi}", turn_pos="first", length="1-3 words")
    n = 0
    for topic, prior, ask, key in BARE_NUM_PRIOR:
        forms = hc if key == "hc" else num
        for fi, (txt, val) in enumerate(forms):
            if fi % 5 != n % 5:
                continue
            add("U09", ["CV04"], "C03", [("user", prior), (("assistant"), PH_)], txt, fr(topic, ask, fu=True, conf="low", numbers_raw=[txt]), surface="bare_number_after_answer", register="business_market", template=f"bare2:{topic}:{n}", turn_pos="after_answer", length="1-3 words")
        n += 1

    # ---- U10: two distinct questions in one message (pairs of AUTHORED questions from different facts)
    auth = B.SR.authored()
    stm = B.SR.approved_statements()
    byk = {}
    for key, st in stm.items():
        sid = "ap:" + key
        if sid not in B.SOURCES or key not in auth:
            continue
        qs = [q for q in auth[key] if not B.SR.usable(key, q, st)]
        if qs:
            byk[key] = (B.SOURCES[sid], qs)
    ks = sorted(byk)
    pairs = []
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if byk[a][0]["topic"] != byk[b][0]["topic"] or (i % 4 == 0):
                pairs.append((a, b))
    rng.shuffle(pairs)
    n = 0
    for a, b in pairs[:230]:
        sa, qsa = byk[a]
        sb, qsb = byk[b]
        qa = qsa[(n * 3) % len(qsa)]
        qb = qsb[(n * 5 + 1) % len(qsb)]
        join = JOINS[n % len(JOINS)]
        q = qa["q"].rstrip("?") + join + B.lcfirst(qb["q"])
        multi = [sa["topic"], sb["topic"]] if sa["topic"] != sb["topic"] else ()
        add("U10", ["CV05"], "C05", [], q, fr(sa["topic"], B.SR.ASK_CODE.get(qa.get("ask", "O"), "other"), multi_part=True, parts=[qa["q"], qb["q"]], multi=multi), surface="multi_part", register=_reg(B, n), template=f"mp2:{n % 11}", length="long")
        n += 1

    # ---- CV01 follow-ups inherit topic and slots; CV03 corrections replace the slot only; CV02 answers fill a pending slot
    ctx = [("sdl", "Nina wafanyakazi 4, SDL inanihusu?", "threshold_count", "applicability", "employee_count", 4, hc),
           ("paye", "PAYE ya mshahara wa 900000 ni ngapi?", "rate_amount", "compute", "salary_one_employee", 900000, num),
           ("nssf", "NSSF ya mfanyakazi anayelipwa 600000 ni ngapi?", "rate_amount", "compute", "salary_one_employee", 600000, num),
           ("wcf", "WCF ya mishahara ya jumla ya 5000000 ni ngapi?", "rate_amount", "compute", "payroll_total", 5000000, num)]
    n = 0
    for topic, prior, ask, task, slot, v0, forms in ctx:
        h = [("user", prior), ("assistant", PH_)]
        for pi, pat in enumerate(FOLLOW_NUM):
            for fi, (txt, val) in enumerate(forms):
                if val == v0 or (fi + pi) % 4:
                    continue
                add("CV01", ["CV02"], "C04", h, pat.format(N=txt), fr(topic, ask, task=task, fu=True, slots={slot: val}, numbers_raw=[txt]), surface="followup", register=_reg(B, n), turn_pos="follow_up", template=f"fu2:{topic}:{pi}", length="1-3 words")
                n += 1
        for pi, pat in enumerate(FOLLOW_NUM_T):
            for fi, (txt, val) in enumerate(forms):
                if val == v0 or (fi + pi) % 4:
                    continue
                nm = B.L.SUBJECTS[topic][(fi + pi) % len(B.L.SUBJECTS[topic])]
                add("CV01", ["CV02"], "C04", h, pat.format(N=txt, S=nm), fr(topic, ask, task=task, fu=True, slots={slot: val}, numbers_raw=[txt]), surface="followup", register=_reg(B, n), turn_pos="follow_up", template=f"fu3:{topic}:{pi}", length="sentence")
                n += 1
        for pi, pat in enumerate(CORRECT_T):
            for fi, (txt, val) in enumerate(forms):
                if val == v0 or (fi + pi) % 5:
                    continue
                nm = B.L.SUBJECTS[topic][(fi + pi) % len(B.L.SUBJECTS[topic])]
                add("CV03", ["CV01"], "C04", h, pat.format(N=txt, S=nm), fr(topic, ask, task=task, fu=True, corr=True, slots={slot: val}, numbers_raw=[txt]), surface="correction", register=_reg(B, n), turn_pos="follow_up", template=f"corr3:{topic}:{pi}", length="sentence")
                n += 1
        for pi, pat in enumerate(CORRECTIONS):
            for fi, (txt, val) in enumerate(forms):
                if val == v0 or (fi + pi) % 5:
                    continue
                add("CV03", ["CV01"], "C04", h, pat.format(N=txt), fr(topic, ask, task=task, fu=True, corr=True, slots={slot: val}, numbers_raw=[txt]), surface="correction", register=_reg(B, n), turn_pos="follow_up", template=f"corr2:{topic}:{pi}", length="1-3 words")
                n += 1
    n = 0
    pend = [("sdl", C.applicability_clarification("sdl"), "threshold_count", "applicability", "employee_count", hc, "hc"), ("paye", C.PAYE_SALARY_ASK, "rate_amount", "compute", "salary_one_employee", num, "num")]
    for topic, ask_text, ask, task, slot, forms, wk in pend:
        for qi, q in enumerate(PEND_Q[topic]):
            h = [("user", q), ("assistant", ask_text)]
            for wi, wrap in enumerate(PEND_WRAP[wk]):
                for fi, (txt, val) in enumerate(forms):
                    if (fi + wi + qi) % 6:
                        continue
                    add("CV02", ["U09"], "C04", h, wrap.format(N=txt), fr(topic, ask, task=task, fu=True, slots={slot: val}, numbers_raw=[txt]), surface="pending_slot", register=_reg(B, n), turn_pos="after_clarification", template=f"pend2:{topic}:{wi}", length="1-3 words")
                    n += 1

    # ---- CV04 topic switches: the ask of the previous question carries over; unrelated stated facts are kept by the frame layer, not by this row
    core = ["sdl", "paye", "nssf", "wcf", "vat"]
    n = 0
    for a in core:
        for b in core:
            if a == b:
                continue
            for qi, (prior, pask) in enumerate(SWITCH_PRIOR[a]):
                h = [("user", prior), ("assistant", PH_)]
                for pi, pat in enumerate(SWITCH):
                    name = B.L.SUBJECTS[b][(pi + qi + core.index(a)) % len(B.L.SUBJECTS[b])]
                    add("CV04", ["CV01"], "C04", h, pat.format(B=name), fr(b, pask, fu=True), surface="topic_switch", register=_reg(B, n), turn_pos="follow_up", template=f"switch3:{pi}", length="1-3 words")
                    n += 1
        n += 1

    # ---- CV07 continue (also bound to the topic by name, so the same words are not repeated over every history)
    n = 0
    for a in ["sdl", "paye", "nssf", "wcf", "vat", "efd", "minimum_wage", "tax_administration"]:
        h = [("user", f"{B.L.SUBJECTS[a][0]} ni asilimia ngapi?"), ("assistant", PH_)]
        for qi, q in enumerate(CONTINUE):
            pre = CONTINUE_PRE[(qi + n) % len(CONTINUE_PRE)]
            add("CV07", ["CV01"], "C04", h, pre + q, fr(a, "other", fu=True), surface="followup", register=_reg(B, n), turn_pos="follow_up", template=f"cont3:{qi}", length="1-3 words")
            n += 1
        for qi, q in enumerate(CONTINUE_T):
            nm = B.L.SUBJECTS[a][qi % len(B.L.SUBJECTS[a])]
            add("CV07", ["CV01"], "C04", h, q.format(S=nm), fr(a, "other", fu=True), surface="followup", register=_reg(B, n), turn_pos="follow_up", template=f"cont4:{qi}", length="sentence")
            n += 1

    # ---- CV10 menu digits: the digit selects the CHOICE (the ask of the choice, from clarification.TOPIC_MENUS), whatever the wording around it
    n = 0
    for tp, openers in MENU_OPENERS.items():
        for opener in openers:
            menu = B.POL.menu_decision(opener, has_context=False)
            if not menu or "reply" not in menu:
                continue
            h = [("user", opener), ("assistant", menu["reply"])]
            for d in (1, 2, 3):
                for wi, wrap in enumerate(DIGIT_WRAP):
                    if (wi + d + n) % 3:
                        continue
                    add("CV10", ["RT05"], "C13", h, wrap.format(D=d), fr(tp, MENU_ASKS[tp][d - 1], fu=True, numbers_raw=[str(d)]), surface="menu_reply", register=_reg(B, n), turn_pos="after_menu", template=f"menu2:{tp}:{d}:{wi}", length="1-3 words")
                    n += 1

    # ---- RT01 / RT02 / RT03 / RT04 / RT05
    n = 0
    for (h_, hv), (p_, pv) in zip(hc, num):
        for ti, tpl in enumerate(RT_BOTH):
            add("RT01", ["U05", "U06"], "C06", [], tpl.format(HC=h_, PAY=p_), fr("sdl", "rate_amount", task="compute", slots={"employee_count": hv, "payroll_total": pv}, numbers_raw=[h_, p_]), surface="clean", register=_reg(B, n), template=f"both2:{ti}", length="sentence")
            n += 1
    n = 0
    for topic, tpl, slot, key in RT_COMPUTE:
        forms = hc if key == "hc" else num
        for fi, (txt, val) in enumerate(forms):
            if (fi + n) % 3:
                continue
            add("RT02" if fi % 2 else "RT01", ["U05", "RT01", "RT02"], "C06", [], tpl.format(N=txt), fr(topic, "rate_amount", task="compute", slots={slot: val}, numbers_raw=[txt]), surface="clean", register=_reg(B, n), number_form=txt, template=f"rtc2:{topic}:{n}", length="sentence")
        n += 1
    n = 0
    for ti, (topic, ask, task, tpl, kind) in enumerate(RT02_TASKS):
        for pi, pre in enumerate(RT_PRE):
            text0 = (pre + B.lcfirst(tpl)) if pre else tpl
            if kind is None:
                add("RT02", ["RT01"], "C06", [], text0.replace("{HC}", "").replace("{PAY}", ""), fr(topic, ask, task=task), surface="clean", register=_reg(B, n), template=f"rt2:{topic}:{task}:{ti}", length="sentence")
                n += 1
                continue
            for fi in range(0, len(num), 5):
                (ptxt, pval), (htxt, hval) = num[(fi + pi) % len(num)], hc[(fi + pi) % len(hc)]
                text = text0.format(HC=htxt, PAY=ptxt)
                if kind == "hc":
                    slots, raw = {"employee_count": hval}, [htxt]
                elif kind == "both":
                    slots, raw = {"employee_count": hval, "payroll_total": pval}, [htxt, ptxt]
                else:
                    slots, raw = {RT02_SLOT[kind]: pval}, [ptxt]
                add("RT02", ["RT01"], "C06", [], text, fr(topic, ask, task=task, slots=slots, numbers_raw=raw), surface="clean", register=_reg(B, n), template=f"rt2:{topic}:{task}:{ti}", length="sentence")
                n += 1
    n = 0
    for topic, q in RT_MISSING:
        for pre in RT_PRE:
            text = (pre + B.lcfirst(q)) if pre else q
            applic = topic == "sdl" and "kiasi" not in q
            add("RT03", ["RT01"], "C06", [], text, fr(topic, "threshold_count" if applic else "rate_amount", task="applicability" if applic else "compute"), surface="clean", register=_reg(B, n), template=f"ask1b:{topic}:{n}", length="sentence")
            n += 1
    for topic, q, ask in RT_COMPLETE:
        for pre in RT_PRE:
            add("RT04", ["RT02"], "C06", [], (pre + B.lcfirst(q)) if pre else q, fr(topic, ask), surface="clean", register=_reg(B, n), template=f"complete2:{topic}:{ask}", length="sentence")
            n += 1
    for tp in ["nssf", "paye", "sdl", "wcf"]:
        for pi, pat in enumerate(MENU_SHORT):
          for ni in (0, 1):
            add("RT05", ["CV09"], "C03", [], pat.format(X=B.L.SUBJECTS[tp][ni]), fr(tp, "other", conf="medium"), surface="short", register=_reg(B, n), turn_pos="first", template=f"menu3:{pi}", length="1-3 words")
            n += 1


def review_text():
    out = ["# Step 1 phrase banks (floors plan, 2026-12-06): for the advisor (rule correctness) and the founder (naturalness sample)\n",
           "Every row's gold frame is the recipe that produced the phrase; a reviewer can only find a PHRASE wrong. Placeholders: {N} number form, {D} date phrase, {B} topic name, {HC}/{PAY} headcount/payroll form.\n"]
    def sec(title, rule, items):
        out.append(f"\n## {title}  ({rule})\n")
        for it in items:
            out.append(f"- {it}")
    sec("Extra number forms (value in brackets)", "U05/U06/RT", [f"{t}  [{v:,}]" for t, v in NUM_EXTRA])
    sec("Extra headcount forms", "U05/U06/RT", [f"{t}  [{v}]" for t, v in HC_EXTRA])
    for topic, (ask, task, slot, tpls) in U05_TPL.items():
        sec(f"U05 templates: {topic} ({ask}/{task}, slot {slot})", "U05", tpls)
    for b, (topic, ask, task, slot, tpls, conf) in U06_BIND.items():
        sec(f"U06 binding '{b}' -> {slot} ({topic})", "U06", tpls)
    sec("U07 date phrases (copied into dates_raw)", "U07", DATES)
    sec("U07 templates (topic / ask)", "U07", [f"[{t}/{a}] {x}" for t, a, x in U07_TPL])
    sec("U09 context-free fragments (confidence low, not_understood)", "U09", FRAGMENTS)
    sec("U09 bare number after an answered question: prior question", "U09", [f"[{t}] {p}" for t, p, a, k in BARE_NUM_PRIOR])
    sec("U10 joins between two real authored questions", "U10", [repr(j) for j in JOINS])
    sec("CV01 follow-up patterns", "CV01", FOLLOW_NUM)
    sec("CV02 pending-slot answer wrappers", "CV02", [f"{k}: {w}" for k, ws in PEND_WRAP.items() for w in ws])
    sec("CV02 first questions that lead to the pending ask", "CV02", [f"[{t}] {q}" for t, qs in PEND_Q.items() for q in qs])
    sec("CV03 corrections", "CV03", CORRECTIONS)
    sec("CV04 topic-switch patterns", "CV04", SWITCH)
    sec("CV07 continue", "CV07", CONTINUE + CONTINUE_T + [repr(p) for p in CONTINUE_PRE])
    sec("CV01 topic-bound follow-ups / CV03 topic-bound corrections", "CV01/CV03", FOLLOW_NUM_T + CORRECT_T)
    sec("CV04 prior questions before a switch (the ask carries over)", "CV04", [f"[{t}/{a}] {q}" for t, ps in SWITCH_PRIOR.items() for q, a in ps])
    sec("U09 fragment wrappers around a number form", "U09", FRAG_WRAP)
    sec("CV10 menu openers and digit wrappers", "CV10", [f"[{t}] {o}" for t, os_ in MENU_OPENERS.items() for o in os_] + DIGIT_WRAP)
    sec("RT01 both-figure SDL asks", "RT01", RT_BOTH)
    sec("RT01/RT02 compute asks", "RT01/RT02", [f"[{t}] {x}" for t, x, s, k in RT_COMPUTE])
    sec("RT02 applicability vs compute vs rate-statement (topic / ask / task)", "RT02", [f"[{t}/{a}/{k}] {x}" for t, a, k, x, _ in RT02_TASKS])
    sec("RT03 questions with a missing required figure (the system asks ONE question)", "RT03", [f"[{t}] {q}" for t, q in RT_MISSING])
    sec("RT04 complete questions (the system answers)", "RT04", [f"[{t}/{a}] {q}" for t, q, a in RT_COMPLETE])
    sec("RT03/RT04 prefixes", "RT03/RT04", [repr(p) for p in RT_PRE])
    sec("RT05 short topic openers", "RT05", MENU_SHORT)
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if "--review" in sys.argv:
        repo = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
        d = os.path.join(repo, "docs", "qwen17_phrase_banks")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "REVIEW_step1.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(review_text())
        print("wrote", os.path.join(d, "REVIEW_step1.md"))
