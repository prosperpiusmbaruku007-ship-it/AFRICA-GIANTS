"""Multi-part authored questions (founder, 2026-12-08, sample row q17_05206): every question the detector nominates is adjudicated; every `uncovered` one gets S1 in its answer row."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import multipart as MP  # noqa: E402
import statement_rows as SR  # noqa: E402


def test_every_nominated_authored_question_is_adjudicated():
    st, au = SR.approved_statements(), SR.authored()
    missing = [(k, q["q"]) for k, qs in au.items() if k in st for q in qs if not SR.usable(k, q, st[k]) and MP.looks_multipart(q["q"]) and not MP.adjudicated(k, q["q"])]
    assert not missing, missing[:5]


def test_the_detector_nominates_the_founders_row_and_the_registry_holds_it_uncovered():
    q = "nimechelewa kulipa NSSF mwezi huu, nitaadhibiwa vipi na naweza kulipa polepole?"
    assert MP.looks_multipart(q) and MP.uncovered_part("nssf_penalty", q) == "kulipa kwa awamu"


def _bank_answer_items():
    import phrase_banks as PB
    out = []
    for _f, data, _aw in PB.approved_answer_banks():
        for _b, bank in data["banks"].items():
            if bank.get("mode") == "answer":
                out += [(it["fact"], it["t"]) for it in bank.get("items", []) if it.get("fact") and "t" in it]
    return out


def test_a_registered_question_exists_in_the_authored_files_or_a_bank_and_is_not_both_covered_and_uncovered():
    reg, au = MP.registry(), SR.authored()
    bank = set(_bank_answer_items())
    for k, d in reg["uncovered"].items():
        for q in d:
            assert any(x["q"] == q for x in au.get(k, [])) or (k, q) in bank, (k, q)
            assert q not in reg["covered"].get(k, [])


def test_every_nominated_bank_answer_item_is_adjudicated():
    """2026-12-08 (founder, sample row q17_16125, a phrase-bank question): the bank answer-mode items are held to the same rule as the authored questions."""
    missing = [(k, t) for k, t in _bank_answer_items() if MP.looks_multipart(t) and not MP.adjudicated(k, t)]
    assert not missing, missing[:5]


def test_the_widened_detector_nominates_the_second_part_without_a_question_mark_and_the_row_gets_s1():
    q = "Ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani?"
    assert MP.looks_multipart(q) and MP.looks_multipart("dada, ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani?")
    assert not MP.looks_multipart("Kiwango cha SDL ni asilimia ngapi?")                                      # a single question is not nominated
    assert MP.uncovered_part("wcf_new_employer_registration", q) == "mahali ofisi ya WCF ilipo"
    assert MP.uncovered_part_in_text("wcf_new_employer_registration", "dada, ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani?") == "mahali ofisi ya WCF ilipo"
    import audit_dataset as AD
    row = {"kind": "answer", "covers": True, "template": "bank3:AN06_x:3:1", "source": "ap:wcf_new_employer_registration", "question": "dada, ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani?",
           "answer": "Mwajiri mpya anajisajili WCF ndani ya siku 30 za kalenda tangu amwajiri mfanyakazi wake wa kwanza, kwa Fomu WCR-1."}
    assert AD.a7(row)                                                                                         # without S1: caught
    assert not AD.a7(dict(row, answer=row["answer"] + " Sina taarifa kuhusu mahali ofisi ya WCF ilipo."))   # with S1: quiet


def test_the_audit_rule_fires_without_s1_and_is_quiet_with_it():
    import audit_dataset as AD
    bad, good = AD.plant(None)
    assert bad["A7_multipart_uncovered_has_s1"] is True and good["A7_multipart_uncovered_has_s1"] is True


def test_no_s1_part_carries_history_words_or_a_year():
    """2026-12-08: parts such as 'kiwango cha zamani' or 'faini ya mwaka 2023' made the builder drop 12 rows (no-history rule) and fail A1 (a year not in the facts) on 14 more. A part names the thing, never its date or its age."""
    import re
    bad = [(k, v) for k, d in MP.registry()["uncovered"].items() for v in d.values() if re.search(r"zamani|ilikuwa|\b(?:19|20)\d\d\b", v)]
    assert not bad, bad
