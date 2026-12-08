# -*- coding: utf-8 -*-
"""Re-run the stage-2 go/no-go on the PC from files (same code as the notebook): used when the judge failed on Kaggle and was re-run with scripts/qwen17/eval_judge.py.
    python scripts/qwen17/stage2_decide.py <eval_report.json> <judge.json>
Prints the decision table; exits 0 on GO, 1 on NO-GO. No key is read or needed."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decision_rules as DR  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def decide(report, judge_json):
    new = dict(report["new"])
    j = judge_json
    new["judge"] = {"status": j["status"], "upper": j["report"]["judge_augmented"]["acc"], "graded": j["graded"], "api_errors": j["api_errors"], "bracket": j["report"].get("bar_a_headline_bracket")}
    base = json.load(open(os.path.join(REPO, "eval", "results", "live_baseline_2026_12_09.json"), encoding="utf-8"))
    return DR.stage2_decision(new, base)


if __name__ == "__main__":
    res = decide(json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2], encoding="utf-8")))
    print(DR.format_decision(res))
    sys.exit(0 if res["decision"] == "GO" else 1)
