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


def test_production_coreqwen_is_the_plain_compile_cache_class_scale_to_zero_with_no_keep_warm():
    seg = ast.get_source_segment(CORE, _cls("CoreQwen"))
    deco = ast.get_source_segment(CORE, _cls("CoreQwen").decorator_list[0])
    assert "scaledown_window=600" in deco and "min_containers" not in deco and "keep_warm" not in deco, "scale to zero, no keep-warm"
    assert "enable_memory_snapshot" not in deco and "enable_gpu_snapshot" not in deco, "no snapshot attempt (founder, 2026-12-03, decision 4)"
    assert 'SLEEP, COMPILE_CACHE = QWEN_ID, "awq_marlin", False, True' in seg, "no sleep mode (it exists only for snapshots); the compile cache is the start path"


def test_the_core_keeps_an_explicit_memory_REQUEST_with_no_hard_limit():
    """Kept by decision (the experiment's request). A REQUEST only: the tuple (request, limit) form sets the hard limit that OOM-kills."""
    deco = ast.get_source_segment(CORE, _cls("CoreQwen").decorator_list[0])
    assert "memory=CORE_MEMORY_MIB" in deco and "memory=(" not in deco, "a plain request, never the (request, limit) tuple"
    mib = next(n.value.value for n in ast.parse(CORE).body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "CORE_MEMORY_MIB" for t in n.targets))
    assert isinstance(mib, int) and mib <= 64 * 1024, "a request above Modal's per-container maximum is rejected at creation"


def test_the_start_is_one_plain_enter_that_loads_and_warms_and_has_no_restore_phase():
    seg = ast.get_source_segment(CORE, _cls("CoreQwen"))
    assert seg.count("@modal.enter(") == 1 and "@modal.enter()" in seg and "snap=" not in seg
    assert "self._load()" in seg and "self._gen(_PING, _PING_SCHEMA, 16)" in seg
    for gone in ("sleep(level", "wake_up", "_fallback"):
        assert gone not in CORE, f"{gone} belongs to the retired snapshot class"


def test_health_reports_the_plain_start_as_cold_load():
    assert '"restore": getattr(self, "restore", "cold_load")' in CORE and '"fallback_reason"' in CORE


def test_the_experiment_classes_are_not_part_of_the_production_app():
    assert "class Exp" not in CORE, "deploying them would build extra snapshots"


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
