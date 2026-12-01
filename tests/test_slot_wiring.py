"""2026-12-01: the clarification-memory WIRING in chike-whatsapp/modal_whatsapp.py (the pure logic is in test_clarification_slot.py). Structural (AST), because answer_and_send is a Modal function; the
LIVE check is the behavioural proof. Each assertion names a defect it blocks: a slot that is never read, a completed text that never reaches deliver, a slot that FUTA cannot delete."""
import ast
import importlib.util
import os

_P = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "modal_whatsapp.py")
_SRC = open(_P, encoding="utf-8").read()
_TREE = ast.parse(_SRC)


def _fn(name):
    return next(n for n in ast.walk(_TREE) if isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef)) and n.name == name)


def _calls(fn):
    out = []
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            f = n.func
            out.append((f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else None, f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None), n))
    return out


def test_answer_and_send_reads_completes_and_writes_the_slot():
    fn = _fn("answer_and_send")
    names = {(o, a) for o, a, _ in _calls(fn)}
    assert ("CLARIFY_SLOTS", "get") in names and ("CLARIFY_SLOTS", "pop") in names and ("CLARIFY_SLOTS", "put") in names
    assert ("core", "complete_slot") in names and ("core", "make_slot") in names and ("core", "slot_fresh") in names


def test_the_completed_text_is_what_deliver_receives():
    deliver = [c for o, a, c in _calls(_fn("answer_and_send")) if (o, a) == ("core", "deliver")]
    assert len(deliver) == 1
    arg = ast.dump(deliver[0].args[1])
    assert "_completed" in arg, "deliver must be given the COMPLETED question, or the reviewer card and the model see a bare number"


def test_futa_stores_include_the_slot_store():
    spec = importlib.util.spec_from_file_location("mw_slot_wiring", _P)
    mw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mw)
    assert "clarify_slots" in mw._futa_stores()


def test_health_reports_the_parsed_instant_clarify_flag():
    assert '"instant_clarify": _health_instant_clarify()' in _SRC
    spec = importlib.util.spec_from_file_location("mw_slot_wiring2", _P)
    mw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mw)
    h = mw._health_instant_clarify()
    assert h["instant_clarify"] in (True, False, None) and "raw_env" in h


def test_the_clock_starts_at_the_reviewers_send_and_at_an_instant_send():
    # held clarifications are stored undelivered; the reviewer's SEND stamps delivery; an instant send is stored delivered
    send_calls = [c for o, a, c in _calls(_fn("_decide_and_send")) if a == "_slot_after_review_send"]
    assert len(send_calls) == 1, "_decide_and_send must start the slot clock when the approval is SENT"
    assert any(a == "deliver_slot" for _, a, _ in _calls(_fn("_slot_after_review_send"))), "the helper must restart the clock through core.deliver_slot (which also drops an edited-away slot)"
    mk = [c for o, a, c in _calls(_fn("answer_and_send")) if (o, a) == ("core", "make_slot")]
    assert len(mk) == 1 and any(k.arg == "delivered" for k in mk[0].keywords), "make_slot must say whether the clarification was delivered"
    assert "instant_clarification" in ast.dump(next(k.value for k in mk[0].keywords if k.arg == "delivered"))


def test_an_undelivered_slot_is_not_consumed_by_an_unrelated_message():
    src = ast.get_source_segment(_SRC, _fn("answer_and_send"))
    assert "slot_undelivered" in src and "slot_hygiene_expired" in src
