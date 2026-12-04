"""PARALLEL WARM-UP ON INBOUND (founder, 2026-12-04). On the first answer after idle, chike-inference (~35 s) and chike-core (~109 s) cold-started one after the other (core is only called by inference): ~195 s.
The webhook now wakes BOTH at once. Pure plan + the real `_inbound_warm` against recording stubs + the wiring. Planted by scratch/plants_inbound_warm.py."""
import ast
import importlib.util
import os
import sys
import types

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.dirname(__file__))
_s = importlib.util.spec_from_file_location("hc_iw", os.path.join(ROOT, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)
WA = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
NOW = 1_800_000_000.0
SALT = "salt"


# ---- the pure plan ----
def test_both_are_warmed_when_nothing_was_used_recently_and_the_sender_is_v2():
    assert hc.inbound_warm_plan(True, NOW, None, None, True) == {"inference": None, "core": None}
    assert hc.inbound_warm_plan(True, NOW, NOW - 4000, NOW - 4000, True) == {"inference": None, "core": None}


def test_each_component_is_idempotent_on_its_own_stamp():
    p = hc.inbound_warm_plan(True, NOW, NOW - 10, None, True)
    assert p == {"inference": "recently_warm", "core": None}, "inference just used: leave it; core never used: warm it"
    p = hc.inbound_warm_plan(True, NOW, None, NOW - 10, True)
    assert p == {"inference": None, "core": "recently_warm"}


def test_core_is_never_warmed_for_a_sender_who_will_not_call_it():
    assert hc.inbound_warm_plan(True, NOW, None, None, False) == {"inference": None, "core": "not_v2_sender"}


def test_the_existing_prewarm_switch_turns_both_off_and_a_clock_quirk_never_suppresses_warming():
    assert hc.inbound_warm_plan(False, NOW, None, None, True) == {"inference": "disabled", "core": "disabled"}
    assert hc.inbound_warm_plan(True, NOW, NOW + 999, "junk", True) == {"inference": None, "core": None}


# ---- the real _inbound_warm, recording spawns ----
class Spawner:
    def __init__(self, log, name, boom=False):
        self.log, self.name, self.boom = log, name, boom

    def spawn(self, *a, **k):
        if self.boom:
            raise RuntimeError("modal down")
        self.log.append(self.name)


def _mw(monkeypatch, v2=True, boom=None):
    from conftest import isolate_modal_stores
    pkg = types.ModuleType("chike_whatsapp")
    pkg.handler_core = hc
    monkeypatch.setitem(sys.modules, "chike_whatsapp", pkg)
    monkeypatch.setitem(sys.modules, "chike_whatsapp.handler_core", hc)
    spec = importlib.util.spec_from_file_location("chike_mw_iw", os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"))
    mw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mw)
    isolate_modal_stores(mw, monkeypatch)
    sender = "255700000001@s.whatsapp.net"
    h = hc.sender_ids(sender, SALT)[0]
    monkeypatch.setenv("SENDER_SALT", SALT)
    monkeypatch.setenv("REVIEWER_ROSTER", "+255700000098:Prosper")
    monkeypatch.setenv("REVIEW_SIGNING_KEY", "k")
    monkeypatch.setenv("CORE_V2_SENDERS", h if v2 else "")
    monkeypatch.setenv("PREWARM_ENABLED", "1")
    log = []
    monkeypatch.setattr(mw, "ChikeModel", lambda: types.SimpleNamespace(served_index_identity=Spawner(log, "inference", boom == "inference")))
    monkeypatch.setattr(mw, "CORE_QWEN", lambda: types.SimpleNamespace(health=Spawner(log, "core", boom == "core")))
    return mw, sender, log


def test_a_cold_inbound_from_a_v2_sender_spawns_both_back_to_back(monkeypatch):
    mw, sender, log = _mw(monkeypatch)
    plan = mw._inbound_warm(sender, mw._settings())
    assert plan == {"inference": None, "core": None} and sorted(log) == ["core", "inference"]
    assert mw.BRIDGE_WATCH.get(mw._PREWARM_TOUCH_KEY) and mw.BRIDGE_WATCH.get(mw._PREWARM_CORE_KEY), "both stamps are written"


def test_a_second_message_seconds_later_spawns_nothing(monkeypatch):
    mw, sender, log = _mw(monkeypatch)
    mw._inbound_warm(sender, mw._settings())
    log.clear()
    plan = mw._inbound_warm(sender, mw._settings())
    assert log == [] and plan == {"inference": "recently_warm", "core": "recently_warm"}


def test_a_non_v2_sender_warms_inference_only(monkeypatch):
    mw, sender, log = _mw(monkeypatch, v2=False)
    plan = mw._inbound_warm(sender, mw._settings())
    assert log == ["inference"] and plan["core"] == "not_v2_sender"


def test_with_prewarm_disabled_nothing_is_spawned(monkeypatch):
    mw, sender, log = _mw(monkeypatch)
    monkeypatch.setenv("PREWARM_ENABLED", "0")
    mw._inbound_warm(sender, mw._settings())
    assert log == []


@pytest.mark.parametrize("which", ["inference", "core"])
def test_a_failing_spawn_never_raises_into_the_webhook(monkeypatch, which):
    mw, sender, log = _mw(monkeypatch, boom=which)
    plan = mw._inbound_warm(sender, mw._settings())               # must return, not raise
    assert isinstance(plan, dict) and str(plan[which]).startswith("error")


# ---- the wiring ----
def _fn(name):
    return next(n for n in ast.walk(ast.parse(WA)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def test_the_webhook_warms_both_BEFORE_it_hands_the_question_over_and_swallows_failures():
    fn = _fn("webhook")
    src = ast.unparse(fn)
    assert "_inbound_warm(parsed['sender'], _settings(), text=parsed['text'])" in src
    assert src.index("_inbound_warm(") < src.index("answer_and_send.spawn("), "warm first, then spawn the answer"
    call = next(n for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == "_inbound_warm")
    holder = next(t for t in ast.walk(fn) if isinstance(t, ast.Try) and any(c is call for c in ast.walk(t)))
    assert holder.handlers, "wrapped in try/except: a warm-up can never cost an answer"


def test_the_warm_up_is_synchronous_not_a_detached_thread_or_task():
    src = ast.unparse(_fn("_inbound_warm"))
    assert "Thread(" not in src and "create_task" not in src and "ensure_future" not in src and "to_thread" not in src
    assert "ChikeModel().served_index_identity.spawn()" in src and "CORE_QWEN().health.spawn()" in src


def test_a_v2_turn_that_called_core_stamps_core_as_warm():
    src = ast.unparse(_fn("answer_and_send"))
    assert "_note_core_touch()" in src and "served_by" in src
