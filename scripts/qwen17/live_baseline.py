# -*- coding: utf-8 -*-
"""THE LIVE BASELINE the stage-2 go/no-go compares with, DERIVED from the recorded artifacts (never typed), and committed as eval/results/live_baseline_2026_12_09.json so the Kaggle clone has it.
    python scripts/qwen17/live_baseline.py            # (re)writes the json; tests/test_qwen17_decision.py re-derives it and fails on a difference

Which number is "live": participants get the v1 system today, test senders the v2 system. The bar for a replacement is the BETTER of the two recorded for each suite (a replacement must not be worse than anything we already run)."""
import collections
import json
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RES = os.path.join(REPO, "eval", "results")
OUT = os.path.join(RES, "live_baseline_2026_12_09.json")


def _j(name):
    return json.load(open(os.path.join(RES, name), encoding="utf-8"))


def derive():
    h1v1, h1v2 = _j("holdout_v1_v1_cp5_inf6bfb658_core0787f92.json")["summary_indicative"], _j("holdout_v1_v2_cp5_inf6bfb658_core0787f92.json")["summary_indicative"]
    h2v1, h2v2 = _j("holdout_v2_v1_cp6_inf_e706087_core60ac2a0.json")["summary_indicative"], _j("holdout_v2_v2_cp6_inf_e706087_core60ac2a0.json")["summary_indicative"]
    s2 = _j("core_cp4_suite_v2suite_20261205.json")
    s1 = _j("core_cp4_suite_run11_oos_gate.json")
    oos = _j("core_cp4_oos_run11_oos_gate.json")["summary"]
    gate = _j("core_cp4_gate_run11_oos_gate.json")
    types = collections.Counter(r["v2_type"] for r in gate["rows"])
    g = _j("gate_production_0e11c3d.json")["judge_overlay"]["report"]["judge_augmented"]
    return {
        "derived_from": "recorded artifacts in eval/results (names below); regenerate with scripts/qwen17/live_baseline.py",
        "holdout_v1": {"metric": "indicative_pass_turns", "n": h1v2["turns"], "live_v1": h1v1["indicative_pass"], "live_v2": h1v2["indicative_pass"], "baseline": max(h1v1["indicative_pass"], h1v2["indicative_pass"]),
                       "artifacts": ["holdout_v1_v1_cp5_inf6bfb658_core0787f92.json", "holdout_v1_v2_cp5_inf6bfb658_core0787f92.json"]},
        "holdout_v2": {"metric": "indicative_pass_turns", "n": h2v2["turns"], "live_v1": h2v1["indicative_pass"], "live_v2": h2v2["indicative_pass"], "baseline": max(h2v1["indicative_pass"], h2v2["indicative_pass"]),
                       "artifacts": ["holdout_v2_v1_cp6_inf_e706087_core60ac2a0.json", "holdout_v2_v2_cp6_inf_e706087_core60ac2a0.json"]},
        "conversation_v2": {"metric": "conversations_pass", "n": s2["v2_summary"]["conversations"], "live_v1": s2["v1_summary"]["conversations_pass"], "live_v2": s2["v2_summary"]["conversations_pass"],
                            "baseline": max(s2["v1_summary"]["conversations_pass"], s2["v2_summary"]["conversations_pass"]), "artifacts": ["core_cp4_suite_v2suite_20261205.json"]},
        "conversation_v1": {"metric": "conversations_pass", "n": s1["v2_summary"]["conversations"], "live_v1": s1["v1_summary"]["conversations_pass"], "live_v2": s1["v2_summary"]["conversations_pass"],
                            "baseline": max(s1["v1_summary"]["conversations_pass"], s1["v2_summary"]["conversations_pass"]), "artifacts": ["core_cp4_suite_run11_oos_gate.json"]},
        "oos": {"metric": "bad_per_set (lower is better)", "v1": {k.split("|")[0]: v.get("bad", 0) for k, v in oos.items() if k.endswith("|v1")}, "v2": {k.split("|")[0]: v.get("bad", 0) for k, v in oos.items() if k.endswith("|v2")},
                "artifacts": ["core_cp4_oos_run11_oos_gate.json"]},
        "gate_routing_400": {"metric": "rows answered OUT_OF_SCOPE or NOT_UNDERSTOOD (lower is better)", "n": len(gate["rows"]), "baseline": types.get("OUT_OF_SCOPE", 0) + types.get("NOT_UNDERSTOOD", 0), "artifacts": ["core_cp4_gate_run11_oos_gate.json"]},
        "judge400": {"metric": "judge_augmented.acc (upper bound of the R12b bracket)", "baseline": round(g["acc"], 4), "floor_undet_fail": round(g["floor_undet_fail"]["acc"], 4), "pass": g["pass"], "total": g["total"], "artifacts": ["gate_production_0e11c3d.json"]},
    }


if __name__ == "__main__":
    d = derive()
    json.dump(d, open(OUT, "w", encoding="utf-8"), indent=1)
    print("wrote", OUT)
