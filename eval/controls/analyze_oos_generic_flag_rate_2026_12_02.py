"""Re-derive the 'in scope' label for the live flag-rate measurement (R34/R37: the first selection used the SUBDOMAIN only; a refusal pair can sit under another subdomain). Each flagged training row is joined to
its corpus record(s) by question text: pair_type, subdomain and whether its ANSWER is itself a refusal ('nje ya mada' / 'nje ya maarifa' / 'siwezi' / 'wasiliana na mshauri'). A flagged row whose authored answer
is a refusal was OUT of scope by the corpus's own account, so refusing it is the rule working. Only rows the corpus answers as in-scope content are a real cost."""
import glob
import json
import os
import re
import sys

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REFUSAL_ANS = re.compile(r"nje ya (?:mada|maarifa|wigo)|siwezi kujibu|sina taarifa|wasiliana na mshauri|ni nje ya|haiko kwenye maarifa|sina uhakika", re.I)
corpus = {}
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
        corpus.setdefault(r["question_sw"], []).append({"pair_type": r.get("pair_type"), "subdomain": r.get("subdomain"), "answer": r.get("answer_sw") or "", "file": os.path.basename(f)})

art = json.load(open("eval/results/oos_generic_flag_rate_2026_12_02.json", encoding="utf-8"))["rows"]
rows = [r for r in art.values() if r["pop"] == "training_in_scope"]
flagged = [r for r in rows if r.get("oos") and r.get("conf") == "high"]
cls = {"refusal_pair_or_answer": [], "in_scope_content": []}
for r in rows:
    recs = corpus.get(r["q"], [])
    is_ref = any(c["pair_type"] == "out_of_corpus_refusal" or c["subdomain"] == "out_of_corpus_refusal" or REFUSAL_ANS.search(c["answer"]) for c in recs)
    r["_ref"] = is_ref
    r["_recs"] = recs
    if r.get("oos") and r.get("conf") == "high":
        cls["refusal_pair_or_answer" if is_ref else "in_scope_content"].append(r)
print(f"training questions framed (unique): {len(rows)} | flagged high: {len(flagged)}")
print(f"  of the flagged: the corpus ITSELF treats them as refusals: {len(cls['refusal_pair_or_answer'])} (the rule is RIGHT to refuse)")
print(f"                  answered as in-scope content: {len(cls['in_scope_content'])}  <- the REAL cost")
by = {}
for r in cls["in_scope_content"]:
    by.setdefault(r["_recs"][0]["subdomain"] if r["_recs"] else "?", []).append(r)
for k, v in sorted(by.items(), key=lambda x: -len(x[1])):
    print(f"   {k}: {len(v)}")
    for r in v[:6]:
        print("       ", r["q"][:115], "| pair_type:", r["_recs"][0]["pair_type"] if r["_recs"] else None)
print("\nrefusal-pair rows (correctly refused):")
for r in cls["refusal_pair_or_answer"][:10]:
    print("   ", r["_recs"][0]["subdomain"] if r["_recs"] else "?", "|", r["q"][:100])
out = {"framed": len(rows), "flagged_high": len(flagged), "correctly_refused_refusal_pairs": len(cls["refusal_pair_or_answer"]), "in_scope_content_wrongly_refused": len(cls["in_scope_content"]),
       "in_scope_wrong_by_subdomain": {k: len(v) for k, v in by.items()}, "in_scope_wrong_questions": [r["q"] for r in cls["in_scope_content"]]}
json.dump(out, open("eval/results/oos_generic_flag_rate_analysis_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
