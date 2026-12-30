# -*- coding: utf-8 -*-
"""Founder's rule (2026-12-28): the v21 builders and any row author never read DEV. A static finder over every builder file, and the runtime stop, each shown to fire on a planted breach (R26)."""
import ast
import os
import subprocess
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
Q = os.path.join(REPO, "scripts", "qwen17")
sys.path.insert(0, Q)
import dev_isolation as D  # noqa: E402

BUILDERS = ["v21_reserve_fit.py", "build_v21_reserve.py", "build_v21_renewed.py", "build_v21_dataset.py", "v21_new_rows.py", "v21_new_writer.py"]


def dev_strings(src):
    """string constants of the CODE that name a DEV path (docstrings, which may state the rule, are skipped), joined os.path.join arguments included."""
    tree = ast.parse(src)
    docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs and D.is_dev_path(n.value):
            out.append(n.value)
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "join":
            s = "/".join(a.value for a in n.args if isinstance(a, ast.Constant) and isinstance(a.value, str))
            if D.is_dev_path(s):
                out.append(s)
    return out


def calls_the_stop(src):
    return any(isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "forbid_dev" for f in ast.walk(ast.parse(src)) if isinstance(f, ast.FunctionDef) and f.name == "main" for n in ast.walk(f))


@pytest.mark.parametrize("name", [b for b in BUILDERS if os.path.exists(os.path.join(Q, b))])
def test_a_builder_names_no_dev_path_and_calls_the_stop_in_main(name):
    src = open(os.path.join(Q, name), encoding="utf-8").read()
    assert dev_strings(src) == []
    assert calls_the_stop(src), name


def test_every_v21_builder_on_disk_is_covered():
    here = {f for f in os.listdir(Q) if f.startswith("build_v21")}
    assert here <= set(BUILDERS), "a new v21 builder must be added to BUILDERS"


@pytest.mark.parametrize("p", ["eval/dev_v21/dev_v21_items.json", "eval\\dev_v21\\x.json", "eval/v21_dev/items.jsonl", "docs/review/v21_dev_sheet_1.md", "docs/review/dev_v21_spot_sample.md", "eval/x/independence_pairs.json", "scratch/dev_r3_items.json"])
def test_dev_paths_are_recognised(p):
    assert D.is_dev_path(p) and D.is_dev_path("/home/x/repo/" + p.replace("\\", "/"))


@pytest.mark.parametrize("p", ["datasets/qwen17_v20/train.jsonl", "eval/conversation/suite_1.jsonl", "docs/review/v21_register_validation.md", "scripts/qwen17/dev_isolation.py", "eval/controls/v21_phase1/register_lexicon.json", "/dev/null", "/dev/urandom", 3])
def test_other_paths_are_not(p):
    assert not D.is_dev_path(p)


def test_the_finder_and_the_stop_fire_on_a_planted_breach():
    assert dev_strings('import os\np = os.path.join(R, "eval", "dev_v21", "items.json")\n') and dev_strings('open("docs/review/v21_dev_a.md")')
    assert not calls_the_stop("def main():\n    # forbid_dev()\n    pass\n")
    code = ("import sys, io, pathlib; sys.path.insert(0, %r); import dev_isolation as D; D.forbid_dev(); open(%r).close(); n = 0\n"
            "for f in (lambda: open(%r), lambda: io.open(%r), lambda: pathlib.Path(%r).read_text()):\n    try:\n        f()\n    except D.DevRead:\n        n += 1\nprint('stopped', n)") % ((Q, os.path.join(REPO, "CLAUDE.md")) + (os.path.join(REPO, "eval", "dev_v21", "nothing.json"),) * 3)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.stdout.strip() == "stopped 3", r.stderr
