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


# ---- founder / advisor validation 2026-12-28 (docs/review/v21_register_validation.md): the typo signal fired on CORRECT words (#8, #22) and missed a real slip (#25). Run against the REAL committed lexicon, the one the measurement uses.
def _real():
    import json
    p = os.path.join(HERE, "..", "eval", "controls", "v21_phase1", "register_lexicon.json")
    with open(p, encoding="utf-8") as f:
        lex = json.load(f)
    assert len(lex) > 5000
    return lex


V8 = "Mwajiri wangu ananilipia hospitali, hiyo inaongeza kodi yangu ya mshahara?"
V22 = "tunataka kusajili kampuni ya mtaji mkubwa, BRELA inatoza ada ya kiasi gani kwa ngazi hiyo?"
V25 = "Mshahara wa chini wa masidizi wa nyumbani asiyeishi hapo ni upi?"
V13 = "nimekosea, kwa SDL ni kumi na wawili"
V19 = "naomba jibu bila maelezo mengi, mnunuzi anamkabidhi muuzaji hati ya zuio la vat wakati gani"


def _typos(q):
    return D.typos(D._TOKEN.findall(q), _real())


def test_validation_8_and_22_correct_active_verbs_are_not_typos():
    for q, word in ((V8, "inaongeza"), (V22, "inatoza")):
        assert _typos(q) == [], (word, _typos(q))
        assert D.detect(q, lexicon=_real())["verdict"] == "formal", q


def test_validation_25_a_swap_near_the_front_of_the_word_is_a_typo():
    assert _typos(V25) == ["masidizi"]
    assert D.detect(V25, lexicon=_real())["verdict"] == "real_user"


def test_validation_13_and_19_stay_the_two_recorded_acceptable_misses():
    """decision (a): casual lowercase with no other signal is an ACCEPTED miss; this pins it so a later widening is a decision and not an accident."""
    for q in (V13, V19):
        assert D.detect(q, lexicon=_real())["verdict"] == "formal", q


def test_verb_morphology_is_not_a_typo_but_a_slip_in_the_same_verb_is():
    lex = _real()
    ok = "inaongeza inatoza inalipiwa kuiwasilisha kunitumia inapeleka anachangiwa zinazolipa nimelipwa nitatoza sitalipa kuitumia"
    bad = "inaliwpa kuilpa inapleekwa anapkoea analpiwa mfanyakzi asiliima kiawngo wafnyakazi mshahraa likzo mfanakazi kunaitaji imetoeka"
    assert D.typos(ok.split(), lex) == []
    assert D.typos(bad.split(), lex) == bad.split()


def test_known_words_are_never_typos_and_removing_one_brings_the_false_hit_back():
    lex = _real()
    words = "vizuri kiwanja jumba mbali kibanda viwanja malawi vibanda samani mafundi faili".split()
    assert D.typos(words, lex) == []
    assert D.typos(words, lex, known=frozenset()) == words                                  # R26: the allow-list is what clears them, not an inert signal


def test_the_known_word_list_holds_no_slip_the_detector_must_catch():
    known = D.known_words()
    assert len(known) >= 100 and all(w == w.lower() and w.isalpha() for w in known)
    for w in "mfanyakzi likzo asiliima mfanakazi masidizi wafanyikazi wafnyakazi kampnui mwajri biasara anaaktwa mweyne kunaitaji".split():
        assert w not in known, w


def test_words_that_are_slips_in_every_question_that_holds_them_are_not_on_the_list():
    """found while writing the re-check sheet: six list words look like Swahili words, but every pool question that holds one meant another word (hapumui, inalipa, kujidhuru, kuua, nitumie, usajili)."""
    slips = "hapuui inaipa kuidhuru kutua niumie usaili".split()
    assert not set(slips) & D.known_words()
    assert D.typos(slips, _real()) == slips


def test_a_validated_sheet_is_never_overwritten(tmp_path):
    import v21_register_measure as M
    blank = tmp_path / "blank.md"
    blank.write_text("| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |\n|---|---|---|---|---|---|---|---|\n| 1 | q | answer | **formal** | - | - | - |  |\n", encoding="utf-8")
    done = tmp_path / "done.md"
    done.write_text(blank.read_text(encoding="utf-8").replace("| - |  |", "| - | AGREE |"), encoding="utf-8")
    assert M.sheet_has_verdicts(str(done)) is True
    assert M.sheet_has_verdicts(str(blank)) is False
    assert M.sheet_has_verdicts(str(tmp_path / "absent.md")) is False


def test_the_committed_sheet_holds_the_forty_founder_verdicts():
    import v21_register_measure as M
    assert M.sheet_has_verdicts(M.SHEET) is True
    v = M.sheet_verdicts(M.SHEET)
    v = {n: t for n, t in v.items() if n <= 40}                                              # rows 41-80 are the re-check, read later
    assert len(v) == 40
    assert sorted(n for n, t in v.items() if t.startswith("DISAGREE")) == [8, 22, 25]
    assert sorted(n for n, t in v.items() if "acceptable miss" in t) == [13, 19]


# ---- founder / advisor verdicts on rows 41-80 and the known-word list, 2026-12-29
V43 = "mkuu nimefukuzwa kinyume cha sheria, nalipwa fidia ya miezi mingapi?"
V48 = "Bosi, SDL ikilipwa inatoka mfukoni mwako au kwetu wafanyakazi na nimechelewa kidogo kulipa SDL mwezi huu, mwisho ulikuwa lini?"
V58 = "when must I give a leaving employee their tax certificate?"


def test_verdict_43_and_48_mkuu_and_bosi_are_address_words():
    for q in (V43, V48, "oya mkuu, WCF inaanza kwa wafanyakazi wangapi?", "sdl nilipe kabla ya siku gani mwezi huu mkuu", "bos, PAYE nalipa lini?", "jaman SDL ni ngapi?", "aise nisaidie na VAT?", "brazza TIN napata wapi?"):
        d = D.detect(q, lexicon=_real())
        assert "slang" in d["strong"] and d["verdict"] == "real_user", q


def test_mkuu_in_a_title_and_bos_the_brela_system_are_not_address_words():
    for q in ("Mkurugenzi mkuu wa kampuni analipa PAYE?", "Je, barua iende kwa kamishna mkuu?", "Ofisi ya mhasibu mkuu, inalipa lini?", "Ni huduma zipi nachagua kwenye BOS kusajili kampuni?", "nikiingia kwenye bos.brela.go.tz nachagua huduma gani?", "akaunti ya BOS BRELA"):
        assert "slang" not in D.detect(q, lexicon=_real())["strong"], q


def test_verdict_58_pure_english_is_not_code_mixing_and_a_mixed_message_still_is():
    lex = _real()
    for q in (V58, "what is the late payment penalty for NSSF contributions?", "What is the deadline for filing the VAT return?", "how do I get a business licence?", "VAT return deadline"):
        assert "code_mix" not in D.detect(q, lexicon=lex)["strong"], q
        assert "code_mix" not in D.detect(q)["strong"], q
    assert D.detect(V58, lexicon=lex)["verdict"] == "formal"
    for q in ("Employee ameresign, tax certificate nimpe within how many days?", "WCF inahusu employer mwenye staff mmoja tu?", "Zanzibar business registration inafanyikaje?", "when must I file VAT return and pay VAT for domestic sales kila mwezi?", "deadline ya return ni lini?"):
        assert "code_mix" in D.detect(q, lexicon=lex)["strong"], q


def test_verdict_the_two_wrong_known_words_count_as_slips():
    assert not {"adabu", "inakua"} & D.known_words() and len(D.known_words()) == 130
    assert _typos("adabu ya kuchelewa PAYE ni ipi") == ["adabu"] and _typos("If I pay NSSF late kwa miezi mingi, penalty inaongezeka tu au inakua flat?") == ["inakua"]


def test_verdicts_42_54_60_65_stay_acceptable_misses():
    for q in ("kodi ya mafunzo ya ufundi ya kumi inakuwaje?", "kampuni ikiingia dse kodi ndogo inaisha lini baada ya kuorodheshwa", "WHT mwisho wa kulipa", "rafiki yangu anasema paye ya mabano ya pili ni asilimia 9, kiwango halisi cha sasa ni kipi"):
        assert D.detect(q, lexicon=_real())["verdict"] == "formal", q


def test_verdict_2026_12_30_hubeba_and_the_habitual_hu_are_correct_swahili():
    """founder with the advisor, G2 batch 02 row 37: `hubeba` (habitual of kubeba) was called a slip. hu + a stem the lexicon holds as ku-... is a verb form; hu + anything else is not."""
    lex = _real()
    assert "hubeba" in D.known_words() and _typos("mizigo hubeba kodi gani") == []
    for w in ("hukusanya", "hufika"):
        assert "ku" + w[2:] in lex and D.is_verb_form(w, lex) and _typos("mamlaka %s kodi" % w) == [], w
    for w in ("hudma", "huuma", "hudmua"):                                             # slips of huduma, hudumu
        assert not D.is_verb_form(w, lex) and _typos("naomba %s hii" % w) == [w], w
    assert "kuilpa" in lex and not D.is_verb_form("huilpa", lex)                       # the lexicon also holds slips that recur; a hu- form of one is still a slip
    assert not D.is_verb_form("hukusanya", {w: c for w, c in lex.items() if w != "kukusanya"})
