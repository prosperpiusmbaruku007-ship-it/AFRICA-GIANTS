"""The checkpoint-choice rule (docs/decisions/2026-12-09_checkpoint_choice_rule.md): planted both ways, and the notebooks refuse an unpinned adapter."""
import importlib.util
import os
import re

import pytest

HERE = os.path.dirname(__file__)
REPO = os.path.abspath(os.path.join(HERE, ".."))
spec = importlib.util.spec_from_file_location("choose_checkpoint", os.path.join(REPO, "scripts", "qwen17", "choose_checkpoint.py"))
CC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CC)

H = lambda c: c * 40
M = [{"step": 200, "sha": H("a"), "eval_loss": 0.195}, {"step": 400, "sha": H("b"), "eval_loss": 0.139}, {"step": 600, "sha": H("c"), "eval_loss": 0.098}, {"step": 800, "sha": H("d"), "eval_loss": 0.092}]


def fin(loss):
    return {"sha": H("f"), "step": 1682, "eval_loss": loss, "proxy_step": None}


def test_final_within_tolerance_of_best_is_chosen():
    r = CC.choose(M, fin(0.0969))                  # 0.0049 above 0.092
    assert r["kind"] == "final" and r["sha"] == H("f") and r["subdir"] == ""


def test_final_worse_than_tolerance_picks_the_best_checkpoint():
    r = CC.choose(M, fin(0.0971))                  # 0.0051 above
    assert r["kind"] == "checkpoint" and r["sha"] == H("d") and r["subdir"] == "checkpoints/latest" and r["step"] == 800


def test_final_better_than_best_is_chosen_and_tie_goes_to_later_step():
    assert CC.choose(M, fin(0.05))["kind"] == "final"
    tie = [{"step": 400, "sha": H("b"), "eval_loss": 0.09}, {"step": 800, "sha": H("d"), "eval_loss": 0.09}]
    assert CC.choose(tie, fin(0.2))["step"] == 800


def test_cannot_evaluate_is_not_a_choice():
    with pytest.raises(ValueError):
        CC.choose([], fin(0.09))
    with pytest.raises(ValueError):
        CC.choose([{"step": 100, "sha": H("a"), "eval_loss": None}], fin(0.09))     # a mirror with no eval at its own step is not eligible
    with pytest.raises(ValueError):
        CC.choose(M, {"sha": "short", "step": 1682, "eval_loss": 0.09})
    with pytest.raises(ValueError):
        CC.choose(M, {"sha": H("f"), "step": 1682, "eval_loss": None})


def test_tolerance_is_the_signed_value():
    assert CC.TOLERANCE == 0.005


@pytest.mark.parametrize("gen", ["make_eval_notebook.py", "make_serving_smoke_notebook.py"])
def test_generators_declare_the_revision_setting(gen):
    s = open(os.path.join(REPO, "scripts", "qwen17", gen), encoding="utf-8").read()
    assert 'ADAPTER_REVISION = ""' in s


def test_the_adapter_cell_refuses_unpinned_and_downloads_by_revision():
    s = open(os.path.join(REPO, "scripts", "qwen17", "make_eval_notebook.py"), encoding="utf-8").read()
    assert "snapshot_download(ADAPTER_REPO, revision=ADAPTER_REVISION" in s
    guard = [ln for ln in s.splitlines() if ln.startswith("assert re.fullmatch")][0]
    for bad in ("", "main", "abc1234", "A" * 40):
        with pytest.raises(AssertionError):
            exec(guard, {"re": re, "ADAPTER_REVISION": bad})
    exec(guard, {"re": re, "ADAPTER_REVISION": "0" * 40})


def test_mirrors_are_separate_commits_and_nothing_squashes_the_adapter_repo():
    tw = open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8").read()
    assert 'delete_patterns=["checkpoints/latest/*"]' in tw          # confined to the one folder, inside the same upload commit
    for root in ("scripts", "chike-core", "chike-inference", "chike-whatsapp", "qwen17_kaggle"):
        for dp, _, fs in os.walk(os.path.join(REPO, root)):
            for f in fs:
                if f.endswith((".py", ".ipynb")):
                    t = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
                    assert "super_squash_history" not in t and "delete_repo" not in t, os.path.join(dp, f)
