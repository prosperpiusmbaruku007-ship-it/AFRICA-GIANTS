# -*- coding: utf-8 -*-
"""THE DEV REPORT'S THREE EXTRA LINES (founder, 2026-12-29, assembly decision 1): PAYE, SDL and employment terms, REPORTED ONLY. Their topic sizes in v21 differ from the plan (docs/decisions/2026-12-29_v21_t3_assembly_decisions.md), so the DEV
report shows how the model does on each. No bar reads them: the result sits under its own key, says so, and carries no pass or fail.
Pure functions over (rows, predictions); this file opens nothing, so no builder or author sees a DEV item through it."""
import eval_scoring as ES
import eval_scoring_v21 as S21

TOPICS = ("paye", "sdl", "employment_terms")
KEY = "per_topic_reported_only"


def row_ok(row, text):
    """the same per-row verdict `eval_scoring.score` counts in its per-rule lines."""
    if row["kind"] == "understand":
        return bool(ES.score_understand(row, text).get("exact"))
    s = S21.score_answer(row, text)
    return bool(s.get("covers_ok")) and not s.get(S21.KEY)


def topic_lines(rows, preds):
    n = {t: [0, 0] for t in TOPICS}
    for r in rows:
        if not r.get("topic"):
            raise ValueError("a row without a topic cannot be put on a topic line: %s" % r.get("id"))
        if r["topic"] in n and preds.get(r["id"]) is not None:
            n[r["topic"]][1] += 1
            n[r["topic"]][0] += int(row_ok(r, preds[r["id"]]))
    return {"note": "reported only; no bar reads this", "topics": {t: {"ok": a, "n": b, "rate": round(a / b, 4) if b else None} for t, (a, b) in n.items()}}


def report(rows, preds):
    """the v21 score plus the three lines; every other number is unchanged."""
    return dict(S21.score(rows, preds), **{KEY: topic_lines(rows, preds)})
