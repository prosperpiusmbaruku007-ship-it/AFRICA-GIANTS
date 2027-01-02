# -*- coding: utf-8 -*-
"""The short check that the valid eval reads the adapter (founder, 2027-01-01): a live adapter passes, a dead eval is found, and nothing can be uploaded."""
import copy
import hashlib
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v22_run_cells as M  # noqa: E402
import v22_eval_check as E  # noqa: E402

RECORDED = "v21's final adapter gives its recorded eval_loss 0.35953"


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    ps = {n: subprocess.Popen([sys.executable, os.path.join(REPO, "tests", "_v22_eval_probe.py"), n, str(tmp_path_factory.mktemp(n))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") for n in ("alive", "dead")}
    out = {}
    for n, p in ps.items():
        text = p.communicate(timeout=300)[0]
        got = [x for x in text.splitlines() if x.startswith("PROBE_RESULT ")]
        assert got, text[-3000:]
        out[n] = json.loads(got[0][len("PROBE_RESULT "):])
    return out


def test_a_changed_adapter_changes_eval_loss_on_the_valid_slice(runs):
    """the real 150 and 8 valid rows through the v22 worker's trainer. Only v21's own number cannot come from a tiny model."""
    r = runs["alive"]
    assert r["n"] == {"valid150": 150, "smoke8": 8}
    assert {k for k, v in r["report"]["checks"].items() if not v} == {RECORDED} and len(r["report"]["checks"]) == 9
    assert r["left"] == ["ck", E.OUT] and "nothing uploaded" in r["out"]


def test_an_eval_that_does_not_read_the_adapter_is_found(runs):
    bad = {k for k, v in runs["dead"]["report"]["checks"].items() if not v}
    assert bad == {RECORDED} | {"%s: %s" % (s, x) for s in E.SETS for x in ("three adapter states, three losses", "more than half of the rows moved from epoch 1 to the end")}


def res():
    st = {"final": [0.3, 0.5], "epoch1": [0.4, 0.3], "no adapter": [2.0, 3.0], "final again": [0.3, 0.5]}
    return {s: {k: {"loss": sum(v) / 2, "rows": v} for k, v in st.items()} for s in E.SETS}


def put(r, s, state, rows, loss=None):
    r[s][state] = {"loss": sum(rows) / len(rows) if loss is None else loss, "rows": rows}


@pytest.mark.parametrize("plant, name", [
    (lambda r: put(r, "valid150", "final", [0.3, 0.502]), "recorded"),
    (lambda r: put(r, "smoke8", "epoch1", [0.5, 0.3]), "three losses"),              # equal average, other rows: the smoke's own case
    (lambda r: put(r, "smoke8", "epoch1", [0.3, 0.9]), "more than half"),
    (lambda r: put(r, "smoke8", "final again", [0.3, 0.51]), "the repeat"),
    (lambda r: put(r, "smoke8", "final again", [0.3]), "the repeat"),
    (lambda r: put(r, "smoke8", "final", [0.3, 0.5], loss=0.41), "average of its rows"),
])
def test_each_check_fails_on_its_own_fault(plant, name):
    assert all(E.checks(res(), 0.4).values())
    r = copy.deepcopy(res())
    plant(r)
    assert any(name in k for k, v in E.checks(r, 0.4).items() if not v)


def test_the_adapters_are_v21s_by_hash(tmp_path, monkeypatch):
    def download(repo, revision, allow_patterns, local_dir, token):
        for p in allow_patterns:
            d = os.path.join(local_dir, *p.split("/")[:-1])
            os.makedirs(d)
            with open(os.path.join(d, "adapter_model.safetensors"), "wb") as f:
                f.write(p.encode())
        return local_dir
    with pytest.raises(SystemExit, match="not v21's final"):
        E.adapters("t", str(tmp_path / "a"), download)
    rec = dict(E.v21(), adapter_weights_sha256=hashlib.sha256((E.R.FINAL + "/adapter_*").encode()).hexdigest())
    monkeypatch.setattr(E, "v21", lambda: rec)
    assert set(E.adapters("t", str(tmp_path / "b"), download)) == {"final", "epoch1"}
    with pytest.raises(SystemExit, match="epoch-1"):
        E.adapters("t", str(tmp_path / "c"), lambda *a, allow_patterns, **k: download(*a, allow_patterns=[x for x in allow_patterns if E.R.FINAL in x], **k))


def test_it_cannot_upload_or_train():
    with open(os.path.join(REPO, "scripts", "qwen17", "v22_eval_check.py"), encoding="utf-8") as f:
        s = f.read()
    assert not [w for w in ("upload", "create_repo", "HfApi", "push_to_hub", ".train(", "backward") if w in s.split('"""', 2)[2].replace("nothing uploaded", "")]


def test_the_page_is_pinned_to_the_files_tested_here():
    with open(M.PIN, encoding="utf-8") as f:
        pin = json.load(f)["eval_check"]
    with open(M.EVAL, encoding="utf-8") as f:
        page = f.read()
    assert pin and 'PIN = "%s"' % pin in page and "v22_eval_check.main(CLONE, PIN)" in page
    for p in ("scripts/qwen17/v22_eval_check.py", "scripts/qwen17/train_worker_v22.py", "scripts/qwen17/train_worker_v21.py", "scripts/qwen17/v21_train_run.py", "scripts/qwen17/train_worker.py", "eval/results/v21_training_result.json"):
        r = subprocess.run(["git", "show", pin + ":" + p], cwd=REPO, capture_output=True)
        with open(os.path.join(REPO, p), "rb") as f:
            assert r.returncode == 0 and r.stdout == f.read(), "%s changed: pin the cell again" % p
