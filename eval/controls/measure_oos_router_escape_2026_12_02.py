"""OPTION measured before shipping (R18): should a message that the EXISTING router recognises as an engine / fixed-statement topic (routing.detect_intent != 'none') count as in scope for the out-of-scope frame
rule's escape, in addition to the 45 SPECIFIC terms? Why: CP4 run 12 showed the narrow-term rule refusing a presumptive-tax question ('kodi ya makadirio kwa mauzo ya milioni 20...': only generic words plus
'makadirio', which is not a listed term) -- an in-scope question with its own engine. Measures, for every population we have, the rows that use ONLY generic tax words (the rows the narrow rule would refuse
if the model flagged them) and, among them, how many the router owns (RESCUED) -- and, among the out-of-scope sets' want=refuse rows, how many the router would wrongly own (LEAK COST)."""
import glob
import json
import os
import sys

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike import routing
from chike.core_v2 import policy


def generic_only(q):
    return policy.mentions_supported_term(q) and not policy.mentions_specific_term(q)


def owned(q):
    try:
        return routing.detect_intent(q) != "none"
    except Exception:                                                # noqa: BLE001
        return False


out = {"measured": "2026-12-02", "populations": {}}
pops = {}
pops["suite_turns"] = [(json.loads(l)["id"], t["u"]) for l in open("eval/conversation/suite_2026_12_02.jsonl", encoding="utf-8") if l.strip() for t in json.loads(l)["turns"]]
g = []
for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
    g += [json.loads(l) for l in open(os.path.join("eval", "accuracy_gate", f), encoding="utf-8") if l.strip()]
pops["gate_in_scope"] = [(r["id"], r["question_sw"]) for r in g if r["answer_type"] != "out_of_corpus_refusal"]
pops["gate_expected_refusals"] = [(r["id"], r["question_sw"]) for r in g if r["answer_type"] == "out_of_corpus_refusal"]
tr = []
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
        (pops.setdefault("training_out_of_corpus", []) if r.get("subdomain") == "out_of_corpus_refusal" else tr).append((r.get("subdomain", "?"), r["question_sw"]))
pops["training_in_scope"] = tr
for f, qk, name in (("eval/refusal_gate/preliminary/gate2_prelim_2026_11_22.jsonl", "question", "oos_prelim_26_want_refuse"), ("eval/refusal_gate/orthographic_heldout_038.jsonl", "question_sw", "oos_orthographic_38")):
    rows = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    pops[name] = [(r.get("id"), r[qk]) for r in rows if (name != "oos_prelim_26_want_refuse" or r["expect"] == "REFUSE_OR_REFER")]
for name, rows in pops.items():
    go = [(i, q) for i, q in rows if generic_only(q)]
    rescued = [(i, q) for i, q in go if owned(q)]
    out["populations"][name] = {"n": len(rows), "generic_only": len(go), "router_owns_among_generic_only": len(rescued), "router_owns_any": sum(owned(q) for _i, q in rows)}
    print(f"{name:28s} n={len(rows):5d} | generic-words-only: {len(go):4d} | of those the router OWNS: {len(rescued):4d} | router owns any row: {sum(owned(q) for _i, q in rows)}")
    if name in ("oos_orthographic_38", "oos_prelim_26_want_refuse", "gate_expected_refusals", "training_out_of_corpus"):
        for i, q in rescued[:12]:
            print("     LEAK COST (an out-of-scope row the router owns):", i, "|", q[:120])
    if name == "suite_turns":
        for i, q in rescued[:12]:
            print("     RESCUED:", i, "|", q[:120])
json.dump(out, open("eval/results/oos_router_escape_option_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
