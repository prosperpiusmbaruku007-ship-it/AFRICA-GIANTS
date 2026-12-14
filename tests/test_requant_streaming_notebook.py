# -*- coding: utf-8 -*-
"""Cell 6 of the v18 step-3 notebook after the founder's 2026-12-14b decision (a STREAMING save that never holds two copies), dry-executed against a fake process layer: the order of the children, every stop (SAVE PRE-FLIGHT FAILED, SAVE WOULD OOM, a failed write / pack / vLLM
load, the 3 h cap), the report upload on every stop, and that no later step starts after a failure. Nothing here needs torch, llmcompressor, vLLM or a GPU (R26: each refusal fires, the clean case passes)."""
import io
import json
import os
import subprocess
import sys
import time
import types

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import requant_mem as RM    # noqa: E402
import requant_step3 as S3  # noqa: E402
import requant_timing as RT  # noqa: E402


def _cell6():
    d = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "requant_qwen17.ipynb"), encoding="utf-8"))
    return "".join(d["cells"][5]["source"])


class Scenario(object):
    """What the fake children do. peaks[n][phase] = peak GB for the n-layer slice; full = peaks for the full model; `fail` = {(kind, where): exit code} with kind in variant / pack / vllm and where in slice / full."""

    def __init__(self, peaks=None, fail=None, vllm_reply="Habari", full_variant_exit=0):
        self.peaks = peaks or {1: {"quantize": 6.0, "write": 6.2, "pack": 2.0, "vllm": 4.0}, 2: {"quantize": 7.8, "write": 6.3, "pack": 2.1, "vllm": 4.2}}
        self.fail, self.vllm_reply, self.full_variant_exit = fail or {}, vllm_reply, full_variant_exit
        self.calls = []


class _Proc(object):
    _n = 5000

    def __init__(self, argv, kw, sc):
        _Proc._n += 1
        self.pid = _Proc._n
        script = os.path.basename(argv[1])
        log = kw["stdout"].name
        where, rc, text = "slice", 0, ""
        if script == "requant_variant.py":
            cfg = json.load(open(argv[2], encoding="utf-8"))
            where = "slice" if "slice" in cfg["model_dir"] else "full"
            n = 2 if "slice2" in cfg["model_dir"] else 1
            pk = sc.peaks[n] if where == "slice" else {"quantize": 25.0, "write": 28.0}
            rc = sc.fail.get(("variant", where), sc.full_variant_exit if where == "full" else 0)
            assert cfg["save_stream"] is True and "save_dir" not in cfg and "save_split" not in cfg, "the quantize child must NOT save inside oneshot"
            text = "(41/41): Propagating: 100%%\nPHASE quantize peak=%s start=1 end=%s\nPHASE write peak=%s start=%s end=1\n" % (pk["quantize"], pk["quantize"], pk["write"], pk["quantize"])
            if rc == 0 and "write" in pk:
                os.makedirs(cfg["stream_dir"], exist_ok=True)
                open(os.path.join(cfg["stream_dir"], "requant_stream_manifest.json"), "w").write("{}")
                open(os.path.join(cfg["stream_dir"], "stream-layer_000.safetensors"), "wb").write(b"x")
            sc.calls.append(("variant", where, cfg["num_samples"], cfg["model_dir"]))
        elif script == "requant_stream.py":
            cfg = json.load(open(argv[3], encoding="utf-8"))
            where = "slice" if "_s" in os.path.basename(cfg["stream_dir"]) else "full"
            n = 2 if cfg["stream_dir"].endswith("s2") else 1
            pk = sc.peaks[n]["pack"] if where == "slice" else 3.0
            rc = sc.fail.get(("pack", where), 0)
            text = "PHASE pack peak=%s start=1 end=1\n" % pk + ("PACK_OK packed_modules=7\n" if rc == 0 else "Traceback boom\n")
            assert cfg["delete_input"] is True
            if rc == 0:
                os.makedirs(cfg["out_dir"], exist_ok=True)
                open(os.path.join(cfg["out_dir"], "model-layer_000.safetensors"), "wb").write(b"x")
            sc.calls.append(("pack", where))
        elif script == "requant_vllm_check.py":
            where = "slice" if "packed_s" in argv[2] else "full"
            n = 2 if argv[2].endswith("s2") else 1
            pk = sc.peaks[n]["vllm"] if where == "slice" else 12.0
            rc = sc.fail.get(("vllm", where), 0)
            text = "PHASE vllm peak=%s start=1 end=1\n" % pk + ("VLLM_CHECK_OK tokens=5\nMarlinLinearKernel for CompressedTensorsWNA16\n" if rc == 0 else "ValueError cannot load\n")
            if rc == 0:
                json.dump({"text": sc.vllm_reply, "n_tokens": 5}, open(argv[3], "w"))
            sc.calls.append(("vllm", where, argv[4]))
        else:
            raise AssertionError("unexpected child " + script)
        open(log, "w").write(text)
        self._rc = rc

    def wait(self, timeout=None):
        return self._rc

    def poll(self):
        return self._rc


def run_cell(tmp_path, monkeypatch, sc, elapsed_s=0.0):
    import requant_slice as RSL
    import requant_quantize as RQ
    import report_upload as RU
    monkeypatch.setattr(RSL, "make", lambda base, out, n, log=print: (os.makedirs(out, exist_ok=True), {"bytes": 100 * n, "layers": n})[1])
    monkeypatch.setattr(RQ, "check_output", lambda d: (True, "ok: 2 shards, 11.0 GB"))
    uploads = []
    monkeypatch.setattr(RU, "upload_run", lambda work, label, token, **k: (uploads.append((work, label)), {"repo": "r", "prefix": "p", "commit": "c"})[1])
    big, work, repo = tmp_path / "big", tmp_path / "work", tmp_path / "repo"
    for d in (big, work, repo, big / "merged"):
        d.mkdir(exist_ok=True)

    def popen(argv, **kw):
        return _Proc(argv, kw, sc)
    fake_sub = types.SimpleNamespace(Popen=popen, TimeoutExpired=subprocess.TimeoutExpired, STDOUT=subprocess.STDOUT,
                                     run=lambda *a, **k: types.SimpleNamespace(returncode=0, stdout=json.dumps({"layers_checked": 40, "tensors_checked": 9, "bad_layers": [], "bad_tensors": []}) + "\n", stderr=""))

    def monitor(poll, kill, read, stop_flag=lambda: False, **k):
        if stop_flag():
            return {"ended": "watchdog", "exit_code": None, "layers_started": 12, "total_layers": 41, "seconds_per_layer": 70.0, "projected_total_h": 0.8, "monitor_s": 5, "idle_s": 0, "log_tail": read()[-800:]}
        return {"ended": "exited", "exit_code": poll(), "layers_started": 41, "total_layers": 41, "seconds_per_layer": 70.0, "projected_total_h": 0.8, "monitor_s": 5, "idle_s": 0, "log_tail": read()[-800:]}
    ns = {"os": os, "sys": sys, "json": json, "time": time, "subprocess": fake_sub, "BIG": str(big), "WORK": str(work), "MERGED": str(big / "merged"), "REPO_DIR": str(repo), "TOKEN": "t", "LABEL": "requant_v18",
          "ENV_L": {"vpy": "llmc-python"}, "ENV_V": {"vpy": "vllm-python"}, "S3": S3, "RT": RT, "T0": time.time() - elapsed_s, "SESSION_LIMIT_HOURS": 3.0,
          "RW": types.SimpleNamespace(monitor=monitor, kill_tree=lambda p: None), "RG": types.SimpleNamespace(log_shows_cpu=lambda log: [])}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(RM.MemLogger, "start", lambda self: None)
        try:
            exec(compile(_cell6(), "cell6", "exec"), ns)
            err = None
        except SystemExit as e:
            err = str(e)
    return ns, err, uploads, work, big


def test_clean_run_goes_preflight_1_2_then_the_full_chain_in_order_and_gates_the_three_new_steps(tmp_path, monkeypatch):
    sc = Scenario()
    ns, err, uploads, work, big = run_cell(tmp_path, monkeypatch, sc)
    assert err is None and not uploads
    assert [c[:2] for c in sc.calls] == [("variant", "slice"), ("pack", "slice"), ("vllm", "slice")] * 2 + [("variant", "full"), ("pack", "full"), ("vllm", "full")]
    assert [c[2] for c in sc.calls if c[0] == "variant"] == [8, 8, 256], "slices use 8 calibration texts, the full run the pinned 256"
    assert [c[2] for c in sc.calls if c[0] == "vllm"] == ["0.5", "0.5", "0.85"]
    pf = ns["PF"]
    assert set(pf["steps"]) == {"quantize", "write", "pack", "vllm"} and [k for k, v in pf["steps"].items() if v["gated"]] == ["pack", "vllm", "write"] and not pf["would_oom"] and pf["limit_gb"] == 29.0
    assert pf["steps"]["quantize"]["peak_full_gb"] > 29.0 and not pf["steps"]["quantize"]["gated"], "quantize projects high from slice size alone but is reported, not gated"
    assert ns["VARIANT_USED"] == "c" and ns["HIST"] == [("c", "ok")] and not os.path.exists(big / "merged"), "the merged copy is deleted once the stream shards exist"
    runs = json.load(open(work / "requant_runs.json"))["runs"][0]
    assert runs["phases"]["write"]["peak_gb"] == 28.0 and runs["vllm_reply"] == "Habari" and runs["finite"]["bad_layers"] == []


def test_save_would_oom_when_a_gated_step_projects_over_29_gb_and_the_full_quantize_never_starts(tmp_path, monkeypatch):
    sc = Scenario(peaks={1: {"quantize": 6.0, "write": 6.0, "pack": 2.0, "vllm": 4.0}, 2: {"quantize": 7.0, "write": 7.0, "pack": 2.1, "vllm": 4.1}})      # write grows 1 GB per layer: 7 + 38 = 45 GB
    ns, err, uploads, work, big = run_cell(tmp_path, monkeypatch, sc)
    assert err and "SAVE WOULD OOM" in err and "write" in err and "45.0" in err and "vllm-awq" in err.replace("_", "-")
    assert ("variant", "full") not in [c[:2] for c in sc.calls], "no full quantize after a failed pre-flight"
    assert uploads and json.load(open(work / "requant_runs.json"))["verdict"] == "SAVE WOULD OOM" and os.path.exists(work / "smoke_out" / "requant_preflight.json")


def test_a_high_quantize_projection_alone_does_not_stop_the_run_but_a_high_pack_or_vllm_projection_does(tmp_path, monkeypatch):
    for step in ("pack", "vllm"):
        p1 = {"quantize": 6.0, "write": 6.0, "pack": 2.0, "vllm": 4.0}
        p2 = dict(p1, quantize=7.0, write=6.1)
        p2[step] = p1[step] + 1.0
        sub = tmp_path / step
        sub.mkdir()
        sc = Scenario(peaks={1: p1, 2: p2})
        ns, err, up, work, big = run_cell(sub, monkeypatch, sc)
        assert err and "SAVE WOULD OOM" in err and step in err, step


@pytest.mark.parametrize("kind", ["variant", "pack", "vllm"])
def test_a_failing_pre_flight_step_stops_with_the_cause_and_uploads_the_logs(tmp_path, monkeypatch, kind):
    sc = Scenario(fail={(kind, "slice"): 1})
    ns, err, uploads, work, big = run_cell(tmp_path, monkeypatch, sc)
    assert err and "SAVE PRE-FLIGHT FAILED" in err and uploads, err
    assert ("variant", "full") not in [c[:2] for c in sc.calls]
    assert kind != "variant" or ("pack", "slice") not in sc.calls, "no later step runs after a failure"


@pytest.mark.parametrize("kind,later", [("variant", "pack"), ("pack", "vllm"), ("vllm", None)])
def test_a_failure_in_the_full_chain_is_a_stop_with_no_upload_of_the_model_and_no_later_step(tmp_path, monkeypatch, kind, later):
    sc = Scenario(fail={(kind, "full"): 1})
    ns, err, uploads, work, big = run_cell(tmp_path, monkeypatch, sc)
    assert err and "STOP (the one streaming-save attempt failed)" in err and "vllm_awq" in err and uploads
    assert "VARIANT_USED" not in ns, "the model is never marked usable"
    if later:
        assert (later, "full") not in [c[:2] for c in sc.calls]
    assert json.load(open(work / "requant_runs.json"))["verdict"] == "STOP"


def test_a_sigkilled_quantize_is_a_stop(tmp_path, monkeypatch):
    sc = Scenario(full_variant_exit=-9)
    ns, err, uploads, work, big = run_cell(tmp_path, monkeypatch, sc)
    assert err and "STOP" in err and ("pack", "full") not in [c[:2] for c in sc.calls]


def test_the_three_hour_cap_kills_the_full_quantize(tmp_path, monkeypatch):
    sc = Scenario()
    ns, err, uploads, work, big = run_cell(tmp_path, monkeypatch, sc, elapsed_s=4 * 3600)
    assert err and "STOP" in err and ("pack", "full") not in [c[:2] for c in sc.calls]
    rec = json.load(open(work / "requant_runs.json"))["runs"][0]
    assert rec["ended"] == "watchdog" and rec["outcome"] in ("failed", "killed")


def test_cell1_pins_and_caps_and_the_children_are_the_pinned_scripts():
    d = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "requant_qwen17.ipynb"), encoding="utf-8"))
    src = "".join("".join(c["source"]) for c in d["cells"])
    cand = json.load(io.open(os.path.join(REPO, "docs", "decisions", "2026-12-14_v18_candidate.json"), encoding="utf-8"))
    assert 'ADAPTER_REVISION = "%s"' % cand["adapter_revision"] in src and 'ADAPTER_SUBDIR   = "adapter_v18"' in src and 'MODEL_REPO       = "prospAprospA007/africa-giants-v18-w4a16"' in src and 'VARIANT_ORDER    = ["c"]' in src
    assert "SESSION_LIMIT_HOURS = 3.0" in src and "MIN_FREE_DISK_GB = 75" in src and "MAX_IDLE_MIN     = 25" in src and "MAX_PROJECTED_H  = 3.5" in src
    import hashlib
    for rel in ("requant_stream.py", "requant_vllm_check.py", "requant_variant.py", "requant_mem.py", "requant_step3.py", "requant_slice.py"):
        assert hashlib.sha256(io.open(os.path.join(REPO, "scripts", "qwen17", rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() in src, "stale pin: " + rel
    c6 = d["cells"][5]["source"]
    c6 = "".join(c6)
    assert "save_pretrained" not in c6.replace("no save_pretrained", "") and "RST.stream_write" not in c6, "the notebook never saves the whole model itself"
    assert 'LLMC_VERSION     = "0.15.0"' in src and "limit_gb=29.0" in c6
