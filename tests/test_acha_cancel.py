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
        core.apply_decision(review["r1"], "send", reviewer="255700000007", reviewer_name="x")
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


# ---------------------------------------------------------------- the ACHA RACE (founder, 2026-12-06): compare the ACHA time with the arrival of the question being answered
def test_acha_after_question_is_strictly_later_and_an_unknown_is_never_a_cancellation():
    f = core.acha_after_question
    assert f("2026-12-06T10:00:00+00:00", "2026-12-06T10:05:00+00:00") is True          # question, then ACHA
    assert f("2026-12-06T10:05:00+00:00", "2026-12-06T10:00:00+00:00") is False         # ACHA, then a new question: answered (the restart promise)
    assert f("2026-12-06T10:00:00+00:00", "2026-12-06T10:00:00+00:00") is False         # same second: not later
    assert f("2026-12-06T10:00:00", "2026-12-06T10:05:00+00:00") is True                # a naive time is read as UTC
    for bad in (None, "", "garbage"):
        assert f(bad, "2026-12-06T10:05:00+00:00") is False and f("2026-12-06T10:00:00+00:00", bad) is False


def _guard_namespace(review, acha_ts):
    """The REAL source of _acha_after and _cancelled_now, compiled against fake stores (modal cannot be imported here)."""
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    ns = {"REVIEW_QUEUE": review, "ACHA_TS": acha_ts, "_core": lambda: core,
          "_settings": lambda: type("S", (), {"sender_salt": "salt"})(),
          "_sender_key": lambda s, st: core.sender_ids(s, st.sender_salt)[0]}
    for name in ("_acha_after", "_cancelled_now"):
        exec(compile(ast.Module(body=[_fn(src, name)], type_ignores=[]), "modal_whatsapp.py", "exec"), ns)
    return ns


def _item(rid, who, arrived):
    return {"review_id": rid, "status": "pending", "sender_hash": who, "sender": None, "question_arrived_at": arrived, "held_at": "2026-12-06T10:09:00+00:00"}


def test_question_then_acha_then_draft_stored_late_is_never_sent():
    review = {"r1": _item("r1", A, "2026-12-06T10:00:00+00:00")}
    ns = _guard_namespace(review, {A: "2026-12-06T10:05:00+00:00"})
    assert ns["_cancelled_now"]("r1") is True
    assert review["r1"]["status"] == "cancelled" and review["r1"]["cancel_reason"] == "acha_after_question" and review["r1"]["cancelled_from"] == "pending"


def test_acha_then_a_new_question_is_answered_normally():
    review = {"r2": _item("r2", A, "2026-12-06T10:05:00+00:00")}
    ns = _guard_namespace(review, {A: "2026-12-06T10:00:00+00:00"})
    assert ns["_cancelled_now"]("r2") is False and review["r2"]["status"] == "pending"


def test_another_senders_answer_is_unaffected_by_this_senders_acha():
    review = {"rb": _item("rb", B, "2026-12-06T10:00:00+00:00")}
    ns = _guard_namespace(review, {A: "2026-12-06T10:05:00+00:00"})
    assert ns["_cancelled_now"]("rb") is False and review["rb"]["status"] == "pending"


def test_the_latest_acha_is_the_one_compared():
    review = {"r3": _item("r3", A, "2026-12-06T10:03:00+00:00")}
    assert _guard_namespace(review, {A: "2026-12-06T10:02:00+00:00"})["_cancelled_now"]("r3") is False     # the only ACHA is older than the question
    assert _guard_namespace(review, {A: "2026-12-06T10:08:00+00:00"})["_cancelled_now"]("r3") is True      # a later ACHA overwrote it


def test_an_unreadable_acha_store_is_not_a_cancellation():
    class Broken(dict):
        def get(self, *a):
            raise RuntimeError("down")
    review = {"r4": _item("r4", A, "2026-12-06T10:00:00+00:00")}
    assert _guard_namespace(review, Broken())["_cancelled_now"]("r4") is False and review["r4"]["status"] == "pending"


def test_wiring_the_hold_stores_a_late_draft_cancelled_and_acha_ts_is_touched_only_where_intended():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    hold = ast.get_source_segment(src, _fn(src, "_hold_for_review"))
    assert hold.index("_acha_after(item)") < hold.index('REVIEW_QUEUE[item["review_id"]] = item'), "the hold checks ACHA before it stores a pending draft"
    # the question's ARRIVAL is passed by the webhook, not the time the job started
    assert "arrived_at=" in ast.get_source_segment(src, _fn(src, "webhook"))
    users = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and "ACHA_TS" in (ast.get_source_segment(src, n) or ""):
            users.add(n.name)
    assert {"opt_out_request", "_acha_after"} <= users and users <= {"opt_out_request", "_acha_after", "_cancelled_now", "_hold_for_review", "answer_and_send"}, users
