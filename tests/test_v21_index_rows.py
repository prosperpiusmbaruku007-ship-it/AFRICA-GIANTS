# -*- coding: utf-8 -*-
"""v21 index rows: the 13 approved G1 facts are carried forward only while their text AND asking wordings are byte for byte what the founder approved. Offline; needs no cached source."""
import copy
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_g1_facts as g1        # noqa: E402
import v21_index_rows as ir      # noqa: E402

FACTS = json.load(io.open(ir.FACTS, encoding="utf-8"))["facts"]
PINS = json.load(io.open(ir.APPROVALS, encoding="utf-8"))[ir.BATCH]


def test_the_committed_file_is_what_the_approvals_say():
    d = ir.build()
    assert io.open(ir.OUT, encoding="utf-8").read() == ir.dump(d)
    assert len(d["new_rows"]) == 13 and list(d["new_rows"]) == list(FACTS)


@pytest.mark.parametrize("field, needle", [("text", "text moved"), ("aliases", "wordings moved")])
def test_an_edit_after_approval_is_refused(field, needle):
    bad = copy.deepcopy(FACTS)
    f = bad["vat_output_tax_meaning"]
    f[field] = f[field] + "." if field == "text" else f[field] + ["jaribio"]
    with pytest.raises(ValueError, match="vat_output_tax_meaning.*" + needle):
        ir.build(bad, PINS)


def test_an_unapproved_or_missing_fact_is_refused():
    more = dict(FACTS, new_fact=FACTS["vat_output_tax_meaning"])
    with pytest.raises(ValueError, match="new_fact"):
        ir.build(more, PINS)
    pins = copy.deepcopy(PINS)
    pins["vat_output_tax_meaning"]["by"] = "assistant"
    with pytest.raises(ValueError, match="no founder approval"):
        ir.build(FACTS, pins)


def test_the_three_founder_edits_are_in_the_text():
    t = {k: v["text"] for k, v in FACTS.items()}
    assert "? Sheria inaipa TRA njia hizi: " in t["efd_how_tra_finds_non_issuers"]
    assert "free search" not in t["brela_search_name_before_registering"].lower() and "bila malipo" not in t["brela_search_name_before_registering"]
    legal = t["gn605a_underpayment_legal_consequences"]
    assert "kifungo cha miezi 6" in legal and "hadi miezi 6" not in legal
    edited = {k for k, v in FACTS.items() if "founder_edit" in v}
    assert edited == {"efd_how_tra_finds_non_issuers", "brela_search_name_before_registering", "gn605a_underpayment_legal_consequences"}
    assert all(FACTS[k]["founder_edit"]["text_before"] != t[k] for k in edited)


def test_every_verdict_is_recorded_and_the_sheet_shows_it():
    assert all(f["verdict"]["date"] == "2026-12-28" and "founder" in f["verdict"]["by"] for f in FACTS.values())
    doc = json.load(io.open(ir.FACTS, encoding="utf-8"))
    sheet = io.open(g1.SHEET, encoding="utf-8").read()
    assert sheet == g1.render_sheet(doc)
    assert "______" not in sheet and sheet.count("**VERDICT:** ") == 13
    for f in doc["facts"].values():
        del f["verdict"]
    assert "**VERDICT:** ______" in g1.render_sheet(doc)          # an unread sheet still shows empty verdicts


def test_no_new_key_is_already_served_or_locked():
    locked = json.load(io.open(os.path.join(REPO, "scripts", "locked_facts.json"), encoding="utf-8"))
    assert not set(FACTS) & set(locked)


def test_main_refuses_without_the_g0_signature(monkeypatch, tmp_path):
    import v21_g0
    monkeypatch.setattr(v21_g0, "SIGNOFF", str(tmp_path / "absent.json"))
    with pytest.raises(SystemExit) as e:
        ir.main(["--check"])
    assert e.value.code == 1
