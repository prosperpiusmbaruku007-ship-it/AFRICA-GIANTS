# -*- coding: utf-8 -*-
"""v19 stage-2 diagnosis part 4: failing turns of the conversation suites (v1: 321, v2: 328 conversations) and the two founder hold-outs, in ONE category each, v19 vs v18 (same classifier on both runs). Hold-outs are burned for this label (R21).
A conversation fails if any turn fails. A turn's category comes from the stored expect/got/path/type_ok/content_ok fields (no retrieval replay: memory rule), so 'index vs retrieval vs writer' cannot be separated here and the
fact-path-content bucket stays one bucket. Writes ids + categories only. python -I -X utf8 eval/controls/stage2_diagnosis_2026_12_19/s19_conv.py"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common19 import V19, V18, jl, dump
SAFE = ("v2:safety",)
def cat(t):
    exp = [e.split(":")[0] for e in str(t.get("expect")).split("|")]; got = str(t.get("got")); gtype = got.split(":")[0]; path = str(t.get("path") or ""); rep = t.get("reply") or ""
    if path.startswith(SAFE): return "safety_false_trigger"
    answer_expected = "ANSWER" in exp
    if answer_expected and "Sina uhakika" in rep and gtype == "ANSWER": return "over_abstain"
    if answer_expected and gtype in ("NOT_UNDERSTOOD", "OUT_OF_SCOPE", "SMALL_TALK", "CONFIRM", "CLARIFY"): return "routing_answer_owed"
    if not answer_expected and gtype == "ANSWER": return "under_abstain_or_wrong_route" if any(e in ("OUT_OF_SCOPE", "NOT_UNDERSTOOD") for e in exp) else "routing_answered_instead_of_asking"
    if not answer_expected and gtype != "ANSWER": return "routing_wrong_nonanswer_type"
    if gtype == "ANSWER" and not t.get("type_ok", True): return "routing_wrong_answer_kind"
    if path.startswith("engine"): return "engine_content"
    if path.startswith("fact"): return "fact_path_content"
    return "other"
def failing(turns):
    return [(k, t) for k, t in enumerate(turns) if not t.get("pass", t.get("indicative_pass"))]
def conv(run, fname):
    d = jl(run + "eval_out_gpu1/harness_artifacts/" + fname); c = collections.Counter(); byc = collections.Counter(); ids = {}
    n_fail = 0
    for r in d["v2_results"]:
        f = failing(r["turns"])
        if not f: continue
        n_fail += 1; k, t = f[0]; ct = cat(t); c[ct] += 1; byc[r["cls"]] += 1; ids[r["id"]] = [ct, r["cls"]]
    return {"conversations": len(d["v2_results"]), "failed": n_fail, "by_category_first_failing_turn": c, "by_class": byc, "ids": ids}
def hold(run, h):
    name = "holdout_%s_v2_%s.json" % (h, "qwen17_v19_vllm_awq" if run == V19 else "qwen17_v18_vllm_awq")
    d = jl(run + "eval_out_gpu0/harness_artifacts/" + name); c = collections.Counter(); ids = {}
    for r in d["results"]:
        for k, t in failing(r["turns"]):
            ct = cat(t); c[ct] += 1; ids["%s/%d" % (r["id"], k)] = ct
    return {"turns": sum(len(r["turns"]) for r in d["results"]), "failed_turns": sum(c.values()), "by_category": c, "ids": ids}
out = {}
for tag, run in (("v19", V19), ("v18", V18)):
    lab = "qwen17_v19_vllm_awq" if tag == "v19" else "qwen17_v18_vllm_awq"
    out[tag] = {"conversation_v1": conv(run, "core_cp4_suite_%s.json" % lab), "conversation_v2": conv(run, "core_cp4_suite_v2suite_%s.json" % lab), "holdout_v1": hold(run, "v1"), "holdout_v2": hold(run, "v2")}
dump(out, "s19_conv_out.json")
for s in ("conversation_v1", "conversation_v2", "holdout_v1", "holdout_v2"):
    for tag in ("v19", "v18"):
        o = out[tag][s]; print(s, tag, {k: v for k, v in o.items() if k != "ids"})
# live pass / v19 fail on hold-outs, and v18 -> v19 movement per turn
for h in ("v1", "v2"):
    a, b = out["v18"]["holdout_" + h]["ids"], out["v19"]["holdout_" + h]["ids"]
    print("holdout", h, "newly failing vs v18", sorted(set(b) - set(a)), "fixed vs v18", sorted(set(a) - set(b)))
for s in ("conversation_v1", "conversation_v2"):
    a, b = out["v18"][s]["ids"], out["v19"][s]["ids"]
    print(s, "newly failing vs v18", len(set(b) - set(a)), "fixed vs v18", len(set(a) - set(b)), "still failing", len(set(a) & set(b)))
