# -*- coding: utf-8 -*-
"""v21 phase 0: abstain share of the TRAIN answer rows by the number of facts in the prompt, v19 vs v20, and the valid-split over-abstention rate by the same feature. Tests the H12 one-fact hypothesis for the V2 flips. Offline.
Run: python -I eval/controls/v21_phase0/b2c_nfacts_abstain.py"""
import collections
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
def load(v, f):
    return [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_" + v, f), encoding="utf-8")]
def nf(r):
    m = re.search(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", r["messages"][1]["content"], re.S)
    return len([x for x in m.group(1).split("\n") if x.strip()]) if m else 0
out = {}
for v in ("v19", "v20"):
    c = collections.defaultdict(lambda: [0, 0])
    for r in load(v, "train.jsonl"):
        if r["kind"] != "answer":
            continue
        cov = json.loads(r["messages"][-1]["content"]).get("covers")
        c[nf(r)][0] += 1
        c[nf(r)][1] += 0 if cov else 1
    out[v] = {str(k): {"answer_rows": a, "abstain_rows": b, "abstain_share": round(b / a, 3)} for k, (a, b) in sorted(c.items())}
# v20 one-fact rows by rule / w6_rule
c = collections.Counter()
for r in load("v20", "train.jsonl"):
    if r["kind"] == "answer" and nf(r) == 1:
        cov = json.loads(r["messages"][-1]["content"]).get("covers")
        c[(r.get("w6_rule") or r["rule_id"], "abstain" if not cov else "answer")] += 1
out["v20_one_fact_rows_by_rule"] = {"%s/%s" % k: v for k, v in sorted(c.items(), key=lambda x: -x[1])}
json.dump(out, open(os.path.join(HERE, "b2c_nfacts_abstain_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1)[:2600])
