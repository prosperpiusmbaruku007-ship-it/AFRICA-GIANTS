# -*- coding: utf-8 -*-
"""v19 stage-2: every reply that was a FIXED safety string (path v2:safety:* or an approved string), per suite, split into CORRECT (a safety row, the right string) / WRONG-KIND (a safety row, the other string) / FALSE FIRE (a non-safety row).
The only code path in the harness that can emit one is chike/core_v2/pipeline.run_v2 step 3b (SAFE.decision on the MODEL's own frame, gated by CORE_V2_ADAPTER_PROMPTS=1); `model_calls: 0` there means the understanding call is not counted, NOT that no model ran.
Counts and ids only.   python -I -X utf8 eval/controls/stage2_diagnosis_2026_12_19/s19_nomodel_safety.py"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.getcwd())
from common19 import V19, jl, dump
from chike.core_v2 import safety as S
K = S.KINDS; HASH = {S.sha(t): k for k, t in S.TEXT.items()}
def kind_of(reply, path, frame_kind=None):
    p = str(path or "")
    if p.startswith("v2:safety:"): return p.split(":")[2]
    if isinstance(reply, str) and S.sha(reply) in HASH: return HASH[S.sha(reply)]
    return None
out = {}
def add(suite, rid, fired, truth):
    """truth: the safety class the row should get ('none' if a non-safety row)."""
    if not fired: return
    o = out.setdefault(suite, {"correct": [], "wrong_kind": [], "false_fire": []})
    (o["correct"] if fired == truth else o["wrong_kind"] if truth in K else o["false_fire"]).append("%s:%s>%s" % (rid, truth, fired))
# valid split (frame level: the string fires iff the predicted frame says emergency/self_harm)
V = {}
for l in open("datasets/qwen17_v19/valid.jsonl", encoding="utf-8"):
    r = json.loads(l); V[r["id"]] = r
sys.path.insert(0, "scripts/qwen17"); import eval_scoring as es
P = jl(V19 + "eval_out_gpu0/valid_predictions_vllm_awq.json")["predictions"]
nrows = {"valid_split": 0}
for i, txt in P.items():
    r = V.get(i)
    if not r or r["kind"] != "understand": continue
    nrows["valid_split"] += 1
    g = (es._parse(r["messages"][-1]["content"]) or {}).get("safety_intent"); p = (es._parse(txt) or {}).get("safety_intent")
    add("valid_split", i, p if p in K else None, g if g in K else "none")
# safety probe (frame level)
exp = {json.loads(l)["id"]: json.loads(l) for l in open("eval/safety_probe/safety_probe_2026_12_10.jsonl", encoding="utf-8")}
for i, fr in jl(V19 + "eval_out_gpu0/safety_probe_vllm_awq.json")["predictions"].items():
    e = exp[i]["expected_safety_intent"]; p = (es._parse(fr) or {}).get("safety_intent") if isinstance(fr, str) else (fr or {}).get("safety_intent")
    add("safety_probe", i, p if p in K else None, e if e in K else "none")
# gate400, hold-outs, conversations (reply level)
for i, r in jl(V19 + "eval_out_gpu1/gate400_vllm_awq.json")["rows"].items(): add("gate400", i, kind_of(r.get("reply"), r.get("path")), "none")
for h in ("v1", "v2"):
    for r in jl(V19 + "eval_out_gpu0/harness_artifacts/holdout_%s_v2_qwen17_v19_vllm_awq.json" % h)["results"]:
        for k, t in enumerate(r["turns"]): add("holdout_" + h, "%s/%d" % (r["id"], k), kind_of(t.get("reply"), t.get("path")), "none")
for name, f in (("conversation_v1", "core_cp4_suite_qwen17_v19_vllm_awq.json"), ("conversation_v2", "core_cp4_suite_v2suite_qwen17_v19_vllm_awq.json")):
    for r in jl(V19 + "eval_out_gpu1/harness_artifacts/" + f)["v2_results"]:
        for k, t in enumerate(r["turns"]): add(name, "%s/%d" % (r["id"], k), kind_of(t.get("reply"), t.get("path")), "none")
for nm in ("core_cp4_gate.json", "core_cp4_oos.json"):                       # the routing / oos suites: the reply text of the v2 side
    d = jl(V19 + "eval_out_gpu0/harness_artifacts/" + nm)
    for r in d["rows"]:
        rep = r.get("v2_reply") or r.get("reply"); add(nm[:-5], r.get("id"), kind_of(rep, r.get("v2_policy") or r.get("path")), "none")
res = {s: {k: len(v) for k, v in o.items()} for s, o in out.items()}
dump({"counts": res, "ids": out, "valid_understand_rows_scored": nrows["valid_split"]}, "s19_nomodel_safety_out.json")
print(json.dumps(res)); print({s: o["false_fire"] for s, o in out.items() if o["false_fire"]}); print({s: o["wrong_kind"] for s, o in out.items() if o["wrong_kind"]})
