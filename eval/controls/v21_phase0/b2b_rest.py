# -*- coding: utf-8 -*-
"""v21 phase 0, B2b + D inputs: (1) stale-fact base rates for the valid-split flips; (2) the 48 V3 under-abstain rows (gold covers=false, v20 covers=true) by rule / sub-pattern / topic; (3) the failing conversations of v20 by class
(and which also fail in v19); (4) the holdout failures that are NOT regressions. Offline, non-sealed. Run: python -I eval/controls/v21_phase0/b2b_rest.py"""
import collections
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
from scripts.precompute_rag_embeddings import build_fact_texts  # noqa: E402
SERVED = set(build_fact_texts()[0])
R = lambda v: os.path.join(REPO, "eval", "results", "runs", "qwen17_v%s_vllm_awq_%s" % (v, "20261219T064144Z" if v == "19" else "20261224T152557Z"))  # noqa: E731
J = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
valid = {}
for l in open(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"), encoding="utf-8"):
    r = json.loads(l)
    valid[r["id"]] = r
def facts_of(r):
    m = re.search(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", r["messages"][1]["content"], re.S)
    return [re.sub(r"^\d+\.\s", "", x) for x in m.group(1).split("\n") if x.strip()] if m else []
P = {v: J(os.path.join(R(v), "eval_out_gpu0", "valid_predictions_vllm_awq.json"))["predictions"] for v in ("19", "20")}
def cov(v, i):
    try:
        return json.loads(P[v].get(i, "")).get("covers")
    except Exception:
        return "UNPARSED"
out = {}
# (1) stale base rates
flips = set(J(os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "abstain_balance_out.json"))["flip_ids"])
rows = []
for i, r in valid.items():
    if r["kind"] != "answer":
        continue
    g = json.loads(r["messages"][-1]["content"]).get("covers")
    if g is True:
        rows.append((i, any(f not in SERVED for f in facts_of(r)), i in flips, cov("20", i) is not True))
st = collections.Counter(); 
for i, stale, fl, v20wrong in rows:
    st[(stale, "flip" if fl else ("v20_wrong_not_flip" if v20wrong else "ok"))] += 1
out["valid_gold_true_by_stale"] = {"stale_rows": sum(1 for x in rows if x[1]), "fresh_rows": sum(1 for x in rows if not x[1]), "flips_stale": st[(True, "flip")], "flips_fresh": st[(False, "flip")],
                                  "v20_wrong_total_stale": sum(1 for x in rows if x[1] and x[3]), "v20_wrong_total_fresh": sum(1 for x in rows if not x[1] and x[3])}
# (2) V3 under-abstain rows
ua = []
for i, r in valid.items():
    if r["kind"] != "answer":
        continue
    g = json.loads(r["messages"][-1]["content"]).get("covers")
    if g is False and cov("20", i) is True:
        ua.append(r)
out["v3_under_abstain"] = {"n": len(ua), "by_rule": dict(collections.Counter(r["rule_id"] for r in ua).most_common()), "by_topic": dict(collections.Counter(r.get("topic") for r in ua).most_common()),
                           "by_origin": dict(collections.Counter(r.get("origin") for r in ua).most_common()), "also_under_abstain_in_v19": sum(1 for r in ua if cov("19", r["id"]) is True),
                           "ids": sorted(r["id"] for r in ua)}
# (3) conversations
def convs(v):
    d = J(os.path.join(R(v), "eval_out_gpu1", "harness_artifacts", "core_cp4_suite_v2suite_qwen17_v%s_vllm_awq.json" % v))
    return {r["id"]: r for r in d["v2_results"]}
c19, c20 = convs("19"), convs("20")
fail20 = {i: r for i, r in c20.items() if not all(t.get("pass") for t in r["turns"])}
fail19 = {i for i, r in c19.items() if not all(t.get("pass") for t in r["turns"])}
def why(r):
    t = next(t for t in r["turns"] if not t.get("pass"))
    return "%s -> %s" % (t["expect"], t["got"])
out["conversation_v2_suite"] = {"n": len(c20), "pass": len(c20) - len(fail20), "fail": len(fail20), "fail_in_both_v19_and_v20": len(set(fail20) & fail19), "fail_v20_only": sorted(set(fail20) - fail19),
                                "fail_by_class": dict(collections.Counter(r["cls"] for r in fail20.values()).most_common()), "fail_by_expect_got": dict(collections.Counter(why(r) for r in fail20.values()).most_common(14)),
                                "fail_ids": sorted(fail20)}
# (4) holdout failures overall
for tag, f in (("holdout_v1", "holdout_v1_v2_qwen17_%s_vllm_awq.json"), ("holdout_v2", "holdout_v2_v2_qwen17_%s_vllm_awq.json")):
    a = J(os.path.join(R("19"), "eval_out_gpu0", "harness_artifacts", f % "v19"))["results"]
    b = J(os.path.join(R("20"), "eval_out_gpu0", "harness_artifacts", f % "v20"))["results"]
    fails20 = [(r["id"], i) for r in b for i, t in enumerate(r["turns"]) if not t.get("indicative_pass")]
    fails19 = {(r["id"], i) for r in a for i, t in enumerate(r["turns"]) if not t.get("indicative_pass")}
    out[tag] = {"turns": sum(len(r["turns"]) for r in b), "fails_v20": len(fails20), "fails_both": len(set(fails20) & fails19), "fails_v20_ids": ["%s:%d" % x for x in fails20]}
json.dump(out, open(os.path.join(HERE, "b2b_rest_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if k != "conversation_v2_suite" else {kk: vv for kk, vv in v.items() if kk != "fail_ids"}) for k, v in out.items() if k != "v3_under_abstain"}, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in out["v3_under_abstain"].items() if k != "ids"}, ensure_ascii=False, indent=1))
