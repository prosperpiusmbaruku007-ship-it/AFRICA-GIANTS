"""Measure the new rules in BOTH directions on every corpus we have (no model calls). This is the evidence file for step 1."""
import collections
import glob
import json
import os
import sys

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import policy

out = {"measured": "2026-12-02", "rule": "policy.foreign_jurisdiction + frame OOS conjunction", "corpora": {}}

# 1. authored training questions, split by whether they are in scope BY CONSTRUCTION (subdomain) or an authored out-of-corpus refusal
ins, ooc = [], []
for f in glob.glob("datasets/tier1a/**/*.jsonl", recursive=True):
    p = f.replace(os.sep, "/")
    if any(x in p for x in ("/eval_set/", "/rejected/", "/flagged/", "/adversarial/", "/sft/")):
        continue
    for l in open(f, encoding="utf-8"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get("eval_set") is True or not r.get("question_sw"):
            continue
        (ooc if r.get("subdomain") == "out_of_corpus_refusal" or r.get("pair_type") == "out_of_corpus_refusal" else ins).append((r.get("subdomain", "?"), r["question_sw"]))
blocked_in = [(s, q) for s, q in ins if policy.foreign_jurisdiction(q)]
caught_ooc = [(s, q) for s, q in ooc if policy.foreign_jurisdiction(q)]
out["corpora"]["training_in_scope"] = {"n": len(ins), "wrongly_blocked_by_country_rule": len(blocked_in)}
out["corpora"]["training_out_of_corpus_authored"] = {"n": len(ooc), "caught_by_country_rule": len(caught_ooc)}
print(f"authored in-scope training questions: {len(ins)} | WRONGLY blocked by the country/Zanzibar rule: {len(blocked_in)}")
for s, q in blocked_in[:30]:
    print("   FP", s, "|", q[:150])
print(f"authored out-of-corpus questions: {len(ooc)} | caught by the country/Zanzibar rule: {len(caught_ooc)}")
for s, q in caught_ooc[:30]:
    print("   TP", q[:140])

# 2. the 400 gate
gate = []
for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
    for l in open(os.path.join("eval", "accuracy_gate", f), encoding="utf-8"):
        if l.strip():
            gate.append(json.loads(l))
g_in = [r for r in gate if r["answer_type"] != "out_of_corpus_refusal"]
g_oc = [r for r in gate if r["answer_type"] == "out_of_corpus_refusal"]
g_block_in = [r for r in g_in if policy.foreign_jurisdiction(r["question_sw"])]
g_block_oc = [r for r in g_oc if policy.foreign_jurisdiction(r["question_sw"])]
print(f"\naccuracy gate: {len(g_in)} in-scope rows | wrongly blocked by the country rule: {len(g_block_in)}; {len(g_oc)} expected-refusal rows | caught by it: {len(g_block_oc)}")
for r in g_block_in:
    print("   FP", r["id"], r["question_sw"][:140])
out["corpora"]["gate_400"] = {"in_scope": len(g_in), "wrongly_blocked_by_country_rule": len(g_block_in), "expected_refusals": len(g_oc), "caught_by_country_rule": len(g_block_oc)}

# 3. the frame rule on the recorded gate frames (run 10)
art = json.load(open("eval/results/core_cp4_gate_run10_final.json", encoding="utf-8"))["rows"]
meta = {r["id"]: r for r in gate}
flag_block = []
for a in art:
    fr = a.get("v2_frame") or {}
    if fr.get("is_out_of_scope") and not policy.mentions_supported_term(a["q"]) and fr.get("confidence") == "high":
        flag_block.append(a["id"])
wrong = [i for i in flag_block if meta[i]["answer_type"] != "out_of_corpus_refusal"]
print(f"\nframe rule on the recorded gate frames: would refuse {len(flag_block)} | in-scope rows among them: {len(wrong)} {wrong}")
out["corpora"]["gate_frame_rule"] = {"would_refuse": len(flag_block), "in_scope_among_them": wrong}

# 4. the conversation suite and the in-scope probe set
suite = [(json.loads(l)["id"], t["u"]) for l in open("eval/conversation/suite_2026_12_02.jsonl", encoding="utf-8") if l.strip() for t in json.loads(l)["turns"]]
sb = [(i, q) for i, q in suite if policy.foreign_jurisdiction(q)]
print(f"\nconversation suite turns: {len(suite)} | blocked by the country rule: {len(sb)}", sb[:5])
out["corpora"]["suite_turns"] = {"n": len(suite), "blocked_by_country_rule": len(sb)}
probe = [json.loads(l) for l in open("eval/refusal_gate/ooc_adversarial_in_scope_015.jsonl", encoding="utf-8") if l.strip()]
pb = [r for r in probe if policy.foreign_jurisdiction(r.get("question") or r.get("question_sw") or "")]
print(f"in-scope adversarial probes: {len(probe)} | blocked: {len(pb)}")
out["corpora"]["in_scope_adversarial_15"] = {"n": len(probe), "blocked_by_country_rule": len(pb)}

json.dump(out, open("eval/results/oos_gate_measure_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
