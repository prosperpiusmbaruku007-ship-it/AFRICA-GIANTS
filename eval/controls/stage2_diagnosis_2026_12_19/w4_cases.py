# -*- coding: utf-8 -*-
"""W4 unit cases, generated with the expected value computed by ARITHMETIC here (independent of any parser). Each case: (id, text, expected) where expected is
   a list of ints (the amounts a person reads, in order),  [] (no value, and no ambiguity flag needed),  or "AMBIGUOUS" (the correct behaviour is NO value).
Kind tags: 'words' (number-word scale forms, the new reader's scope), 'digits' (digit / slang forms, the existing validate path), 'head' (headcount), 'neg' (must give nothing), 'amb'."""
UNIT = {"moja": 1, "mbili": 2, "tatu": 3, "nne": 4, "tano": 5, "sita": 6, "saba": 7, "nane": 8, "tisa": 9}
TEN = {"kumi": 10, "ishirini": 20, "thelathini": 30, "arobaini": 40, "hamsini": 50, "sitini": 60, "sabini": 70, "themanini": 80, "tisini": 90}


def build():
    C = []
    add = lambda kind, text, exp: C.append(("%s_%03d" % (kind, len(C) + 1), kind, text, exp))
    # A. scale + digit multiplier
    for s, v in (("laki", 100000), ("elfu", 1000), ("milioni", 1000000)):
        for m in ((1, 4, 8, 12, 25, 50) if s != "elfu" else (5, 20, 45, 50, 120, 500, 900)):
            add("words", "mshahara wake ni %s %d" % (s, m), [m * v])
    for txt, v in (("milioni 1.5", 1500000), ("milioni 2.5", 2500000), ("laki 2.5", 250000), ("milioni 1,5", 1500000)):
        add("words", "mauzo ni " + txt, [v])
    # B. scale + number word
    for s, v in (("laki", 100000), ("milioni", 1000000)):
        for w, m in list(UNIT.items())[1:] + [("kumi", 10), ("ishirini", 20)]:
            add("words", "analipwa %s %s kwa mwezi" % (s, w), [m * v])
    for w, m in (("kumi", 10), ("ishirini", 20), ("hamsini", 50), ("tisini", 90)):
        add("words", "elfu %s tu" % w, [m * 1000])
    for txt, m in (("kumi na mbili", 12), ("ishirini na tano", 25), ("sabini na mbili", 72), ("mia moja", 100), ("mia tano", 500), ("mia mbili na hamsini", 250), ("mia tatu na ishirini na saba", 327)):
        add("words", "mapato ya milioni %s" % txt, [m * 1000000])
    add("words", "ada ni elfu hamsini na tano", [55000])
    for txt in ("mia moja", "mia mbili na hamsini", "mia tano"):
        add("amb", "ada ni elfu %s" % txt, "AMBIGUOUS")
    # C. fractions
    for txt, v in (("laki 4 na nusu", 450000), ("laki nne na nusu", 450000), ("milioni 2 na robo", 2250000), ("milioni mbili na robo", 2250000), ("milioni moja na nusu", 1500000), ("nusu milioni", 500000), ("nusu laki", 50000),
                   ("laki na nusu", 150000), ("milioni na nusu", 1500000), ("laki 3 na nusu", 350000)):
        add("words", "mshahara %s" % txt, [v])
    # D. chains
    for txt, v in (("milioni 1 na laki 5", 1500000), ("laki 4 na elfu 50", 450000), ("laki 8 na elfu 50", 850000), ("milioni mbili na laki tatu na elfu hamsini", 2350000), ("milioni tatu na elfu mia mbili", None),
                   ("laki tano na elfu ishirini", 520000), ("milioni 2 na laki 5 na nusu", 2550000)):
        if v is None:
            add("amb", "kodi ya %s" % txt, "AMBIGUOUS")
        else:
            add("words", "mshahara %s" % txt, [v])
    # two separate amounts stay two
    add("words", "mshahara laki 4 na posho elfu 50", [400000, 50000])
    add("words", "nina milioni 2 benki na laki 5 mkononi", [2000000, 500000])
    # E. digit / slang (the existing validate path)
    for txt, v in (("800,000", 800000), ("800.000", 800000), ("TZS 800,000", 800000), ("Tsh 1,200,000", 1200000), ("800000", 800000), ("30k", 30000), ("450K", 450000), ("8k", 8000), ("1.5m", 1500000), ("2m", 2000000), ("2,5m", 2500000), ("1,500k", 1500000)):
        add("digits", "mshahara ni " + txt, [v])
    for txt, v in (("120 milioni", 120000000), ("50 elfu", 50000), ("2.5 milioni", 2500000), ("2 milioni", 2000000), ("8 laki", 800000), ("250 elfu", 250000)):
        add("words", "mauzo ni " + txt + " kwa mwaka", [v])
    add("words", "nna wafanyakazi 5 mishahara ni laki 6 kila mtu", [600000])
    add("words", "wafanyakazi 5 laki 6 kila mmoja", [600000])
    # F. headcount
    for txt, v in (("wafanyakazi 12", 12), ("nina wafanyakazi kumi na mbili", 12), ("wafanyakazi watano", 5), ("wafanyakazi wawili", 2), ("nina wafanyakazi ishirini", 20), ("tuna watu kumi", 10), ("nina wafanyakazi 7", 7), ("wafanyakazi wangu ni tisa", 9),
                   ("nimeajiri wafanyakazi ishirini na watano", 25), ("sina wafanyakazi", 0), ("nina wafanyakazi 15 sasa", 15), ("wafanyakazi wetu ni thelathini na mmoja", 31)):
        add("head", txt, v)
    for txt, v in (("nna wafanyakaz watano mishahara ni laki 6", 5), ("nina wafanyikazi saba", 7), ("wafanyakayi 12", 12)):
        add("head", txt, v)
    for txt in ("Mshahara wa mfanyakazi wangu ni 750000, PAYE ni ngapi?", "Namlipa mfanyakazi laki 4 na nusu kwa mwezi", "mshahara wa mfanyakazi ni 1,500,000/=", "Namlipa mfanyakazi 300k kwa mwezi", "mfanyakazi wangu analipwa elfu 800", "mishahara ya wafanyakazi wote ni laki tatu na elfu hamsini",
                ):
        add("head", txt, None)
    add("head", "mfanyakazi mmoja analipwa laki 6", 1)
    add("head", "Mwezi Januari nilikuwa na watu 9, Februari nikaongeza mmoja kufikia 10", None)
    add("head", "mwezi mmoja umepita, vibarua wangu", None)
    add("head", "5 wafanyakazi wangu", 5)
    add("head", "Nina wafanyakazi 10, kati yao 4 wana mishahara ya TZS 700,000 na 6 wana TZS 300,000", 10)
    for txt in ("nina matawi matano", "nina matawi 5", "nina wafanyakazi kama watano", "nina wafanyakazi karibu 10", "wafanyakazi zaidi ya 10", "nina wafanyakazi 3 na wengine 4", "nina wafanyakazi watano na watu wawili wa muda"):
        add("head", txt, None)
    # G. negatives: idioms, bare words, dates, partial forms
    for txt in ("nataka kujua moja kwa moja", "siku ya tatu ya mwezi", "nne za asubuhi", "nimefanya kazi saba", "wawili tu", "laki", "milioni", "elfu", "mia", "ninataka kujua kuhusu kodi", "tano", "kumi na mbili", "tarehe ya ishirini", "namba yangu ni sifuri saba",
                "kodi ya laki", "kila mmoja analipa sawa", "nina wateja wengi sana", "malipo ni kila wiki mbili", "nilipata tano kwenye mtihani", "mshahara", "milionea", "laki-laki"):
        add("neg", txt, [])
    # H. ambiguous (the correct behaviour is no value)
    for txt in ("mshahara mia tano elfu", "mshahara tano elfu", "ada laki tano elfu", "mshahara elfu mia tano", "kodi milioni elfu", "mshahara laki 1500", "mshahara milioni elfu 50", "mshahara kumi elfu", "mshahara laki laki"):
        add("amb", txt, "AMBIGUOUS")
    return C


if __name__ == "__main__":
    c = build()
    import collections
    print(len(c), dict(collections.Counter(k for _, k, _, _ in c)))
