# -*- coding: utf-8 -*-
"""The served-text dedupe in modal_app.retrieve_scored and kaggle/eval.py (2026-12-21, v20.1 landing; file edits only, nothing deployed): a retrieval-only index entry serves its successor's text, so one text must not fill two slots.
Unchanged output when no text repeats, identical to what the W3b gates measured, identical body in both files."""
import ast
import os
import random
import sys

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from chike.core_v2 import phrase as PH  # noqa: E402

FILES = {"modal_app": os.path.join(REPO, "chike-inference", "modal_app.py"), "eval": os.path.join(REPO, "kaggle", "eval.py")}


def _helper_node(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    return [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_top_rows_distinct"][0]


def _fn(path):
    node = _helper_node(path)
    ns = {"np": np}
    exec(compile(ast.Module(body=[node], type_ignores=[]), path, "exec"), ns)
    return ns["_top_rows_distinct"]


def _body_without_imports(node):
    return [ast.dump(n) for n in node.body[1:] if not isinstance(n, ast.Import)]          # [0] is the docstring


def test_both_files_carry_the_same_helper_and_use_it_instead_of_the_raw_argsort():
    assert _body_without_imports(_helper_node(FILES["modal_app"])) == _body_without_imports(_helper_node(FILES["eval"]))
    assert ast.get_docstring(_helper_node(FILES["modal_app"])) == ast.get_docstring(_helper_node(FILES["eval"]))
    ma = open(FILES["modal_app"], encoding="utf-8").read()
    ev = open(FILES["eval"], encoding="utf-8").read()
    assert "top_indices = _top_rows_distinct(scores, self.fact_texts, top_k)" in ma and "np.argsort(scores)[-top_k:][::-1]" not in ma.split("def _top_rows_distinct")[1].split("class ChikeModel")[1]
    assert "top_indices = _top_rows_distinct(scores, fact_texts, top_k)" in ev
    assert "top_indices = np.argsort(scores)[-top_k:][::-1]" not in ma and "top_indices = np.argsort(scores)[-top_k:][::-1]" not in ev


def test_output_is_unchanged_when_no_text_repeats_and_a_repeat_counts_once_in_both_files():
    rnd = np.random.RandomState(11)
    for name, path in FILES.items():
        f = _fn(path)
        for _ in range(200):
            n = rnd.randint(5, 30)
            sc = rnd.rand(n)
            texts = ["t%d" % i for i in range(n)]
            for k in (3, 4):
                assert f(sc, texts, k) == [int(i) for i in np.argsort(sc)[-k:][::-1]], name
        sc = np.array([0.9, 0.89, 0.88, 0.5, 0.1])
        assert f(sc, ["A", "A", "B", "C", "D"], 4) == [0, 2, 3], name        # the second row of "A" is dropped
        assert f(sc, ["A", "A", "B", "C", "D"], 3) == [0, 2], name           # top_k rows first, repeats dropped after: exactly what the gates measured


def test_the_dedupe_in_the_retrieval_functions_leaves_the_selected_facts_identical_to_the_gate_measurement():
    """What the gates measured: the top-4 ROWS go to select_facts, which dedupes. Production now dedupes the same rows before select_facts; the facts the writer sees must be identical, including when two pairs repeat."""
    rnd = random.Random(2)
    f = _fn(FILES["modal_app"])
    for _ in range(2000):
        n = rnd.randint(6, 14)
        texts = ["t%d" % rnd.randint(0, n - 3) for _ in range(n)]            # plenty of repeated texts
        sc = np.array([rnd.uniform(0.70, 0.95) for _ in range(n)])
        top4 = [int(i) for i in np.argsort(sc)[-4:][::-1]]
        measured = PH.select_facts([(texts[i], float(sc[i])) for i in top4], 0.80)
        served = PH.select_facts([(texts[i], float(sc[i])) for i in f(sc, texts, 4)], 0.80)
        assert served == measured
