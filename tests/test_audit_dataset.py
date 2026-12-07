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
    assert set(fired) == {n for n, _ in AD.CHECKS if n != "A4_statement_rows_pinned"}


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


def test_no_control_characters_in_the_new_scripts_r39():
    """A `\b` or `\1` pushed through a non-raw string becomes a control character that no reading of the source reveals (R39). Introspect the files and the compiled patterns."""
    for fn in ("audit_dataset.py", "founder_sample.py", "training_gate.py", "build_dataset.py"):
        s = open(os.path.join(REPO, "scripts", "qwen17", fn), encoding="utf-8").read()
        assert not [i for i, c in enumerate(s) if ord(c) < 9], fn
    for rx in (AD._NUM, AD._SECTION, AD._EFD_OLD, AD._CONTACT, AD._ABBREV_BAD, AD._CAPTURE_DATE, B._ABBREV_END):
        assert not any(ord(c) < 32 for c in rx.pattern), rx.pattern
