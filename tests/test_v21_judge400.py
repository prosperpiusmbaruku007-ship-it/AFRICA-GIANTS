# -*- coding: utf-8 -*-
"""The judge400 queue and bracket are computed one way for the live system and for v21: settled keys + today's scorer, never the flags stored on the day of a gate."""
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
import gate_keys_v21 as GK  # noqa: E402
import live_rejudge_v21 as LR  # noqa: E402
import make_v21_notebook as NB  # noqa: E402
import stage2_v21_report as R  # noqa: E402
import v21_judge400 as J  # noqa: E402


def _load(rel):
    with io.open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return json.load(f)


class FakeJudge:
    """gives each question the letter of `letters`."""
    def __init__(self, letters, errors=0):
        from chike import judge
        self.__dict__.update({k: getattr(judge, k) for k in dir(judge) if not k.startswith("__")})
        text = {}
        for r in GK.judged_rows(LR.live_answers(REPO), REPO):
            text[(r["question_sw"], judge.clean_for_judge(r["generated"]))] = r["id"]

        def majority(q, gold, reply, api_key=None, **k):
            v = J.VERDICT[letters[text[(q, reply)]]]
            return {"verdict": v, "votes": {v: 5}, "tie": False, "n": 5, "err_count": errors, "providers": ["p"], "pin": 1, "pout": 1}
        self.judge_majority = majority


@pytest.fixture(scope="module")
def letters():
    return _load(LR.OUT)["per_id"]


def test_the_stored_bar_and_queue_are_current():
    q = J.live_queue(REPO)
    assert q == _load(J.QUEUE)
    assert q["bracket"] == {"upper": [315, 376], "lower": [290, 376]} and len(q["queued_false_pass_ids"]) == 25
    assert R.baseline(REPO)["judge400"]["baseline"] == 0.8378
    assert q["judge_undetermined"]["excluded_from_the_376"] == ["eval_107"]
    o = q["outside_the_376"]
    assert o["out_of_corpus"] + len(o["clarifying_question"]) + len(o["judge_undetermined"]) == 400 - 376
    assert len(q["why_the_old_gate_file_gives_27"]["differences"]) == 8


def test_day_of_flags_never_reach_the_queue(letters, monkeypatch):
    """planted: every stored flag inverted. The old lookup changes, the re-judge's rows do not."""
    stored = _load(LR.STORED)["rows"]
    turned = [dict(r, reliable=not r["reliable"], **{"pass": not r["pass"]}) for r in stored]
    assert J.day_of_queue(turned, letters) != J.day_of_queue(stored, letters)      # POSITIVE CONTROL
    want = J.live_queue(REPO)["queued_false_pass_ids"]
    assert J.day_of_queue(stored, letters) != want
    real = json.load
    answers = LR.live_answers(REPO)

    def load(f, *a, **k):
        d = real(f, *a, **k)
        return dict(d, rows=turned) if str(getattr(f, "name", "")).endswith("gate_production_0e11c3d.json") else d
    monkeypatch.setattr(json, "load", load)
    rows = GK.judged_rows(answers, REPO)
    monkeypatch.undo()
    assert sorted(J.report(rows, letters)["disagreement_queue"]["false_pass_candidates"]) == want


def test_the_stage2_judge_step_gives_the_same_numbers_on_the_same_replies(letters):
    """the notebook's own call, on the live replies with the live letters: the stored bar, bracket and queue come back."""
    import eval_judge as EJ
    assert "EJ.run_judge(GK.judged_rows(" in NB.JUDGE_NEW and "build_rows" not in NB.JUDGE_NEW and "gate_production" not in NB.JUDGE_NEW
    jr = EJ.run_judge(GK.judged_rows(LR.live_answers(REPO), REPO), "k", judge=FakeJudge(letters), log=lambda *a: None)
    b, want = jr["report"]["bar_a_headline_bracket"], J.live_queue(REPO)
    assert {k: [b[k]["pass"], b[k]["total"]] for k in ("upper", "lower")} == want["bracket"]
    assert sorted(jr["report"]["disagreement_queue"]["false_pass_candidates"]) == want["queued_false_pass_ids"]


def test_the_smoke_notebook_uses_that_step():
    nb = _load("qwen17_kaggle/eval_vllm_awq_v21_SMOKE_qwen17.ipynb")
    src = "\n".join("".join(c["source"]) for c in nb["cells"])
    assert NB.JUDGE_NEW.split("\n")[1].strip() in src and "EJ.build_rows(" not in src


def test_a_judge_failure_is_judged_again_the_same_way(letters, monkeypatch):
    seen = {}
    monkeypatch.setattr(R, "evaluate", lambda new, base, **k: seen.update(new=new, base=base, k=k) or {"decision": "X"})
    dec = {"inputs": {"new": {"judge": {"status": "JUDGE_FAILED"}}, "base": {}, "sealed": None, "limbs": None, "tier2": False, "coverage": None}}
    ans = LR.live_answers(REPO)
    jr, res = J.rerun(ans, dec, "k", judge=FakeJudge(letters))
    assert res["result"] == {"decision": "X"} and res["inputs"]["new"]["judge"]["status"] == "ok" and seen["base"]["judge400"]["baseline"] == 0.8378
    assert seen["new"]["judge"]["bracket"]["upper"]["pass"] == 315 and seen["new"]["judge"]["bracket"]["lower"]["pass"] == 290
    with pytest.raises(SystemExit):
        J.rerun(ans, {"inputs": dict(dec["inputs"], new={"judge": {"status": "ok"}})}, "k", judge=FakeJudge(letters))
    with pytest.raises(SystemExit):
        J.rerun(ans, dec, "k", judge=FakeJudge(letters, errors=5))
