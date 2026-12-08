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
    assert SR.usable("k", {"q": "PAYE ya mshahara wa laki nne ni ngapi?", "ask": "R", "reg": "everyday"}, st) == ""            # control: the user's own figure is fine
    assert SR.usable("k", {"q": "Mabano ya pili ya PAYE ni kati ya 270,001 na 520,000?", "ask": "R", "reg": "everyday"}, st).startswith("copies_answer")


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
    keys_with_rows = {x for r in rows for x in r["source"].split("+")}      # two-part rows (growth pass, 2026-12-07) name two sources joined by +
    assert keys_with_rows == {"ap:" + k for k in SR.approved_statements() if SR.authored().get(k)}
    B.ROWS.clear()


import re as _re
_WH = _re.compile(r"\b(?:nini|lini|gani|\w*ngapi|vipi|wapi|nani|kiasi|ipi|zipi|yapi|upi|lipi|kipi|when|what|how|which|who|where|much|many|why|kwanini|mangapi|ngap|gan|nan|wap|\w+je|\bau\b|list|orodha|ngazi|tofauti)\b", _re.I)
_POLAR_EN = _re.compile(r"^(can|do|does|is|are|will|should|must)\b", _re.I)
POLAR_ALLOWED_WITHOUT_LEAD = {("nssf_retirement_age", "fragment")}      # 'pensheni NSSF umri?' is a fragment about an age, not a yes/no


def test_every_yes_no_question_carries_a_lead():
    """Advisor 2026-12-06: every yes/no question carries the Ndiyo./Hapana. lead. A question that ends in '?' and has no question word is treated as yes/no; the only exceptions are listed."""
    bad = [(k, q["reg"], q["q"]) for k, qs in SR.authored().items() for q in qs
           if not q.get("lead") and q["q"].rstrip().endswith("?") and (not _WH.search(q["q"]) or _POLAR_EN.match(q["q"])) and (k, q["reg"]) not in POLAR_ALLOWED_WITHOUT_LEAD]
    assert not bad, bad[:5]


def test_the_audit_is_not_inert():                               # planted: a yes/no with no lead must be caught by the same predicate
    q = "nikipinga makadirio ya TRA, lazima nilipe kitu kwanza?"
    assert q.rstrip().endswith("?") and not _WH.search(q)


def test_every_led_answer_starts_with_its_lead_and_follows_with_a_sentence_of_the_statement():
    import build_dataset as B
    B.ROWS.clear()
    SR.generate(B)
    rows = [r for r in B.ROWS if r.get("origin") == "approved_statement" and r.get("polar_lead")]
    assert len(rows) >= 60
    for r in rows:
        assert r["answer"].startswith(r["polar_lead"] + " "), r["question"]
        sents = B.sentences(B.SOURCES[r["source"]]["text"])
        rest = B.sentences(r["answer"][len(r["polar_lead"]) + 1:])                                                                  # one sentence, or two when the figure rule added the sentence carrying the figure
        allowed = set(sents) | {SR.SELF_CONTAINED.get(x) for x in sents}                                                          # or the founder-given self-contained form of a dependent sentence
        assert rest and all(x in allowed for x in rest), r["question"]
    B.ROWS.clear()


def test_the_agricultural_amt_question_leads_hapana_then_the_exemption_sentence():
    import build_dataset as B
    B.ROWS.clear()
    SR.generate(B)
    r = [x for x in B.ROWS if x.get("origin") == "approved_statement" and x["question"].startswith("kampuni yetu ya kilimo")]
    assert r, "the agricultural AMT question is missing"
    assert r[0]["answer"].startswith("Hapana. Haitumiki kwa kampuni za kilimo"), r[0]["answer"]
    B.ROWS.clear()


def test_mtaani_rows_carry_no_kenyan_marker_and_the_check_is_not_inert():
    import sw_quality as SQ
    assert SQ.kenyan_markers("msee PAYE ikilala eh?")                                    # planted: the advisor's own examples
    assert not SQ.kenyan_markers("oya braza, PAYE nikichelewa TRA wananipiga faini ngapi?")
    for k, qs in SR.authored().items():
        for q in qs:
            if q["reg"] == "mtaani":
                assert not SQ.kenyan_markers(q["q"]), q["q"]
