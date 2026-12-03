# -*- coding: utf-8 -*-
"""COVERS GATE outcome on the 142 rows, DERIVED from the recorded SELECT run (eval/results/three_arm_2026_12_03.json, build 52ec8fa), founder 2026-12-03 decision 2. NOT a live run of the gate.

WHY DERIVING IS EXACT FOR THIS QUESTION. The gate (chike.core_v2.selection.run(..., covers_only=True)) is SELECT's own front half: same candidates, same deterministic coverage, same guided call. It differs only AFTER the
covers verdict: SELECT then checks picks / English rows / length / locality; the gate does not. So a recorded SELECT row maps to the gate mechanically:
  below_floor | uncovered:* | model_says_none      -> the gate ABSTAINS ('Sina uhakika')   (SELECT abstained for the same reason)
  picked | too_long | picked_english_row | unusable_text | locality:* | bad_shape | select_error  -> the gate PASSES, v1 answers (v1's text is the recorded v1 arm, same host; greedy)
  not_applicable (an engine / fixed statement / refusal answered; the fact path never ran)   -> the gate is not reached
A gate-pass row's reply IS v1's reply, so 'equal' for it is by construction, not a judgement; only the abstained rows need a hand verdict, and they are the ones read below (hand verdicts from
eval/results/select_vs_v1_hand_read_2026_12_03.json, which read the same replies; `covered` is my reading of whether a CONFIRMED fact/gold covers the question).
LIMIT: the live gate on a deployed build has not been run. It will give the same verdicts if the model call is deterministic for an identical prompt; that is checked by the live run, not assumed here."""
import json
import os
import sys
from collections import Counter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ABSTAIN = ("below_floor", "model_says_none")
COVERED = {"eval_220": True, "core_111": True, "adv_11": None, "gp_03": False, "gp_05": False, "gp_09": False, "gp_17": False, "gp_16": False}   # None = not established


def main():
    rows = json.load(open(os.path.join(REPO, "eval/results/three_arm_2026_12_03.json"), encoding="utf-8"))["rows"]
    hand = json.load(open(os.path.join(REPO, "eval/results/select_vs_v1_hand_read_2026_12_03.json"), encoding="utf-8"))["rows"]
    out, tally, pops = {}, Counter(), {}
    for i, r in rows.items():
        o = (r["select"].get("out") or {})
        p = o.get("path") or ""
        why = ((o.get("v2") or {}).get("phrase") or {}).get("why") or ""
        if p.startswith("fact:v2:select") and (why.split(":")[0] in ABSTAIN or why.startswith("uncovered")):
            state, verdict = "abstained", hand[i]["verdict"]
        elif p.startswith("fact:v2:select") or why.startswith(("bad_shape", "select_error")) or p == "fact":
            state, verdict = "passed_to_v1", "equal"
        else:
            state, verdict = "not_reached", "equal"
        out[i] = {"pop": r["pop"], "gate": state, "verdict_vs_v1": verdict, "why": why or None, "covered": COVERED.get(i)}
        tally[(state, verdict)] += 1
        pops.setdefault(r["pop"], Counter())[state] += 1
    ab = {i: v for i, v in out.items() if v["gate"] == "abstained"}
    res = {"derived_from": "eval/results/three_arm_2026_12_03.json (build 52ec8fa)", "NOT_A_LIVE_RUN": True, "n": len(out),
           "verdicts": dict(Counter(v["verdict_vs_v1"] for v in out.values())), "gate_states": dict(Counter(v["gate"] for v in out.values())),
           "sina_uhakika_rate": round(len(ab) / len(out), 4), "abstained_rows": ab, "by_pop_gate_states": {k: dict(v) for k, v in pops.items()},
           "covered_wrongly_abstained": [i for i, v in ab.items() if v["covered"] is True], "covered_unknown": [i for i, v in ab.items() if v["covered"] is None],
           "rows": out}
    json.dump(res, open(os.path.join(REPO, "eval/results/covers_gate_derived_2026_12_03.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("n", "verdicts", "gate_states", "sina_uhakika_rate", "covered_wrongly_abstained", "covered_unknown", "by_pop_gate_states")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
