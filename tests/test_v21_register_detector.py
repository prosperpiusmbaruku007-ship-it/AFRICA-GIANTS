# -*- coding: utf-8 -*-
"""v21 T3 step 1: the REAL-USER REGISTER DETECTOR, test-first (plan A and B3). Every signal has a planted positive that must fire AND a near-miss that must not (R26), the verdict rule is pinned, and the lexicon typo signal is shown to need the lexicon (R20: a check that cannot fail)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "scripts", "qwen17")))
import register_detector as D  # noqa: E402

LEX = {"wafanyakazi": 40, "mishahara": 30, "kampuni": 50, "rekodi": 20, "habari": 25, "mfanyakazi": 60, "anapata": 30, "tunalipa": 12}


def sig(q, lex=LEX):
    return D.detect(q, lexicon=lex)


# ---- one planted positive per signal (strong) and the near-miss that must NOT fire it
STRONG = [
    ("colloquial_amount", "mshahara wa laki mbili na nusu PAYE ni ngapi?", "mshahara wa TZS 250,000 PAYE ni ngapi?"),
    ("colloquial_amount", "nikiuza milioni 11 kwa mwaka natakiwa kutumia EFD?", "Mfanyabiashara asiyetunza kumbukumbu zinazotakiwa anatozwa adhabu gani?"),     # near-miss holds 'kumbukumbu' (contains 'buku')
    ("colloquial_amount", "nimelipa elfu 50 tu NSSF imetosha?", "Mwajiri analipa kwa saa ngapi kila siku?"),
    ("colloquial_amount", "nauza kwa 300k kwa mwezi nilipe kodi gani", "Kiwango cha kodi ni asilimia 3 ya mauzo."),
    ("slang", "mambo boss, VAT inalipwa lini?", "Kamishna anatoa maamuzi ndani ya muda gani?"),
    ("slang", "poa, wewe ni akili bandia?", "Kampuni ni kitu gani kisheria?"),
    ("typo", "nna wafanyakayi 6 nilipe SDL?", "nina wafanyakazi 6 nilipe SDL?"),
    ("typo", "mfanyakazi anpaata 1,000 kwa saa", "mfanyakazi anapata 1,000 kwa saa"),
    ("elongation", "naombaaa msaada kuhusu NSSF", "naomba msaada kuhusu NSSF"),
    ("chat_abbrev", "pls nisaidie na ritani ya VAT", "Tafadhali nisaidie na ritani ya VAT"),
]
# ---- weak signals: one alone is NOT real-user, two together are
WEAK = [
    ("loanword", "Je, invoice inatakiwa kuwa na TIN ya mnunuzi?"),
    ("fragment", "Kiwango cha VAT?"),
    ("lowercase_nopunct", "nalipa kodi ya pango wapi"),
    ("casual_opener", "Naomba kuuliza, ritani ya PAYE inawasilishwa lini?"),
]

FORMAL = [
    "Kamishna wa TRA anapaswa kuamua pingamizi la kodi ndani ya muda gani?",
    "Je, mwajiri anatakiwa kulipa SDL kwa mujibu wa sheria?",
    "Gharama zipi zinakatwa kwenye mapato ya biashara?",
    "Mlipakodi anaombaje kurekebisha ritani ya VAT iliyokosewa?",
    "Kiwango cha kawaida cha VAT Tanzania Bara ni asilimia ngapi?",
    "Mfanyabiashara asiyetunza kumbukumbu zinazotakiwa anatozwa adhabu gani?",
]
REAL = [
    "mshahara wa laki mbili na nusu PAYE ni ngapi?",
    "nna wafanyakayi 6 nilipe SDL?",
    "mambo boss, VAT inalipwa lini?",
    "nimepokea",
    "pls nisaidie na ritani ya VAT",
]


def test_each_strong_signal_fires_on_its_plant_and_not_on_its_near_miss():
    for name, plant, near in STRONG:
        assert name in sig(plant)["strong"], (name, plant, sig(plant))
        assert name not in sig(near)["strong"], (name, near, sig(near))


def test_a_single_strong_signal_makes_a_row_real_user():
    for name, plant, _ in STRONG:
        assert sig(plant)["verdict"] == "real_user", (name, plant)


def test_one_weak_signal_alone_is_not_enough_and_two_are():
    for name, q in WEAK:
        r = sig(q)
        assert name in r["weak"], (name, r)
        assert r["verdict"] == "formal", ("a single weak signal must not decide", name, r)
    r = sig("naomba kuuliza invoice inatakiwa kuwa na TIN ya mnunuzi")                       # casual opener + loanword + lowercase, no formal marker
    assert r["verdict"] == "real_user" and len(r["weak"]) >= 2, r


def test_formal_markers_hold_weak_signals_back_but_never_a_strong_one():
    r = sig("Je, kwa mujibu wa sheria, invoice inatakiwa kuwa na TIN?")                       # loanword + formal markers
    assert r["verdict"] == "formal" and r["formal"], r
    r = sig("Je, kwa mujibu wa sheria, mshahara wa laki mbili PAYE ni ngapi?")              # a strong signal survives a formal marker
    assert r["verdict"] == "real_user", r


def test_pinned_examples_both_directions():
    for q in FORMAL:
        assert sig(q)["verdict"] == "formal", (q, sig(q))
    for q in REAL:
        assert sig(q)["verdict"] == "real_user", (q, sig(q))


def test_typo_signal_needs_the_lexicon_and_never_fires_on_a_lexicon_word():
    assert "typo" in sig("nna wafanyakayi 6 nilipe SDL?")["strong"]
    assert "typo" not in D.detect("nna wafanyakayi 6 nilipe SDL?", lexicon=None)["strong"]    # no lexicon, no typo claim (it must say so, not guess)
    assert "typo" not in sig("nina wafanyakazi 6 nilipe SDL?")["strong"]
    # a rare but legitimate word with no lexicon neighbour is not a typo
    assert "typo" not in sig("mchimbaji mdogo analipa nini?")["strong"]
    # acronyms, numbers and short words are never typos
    assert "typo" not in sig("TIN na EFD ni nini 2025")["strong"]


def test_acronyms_are_not_loanwords():
    r = sig("PAYE ya mfanyakazi anapata mshahara")
    assert "loanword" not in r["weak"], r


def test_detect_is_pure_and_deterministic_and_total():
    q = "nna wafanyakayi 6 nilipe SDL?"
    assert sig(q) == sig(q)
    for odd in ("", "   ", "?", "12345", "😀"):
        r = sig(odd)
        assert r["verdict"] in ("real_user", "formal")


def test_import_has_no_side_effects_and_no_model_or_network():
    src = open(D.__file__, encoding="utf-8").read()
    for bad in ("sys.stdout.reconfigure", "os.chdir", "requests", "urllib", "torch", "transformers"):
        assert bad not in src, bad


def test_a_typo_repeated_in_the_corpus_is_still_a_typo_when_a_far_commoner_word_is_one_edit_away():
    lex = dict(LEX, wafnyakazi=4)                                                          # the typo recurs 4 times in the pool: it is in the lexicon, 10x rarer than the right word
    assert "typo" in D.detect("sina wafnyakazi 31, SDL inanihusu?", lexicon=lex)["strong"]
    lex2 = dict(LEX, mchimbaji=5)                                                           # a legitimate rare word with no commoner neighbour stays known
    assert "typo" not in D.detect("mchimbaji analipa nini?", lexicon=lex2)["strong"]


def test_a_difference_in_the_first_two_letters_or_the_final_vowel_is_morphology_not_a_typo():
    lex = dict(LEX, inagharimu=60, nikianza=40, anapokea=50, kutoa=30, kutoka=50)
    for q in ("kinagharimu kiasi gani", "nkianza kazi lini", "napokea mshahara lini"):
        assert "typo" not in D.detect(q, lexicon=lex)["strong"], q
    assert "typo" not in D.detect("kutoe kiasi gani", lexicon=lex)["strong"]                # final-vowel change (a/e): inflection
    assert "typo" in D.detect("anapkoea mshahara", lexicon=lex)["strong"]                   # an interior swap is a typo


def test_compiled_patterns_and_reported_marker_names_hold_no_control_characters():                  # R40/R39: a non-raw "\b" is a backspace and the source still looks right
    import re
    for name in ("COLLOQUIAL_AMOUNT", "CHAT_ABBREV", "ELONGATION", "CASUAL_OPENER", "_SLANG_RE", "_LOAN_RE"):
        pat = getattr(D, name).pattern
        assert not any(ord(c) < 32 for c in pat), name
    for p in D._FORMAL_RE:
        assert not any(ord(c) < 32 for c in p.pattern), p.pattern
    r = sig("Je, kwa mujibu wa sheria, invoice inatakiwa?")
    assert r["formal"] and all(not any(ord(c) < 32 or c == "\\" for c in m) for m in r["formal"]), r["formal"]


def test_two_distinct_english_loanwords_in_a_swahili_question_are_code_mixing_and_strong():
    r = sig("annual return ya company inafanywa kwa form gani?")
    assert "code_mix" in r["strong"] and r["verdict"] == "real_user", r
    assert "code_mix" not in sig("invoice inatakiwa kuwa na TIN?")["strong"]                 # one loanword stays weak
    assert "code_mix" not in sig("business business inalipa nini?")["strong"]                # the same word twice is not two
    assert "code_mix" not in sig("PAYE na VAT na NSSF ni nini?")["strong"]                   # acronyms are not loanwords


def test_more_address_slang():
    for q in ("braza nikitaka kuacha naandika nini?", "oya nipe jibu la SDL", "mdau, VAT ni lini?"):
        assert "slang" in sig(q)["strong"], q
