# -*- coding: utf-8 -*-
"""v19 multi-part coverage (founder verdict 2026-12-16, rows q17_16052 and q18_09663; spec AN18). R26: the rule fires on the founder's own two rows and stays quiet on their clean twins; the compiled patterns carry no control character (R39)."""
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import v19_parts as VP      # noqa: E402

OSHA_Q = "Faini ya OSHA kwa kutosajili mahli pa kazi ni kiasi gani, na kifungu chake ni kipi?"
OSHA_F = ["Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA ni faini ya TZS 1,000,000 hadi TZS 5,000,000."]
KAMUSI_Q = "mkuu, karatasi za mtihani na kamusi VAT yake ikoje?"
KAMUSI_F = ["Hazina VAT: kamusi, ensaiklopidia, vitabu vilivyochapishwa na magazeti."]


def test_a_section_ask_with_no_stated_section_owes_the_s1_line_and_the_s1_line_clears_it():
    assert VP.unanswered(OSHA_Q, OSHA_F, "Faini ni TZS 1,000,000 hadi TZS 5,000,000.") == ["kifungu cha sheria"]                       # q17_16052
    assert VP.unanswered(OSHA_Q, OSHA_F, "Faini ni TZS 1,000,000 hadi TZS 5,000,000. Sina taarifa kuhusu kifungu cha sheria.") == []
    assert VP.unanswered(OSHA_Q, OSHA_F + ["Kifungu 31 cha Sheria hii kinasema faini."], "Faini ni TZS 1,000,000.") == []           # a shown fact states the section: nothing is owed
    assert VP.unanswered("Faini ya OSHA ni kiasi gani?", OSHA_F, "Faini ni TZS 1,000,000.") == []                                    # not a section ask


def test_an_item_pair_with_one_item_in_no_shown_fact_owes_the_s1_line_for_that_item_only():
    assert VP.unanswered(KAMUSI_Q, KAMUSI_F, "Hazina VAT: kamusi, ensaiklopidia.") == ["karatasi za mtihani"]                        # q18_09663
    assert VP.unanswered(KAMUSI_Q, KAMUSI_F, "Hazina VAT: kamusi. Sina taarifa kuhusu karatasi za mtihani.") == []
    assert VP.unanswered(KAMUSI_Q, KAMUSI_F + ["Karatasi za mtihani hazina VAT."], "Hazina VAT.") == []                                # both items are in the facts
    assert VP.unanswered("PAYE na SDL zinalipwa lini?", ["PAYE inalipwa tarehe 7."], "PAYE ni tarehe 7.") == []                       # short names carry no content word: never an item


def test_the_second_ask_rule_ignores_generic_head_nouns_and_an_english_item_with_a_swahili_word_in_the_facts():
    assert VP.all_owed("kampuni inapunguza wafanyakazi kwa sababu ya hasara, taratibu ni zipi?", ["Mashauriano yanafanyika."], "Mashauriano yanafanyika.") == []
    assert VP.all_owed("books na newspapers VAT treatment ni ipi?", ["Hazina VAT: vitabu na magazeti."], "Hazina VAT.") == []
    owed = VP.all_owed("poa, website ya NSSF ni ipi na mwajiri anachangia asilimia ngapi?", ["Mwajiri anachangia asilimia 10."], "Mwajiri anachangia asilimia 10.")
    assert owed == [("website ya NSSF", False)]          # the noisy ask-part shape is DROPPED by the build, never repaired
    owed = VP.all_owed("amri ya mshahara ni 605A, na ya wageni kwenye biashara ni ipi?", ["Amri ya mshahara ni 605A."], "Amri ya mshahara ni 605A.")
    assert owed and owed[0][1] is False           # the ask-part shape: the build DROPS it


def test_the_build_repair_appends_s1_and_leaves_a_frozen_row_and_a_covered_row_alone():
    import build_dataset as B
    import audit_dataset as AD
    import build_v19 as BV19
    rows = [{"kind": "answer", "covers": True, "id": "x1", "question": OSHA_Q, "facts": OSHA_F, "answer": "Faini ni TZS 1,000,000 hadi TZS 5,000,000.", "messages": [{}, {}, {}]},
            {"kind": "answer", "covers": True, "id": "frozen1", "question": OSHA_Q, "facts": OSHA_F, "answer": "Faini ni TZS 1,000,000.", "messages": [{}, {}, {}]},
            {"kind": "answer", "covers": True, "id": "x3", "question": "Faini ya OSHA ni kiasi gani?", "facts": OSHA_F, "answer": "Faini ni TZS 1,000,000.", "messages": [{}, {}, {}]}]
    import collections
    t = collections.Counter()
    BV19.apply_part_fixes(B, AD, VP, rows, t, frozen_ids={"frozen1"})
    assert rows[0]["answer"].endswith("Sina taarifa kuhusu kifungu cha sheria.") and rows[0]["s1_fix"] and json.loads(rows[0]["messages"][-1]["content"])["answer"] == rows[0]["answer"]
    assert rows[1]["answer"] == "Faini ni TZS 1,000,000." and rows[2]["answer"] == "Faini ni TZS 1,000,000." and t["s1_part_fix"] == 1


def test_no_pattern_in_the_module_holds_a_control_character_or_a_doubled_backslash():
    ctl = re.compile("[\x00-\x08\x0b-\x1f]")
    for rx in (VP.SECTION_ASK, VP.SECTION_STATED, VP._TAIL, VP._VERBISH, VP._ASKW, VP._SECOND_ASK, VP._CONNECTOR):
        assert not ctl.search(rx.pattern) and (chr(92) * 2) not in rx.pattern, rx.pattern


def test_the_audit_rule_fires_on_the_founders_row_and_stays_quiet_on_the_clean_twin():
    import build_dataset as B
    import audit_dataset as AD
    fired, quiet = AD.plant(B)
    assert fired["A23_every_part_answered_or_s1"] and quiet["A23_every_part_answered_or_s1"]


def test_a_lone_na_at_the_edge_of_the_question_is_not_an_item_pair_and_never_raises():
    for q in ("na kodi ya zuio ni asilimia ngapi?", "kodi ya zuio na", "na", "", "na pia VAT inalipwa lini"):
        assert VP.items(q) == []
        assert isinstance(VP.unanswered(q, ["x"], "y"), list)


def test_a_comma_clause_without_its_own_na_is_one_question_not_a_second_ask_and_website_means_tovuti():
    q = "Mashauriano ya kupunguza kazi yakishindikana, hatua inayofuata ni ipi?"
    assert VP.second_ask_parts(q) == [] and VP.all_owed(q, ["Jambo hupelekwa kwenye usuluhishi."], "Jambo hupelekwa kwenye usuluhishi.") == []
    q2 = "poa, website ya NSSF ni ipi na mwajiri anachangia asilimia ngapi?"
    assert VP.all_owed(q2, ["Mwajiri anachangia asilimia 10."], "Mwajiri anachangia asilimia 10. Sina taarifa kuhusu tovuti ya NSSF.") == []


def test_a_polite_preamble_is_never_an_item():
    q = "Naomba kufahamu ni nani anayebeba gharama ya SDL kati ya mwajiri na mfanyakazi?"
    assert VP.second_ask_parts(q) == [] and VP.all_owed(q, ["SDL inalipwa na mwajiri."], "SDL inalipwa na mwajiri.") == []
