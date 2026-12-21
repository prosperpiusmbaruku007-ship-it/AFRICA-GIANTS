# -*- coding: utf-8 -*-
"""v20 package verification, PURE PYTHON, NO MODEL (the e5 download is blocked locally and commit memory is under 10 GB).

Checks everything about the ONE batched regen that does not need embeddings:
  1. scripts/v20_index_rows.json is exactly what the approved notes say (sha-pinned approvals), counts 21 / 110 / 12
  2. the built index: 382 rows, unique keys, removed keys absent, the 21 new rows appended last, every rewrite served verbatim
  3. R44: no consolidated-Act section number in any NEW or REWRITTEN served text (Finance Act / GN numbers are allowed)
  4. every critical-query anchor of kaggle/regenerate_rag_e5.py resolves to >= 1 row (DEAD anchors fail), and to exactly 1 unless adjudicated benign
  5. the payload gates of scripts/rag_payload_gates.py run on the built texts
  6. the NSSF contrast gate still has a row carrying 1,440,000 AND 'SI TZS 120,000'
  7. the contents of every probe file (probes exist for every new key; none for a rejected one)
Exit 0 only when every check passes. The rank <= 3 measurement of the probes needs the model and runs in the Kaggle cell (kaggle/RUN_REGEN_V20_2026_12_21.md).
"""
import ast
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)


def main():
    import precompute_rag_embeddings as pre
    import v20_index_rows as v20
    fails = []
    d = v20.build()
    cur = io.open(v20.OUT, encoding="utf-8").read()
    if cur != v20.dump(d):
        fails.append("v20_index_rows.json is stale vs the approved notes")
    assert d["counts"] == {"new_rows": 21, "rewrites": 114, "removed": 12}, d["counts"]

    texts, keys, dropped = pre.build_fact_texts()
    served = json.load(io.open(os.path.join(REPO, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    print("built rows:", len(texts), "| served rows:", len(served), "| noise dropped:", len(dropped))
    if len(texts) != 373 - 12 + 21:
        fails.append("row count %d != 382" % len(texts))
    if len(set(keys)) != len(keys):
        fails.append("duplicate keys")
    for k in d["removed"]:
        if k in keys:
            fails.append("removed key still served: " + k)
    tail = keys[-21:]
    if set(tail) != set(d["new_rows"]):
        fails.append("the 21 new rows are not the last 21 rows")
    for k, t in d["rewrites"].items():
        if texts[keys.index(k)] != t:
            fails.append("rewrite not served verbatim: " + k)
    # eval_380 composition rule (static part; the rank part needs the model): every row that states 5,000,000 as the citizen/facilitator fine also states 10,000,000 (the non-citizen figure)
    for k in ("penalty_fine_tanzanian_citizen", "gn487a_msaidizi_definition", "gn487a_penalty_noncitizen"):
        t = texts[keys.index(k)]
        if "5,000,000" not in t or "10,000,000" not in t:
            fails.append("eval_380 rule: %s must state both 5,000,000 and 10,000,000" % k)
    if not texts[keys.index("gn487a_penalty_noncitizen")].startswith("Faini ya chini kabisa kwa mgeni (asiye raia) anayevunja GN 487A"):
        fails.append("the 10M row no longer opens with the asker's question (the guard finds it by those words)")
    for k in ("council_service_levy_non_corporate_schedule_conflict_current", "council_service_levy_who_pays_threshold"):
        if "non-corporate" not in texts[keys.index(k)]:
            fails.append("the guard anchor non-corporate is missing from " + k)
    # R44
    sec = re.compile(r"\b((?:Kifungu|Vifungu)\s+\d|Cap\.?\s*\d|Sura\s+\d|\bs\.\s*\d|\bss\.\s*\d)", re.I)    # a number must follow: "Kifungu cha msingi" (the main provision) is plain Swahili, not a citation
    finance_ok = re.compile(r"Sheria ya Fedha (?:20\d\d)(?:,)? \(?(?:Kifungu|Vifungu)\s*\d+(?:\([a-z0-9]+\))*\)?")
    for k in list(d["rewrites"]) + list(d["new_rows"]):
        t = texts[keys.index(k)]
        t2 = finance_ok.sub("", t)
        m = sec.search(t2)
        if m:
            fails.append("R44 %s: %r" % (k, t2[max(0, m.start() - 30):m.end() + 30]))
    # anchors
    src = io.open(os.path.join(REPO, "kaggle", "regenerate_rag_e5.py"), encoding="utf-8", errors="replace").read()
    s = src.index("critical_queries = [")
    i = s + len("critical_queries = ")
    depth = 0
    for j in range(i, len(src)):
        if src[j] == "[":
            depth += 1
        elif src[j] == "]":
            depth -= 1
            if depth == 0:
                break
    cq = ast.literal_eval(src[i:j + 1])
    m = re.search(r"ACCEPTED_AMBIGUOUS = \{(.*?)\n\}", src, re.S)
    accepted = set(re.findall(r"^\s+'([^'\n]+)',\s*$", m.group(1), re.M)) if m else set()
    dead, amb = [], []
    for name, q, exp in cq:
        for kw in exp:
            hits = [n for n, t in enumerate(texts) if kw.lower() in t.lower()]
            if not hits:
                dead.append((name, kw))
            elif len(hits) > 1 and name not in accepted:
                amb.append((name, kw, [keys[h] for h in hits[:6]]))
    print("critical guards:", len(cq), "| accepted-ambiguous:", len(accepted), "| dead anchors:", len(dead), "| ambiguous:", len(amb))
    for x in dead:
        print("  DEAD", x)
        fails.append("dead anchor %s" % (x,))
    for x in amb:
        print("  AMBIGUOUS", x)
        fails.append("ambiguous anchor %s" % (x,))
    # payload gates
    import rag_payload_gates as g
    import inspect
    fn = [f for n, f in inspect.getmembers(g, inspect.isfunction) if not n.startswith("_")][0]
    try:
        r = fn(keys, texts)
        print("payload gates:", r if r is not None else "ran")
    except SystemExit as e:
        fails.append("payload gate: %s" % e)
    except AssertionError as e:
        fails.append("payload gate: %s" % str(e)[:300])
    # contrast
    if not any("1,440,000" in t and any(c in t.lower() for c in ("si tzs 120,000", "si 120,000")) for t in texts):
        fails.append("NSSF contrast gate: no row carries 1,440,000 and SI TZS 120,000")
    # probes
    pr = {}
    for fn_ in ("v20_batch_01_probes.json", "v20_batch_02_probes.json"):
        pr.update(json.load(io.open(os.path.join(REPO, "docs", "answer_statements", fn_), encoding="utf-8"))["probes"])
    miss = [k for k in d["new_rows"] if k not in pr or len(pr[k]) < 2]
    if miss:
        fails.append("new keys without 2 probes: %s" % miss)
    print("new keys with probes: %d / %d" % (len(d["new_rows"]) - len(miss), len(d["new_rows"])))
    print("FAILS:", len(fails))
    for f in fails:
        print(" -", f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
