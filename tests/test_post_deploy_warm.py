# -*- coding: utf-8 -*-
"""The post-deploy warm / natural cold-start check (rewritten 2026-12-03, founder decision 6). ONE natural start per iteration, NO forced stop, the verdict from the LOGS ("restored" vs "failed to restore").
The history that makes each test necessary: on 2026-12-02 the old stop-then-restart loop triggered 8 failed restores (exit 137, 'Will retry with no snapshots') while natural starts restored; the container's own
health() said 'snapshot' either way and only the log line told them apart; and a run that did not settle looked like 'exit 0' only because it was piped through `tail`.
Planted in scratch/plants_post_deploy_warm.py."""
import importlib.util
import json
import os
import re
import sys
import types

import pytest

_p = os.path.join(os.path.dirname(__file__), "..", "scripts", "post_deploy_warm.py")
_s = importlib.util.spec_from_file_location("pdw", _p)
pdw = importlib.util.module_from_spec(_s)
_s.loader.exec_module(pdw)

RESTORED_LOG = "Restoring Function from memory snapshot.\n(EngineCore pid=33) INFO ... It took 0.86 seconds to wake up tags {'kv_cache', 'weights'}."
FAILED_LOG = "Restoring Function from memory snapshot.\nTransient snapshot error: failed to restore container from snapshot with exit code 137. Will retry with no snapshots.\nCreating GPU memory snapshot for Function."
BUILT_LOG = "Creating GPU memory snapshot for Function.\nSnapshot ready."


# ---- the log verdict ----
@pytest.mark.parametrize("text,verdict,counts", [
    (RESTORED_LOG, "restored", (1, 0, 0)),
    (FAILED_LOG, "failed_to_restore", (1, 1, 1)),
    (BUILT_LOG, "snapshot_built", (0, 0, 1)),
    ("", "unknown", (0, 0, 0)),
    ("some unrelated line", "unknown", (0, 0, 0)),
    (None, "unknown", (0, 0, 0)),
])
def test_the_log_verdict(text, verdict, counts):
    c = pdw.classify_logs(text)
    assert c["verdict"] == verdict and (c["restore_attempts"], c["restore_failures"], c["snapshot_creations"]) == counts


def test_a_failed_restore_wins_over_the_working_container_that_follows_it():
    """Modal retries WITHOUT a snapshot, so the call succeeds and the container looks healthy; the failure is only in the log, and it must win"""
    assert pdw.classify_logs(FAILED_LOG + "\n" + RESTORED_LOG)["verdict"] == "failed_to_restore"


# ---- the health verdict (unchanged contract) ----
def test_a_snapshot_class_start_is_ok_and_the_duration_is_reported_not_interpreted():
    ok, v = pdw.interpret({"restore": "snapshot"}, 130.0)
    assert ok and "130" in v and "BUILD" not in v and "restored" not in v, "the duration alone must not claim a build or a restore"


def test_a_fallback_inside_the_container_is_not_ok_and_carries_the_reason():
    ok, v = pdw.interpret({"restore": "fallback", "fallback_reason": "RuntimeError: x"}, 100.0)
    assert not ok and "RuntimeError" in v


@pytest.mark.parametrize("h", [None, {}, {"restore": None}, {"restore": "weird"}, "x"])
def test_anything_unexpected_is_not_ok(h):
    assert pdw.interpret(h, 5.0)[0] is False


# ---- main(), with the Modal client and the log reader faked ----
class _Health:
    def __init__(self, h, boom=False):
        self.h, self.boom = h, boom

    def remote(self):
        if self.boom:
            raise RuntimeError("core down")
        return self.h


def _fake_modal(monkeypatch, healths):
    seq = iter(healths)

    class Cls:
        @staticmethod
        def from_name(app, name):
            def make():
                nxt = next(seq)
                return types.SimpleNamespace(health=_Health(nxt) if not isinstance(nxt, Exception) else _Health(None, boom=True),
                                             served_index_identity=types.SimpleNamespace(remote=lambda: {"build": "abc1234", "rag_rows_loaded": 224}))
            return make
    monkeypatch.setitem(sys.modules, "modal", types.SimpleNamespace(Cls=Cls))


def _wire(monkeypatch, healths, logs, scaled_down=True):
    _fake_modal(monkeypatch, healths)
    it = iter(logs)
    monkeypatch.setattr(pdw, "_fetch_logs", lambda app, minutes: next(it))
    monkeypatch.setattr(pdw, "wait_scaled_down", lambda app, **k: scaled_down)
    calls = []
    monkeypatch.setattr(pdw.subprocess, "run", lambda *a, **k: calls.append(a) or types.SimpleNamespace(stdout="[]", stderr="", returncode=0))
    return calls


OK_H = {"restore": "snapshot", "wake_s": 1.2, "load_s": 61.0}


def test_a_restored_start_exits_zero(monkeypatch):
    _wire(monkeypatch, [OK_H], [RESTORED_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference"]) == 0


def test_a_failed_restore_exits_nonzero_even_though_the_call_succeeded_and_health_says_snapshot(monkeypatch):
    """THE 2026-12-02 CASE: the container is healthy and says 'snapshot'; only the log knows the restore failed"""
    _wire(monkeypatch, [OK_H], [FAILED_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference"]) == 1


def test_unreadable_logs_cannot_pass(monkeypatch):
    _wire(monkeypatch, [OK_H], [""])
    assert pdw.main(["--mode", "snapshot", "--no-inference"]) == 1, "cannot verify is not verified"


def test_a_first_build_is_ok_right_after_a_core_deploy_but_a_repeated_build_is_not(monkeypatch):
    _wire(monkeypatch, [OK_H], [BUILT_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference"]) == 0
    _wire(monkeypatch, [OK_H, OK_H], [BUILT_LOG, BUILT_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference", "--repeat", "2"]) == 1


def test_repeat_measures_each_start_and_stops_the_run_non_zero_on_any_failed_one(monkeypatch, tmp_path):
    out = tmp_path / "w.json"
    _wire(monkeypatch, [OK_H, OK_H, OK_H], [RESTORED_LOG, FAILED_LOG, RESTORED_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference", "--repeat", "3", "--out", str(out)]) == 1
    rows = json.load(open(out, encoding="utf-8"))["starts"]
    assert [r["ok"] for r in rows] == [True, False, True], "every start is recorded, a failed one does not hide the rest"
    assert [r["logs"]["verdict"] for r in rows] == ["restored", "failed_to_restore", "restored"]


def test_three_restored_starts_exit_zero(monkeypatch):
    _wire(monkeypatch, [OK_H] * 3, [RESTORED_LOG] * 3)
    assert pdw.main(["--mode", "snapshot", "--no-inference", "--repeat", "3"]) == 0


def test_a_core_call_that_raises_is_a_failure_not_a_crash(monkeypatch):
    _wire(monkeypatch, [RuntimeError("x")], [RESTORED_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference"]) == 1


def test_if_the_app_never_scales_down_the_run_aborts_rather_than_measuring_a_warm_call(monkeypatch):
    _wire(monkeypatch, [OK_H, OK_H], [RESTORED_LOG, RESTORED_LOG], scaled_down=False)
    assert pdw.main(["--mode", "snapshot", "--no-inference", "--repeat", "2"]) == 1


def test_a_fallback_reported_by_the_container_fails(monkeypatch):
    _wire(monkeypatch, [{"restore": "fallback", "fallback_reason": "boom"}], [RESTORED_LOG])
    assert pdw.main(["--mode", "snapshot", "--no-inference"]) == 1


# ---- structure: the forced stop is GONE and cannot come back unnoticed ----
def test_the_script_never_stops_a_container():
    """the old loop's `modal container stop` is what induced the failed restores; assert it from the source, by code lines only (a comment explaining its removal must not satisfy or break this)"""
    code = "\n".join(l for l in open(_p, encoding="utf-8").read().split("\n") if not l.strip().startswith("#"))
    import ast
    tree = ast.parse(open(_p, encoding="utf-8").read())
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    assert "stop" not in strings, "a literal 'stop' argument means a container is being stopped"
    assert not re.search(r"def _?stop_containers", code)


def test_core_container_ids_selects_only_the_named_app_and_skips_junk():
    listing = [{"app_name": "chike-core", "container_id": "ta-1"}, {"app_name": "other", "container_id": "ta-2"}, {"app_name": "chike-core"}, "junk", None, {"app_name": "chike-core", "container_id": 5}]
    assert pdw.core_container_ids(listing, "chike-core") == ["ta-1"]


def test_plain_mode_accepts_cold_load_and_rejects_any_snapshot_path():
    """Production since 2026-12-03 makes no snapshot attempt: the start must report the plain compile-cache load."""
    ok, v = pdw.interpret({"restore": "cold_load"}, 128.0, mode="plain")
    assert ok and "plain compile-cache start" in v
    for h in ({"restore": "snapshot"}, {"restore": "fallback", "fallback_reason": "x"}, {"restore": None}, None):
        assert pdw.interpret(h, 128.0, mode="plain")[0] is False
    assert pdw.interpret({"restore": "cold_load"}, 128.0)[0] is False, "the default snapshot mode still demands the snapshot path"
