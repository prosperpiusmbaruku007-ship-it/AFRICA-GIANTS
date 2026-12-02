"""Founder decision 2026-12-02: withholding terms (zuio, withholding, wht + variants) are SPECIFIC supported terms. Measures (R18, committed with its result): (a) the in-scope questions the narrow rule wrongly refused that now proceed; (b) NEW LEAKS: out-of-scope rows (every OOS set + authored out-of-corpus training questions + expected gate refusals) that mention a withholding term, i.e. rows the change could newly let through; (c) the REMAINING wrongly-refused list with topics, for the founder to check none is a supported topic."""
import glob, json, os, re, sys
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import policy
WHT = re.compile(r"\b(?:zuio|with\s?-?holding|with?hold(?:ing)?|wht)\b", re.I)
ana = json.load(open("eval/results/oos_generic_flag_rate_analysis_2026_12_02.json", encoding="utf-8"))
wrong = ana["in_scope_wrong_questions"]
now_ok = [q for q in wrong if policy.mentions_specific_term(q)]
remaining = [q for q in wrong if not policy.mentions_specific_term(q) and not policy.router_owns(q)]
oos = []
for f, k, filt in (("eval/refusal_gate/orthographic_heldout_038.jsonl", "question_sw", None), ("eval/refusal_gate/preliminary/gate2_prelim_2026_11_22.jsonl", "question", "REFUSE_OR_REFER")):
    for l in open(f, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            if filt is None or r["expect"] == filt:
                oos.append((os.path.basename(f), r[k]))
for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
    for l in open(os.path.join("eval", "accuracy_gate", f), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            if r["answer_type"] == "out_of_corpus_refusal":
                oos.append(("gate_expected_refusal", r["question_sw"]))
for f in glob.glob("datasets/tier1a/**/*.jsonl", recursive=True):
    p = f.replace(os.sep, "/")
    if any(x in p for x in ("/eval_set/", "/rejected/", "/flagged/", "/adversarial/", "/sft/")):
        continue
    for l in open(f, encoding="utf-8"):
        try: r = json.loads(l)
        except Exception: continue
        if r.get("subdomain") == "out_of_corpus_refusal" and r.get("question_sw") and r.get("eval_set") is not True:
            oos.append(("training_out_of_corpus", r["question_sw"]))
leaks = [(s, q) for s, q in oos if WHT.search(q)]
topic = lambda q: "stamp duty" if re.search(r"stempu|stamp", q, re.I) else "digital services" if re.search(r"kidijitali|wingu|cloud|streaming|gaming|software", q, re.I) else "depreciation" if "uchakavu" in q else "other"
out = {"measured": "2026-12-02", "wrong_before": len(wrong), "now_proceed": len(now_ok), "now_proceed_questions": now_ok, "oos_rows_checked": len(oos), "new_leak_candidates": leaks,
       "remaining_wrongly_refused": [{"topic": topic(q), "q": q} for q in remaining]}
json.dump(out, open("eval/results/oos_wht_terms_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"wrongly refused before: {len(wrong)} | now proceed: {len(now_ok)}")
for q in now_ok: print("   +", q[:110])
print(f"OOS rows checked: {len(oos)} | rows mentioning a withholding term (NEW LEAK candidates): {len(leaks)}")
for s, q in leaks: print("   !", s, "|", q[:120])
print(f"remaining wrongly refused: {len(remaining)}")
for q in remaining: print("   ", topic(q), "|", q[:110])
