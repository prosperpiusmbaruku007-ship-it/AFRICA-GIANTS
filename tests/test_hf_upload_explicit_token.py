# -*- coding: utf-8 -*-
"""Uploads use ONLY an explicit token (founder, 2026-12-19, after a stubbed dry run published through an ambient HF_TOKEN). Planted: HF_TOKEN IS set in the environment and the uploader must still refuse without --token."""
import os, subprocess, sys
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(script, *args):
    env = dict(os.environ, HF_TOKEN="hf_AMBIENT_MUST_NOT_BE_USED", HUGGING_FACE_HUB_TOKEN="hf_AMBIENT_MUST_NOT_BE_USED", PYTHONUTF8="1")
    return subprocess.run([sys.executable, script, *args], cwd=REPO, env=env, capture_output=True, text=True, timeout=120)


@pytest.mark.parametrize("script", ["scripts/upload_dataset.py", "scripts/hf_clean_upload.py"])
def test_an_uploader_refuses_without_an_explicit_token_even_when_the_environment_has_one(script):
    r = _run(script)
    assert r.returncode == 1, (r.stdout, r.stderr)
    assert "environment is NOT read" in (r.stdout + r.stderr)


def test_the_token_argument_is_the_only_source_in_the_code():
    for f in ("scripts/upload_dataset.py", "scripts/hf_clean_upload.py"):
        code = "\n".join(l for l in open(os.path.join(REPO, f), encoding="utf-8").read().splitlines() if not l.strip().startswith("#"))
        assert "os.environ" not in code.replace("os.environ.get('PYTHONUTF8')", "") and "getenv" not in code and "get_hf_token" not in code, f


def test_the_eval_notebook_generator_has_no_env_token_fallback():
    s = open(os.path.join(REPO, "scripts/build_eval_notebook.py"), encoding="utf-8").read()
    assert 'os.environ.get("HF_TOKEN"' not in s
