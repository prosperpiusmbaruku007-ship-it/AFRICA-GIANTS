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
