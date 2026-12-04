"""THE ACK/REPLY RACE (founder, 2026-12-04; R45). Live at 12:43 EAT: the reviewer approved a held answer at 09:43:22, its send ran for 10.1 s, and the 60 s ack timer woke at ~09:43:26 INSIDE that send. The old
`reply_reached` only sees a reply whose send has RETURNED, so it said "not reached" and the ack "Nimepata swali lako" went out after the answer.

Rule: an ack is never sent once the reply for that message is sent or being sent. Enforced by ONE atomic arbiter (a put-if-absent on the review id) that BOTH the ack and the answer send claim: whoever claims first
wins. If the reply wins, no ack; if the ack wins, the reply waits for it, so the order is always ack, then answer. Real `handler_core.deliver` + the real `modal_whatsapp._claim_reply_slot`, concurrent, with
timings that put the reply exactly at the ack threshold. Planted by scratch/plants_ack_race.py."""
import asyncio
import importlib.util
import os
import random
import sys
import types

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.dirname(__file__))
_s = importlib.util.spec_from_file_location("hc_ack_race", os.path.join(ROOT, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

WA = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
ACK, ANSWER = hc.ACK_TEXT, "JIBU-LA-MKAGUZI"


def _mw(monkeypatch):
    from conftest import isolate_modal_stores
    pkg = types.ModuleType("chike_whatsapp")
    pkg.handler_core = hc
    monkeypatch.setitem(sys.modules, "chike_whatsapp", pkg)
    monkeypatch.setitem(sys.modules, "chike_whatsapp.handler_core", hc)
    spec = importlib.util.spec_from_file_location("chike_mw_ackrace", os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"))
    mw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mw)
    isolate_modal_stores(mw, monkeypatch)
    return mw


def _settings(threshold):
    return hc.Settings(slow_ack_after_s=threshold, model_timeout_s=5, supervised_model_timeout_s=5, supervised=True, instant_clarify=False)


class World:
    """One held draft: `events` is the order in which messages actually STARTED / FINISHED reaching the transport."""

    def __init__(self, mw, rid="rid-1", ack_send_s=0.0):
        self.mw, self.rid, self.ack_send_s, self.events = mw, rid, ack_send_s, []

    async def send(self, to, text):
        self.events.append(("start", text))
        await asyncio.sleep(self.ack_send_s if text == ACK else 0)
        self.events.append(("end", text))
        return True, None

    async def hold(self, to, text, row):
        return True, None

    def gate_pair(self):
        mw, rid = self.mw, self.rid

        async def gate(_row):
            return bool(mw.ACK_RACE.put(rid, "ack", skip_if_exists=True))

        async def done(_row):
            mw.ACK_RACE[rid] = "ack_done"
        return gate, done

    async def reviewer_answer(self, delay, send_s):
        """The reviewer approves at `delay`: claim the reply slot, then the (slow) answer send, exactly as _decide_and_send does."""
        await asyncio.sleep(delay)
        await self.mw._claim_reply_slot(self.rid)
        self.events.append(("start", ANSWER))
        await asyncio.sleep(send_s)
        self.events.append(("end", ANSWER))

    async def run(self, threshold, reply_at, answer_send_s=0.4):
        gate, done = self.gate_pair()

        async def ask(_m):
            return {"reply": "DRAFT", "path": "engine:sdl", "model_calls": 0, "guards": []}

        async def reached(_row):        # the OLD check: only a FINISHED send counts, which is why the race existed
            return any(e == ("end", ANSWER) for e in self.events)
        row, _ = await asyncio.gather(
            hc.deliver("255700000001", "swali", ask, self.send, _settings(threshold), hold_reply=self.hold, ack_claim=lambda s: True, reply_reached=reached, ack_gate=gate, ack_done=done),
            self.reviewer_answer(reply_at, answer_send_s))
        return row


def _run(c):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(c)
    finally:
        loop.close()


def _order(events):
    return [t for k, t in events if k == "start"]


def test_THE_LIVE_CASE_the_answer_send_is_in_flight_when_the_ack_timer_wakes_no_ack(monkeypatch):
    # reviewer approves at 0.15 s, the answer send takes 0.4 s; the ack threshold is 0.3 s, i.e. it wakes INSIDE the send. Exactly the 12:43 shape.
    w = World(_mw(monkeypatch))
    row = _run(w.run(threshold=0.3, reply_at=0.15))
    assert _order(w.events) == [ANSWER], w.events
    assert row["acks_sent"] == 0 and not row.get("ack_sent")


def test_when_the_ack_wins_the_answer_waits_for_it_ack_first_then_answer(monkeypatch):
    # the ack claims at ~0.3 s and its send takes 0.3 s; the reviewer arrives at 0.35 s, inside the ack send. The answer must not start until the ack send has ENDED.
    w = World(_mw(monkeypatch), ack_send_s=0.3)
    row = _run(w.run(threshold=0.3, reply_at=0.35))
    assert _order(w.events) == [ACK, ANSWER], w.events
    assert w.events.index(("end", ACK)) < w.events.index(("start", ANSWER)), "the answer starts only after the ack send finished"
    assert row["acks_sent"] == 1


def test_no_interleaving_over_many_random_offsets_the_ack_never_follows_the_answer(monkeypatch):
    rng = random.Random(7)
    for i in range(40):
        w = World(_mw(monkeypatch), rid=f"rid-{i}", ack_send_s=rng.choice([0.0, 0.02, 0.08]))
        _run(w.run(threshold=0.1, reply_at=rng.uniform(0.0, 0.2), answer_send_s=rng.choice([0.0, 0.05, 0.2])))
        order = _order(w.events)
        assert order.count(ANSWER) == 1, w.events
        assert order in ([ANSWER], [ACK, ANSWER]), (i, w.events)
        if ACK in order:
            assert w.events.index(("end", ACK)) < w.events.index(("start", ANSWER)), (i, w.events)


def test_the_arbiter_is_atomic_exactly_one_claim_wins(monkeypatch):
    mw = _mw(monkeypatch)
    assert mw.ACK_RACE.put("r", "ack", skip_if_exists=True) is True
    assert mw.ACK_RACE.put("r", "reply", skip_if_exists=True) is False
    assert mw.ACK_RACE["r"] == "ack"


def test_an_unreadable_arbiter_suppresses_the_ack_and_never_blocks_the_answer(monkeypatch):
    mw = _mw(monkeypatch)

    class Broken(dict):
        def put(self, *a, **k):
            raise RuntimeError("store down")
    monkeypatch.setattr(mw, "ACK_RACE", Broken())
    w = World(mw)

    async def gate(_row):
        try:
            return bool(mw.ACK_RACE.put(w.rid, "ack", skip_if_exists=True))
        except Exception:
            return False                    # the same fail-closed rule the handler's _ack_gate has (pinned below)

    async def ask(_m):
        return {"reply": "DRAFT", "path": "engine:sdl", "model_calls": 0, "guards": []}
    row = _run(hc.deliver("255700000001", "swali", ask, w.send, _settings(0.05), hold_reply=w.hold, ack_claim=lambda s: True, ack_gate=gate))
    assert w.events == [] and row["acks_sent"] == 0, "fail closed: no ack"
    assert _run(mw._claim_reply_slot("x")) == "arbiter_error", "the reply side reports and moves on"


def test_a_gate_that_raises_inside_deliver_is_a_suppressed_ack_not_a_crash(monkeypatch):
    w = World(_mw(monkeypatch))

    async def boom(_row):
        raise RuntimeError("x")

    async def ask(_m):
        return {"reply": "DRAFT", "path": "engine:sdl", "model_calls": 0, "guards": []}
    row = _run(hc.deliver("255700000001", "swali", ask, w.send, _settings(0.05), hold_reply=w.hold, ack_claim=lambda s: True, ack_gate=boom))
    assert w.events == [] and row["acks_sent"] == 0 and not row.get("fallback")


def test_a_denied_conversation_limiter_still_releases_the_reply_side(monkeypatch):
    mw = _mw(monkeypatch)
    w = World(mw)
    gate, done = w.gate_pair()

    async def ask(_m):
        return {"reply": "DRAFT", "path": "engine:sdl", "model_calls": 0, "guards": []}
    _run(hc.deliver("255700000001", "swali", ask, w.send, _settings(0.05), hold_reply=w.hold, ack_claim=lambda s: False, ack_gate=gate, ack_done=done))
    assert mw.ACK_RACE[w.rid] == "ack_done", "an ack claimed but not sent must not leave the answer waiting"
    assert w.events == []


def test_without_the_gate_the_old_behaviour_is_unchanged_positive_control():
    # proves the tests above fail for the right reason: with no gate, the same live timing DOES send the ack inside the in-flight answer
    w = World.__new__(World)
    w.events, w.ack_send_s, w.rid, w.mw = [], 0.0, "r", None

    async def go():
        async def ask(_m):
            return {"reply": "DRAFT", "path": "engine:sdl", "model_calls": 0, "guards": []}

        async def reached(_row):
            return any(e == ("end", ANSWER) for e in w.events)

        async def answer():
            await asyncio.sleep(0.15)
            w.events.append(("start", ANSWER))
            await asyncio.sleep(0.4)
            w.events.append(("end", ANSWER))
        await asyncio.gather(hc.deliver("255700000001", "swali", ask, w.send, _settings(0.3), hold_reply=w.hold, ack_claim=lambda s: True, reply_reached=reached), answer())
    _run(go())
    assert _order(w.events) == [ANSWER, ACK], "the founder's 12:43 order, reproduced without the arbiter"


# ---- wiring ----
def _fn(name):
    import ast
    return next(n for n in ast.walk(ast.parse(WA)) if isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef)) and n.name == name)


def test_both_answer_sends_claim_the_reply_slot_before_sending():
    import ast
    for name, send_expr in (("_decide_and_send", "existing['sender']"), ("_do_auto_send", "cur['sender']")):
        fn = _fn(name)
        claim = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == "_claim_reply_slot"]
        send = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == "_send_once" and send_expr in ast.unparse(n)]
        assert claim and send and min(claim) < min(send), (name, claim, send)


def test_deliver_is_wired_with_both_arbiter_callbacks_and_not_for_retries_or_checks():
    src = ast_src = WA
    assert "ack_gate=None if (retry_of or check_only) else _ack_gate" in src and "ack_done=None if (retry_of or check_only) else _ack_done" in src


def test_the_ack_gate_fails_closed_and_the_claim_is_put_if_absent():
    import ast
    src = ast.unparse(_fn("answer_and_send"))
    assert "ACK_RACE.put(rid, 'ack', skip_if_exists=True)" in src
    gate = next(n for n in ast.walk(_fn("answer_and_send")) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_ack_gate")
    handler = [h for h in ast.walk(gate) if isinstance(h, ast.ExceptHandler)]
    assert handler and ast.unparse(handler[0].body[0]) == "return False"
    assert "ACK_RACE.put(rid, 'reply', skip_if_exists=True)" in ast.unparse(_fn("_claim_reply_slot"))


def test_no_ack_is_ever_queued_in_the_outbox():
    import re
    kinds = set(re.findall(r'outbox_entry\([^,]+,\s*"([a-z_]+)"', WA))
    assert kinds == {"review", "instant"}, kinds
    assert hc.ACK_TEXT not in WA.replace("hc.ACK_TEXT", ""), "the ack text is not stored anywhere in the front door"
