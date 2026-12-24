# -*- coding: utf-8 -*-
"""v21 phase 0, section C: were the v19 ANSWER rows that v20 did not carry healthy? Offline, repo data only. For each v19 train answer row the facts in its prompt are compared with the current served index text (v20.1, 381 served rows):
a row whose facts are all still in the index verbatim is HEALTHY for the fact content; a row with a fact no longer in the index is STALE (the index moved after it was written). Also: how the v20 train came to hold the v19 rows it holds.
Run: python -I eval/controls/v21_phase0/c_removed_rows.py"""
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


def load(v, f="train.jsonl"):
    return [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_" + v, f), encoding="utf-8")]


def facts_of(r):
    u = r["messages"][1]["content"]
    m = re.search(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", u, re.S)
    if not m:
        return None
    return [re.sub(r"^\d+\.\s", "", x) for x in m.group(1).split("\n") if x.strip()]


v19, v20 = load("v19"), load("v20")
ids20 = {r["id"] for r in v20}
out = {"v19_answer_rows": 0, "by_rule": {}}
for r in v19:
    if r["kind"] != "answer":
        continue
    fs = facts_of(r)
    st = "no_facts" if fs is None else ("healthy" if all(f in SERVED for f in fs) else "stale_fact")
    d = out["by_rule"].setdefault(r["rule_id"], {"v19_rows": 0, "healthy": 0, "stale_fact": 0, "no_facts": 0, "carried_to_v20": 0})
    d["v19_rows"] += 1
    d[st] += 1
    d["carried_to_v20"] += r["id"] in ids20
    out["v19_answer_rows"] += 1
tot = collections.Counter()
for k, d in out["by_rule"].items():
    for x in ("v19_rows", "healthy", "stale_fact", "no_facts", "carried_to_v20"):
        tot[x] += d[x]
out["totals"] = dict(tot)
v19ids = {r["id"] for r in v19}
out["v20_train_answer_rows_from_v19"] = sum(1 for r in v20 if r["kind"] == "answer" and r["id"] in v19ids)
out["v20_train_answer_rows_total"] = sum(1 for r in v20 if r["kind"] == "answer")
out["rules_of_interest"] = {k: out["by_rule"][k] for k in ("AN12", "AN13", "AN01", "H08", "H09") if k in out["by_rule"]}
out["largest_drops_by_rule"] = sorted(((k, d["v19_rows"], d["carried_to_v20"]) for k, d in out["by_rule"].items()), key=lambda x: -(x[1] - x[2]))[:12]
json.dump(out, open(os.path.join(HERE, "c_removed_rows_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("v19_answer_rows", "totals", "v20_train_answer_rows_from_v19", "v20_train_answer_rows_total", "rules_of_interest", "largest_drops_by_rule")}, ensure_ascii=False, indent=1))
