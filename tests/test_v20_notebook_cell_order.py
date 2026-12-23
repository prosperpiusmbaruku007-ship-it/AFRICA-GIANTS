# -*- coding: utf-8 -*-
"""Cell-order check for the generated v20 notebooks. SMOKE run #1 died in cell 2 with NameError: the weights pin read ADAPTER_DIR, which cell 3 assigns. Every other test parsed each cell on its own, so none could see a name used before the cell that defines it.
The check walks the cells in order and requires every name READ at the top level of a cell (outside function bodies) to be a builtin, an import, or assigned earlier at top level in this cell or in an earlier cell."""
import ast
import builtins
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v20_notebook as N  # noqa: E402

REAL = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_qwen17.ipynb")
SMOKE = os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb")
_OK = set(dir(builtins)) | {"__file__"}


def _stores(node):
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            out.add(n.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                out.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            out.add(n.name)
    return out


class _Loads(ast.NodeVisitor):
    """Names read at the top level: function and lambda bodies are not executed here, comprehension variables are local."""
    def __init__(self):
        self.names, self.local = [], [set()]

    def visit_Name(self, n):
        if isinstance(n.ctx, ast.Load) and not any(n.id in s for s in self.local):
            self.names.append((n.id, n.lineno))

    def visit_FunctionDef(self, n):
        for d in n.decorator_list + n.args.defaults + [x for x in n.args.kw_defaults if x]:
            self.visit(d)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, n):
        for d in n.args.defaults + [x for x in n.args.kw_defaults if x]:
            self.visit(d)

    def visit_ClassDef(self, n):
        for d in n.bases + n.decorator_list:
            self.visit(d)

    def _comp(self, n):
        self.local.append(set().union(*[_stores(g.target) for g in n.generators]))
        self.generic_visit(n)
        self.local.pop()

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comp


def _loads(node):
    v = _Loads()
    v.visit(node)
    return v.names


def _walk(stmts, defined, bad, cell):
    for s in stmts:
        if isinstance(s, (ast.If, ast.While)):
            head = [s.test]
        elif isinstance(s, (ast.For, ast.AsyncFor)):
            head = [s.iter]
        elif isinstance(s, (ast.With, ast.AsyncWith)):
            head = [i.context_expr for i in s.items]
        else:
            head = None
        if head is None and not isinstance(s, ast.Try):
            for nm, ln in _loads(s):
                if nm not in defined and nm not in _OK:
                    bad.append((cell, ln, nm))
            defined |= _stores(s)
            continue
        for h in head or []:
            for nm, ln in _loads(h):
                if nm not in defined and nm not in _OK:
                    bad.append((cell, ln, nm))
        if isinstance(s, (ast.For, ast.AsyncFor)):
            defined |= _stores(s.target)
        if isinstance(s, (ast.With, ast.AsyncWith)):
            for i in s.items:
                if i.optional_vars is not None:
                    defined |= _stores(i.optional_vars)
        _walk(s.body, defined, bad, cell)
        for h in getattr(s, "handlers", []):
            if h.type is not None:
                for nm, ln in _loads(h.type):
                    if nm not in defined and nm not in _OK:
                        bad.append((cell, ln, nm))
            if h.name:
                defined.add(h.name)
            _walk(h.body, defined, bad, cell)
        _walk(getattr(s, "orelse", []), defined, bad, cell)
        _walk(getattr(s, "finalbody", []), defined, bad, cell)


def undefined_reads(sources):
    """[(cell number, line, name)] for every top-level read of a name nothing earlier defined."""
    defined, bad = set(), []
    for i, src in enumerate(sources, 1):
        _walk(ast.parse(src).body, defined, bad, i)
    return bad


def _cells(path):
    return ["".join(c["source"]) for c in json.load(open(path, encoding="utf-8"))["cells"]]


@pytest.mark.parametrize("path", [REAL, SMOKE], ids=["real", "smoke"])
def test_no_cell_reads_a_name_that_is_only_assigned_in_a_later_cell(path):
    assert undefined_reads(_cells(path)) == []


def test_the_checker_is_not_inert_it_flags_a_planted_use_before_definition():
    assert undefined_reads(["x = 1", "y = x + z", "z = 2"]) == [(2, 1, "z")]
    assert undefined_reads(["x = 1", "def f():\n    return later\nlater = 2", "print(f(), [q for q in range(x)])"]) == []     # a function body is not executed at definition; a comprehension variable is local


@pytest.mark.parametrize("path", [REAL, SMOKE], ids=["real", "smoke"])
def test_the_old_placement_of_the_weights_check_in_cell_2_is_caught(path):
    cells = _cells(path)
    old = 'import hashlib\n_w = hashlib.sha256(open(os.path.join(ADAPTER_DIR, "adapter_model.safetensors"), "rb").read()).hexdigest()\n'
    flagged = undefined_reads([cells[0], cells[1] + "\n" + old] + cells[2:])
    assert [(c, n) for c, _, n in flagged] == [(2, "ADAPTER_DIR")], flagged


@pytest.mark.parametrize("smoke", [False, True], ids=["real", "smoke"])
def test_the_weights_check_runs_in_cell_3_after_the_adapter_dir_is_final_and_hashes_in_chunks(tmp_path, smoke):
    nb, _ = N.build(str(tmp_path / "n.ipynb"), smoke=smoke, **({} if smoke else {"revision": N.ADAPTER_REVISION, "weights": N.ADAPTER_WEIGHTS_SHA256}))
    c = ["".join(x["source"]) for x in nb["cells"]]
    assert "adapter weights pinned" not in c[1] and "rec[" not in c[1]                      # nothing in cell 2 reads cell 3's names
    c3 = c[2]
    a, w, need, rec_, ds = (c3.index(t) for t in ("ADAPTER_DIR = os.path.join(ADAPTER_DIR, ADAPTER_SUBDIR)", "assert _w == ADAPTER_WEIGHTS_SHA256", "assert need <= set(os.listdir(ADAPTER_DIR))",
                                                   'rec = json.load(open(os.path.dirname(VALID)', 'rec["dataset_sha256"].startswith('))
    assert a < need < w < rec_ < ds                                                          # the weights check sits after the need-files assert and before the dataset/receipt block, which comes after the receipt is read
    assert "iter(lambda: _f.read(" in c3 and ".read()).hexdigest()" not in c3.split("assert _w ==")[0].split("_h = hashlib")[-1]      # chunked, not one read() of the whole file
    assert c3.index("v20 adapter weights pinned") < c3.index("hf_hub_download(SEALED") if not smoke else True
