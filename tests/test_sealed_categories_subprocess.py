# -*- coding: utf-8 -*-
"""scripts/sealed_v19/categories.py run from the REPO ROOT in a fresh interpreter (2026-12-19: it failed with "No module named 'chike'" on Windows because the repo root was not on sys.path; pytest hid it because pytest puts the root there).
The driver lives OUTSIDE the repo so sys.path[0] is not the repo root; the script must put it there itself. Needs no sealed data: it loads the script's namespace without running main() and calls the function that imports chike."""
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

DRIVER = r'''
import runpy, sys
ns = runpy.run_path("scripts/sealed_v19/categories.py", run_name="categories_under_test")
t = ns["SV"].safety_texts()
assert set(t) == {"emergency", "self_harm"}, t
print("OK")
'''


def test_categories_resolves_chike_when_run_from_the_repo_root_in_a_fresh_interpreter(tmp_path):
    drv = tmp_path / "driver.py"
    drv.write_text(DRIVER, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["PYTHONUTF8"] = "1"
    r = subprocess.run([sys.executable, str(drv)], cwd=REPO, env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "OK" in r.stdout, (r.stdout[-300:], r.stderr[-600:])


def test_the_driver_would_have_failed_without_the_repo_root_on_sys_path(tmp_path):
    """Positive control (R26): the same driver on a copy of the script WITHOUT the repo-root insert fails with the reported error, so the test above is not vacuous."""
    src = open(os.path.join(REPO, "scripts", "sealed_v19", "categories.py"), encoding="utf-8").read()
    broken = "\n".join(l for l in src.split("\n") if "sys.path.insert(0, REPO)" not in l)
    assert broken != src, "the fix line is absent"
    broken = broken.replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % os.path.join(REPO, "scripts", "sealed_v19"))      # the copy lives in tmp: keep its OTHER paths real
    (tmp_path / "categories_nofix.py").write_text(broken, encoding="utf-8")
    drv = tmp_path / "driver2.py"
    drv.write_text(DRIVER.replace('"scripts/sealed_v19/categories.py"', repr(str(tmp_path / "categories_nofix.py"))), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    r = subprocess.run([sys.executable, str(drv)], cwd=REPO, env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode != 0 and "No module named 'chike'" in r.stderr, (r.stdout[-200:], r.stderr[-400:])
