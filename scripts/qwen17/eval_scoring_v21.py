# -*- coding: utf-8 -*-
"""THE v21 ANSWER SCORER: `eval_scoring.py` (pinned by the notebooks that already ran, so NOT edited) with ONE pre-registered difference, PC8 (founder, 2026-12-29; docs/decisions/2026-12-29_v21_pc8_worked_figures.md, written before any v21 run):
`figures_not_in_question_or_facts` (rule V4) drops a figure that is the exactly recomputed result of an equation stated in the reply whose operands all appear in the question or the shown facts (or are the verified result of an earlier equation in the reply), and adds the stated result of an equation that does
not compute. The same function as production's checker (chike.worked_equation). The V4 bar (at most 2 %) is unchanged. Report the v20 scorer's number beside this one: `eval_scoring.score` still gives it."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (HERE, REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import eval_scoring as ES  # noqa: E402
from chike import worked_equation as WE  # noqa: E402

KEY = "figures_not_in_question_or_facts"
load_rows, predict, score_understand = ES.load_rows, ES.predict, ES.score_understand
_base_score_answer = ES.score_answer


def _norm(n):
    try:
        return WE.norm(n)
    except ValueError:
        return n


def score_answer(row, pred_text):
    res = _base_score_answer(row, pred_text)
    if KEY in res:
        facts = row.get("facts") or []
        texts = [row.get("question") or ""] + ([str(f) for f in facts] if isinstance(facts, list) else [str(facts)])
        worked, false = WE.settle((ES._parse(pred_text) or {}).get("answer") or "", texts)
        res[KEY] = sorted({n for n in res[KEY] if _norm(n) not in worked} | set(false))
    return res


def score(rows, preds):
    """`eval_scoring.score` with the v21 `score_answer`; the frozen module is put back as it was."""
    ES.score_answer = score_answer
    try:
        return ES.score(rows, preds)
    finally:
        ES.score_answer = _base_score_answer
