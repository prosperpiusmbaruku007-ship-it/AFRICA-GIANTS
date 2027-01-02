# -*- coding: utf-8 -*-
"""The v22 training smoke: the driver and the worker run whole on a real Trainer (CPU, tiny model, clean interpreter), with the planted fault and without it; then the rows it may train on, and the page."""
import ast
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v22_train_smoke_cell as M  # noqa: E402
import v22_train_smoke as S  # noqa: E402

PINNED = ["scripts/qwen17/v22_train_smoke.py", "scripts/qwen17/train_worker_v22.py", "scripts/qwen17/train_worker_v21.py", "scripts/qwen17/v21_train_run.py", "scripts/qwen17/train_worker.py", "scripts/qwen17/v22_verdicts.py", "datasets/qwen17_v22/valid_shapes.jsonl"]
FAULT = ["the planted bad loss stopped the run at step 21 by rule (i)", "the healthy checkpoint was not touched by the stop", "a rerun after the stop is refused"]


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    ps = {n: subprocess.Popen([sys.executable, os.path.join(REPO, "tests", "_v22_train_probe.py"), n, str(tmp_path_factory.mktemp(n))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") for n in ("whole", "no_plant")}
    out = {}
    for n, p in ps.items():
        s = p.communicate(timeout=600)[0]
        line = [x for x in s.splitlines() if x.startswith("PROBE_RESULT ")]
        assert p.returncode == 0 and line, (n, s[-1500:])
        out[n] = json.loads(line[-1][len("PROBE_RESULT "):])
    return out


def test_the_whole_smoke_passes_and_leaves_only_logs(runs):
    r = runs["whole"]
    assert r["exit"] is None and r["report"]["pass"] and all(r["report"]["checks"].values()) and len(r["report"]["checks"]) == 12
    assert not [f for f in r["left"] if not (f.startswith(("v22_memory_", "v22_valid_rows_")) or f in (S.LOG, S.OUT, S.SHAPE_LOG, S.POOL_REPORT))], "no adapter, checkpoint or row is left on the disk"


def test_every_shape_is_evaluated_whole_at_each_eval(runs):
    want = {k: v["rows"] for k, v in json.load(open(os.path.join(REPO, "datasets", "qwen17_v22", "valid_report.json"), encoding="utf-8"))["slices"].items()}
    ev = runs["whole"]["report"]["shape_evals"]
    assert [e["step"] for e in ev] == [16, 32] and all(e["rows"] == want and len(set(e["loss"].values())) > 1 for e in ev) and sum(want.values()) == 186


def test_a_changed_adapter_changes_every_valid_rows_loss(runs):
    rows = runs["whole"]["report"]["valid_rows"]
    assert set(rows) == {"16", "32"} and len(rows["16"]) == len(rows["32"]) == 8 and all(a != b for a, b in zip(rows["16"], rows["32"]))
    assert [pytest.approx(sum(rows[s]) / 8, abs=1e-5) for s in ("16", "32")] == [e["eval_loss"] for e in runs["whole"]["report"]["shape_evals"]], "the average is made of these rows"


@pytest.mark.parametrize("rows, want", [({16: [1, 2], 32: [1, 2]}, 0), ({16: [1, 2], 32: [2, 1]}, 2), ({16: [1, 2]}, -1), ({16: [1, 2], 32: [1]}, -1), ({}, -1)])
def test_rows_that_cancel_out_count_as_moved_and_a_dead_eval_does_not(rows, want):
    assert S.moved(rows) == want


def test_without_the_planted_fault_the_smoke_fails_on_the_stop_checks(runs):
    r = runs["no_plant"]
    bad = [k for k, v in r["report"]["checks"].items() if not v]
    assert "SMOKE FAIL" in r["exit"] and set(FAULT) < set(bad) and len(bad) == 6, "the run goes on past the stop, so step 32 is measured twice: the two valid-row checks refuse that too"


def test_the_planted_histories_cover_each_rule_both_ways():
    got = S.planted_rules()
    assert all(a == b for a, b in got.values()) and [b for _a, b in got.values()].count(None) == 3 and {b for _a, b in got.values()} == {None, "i", "ii", "iii"}


def test_only_signed_v22_rows_are_trained_and_the_longest_rows_are_in():
    row = lambda i, n=1, fam="A": {"id": i, "v21_family": fam, "messages": [{"content": "x" * n}]}  # noqa: E731
    stay = [row("s%03d" % i, i, "AB"[i % 2]) for i in range(400)]
    v22 = [row("n%03d" % i, 9000) for i in range(100)]
    out = S.draw(stay, v22, {"n001", "n002"})
    ids = [r["id"] for r in out]
    assert len(ids) == len(set(ids)) == S.ROWS and [i for i in sorted(ids) if i[0] == "n"] == ["n001", "n002"], "an unsigned row never enters, however long"
    assert {"s%03d" % i for i in range(392, 400)} <= set(ids) and out == S.draw(stay, v22, {"n001", "n002"})


def test_the_real_pool_keeps_held_out_rows_away():
    stay, v22, usable = S.current_rows()
    held = set(json.load(open(os.path.join(REPO, "datasets", "qwen17_v22", "valid_report.json"), encoding="utf-8"))["held_out_of_training"])
    shapes = {r["id"] for r in S.R._rows(os.path.join(S.V22, S.SHAPES))}
    ids = {r["id"] for r in stay + v22}
    assert len(ids) == len(stay) + len(v22) and not ids & (held | shapes) and usable and usable < {r["id"] for r in v22}


def test_the_smoke_cannot_upload():
    for f in ("v22_train_smoke.py", "train_worker_v22.py"):
        names = {n.attr if isinstance(n, ast.Attribute) else n.id for n in ast.walk(ast.parse(open(os.path.join(REPO, "scripts", "qwen17", f), encoding="utf-8").read())) if isinstance(n, (ast.Attribute, ast.Name))}
        assert not names & {"HfApi", "upload_folder", "upload_file", "create_repo", "snapshot_download"}, f
    h = S.LocalHub("x", "run")
    assert not hasattr(h, "api") and h.dest(S.R.FINAL) == "run/adapter_v21"
    with pytest.raises(AssertionError, match="may not write"):
        h.dest("elsewhere")


def _git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, check=True).stdout


def test_the_page_is_generated_and_the_pinned_commit_holds_these_files():
    p = json.load(open(M.PIN, encoding="utf-8"))
    assert open(M.OUT, encoding="utf-8").read() == M.page(p) and M.cell(p).count(p["pin"]) == 1
    for f in PINNED:
        assert _git("show", "%s:%s" % (p["pin"], f)) == open(os.path.join(REPO, f), "rb").read(), "%s changed after the pin: pin again" % f
