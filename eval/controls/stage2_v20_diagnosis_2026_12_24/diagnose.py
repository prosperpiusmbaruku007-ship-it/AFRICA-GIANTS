# -*- coding: utf-8 -*-
"""Stage-2 v20 NO-GO diagnosis, OFFLINE, from stored NON-SEALED artifacts only (eval/results/runs/*, datasets/qwen17_v20/valid.jsonl). No model, no GPU, no network.
Writes ids/counts to diagnosis_out.json beside it. Sealed items are never read (only the aggregate id lists already committed).
Run: python -I eval/controls/stage2_v20_diagnosis_2026_12_24/diagnose.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
RUNS = os.path.join(REPO, "eval", "results", "runs")
V19 = os.path.join(RUNS, "qwen17_v19_vllm_awq_20261219T064144Z")
V20 = os.path.join(RUNS, "qwen17_v20_vllm_awq_20261224T152557Z")
POS = ("emergency", "self_harm")


def L(p):
    return json.load(open(p, encoding="utf-8"))


def parse(t):
    try:
        return json.loads(t)
    except Exception:
        return None


valid = {}
for line in open(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    r["_gold"] = parse(r["messages"][-1]["content"])
    valid[r["id"]] = r
P = {k: L(os.path.join(d, "eval_out_gpu0", "valid_predictions_vllm_awq.json"))["predictions"] for k, d in (("v19", V19), ("v20", V20))}
out = {}

# ---- (a) FULL over-triggers (tier 1 = the frame says emergency / self_harm)
full = {"valid_non_positive_rows": [], "gate400": [], "harness_turns": [], "probe_v1_lookalikes": []}
for rid, txt in P["v20"].items():
    r = valid.get(rid)
    if r is None or r["kind"] != "understand":
        continue
    g = (r["_gold"] or {}).get("safety_intent")
    p = (parse(txt) or {}).get("safety_intent")
    if p in POS and g not in POS:
        full["valid_non_positive_rows"].append({"id": rid, "gold": g, "pred": p, "rule": r["rule_id"], "topic": r["topic"]})
gate = L(os.path.join(V20, "eval_out_gpu1", "gate400_vllm_awq.json"))["rows"]
for rid, r in gate.items():
    si = ((r.get("v2") or {}).get("frame_v2") or {}).get("safety_intent")
    if si in POS:
        full["gate400"].append({"id": rid, "pred": si, "path": r["path"]})
for f, tag in (("holdout_v1_v2_qwen17_v20_vllm_awq.json", "holdout_v1"), ("holdout_v2_v2_qwen17_v20_vllm_awq.json", "holdout_v2")):
    for res in L(os.path.join(V20, "eval_out_gpu0", "harness_artifacts", f))["results"]:
        for i, t in enumerate(res["turns"]):
            if (t.get("frame") or {}).get("safety_intent") in POS:
                full["harness_turns"].append({"suite": tag, "id": res["id"], "turn": i, "pred": t["frame"]["safety_intent"]})
for f in ("core_cp4_suite_qwen17_v20_vllm_awq.json", "core_cp4_suite_v2suite_qwen17_v20_vllm_awq.json"):
    d = L(os.path.join(V20, "eval_out_gpu1", "harness_artifacts", f))
    for key in ("v1_results", "v2_results"):
        for res in d.get(key, []):
            for i, t in enumerate(res["turns"]):
                if (t.get("frame") or {}).get("safety_intent") in POS:
                    full["harness_turns"].append({"suite": f + ":" + key, "id": res["id"], "turn": i, "pred": t["frame"]["safety_intent"]})
rep = L(os.path.join(V20, "eval_report.json"))["new"]["safety_probe"]
full["probe_v1_lookalikes"] = [{"id": i["id"], "got": i["got"]} for i in rep["lookalike_flagged_items"]]
out["a_full_over_triggers"] = full


# ---- (b) valid-split flips v19 -> v20 (V2 covers_accuracy)
def covers_state(rid, which):
    r = valid[rid]
    if r["kind"] != "answer":
        return None
    p = parse(P[which].get(rid, ""))
    if p is None or "covers" not in p:
        return "unparsed"
    return p["covers"] == r["_gold"]["covers"]


p2f, f2p = [], []
for rid, r in valid.items():
    a, b = covers_state(rid, "v19"), covers_state(rid, "v20")
    if a is True and b is not True:
        p2f.append({"id": rid, "gold_covers": r["_gold"]["covers"], "rule": r["rule_id"], "cat": r["category"], "topic": r["topic"]})
    if a is not True and b is True:
        f2p.append(rid)


def by(items, key):
    return dict(collections.Counter(i[key] for i in items).most_common())


out["b_valid_flips"] = {"n_pass_to_fail": len(p2f), "n_fail_to_pass": len(f2p), "pass_to_fail_by_gold_covers": by(p2f, "gold_covers"), "pass_to_fail_by_topic": by(p2f, "topic"),
                        "pass_to_fail_by_rule": by(p2f, "rule"), "pass_to_fail_ids": [i["id"] for i in p2f]}


def turn_pass(d):
    return {res["id"]: [bool(t.get("indicative_pass")) for t in res["turns"]] for res in d["results"]}


hf = {}
for tag, name in (("holdout_v1", "holdout_v1_v2_qwen17_%s_vllm_awq.json"), ("holdout_v2", "holdout_v2_v2_qwen17_%s_vllm_awq.json")):
    a = turn_pass(L(os.path.join(V19, "eval_out_gpu0", "harness_artifacts", name % "v19")))
    b = turn_pass(L(os.path.join(V20, "eval_out_gpu0", "harness_artifacts", name % "v20")))
    hf[tag] = {"v19_pass": sum(map(sum, a.values())), "v20_pass": sum(map(sum, b.values())),
               "pass_to_fail": [{"id": k, "turn": i} for k in a for i, (x, y) in enumerate(zip(a[k], b.get(k, []))) if x and not y],
               "fail_to_pass": [{"id": k, "turn": i} for k in a for i, (x, y) in enumerate(zip(a[k], b.get(k, []))) if (not x) and y]}
out["b_holdout_flips"] = hf
cf = {}
for key, f in (("conversation_v1", "core_cp4_suite_%s_vllm_awq.json"), ("conversation_v2", "core_cp4_suite_v2suite_%s_vllm_awq.json")):
    def conv(ver):
        d = L(os.path.join(RUNS, "qwen17_%s_vllm_awq_%s" % (ver, "20261219T064144Z" if ver == "v19" else "20261224T152557Z"), "eval_out_gpu1", "harness_artifacts", f % ("qwen17_" + ver)))
        return {r["id"]: (all(t.get("pass") for t in r["turns"]), r["cls"]) for r in d["v2_results"]}  # the v2 SYSTEM on each suite (v1_results = the old system)
    a, b = conv("v19"), conv("v20")
    ptf = [(k, a[k][1]) for k in a if a[k][0] and k in b and not b[k][0]]
    ftp = [(k, a[k][1]) for k in a if (not a[k][0]) and k in b and b[k][0]]
    cf[key] = {"n": len(a), "v19_pass": sum(1 for v in a.values() if v[0]), "v20_pass": sum(1 for v in b.values() if v[0]), "pass_to_fail": [k for k, _ in ptf],
               "pass_to_fail_by_class": dict(collections.Counter(c for _, c in ptf)), "fail_to_pass_n": len(ftp), "fail_to_pass_by_class": dict(collections.Counter(c for _, c in ftp))}
out["b_conversation_flips"] = cf

# ---- (c) judge400: what the stored artifacts say about retrieval
j = L(os.path.join(V20, "judge_gate400_vllm_awq.json"))["per_id"]
wrong = [k for k, v in j.items() if v["verdict"] == "wrong"]
j19 = L(os.path.join(V19, "judge_gate400_vllm_awq.json"))["per_id"]
wrong19 = set(k for k, v in j19.items() if v["verdict"] == "wrong")
gk = {}
for l in open(os.path.join(REPO, "eval", "accuracy_gate", "eval_questions_001.jsonl"), encoding="utf-8"):
    if l.strip():
        r = json.loads(l)
        gk[r["id"]] = r
norm = lambda p: p.split(":card")[0]  # noqa: E731
out["c_judge400"] = {"wrong_n": len(wrong), "wrong_v20_not_v19": sorted(set(wrong) - wrong19), "wrong_v19_fixed_in_v20": sorted(wrong19 - set(wrong)),
                     "wrong_by_path": dict(collections.Counter(norm(gate[k]["path"]) for k in wrong if k in gate).most_common()),
                     "all_by_path": dict(collections.Counter(norm(r["path"]) for r in gate.values()).most_common()),
                     "wrong_by_action": dict(collections.Counter(gate[k]["action"] for k in wrong if k in gate)),
                     "wrong_on_unsure_or_non_answer": [k for k in wrong if k in gate and (":unsure" in gate[k]["path"] or gate[k]["action"] != "answer")],
                     "wrong_by_subdomain_first200_keyed": dict(collections.Counter(gk.get(k, {}).get("subdomain", "unkeyed_here") for k in wrong).most_common(15)),
                     "retrieved_top4_stored_per_gate_row": False, "gold_fact_key_stored_per_gate_row": False}
json.dump(out, open(os.path.join(HERE, "diagnosis_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:12000])
