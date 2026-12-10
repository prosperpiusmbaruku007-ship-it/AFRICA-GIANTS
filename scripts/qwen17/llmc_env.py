# -*- coding: utf-8 -*-
"""The LLM Compressor environment for the merge + re-quantize notebook, built with uv in its OWN venv (it needs torch >= 2.10 and transformers >= 5.15; vLLM 0.33 pins its own torch, so the two never share a venv). Same pattern as vllm_env.py, same lesson:
no ensurepip, no `-m venv`, a dry-run pre-flight BEFORE any model download, so a failure costs seconds and no GPU time. Pure standard library; importing it does nothing (R40)."""
import subprocess
import sys

PY_VERSION = "3.12"
VERSION = "0.15.0"                  # released 2026-10-28 (older than two weeks); requires torch>=2.10,<=2.14.1 and transformers>=5.15,<=5.21 (read from its PyPI metadata 2026-12-10)
EXTRA_PACKAGES = ("datasets", "accelerate", "safetensors", "sentencepiece")


def build_commands(venv, version=VERSION, extra=EXTRA_PACKAGES, python_exe=None, py_version=PY_VERSION):
    py = python_exe or sys.executable
    vpy = venv + "/bin/python"
    pkgs = ["llmcompressor==" + version] + list(extra)
    return [
        ("install uv", [py, "-m", "pip", "install", "-q", "uv"]),
        ("create the venv (uv, Python %s, no pip)" % py_version, [py, "-m", "uv", "venv", "--python", py_version, venv]),
        ("pre-flight: resolve llmcompressor==%s without downloading it" % version, [py, "-m", "uv", "pip", "install", "--dry-run", "--python", vpy] + pkgs),
        ("install into the venv", [py, "-m", "uv", "pip", "install", "--python", vpy] + pkgs),
        ("verify the installed llmcompressor version", [vpy, "-c", "import importlib.metadata as m; print(m.version('llmcompressor'))"]),
    ]


def preflight_and_install(venv, version=VERSION, extra=EXTRA_PACKAGES, run=subprocess.run, python_exe=None, log=print):
    out = {"ok": False, "vpy": venv + "/bin/python", "version": version, "failed_step": None, "error": None, "steps": []}
    for name, cmd in build_commands(venv, version, extra, python_exe):
        p = run(cmd, capture_output=True, text=True)
        out["steps"].append({"step": name, "rc": p.returncode})
        if p.returncode == 0 and name.startswith("verify"):
            out["installed_version"] = (p.stdout or "").strip()
            if out["installed_version"] != version:
                out["failed_step"], out["error"] = name, "installed llmcompressor %r is not the requested %r" % (out["installed_version"], version)
                return out
        log("[llmc env] %-64s %s" % (name, "ok" if p.returncode == 0 else "FAILED"))
        if p.returncode != 0:
            out["failed_step"], out["error"] = name, ((p.stderr or "") + (p.stdout or ""))[-700:]
            return out
    out["ok"] = True
    return out
