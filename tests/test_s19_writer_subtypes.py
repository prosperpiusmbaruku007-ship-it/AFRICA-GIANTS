# -*- coding: utf-8 -*-
"""W1 sub-typing outputs (ids/labels/counts only): the committed hand labels cover exactly the 27 'writer' rows, the five labels are the plan's, and the counts the plan reports are re-derivable from the committed files. The mechanical rule is planted."""
import json, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO)
import s19_writer_subtypes as S  # noqa: E402


def test_hand_labels_and_counts():
    h = json.load(open(os.path.join(D, "s19_writer_subtypes_hand.json"), encoding="utf-8"))
    out = json.load(open(os.path.join(D, "s19_writer_subtypes_out.json"), encoding="utf-8"))["writer_27"]
    labs = h["labels"]
    assert len(labs) == 27 and set(labs.values()) <= {"echo_nonanswering", "wrong_limb", "partial_or_missing_part", "other", "wrong_number"}
    c = {k: list(labs.values()).count(k) for k in set(labs.values())}
    assert c == out["hand_counts"] == {"other": 11, "wrong_limb": 4, "partial_or_missing_part": 6, "echo_nonanswering": 6}
    assert set(h["other_kind"]) <= {i for i, v in labs.items() if v == "other"}
    assert set(labs) == set(out["per_row"])


def test_v2v3_population_counts_reproduce_the_committed_valid_output():
    p = json.load(open(os.path.join(D, "s19_v2v3_population_out.json"), encoding="utf-8"))
    v = json.load(open(os.path.join(D, "s19_valid_out.json"), encoding="utf-8"))
    assert (p["n_covers_errors"], p["over_abstain"], p["under_abstain"]) == (235, 154, 81) == (len(v["covers_errors"]), sum(e["dir"] == "over_abstain" for e in v["covers_errors"]), sum(e["dir"] == "under_abstain" for e in v["covers_errors"]))
    assert p["under_abstain_copy_of_handed_fact"] == v["under_abstain_copy_of_handed_fact"] == 56 and p["under_abstain_zanzibar_template"] == 22
    assert p["by_family"]["under_abstain/H08"]["n"] == 57


def test_mechanical_rule_is_planted():
    exp, oth = ["Kiwango ni asilimia 6 kwa huduma"], ["Adhabu ni TZS 500,000 kwa mwezi"]
    assert S.mechanical("Ni asilimia 6 kwa huduma", "kiwango cha huduma?", exp, oth) is None
    assert S.mechanical("Adhabu ni TZS 500,000 kwa mwezi", "kiwango cha huduma?", exp, oth) == "wrong_number"
    assert S.mechanical("Adhabu ya kuchelewa kwa mwezi hulipwa", "kiwango cha huduma?", ["Kiwango cha huduma ni kimoja"], ["Adhabu ya kuchelewa kwa mwezi hulipwa"]) == "echo_nonanswering"


def test_undersabstain_subtypes_are_planted_and_the_counts_are_pinned():
    import s19_undersabstain_subtypes as U
    facts = ["Likizo ya baba ni siku 3 zenye malipo ukichukua ndani ya siku 7 tangu mtoto azaliwe."]
    assert U.subtype("Likizo ya baba ni siku 3 zenye malipo", facts, "q", True) == "copy_verbatim"
    assert U.subtype("Likizo ya baba zenye malipo ukichukua ndani tangu mtoto azaliwe siku", facts, "q", False) == "echo_nonanswering_fact"
    assert U.subtype("Adhabu ni TZS 999,999 kila mwezi", facts, "q", False) == "wrong_number"
    assert U.subtype("Kampuni inatakiwa nyingi zaidi utaratibu soko huu vyote", facts, "q", False) == "other"
    out = json.load(open(os.path.join(D, "s19_undersabstain_subtypes_out.json"), encoding="utf-8"))
    assert out["n"] == 81 and out["counts"] == {"copy_verbatim": 56, "echo_nonanswering_fact": 23, "other": 2} and out["other_share"] == 0.0247 and out["other_ids"] == ["q18_10976", "q19_02861"]
