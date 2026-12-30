# -*- coding: utf-8 -*-
"""The scikit-learn (and joblib) version the classifier was trained with is installed before it is loaded, in the DEV check and in stage 2. The version is read from the stored results file; the loader's mismatch refusal stays."""
import io
import json
import os
import subprocess
import sys
import types

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
import make_v21_notebook as NB  # noqa: E402
import tier2_v21 as T2  # noqa: E402
import tier2_w5 as T20  # noqa: E402
import v21_dev_run as D  # noqa: E402
import v21_tier2_env as E  # noqa: E402

V = {"python": "3.12.0", "scikit_learn": "9.8.7", "joblib": "6.5.4", "numpy": "2.0.0"}


def go(tmp_path, versions=V, code=0, after=None, mod=T2, loaded=None, download=None):
    """E.install with its outside world replaced -> (result, pip commands, downloads)."""
    f = tmp_path / "r.json"
    f.write_text(json.dumps({"versions": versions} if versions is not None else {}), encoding="utf-8")
    cmds, dl = [], []

    def fetch(repo, name, revision, token):
        dl.append((repo, name, revision, token))
        return str(f)

    def run(cmd, **kw):
        cmds.append(cmd)
        return types.SimpleNamespace(returncode=code, stdout="", stderr="ERROR: No matching distribution found")
    after = {"scikit-learn": "9.8.7", "joblib": "6.5.4"} if after is None else after
    return E.install(mod, "t", download=download or fetch, run=run, installed=after.get, loaded=loaded or {}, log=lambda *a: None), cmds, dl


@pytest.mark.parametrize("mod", [T2, T20])
def test_exactly_the_recorded_versions_are_installed_from_the_pinned_results_file(tmp_path, mod):
    out, cmds, dl = go(tmp_path, mod=mod)
    assert out == {"scikit-learn": "9.8.7", "joblib": "6.5.4"}
    assert dl == [(mod.HF_REPO, mod.RESULTS_PATH, mod.HF_COMMIT, "t")]
    assert len(cmds) == 1 and cmds[0][:4] == [sys.executable, "-m", "pip", "install"] and cmds[0][-2:] == ["scikit-learn==9.8.7", "joblib==6.5.4"]


def test_joblib_is_left_alone_when_it_is_not_recorded(tmp_path):
    out, cmds, _ = go(tmp_path, {"scikit_learn": "9.8.7"})
    assert out == {"scikit-learn": "9.8.7"} and not any("joblib" in x for x in cmds[0])


@pytest.mark.parametrize("versions", [None, {}, {"joblib": "6.5.4"}, {"scikit_learn": ""}, {"scikit_learn": "9.8 --index-url http://x"}, {"scikit_learn": 9.8}, dict(V, joblib="latest"), dict(V, joblib="")])
def test_a_version_that_is_not_recorded_or_not_a_version_stops_the_run_before_pip(tmp_path, versions):
    cmds = []
    with pytest.raises(SystemExit, match="REFUSED"):
        cmds = go(tmp_path, versions)[1]
    assert cmds == []


def test_a_failed_install_stops_and_names_the_version_and_the_reason(tmp_path):
    with pytest.raises(SystemExit, match=r"scikit-learn==9\.8\.7.*No matching distribution"):
        go(tmp_path, code=1)


def test_a_pip_that_says_ok_but_installed_something_else_stops(tmp_path):
    with pytest.raises(SystemExit, match="9.9.9"):
        go(tmp_path, after={"scikit-learn": "9.9.9", "joblib": "6.5.4"})


def test_an_older_copy_already_loaded_in_this_process_stops(tmp_path):
    """pip changes the disk, not a module that is already imported."""
    with pytest.raises(SystemExit, match="already loaded"):
        go(tmp_path, loaded={"sklearn": types.SimpleNamespace(__version__="1.0")})
    assert go(tmp_path, loaded={"sklearn": types.SimpleNamespace(__version__="9.8.7")})[0]


def test_a_results_file_that_cannot_be_downloaded_stops(tmp_path):
    def boom(*a):
        raise ConnectionError("no network")
    with pytest.raises(SystemExit, match="ConnectionError"):
        go(tmp_path, download=boom)


def test_it_needs_the_g0_signature(tmp_path, monkeypatch):
    import v21_g0
    monkeypatch.setattr(v21_g0, "SIGNOFF", str(tmp_path / "absent.json"))
    with pytest.raises(SystemExit):
        go(tmp_path)


def test_the_backstop_still_refuses_a_mismatch_after_the_install(tmp_path, monkeypatch):
    import hashlib
    a, r = tmp_path / "a", tmp_path / "r"
    a.write_bytes(b"x")
    r.write_text(json.dumps({"versions": V}), encoding="utf-8")
    monkeypatch.setattr(T2, "ARTIFACT_SHA256", hashlib.sha256(b"x").hexdigest())
    with pytest.raises(T2.Tier2Refusal, match="scikit-learn"):
        T2.load_classifier(download=lambda repo, name, *z: str(r if name.endswith(".json") else a), installed_sklearn="9.8.6")


def test_nothing_the_runs_import_first_has_loaded_scikit_learn():
    """in a fresh process: the DEV run's own modules, and the modules stage 2 imports before its cell 3."""
    code = "import sys; sys.path[:0]=[%r,%r,%r]; import v21_dev_run, vllm_env, v21_install_index, v21_tier2_env, tier2_v21, tier2_w5; print([m for m in ('sklearn','joblib') if m in sys.modules])" % (
        REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17"))
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip() == "[]"


# ---- the two runs --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("smoke", [True, False])
def test_stage_2_installs_after_the_token_and_before_any_adapter_sealed_file_or_gpu_work(smoke):
    pin = json.load(io.open(NB.PIN_FILE, encoding="utf-8"))
    pin.update({k: "a" * n for k, n in NB.HEX.items() if not pin.get(k)}, dev_verdict="PASS")
    c = NB.cells("c" * 40, smoke, pin)
    call = "v21_tier2_env.install(%s, TOKEN)" % ("tier2_w5" if smoke else "tier2_v21")
    assert "".join(c).count("v21_tier2_env.install(") == 1 and call in c[2]
    at = c[2].index(call)
    assert c[2].index("Hugging Face token found") < at < c[2].index("snapshot_download") and at < c[2].index("SEALED_LOCAL =")
    assert "TIER2 = T2.load_classifier(token=TOKEN)" in c[5]                                             # the backstop, unchanged
    assert NB.Q + "v21_tier2_env.py" in NB.NEW_PINNED


@pytest.mark.parametrize("mode", ["smoke", "full", "score"])
def test_the_dev_check_installs_before_it_reads_dev_or_starts_a_gpu(monkeypatch, mode):
    class Stop(Exception):
        pass

    def stop(mod, token):
        assert (mod, token) == (T2, "t")
        raise Stop
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(D.T, "hf_token", lambda: "t")
    for name in ("load_dev", "load_r3", "fetch_adapter", "launch"):
        monkeypatch.setattr(D, name, lambda *a, **k: pytest.fail("something ran before the install"))
    monkeypatch.setattr(D.T, "gpus", lambda: pytest.fail("the GPUs were touched before the install"))
    monkeypatch.setattr(E, "install", stop)
    with pytest.raises(Stop):
        D.main(mode, REPO, {"dev_frozen_sha256": D.DEV_FROZEN_SHA256, "adapter_revision": "a" * 40, "adapter_weights_sha256": "b" * 64})


def test_the_dev_cell_is_pinned_to_a_commit_that_carries_the_classifier_pin():
    import make_v21_dev_cell as M
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    r = subprocess.run(["git", "show", M.pin()["pin"] + ":scripts/qwen17/v21_stage2_pin.json"], cwd=REPO, capture_output=True, env=env, check=True)
    was, now = json.loads(r.stdout), json.load(io.open(NB.PIN_FILE, encoding="utf-8"))
    for k in ("tier2_tau", "tier2_artifact_sha256", "tier2_hf_commit", "train_jsonl_sha256"):
        assert was[k] == now[k] and now[k], k
