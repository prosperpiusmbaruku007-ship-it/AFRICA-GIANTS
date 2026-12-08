# -*- coding: utf-8 -*-
"""The memory-lean resume (smoke #6 -> #7), each scenario in a CLEAN interpreter (see tests/_resume_trainer_probe.py: importing transformers.Trainer segfaults on Windows inside a long pytest process)."""
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = os.path.join(REPO, "tests", "_resume_trainer_probe.py")


def _run(name):
    out = subprocess.run([sys.executable, PROBE, name], capture_output=True, text=True, timeout=600, cwd=REPO)
    assert out.returncode == 0, (out.stdout[-600:], out.stderr[-800:])
    line = [x for x in out.stdout.splitlines() if x.startswith("PROBE_RESULT ")]
    assert line, out.stdout[-600:]
    return json.loads(line[-1][len("PROBE_RESULT "):]), out.stdout


def test_resume_trainer_stock_path_for_a_non_bitsandbytes_optimizer():
    r, _ = _run("stock")
    assert r["has_optimizer_file"] and r["global_step"] == 4 and r["optimizer_state_restored"], r      # resumed from step 2 with the optimizer state restored


def test_resume_trainer_lean_path_reads_on_cpu_loads_without_moving_and_replaces_the_state():
    r, _ = _run("lean")
    assert r["move_to_device"] is False and r["cpu_maps"] >= 1 and r["placed"] and r["global_step"] == 4, r


def test_resume_optimizer_false_restores_step_and_schedule_but_starts_a_fresh_optimizer():
    r, out = _run("fresh")
    assert r["global_step"] == 3 and "RESUME_OPTIMIZER=False" in out and "starts FRESH" in out, r
    assert r["saved_last_epoch"] >= 2 and r["last_epoch_after"] >= 3, r                   # the LR schedule continued from the checkpoint's position, not from zero
    assert r["optimizer_state_before_resume"] == 0, r


def test_the_probe_is_not_inert_an_unknown_scenario_fails():
    out = subprocess.run([sys.executable, PROBE, "nonsense"], capture_output=True, text=True, timeout=300, cwd=REPO)
    assert out.returncode != 0
