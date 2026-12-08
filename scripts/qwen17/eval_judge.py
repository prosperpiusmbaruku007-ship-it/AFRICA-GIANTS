# -*- coding: utf-8 -*-
"""THE JUDGE STEP FOR THE 400 ANSWERS (R12b: the judge bracket is the Bar A headline; the regex figure is continuity only). Runs INSIDE the stage-2 notebook (Internet on) with the SAME pinned judge as the gate: `chike.judge`
(model qwen/qwen3-32b, provider DeepInfra, temperature 0, seed 42, majority-of-5 via OpenRouter) and the SAME aggregation (`build_confirmation_report`). Items are the 400 synthetic / founder-written gate questions, never participant text.

THE KEY: read ONLY from the Kaggle secret named in the notebook (OPENROUTER_API_KEY) into the environment variable of the same name; its value is passed to the judge call and is NEVER printed, logged or written (no artifact here contains it).
FALLBACK ON A PC if the judge API fails on Kaggle (the stored answers file is a complete input):
    set OPENROUTER_API_KEY=<your key>      (PowerShell: $env:OPENROUTER_API_KEY = "<your key>")
    python scripts/qwen17/eval_judge.py <path to gate400_<stack>.json> <out judge json>
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
KEY_ENV = "OPENROUTER_API_KEY"
CLARIFY_ACTIONS = ("clarify", "not_understood", "topic_clarify")


def build_rows(answers, repo=REPO):
    """The rows build_confirmation_report expects, from the stored `gate400_*.json` (id -> reply record) and the 400 questions."""
    import eval_gate400 as G
    from chike.scoring import scorer_reliability, score_question
    cfg = json.load(open(os.path.join(repo, "kaggle", "chike_config.json"), encoding="utf-8"))
    rows = []
    for q in G.load_questions(repo):
        rec = (answers.get("rows") or {}).get(q["id"], {})
        gen = rec.get("reply")
        if gen is None:
            continue                                                                  # an errored row is not graded (counted by the caller)
        reliable, _why = scorer_reliability(q, gen)
        rows.append({"id": q["id"], "subdomain": q.get("subdomain"), "pass": bool(score_question(q, gen, cfg["refusal_phrases"])), "reliable": bool(reliable),
                     "clarified": rec.get("action") in CLARIFY_ACTIONS, "question_sw": q["question_sw"], "correct_answer_sw": q.get("correct_answer_sw", ""), "generated": gen})
    return rows


def run_judge(rows, api_key, workers=8, log=print, judge=None):
    """Majority-of-5 judge over the gradeable rows; returns {report, graded, api_errors, per_id, status}. `judge` is injectable for tests (the module chike.judge by default)."""
    if judge is None:
        from chike import judge
    gradeable = judge.judge_gradeable(rows)
    t0, done = time.time(), 0

    def one(r):
        return r["id"], judge.judge_majority(r["question_sw"], r.get("correct_answer_sw", ""), judge.clean_for_judge(r["generated"]), api_key=api_key)
    jrows = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for qid, v in ex.map(one, gradeable):
            jrows[qid] = v
            done += 1
            if done % 50 == 0:
                log("judge %d/%d (%.0f s)" % (done, len(gradeable), time.time() - t0))
    for r in rows:
        r["judge"] = jrows[r["id"]]["verdict"] if r["id"] in jrows else None
    errs = sum(v["err_count"] for v in jrows.values())
    calls = sum(v["n"] for v in jrows.values())
    failed = bool(calls) and errs / calls > 0.10 or not jrows
    out = {"status": "JUDGE_FAILED" if failed else "ok", "graded": len(gradeable), "api_errors": errs, "api_calls": calls, "providers": sorted({p for v in jrows.values() for p in v["providers"]}),
           "model": judge.DEFAULT_MODEL, "provider_pin": judge.DEFAULT_PROVIDER, "n_votes": judge.DEFAULT_N, "seed": judge.DEFAULT_SEED,
           "report": judge.build_confirmation_report(rows), "per_id": {k: {"verdict": v["verdict"], "votes": v["votes"], "tie": v["tie"]} for k, v in jrows.items()},
           "usd": round(sum(v["pin"] for v in jrows.values()) * judge.PRICE_IN + sum(v["pout"] for v in jrows.values()) * judge.PRICE_OUT, 4)}
    return out


def main(answers_path, out_path):
    key = os.environ.get(KEY_ENV, "")
    if not key:
        raise SystemExit("%s is not set (on Kaggle: attach the secret of that name; on a PC: set the variable). Nothing was sent anywhere." % KEY_ENV)
    answers = json.load(open(answers_path, encoding="utf-8"))
    rows = build_rows(answers)
    res = run_judge(rows, key)
    res["rows_judged_input"] = len(rows)
    json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("judge status:", res["status"], "| graded", res["graded"], "| api errors", res["api_errors"], "| usd", res["usd"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
