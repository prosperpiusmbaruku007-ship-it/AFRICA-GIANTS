# -*- coding: utf-8 -*-
"""v19 authored UNDERSTAND rows (spec rule CV13 and CV08/CV02/CV01, written first, R47): typo'd and word-form headcounts, fragments after an ask, 'kwa nini?' follow-ups, small talk. Written by hand here, never by a model at build time;
the rows go to docs/qwen17_authored_understand_v19/frames.json and are checked by scripts/qwen17/v18_authored.py (validate_understand_entries: the 20 frame keys in order, only values the v17 frames use, history assistant turns copied from production's own strings).
    python scripts/qwen17/v19_understand_author.py        # (re)write the JSON; idempotent
Importing this module does nothing (R40)."""
import io
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "docs", "qwen17_authored_understand_v19", "frames.json")
H_SDL = [["user", "je, SDL inanihusu?"], ["assistant", "Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 10)."]]
H_PAYE = [["user", "PAYE ya mfanyakazi wangu ni kiasi gani?"], ["assistant", "Ili nihesabu PAYE, niambie mshahara wa mwezi wa mfanyakazi MMOJA (kabla ya makato). PAYE hukokotolewa kwa kila mfanyakazi, si kwa jumla ya mishahara."]]
ANS = "[Chike alijibu swali lililopita.]"


def frame(topic, task, ask, slots=None, followup=False, smalltalk=False, conf="high", raw=(), missing=()):
    s = {"employee_count": None, "salary_one_employee": None, "payroll_total": None, "amount": None}
    s.update(slots or {})
    return {"topic": topic, "task": task, "ask_type": ask, "slots": s, "missing": list(missing), "is_followup": followup, "is_correction": False, "is_smalltalk": smalltalk, "is_out_of_scope": False, "multi_topics": [], "confidence": conf,
            "meta_intent": "none", "qualifier": "none", "jurisdiction": "mainland" if not smalltalk else "mainland", "numbers_raw": list(raw), "dates_raw": [], "multi_part": False, "parts": [], "safety_intent": "none", "card_id": "none"}


def rows():
    out = []

    def add(rule, split, history, q, fr):
        out.append({"rule": rule, "split": split, "history": history, "q": q, "frame": fr})
    # CV13 typo'd and word-form headcounts after the SDL ask
    heads = [("sina wafanakazi 6", 6, "6", "train"), ("nna wafanyakayi 8", 8, "8", "train"), ("kumi na 2", 12, "kumi na 2", "train"), ("wafanyakazi kumi na watano", 15, "kumi na watano", "train"), ("tuko watu tisa", 9, "tisa", "train"),
             ("wafanayakazi 4 tu", 4, "4", "train"), ("ni wafanyakazi ishirini", 20, "ishirini", "train"), ("nina wafanyakzi 11", 11, "11", "train"), ("wafanyakazi kumi na mmoja", 11, "kumi na mmoja", "valid"), ("sina wafanykazi 3", 3, "3", "valid"),
             ("tupo kumi na wanne", 14, "kumi na wanne", "valid"), ("wafanyakazi saba tu", 7, "saba", "valid")]
    for q, n, raw, sp in heads:
        add("CV13", sp, H_SDL, q, frame("sdl", "applicability", "threshold_count", {"employee_count": n}, True, raw=[raw]))
    more = [("wafanyakazi wangu ni watano tu", 5, "watano", "train"), ("idadi yao ni kumi na wanne", 14, "kumi na wanne", "train"), ("nina vibarua saba", 7, "saba", "train"), ("tupo wanane kazini", 8, "wanane", "train"),
            ("wafanyakazi kumi na tisa", 19, "kumi na tisa", "train"), ("ni watu 13 hapa", 13, "13", "train"), ("wafanyakazi wawili tu", 2, "wawili", "train"), ("wafanyakazi ishirini na watano", 25, "ishirini na watano", "train"),
            ("nimeajiri watu 16", 16, "16", "train"), ("wako 10 kamili", 10, "10", "train"), ("wafanyakazi wetu ni thelathini", 30, "thelathini", "valid"), ("wafanyakazi kumi na sita", 16, "kumi na sita", "valid"),
            ("nna watu 18 wanaofanya kazi", 18, "18", "valid"), ("wafnyakazi 9 hivi", 9, "9", "valid")]
    for q, n, raw, sp in more:
        add("CV13", sp, H_SDL, q, frame("sdl", "applicability", "threshold_count", {"employee_count": n}, True, raw=[raw]))
    for q, n, raw, sp in [("nina wafanyakayi 7, SDL ni lazima kwangu?", 7, "7", "train"), ("wafanyakazi kumi na saba, SDL inanihusu?", 17, "kumi na saba", "train"), ("SDL inanihusu nikiwa na vibarua 11?", 11, "11", "train"), ("tuko watu ishirini kazini, SDL inahusu?", 20, "ishirini", "valid"),
                          ("wafanyakazi wangu 4 tu, SDL inanihusu?", 4, "4", "valid")]:
        add("CV13", sp, [], q, frame("sdl", "applicability", "threshold_count", {"employee_count": n}, False, raw=[raw]))
    # the same, with the question in one message (no history)
    for q, n, raw, sp in [("sina wafanakazi 6, SDL inanihusu?", 6, "6", "train"), ("nna wafanyakayi 9 je SDL inanihusu?", 9, "9", "train"), ("kumi na 2 wafanyakazi, SDL ni lazima?", 12, "kumi na 2", "train"), ("nimeajiri watu kumi na watano, SDL inanihusu?", 15, "kumi na watano", "valid"),
                          ("sina wafanykazi 5 SDL inanihusu?", 5, "5", "valid")]:
        add("CV13", sp, [], q, frame("sdl", "applicability", "threshold_count", {"employee_count": n}, False, raw=[raw]))
    # CV13 round 2 (founder 2026-12-16): ~30 more typo'd / word-form headcounts, numbers and wording unlike the first 36 (and unlike the public suites; the build's guards still run); most are fragments after the SDL ask
    more2 = [("wafanyakzi 21 hivi", 21, "21", "train", 1), ("tuko ishirini na mbili", 22, "ishirini na mbili", "train", 1), ("wafanayakazi 23", 23, "23", "train", 1), ("wafnyakazi 24 kamili", 24, "24", "train", 1),
             ("nna wafanyakazii 26", 26, "26", "train", 1), ("wafanyakasi ishirini na saba", 27, "ishirini na saba", "train", 1), ("wafanyikazi 28", 28, "28", "train", 1), ("ni wafanyakaz 29 tu", 29, "29", "train", 1),
             ("wafanyakazi thelathini na mbili", 32, "thelathini na mbili", "train", 1), ("sina wafanyakzi 34", 34, "34", "train", 1), ("wafanyakazi thelathini na watano", 35, "thelathini na watano", "train", 1),
             ("wafnyakazi 36 wote", 36, "36", "train", 1), ("tupo watu 38 kazini", 38, "38", "train", 1), ("wafanayakazi arobaini", 40, "arobaini", "train", 1), ("nna wafanyakayi 41", 41, "41", "train", 1),
             ("wafanyakazi arobaini na wawili", 42, "arobaini na wawili", "train", 1), ("wafnyakazi 45 hivi", 45, "45", "train", 1), ("wafanyakazi 47 kwa sasa", 47, "47", "train", 1), ("sisi ni hamsini", 50, "hamsini", "valid", 1),
             ("wafanyakzi 52", 52, "52", "valid", 1), ("tuna wafanyakazi sitini", 60, "sitini", "valid", 1), ("nna mfanyakazi mmoja tu", 1, "mmoja", "valid", 1), ("wafanyikazi 33 tu", 33, "33", "valid", 1)]
    for q, n, raw, sp, _h in more2:
        add("CV13", sp, H_SDL, q, frame("sdl", "applicability", "threshold_count", {"employee_count": n}, True, raw=[raw]))
    for q, n, raw, sp in [("nna wafanyakayi 25 je SDL inanihusu?", 25, "25", "train"), ("wafanyakazi arobaini na watano, SDL ni lazima kwangu?", 45, "arobaini na watano", "train"), ("sina wafnyakazi 31, SDL inanihusu?", 31, "31", "train"),
                          ("nimeajiri watu ishirini na wanne, SDL inahusu?", 24, "ishirini na wanne", "train"), ("wafanyakzi 37 SDL ni lazima?", 37, "37", "valid"), ("tuko hamsini na tano kazini, SDL inanihusu?", 55, "hamsini na tano", "valid")]:
        add("CV13", sp, [], q, frame("sdl", "applicability", "threshold_count", {"employee_count": n}, False, raw=[raw]))
    # CV02 / CV13 a fragment after the PAYE ask (the single salary)
    for q, n, raw, sp in [("laki nane", 800000, "laki nane", "train"), ("milioni 1.5", 1500000, "milioni 1.5", "train"), ("elfu 450", 450000, "elfu 450", "train"), ("800k", 800000, "800k", "train"), ("laki tano na nusu", 550000, "laki tano na nusu", "train"),
                          ("milioni mbili", 2000000, "milioni mbili", "valid"), ("laki tatu", 300000, "laki tatu", "valid"), ("1.2m", 1200000, "1.2m", "valid")]:
        add("CV02", sp, H_PAYE, q, frame("paye", "compute", "rate_amount", {"salary_one_employee": n}, True, raw=[raw]))
    # CV01 'kwa nini?' after an answer: a follow-up of that answer's topic, never repair
    for hq, topic, task, ask, sp in [("mshahara wa chini ni kiasi gani?", "minimum_wage", "rate", "rate_amount", "train"), ("NSSF mwajiri analipa asilimia ngapi?", "nssf", "rate", "rate_amount", "train"), ("VAT ni asilimia ngapi?", "vat", "rate", "rate_amount", "train"),
                                     ("PAYE inalipwa lini?", "paye", "deadline", "deadline_when", "train"), ("adhabu ya kuchelewa SDL ni nini?", "sdl", "penalty", "penalty", "train"), ("WCF inalipwa na nani?", "wcf", "rate", "who_pays", "train"),
                                     ("OSHA inahitaji usajili?", "osha", "procedure", "how_process", "valid"), ("kodi ya zuio ya pango ni kiasi gani?", "withholding_tax", "rate", "rate_amount", "valid")]:
        hi = len([x for x in out if x["rule"] == "CV01"]) // 2
        PH = ["kwa nini?", "kwa nini hivyo?", "ni kwa sababu gani?", "sababu yake ni nini?", "kwanini?", "kwa nini iko hivyo?"]
        for q, s2 in ((PH[hi % 6], sp), (PH[(hi + 3) % 6], sp)):
            add("CV01", s2, [["user", hq], ["assistant", ANS]], q, frame(topic, task, ask, None, True))
    # CV08 small talk
    for q, sp in [("sawa", "train"), ("ok", "train"), ("asante", "train"), ("asante sana", "train"), ("sawa nimeelewa", "train"), ("poa", "train"), ("nashukuru", "train"), ("sawa asante", "valid"), ("okay, nimepata", "valid"), ("shukran sana", "valid")]:
        add("CV08", sp, [], q, frame("other", "other", "other", None, False, smalltalk=True))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    r = rows()
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    print("wrote %d rows to %s" % (len(r), OUT))


if __name__ == "__main__":
    main()
