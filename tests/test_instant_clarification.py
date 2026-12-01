"""2026-12-01 (founder amendment): a closed-table, model-free, guard-free clarification is SENT, not held. Every limb has its own refusal and its own plant.

Founding specimen: live 2026-11-30, "nna wafanyakayi 6 natakiwa kulipa sdl" -> the clarification (model_calls 1: the extractor's model fallback ran) was held, acked, and sat in review."""
import asyncio
import importlib.util
import os

import pytest

from chike import clarification as clar
from chike import answer_trace
from chike.model_abstraction import FakeBackend
from chike.orchestrator import Orchestrator
from chike.rules_engine import rates

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_instant_clar", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

SDL_ASK = clar.applicability_clarification("sdl")


def _settings(**kw):
    base = dict(slow_ack_after_s=5.0, model_timeout_s=5, supervised_model_timeout_s=5, supervised=True)
    base.update(kw)
    return hc.Settings(**base)


class _R:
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


def _deliver(result, **kw):
    r = _R()

    async def ask(_m):
        return result

    row = _run(hc.deliver("255700000001", "swali", ask, r.send, _settings(**kw), hold_reply=r.hold))
    return r, row


GOOD = {"reply": SDL_ASK, "path": "engine:sdl:ask", "model_calls": 0, "guards": []}


# --- parity and the closed table --------------------------------------------------------------------------------------------------------------------

def test_dual_file_table_is_identical_and_states_the_locked_threshold():
    assert hc.INSTANT_CLARIFICATION_TEXTS == clar.INSTANT_CLARIFICATION_TEXTS
    assert f"wafanyakazi {rates.SDL_MIN_EMPLOYEES})" in SDL_ASK, "the only figure is the locked SDL threshold"
    assert hc.SLOT_PAYROLL_AMOUNT == clar.PAYROLL_AMOUNT


# --- the engine really produces a model-free clarification (the premise of the whole amendment) -------------------------------------------------------

def test_sdl_count_clarification_is_model_free_end_to_end():
    fake = FakeBackend(scripted_reply="MODEL TEXT THAT MUST NEVER APPEAR")
    reply = Orchestrator(backend=fake, retriever=lambda q: []).answer("Je, SDL inanihusu?")
    t = answer_trace.trace(reply)
    assert fake.call_count == 0, "the headcount is read deterministically: no model fallback"
    assert t["path"] == "engine:sdl:ask" and t["model_calls"] == 0 and t["guards"] == []
    assert reply.text.strip() == SDL_ASK


def test_a_missed_phrasing_clarifies_instead_of_getting_a_model_guess():
    # the model would happily have said 6; the deterministic parser cannot read this form, so it must ASK
    fake = FakeBackend(scripted_reply='{"employee_count": {"value": 6, "confidence": "high"}}')
    reply = Orchestrator(backend=fake, retriever=lambda q: []).answer("Je, SDL inanihusu? tunaajiri kama sita hivi lakini si wote wa kudumu")
    assert fake.call_count == 0


# --- the verdict: every limb refuses, and the good case passes (R26: positive control) -------------------------------------------------------------------

def test_good_case_is_instant():
    assert hc.instant_clarification_verdict(SDL_ASK, "engine:sdl:ask", 0, [], enabled=True) == (True, "ok")


@pytest.mark.parametrize("reply,path,calls,guards,enabled", [
    (SDL_ASK, "engine:sdl:ask", 0, [], False),                                  # kill switch
    (SDL_ASK + " Kwa kawaida SDL ni 4%.", "engine:sdl:ask", 0, [], True),       # anything appended to the table string
    ("Ili nijue kama SDL inakuhusu, niambie una wafanyakazi wangapi (kizingiti ni wafanyakazi 5).", "engine:sdl:ask", 0, [], True),   # a changed figure
    (SDL_ASK, "engine:sdl:ask+fact", 0, [], True),                              # a multi-part answer
    (SDL_ASK, "fact", 0, [], True),                                             # not a clarification route
    (SDL_ASK, "engine:paye:ask", 0, [], True),
    (SDL_ASK, None, 0, [], True),                                               # path unknown
    (SDL_ASK, "engine:sdl:ask", 1, [], True),                                   # the model ran (the 2026-11-30 case)
    (SDL_ASK, "engine:sdl:ask", None, [], True),                                # count unknown
    (SDL_ASK, "engine:sdl:ask", False, [], True),                               # a bool is not a count
    (SDL_ASK, "engine:sdl:ask", "0", [], True),                                 # a string is not a count
    (SDL_ASK, "engine:sdl:ask", 0, None, True),                                 # guards unknown
    (SDL_ASK, "engine:sdl:ask", 0, ["replaced"], True),                         # a guard fired
    (None, "engine:sdl:ask", 0, [], True),
    (clar.PAYROLL_AMOUNT, "engine:sdl:ask", 0, [], True),                       # a true clarification, but not in the closed table
])
def test_each_limb_refuses(reply, path, calls, guards, enabled):
    assert hc.instant_clarification_verdict(reply, path, calls, guards, enabled)[0] is False


@pytest.mark.parametrize("raw,want", [(None, True), ("", True), ("1", True), ("true", True), ("0", False), ("false", False), ("off", False), ("no", False), ("ture", False), ("enabled", False)])
def test_flag_parses_and_a_typo_fails_closed(raw, want):
    assert hc.parse_instant_clarify(raw) is want


# --- deliver(): sent not held, no ack, logged; everything else still held ---------------------------------------------------------------------------

def test_deliver_sends_instantly_and_does_not_hold_or_ack():
    r, row = _deliver(GOOD)
    assert r.sent == [SDL_ASK] and r.held == [], "sent once, never held, and no ack on top"
    assert row["supervision"] == "instant_clarification" and row["send_ok"] is True and row["acks_sent"] == 0


def test_deliver_still_holds_a_model_path_clarification():
    r, row = _deliver({**GOOD, "model_calls": 1})
    assert r.held == [SDL_ASK] and row["supervision"] == "held", "the 2026-11-30 shape (model_calls 1) stays held"


def test_deliver_still_holds_when_the_kill_switch_is_off():
    r, row = _deliver(GOOD, instant_clarify=False)
    assert r.held == [SDL_ASK] and row["supervision"] == "held"


def test_deliver_still_holds_when_the_result_carries_no_trace_at_all():
    r, row = _deliver({"reply": SDL_ASK})
    assert r.held == [SDL_ASK] and row["supervision"] == "held", "missing path/model_calls/guards = not eligible"


def test_a_fallback_is_never_instant():
    async def boom(_m):
        raise RuntimeError("down")

    r = _R()
    row = _run(hc.deliver("255700000001", "swali", boom, r.send, _settings(), hold_reply=r.hold))
    assert row["supervision"] != "instant_clarification"


# --- the report counts it ----------------------------------------------------------------------------------------------------------------------------------

def test_answer_path_summary_counts_instant_clarifications():
    rows = [{"supervision": "instant_clarification", "answer_trace": hc.answer_trace_record("engine:sdl:ask", 0, [])},
            {"supervision": "held", "answer_trace": hc.answer_trace_record("fact", 1, [])}]
    s = hc.summarize_answer_paths(rows, include_test=True)
    assert s["instant_clarification_sent"] == 1 and s["n"] == 2
