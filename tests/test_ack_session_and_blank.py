"""2026-12-02 (founder, F and G).
F  The test phone was sent 20 messages in 8 minutes (an ack AND an answer for every held question) and hit the per-recipient ceiling. Now: at most ONE ack per 30-minute conversation, only if no reply has
   reached the participant within the threshold (~60 s), and the second sentence is gone.
G  A blank model draft is never held or sent: it becomes the standard FALLBACK and is logged (`no_reply_field`). Found live: the domestic-workers SDL question returned '' with two model calls."""
import asyncio
import importlib.util
import os

import pytest

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_ack_blank", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)


def _settings(**kw):
    base = dict(slow_ack_after_s=0.05, model_timeout_s=5, supervised_model_timeout_s=5, supervised=True, instant_clarify=False)
    base.update(kw)
    return hc.Settings(**base)


class R:
    def __init__(self):
        self.sent, self.held = [], []

    async def send(self, to, text):
        self.sent.append(text)
        return True, None

    async def hold(self, to, text, row):
        self.held.append(text)
        return True, None


def _run(c):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(c)
    finally:
        loop.close()


async def _fast(_m):
    return {"reply": "JIBU", "path": "fact", "model_calls": 1, "guards": []}


def _deliver(r, ask=_fast, **kw):
    return _run(hc.deliver("255700000001", "swali", ask, r.send, _settings(), hold_reply=r.hold, **kw))


# --- F ----------------------------------------------------------------------------------------------------------------------------------------------

def test_the_ack_is_one_short_sentence():
    assert hc.ACK_TEXT == "Nimepata swali lako 🙏" and "Jibu linaandaliwa" not in hc.ACK_TEXT and hc.ACK_TEXT.count(".") == 0
    assert hc.ACK_SESSION_S == 1800 and hc.Settings.slow_ack_after_s == 60.0


def test_a_held_question_is_acked_once_after_the_threshold_when_nothing_reached_the_user():
    r = R()
    claims = []
    row = _deliver(r, ack_claim=lambda s: claims.append(s) or True, reply_reached=None)
    assert r.held == ["JIBU"] and r.sent == [hc.ACK_TEXT] and row["acks_sent"] == 1 and len(claims) == 1


def test_no_second_ack_inside_the_same_conversation():
    r = R()
    row = _deliver(r, ack_claim=lambda s: False)
    assert r.held == ["JIBU"] and r.sent == [] and row["acks_sent"] == 0, "the session already had its ack"


def test_no_ack_when_the_reviewer_answer_already_reached_the_participant():
    r = R()

    async def reached(_row):
        return True
    row = _deliver(r, ack_claim=lambda s: True, reply_reached=reached)
    assert r.sent == [] and row["acks_sent"] == 0


def test_a_reached_check_that_raises_does_not_silence_the_ack_or_crash_the_handler():
    r = R()

    async def boom(_row):
        raise RuntimeError("store down")
    row = _deliver(r, ack_claim=lambda s: True, reply_reached=boom)
    assert r.sent == [hc.ACK_TEXT] and row["acks_sent"] == 1


def test_the_ack_waits_out_the_threshold_it_is_not_immediate():
    import time
    r = R()
    t0 = time.monotonic()
    _run(hc.deliver("255700000001", "swali", _fast, r.send, _settings(slow_ack_after_s=0.4), hold_reply=r.hold, ack_claim=lambda s: True))
    assert time.monotonic() - t0 >= 0.35, "the participant must have heard nothing for the whole threshold before an ack"


def test_a_slow_model_gets_the_ladder_ack_once_and_claims_once():
    r = R()
    claims = []

    async def slow(_m):
        await asyncio.sleep(0.2)
        return {"reply": "JIBU"}
    row = _run(hc.deliver("255700000001", "swali", slow, r.send, _settings(slow_ack_after_s=0.05), hold_reply=r.hold, ack_claim=lambda s: claims.append(1) or True))
    assert r.sent == [hc.ACK_TEXT] and row["acks_sent"] == 1 and len(claims) == 1, "ladder ack and held ack must never both go"


def test_the_kill_switch_still_disables_the_ack():
    r = R()
    row = _run(hc.deliver("255700000001", "swali", _fast, r.send, _settings(slow_ack_after_s=0), hold_reply=r.hold, ack_claim=lambda s: True))
    assert r.sent == [] and row["acks_sent"] == 0


def test_an_instant_answer_is_never_acked():
    r = R()
    good = {"reply": hc.SDL_COUNT_ASK, "path": "engine:sdl:ask", "model_calls": 0, "guards": []}

    async def ask(_m):
        return good
    row = _run(hc.deliver("255700000001", "swali", ask, r.send, _settings(instant_clarify=True), hold_reply=r.hold, ack_claim=lambda s: True))
    assert r.sent == [hc.SDL_COUNT_ASK] and row["acks_sent"] == 0


def test_the_wiring_passes_both_callbacks_and_the_store_is_futa_covered():
    import ast
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src = open(os.path.join(root, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    seg = ast.get_source_segment(src, next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.AsyncFunctionDef) and n.name == "answer_and_send"))
    assert "ack_claim=None if retry_of else _ack_claim" in seg and "reply_reached=_reply_reached" in seg
    assert "core.ACK_SESSION_S" in seg and "ACK_SESSIONS.put" in seg


# --- G ----------------------------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text", ["", "   ", "\n\n", "​", "​‍﻿", ".", "...", "?!", "— —", None, " ⁠"])
def test_blank_replies(text):
    assert hc.is_blank_reply(text) is True


@pytest.mark.parametrize("text", ["Hapana.", "6", "Ndiyo", "SDL", "TZS 0", "sawa 👍"])
def test_real_replies_are_not_blank(text):
    assert hc.is_blank_reply(text) is False


@pytest.mark.parametrize("result", [{"reply": ""}, {"reply": "   "}, {"reply": "​"}, {"reply": "."}, {"reply": None}, {}, "x"])
def test_a_blank_model_result_becomes_a_logged_error_never_a_reply(result):
    reply, err, _ = hc.extract_reply(result)
    assert reply is None and err in ("no_reply_field", "bad_response")


def test_a_blank_draft_is_replaced_by_the_standard_fallback_logged_and_never_held_blank():
    async def blank(_m):
        return {"reply": "​", "path": "fact", "model_calls": 2}
    r = R()
    row = _run(hc.deliver("255700000001", "swali", blank, r.send, _settings(), hold_reply=r.hold))
    assert r.held == [hc.FALLBACK], "the held draft is the standard fallback, never blank"
    assert row["fallback"] is True and row["error_class"] == "no_reply_field" and row["reply"] == hc.FALLBACK
    assert not any(h.strip() == "" for h in r.held + r.sent)


def test_unsupervised_a_blank_is_sent_as_the_fallback_not_as_nothing():
    async def blank(_m):
        return {"reply": ""}
    r = R()
    row = _run(hc.deliver("255700000001", "swali", blank, r.send, _settings(supervised=False), hold_reply=None))
    assert [t for t in r.sent if t != hc.ACK_TEXT] == [hc.FALLBACK] and row["error_class"] == "no_reply_field"
