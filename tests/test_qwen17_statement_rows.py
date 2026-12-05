"""The approved-statement loader (2026-12-05): pinned text only. A voided, edited, expired or never-approved statement produces NO rows; a question that copies the statement is not used;
rows are only built for approved facts that have authored questions. Each limb has a positive control."""
import datetime
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts", "qwen17"))
import answer_statements as AS  # noqa: E402
import statement_rows as SR  # noqa: E402


def test_the_loader_sees_exactly_the_approved_set():
    assert set(SR.approved_statements()) == AS.approved_keys()
    assert len(AS.approved_keys()) >= 67


def test_an_edited_statement_produces_no_source(monkeypatch):
    key = "sdl_payment_deadline"
    assert key in SR.approved_statements()                                       # positive control: it is approved as written
    b = dict(AS.BATCH_02)
    b[key] = ("SDL inalipwa ifikapo siku ya 8 ya mwezi unaofuata.", "")           # edited after approval: the pinned sha256 no longer matches
    monkeypatch.setattr(AS, "BATCH_02", b)
    assert key not in SR.approved_statements()
    assert "ap:" + key not in SR.approved_sources(lambda k: "sdl")


def test_an_unapproved_statement_produces_no_source():
    for b in (AS.BATCH_01, AS.BATCH_02):
        for k, it in b.items():
            if AS.approval_state("01" if b is AS.BATCH_01 else "02", k, AS.parts(it)[0]) != "APPROVED":
                assert k not in SR.approved_statements()


def test_an_expired_high_churn_approval_produces_no_rows(monkeypatch):
    key = "company_name_change_fee"
    st = AS.parts(AS.BATCH_02[key])[0]
    recs = {"02": {key: {"by": "founder", "date": "2026-12-05", "number": 1, "text_sha256": AS.sha(st)}}}
    monkeypatch.setattr(AS, "approvals", lambda: recs)
    assert AS.approval_state("02", key, st, today=datetime.date(2026, 12, 20)) == "APPROVED"          # control: inside the 30 days
    assert AS.approval_state("02", key, st, today=datetime.date(2027, 2, 1)).startswith("EXPIRED")


def test_a_question_that_copies_the_answer_is_not_used():
    st = AS.parts(AS.BATCH_01["paye_band_2_rate"])[0]
    assert SR.usable("k", {"q": "PAYE ya mshahara wa laki nne ni ngapi?", "ask": "R"}, st) == ""            # control: the user's own figure is fine
    assert SR.usable("k", {"q": "Mabano ya pili ya PAYE ni kati ya 270,001 na 520,000?", "ask": "R"}, st).startswith("copies_answer")


def test_authored_file_is_wellformed_and_every_question_is_usable_or_listed():
    cov = SR.coverage()
    assert cov["approved"] >= 67
    assert not cov["authored_for_unapproved"], cov["authored_for_unapproved"]    # authored questions for a fact with no current approval would be dead weight
    assert not cov["rejected"], cov["rejected"][:5]


def test_every_approved_fact_has_authored_questions_in_each_register_group():
    auth = SR.authored()
    for k in SR.approved_statements():
        regs = {q.get("reg", "everyday") for q in auth.get(k, [])}
        assert len(auth.get(k, [])) >= 6, (k, len(auth.get(k, [])))
        assert "formal" in regs and ("rural" in regs or "everyday" in regs), (k, regs)


def test_the_builder_adds_approved_statement_rows_of_all_three_types():
    import build_dataset as B
    B.ROWS.clear()
    SR.generate(B)
    rows = [r for r in B.ROWS if r.get("origin") == "approved_statement"]
    assert rows
    kinds = {(r["rule_id"], r["covers"]) for r in rows}
    assert ("AN01", True) in kinds and ("H02", True) in kinds and ("H01", False) in kinds
    for r in rows:
        assert not B.check_row(dict(r, id="t")), (r["question"], B.check_row(dict(r, id="t")))
    keys_with_rows = {r["source"] for r in rows}
    assert keys_with_rows == {"ap:" + k for k in SR.approved_statements() if SR.authored().get(k)}
    B.ROWS.clear()
