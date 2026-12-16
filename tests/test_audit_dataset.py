# -*- coding: utf-8 -*-
"""The advisor's audit as code (2026-12-08) and the two builder fixes it found. R26: every check is planted (fires on a violating row, quiet on a clean one)."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import audit_dataset as AD  # noqa: E402
import build_dataset as B  # noqa: E402


def test_every_check_fires_on_a_planted_violation_and_stays_quiet_on_a_clean_row():
    fired, quiet = AD.plant(B)
    assert all(fired.values()), fired
    assert all(quiet.values()), quiet
    assert set(fired) == {n for n, _ in AD.ALL_CHECKS if n != "A4_statement_rows_pinned"}


def test_banned_patterns_each_fire():
    mk = lambda a: {"kind": "answer", "covers": True, "answer": a, "facts": [], "question": "q", "id": "p"}    # noqa: E731
    for text in ["Kifungu 12 kinasema hivyo.", "EFD haina kizingiti cha mauzo.", "Chini ya TZS 11,000,000 hahitaji mashine ya EFD.", "Kizingiti cha EFD ni TZS 14,000,000.",
                 "VAT ni asilimia 16 sasa.", "Wasiliana na TRA ofisi ya karibu.", "Piga simu 0800 780 078."]:
        assert AD.a3(mk(text)), text
    for text in ["VAT ni asilimia 18.", "Wengine wanatoa risiti ya mkono yenye nakala.", "Kiwango cha asilimia 16 bado hakijaanza kutumika, subiri taarifa ya TRA.", "Thibitisha na TRA."]:
        assert not AD.a3(mk(text)), text


def test_the_splitter_keeps_abbreviations_with_their_number():
    assert B.sentences("Wasilisha kwa fomu Na. 128 ndani ya siku 30. Kisha lipa.") == ["Wasilisha kwa fomu Na. 128 ndani ya siku 30.", "Kisha lipa."]
    assert B.sentences("Tazama Cap. 50 na k.m. 3 hapa. Ndiyo.") == ["Tazama Cap. 50 na k.m. 3 hapa.", "Ndiyo."]
    assert B.sentences("Kodi ni 5%. Kif. 12 kinasema.") == ["Kodi ni 5%.", "Kif. 12 kinasema."]
    assert len(B.sentences("Biashara kama vipuri, n.k. Kodi ni 5%.")) == 2          # a capital after the abbreviation: it really ended the sentence


def test_a_variant_keeps_the_headline_unless_the_question_names_the_later_part():
    sid = "ap:corporate_tax_rate"
    assert sid in B.SOURCES
    text = B.SOURCES[sid]["text"]
    head = B.sentences(text)[0]
    for q in ["kodi ya kampuni ni asilimia ngapi?", "kampuni inalipa kodi ya faida kwa kiwango gani?", "Kiwango cha kodi ya mapato ya kampuni nchini Tanzania ni kipi?"]:
        assert B.target_for(sid, "rate_amount", None, q).startswith(head), q
    spec = B.target_for(sid, "rate_amount", None, "kampuni iliyoorodheshwa DSE inalipa asilimia ngapi?")
    assert "DSE" in spec and not spec.startswith(head)


def test_the_audit_catches_the_old_headline_drop_and_the_old_split_on_planted_rows():
    sid = "ap:corporate_tax_rate"
    sents = B.sentences(B.SOURCES[sid]["text"])
    dropped = {"kind": "answer", "covers": True, "source": sid, "answer": sents[1], "question": "kodi ya kampuni ni asilimia ngapi?", "ask_type": "rate_amount", "id": "p", "facts": []}
    assert AD.a4(dropped, B) == ["headline sentence dropped"]
    kept = dict(dropped, answer=sents[0] + " " + sents[1])
    assert AD.a4(kept, B) == []
    specific = dict(dropped, question="kampuni iliyoorodheshwa DSE inalipa asilimia ngapi?")
    assert AD.a4(specific, B) == []
    assert AD.a5({"kind": "answer", "covers": True, "answer": "Ritani inawasilishwa kwa fomu Na."})


def test_a_yes_no_lead_never_contradicts_the_next_sentence_and_the_efd_statement_is_answered_in_full():
    """Founder 2026-12-08, sample row q17_17439: 'Ndiyo. Si kila biashara.' (12 rows). A statement that opens with its own verdict gets NO second lead; the answer is the full statement."""
    sid = "ap:efd_not_every_business"
    full = B.SOURCES[sid]["text"]
    assert B.target_for(sid, "threshold_count", "Ndiyo.") == full and B.target_for(sid, "threshold_count", "Hapana.") == full
    assert B.effective_lead("Ndiyo.", full) is None and B.effective_lead("Ndiyo.", "Ndiyo. x") == "Ndiyo."
    for bad in ("Ndiyo. Si kila biashara.", "Ndiyo. Hapana, sio lazima.", "Hapana. Ndiyo, ni lazima."):
        assert AD.a9({"kind": "answer", "covers": True, "answer": bad}), bad
    assert not AD.a9({"kind": "answer", "covers": True, "answer": "Ndiyo. Aliyesajiliwa VAT anatumia EFD."})
    assert not AD.a9({"kind": "answer", "covers": True, "answer": full})


def test_a4_generalised_a_yes_no_on_the_first_sentence_needs_the_figure_sentence_the_ask_wants():
    sid = "ap:OSHA_safety_officer_threshold"
    sents = B.sentences(B.SOURCES[sid]["text"])
    row = {"kind": "answer", "covers": True, "source": sid, "answer": "Hapana. " + sents[0], "question": "do I have to hire a safety officer if I have 25 employees?", "ask_type": "threshold_count", "id": "p", "facts": []}
    assert AD.a4(row, B) and "figure sentence dropped" in AD.a4(row, B)[0]
    built = B.target_for(sid, "threshold_count", "Hapana.", row["question"])
    assert "zaidi ya 20" in built and not AD.a4(dict(row, answer=built), B)


def test_no_control_characters_in_the_new_scripts_r39():
    """A `\b` or `\1` pushed through a non-raw string becomes a control character that no reading of the source reveals (R39). Introspect the files and the compiled patterns."""
    for fn in ("audit_dataset.py", "founder_sample.py", "training_gate.py", "build_dataset.py"):
        s = open(os.path.join(REPO, "scripts", "qwen17", fn), encoding="utf-8").read()
        assert not [i for i, c in enumerate(s) if ord(c) < 9], fn
    for rx in (AD._NUM, AD._SECTION, AD._EFD_OLD, AD._CONTACT, AD._ABBREV_BAD, AD._CAPTURE_DATE, B._ABBREV_END):
        assert not any(ord(c) < 32 for c in rx.pattern), rx.pattern


def test_figure_rule_keeps_the_sentence_that_carries_the_figure_the_question_asks_for():
    """Founder 2026-12-08 (sample row q17_05909 era): a variant keeps every figure the question could be asking for. VAT withholding certificate, 'siku ngapi': the 10 days must be in the answer."""
    sid = "ap:vat_withholding_certificate_timing"
    q = "cheti cha zuio la VAT kinatolewa lini, na tunalipa TRA baada ya siku ngapi?"
    out = B.target_for(sid, "deadline_when", None, q)
    assert "siku 10" in out, out
    bad = {"kind": "answer", "covers": True, "source": sid, "answer": B.sentences(B.SOURCES[sid]["text"])[0], "question": q, "ask_type": "deadline_when", "id": "p", "facts": []}
    assert AD.a4(bad, B) and "figure sentence dropped" in AD.a4(bad, B)[0]
    assert AD.a4(dict(bad, answer=out), B) == []
    wcf = "ap:wcf_threshold_no_minimum"                      # a question about the employee count may drop the rate: no false positive
    if wcf in B.SOURCES:
        r = {"kind": "answer", "covers": True, "source": wcf, "answer": B.sentences(B.SOURCES[wcf]["text"])[0], "question": "WCF inaanza kwa wafanyakazi wangapi?", "ask_type": "threshold_count", "id": "p", "facts": []}
        assert AD.a4(r, B) == []


def test_a_polar_answer_never_starts_from_a_sentence_that_cannot_stand_alone():
    import statement_rows as SR
    q = "duka langu la nguo sina VAT, halimo kwenye orodha ya TRA, mauzo milioni 7 kwa mwaka, naweza kuandika risiti kwa mkono?"
    ans = SR.target(B, "ap:efd_not_every_business", "threshold_count", "Ndiyo.", 3, q)
    assert ans == "Ndiyo. Asiyesajiliwa VAT, asiye kwenye orodha ya TRA na mwenye mauzo chini ya TZS 11,000,000 anatoa risiti ya mkono yenye nakala."
    assert not AD.a8({"kind": "answer", "covers": True, "answer": ans})
    assert AD.a8({"kind": "answer", "covers": True, "answer": "Ndiyo. Wengine wanatoa risiti ya mkono yenye nakala."})
    sents = ["Hii ni kanuni A.", "Pia kanuni B ni asilimia 5."]
    assert B._self_contained(sents, [sents[1]]) == "Hii ni kanuni A. Pia kanuni B ni asilimia 5."          # the tailor never starts from the dependent sentence
