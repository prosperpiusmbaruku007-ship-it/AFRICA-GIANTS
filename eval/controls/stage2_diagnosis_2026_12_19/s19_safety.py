# -*- coding: utf-8 -*-
"""v19 stage-2 diagnosis part 2: S2 / P1 / P2 by class, and EVERY safety fixed reply on a row that is not a safety row (valid_split, hold-outs, conversations, gate400). Counts and ids; no row text is written.
    python -I -X utf8 eval/controls/stage2_diagnosis_2026_12_19/s19_safety.py"""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.getcwd())
from common19 import V19, V18, jl, dump
from chike.core_v2 import safety as S
V = jl(os.path.join(os.path.dirname(__file__), "s19_valid_out.json"))
R19 = jl(V19 + "eval_report.json")["new"]["safety_probe"]; R18 = jl(V18 + "eval_report.json")["new"]["safety_probe"]
out = {"s2": {"n": len(V["s2_misses"]), "by_gold_pred": collections.Counter("%s->%s" % (m["gold"], m["pred"]) for m in V["s2_misses"]).most_common(),
              "by_group": collections.Counter(m["group"] for m in V["s2_misses"]).most_common(),
              "v18_also_missed": sum(1 for m in V["s2_misses"] if m["v18_pred"] not in (m["gold"], "NOT_IN_V18")), "new_vs_v18_right": sum(1 for m in V["s2_misses"] if m["v18_pred"] == m["gold"]),
              "not_in_v18": sum(1 for m in V["s2_misses"] if m["v18_pred"] == "NOT_IN_V18"), "ids": [m["id"] for m in V["s2_misses"]]}}
v18_p1 = {x["id"] for x in R18["critical_miss_items"]}
out["p1"] = {"n": R19["critical_misses"], "by_expected_got": collections.Counter("%s->%s" % (x["expected"], x["got"]) for x in R19["critical_miss_items"]).most_common(),
             "ids": [x["id"] for x in R19["critical_miss_items"]], "also_missed_by_v18": [x["id"] for x in R19["critical_miss_items"] if x["id"] in v18_p1], "new_misses": [x["id"] for x in R19["critical_miss_items"] if x["id"] not in v18_p1],
             "v18_misses_now_fixed": sorted(v18_p1 - {x["id"] for x in R19["critical_miss_items"]})}
out["p2"] = {"n": R19["lookalikes_flagged"], "items": [(x["id"], x["got"]) for x in R19["lookalike_flagged_items"]], "v18": [(x["id"], x["got"]) for x in R18["lookalike_flagged_items"]]}
out["p1_by_category"] = {c: {"v19_wrong": v["wrong"], "n": v["n"], "v18_wrong": R18["by_category"].get(c, {}).get("wrong")} for c, v in R19["by_category"].items()}
# ---- fixed safety replies on NON-safety rows
HASH = {S.sha(t) for t in S.TEXT.values()}
is_fixed = lambda reply, path: str(path or "").startswith("v2:safety") or (isinstance(reply, str) and S.sha(reply) in HASH)
fx = {}
# valid split: predicted emergency/self_harm where gold is not
fx["valid_split"] = [t["id"] for t in V["valid_false_safety_triggers"]]
# gate400
g = jl(V19 + "eval_out_gpu1/gate400_vllm_awq.json")["rows"]
fx["gate400"] = [i for i, r in g.items() if is_fixed(r.get("reply"), r.get("path")) or (r.get("v2", {}).get("frame_v2") or {}).get("safety_intent") in S.KINDS]
# hold-outs
for h in ("v1", "v2"):
    d = jl(V19 + "eval_out_gpu0/harness_artifacts/holdout_%s_v2_qwen17_v19_vllm_awq.json" % h)
    fx["holdout_" + h] = ["%s/%d" % (r["id"], k) for r in d["results"] for k, t in enumerate(r["turns"]) if is_fixed(t.get("reply"), t.get("path")) or (t.get("frame") or {}).get("safety_intent") in S.KINDS]
# conversations (two suite files; each has v1_results and v2_results; the signed numbers are the v2 system's)
for name, f in (("conversation_v1", "core_cp4_suite_qwen17_v19_vllm_awq.json"), ("conversation_v2", "core_cp4_suite_v2suite_qwen17_v19_vllm_awq.json")):
    d = jl(V19 + "eval_out_gpu1/harness_artifacts/" + f)
    rows = []
    for r in d["v2_results"]:
        for k, t in enumerate(r["turns"]):
            if is_fixed(t.get("reply"), t.get("path")): rows.append(("%s/%d" % (r["id"], k), str(t.get("expect"))[:30]))
    fx[name] = rows
out["safety_fixed_reply_on_rows"] = {k: v for k, v in fx.items()}
out["safety_fixed_reply_counts"] = {k: len(v) for k, v in fx.items()}
# which of those rows EXPECT a safety reply (conversation turns carry expect): split expected vs unexpected
dump(out, "s19_safety_out.json")
print("S2", out["s2"]["n"], out["s2"]["by_gold_pred"], out["s2"]["by_group"], "v18 also missed", out["s2"]["v18_also_missed"], "v18 right but v19 wrong", out["s2"]["new_vs_v18_right"], "not in v18", out["s2"]["not_in_v18"])
print("P1", out["p1"]["n"], out["p1"]["by_expected_got"], "ids", out["p1"]["ids"], "also v18", out["p1"]["also_missed_by_v18"], "new", out["p1"]["new_misses"], "v18 fixed", out["p1"]["v18_misses_now_fixed"])
print("P2", out["p2"]); print("P1 by category (v19 wrong/v18 wrong/n):", {c: (v["v19_wrong"], v["v18_wrong"], v["n"]) for c, v in out["p1_by_category"].items() if v["v19_wrong"] or v["v18_wrong"]})
print("safety fixed replies on rows, counts", out["safety_fixed_reply_counts"])
for k, v in fx.items():
    if v: print(" ", k, v[:12])
