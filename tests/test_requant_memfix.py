# -*- coding: utf-8 -*-
"""The founder's 2026-12-14 setup-cause retry of the v18 step-3 quantize (variant c only): the memory fix (oneshot without saving, 2 GB shards, [mem] log, swap attempt), the save pre-flight ("SAVE WOULD OOM"), and the best_error=inf false positive.
Every refusal is shown to fire and the clean case to pass (R26). Nothing here needs torch, llmcompressor or a GPU."""
import io
import json
import os
import subprocess
import sys
import types

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import requant_mem as RM    # noqa: E402
import requant_step3 as S3  # noqa: E402
import requant_timing as RT  # noqa: E402


# ------------------------------------------------------------------------------------------------------------------ the b detector
GRID0 = "Grid search for model.layers.3.mlp.up_proj:   0%|          | 0/20 [00:00<?, ?it/s, best_error=inf]"
GRID_OK = "Grid search for model.layers.3.mlp.up_proj:  55%|█████▌    | 11/20 [05:54<04:50, 32.25s/it, best_error=0.000812]"


def test_best_error_inf_at_progress_zero_is_not_an_overflow_but_every_real_non_finite_still_is():
    assert S3.flags(GRID0) == [] and S3.flags(GRID0 + "\r" + GRID_OK) == []
    assert RT.flags(GRID0) == ["nonfinite"], "the frozen check-2 detector is unchanged (its notebook pins that file)"
    for bad in ("Grid search for x:   5%|▌ | 1/20 [00:08<02:00, 8.5s/it, best_error=inf]",     # inf once a candidate was scored
                "Grid search for x:  15%|▌ | 3/20 [00:20<02:00, 8.5s/it, best_error=nan]",
                "Grid search for x:   0%|  | 0/20 [00:00<?, ?it/s, best_error=nan]",              # nan is never an initial value
                "loss is nan", "something overflow in fp16", GRID0 + " loss: nan"):
        assert S3.flags(bad) == ["nonfinite"], bad
    assert S3.flags("torch.OutOfMemoryError: CUDA out of memory") == ["oom"]


def test_the_founders_b_log_shape_is_clean_now():
    log = "\n".join([GRID0, GRID_OK, "Grid search for model.layers.4.mlp.up_proj:   0%|          | 0/20 [00:00<?, ?it/s, best_error=inf]\r  5%|▌ | 1/20 [00:08<02:00, 8.5s/it, best_error=0.00081]"])
    assert S3.flags(log) == [] and S3.outcome("exited", 0, S3.flags(log), []) == "ok"


def test_the_retry_rule_is_one_run_then_stop():
    assert S3.RETRY_ORDER == ("c",)
    assert S3.retry_verdict([]) == "RUN c" and S3.retry_verdict([("c", "ok")]) == "DONE"
    for bad in ("overflow", "killed", "failed"):
        assert S3.retry_verdict([("c", bad)]) == "STOP", "no automatic fourth try"
    assert S3.ORDER == ("b", "c") and S3.QUANT_C["variant"] == "gptq" and S3.QUANT_C["offload"] == "cuda" and S3.QUANT_C["num_samples"] == 256     # the pre-registered settings are untouched


# ------------------------------------------------------------------------------------------------------------------ memory helpers
MEMINFO = "MemTotal:       32768000 kB\nMemFree:         1000000 kB\nMemAvailable:    2097152 kB\nSwapTotal:      16777216 kB\nSwapFree:       16777216 kB\n"


def test_meminfo_is_parsed_and_the_line_names_rss_ram_and_swap():
    mi = RM.parse_meminfo(MEMINFO)
    assert mi["available_gb"] == 2.0 and mi["swap_total_gb"] == 16.0 and mi["total_gb"] == 31.25
    ln = RM.mem_line("save", 27.5, mi)
    assert "[mem] save" in ln and "rss 27.5 GB" in ln and "available 2.0 of 31.25" in ln and "swap free 16.0 of 16.0" in ln
    assert RM.parse_meminfo("")["available_gb"] is None


def test_tree_rss_sums_a_process_and_its_children_from_a_fake_proc(tmp_path):
    def mk(pid, ppid, rss_kb):
        d = tmp_path / str(pid)
        d.mkdir()
        (d / "stat").write_text("%d (python) S %d 0 0" % (pid, ppid))
        (d / "status").write_text("Name:\tpython\nVmRSS:\t%d kB\n" % rss_kb)
    mk(100, 1, 1048576)          # 1 GB: the watched parent
    mk(101, 100, 2097152)        # 2 GB: its child
    mk(102, 101, 1048576)        # 1 GB: a grandchild
    mk(200, 1, 8388608)          # 8 GB: an unrelated process, never counted
    assert RM.tree_rss_gb(100, proc=str(tmp_path)) == 4.0
    assert RM.tree_rss_gb(999, proc=str(tmp_path)) == 0.0
    (tmp_path / "self").mkdir()
    (tmp_path / "self" / "status").write_text("VmHWM:\t3145728 kB\nVmRSS:\t1 kB\n")
    assert RM.self_peak_gb(proc=str(tmp_path)) == 3.0


def test_the_mem_logger_prints_every_sample_keeps_the_peak_and_survives_a_failing_reader():
    out, rss = [], iter([1.0, 5.5, 3.0])
    ml = RM.MemLogger(lambda: 42, tag="quantize", printer=out.append, rss=lambda pid: next(rss), meminfo=lambda: RM.parse_meminfo(MEMINFO))
    for _ in range(3):
        ml.sample()
    assert len(out) == 3 and ml.peak_rss_gb == 5.5 and ml.min_available_gb == 2.0 and all(l.startswith("[mem] quantize") for l in out)
    slept = []

    def boom(pid):
        raise RuntimeError("proc vanished")
    ml2 = RM.MemLogger(lambda: 1, printer=out.append, rss=boom, sleep=lambda s: (slept.append(s), ml2.stop()))
    ml2.run()                                       # one failing sample is logged, not raised; the loop ends on stop()
    assert slept == [20] and any("logger error" in l for l in out)


def test_swap_is_attempted_and_a_refusal_is_logged_and_survived():
    calls = []

    def run_ok(cmd, **kw):
        calls.append(cmd[0])
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")
    r = RM.try_swap("/tmp/swapfile", 16, run=run_ok)
    assert r["ok"] and calls == ["fallocate", "chmod", "mkswap", "swapon"] and "16 GB" in r["note"]

    def run_refused(cmd, **kw):
        return types.SimpleNamespace(returncode=(1 if cmd[0] == "swapon" else 0), stdout="", stderr="swapon: Operation not permitted")
    r = RM.try_swap("/tmp/swapfile", 16, run=run_refused)
    assert not r["ok"] and "swapon refused" in r["note"] and "continuing without swap" in r["note"]

    def run_missing(cmd, **kw):
        raise FileNotFoundError(cmd[0])
    assert not RM.try_swap("/x", 1, run=run_missing)["ok"]


def test_the_extrapolation_flags_a_growing_peak_and_passes_a_flat_one():
    steep = RM.extrapolate([(1, 8.0), (2, 9.0)])                       # +1 GB per layer: 9 + 38 = 47 GB
    assert steep["would_oom"] and steep["peak_full_gb"] == 47.0 and steep["slope_gb_per_layer"] == 1.0
    flat = RM.extrapolate([(2, 6.2), (1, 6.0)])                        # order does not matter; +0.2 per layer: 6.2 + 7.6 = 13.8
    assert not flat["would_oom"] and flat["peak_full_gb"] == 13.8
    assert RM.extrapolate([(1, 9.0), (2, 8.0)])["peak_full_gb"] == 8.0 and not RM.extrapolate([(1, 9.0), (2, 8.0)])["would_oom"]      # slope never negative
    edge = RM.extrapolate([(1, 10.0), (2, 10.5)])                      # 10.5 + 19 = 29.5 <= 30
    assert not edge["would_oom"] and RM.extrapolate([(1, 10.0), (2, 10.6)])["would_oom"]      # 29.9 + ... = 10.6 + 0.6*38 = 33.4
    for bad in ([(1, 5.0)], [(2, 5.0), (2, 6.0)], [(1, None), (2, 5.0)]):
        with pytest.raises(ValueError):
            RM.extrapolate(bad)                                         # cannot evaluate is not a pass


# ------------------------------------------------------------------------------------------------------------------ the save path in the variant script
def _variant_src():
    return io.open(os.path.join(REPO, "scripts", "qwen17", "requant_variant.py"), encoding="utf-8").read()


def test_split_save_frees_then_saves_compressed_in_small_shards(monkeypatch):
    import requant_variant as V
    calls = []

    class Model:
        def save_pretrained(self, d, **kw):
            calls.append((d, kw))
        save_pretrained._overridden = True
    pkg = {}
    for name in ("llmcompressor", "llmcompressor.transformers", "llmcompressor.transformers.compression"):
        pkg[name] = types.ModuleType(name)
    leaf = types.ModuleType("llmcompressor.transformers.compression.compressed_tensors_utils")
    wrapped = []
    leaf.modify_save_pretrained = lambda m: wrapped.append(m)
    pkg[leaf.__name__] = leaf
    for k, v in pkg.items():
        monkeypatch.setitem(sys.modules, k, v)
    kw = {"dataset": object(), "recipe": object(), "model": "x"}
    logs = []
    m = Model()
    m.save_pretrained = types.MethodType(lambda self, d, **k: calls.append((d, k)), m)       # not wrapped yet: the function must wrap it
    V.split_save(m, kw, {"save_dir": os.path.join(REPO, "scratch", "_split_save_test")}, logs.append)
    assert "dataset" not in kw and "recipe" not in kw, "the calibration data is released before the save"
    assert wrapped == [m], "an unwrapped model is wrapped (llmcompressor's own compressing save_pretrained)"
    assert calls and calls[0][1] == {"save_compressed": True, "max_shard_size": "2GB"}
    assert any("[save] begin" in l for l in logs) and any("[save] end" in l for l in logs)
    try:
        os.rmdir(os.path.join(REPO, "scratch", "_split_save_test"))
    except OSError:
        pass


def test_run_saves_through_split_save_without_output_dir_and_the_old_route_is_unchanged():
    src = _variant_src()
    assert 'if cfg.get("save_dir") and not cfg.get("save_split"):\n        kw.update(output_dir=cfg["save_dir"], save_compressed=True)' in src.replace("\r\n", "\n"), "oneshot must NOT save inside itself when save_split is on (its default shard size is 20 GB)"
    assert 'if cfg.get("save_dir") and cfg.get("save_split"):' in src and "split_save(out_model, kw, cfg, log)" in src and "out_model = oneshot(**kw)" in src
    assert "PEAK_RSS_GB" in src and "RM.MemLogger(" in src and "import requant_mem" in src
    code = "import os, sys; sys.path.insert(0, %r); b = dict(os.environ); import requant_variant, requant_mem, requant_step3; assert dict(os.environ) == b" % os.path.join(REPO, "scripts", "qwen17")
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr                                         # R40: importing sets nothing up


# ------------------------------------------------------------------------------------------------------------------ the notebook, dry-executed
def _cells():
    d = json.load(io.open(os.path.join(REPO, "qwen17_kaggle", "requant_qwen17.ipynb"), encoding="utf-8"))
    return ["".join(c["source"]) for c in d["cells"]]


class _Proc:
    _n = 1000

    def __init__(self, peaks, log_path, rc, make_shards, record):
        _Proc._n += 1
        self.pid, self._rc = _Proc._n, rc
        cfg = json.load(open(record["cfg_path"], encoding="utf-8"))
        record["cfgs"].append(cfg)
        kind = "slice" if "slice" in cfg["model_dir"] else "full"
        peak = peaks[len([c for c in record["cfgs"] if "slice" in c["model_dir"]]) - 1] if kind == "slice" else 20.0
        with open(log_path, "w") as f:
            f.write("(41/41): Propagating: 100%%\n[save] begin\n[save] end: 3.0 s\nPEAK_RSS_GB self=%s sampled=%s min_available_gb=1.0\n" % (peak, peak))
        if make_shards:
            os.makedirs(cfg["save_dir"], exist_ok=True)
            open(os.path.join(cfg["save_dir"], "model-00001-of-00002.safetensors"), "wb").write(b"x")

    def wait(self, timeout=None):
        return self._rc

    def poll(self):
        return self._rc


def _exec_cell6(tmp_path, monkeypatch, peaks, rc=0, make_shards=True, full_exit=0, upload=None):
    import requant_slice as RSL
    import requant_quantize as RQ
    import report_upload as RU
    monkeypatch.setattr(RSL, "make", lambda base, out, n, log=print: (os.makedirs(out, exist_ok=True), {"bytes": 123 * n, "layers": n})[1])
    monkeypatch.setattr(RQ, "check_output", lambda d: (True, "ok"))
    uploads = [] if upload is None else upload
    monkeypatch.setattr(RU, "upload_run", lambda work, label, token, **k: (uploads.append((work, label)), {"repo": "r", "prefix": "p", "commit": "c"})[1])
    record = {"cfgs": [], "cfg_path": None, "runs": []}
    big = tmp_path / "big"
    work = tmp_path / "work"
    for d in (big, work, tmp_path / "repo"):
        d.mkdir()

    def popen(cmd, **kw):
        record["cfg_path"] = cmd[2]
        return _Proc(peaks, kw["stdout"].name, (rc if "slice" in json.load(open(cmd[2]))["model_dir"] else full_exit), make_shards, record)
    fake_sub = types.SimpleNamespace(Popen=popen, TimeoutExpired=subprocess.TimeoutExpired, STDOUT=subprocess.STDOUT,
                                     run=lambda *a, **k: types.SimpleNamespace(returncode=0, stdout=json.dumps({"layers_checked": 40, "tensors_checked": 9, "bad_layers": [], "bad_tensors": []}) + "\n", stderr=""))
    ns = {"os": os, "sys": sys, "json": json, "time": __import__("time"), "subprocess": fake_sub, "BIG": str(big), "WORK": str(work), "MERGED": str(big / "merged"), "REPO_DIR": str(tmp_path / "repo"), "TOKEN": "t", "LABEL": "requant_v18",
          "ENV_L": {"vpy": "python"}, "S3": S3,
          "RW": types.SimpleNamespace(monitor=lambda poll, kill, read, **k: {"ended": "exited", "exit_code": poll(), "layers_started": 41, "total_layers": 41, "seconds_per_layer": 70.0, "projected_total_h": 0.8, "monitor_s": 5, "idle_s": 0, "log_tail": read()[-800:]},
                                      kill_tree=lambda p: None),
          "RG": types.SimpleNamespace(log_shows_cpu=lambda log: [])}
    monkeypatch.setattr(RM, "try_swap", lambda path, gb, run=None: {"ok": False, "steps": [], "note": "swap NOT enabled (swapon refused: test); continuing without swap"})
    cell = _cells()[5]
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(RM.MemLogger, "start", lambda self: None)            # no thread in a dry run
        exec(compile(cell, "cell6", "exec"), ns)
    return ns, record, uploads, work


def test_cell6_dry_run_clean_case_runs_the_preflight_then_ONE_variant_c_with_the_split_save(tmp_path, monkeypatch):
    ns, rec, _up, work = _exec_cell6(tmp_path, monkeypatch, peaks=[6.0, 6.2])
    cfgs = rec["cfgs"]
    assert [("slice" in c["model_dir"]) for c in cfgs] == [True, True, False], "1-layer and 2-layer slice first, then the full run"
    assert all(c["variant"] == "gptq" and c["save_split"] is True and c["max_shard_size"] == "2GB" and c["offload"] == "cuda" and c["scheme"] == "W4A16_ASYM" for c in cfgs)
    assert [c["num_samples"] for c in cfgs] == [8, 8, 256] and cfgs[2]["max_seq_length"] == 2048 and cfgs[2]["load"] == "path"
    assert ns["PF"]["peak_full_gb"] == 13.8 and not ns["PF"]["would_oom"]
    assert [h for h in ns["HIST"]] == [("c", "ok")] and ns["VARIANT_USED"] == "c"
    runs = json.load(open(work / "requant_runs.json"))
    assert runs["runs"][0]["peak_rss_gb"] == 20.0 and "swap" in runs["runs"][0] and runs["projection"]["peak_full_gb"] == 13.8


def test_cell6_stops_with_SAVE_WOULD_OOM_before_the_full_quantize_and_uploads_the_report(tmp_path, monkeypatch):
    with pytest.raises(SystemExit) as e:
        _exec_cell6(tmp_path, monkeypatch, peaks=[8.0, 9.0])               # +1 GB per layer: 47 GB
    assert "SAVE WOULD OOM" in str(e.value) and "47.0" in str(e.value)
    # positive control: the same dry run with a flat peak does NOT stop (test above); the stop must also have kept the full quantize from starting
    work = tmp_path / "work"
    assert json.load(open(work / "requant_runs.json"))["verdict"] == "SAVE WOULD OOM"
    assert os.path.exists(work / "smoke_out" / "requant_runs.json"), "the logs are copied where the report allowlist reads them"


def test_cell6_a_failing_slice_or_a_missing_peak_is_a_stop_not_a_pass(tmp_path, monkeypatch):
    with pytest.raises(SystemExit) as e:
        _exec_cell6(tmp_path, monkeypatch, peaks=[6.0, 6.2], rc=1)
    assert "SAVE PRE-FLIGHT FAILED" in str(e.value)
    with pytest.raises(SystemExit) as e2:
        _exec_cell6(tmp_path / "b" if (tmp_path / "b").mkdir() is None else tmp_path, monkeypatch, peaks=[6.0, 6.2], make_shards=False)
    assert "SAVE PRE-FLIGHT FAILED" in str(e2.value)


def test_cell6_a_failed_retry_stops_with_no_fourth_try_and_uploads_the_logs(tmp_path, monkeypatch):
    uploads = []
    with pytest.raises(SystemExit) as e:
        _exec_cell6(tmp_path, monkeypatch, peaks=[6.0, 6.2], full_exit=-9, upload=uploads)
    assert "STOP (founder's one setup-cause retry" in str(e.value) and "No automatic fourth try" in str(e.value)
    assert uploads and uploads[0][1] == "requant_v18", "the logs are uploaded so the next failure is diagnosable"


def test_the_regenerated_notebook_is_pinned_and_still_the_same_adapter_dataset_and_repo():
    cells = _cells()
    src = "".join(cells)
    cand = json.load(io.open(os.path.join(REPO, "docs", "decisions", "2026-12-14_v18_candidate.json"), encoding="utf-8"))
    assert 'ADAPTER_REVISION = "%s"' % cand["adapter_revision"] in src and 'MODEL_REPO       = "prospAprospA007/africa-giants-v18-w4a16"' in src
    assert cand["dataset_sha256"].startswith("2928ea8c55b5") and "requant_mem.py" in src and "requant_slice.py" in src
    import hashlib
    for rel in ("scripts/qwen17/requant_mem.py", "scripts/qwen17/requant_slice.py", "scripts/qwen17/requant_step3.py", "scripts/qwen17/requant_variant.py"):
        assert hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() in src, "stale pin: " + rel
    assert "SAVE WOULD OOM" in cells[5] and "S3.nonfinite_in_log" in cells[5] and "AWQ" not in cells[5].split("def run_one")[1].split("run_one(S3.RETRY_ORDER")[0]
