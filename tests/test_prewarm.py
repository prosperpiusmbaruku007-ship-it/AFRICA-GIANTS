# -*- coding: utf-8 -*-
"""PRE-WARM ON GREETING (founder, 2026-11-28: minimise question-to-answer time for wave 1).

A greeting starts a GPU container (a cheap existing method is SPAWNED; no generation, no user content, output unused) while the first-contact message is being sent.

What must hold, each planted (R26): the greeting is never delayed or failed by it; it is idempotent (a recent model touch suppresses it); it is capped per sender and per hour
(atomic claims); it is OFF unless explicitly on; anything unparseable fails CLOSED (no warm-up, never 'unlimited'); and it sends nothing the participant wrote to the GPU app."""
import ast
import os
import sys
import threading
import time
import types

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "chike-whatsapp"))
import handler_core as core  # noqa: E402
from test_evidence_guard import _load_mw as _load_mw_real, _run  # noqa: E402

SRC = os.path.join(_ROOT, "chike-whatsapp", "modal_whatsapp.py")


def S(i):
    return f"2557000001{i:02d}@s.whatsapp.net"


# ── the pure policy ─────────────────────────────────────────────────────────────────────────────────────────
def test_enabled_only_for_an_explicit_truthy_value_a_typo_or_missing_is_off():
    assert [core.parse_prewarm_enabled(v) for v in ("1", "true", "YES", " on ")] == [True] * 4
    assert [core.parse_prewarm_enabled(v) for v in (None, "", "0", "off", "tru", "enabled", "2")] == [False] * 7


def test_per_hour_zero_is_none_and_garbage_falls_back_to_the_cap_never_to_unlimited():
    assert core.parse_prewarm_per_hour("0") == 0
    assert core.parse_prewarm_per_hour("3") == 3
    assert core.parse_prewarm_per_hour("7") == 4 and core.parse_prewarm_per_hour("12") == 4, "a HARD ceiling of 4/hour (founder, 2026-12-04): a stale env value cannot raise it"
    for bad in (None, "", "many", "-3", "1.5x"):
        assert core.parse_prewarm_per_hour(bad) == core.PREWARM_PER_HOUR_DEFAULT


def test_cooldown_has_a_floor_and_garbage_falls_back():
    assert core.parse_prewarm_cooldown_s("600") == 600.0
    for bad in (None, "x", "30", "-1", "0"):
        assert core.parse_prewarm_cooldown_s(bad) == core.PREWARM_SENDER_COOLDOWN_DEFAULT_S


def test_skip_reason_boundaries_on_both_sides():
    now = 1_800_000_000.0
    assert core.prewarm_skip_reason(False, now, None) == "disabled"
    assert core.prewarm_skip_reason(True, now, now - 89) == "recently_warm"
    assert core.prewarm_skip_reason(True, now, now - 90) is None, "exactly 90 s is no longer recent (scaledown_window is 150 s since 2026-12-04)"
    assert core.prewarm_skip_reason(True, now, None) is None
    assert core.prewarm_skip_reason(True, now, "??") is None, "an unreadable stamp must not suppress warming forever"
    assert core.prewarm_skip_reason(True, now, now + 500) is None, "a stamp from the future (clock quirk) is not 'recent'"


def test_keys_are_windowed_per_sender_and_slotted_per_hour():
    now = 1_800_000_000.0
    k1, slots = core.prewarm_keys("abc", now, 900, 3)
    k2, _ = core.prewarm_keys("abc", now + 899 - (now % 900), 900, 3)
    k3, _ = core.prewarm_keys("abc", now + 900, 900, 3)
    assert len(slots) == 3 and len(set(slots)) == 3
    assert core.prewarm_keys("abc", now, 900, 0)[1] == []
    assert k1 != k3, "a new window is a new key"
    assert k1.startswith("prewarm:s:abc:")


# ── through the REAL greeting handler ─────────────────────────────────────────────────────────────────────
@pytest.fixture
def mw(monkeypatch):
    m = _load_mw_real(monkeypatch)
    monkeypatch.delenv("DISCLOSURE", raising=False)
    monkeypatch.setenv("PREWARM_ENABLED", "1")
    monkeypatch.setenv("PREWARM_PER_HOUR", "4")
    monkeypatch.setenv("PREWARM_SENDER_COOLDOWN_S", "900")
    m.sent, m.model_calls, m.spawns = [], [], []

    async def fake_send(to, text):
        m.sent.append(text)
        return True, None
    monkeypatch.setattr(m, "_send_once", fake_send)

    class _Remote:
        @staticmethod
        async def aio(message):
            m.model_calls.append(message)
            return {"reply": "Ndiyo.", "working": "W", "facts": ["F"], "path": "engine:vat_registration"}

    class _Spawn:
        @staticmethod
        def spawn(*a, **k):
            m.spawns.append((a, k))

    class _Model:
        run = types.SimpleNamespace(remote=_Remote)
        served_index_identity = _Spawn
    monkeypatch.setattr(m, "ChikeModel", _Model)
    return m


def _greet(m, sender):
    return _run(m.greet_and_send.get_raw_f()(sender))


def _age_the_touch(m):
    m.BRIDGE_WATCH[m._PREWARM_TOUCH_KEY] = time.time() - 10_000






def test_a_failing_spawn_never_costs_the_greeting_and_leaves_its_row(mw):
    def boom(*a, **k):
        raise RuntimeError("modal unreachable")
    mw.ChikeModel.served_index_identity = types.SimpleNamespace(spawn=boom)
    out = _greet(mw, S(3))
    assert out["send_ok"] is True and mw.sent == [core.FIRST_CONTACT_TEXT]
    assert [r for r in mw.TRANSCRIPTS.values() if r.get("kind") == "greeting"], "the transcript row was still written"


def test_an_unreadable_or_unwritable_store_is_survived(mw, monkeypatch):
    class Broken(dict):
        def get(self, *a, **k):
            raise OSError("dict down")

        def put(self, *a, **k):
            raise OSError("dict down")

        def __setitem__(self, *a):
            raise OSError("dict down")
    monkeypatch.setattr(mw, "BRIDGE_WATCH", Broken())
    out = _greet(mw, S(4))
    assert out["send_ok"] is True and mw.sent == [core.FIRST_CONTACT_TEXT]
    assert mw.spawns == [], "a store that cannot record the claim does not warm (fail closed: no uncounted spend)"


def test_idempotent_a_recent_model_touch_means_no_warmup(mw):
    mw.BRIDGE_WATCH[mw._PREWARM_TOUCH_KEY] = time.time() - 60
    _greet(mw, S(5))
    assert mw.spawns == []


def test_a_real_question_stamps_the_container_as_warm_so_the_next_greeting_skips(mw):
    _run(mw.answer_and_send.get_raw_f()(S(6), "Mshahara wa TZS 800,000, PAYE ni kiasi gani?"))
    assert mw.model_calls, "setup: the model really was called"
    assert time.time() - float(mw.BRIDGE_WATCH[mw._PREWARM_TOUCH_KEY]) < 30
    assert mw.spawns == [], "answering a question never spawns a warm-up"
    _greet(mw, S(7))
    assert mw.spawns == [], "and a greeting seconds after a real question finds it warm"










def test_OFF_unless_explicitly_on(mw, monkeypatch):
    for v in ("0", "off", "", "enabled", "tru"):
        monkeypatch.setenv("PREWARM_ENABLED", v)
        _age_the_touch(mw)
        _greet(mw, S(40 + len(v)))
    assert mw.spawns == []




def test_health_reports_the_parsed_settings_and_the_touch_age(mw):
    h = mw._health_prewarm()
    assert h["enabled"] is True and h["per_hour"] == 4 and h["sender_cooldown_s"] == 900.0 and h["last_touch_age_s"] is None
    mw.BRIDGE_WATCH[mw._PREWARM_TOUCH_KEY] = time.time() - 42
    assert 40 <= mw._health_prewarm()["last_touch_age_s"] <= 60


# ── structure: the properties that are easy to lose in a later edit ───────────────────────────────────────────────
def _fn(name):
    tree = ast.parse(open(SRC, encoding="utf-8").read())
    return next(n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)




def test_the_spawn_takes_no_arguments_and_the_function_never_reads_user_text():
    fn = _fn("_prewarm_sync")
    assert [a.arg for a in fn.args.args] == ["sender", "settings"]
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith("served_index_identity.spawn")]
    assert len(calls) == 1 and not calls[0].args and not calls[0].keywords




def test_the_tunables_are_committed_and_reported():
    import json
    j = json.load(open(os.path.join(_ROOT, "chike-whatsapp", "deploy_tunables.json"), encoding="utf-8"))
    assert (j["PREWARM_ENABLED"], j["PREWARM_PER_HOUR"], j["PREWARM_SENDER_COOLDOWN_S"]) == ("1", "4", "900")



# ── 2026-12-04 (cost, founder): NO PRE-WARM ON A GREETING. This file's original subject (2026-11-28) was a warm-up on every greeting; a greeting never reaches a model, and each warm-up starts two GPU apps.
# The mechanics that tested it (thread, per-sender cooldown, hourly cap through the greeting handler) were removed with the behaviour; the question warm-up and its cap are in tests/test_prewarm_cost_2026_12_04.py.
def test_a_greeting_never_warms_a_gpu_whatever_the_state(mw):
    for i in range(1, 6):
        _age_the_touch(mw)
        _greet(mw, S(i))
    assert mw.spawns == [], "a greeting reaches no model: it must start no GPU container"
    assert mw.model_calls == [] and mw.sent.count(core.FIRST_CONTACT_TEXT) >= 1


def test_the_greeting_handler_no_longer_references_the_warmup():
    body = ast.unparse(_fn("greet_and_send"))
    assert "_prewarm_sync" not in body and "served_index_identity" not in body and "to_thread" not in body
