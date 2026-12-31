# -*- coding: utf-8 -*-
"""The relayed v21 training result: read by the signed stop rules, pinned in the DEV cell, and accepted by the stage-2 generator, which still refuses to write the real notebook before the DEV PASS."""
import io
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
import make_v21_dev_cell as M  # noqa: E402
import make_v21_notebook as NB  # noqa: E402
import v21_train_run as T  # noqa: E402

RES = json.load(io.open(os.path.join(REPO, "eval", "results", "v21_training_result.json"), encoding="utf-8"))
ADAPTER = {k: RES[k] for k in ("adapter_revision", "adapter_weights_sha256")}


def test_the_relayed_losses_fire_no_signed_stop_rule():
    e = RES["eval_loss"]
    hist = [{"step": 100, "loss": 0.5}, {"step": e["min_step"], "eval_loss": e["min"]}, {"step": e["peak_step"], "eval_loss": e["peak"]}, {"step": 1200, "eval_loss": e["peak"]}, {"step": 1900, "eval_loss": e["final"]}]
    assert T.stop_decision(hist) is None and round(e["peak"] / e["min"] - 1, 3) == 0.176 and round(e["final"] / e["min"] - 1, 3) == 0.132
    hist[2]["eval_loss"] = hist[3]["eval_loss"] = 1.26 * e["min"]
    assert T.stop_decision(hist)["rule"] == "ii"                                                            # POSITIVE CONTROL
    rows = sum(1 for l in io.open(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl"), encoding="utf-8") if l.strip())
    assert RES["steps"] == RES["max_steps"] == RES["epochs"] * rows // 16


def test_the_dev_cell_carries_the_final_adapter_and_stays_a_smoke():
    p, s = M.pin(), io.open(M.OUT, encoding="utf-8").read()
    assert {k: p[k] for k in ADAPTER} == ADAPTER and p["dev_frozen_sha256"] == M.D.DEV_FROZEN_SHA256
    assert (T.ADAPTER_REPO, T.FINAL) == (RES["adapter_repo"], RES["adapter_subdir"])
    assert 'MODE = "smoke" ' in s and 'MODE = "full" ' not in s and "**FULL: DONE on 2026-12-31: DOES NOT PREDICT GO" in s
    for v in ADAPTER.values():
        assert '": "%s",' % v in s
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    assert subprocess.run(["git", "cat-file", "-e", p["pin"] + ":eval/results/v21_training_result.json"], cwd=REPO, env=env).returncode == 0      # the new commit, not an older one


def test_the_stage_2_generator_takes_these_pins_and_waits_only_for_the_dev_pass():
    pin = dict(json.load(io.open(NB.PIN_FILE, encoding="utf-8")), **ADAPTER)
    pin["dev_verdict"] = ""
    assert NB.missing(pin) == ["dev_verdict PASS (the DEV check comes before stage 2)"]
    with pytest.raises(SystemExit, match="still waits for"):
        NB.render("c" * 40, False, pin)
    c = NB.cells("c" * 40, False, pin)
    assert 'ADAPTER_REVISION = "%s"' % ADAPTER["adapter_revision"] in " ".join(c[0].split()) and ADAPTER["adapter_weights_sha256"] in c[0] and NB.N.ADAPTER_REVISION not in "".join(c)
    assert (NB.ADAPTER_REPO, NB.ADAPTER_SUBDIR) == (RES["adapter_repo"], RES["adapter_subdir"])


def test_the_real_stage_2_notebook_is_written_only_after_the_dev_pass():
    if json.load(io.open(NB.PIN_FILE, encoding="utf-8")).get("dev_verdict") != "PASS":
        assert not os.path.exists(NB.OUT)
