# SETUP (once): git show c7c0b36~1:chike/core_v2/policy.py > scratch/policy_old.py   (the term list BEFORE the nine owned terms)
# Measures the 9 confirmed-fact terms in BOTH directions: old (HEAD) vs new term list. Offline, deterministic.
import json, sys, importlib.util, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, ".")
from chike.core_v2 import policy as new
sp = importlib.util.spec_from_file_location("old", "scratch/policy_old.py"); old = importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
art = json.load(open("eval/results/core_cp4_oos_run11_oos_gate.json", encoding="utf-8"))
an = json.load(open("eval/results/oos_generic_flag_rate_analysis_2026_12_02.json", encoding="utf-8"))
res = {"wrongly_refused_now_proceeding": [], "wrongly_refused_still_refused": [], "oos_rows_newly_excused": []}
for q in an["in_scope_wrong_questions"]:
    (res["wrongly_refused_now_proceeding"] if new.mentions_specific_term(q) else res["wrongly_refused_still_refused"]).append(q)
by = collections.Counter(); seen = set()
for r in art["rows"]:
    q = r["q"]
    by[r["set"]] += 1
    if new.mentions_specific_term(q) and not old.mentions_specific_term(q):
        res["oos_rows_newly_excused"].append({"set": r["set"], "id": r["id"], "want": r["want"], "q": q})
res["rows_by_set"] = dict(by)
json.dump(res, open("eval/results/oos_owned_terms_measure_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k in ("wrongly_refused_now_proceeding", "wrongly_refused_still_refused"):
    print(k, len(res[k]))
    for q in res[k]: print("   ", q)
print("sets", res["rows_by_set"])
print("OOS rows newly excused (leaks):", len(res["oos_rows_newly_excused"]))
for x in res["oos_rows_newly_excused"]: print("   ", x)

# ---- gate rows: expected-refusal rows must not become newly excused; the authored out-of-corpus set likewise ----
import os, glob
gate = []
for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
    gate += [json.loads(l) for l in open(os.path.join("eval", "accuracy_gate", f), encoding="utf-8") if l.strip()]
ref = [r for r in gate if r["answer_type"] == "out_of_corpus_refusal"]
ex = [r["id"] for r in ref if new.mentions_specific_term(r["question_sw"]) and not old.mentions_specific_term(r["question_sw"])]
print("gate expected-refusal rows:", len(ref), "newly excused:", ex)
tot = 0; newly = []
for f in glob.glob("eval/refusal_gate/*.jsonl") + glob.glob("eval/refusal_gate/preliminary/*.jsonl"):
    for l in open(f, encoding="utf-8"):
        if not l.strip(): continue
        try: q = json.loads(l).get("question_sw") or json.loads(l).get("question")
        except Exception: continue
        if not q: continue
        tot += 1
        if new.mentions_specific_term(q) and not old.mentions_specific_term(q): newly.append((os.path.basename(f), q))
print("all refusal_gate jsonl questions:", tot, "newly excused:", len(newly))
for x in newly: print("   ", x)
