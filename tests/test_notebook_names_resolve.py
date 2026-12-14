# -*- coding: utf-8 -*-
"""Every name a Kaggle notebook cell uses must be defined by that cell, an earlier cell, or the builtins, checked on CPU with no GPU work and no imports executed (2026-12-10: stage-1 cell 5 raised NameError 'threading' on Kaggle because the import moved to cell 2 with the install code).
Method: `symtable` per cell; a name that is a free global anywhere inside the cell (including inside functions) must be bound at module level by an earlier cell or by the cell itself. Limits, stated: it does not check ORDER inside one cell, attribute access, or that an import succeeds on Kaggle (kaggle_secrets, vllm...)."""
import builtins
import json
import os
import symtable

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NOTEBOOKS = ["serving_smoke_qwen17.ipynb", "eval_qwen17.ipynb", "train_qwen17.ipynb", "nf4_retest_qwen17.ipynb", "requant_qwen17.ipynb", "eval_merged_qwen17.ipynb", "eval_vllm_awq_qwen17.ipynb"]
BUILTINS = set(dir(builtins)) | {"__file__", "__name__", "get_ipython", "display"}


def _cells(nb):
    d = json.load(open(os.path.join(REPO, "qwen17_kaggle", nb), encoding="utf-8"))
    return ["".join(c["source"]) for c in d["cells"] if c["cell_type"] == "code"]


def _walk(tab, module_level=True, bound=None, used=None):
    bound = set() if bound is None else bound
    used = set() if used is None else used
    for s in tab.get_symbols():
        n = s.get_name()
        if module_level and tab.get_type() == "module":
            if s.is_assigned() or s.is_imported() or s.is_namespace():
                bound.add(n)
            if s.is_referenced():
                used.add(n)
        elif s.is_declared_global():
            if s.is_assigned() or s.is_imported():
                bound.add(n)                    # `global X` then X = ...: a module name defined from a function
            if s.is_referenced():
                used.add(n)
        elif s.is_global() and s.is_referenced():
            used.add(n)                         # a free global used inside a function / comprehension / class
    for child in tab.get_children():
        _walk(child, False, bound, used)
    return bound, used


def undefined_names(cells, builtins_extra=()):
    """[(cell_number, name)] for every name not bound by an earlier cell, the same cell, or the builtins."""
    known, bad = set(BUILTINS) | set(builtins_extra), []
    for i, src in enumerate(cells, 1):
        bound, used = _walk(symtable.symtable(src, "<cell %d>" % i, "exec"))
        bad += [(i, n) for n in sorted(used - known - bound)]
        known |= bound
    return bad


@pytest.mark.parametrize("nb", NOTEBOOKS)
def test_every_name_in_every_cell_is_defined_by_the_time_it_runs(nb):
    assert undefined_names(_cells(nb)) == []


def test_the_check_is_not_inert_the_2026_12_10_bug_is_caught():
    cells = _cells("serving_smoke_qwen17.ipynb")
    assert "import os, subprocess, sys, threading, time" in cells[4]
    broken = list(cells)
    broken[4] = broken[4].replace("import os, subprocess, sys, threading, time", "import os, subprocess, sys, time")
    assert broken[4] != cells[4]
    assert (5, "threading") in undefined_names(broken), "removing the import must be reported"


def test_the_check_sees_names_used_inside_functions_and_ignores_local_ones():
    assert undefined_names(["def f():\n    return time.time()\n"]) == [(1, "time")]
    assert undefined_names(["import time\n", "def f():\n    x = 1\n    return time.time() + x\n"]) == []
    assert undefined_names(["def f():\n    global G\n    G = 1\n", "print(G)\n"]) == []
    assert undefined_names(["print(nothing_defines_this)\n"]) == [(1, "nothing_defines_this")]
