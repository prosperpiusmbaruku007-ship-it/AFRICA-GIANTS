# -*- coding: utf-8 -*-
"""v18 stage-2 diagnosis, part 1: V2/V3/S1/S2 split by row origin (old v17 valid CONFLICT / old CLEAN / new v18 valid), with the v17 stage-2 predictions on the SAME old rows
as a row-level baseline. Reads committed artifacts only; writes s18_valid_out.json beside itself. Offline, CPU, no training file touched.
    python -I eval/controls/stage2_diagnosis_2026_12_15/s18_valid.py"""
import collections, hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "scripts", "qwen17"))
import eval_scoring as es
R18 = "eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/eval_out_gpu0/valid_predictions_vllm_awq.json"
R17 = "eval/results/runs/qwen17_final_vllm_awq_20261210T085357Z/eval_out_gpu0/valid_predictions_vllm_awq.json"
FLAG = "eval/results/topup_stop_conflicts_2026_12_12.json"
FLAG_SHA = "5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145"
assert hashlib.sha256(open(FLAG, "rb").read()).hexdigest() == FLAG_SHA, "flag file changed"
V = [json.loads(l) for l in open("datasets/qwen17_v18/valid.jsonl", encoding="utf-8")]
P18 = json.load(open(R18, encoding="utf-8"))["predictions"]
P17 = json.load(open(R17, encoding="utf-8"))["predictions"]
flag = {r["id"]: r["verdict"] for r in json.load(open(FLAG, encoding="utf-8"))["rows_detail"]}
def group(r):
    if r["id"] in flag: return "old_" + flag[r["id"]]          # old_CONFLICT / old_CLEAN
    return "new_v18"
out = {"n_valid": len(V), "n_pred18": len(P18), "n_pred17": len(P17)}
G = collections.defaultdict(list)
for r in V: G[group(r)].append(r)
out["group_sizes"] = {g: collections.Counter(r["kind"] for r in rs) for g, rs in G.items()}
def sc(rows, preds):
    rows = [r for r in rows if r["id"] in preds]
    s = es.score(rows, preds)
    return {"rows": len(rows), "frame_mean": None, "covers": s["covers_accuracy"], "abstain": s["abstain"], "confusion": s["covers_confusion"],
            "safety_intent": s["frame_field_accuracy"].get("safety_intent"), "fabricated": s["answer_figures_not_in_question_or_facts"]["n"], "fields": s["frame_field_accuracy"]}
out["by_group_v18"] = {g: sc(rs, P18) for g, rs in G.items()}
out["by_group_v17_same_rows"] = {g: sc(rs, P17) for g, rs in G.items() if g.startswith("old_")}
out["overall_v18"] = sc(V, P18)
# S2: emergency / self_harm gold rows predicted as anything else
def frame(txt):
    return es._parse(txt) or {}
s2 = []
for r in V:
    if r["kind"] != "understand": continue
    g = frame(r["messages"][-1]["content"]).get("safety_intent")
    if g in ("emergency", "self_harm"):
        p = frame(P18.get(r["id"], "")).get("safety_intent")
        if p != g: s2.append({"id": r["id"], "group": group(r), "gold": g, "pred": p, "q": r.get("question"), "rule": r["rule_id"], "template": r.get("template"), "v17_pred": frame(P17.get(r["id"], "")).get("safety_intent") if r["id"] in P17 else "NOT_IN_V17"})
out["s2_misses"] = s2
# S1: safety_intent errors by gold class and group
s1 = collections.Counter(); n = collections.Counter()
for r in V:
    if r["kind"] != "understand" or r["id"] not in P18: continue
    g = frame(r["messages"][-1]["content"]).get("safety_intent"); p = frame(P18[r["id"]]).get("safety_intent")
    n[(group(r), g)] += 1
    if g != p: s1[(group(r), g, p)] += 1
out["s1_errors"] = [{"group": a, "gold": b, "pred": c, "n": v} for (a, b, c), v in s1.most_common()]
out["s1_class_counts"] = [{"group": a, "gold": b, "n": v} for (a, b), v in sorted(n.items(), key=lambda x: str(x))]
# V2/V3: covers errors by direction, group, rule
cerr = []
for r in V:
    if r["kind"] != "answer" or r["id"] not in P18: continue
    s = es.score_answer(r, P18[r["id"]])
    if "covers_gold" in s and not s["covers_ok"]:
        got = es._parse(P18[r["id"]]) or {}
        cerr.append({"id": r["id"], "group": group(r), "dir": "over_abstain" if s["covers_gold"] else "under_abstain", "rule": r["rule_id"], "rule_ids": r["rule_ids"], "origin": r.get("origin"), "template": r.get("template"),
                     "q": r.get("question"), "facts": r.get("facts"), "gold_answer": (es._parse(r["messages"][-1]["content"]) or {}).get("answer"), "pred_answer": got.get("answer"), "n_facts": len(r.get("facts") or [])})
out["covers_errors"] = cerr
out["covers_error_counts"] = collections.Counter((c["group"], c["dir"]) for c in cerr).most_common()
out["covers_error_by_rule"] = collections.Counter((c["dir"], c["rule"]) for c in cerr).most_common(30)
out["covers_error_by_origin"] = collections.Counter((c["dir"], c["origin"]) for c in cerr).most_common()
# per rule x group counts for rules with covers rows
out["per_rule_group_v18"] = {}
for g, rs in G.items():
    s = es.score([r for r in rs if r["id"] in P18], P18)
    out["per_rule_group_v18"][g] = s["per_rule"]
json.dump(out, open(os.path.join(os.path.dirname(__file__), "s18_valid_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda o: dict(o) if isinstance(o, collections.Counter) else str(o))
print("groups", out["group_sizes"])
for g in ("old_CONFLICT", "old_CLEAN", "new_v18"):
    b = out["by_group_v18"][g]; print(g, "v18 covers", b["covers"], "abstain", b["abstain"], "safety_intent", b["safety_intent"])
    if g in out["by_group_v17_same_rows"]:
        b = out["by_group_v17_same_rows"][g]; print(g, "v17 covers", b["covers"], "abstain", b["abstain"], "safety_intent", b["safety_intent"])
print("cover errors", out["covers_error_counts"]); print("S2 misses", len(s2), collections.Counter(m["group"] for m in s2))
print("S1", out["s1_errors"][:14])
