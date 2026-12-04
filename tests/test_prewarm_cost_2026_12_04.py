# -*- coding: utf-8 -*-
"""COST CONTROLS (founder, 2026-12-04; Modal credits fell $30 -> $6 before launch). Three rules, each tested with a positive control and a plant (R26):
  1. The inbound pre-warm fires ONLY for a message that will reach a model, capped at 4 per hour (a hard ceiling in code).
  2. The daily canary is CPU-only; NO scheduled function can reach a GPU class, directly or through a helper (a timer never wakes a GPU).
  3. scaledown_window is 150 s on both GPU apps (pinned in test_container_cap / test_scaledown_window_2026_11_26 / test_core_snapshot)."""
import ast
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_inbound_warm import _mw, hc, WA, NOW  # noqa: E402

TREE = ast.parse(WA)
FUNCS = {n.name: n for n in TREE.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

QUESTIONS = ["SDL inalipwa tarehe ngapi?", "W.C.F inalipwa na nani?", "nna wafanyakazi 6 natakiwa kulipa sdl", "800000", "asante, na SDL je?", "Nilipe PAYE kiasi gani?"]


# ---- rule 1: the pure skip reasons ----
@pytest.mark.parametrize("text,branch,dup,reason", [
    ("SDL inalipwa lini?", "answer", True, "duplicate"),                       # a redelivery of a handled message
    ("TUMA", "review_reply", False, "branch:review_reply"),                    # a reviewer reply to a card
    ("TUMA", "answer", False, "reviewer_command"),                             # TUMA with no quote: refused, never answered by a model
    (" tuma! ", "answer", False, "reviewer_command"),
    ("x", "dropped_not_roster", False, "branch:dropped_not_roster"),
    ("habari", "greeting", False, "branch:greeting"),
    ("FUTA", "futa", False, "branch:futa"),
    ("ACHA", "opt_out", False, "branch:opt_out"),
    ("ndiyo", "futa_confirm", False, "branch:futa_confirm"),
    ("ACHA", "answer", False, "branch:opt_out_or_futa"),                       # the words themselves, even if the branch label were lost
    ("futa", "answer", False, "branch:opt_out_or_futa"),
    ("1", "answer", False, "menu_reply"), ("2.", "answer", False, "menu_reply"), (" 3 ", "answer", False, "menu_reply"),
    ("asante", "answer", False, "small_talk"), ("Asante sana", "answer", False, "small_talk"), ("habari yako", "answer", False, "small_talk"), ("sawa", "answer", False, "small_talk"), ("ok", "answer", False, "small_talk"),
])
def test_each_skip_case_warms_neither_component(text, branch, dup, reason):
    p = hc.inbound_warm_plan(True, NOW, None, None, True, text=text, branch=branch, duplicate=dup)
    assert p == {"inference": reason, "core": reason}


@pytest.mark.parametrize("q", QUESTIONS)
def test_POSITIVE_CONTROL_a_question_that_reaches_a_model_still_warms(q):
    """The skip rules must not be so broad that they switch the pre-warm off: 'asante, na SDL je?' and a bare amount reach engines or a model."""
    assert hc.inbound_warm_plan(True, NOW, None, None, True, text=q) == {"inference": None, "core": None}


def test_a_missing_or_odd_text_fails_toward_warming_not_toward_silence():
    for t in (None, 123, b"x"):
        assert hc.inbound_warm_plan(True, NOW, None, None, True, text=t) == {"inference": None, "core": None}


# ---- rule 1 through the real _inbound_warm, recording spawns ----
@pytest.mark.parametrize("text,branch,dup", [("TUMA", "answer", False), ("2", "answer", False), ("asante", "answer", False), ("ACHA", "answer", False), ("FUTA", "answer", False), ("x", "review_reply", False),
                                              ("SDL inalipwa lini?", "answer", True)])
def test_a_skip_case_spawns_no_gpu(monkeypatch, text, branch, dup):
    mw, sender, log = _mw(monkeypatch)
    plan = mw._inbound_warm(sender, mw._settings(), text=text, branch=branch, duplicate=dup)
    assert log == [] and plan["inference"] and plan["core"], plan
    assert mw.BRIDGE_WATCH.get(mw._PREWARM_TOUCH_KEY) is None, "a skipped message must not even stamp the container as touched"


def test_PLANT_with_the_skip_rule_disabled_the_same_cases_DO_spawn(monkeypatch):
    """Proves the test above is sensitive: restore the old behaviour (no skip) and a small-talk message wakes both GPU apps."""
    mw, sender, log = _mw(monkeypatch)
    monkeypatch.setattr(hc, "inbound_warm_skip_reason", lambda *a, **k: None)
    mw._inbound_warm(sender, mw._settings(), text="asante")
    assert sorted(log) == ["core", "inference"]


def test_a_real_question_through_the_handler_warms_both_for_a_v2_sender(monkeypatch):
    mw, sender, log = _mw(monkeypatch)
    plan = mw._inbound_warm(sender, mw._settings(), text="W.C.F inalipwa na nani?")
    assert plan == {"inference": None, "core": None} and sorted(log) == ["core", "inference"]


def test_core_is_warmed_only_for_core_v2_senders_still(monkeypatch):
    mw, sender, log = _mw(monkeypatch, v2=False)
    plan = mw._inbound_warm(sender, mw._settings(), text="SDL inalipwa lini?")
    assert log == ["inference"] and plan["core"] == "not_v2_sender"


# ---- the 4/hour cap ----
def _age(mw):
    mw.BRIDGE_WATCH[mw._PREWARM_TOUCH_KEY] = 0.0
    mw.BRIDGE_WATCH[mw._PREWARM_CORE_KEY] = 0.0


def test_the_hourly_cap_is_four_warm_up_events_whatever_the_env_says(monkeypatch):
    mw, sender, log = _mw(monkeypatch)
    monkeypatch.setenv("PREWARM_PER_HOUR", "12")                     # a stale/mistyped env value must not raise the ceiling
    for _ in range(9):
        _age(mw)                                                     # each message finds both containers cold
        mw._inbound_warm(sender, mw._settings(), text="SDL inalipwa lini?")
    assert log.count("inference") == 4 and log.count("core") == 4, log


def test_after_the_cap_the_plan_says_hourly_cap_and_the_stamps_are_not_touched(monkeypatch):
    mw, sender, log = _mw(monkeypatch)
    for _ in range(4):
        _age(mw)
        mw._inbound_warm(sender, mw._settings(), text="SDL inalipwa lini?")
    _age(mw)
    plan = mw._inbound_warm(sender, mw._settings(), text="SDL inalipwa lini?")
    assert plan == {"inference": "hourly_cap", "core": "hourly_cap"} and mw.BRIDGE_WATCH.get(mw._PREWARM_TOUCH_KEY) == 0.0


def test_an_unreadable_slot_store_fails_closed_no_uncounted_spend(monkeypatch):
    mw, sender, log = _mw(monkeypatch)

    def boom(*a, **k):
        raise OSError("dict down")
    monkeypatch.setattr(mw.BRIDGE_WATCH, "put", boom, raising=False)
    plan = mw._inbound_warm(sender, mw._settings(), text="SDL inalipwa lini?")
    assert log == [] and plan["inference"] == "hourly_cap"


def test_the_cap_constant_is_a_hard_ceiling():
    assert hc.PREWARM_PER_HOUR_MAX == 4 and hc.PREWARM_PER_HOUR_DEFAULT == 4
    assert hc.parse_prewarm_per_hour("1000") == 4 and hc.parse_prewarm_per_hour("3") == 3 and hc.parse_prewarm_per_hour("0") == 0


def test_the_recent_touch_window_is_shorter_than_the_scaledown_window():
    """A container touched 100 s ago may be about to scale down (150 s): calling it 'warm' would skip the warm-up and cold-start the question."""
    assert hc.PREWARM_RECENT_TOUCH_S < 150


# ---- the wiring: which webhook branches can reach the warm-up ----
def test_the_webhook_calls_the_warmup_only_in_the_ordinary_answer_branch_and_after_the_duplicate_return():
    src = ast.unparse(FUNCS["webhook"])
    assert src.count("_inbound_warm(") == 1
    assert src.index("duplicate delivery") < src.index("_inbound_warm("), "a duplicate returns BEFORE any warm-up"
    node = next(n for n in ast.walk(FUNCS["webhook"]) if isinstance(n, ast.If) and "'greeting'" in ast.unparse(n.test))
    while node.orelse and isinstance(node.orelse[0], ast.If) and len(node.orelse) == 1:
        assert "_inbound_warm" not in ast.unparse(node.body), ast.unparse(node.test)
        node = node.orelse[0]
    assert "_inbound_warm" not in ast.unparse(node.body) and "_inbound_warm" in "\n".join(ast.unparse(x) for x in node.orelse)


def test_the_greeting_handler_does_not_warm():
    body = ast.unparse(FUNCS["greet_and_send"])
    assert "_prewarm_sync" not in body and "served_index_identity" not in body and "to_thread" not in body


# ---- rule 2: the canary and every timer ----
GPU_NAMES = {"ChikeModel", "CORE_QWEN", "CoreQwen"}


def _names(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}


def _reach(funcs, name, seen=None):
    seen = seen if seen is not None else set()
    if name in seen or name not in funcs:
        return set()
    seen.add(name)
    hit = _names(funcs[name]) & GPU_NAMES
    for ref in _names(funcs[name]) & set(funcs):
        hit |= _reach(funcs, ref, seen)
    return hit


def _scheduled():
    return [n for n in FUNCS.values() if any("schedule" in ast.unparse(d) for d in n.decorator_list)]


def test_NO_SCHEDULED_FUNCTION_CAN_REACH_A_GPU_CLASS_directly_or_through_a_helper():
    sched = _scheduled()
    assert len(sched) >= 4, "the census must see the timers (R20: a check that cannot fail)"
    for fn in sched:
        assert not _reach(FUNCS, fn.name), (fn.name, _reach(FUNCS, fn.name))


def test_the_daily_tick_spawns_the_cpu_canary_and_never_the_gpu_one():
    spawner = ast.unparse(FUNCS["_maybe_spawn_canary"])
    assert "run_cpu_canary.spawn()" in spawner and "run_model_canary" not in spawner
    assert not _reach(FUNCS, "reconcile_receipts") and not _reach(FUNCS, "_maybe_spawn_canary") and not _reach(FUNCS, "run_cpu_canary")
    deco = " ".join(ast.unparse(d) for d in FUNCS["run_model_canary"].decorator_list)
    assert "schedule" not in deco, "the GPU canary is on-demand only"
    assert _reach(FUNCS, "run_model_canary") == {"ChikeModel"}, "setup: the GPU canary does call the model (that is why it must stay unscheduled)"


def test_PLANT_the_reachability_census_flags_a_timer_that_spawns_the_gpu_canary():
    """Rebuild the call graph with the OLD spawner (run_model_canary.spawn()) and confirm the same census would have failed."""
    src = WA.replace("run_cpu_canary.spawn()", "run_model_canary.spawn()", 1)
    funcs = {n.name: n for n in ast.parse(src).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    assert _reach(funcs, "reconcile_receipts"), "the old wiring reaches the GPU from the 5-minute tick: the census catches it"


def test_the_cpu_canary_does_one_plain_health_get_and_one_ping_and_no_send_path():
    fn = FUNCS["run_cpu_canary"]
    fn = ast.parse(ast.unparse(fn)).body[0]
    fn.body = [n for n in fn.body if not (isinstance(n, ast.Expr) and isinstance(getattr(n, "value", None), ast.Constant) and isinstance(n.value.value, str))]      # CODE only, never the docstring that explains it (R26)
    src = ast.unparse(fn)
    assert "deep" not in src and "token" not in src.lower() and "urlopen(" in src
    assert src.count("_ping_healthcheck(") == 1 and "url_env='HEALTHCHECK_CANARY_URL'" in src
    for bad in ("_send_once", "answer_and_send", "TRANSCRIPTS", "REVIEW_QUEUE", "ChikeModel", "CORE_QWEN"):
        assert bad not in src, bad


GOOD = {"status": "ok", "app": "chike-inference", "build": "1110535", "deep": False}


def test_cpu_canary_verdict_ok_on_the_live_health_shape():
    assert hc.cpu_canary_verdict(GOOD) == ("ok", "")


@pytest.mark.parametrize("bad,needle", [
    (None, "no health"), ("x", "no health"), ({"error": "Timeout"}, "errored"), ({**GOOD, "status": "degraded"}, "status"), ({**GOOD, "app": "other"}, "app is"),
    ({**GOOD, "build": ""}, "no build"), ({k: v for k, v in GOOD.items() if k != "build"}, "no build"), ({**GOOD, "deep": True}, "plain"), ({k: v for k, v in GOOD.items() if k != "deep"}, "plain")])
def test_cpu_canary_verdict_fails_closed_on_every_other_shape(bad, needle):
    kind, reason = hc.cpu_canary_verdict(bad)
    assert kind == "fail" and needle in reason, (kind, reason)
