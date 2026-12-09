# -*- coding: utf-8 -*-
"""The vLLM environment for the Kaggle stage-1 / stage-2 notebooks, built with uv (2026-12-09).
Why uv: Kaggle's Python 3.13 has no working ensurepip, so `python -m venv` then `venv/bin/python -m ensurepip` failed (stage-1 run, cell 4). uv creates the venv WITHOUT pip, downloads its own Python 3.12, and installs from a resolver with a --dry-run, so the install can be PRE-FLIGHTED in seconds before any model or adapter download.
Pure standard library; importing it does nothing (R40). The commands are built by `build_commands` (tested on CPU) and run by `preflight_and_install` (runs only on Kaggle)."""
import subprocess
import sys

PY_VERSION = "3.12"
EXTRA_PACKAGES = ("peft", "sentence-transformers", "numpy")


def build_commands(venv, version, extra=EXTRA_PACKAGES, python_exe=None, py_version=PY_VERSION):
    """The ordered commands. Never ensurepip, never `-m venv`, never pip inside the venv."""
    py = python_exe or sys.executable
    vpy = venv + "/bin/python"
    pkgs = ["vllm==" + version] + list(extra)
    return [
        ("install uv", [py, "-m", "pip", "install", "-q", "uv"]),
        ("create the venv (uv, Python %s, no pip)" % py_version, [py, "-m", "uv", "venv", "--python", py_version, venv]),
        ("pre-flight: resolve vllm==%s without downloading it" % version, [py, "-m", "uv", "pip", "install", "--dry-run", "--python", vpy] + pkgs),
        ("install into the venv", [py, "-m", "uv", "pip", "install", "--python", vpy] + pkgs),
        ("verify the installed vllm version", [vpy, "-c", "import importlib.metadata as m; print(m.version('vllm'))"]),
    ]


def preflight_and_install(venv, version, extra=EXTRA_PACKAGES, run=subprocess.run, python_exe=None, log=print):
    """Runs the five commands in order and stops at the first failure. Returns {'ok', 'vpy', 'version', 'failed_step', 'error', 'steps'}; never raises on a failed command (the notebook decides what a failure means)."""
    out = {"ok": False, "vpy": venv + "/bin/python", "version": version, "failed_step": None, "error": None, "steps": []}
    for name, cmd in build_commands(venv, version, extra, python_exe):
        p = run(cmd, capture_output=True, text=True)
        out["steps"].append({"step": name, "rc": p.returncode})
        if p.returncode == 0 and name.startswith("verify"):
            out["installed_version"] = (p.stdout or "").strip()
            if out["installed_version"] != version:
                out["failed_step"], out["error"] = name, "installed vllm %r is not the requested %r" % (out["installed_version"], version)
                return out
        log("[vllm env] %-62s %s" % (name, "ok" if p.returncode == 0 else "FAILED"))
        if p.returncode != 0:
            out["failed_step"], out["error"] = name, ((p.stderr or "") + (p.stdout or ""))[-700:]
            return out
    out["ok"] = True
    return out
