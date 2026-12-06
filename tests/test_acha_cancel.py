# -*- coding: utf-8 -*-
"""ACHA CANCELS THEIR PENDING ANSWERS (founder, 2026-12-06). Planted both ways (R26): the sender's answers in review and in the outbox are cancelled and never sent; a DIFFERENT sender's are untouched;
a delivered answer is left alone; every send path re-reads the item right before sending."""
import ast
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "chike-whatsapp"))
import handler_core as core  # noqa: E402

A, B = "a" * 12, "b" * 12
NUM_A, NUM_B = "255700000001@s.whatsapp.net", "255700000002@s.whatsapp.net"
NOW = "2026-12-06T10:00:00+00:00"


def _stores():
    review = {
        "r1": {"review_id": "r1", "status": "pending", "sender_hash": A, "sender": NUM_A},
        "r2": {"review_id": "r2", "status": "sent", "send_ok": None, "sender_hash": A, "sender": NUM_A},                 # decided, send not yet done
        "r3": {"review_id": "r3", "status": "edited", "send_ok": False, "sender_hash": A, "sender": NUM_A},              # failed, queued for retry
        "r4": {"review_id": "r4", "status": "sent", "send_ok": True, "sender_hash": A, "sender": NUM_A},                 # DELIVERED: history, not cancelled
        "r5": {"review_id": "r5", "status": "withheld", "sender_hash": A, "sender": NUM_A},
        "rb": {"review_id": "rb", "status": "pending", "sender_hash": B, "sender": NUM_B},                                # someone else
    }
    outbox = {
        "r3": core.outbox_entry("r3", "review", NUM_A, "answer", 1000.0, "ceiling", review_id="r3", sender_hash=A),
        "rb": core.outbox_entry("rb", "review", NUM_B, "answer", 1000.0, "ceiling", review_id="rb", sender_hash=B),
        "claim:r3:0": 1000.0,
    }
    return review, outbox


def test_acha_cancels_every_undelivered_answer_of_the_sender_and_only_theirs():
    review, outbox = _stores()
    out = core.cancel_pending_for_sender(review, outbox, {A}, "255700000001", NOW)
    assert out == {"review_cancelled": 3, "outbox_cancelled": 1}
    for rid in ("r1", "r2", "r3"):
        assert review[rid]["status"] == "cancelled" and review[rid]["cancel_reason"] == "sender_opt_out" and review[rid]["cancelled_from"]
    assert review["r4"]["status"] == "sent" and review["r5"]["status"] == "withheld"      # delivered / already withheld: untouched
    assert review["rb"]["status"] == "pending", "a DIFFERENT sender's pending answer is unaffected"
    assert outbox["r3"]["cancelled"] == "sender_opt_out" and not outbox["rb"].get("cancelled")
    assert core.outbox_state(outbox["r3"], 1001.0) == "cancelled"
    assert core.outbox_state(outbox["rb"], 10**9) != "cancelled"


def test_the_positive_control_the_other_sender_IS_cancelled_when_it_is_the_one_who_writes_ACHA():
    review, outbox = _stores()
    out = core.cancel_pending_for_sender(review, outbox, {B}, "255700000002", NOW)
    assert out == {"review_cancelled": 1, "outbox_cancelled": 1} and review["rb"]["status"] == "cancelled" and review["r1"]["status"] == "pending"


def test_a_cancelled_draft_cannot_be_decided_or_auto_sent():
    review, outbox = _stores()
    core.cancel_pending_for_sender(review, outbox, {A}, "255700000001", NOW)
    assert core.autosend_verdict(review["r1"], enabled=True)[0] == "never"
    try:
        core.apply_decision(review["r1"], "send", reviewer="255700000009", reviewer_name="x")
    except ValueError as e:
        assert "cancelled" in str(e)
    else:
        raise AssertionError("a cancelled draft was decided")


def test_it_is_idempotent_and_never_matches_on_a_short_or_missing_identity():
    review, outbox = _stores()
    core.cancel_pending_for_sender(review, outbox, {A}, "255700000001", NOW)
    assert core.cancel_pending_for_sender(review, outbox, {A}, "255700000001", NOW) == {"review_cancelled": 0, "outbox_cancelled": 0}
    review, outbox = _stores()
    assert core.cancel_pending_for_sender(review, outbox, set(), "123", NOW) == {"review_cancelled": 0, "outbox_cancelled": 0}
    assert review["r1"]["status"] == "pending"


def test_matches_by_phone_digits_when_the_hash_is_missing_from_the_item():
    review, outbox = _stores()
    review["r1"].pop("sender_hash")
    out = core.cancel_pending_for_sender(review, outbox, set(), "0700000001", NOW)           # local form of the same number
    assert out["review_cancelled"] >= 1 and review["r1"]["status"] == "cancelled" and review["rb"]["status"] == "pending"


def _fn(src, name):
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return n
    raise AssertionError(name)


def test_every_path_that_sends_an_in_flight_answer_re_reads_the_item_right_before_the_send():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    for name in ("_decide_and_send", "_do_auto_send", "_do_holding_notice", "_outbox_sweep"):
        node = _fn(src, name)
        guard, send = None, None
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                if n.func.id == "_cancelled_now":
                    guard = n.lineno if guard is None else min(guard, n.lineno)
                if n.func.id == "_send_once":
                    send = n.lineno if send is None else min(send, n.lineno)
        assert guard is not None and send is not None and guard < send, f"{name}: no ACHA re-read before the send"


def test_opt_out_request_cancels_before_it_sends_the_confirmation_and_the_confirmation_is_the_only_send():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    node = _fn(src, "opt_out_request")
    cancel = [n.lineno for n in ast.walk(node) if isinstance(n, ast.Attribute) and n.attr == "cancel_pending_for_sender"]
    send = [n.lineno for n in ast.walk(node) if isinstance(n, ast.Attribute) and n.attr == "send_with_retry"]
    assert cancel and send and len(send) == 1 and cancel[0] < send[0]


def test_the_outbox_sweep_drops_a_cancelled_entry_without_sending():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    seg = ast.get_source_segment(src, _fn(src, "_outbox_sweep"))
    assert 'st == "cancelled"' in seg and seg.index('st == "cancelled"') < seg.index("_send_once(")
