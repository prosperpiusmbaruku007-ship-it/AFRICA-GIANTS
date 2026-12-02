"""chike-core production class (2026-12-03, founder's decision 4): GPU snapshot + vLLM sleep mode, scale to zero, NO keep-warm, the compile cache as the AUTOMATIC fallback when a restore fails, with a log
and an alert. The restore itself cannot run offline (vLLM + a GPU), so this pins the structure and the pure alert logic; the fallback was ALSO proven live by forcing a restore failure
(eval/results/core_snapshot_fallback_live.json). Planted in scratch/plants_core_snapshot.py."""
import ast
import importlib.util
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")
CORE = open(os.path.join(ROOT, "chike-core", "modal_core.py"), encoding="utf-8").read()
MW = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
_p = os.path.join(ROOT, "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_core_snapshot", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)


def _cls(name):
    return next(n for n in ast.walk(ast.parse(CORE)) if isinstance(n, ast.ClassDef) and n.name == name)


def test_production_coreqwen_is_the_snapshot_class_scale_to_zero_with_no_keep_warm():
    seg = ast.get_source_segment(CORE, _cls("CoreQwen"))
    deco = ast.get_source_segment(CORE, _cls("CoreQwen").decorator_list[0])
    assert "enable_memory_snapshot=True" in deco and '"enable_gpu_snapshot": True' in deco
    assert "scaledown_window=600" in deco and "min_containers" not in deco and "keep_warm" not in deco, "scale to zero, no keep-warm (founder, 2026-12-03)"
    assert "SLEEP, COMPILE_CACHE = QWEN_ID, \"awq_marlin\", True, True" in seg, "sleep mode for the snapshot, compile cache for the fallback"


def test_the_core_has_an_explicit_memory_REQUEST_sized_for_sleep_modes_cpu_backup_and_no_hard_limit():
    """2026-12-03 (founder, decision 2): 13 of 16 restores failed with exit 137 while NO memory was set (Modal's default request is 128 MiB). vLLM sleep mode backs up ~9.6 GiB of weights in CPU RAM; the request is ~2.5x that.
    A REQUEST only: the tuple (request, limit) form sets the hard limit that OOM-kills, which would turn the symptom into a cause."""
    deco = ast.get_source_segment(CORE, _cls("CoreQwen").decorator_list[0])
    assert "memory=CORE_MEMORY_MIB" in deco and "memory=(" not in deco, "a plain request, never the (request, limit) tuple"
    mib = next(n.value.value for n in ast.parse(CORE).body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "CORE_MEMORY_MIB" for t in n.targets))
    assert isinstance(mib, int) and mib >= int(9.61 * 1024 * 2), "must exceed twice sleep mode's 9.61 GiB CPU backup"
    assert mib <= 64 * 1024, "a request above Modal's per-container maximum is rejected at creation"


def test_the_snapshot_phase_loads_warms_and_sleeps_and_the_restore_phase_wakes_and_verifies():
    seg = ast.get_source_segment(CORE, _cls("CoreQwen"))
    assert "@modal.enter(snap=True)" in seg and "@modal.enter(snap=False)" in seg
    assert "self.llm.sleep(level=1)" in seg and "self.llm.wake_up()" in seg
    assert "_json.loads(out[\"text\"])" in seg, "the restored engine is verified with a real guided request, not assumed"


def test_a_failed_restore_logs_an_alert_records_an_event_and_reloads_from_the_compile_cache():
    seg = ast.get_source_segment(CORE, _cls("CoreQwen"))
    assert "except Exception as e:" in seg and "self._fallback(e)" in seg
    fb = seg[seg.index("def _fallback"):]
    assert "[ALERT] chike-core snapshot restore FAILED" in fb
    assert 'ops.put(f"fallback:' in fb and "self._load()" in fb and 'self.restore, self.fallback_reason = "fallback", reason' in fb
    assert "self.SLEEP = False" in fb, "the fallback engine is a plain one"
    assert "COMPILE_CACHE" in seg


def test_health_reports_which_restore_path_the_container_took():
    assert '"restore": getattr(self, "restore", "cold_load")' in CORE and '"fallback_reason"' in CORE


def test_the_experiment_classes_are_not_part_of_the_production_app():
    assert "class Exp" not in CORE, "deploying them would build extra snapshots"


def test_the_force_failure_hook_exists_only_as_an_env_test_hook():
    assert 'os.environ.get("CHIKE_CORE_FORCE_RESTORE_FAIL") == "1"' in CORE


# ---- the alert (handler side) ----

def test_a_fallback_event_becomes_one_alert_detail_with_the_reason_and_build_only():
    ev = hc.core_ops_events([("fallback:1800000000:abcd1234", {"ts": 1.0, "reason": "RuntimeError: boom", "build": "e516db2"})])
    assert len(ev) == 1 and ev[0][0] == "fallback:1800000000:abcd1234"
    assert "RuntimeError: boom" in ev[0][1] and "e516db2" in ev[0][1] and "fell back" in ev[0][1]


def test_only_well_formed_fallback_entries_alert():
    items = [("other:1", {"reason": "x"}), ("fallback:2", "not a dict"), ("fallback:3", None), ("fallback:4", {})]
    ev = hc.core_ops_events(items)
    assert [k for k, _ in ev] == ["fallback:4"] and "unknown" in ev[0][1]
    assert hc.core_ops_events(None) == [] and hc.core_ops_events([]) == []


def test_the_one_minute_sweep_runs_the_core_ops_alert_and_marks_each_event_exactly_once():
    tree = ast.parse(MW)
    sweep = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "review_timeout_sweep")
    assert "await _core_ops_alert()" in ast.get_source_segment(MW, sweep)
    alert = ast.get_source_segment(MW, next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_core_ops_alert"))
    assert 'SEND_CEILING.put(f"coreops:{key}", _t.time(), skip_if_exists=True)' in alert, "exactly-once by an atomic put (R43), not by a field in the event"
    assert "core.core_ops_events(list(CORE_OPS.items()))" in alert and "except Exception" in alert
