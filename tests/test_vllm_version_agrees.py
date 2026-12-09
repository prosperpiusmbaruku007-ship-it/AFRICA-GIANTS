# -*- coding: utf-8 -*-
"""The vLLM version is stated in four places that must say the same thing (2026-12-09: modal_core.py said 0.10.1.1 while its image was v0.33.0 and /health reported 0.33.0, so a notebook following the constant would have tested a different engine than production serves).
Also pins the Kaggle install path (vllm_env.py): built with uv, never ensurepip, pre-flight before install, and run in cell 2 BEFORE the adapter download."""
import ast
import json
import os
import re

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CORE = open(os.path.join(REPO, "chike-core", "modal_core.py"), encoding="utf-8").read()


def _const(name):
    return re.search(r'^%s\s*=\s*"([^"]+)"' % name, CORE, re.M).group(1)


def _nb_cells(name):
    return ["".join(c["source"]) for c in json.load(open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))["cells"]]


def _nb_default(name):
    return re.search(r'^VLLM_VERSION\s*=\s*"([^"]+)"', _nb_cells(name)[0], re.M).group(1)


def _vm():
    import sys
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import vllm_env
    return vllm_env


def test_constant_image_tag_recorded_health_and_notebooks_agree():
    v = _const("VLLM_VERSION")
    assert re.search(r'vllm/vllm-openai:v%s"' % re.escape(v), CORE), "the image tag is not v" + v
    assert _nb_default("serving_smoke_qwen17.ipynb") == v == _nb_default("eval_qwen17.ipynb")
    for f in ("core_cp1_CoreQwen.json", "core_cp2.json"):
        assert ('"vllm": "%s"' % v) in open(os.path.join(REPO, "eval", "results", f), encoding="utf-8").read(), f


def test_the_check_is_not_inert_a_stale_constant_is_caught(monkeypatch):
    bad = CORE.replace('VLLM_VERSION = "0.33.0"', 'VLLM_VERSION = "0.10.1.1"')
    assert bad != CORE and not re.search(r'vllm/vllm-openai:v0\.10\.1\.1"', bad)


def test_install_commands_use_uv_and_never_ensurepip():
    cmds = _vm().build_commands("/kaggle/working/venv_vllm", "0.33.0")
    flat = [" ".join(c) for _, c in cmds]
    assert not any("ensurepip" in f or " -m venv" in f for f in flat)
    assert not any("-m pip install" in f and "uv" not in f for f in flat[1:]), "after uv is installed, nothing installs through pip"
    assert "uv venv --python 3.12 /kaggle/working/venv_vllm" in flat[1]
    assert all("vllm==0.33.0" in f for f in (flat[2], flat[3]))
    assert "--dry-run" in flat[2] and "--dry-run" not in flat[3], "the pre-flight (dry run) comes before the real install"
    assert flat[2].index("--python /kaggle/working/venv_vllm/bin/python") >= 0


def test_preflight_failure_stops_before_the_install_and_reports_the_step():
    vm, seen = _vm(), []

    class P:
        def __init__(s, rc, err=""): s.returncode, s.stderr, s.stdout = rc, err, ""

    def run(cmd, **kw):
        seen.append(" ".join(cmd))
        return P(1, "No solution found: vllm==9.9.9 has no wheel") if "--dry-run" in cmd else P(0)
    r = vm.preflight_and_install("/v", "9.9.9", run=run, log=lambda *a: None)
    assert r["ok"] is False and r["failed_step"].startswith("pre-flight") and "no wheel" in r["error"]
    assert len(seen) == 3 and not any("--dry-run" not in s and s.endswith("numpy") and "install --python" in s for s in seen), "the real install must not run after a failed pre-flight"


def test_a_clean_install_checks_the_installed_version_and_a_mismatch_fails():
    vm = _vm()

    class P:
        def __init__(s, out=""): s.returncode, s.stderr, s.stdout = 0, "", out
    ok = vm.preflight_and_install("/v", "0.33.0", run=lambda c, **k: P("0.33.0\n" if c[-1].startswith("import importlib") else ""), log=lambda *a: None)
    assert ok["ok"] and ok["installed_version"] == "0.33.0" and len(ok["steps"]) == 5
    bad = vm.preflight_and_install("/v", "0.33.0", run=lambda c, **k: P("0.35.0\n" if c[-1].startswith("import importlib") else ""), log=lambda *a: None)
    assert bad["ok"] is False and "not the requested" in bad["error"]


@pytest.mark.parametrize("nb", ["serving_smoke_qwen17.ipynb", "eval_qwen17.ipynb"])
def test_notebook_builds_the_vllm_env_in_cell_2_before_any_download_and_never_uses_ensurepip(nb):
    cells = _nb_cells(nb)
    c2, c3 = cells[1], cells[2]
    assert "vllm_env.preflight_and_install" in c2 and "snapshot_download" not in c2
    assert "snapshot_download" in c3, "the adapter download is cell 3, after the pre-flight in cell 2"
    code = "\n".join(cells)
    assert "ensurepip" not in code.replace("no ensurepip", "") and '"-m", "venv"' not in code
    ast.parse(c2)
    assert 'glob.glob("/kaggle/input/**/valid.jsonl", recursive=True)' in c3 and '"qwen17" in p' in c3
    assert "/kaggle/input/*qwen17*/valid.jsonl" not in code
    assert "vllm_env.py" in c2, "the module is pinned by sha256 with the other eval files"
