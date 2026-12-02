"""RESIDUAL COST of the narrow-term rule, measured on LIVE frames (R18, committed before the result). The rule refuses a high-confidence out_of_scope frame unless the message has a SPECIFIC supported term or
the router owns it. In-scope questions that use ONLY generic tax words (kodi, ushuru, faini...) and are not router-owned are therefore refused whenever the model flags them. How often does it? This asks the
deployed chike-core for the real frame of every such in-scope question we have (authored training questions, in-scope gate rows, suite turns) and counts the high-confidence flags = the in-scope questions
the rule would WRONGLY refuse today. Also the GAIN: the same count over the out-of-scope rows that use only generic words (flagged = refused correctly).
Artifact after every batch; per-batch errors captured. R22: these populations were seen while designing; the independent test is the founder's new hold-out."""
import glob
import json
import os
import sys
import time

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from chike.core_v2 import frame as F, policy

OUT = "eval/results/oos_generic_flag_rate_2026_12_02.json"


def populations():
    pops = {}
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
            (ooc if r.get("subdomain") == "out_of_corpus_refusal" else ins).append(("train:" + str(r.get("subdomain", "?")), r["question_sw"]))
    pops["training_in_scope"] = ins
    pops["training_out_of_corpus"] = ooc
    g = []
    for f in ("eval_questions_001.jsonl", "eval_questions_002_additions.jsonl", "eval_questions_003.jsonl"):
        g += [json.loads(l) for l in open(os.path.join("eval", "accuracy_gate", f), encoding="utf-8") if l.strip()]
    pops["gate_in_scope"] = [(r["id"], r["question_sw"]) for r in g if r["answer_type"] != "out_of_corpus_refusal"]
    pops["gate_expected_refusals"] = [(r["id"], r["question_sw"]) for r in g if r["answer_type"] == "out_of_corpus_refusal"]
    pops["suite_turns"] = [(json.loads(l)["id"], t["u"]) for l in open("eval/conversation/suite_2026_12_02.jsonl", encoding="utf-8") if l.strip() for t in json.loads(l)["turns"] if len(json.loads(l)["turns"]) == 1]
    pops["oos_orthographic_38"] = [(r["id"], r["question_sw"]) for r in (json.loads(l) for l in open("eval/refusal_gate/orthographic_heldout_038.jsonl", encoding="utf-8") if l.strip())]
    return pops


def select(rows):
    """generic words only, not router-owned, not a foreign-jurisdiction message (that rule is separate)"""
    return [(i, q) for i, q in rows if policy.mentions_supported_term(q) and not policy.mentions_specific_term(q) and not policy.router_owns(q) and not policy.foreign_jurisdiction(q)]


def main():
    import modal
    inst = modal.Cls.from_name("chike-core", "CoreQwen")()
    pops = populations()
    todo = [(name, i, q) for name, rows in pops.items() for i, q in select(rows)]
    print("questions to frame:", len(todo), {n: len(select(r)) for n, r in pops.items()})
    art = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"rows": {}}
    done = art["rows"]
    todo = [t for t in todo if f"{t[0]}|{t[1]}|{t[2]}" not in done]
    B = 24
    for k in range(0, len(todo), B):
        batch = todo[k:k + B]
        reqs = [{"messages": F.build_messages([], q), "json_schema": F.SCHEMA, "max_tokens": 400} for _n, _i, q in batch]
        try:
            outs = inst.generate_batch.remote(reqs)
        except Exception as e:                                       # noqa: BLE001
            print("batch failed:", type(e).__name__, str(e)[:100])
            continue
        for (n, i, q), o in zip(batch, outs):
            try:
                fr = json.loads(o["text"])
                done[f"{n}|{i}|{q}"] = {"pop": n, "id": i, "q": q, "oos": bool(fr.get("is_out_of_scope")), "conf": fr.get("confidence"), "topic": fr.get("topic")}
            except Exception as e:                                   # noqa: BLE001
                done[f"{n}|{i}|{q}"] = {"pop": n, "id": i, "q": q, "error": type(e).__name__}
        json.dump({"harness": "measure_oos_generic_flag_rate_2026_12_02.py", "measured": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": done}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  {min(k + B, len(todo))}/{len(todo)}", flush=True)
    summ = {}
    for r in done.values():
        s = summ.setdefault(r["pop"], {"n": 0, "flagged_high": 0, "flagged_other": 0, "errors": 0})
        s["n"] += 1
        if "error" in r:
            s["errors"] += 1
        elif r["oos"] and r["conf"] == "high":
            s["flagged_high"] += 1
        elif r["oos"]:
            s["flagged_other"] += 1
    art = {"harness": "measure_oos_generic_flag_rate_2026_12_02.py", "rows": done, "summary": summ}
    json.dump(art, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for n, s in summ.items():
        print(f"{n:26s} {s}")
    print("\nIN-SCOPE questions the rule would WRONGLY refuse today (high-confidence flag, generic words only, router does not own):")
    for r in done.values():
        if r["pop"] in ("training_in_scope", "gate_in_scope", "suite_turns") and r.get("oos") and r.get("conf") == "high":
            print("   ", r["pop"], r["id"], "|", r["q"][:130])


if __name__ == "__main__":
    main()
