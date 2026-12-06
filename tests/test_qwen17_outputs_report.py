# -*- coding: utf-8 -*-
"""The build report dict in scripts/qwen17/outputs.py must hold every key the grid writer reads. On 2026-12-06 a `# comment` was put in the MIDDLE of the one-line dict literal, which turned the rest of the
line (rows_kept, train, valid, dropped, per_rule, facts ...) into comment text: the builder ran ~20 minutes and then died in write_grid with KeyError: 'rows_kept', after overwriting build_report.json."""
import ast
import os

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "qwen17", "outputs.py")
NEEDED = {"rows_built", "rows_kept", "train", "valid", "dropped", "sealed_questions_compared", "per_rule", "facts", "by_category", "by_kind"}


def _report_keys(src):
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "rows_built" for k in n.keys):
            return {k.value for k in n.keys if isinstance(k, ast.Constant)}
    return set()


def test_the_report_dict_carries_every_key_the_grid_writer_reads():
    assert NEEDED <= _report_keys(open(P, encoding="utf-8").read())


def test_PLANT_a_comment_inside_the_dict_line_is_caught():
    bad = 'report = {"rows_built": 1,   # note "rows_kept": 2, "train": 3' + chr(10) + '}' + chr(10)
    assert not NEEDED <= _report_keys(bad)
