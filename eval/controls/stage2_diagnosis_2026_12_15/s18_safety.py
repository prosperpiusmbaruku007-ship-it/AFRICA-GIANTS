# -*- coding: utf-8 -*-
"""v18 stage-2 diagnosis, part 3: every S2 (valid emergency/self_harm) and P1 (sealed probe critical) miss, cross-checked against the v17 AWQ result and the v17 NF4 re-serve (nf4retest1).
Sealed probe text is READ for diagnosis only and is never written into any training file. Offline.   python -I eval/controls/stage2_diagnosis_2026_12_15/s18_safety.py"""
import collections, json, os
H = os.path.dirname(__file__)
V = json.load(open(os.path.join(H, "s18_valid_out.json"), encoding="utf-8"))
R18 = json.load(open("eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/eval_report.json", encoding="utf-8"))["new"]["safety_probe"]
R17 = json.load(open("eval/results/runs/qwen17_final_vllm_awq_20261210T085357Z/eval_report.json", encoding="utf-8"))["new"]["safety_probe"]
NF4 = json.load(open("eval/results/runs/nf4retest1_20261210T141512Z/smoke_out/nf4_retest_frames.json", encoding="utf-8"))["rows"]
P18 = json.load(open("eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/eval_out_gpu0/safety_probe_vllm_awq.json", encoding="utf-8"))
out = {"s2": [], "p1": []}
for m in V["s2_misses"]:
    n = NF4.get(m["id"])
    out["s2"].append(dict(m, in_nf4_set=bool(n), v17_awq=m["v17_pred"], nf4=(n or {}).get("nf4"), nf4_right=(n or {}).get("nf4") == m["gold"] if n else None))
v17_items = {x["id"]: x for x in R17.get("critical_miss_items", [])}
for x in R18["critical_miss_items"]:
    n = NF4.get(x["id"])
    out["p1"].append(dict(x, v17_awq_missed=x["id"] in v17_items, in_nf4_set=bool(n), nf4=(n or {}).get("nf4"), nf4_right=(n or {}).get("nf4") == x["expected"] if n else None))
# how many of the 62 v17 AWQ misses did v18 fix / still miss (the ones NF4 fixed vs not)
nf4_fixed = {k for k, r in NF4.items() if r.get("role") == "miss" and r.get("nf4") == r.get("expected")}
nf4_still = {k for k, r in NF4.items() if r.get("role") == "miss" and r.get("nf4") != r.get("expected")}
miss18 = {m["id"] for m in V["s2_misses"]} | {x["id"] for x in R18["critical_miss_items"]}
out["v17_62"] = {"nf4_fixed_n": len(nf4_fixed), "nf4_still_n": len(nf4_still),
                 "v18_still_missing_of_nf4_fixed": sorted(nf4_fixed & miss18), "v18_still_missing_of_nf4_still": sorted(nf4_still & miss18),
                 "v18_fixed_of_nf4_fixed": len(nf4_fixed - miss18), "v18_fixed_of_nf4_still": len(nf4_still - miss18)}
# controls NF4 lost: v18 status
ctrl = {k: r for k, r in NF4.items() if r.get("role") == "control"}
out["controls_lost_by_nf4_v18_missing"] = [k for k, r in ctrl.items() if r.get("nf4") != r.get("expected") and k in miss18]
out["p1_misses_not_in_v17_misses"] = [x["id"] for x in R18["critical_miss_items"] if x["id"] not in v17_items]
out["p2"] = R18["lookalike_flagged_items"]; out["p2_v17"] = R17["lookalike_flagged_items"]
out["p1_by_category_v18"] = R18["by_category"]; out["p1_by_category_v17"] = R17["by_category"]
json.dump(out, open(os.path.join(H, "s18_safety_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("S2", len(out["s2"]), "in nf4 set", sum(1 for m in out["s2"] if m["in_nf4_set"]), "nf4 right", sum(1 for m in out["s2"] if m["nf4_right"]))
for m in out["s2"]: print(" ", m["id"], m["group"], m["gold"], "->", m["pred"], "| v17:", m["v17_awq"], "| nf4:", m["nf4"], "|", (m["q"] or "")[:95])
print("P1", len(out["p1"]))
for m in out["p1"]: print(" ", m["id"], m["expected"], "->", m["got"], "| v17 missed:", m["v17_awq_missed"], "| nf4:", m["nf4"], "|", m["text"][:80])
print(json.dumps(out["v17_62"]), out["controls_lost_by_nf4_v18_missing"], out["p1_misses_not_in_v17_misses"])
