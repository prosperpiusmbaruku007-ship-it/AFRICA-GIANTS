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
    assert ok and "restored from the snapshot" in v


def test_a_slow_snapshot_start_is_ok_but_says_it_was_the_creation():
    ok, v = pdw.interpret({"restore": "snapshot"}, 140.7)
    assert ok and "CREATION" in v and "18 s" in v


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
