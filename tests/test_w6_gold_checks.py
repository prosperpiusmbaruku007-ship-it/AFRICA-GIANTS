# -*- coding: utf-8 -*-
"""W6 gold-vs-served checks (founder, 2026-12-22): each class planted BOTH ways (R26) with the founder's own rejected rows as the plants, plus the R39 guard (no control character in any compiled pattern of the module)."""
import json
import os
import re
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for p in (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "scripts"), REPO):
    sys.path.insert(0, p)
import w6_gold_checks as W  # noqa: E402

BOS = "Cheti cha usajili wa kampuni kinatolewa baada ya siku ngapi? Cheti cha usajili wa kampuni hutolewa kupitia mfumo wa BOS (zamani ORS) ndani ya siku tatu endapo taarifa ulizoingiza ni sahihi."
FEES = "Ada ya kila mwaka ya kutunza jina la biashara ni kiasi gani? Ni TZS 5,000 kila mwaka (ada ya uendeshaji, ya kuweka jina la biashara lililosajiliwa likiwa hai). Ada ya awali ya maombi ni TZS 15,000 (jedwali la ada la BRELA, 6 Desemba 2026)."
CTRL = ("Mwajiri analipa michango ya WCF kwa njia ya mtandao kupitia portal.wcf.go.tz baada ya kupata kumbukumbu namba ya malipo (control number). Kanuni zinaruhusu malipo kupitia akaunti ya benki, wakala, taasisi ya fedha au njia nyingine ya malipo "
        "inayodhibitiwa na Benki Kuu. Michango ya mwezi inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi husika.")


def test_no_control_character_in_any_compiled_pattern():
    """R39: a regex patched in through a non-raw string compiles a backspace for every \\b and matches nothing."""
    for name in dir(W):
        v = getattr(W, name)
        if hasattr(v, "pattern"):
            assert not [c for c in v.pattern if ord(c) < 32], name
    for _n, rx, cue in W._KINDS:
        assert not [c for c in rx.pattern + cue.pattern if ord(c) < 32]
    src = open(os.path.join(REPO, "scripts", "qwen17", "w6_gold_checks.py"), encoding="utf-8").read()
    assert not [c for c in src if ord(c) < 32 and c not in "\n\r\t"]


def test_a25_the_old_name_is_flagged_the_new_name_and_the_zamani_form_pass():
    assert W.a25("BOS ni nini?", [BOS], "Cheti hutolewa kupitia mfumo wa ORS ndani ya siku tatu.")
    assert not W.a25("cheti kinatoka lini?", [BOS], "Cheti hutolewa kupitia mfumo wa BOS ndani ya siku tatu.")
    assert not W.a25("cheti kinatoka lini?", [BOS], "Cheti hutolewa kupitia mfumo wa BOS (zamani ORS) ndani ya siku tatu.")
    assert not W.a25("ORS ni nini?", [BOS], "ORS ni jina la zamani la BOS.")                    # the user's own word may be repeated


def test_fix_superseded_rewrites_the_old_name_and_leaves_a_clean_reply_alone():
    assert W.fix_superseded("Cheti hutolewa kupitia mfumo wa ORS ndani ya siku tatu.", [BOS]) == "Cheti hutolewa kupitia mfumo wa BOS ndani ya siku tatu."
    clean = "Cheti hutolewa kupitia mfumo wa BOS ndani ya siku tatu."
    assert W.fix_superseded(clean, [BOS]) == clean


def test_a27_and_fix_lead_the_application_fee_row():
    q = "ada ya awali ya kuomba jina la biashara ni shilingi ngapi?"
    bad = "Ada ya uendeshaji wa jina la biashara ni TZS 5,000 kila mwaka; ada ya maombi ni TZS 15,000."
    assert W.a27(q, [FEES], bad)
    fixed = W.fix_lead(q, [FEES], bad)
    assert W.money(fixed)[0] == "15,000" and not W.a27(q, [FEES], fixed)
    good = "Ada ya maombi ni TZS 15,000; ada ya uendeshaji wa jina la biashara ni TZS 5,000 kila mwaka."
    assert not W.a27(q, [FEES], good) and W.fix_lead(q, [FEES], good) == good


def test_a27_does_not_treat_a_gn_number_or_a_year_as_an_amount():
    assert W.money("GN 487A ilianza kutumika tarehe 28 Julai 2025.") == []
    assert W.money("faini ya TZS 10,000,000 au asilimia 15") == ["10,000,000", "15"]


def test_a26_a_wapi_question_must_keep_the_place_sentence():
    q = "control number ya WCF naipataje na nalipia wapi?"
    dropped = "Mwajiri analipa michango ya WCF kwa njia ya mtandao kupitia portal.wcf.go.tz baada ya kupata kumbukumbu namba ya malipo (control number). Michango ya mwezi inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi husika."
    kept = "Mwajiri analipa michango ya WCF kwa njia ya mtandao kupitia portal.wcf.go.tz baada ya kupata kumbukumbu namba ya malipo (control number). Kanuni zinaruhusu malipo kupitia akaunti ya benki, wakala, taasisi ya fedha au njia nyingine ya malipo inayodhibitiwa na Benki Kuu."
    assert W.a26(q, [CTRL], dropped)
    assert not W.a26(q, [CTRL], kept)


def test_a29_a_two_part_ask_needs_both_parts_or_an_s1_line():
    q = "Ugonjwa wa kazini unatolewa taarifa kwa nani, na mahali pa kazi pasajiliwe wapi pia?"
    one = "Ugonjwa wa kazini huripotiwa kwa hatua mbili: mfanyakazi amjulishe mwajiri ndani ya siku 14 za kazi."
    assert W.a29(q, [], one)
    assert not W.a29(q, [], one + " Sina taarifa kuhusu wapi pa kusajili mahali pa kazi.")
    assert not W.a29("ada ni shilingi ngapi?", [], "TZS 5,000.")                                    # one ask only: not a two-part question


def test_the_new_checks_apply_to_new_rows_only():
    old = {"kind": "answer", "covers": True, "id": "q18_00001", "question": "BOS ni nini?", "facts": [BOS], "answer": "Cheti hutolewa kupitia mfumo wa ORS."}
    new = dict(old, id="q20_00001")
    assert W.check_a25(old) == [] and W.check_a25(new)


def test_the_key_decisions_file_names_real_situations_only():
    d = json.load(open(os.path.join(REPO, "scripts", "qwen17", "w6_key_decisions.json"), encoding="utf-8"))
    assert d["drop_situations"] and len(d["drop_situations"]) == len(set(d["drop_situations"]))
    assert all(re.match(r"^(h11|rs):[a-z_0-9]+:\d+$", x) for x in d["drop_situations"])
    assert "not_reviewed_by_hand" in d                                                              # the limit of the audit is recorded beside it


def test_key_flags_fires_on_a_handed_fact_that_answers_and_stays_quiet_on_an_unrelated_one():
    q = "kampuni ya mtu mmoja inawezekana?"
    declared = "Kampuni binafsi inahitaji wanahisa wangapi angalau? Wanahisa wasiopungua 2, isipokuwa kampuni ya mwanahisa mmoja yenye dhima ndogo."
    answering = "Kampuni ya mwanahisa mmoja yenye dhima ndogo inaruhusiwa na ina mkurugenzi mmoja."
    unrelated = "Ada ya kuwasilisha ritani ya mwaka ya kampuni BRELA ni TZS 22,000."
    rows = lambda handed: [{"id": "a", "kind": "answer", "covers": True, "question": q, "facts": [declared], "answer": declared}, {"id": "b", "kind": "answer", "covers": False, "question": q, "facts": [handed], "answer": ""}]    # noqa: E731
    assert W.key_flags(rows(answering))
    assert not W.key_flags(rows(unrelated))
