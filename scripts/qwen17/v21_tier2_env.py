# -*- coding: utf-8 -*-
"""Installs the scikit-learn (and joblib) version the safety classifier was trained with, before the classifier is loaded (founder, 2026-12-30): a Kaggle image update must not block or downgrade a run.
The version is not typed anywhere: it is read from the classifier's stored results file, at the pinned Hugging Face commit. Every failure stops the run here, before a DEV or sealed file is read and before GPU work.
The loader's own version check (tier2_v21 / tier2_w5 load_classifier) is unchanged and runs after this."""
import importlib
import importlib.metadata
import json
import re
import subprocess
import sys

PACKAGES = (("scikit-learn", "scikit_learn", "sklearn"), ("joblib", "joblib", "joblib"))      # (pip name, key in the results file, import name)
VERSION = re.compile(r"[0-9]+(\.[0-9]+)+((rc|a|b|\.post|\.dev)[0-9]+)?")


def _installed(name):
    importlib.invalidate_caches()
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def wanted(results):
    """{pip name: version}. scikit-learn must be recorded; joblib only if it is."""
    rec = results.get("versions") or {}
    out = {}
    for pip, key, _ in PACKAGES:
        if key == "joblib" and key not in rec:
            continue
        v = rec.get(key)
        if not isinstance(v, str) or not VERSION.fullmatch(v):
            raise SystemExit("REFUSED: the classifier's results file records no usable %s version (%r). Nothing was read or measured." % (pip, v))
        out[pip] = v
    return out


def install(mod, token, download=None, run=subprocess.run, installed=_installed, loaded=None, log=print):
    """mod: the classifier's loader module, which carries the pins. -> {pip name: version} as installed."""
    import v21_g0
    v21_g0.require_g0()
    loaded = sys.modules if loaded is None else loaded
    try:
        path = (download or mod.default_downloader)(mod.HF_REPO, mod.RESULTS_PATH, mod.HF_COMMIT, token)
        with open(path, encoding="utf-8") as f:
            results = json.load(f)
    except Exception as e:                                               # noqa: BLE001
        raise SystemExit("REFUSED: the classifier's results file could not be read (%s), so its scikit-learn version is unknown. Nothing was read or measured." % type(e).__name__)
    want = wanted(results)
    spec = ["%s==%s" % kv for kv in want.items()]
    r = run([sys.executable, "-m", "pip", "install", "-q", "--only-binary", ":all:"] + spec, capture_output=True, text=True)
    if r.returncode:
        tail = [x for x in (r.stderr or r.stdout or "").splitlines() if x.strip()][-1:]
        raise SystemExit("REFUSED: could not install %s for the classifier: %s. Nothing was read or measured." % (" ".join(spec), "".join(tail)[:300]))
    for pip, _, name in PACKAGES:
        if pip not in want:
            continue
        got = installed(pip)
        if got != want[pip]:
            raise SystemExit("REFUSED: %s is %s after the install, not %s. Nothing was read or measured." % (pip, got, want[pip]))
        if name in loaded and getattr(loaded[name], "__version__", None) != want[pip]:
            raise SystemExit("REFUSED: another version of %s was already loaded in this session. Restart the session and run again. Nothing was read or measured." % pip)
    log("RELAY | classifier environment: %s (the versions it was trained with)" % ", ".join(spec))
    return want
