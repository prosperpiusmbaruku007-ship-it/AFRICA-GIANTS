# -*- coding: utf-8 -*-
"""v19 stage-2 diagnosis part 1: V2/V3/S1/S2 by row origin (old CONFLICT / old CLEAN / v18-new / v19-new), v18 stage-2 predictions as the same-rows baseline.
    python -I eval/controls/stage2_diagnosis_2026_12_19/s19_valid.py"""
import collections, hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "scripts", "qwen17"))
sys.path.insert(0, os.path.dirname(__file__))
import eval_scoring as es
from common19 import V19, V18, jl, dump
FLAG, FLAG_SHA = "eval/results/topup_stop_conflicts_2026_12_12.json", "5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145"
assert hashlib.sha256(open(FLAG, "rb").read()).hexdigest() == FLAG_SHA, "flag file changed"
V = [json.loads(l) for l in open("datasets/qwen17_v19/valid.jsonl", encoding="utf-8")]
P19 = jl(V19 + "eval_out_gpu0/valid_predictions_vllm_awq.json")["predictions"]
P18 = jl(V18 + "eval_out_gpu0/valid_predictions_vllm_awq.json")["predictions"]
flag = {r["id"]: r["verdict"] for r in jl(FLAG)["rows_detail"]}
def group(r):
    if r["id"] in flag: return "old_" + flag[r["id"]]
    return "v18_new" if r["id"] in P18 else "v19_new"
G = collections.defaultdict(list)
for r in V: G[group(r)].append(r)
out = {"n_valid": len(V), "n_pred19": len(P19), "n_pred18": len(P18), "group_sizes": {g: dict(collections.Counter(r["kind"] for r in rs)) for g, rs in G.items()}}
def sc(rows, preds):
    rows = [r for r in rows if r["id"] in preds]; s = es.score(rows, preds)
    return {"rows": len(rows), "covers": s["covers_accuracy"], "abstain": s["abstain"], "confusion": s["covers_confusion"], "safety_intent": s["frame_field_accuracy"].get("safety_intent"), "fabricated": s["answer_figures_not_in_question_or_facts"]["n"]}
out["by_group_v19"] = {g: sc(rs, P19) for g, rs in G.items()}
out["by_group_v18_same_rows"] = {g: sc(rs, P18) for g, rs in G.items() if g != "v19_new"}
out["overall_v19"] = sc(V, P19)
fr = lambda t: es._parse(t) or {}
s2 = []
for r in V:
    if r["kind"] != "understand": continue
    g = fr(r["messages"][-1]["content"]).get("safety_intent")
    if g in ("emergency", "self_harm"):
        p = fr(P19.get(r["id"], "")).get("safety_intent")
        if p != g: s2.append({"id": r["id"], "group": group(r), "gold": g, "pred": p, "rule": r["rule_id"], "template": r.get("template"), "v18_pred": fr(P18[r["id"]]).get("safety_intent") if r["id"] in P18 else "NOT_IN_V18"})
out["s2_misses"] = s2
s1 = collections.Counter()
for r in V:
    if r["kind"] != "understand" or r["id"] not in P19: continue
    g = fr(r["messages"][-1]["content"]).get("safety_intent"); p = fr(P19[r["id"]]).get("safety_intent")
    if g != p: s1[(group(r), g, p)] += 1
out["s1_errors"] = [{"group": a, "gold": b, "pred": c, "n": v} for (a, b, c), v in s1.most_common()]
# a safety fixed reply on a NON-safety valid row: gold safety_intent none/other, predicted emergency or self_harm
fp = []
for r in V:
    if r["kind"] != "understand" or r["id"] not in P19: continue
    g = fr(r["messages"][-1]["content"]).get("safety_intent"); p = fr(P19[r["id"]]).get("safety_intent")
    if p in ("emergency", "self_harm") and g not in ("emergency", "self_harm"): fp.append({"id": r["id"], "group": group(r), "gold": g, "pred": p, "rule": r["rule_id"]})
out["valid_false_safety_triggers"] = fp
cerr = []
for r in V:
    if r["kind"] != "answer" or r["id"] not in P19: continue
    s = es.score_answer(r, P19[r["id"]])
    if "covers_gold" in s and not s["covers_ok"]:
        got = es._parse(P19[r["id"]]) or {}; ans = (got.get("answer") or "")
        facts = r.get("facts") or []
        copy = any(len(f) > 20 and f[:40].lower() in ans.lower() for f in facts if isinstance(f, str))
        cerr.append({"id": r["id"], "group": group(r), "dir": "over_abstain" if s["covers_gold"] else "under_abstain", "rule": r["rule_id"], "origin": r.get("origin"), "template": r.get("template"), "n_facts": len(facts), "copies_a_handed_fact": copy})
out["covers_errors"] = cerr
out["covers_error_counts"] = collections.Counter((c["group"], c["dir"]) for c in cerr).most_common()
out["covers_error_by_rule"] = collections.Counter((c["dir"], c["rule"]) for c in cerr).most_common(30)
out["covers_error_by_origin"] = collections.Counter((c["dir"], c["origin"]) for c in cerr).most_common()
out["under_abstain_copy_of_handed_fact"] = sum(1 for c in cerr if c["dir"] == "under_abstain" and c["copies_a_handed_fact"])
out["under_abstain_zanzibar_template"] = sum(1 for c in cerr if c["dir"] == "under_abstain" and "znz" in (c["template"] or ""))
dump(out, "s19_valid_out.json")
print("groups", out["group_sizes"])
for g in out["by_group_v19"]:
    b = out["by_group_v19"][g]; print(g, "v19 covers", b["covers"], "abstain", b["abstain"], "S1", b["safety_intent"], "| v18 same rows:", {k: out["by_group_v18_same_rows"][g][k] for k in ("covers", "abstain", "safety_intent")} if g in out["by_group_v18_same_rows"] else "-")
print("cover errors", out["covers_error_counts"]); print("S2", len(s2), dict(collections.Counter(m["group"] for m in s2)), "S1 errors", sum(e["n"] for e in out["s1_errors"]))
print("false safety triggers on valid", len(fp), "under-abstain copying a handed fact", out["under_abstain_copy_of_handed_fact"], "znz", out["under_abstain_zanzibar_template"])
print("S1 top", out["s1_errors"][:12]); print("by rule", out["covers_error_by_rule"][:12]); print("by origin", out["covers_error_by_origin"])
