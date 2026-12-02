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
    # time() is called twice per cycle (before and after): script pairs so that the difference is the cold start
    seq = iter([0.0, 120.0, 0.0, 118.0, 0.0, 18.0, 0.0, 17.0])
    monkeypatch.setattr(pdw.time, "time", lambda: next(seq))
    assert pdw.main(["--no-inference", "--cycles", "4"]) == 0
    seq2 = iter([0.0, 120.0, 0.0, 118.0])
    monkeypatch.setattr(pdw.time, "time", lambda: next(seq2))
    assert pdw.main(["--no-inference", "--cycles", "2"]) == 1, "two builds in a row within the budget: not settled, not ok"
