# -*- coding: utf-8 -*-
"""The requant PIPELINE CHECK (founder, 2026-12-12): torch/CUDA match, the GPU check, the progress parser and projection, the watchdogs, and the two notebooks. Each limb is planted both ways (R26)."""
import hashlib
import io
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import llmc_env as LE            # noqa: E402
import requant_gpu as RG         # noqa: E402
import requant_quantize as RQ    # noqa: E402
import requant_watch as RW       # noqa: E402


def test_the_driver_cuda_is_read_and_the_torch_backend_is_one_the_driver_can_run():
    hdr = "| NVIDIA-SMI 535.129.03   Driver Version: 535.129.03   CUDA Version: 12.2     |"
    assert RG.parse_driver_cuda(hdr) == (12, 2) and RG.parse_driver_cuda("nothing") is None
    b, note = RG.pick_backend((12, 2))
    assert b == "cu126" and "minor-version" in note
    assert RG.pick_backend((12, 6))[0] == "cu126" and RG.pick_backend((12, 9))[0] == "cu128" and RG.pick_backend((13, 0))[0] == "cu130"
    assert RG.pick_backend((11, 8))[0] is None and RG.pick_backend(None)[0] is None, "no wheel for a driver older than 12.0, and an unreadable driver is never guessed"


def test_the_llmc_env_pins_the_torch_backend_in_the_pre_flight_the_torch_step_and_the_install():
    flat = [" ".join(c) for _, c in LE.build_commands("/v", "0.15.0", python_exe="py", torch_backend="cu126")]
    names = [n for n, _ in LE.build_commands("/v", "0.15.0", python_exe="py", torch_backend="cu126")]
    assert sum("--torch-backend cu126" in f for f in flat) == 3
    assert names[2].startswith("pre-flight") and names[3].startswith("install the torch build") and names[4].startswith("install into")
    plain = [" ".join(c) for _, c in LE.build_commands("/v", "0.15.0", python_exe="py")]
    assert not any("torch-backend" in f for f in plain) and len(plain) == 5, "without a backend the original five commands are unchanged"


def test_the_gpu_check_fires_on_a_cpu_only_torch_a_wrong_card_and_a_failed_matmul_and_passes_a_t4():
    good = {"torch": "2.10.0", "torch_cuda": "12.6", "cuda_available": True, "devices": ["Tesla T4", "Tesla T4"], "matmul_ok": True}
    assert RG.evaluate_check(good, want_gpus=2) == []
    assert any("is_available" in p for p in RG.evaluate_check(dict(good, cuda_available=False, devices=[])))
    assert any("T4" in p for p in RG.evaluate_check(dict(good, devices=["NVIDIA A100", "NVIDIA A100"])))
    assert any("matmul" in p for p in RG.evaluate_check(dict(good, matmul_ok=False)))
    assert RG.evaluate_check({"error": "no torch"}) and any("1 GPU" in p or "sees 1" in p for p in RG.evaluate_check(dict(good, devices=["Tesla T4"]), want_gpus=2))


def test_the_no_accelerator_line_is_recognised_and_a_clean_log_is_not():
    assert RG.log_shows_cpu("INFO x\nNo accelerator available!\n")
    assert RG.log_shows_cpu("the model will run on CPU: falling back to cpu")
    assert RG.log_shows_cpu("[quantize] torch 2.10, cuda available: True\n(1/40): Calibrating\n") == []


def test_the_quantizer_refuses_to_run_without_a_gpu_unless_told_otherwise():
    src = io.open(os.path.join(REPO, "scripts", "qwen17", "requant_quantize.py"), encoding="utf-8").read()
    assert 'cfg.get("require_cuda", True)' in src and "No accelerator" in src and "torch.cuda.is_available()" in src
    assert RQ.build_recipe_spec()["quantization"]["scheme"] == "W4A16_ASYM", "the recipe is untouched"


LOG = "Preparing cache: 100%\n(1/40): Calibrating\n(1/40): Propagating\n(2/40): Calibrating\n(2/40): Propagating\n(3/40): Calibrating\n"


def test_the_layer_markers_are_parsed_in_both_forms_and_noise_is_ignored():
    m = RW.parse_markers(LOG)
    assert m[0] == ("calibrate", 1, 40) and ("propagate", 2, 40) in m and m[-1] == ("calibrate", 3, 40)
    assert RW.parse_markers("Calibrating layers: 7/40 [01:20]")[0] == ("calibrate", 7, 40)
    assert RW.parse_markers("loading 3/4 shards\nepoch 1/3") == [] and RW.parse_markers("") == []


class Clock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s


def test_the_projection_comes_from_layers_one_and_two_and_is_none_before():
    c = Clock()
    P = RW.Progress(now=c.now)
    P.feed("(1/40): Calibrating\n"); c.t = 90
    P.feed("(1/40): Calibrating\n(2/40): Calibrating\n"); c.t = 180
    assert P.projected_total_h() is None, "two layers started is not two layers timed"
    P.feed("(3/40): Calibrating\n")
    assert abs(P.seconds_per_layer() - 90.0) < 1e-6 and abs(P.projected_total_h() - 90.0 * 40 / 3600) < 1e-6


def _run(script, **kw):
    """script: {time_s: log_text_after_that_time}; poll returns None until 'exit_at'."""
    c = Clock()
    killed = []
    steps = sorted(script.items())

    def read():
        txt = ""
        for t, s in steps:
            if c.t >= t:
                txt = s
        return txt
    exit_at = kw.pop("exit_at", None)
    res = RW.monitor(lambda: (0 if exit_at is not None and c.t >= exit_at else None), lambda: killed.append(c.t), read, now=c.now, sleep=c.sleep, printer=lambda *a: None, every_s=10, **kw)
    return res, killed


def test_the_monitor_kills_a_stalled_quantizer_a_too_slow_one_and_one_with_no_markers_and_lets_a_finishing_one_end():
    log3 = "(1/40): Calibrating\n"
    r, k = _run({0: "", 5: log3}, max_idle_s=1500)
    assert r["ended"] == "stalled" and k, "no new layer for 25 minutes: killed"
    slow = {0: "(1/40): Calibrating\n", 600: "(1/40): Calibrating\n(2/40): Calibrating\n", 1200: "(1/40): Calibrating\n(2/40): Calibrating\n(3/40): Calibrating\n"}
    r, k = _run(slow, max_idle_s=1500, max_projected_h=3.5)
    assert r["ended"] == "too_slow" and r["projected_total_h"] > 3.5 and k, "600 s a layer x 40 = 6.7 h"
    fast = {0: "(1/40): Calibrating\n", 60: "(1/40): Calibrating\n(2/40): Calibrating\n", 120: "(1/40): Calibrating\n(2/40): Calibrating\n(3/40): Calibrating\n"}
    r, k = _run(fast, max_idle_s=1500, max_projected_h=3.5, stop_after_projection=True)
    assert r["ended"] == "projected" and abs(r["projected_total_h"] - 60 * 40 / 3600) < 0.02 and k
    r, k = _run({0: "loading shards 1/4"}, max_idle_s=1500, no_marker_grace_s=600)
    assert r["ended"] == "no_progress_markers" and r["projected_total_h"] is None and k, "no markers: reported, never an invented projection"
    r, k = _run(fast, exit_at=130, max_idle_s=1500, max_projected_h=3.5)
    assert r["ended"] == "exited" and not k, "a quantizer that finishes is not killed"
    r, k = _run({0: ""}, max_idle_s=1500, stop_flag=lambda: True)
    assert r["ended"] == "watchdog" and k


def test_the_global_watchdog_fires_once_at_the_limit_kills_the_children_and_records_where_it_was():
    c = Clock()
    fired = []

    class Child:
        def __init__(self):
            self.pid, self.dead = 99999999, False

        def poll(self):
            return None

    kid = Child()
    killed = []
    orig = RW.kill_tree
    RW.kill_tree = lambda p: killed.append(p)
    try:
        W = RW.Watchdog(1800, now=c.now, on_fire=lambda w: fired.append(w))
        W.set_stage("2_tiny"); W.register(kid)
        c.t = 1799
        assert W.check() is False and not W.fired and not killed, "before the limit nothing happens"
        c.t = 1801
        assert W.check() is True and W.fired and killed == [kid] and fired == ["2_tiny"] and W.where == "2_tiny"
        assert W.check() is False and len(killed) == 1, "fires once"
    finally:
        RW.kill_tree = orig


def _nb(name):
    return json.load(io.open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))


def test_both_notebooks_pin_the_current_files_and_the_check_notebook_has_the_pre_registered_shape():
    for name in ("requant_check_qwen17.ipynb", "requant_qwen17.ipynb"):
        src = "".join("".join(c["source"]) for c in _nb(name)["cells"])
        for rel in ("scripts/qwen17/requant_quantize.py", "scripts/qwen17/requant_gpu.py", "scripts/qwen17/requant_watch.py", "scripts/qwen17/llmc_env.py"):
            h = hashlib.sha256(io.open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
            assert h in src, "%s pins a stale %s: regenerate it" % (name, rel)
    chk = "".join("".join(c["source"]) for c in _nb("requant_check_qwen17.ipynb")["cells"])
    for must in ("BUDGET_MIN       = 30", 'TINY_MODEL       = "Qwen/Qwen3-0.6B"', 'BASE_MODEL       = "Qwen/Qwen3-14B"', "RW.Watchdog(BUDGET_MIN * 60", "projected full quantize", "start_new_session=True",
                 "RG.log_shows_cpu", "RU.upload_run(WORK, LABEL, TOKEN)", "--check", "preflight_and_install(VENV_L, LLMC_VERSION, torch_backend=BACKEND"):
        assert must in chk, must


def test_the_main_notebook_has_the_gpu_preflight_before_any_download_and_the_streamed_watchdogged_quantize():
    cells = ["".join(c["source"]) for c in _nb("requant_qwen17.ipynb")["cells"]]
    i_gpu = next(i for i, c in enumerate(cells) if "GPU PRE-FLIGHT FAILED in the" in c)
    i_dl = next(i for i, c in enumerate(cells) if "snapshot_download(BASE_MODEL" in c)
    assert i_gpu < i_dl and cells[i_gpu].index("GPU PRE-FLIGHT FAILED in the") < cells[i_gpu].index("--preflight-recipe")
    q = next(c for c in cells if "RW.monitor(" in c)
    assert ("max_idle_s=25 * 60" in q and "max_projected_h=3.5" in q or "max_idle_s=S3.MAX_IDLE_S" in q and "max_projected_h=S3.MAX_PROJECTED_H" in q) and "start_new_session=True" in q and "RG.log_shows_cpu" in q      # step 3 (2026-12-12) reads the 25 min / 3.5 h from requant_step3, where a test pins them


def test_the_notebooks_set_no_environment_at_import_of_the_new_modules():
    code = "import os, sys; sys.path.insert(0, %r); b = dict(os.environ); import requant_gpu, requant_watch, requant_tiny; assert dict(os.environ) == b" % os.path.join(REPO, "scripts", "qwen17")
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
