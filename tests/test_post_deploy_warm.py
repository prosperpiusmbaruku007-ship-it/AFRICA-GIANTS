"""The post-deploy warm step (founder, 2026-12-03): run after every chike-inference / chike-core deploy so the first user never pays the snapshot creation. The verdict function is pure; the live call was
exercised against the dev core app. Planted in scratch/plants_post_deploy_warm.py."""
import importlib.util
import os

_p = os.path.join(os.path.dirname(__file__), "..", "scripts", "post_deploy_warm.py")
_s = importlib.util.spec_from_file_location("pdw", _p)
pdw = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pdw)


def test_a_fast_snapshot_start_is_ok_and_called_a_restore():
    ok, v = pdw.interpret({"restore": "snapshot"}, 18.3)
    assert ok and "restored from a snapshot" in v


def test_a_slow_snapshot_start_is_ok_but_says_it_was_a_build():
    ok, v = pdw.interpret({"restore": "snapshot"}, 140.7)
    assert ok and "BUILD" in v


def test_a_fallback_is_not_ok_and_carries_the_reason():
    ok, v = pdw.interpret({"restore": "fallback", "fallback_reason": "RuntimeError: boom"}, 90)
    assert not ok and "FELL BACK" in v and "RuntimeError: boom" in v


def test_anything_unexpected_is_not_ok():
    assert pdw.interpret(None, 1)[0] is False
    assert pdw.interpret({}, 1)[0] is False
    assert pdw.interpret({"restore": "cold_load"}, 1)[0] is False, "a non-snapshot class means the deploy is not the production class"


def test_the_exit_code_is_nonzero_when_the_core_warm_fails(monkeypatch):
    import sys
    import types
    fake = types.ModuleType("modal")

    class _Cls:
        @staticmethod
        def from_name(*a, **k):
            raise RuntimeError("no such app")
    fake.Cls = _Cls
    monkeypatch.setitem(sys.modules, "modal", fake)
    monkeypatch.setattr(pdw, "_stop_containers", lambda app: 0)
    monkeypatch.setattr(pdw, "_wait_gone", lambda app, timeout_s=150, poll_s=5: True)
    assert pdw.main(["--core-app", "nope", "--no-inference"]) == 1


def test_settled_needs_two_consecutive_restore_speed_starts():
    assert pdw.settled([140.0, 18.0, 17.0]) is True
    assert pdw.settled([18.0, 120.0]) is False, "the LAST two, not any two"
    assert pdw.settled([18.0, 120.0, 17.0]) is False, "two fast starts that are not consecutive are not settled"
    assert pdw.settled([18.0]) is False and pdw.settled([]) is False
    assert pdw.settled([120.0, 118.0, 140.0]) is False


def test_core_container_ids_selects_only_the_named_app_and_skips_junk():
    listing = [{"app_name": "chike-core", "container_id": "ta-1"}, {"app_name": "chike-whatsapp", "container_id": "ta-2"}, {"app_name": "chike-core", "container_id": 5},
               {"app_name": "chike-core"}, "junk", None, {"app_name": "chike-core", "container_id": "ta-3"}]
    assert pdw.core_container_ids(listing, "chike-core") == ["ta-1", "ta-3"]
    assert pdw.core_container_ids(None, "chike-core") == []


def test_main_fails_when_it_cannot_settle_and_succeeds_when_it_can(monkeypatch):
    import sys
    import types
    fake = types.ModuleType("modal")

    class _Health:
        def remote(self):
            return {"restore": "snapshot"}

    class _Inst:
        health = _Health()

    class _Cls:
        @staticmethod
        def from_name(*a, **k):
            return lambda: _Inst()
    fake.Cls = _Cls
    monkeypatch.setitem(sys.modules, "modal", fake)
    monkeypatch.setattr(pdw, "_stop_containers", lambda app: 1)
    monkeypatch.setattr(pdw, "_wait_gone", lambda app, timeout_s=150, poll_s=5: True)
    # time() is called twice per cycle (before and after): script pairs so that the difference is the cold start
    seq = iter([0.0, 120.0, 0.0, 118.0, 0.0, 18.0, 0.0, 17.0])
    monkeypatch.setattr(pdw.time, "time", lambda: next(seq))
    assert pdw.main(["--no-inference", "--cycles", "4"]) == 0
    seq2 = iter([0.0, 120.0, 0.0, 118.0])
    monkeypatch.setattr(pdw.time, "time", lambda: next(seq2))
    assert pdw.main(["--no-inference", "--cycles", "2"]) == 1, "two builds in a row within the budget: not settled, not ok"


def test_a_start_that_cannot_be_made_cold_aborts_and_never_calls_the_core(monkeypatch):
    """If a container is still running after the wait, the next call would be WARM and any 'restore' time would be a lie: the script must abort WITHOUT calling the core (recorded, because main swallows
    exceptions and the exit code alone cannot tell 'aborted' from 'called anyway')."""
    import sys
    import types
    calls = {"health": 0}
    fake = types.ModuleType("modal")

    class _Health:
        def remote(self):
            calls["health"] += 1
            return {"restore": "snapshot"}

    class _Inst:
        health = _Health()

    class _Cls:
        @staticmethod
        def from_name(*a, **k):
            return lambda: _Inst()
    fake.Cls = _Cls
    monkeypatch.setitem(sys.modules, "modal", fake)
    monkeypatch.setattr(pdw, "_stop_containers", lambda app: 1)
    monkeypatch.setattr(pdw, "_wait_gone", lambda app, timeout_s=150, poll_s=5: False)
    assert pdw.main(["--no-inference", "--cycles", "3"]) == 1
    assert calls["health"] == 0, "a core that could not be made cold must not be called"


def test_every_counted_start_is_preceded_by_a_stop_and_a_wait(monkeypatch):
    import sys
    import types
    order = []
    fake = types.ModuleType("modal")

    class _Health:
        def remote(self):
            order.append("call")
            return {"restore": "snapshot"}

    class _Inst:
        health = _Health()

    class _Cls:
        @staticmethod
        def from_name(*a, **k):
            return lambda: _Inst()
    fake.Cls = _Cls
    monkeypatch.setitem(sys.modules, "modal", fake)
    monkeypatch.setattr(pdw, "_stop_containers", lambda app: order.append("stop") or 1)
    monkeypatch.setattr(pdw, "_wait_gone", lambda app, timeout_s=150, poll_s=5: order.append("wait") or True)
    seq = iter([0.0, 120.0, 0.0, 18.0, 0.0, 17.0])
    monkeypatch.setattr(pdw.time, "time", lambda: next(seq))
    assert pdw.main(["--no-inference", "--cycles", "5"]) == 0
    assert order == ["stop", "wait", "call", "stop", "wait", "call", "stop", "wait", "call"], order


def test_wait_gone_polls_until_the_container_is_really_gone(monkeypatch):
    import json
    import subprocess
    outs = iter([json.dumps([{"app_name": "chike-core", "container_id": "ta-1"}]), json.dumps([{"app_name": "chike-core", "container_id": "ta-1"}]), json.dumps([{"app_name": "chike-whatsapp", "container_id": "ta-9"}])])
    polls = {"n": 0}

    class _R:
        def __init__(self, stdout):
            self.stdout = stdout

    def fake_run(*a, **k):
        polls["n"] += 1
        return _R(next(outs))
    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(pdw.time, "sleep", lambda s: None)
    assert pdw._wait_gone("chike-core", timeout_s=30, poll_s=1) is True
    assert polls["n"] == 3, "it must keep polling while the container is listed, and stop only when it is gone"


def test_wait_gone_gives_up_with_false_when_the_container_never_goes(monkeypatch):
    import json
    import subprocess

    class _R:
        stdout = json.dumps([{"app_name": "chike-core", "container_id": "ta-1"}])
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: _R())
    now = {"t": 0.0}
    monkeypatch.setattr(pdw.time, "time", lambda: now.__setitem__("t", now["t"] + 10.0) or now["t"])
    monkeypatch.setattr(pdw.time, "sleep", lambda s: None)
    assert pdw._wait_gone("chike-core", timeout_s=30, poll_s=1) is False


# ---------------- the stop command itself (R16: `modal container stop` aborts silently without --yes) ----------------

def _fake_run_factory(listing, stop_result):
    import json
    seen = []

    class _R:
        def __init__(self, rc=0, out="", err=""):
            self.returncode, self.stdout, self.stderr = rc, out, err

    def fake_run(cmd, **k):
        seen.append(list(cmd))
        if "list" in cmd:
            return _R(0, json.dumps(listing))
        return stop_result
    return fake_run, seen, _R


def test_the_stop_command_carries_yes_and_targets_only_the_named_app(monkeypatch):
    import subprocess
    listing = [{"app_name": "chike-core", "container_id": "ta-AAAAAA"}, {"app_name": "chike-whatsapp", "container_id": "ta-BBBBBB"}]
    fake_run, seen, R = _fake_run_factory(listing, None)
    stop_ok = R(0, "")
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: (fake_run(cmd, **k) if "list" in cmd else (seen.append(list(cmd)) or stop_ok)))
    assert pdw._stop_containers("chike-core") == 1
    stops = [c for c in seen if "stop" in c]
    assert len(stops) == 1 and stops[0][-1] == "--yes" and "ta-AAAAAA" in stops[0] and not any("ta-BBBBBB" in c for c in stops), stops


def test_a_stop_that_aborts_or_fails_is_an_error_not_a_count(monkeypatch):
    import subprocess
    import pytest
    listing = [{"app_name": "chike-core", "container_id": "ta-AAAAAA"}]
    _f, _seen, R = _fake_run_factory(listing, None)
    import json
    for bad in (R(0, "Are you sure you want to stop container? [y/N]: Aborted!"), R(1, "", "boom")):
        monkeypatch.setattr(subprocess, "run", lambda cmd, bad=bad, **k: R(0, json.dumps(listing)) if "list" in cmd else bad)
        with pytest.raises(RuntimeError):
            pdw._stop_containers("chike-core")


def test_main_aborts_and_fails_when_the_stop_itself_fails(monkeypatch):
    import sys
    import types
    calls = {"health": 0}
    fake = types.ModuleType("modal")

    class _Health:
        def remote(self):
            calls["health"] += 1
            return {"restore": "snapshot"}

    class _Inst:
        health = _Health()

    class _Cls:
        @staticmethod
        def from_name(*a, **k):
            return lambda: _Inst()
    fake.Cls = _Cls
    monkeypatch.setitem(sys.modules, "modal", fake)

    def boom(app):
        raise RuntimeError("container stop did NOT stop")
    monkeypatch.setattr(pdw, "_stop_containers", boom)
    assert pdw.main(["--no-inference", "--cycles", "3"]) == 1 and calls["health"] == 0
