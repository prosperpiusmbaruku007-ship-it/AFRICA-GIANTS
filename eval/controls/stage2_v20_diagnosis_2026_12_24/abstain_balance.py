# -*- coding: utf-8 -*-
"""Abstain balance v19 vs v20 TRAIN data, cross-checked with the 133 valid-split covers flips (gold covers=true, v20 not covered). Counts and ids only. Offline.
Run: python -I eval/controls/stage2_v20_diagnosis_2026_12_24/abstain_balance.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))


def load(v, f):
    out = []
    for l in open(os.path.join(REPO, "datasets", "qwen17_" + v, f), encoding="utf-8"):
        r = json.loads(l)
        try:
            r["_cov"] = json.loads(r["messages"][-1]["content"]).get("covers") if r["kind"] == "answer" else None
        except Exception:
            r["_cov"] = None
        out.append(r)
    return out


tr = {v: [r for r in load(v, "train.jsonl") if r["kind"] == "answer"] for v in ("v19", "v20")}


def share(rows, key):
    c = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        k = key(r)
        c[k][0] += 1
        c[k][1] += 1 if r["_cov"] is False else 0
    return {k: {"answer_rows": n, "abstain_rows": a, "abstain_share": round(a / n, 3)} for k, (n, a) in sorted(c.items(), key=lambda x: -x[1][0])}


out = {"overall": {v: share(rows, lambda r: "all")["all"] for v, rows in tr.items()}}
for name, key in (("by_topic", lambda r: r.get("topic")), ("by_rule", lambda r: r["rule_id"]), ("by_sub_pattern", lambda r: r.get("sub_pattern") or "-"), ("by_origin", lambda r: r.get("origin")),
                  ("by_w6_rule", lambda r: r.get("w6_rule") or "-"), ("by_qsrc", lambda r: r.get("qsrc") or "-")):
    out[name] = {v: share(rows, key) for v, rows in tr.items()}
# the flips
d = json.load(open(os.path.join(HERE, "diagnosis_out.json"), encoding="utf-8"))
ids = set(d["b_valid_flips"]["pass_to_fail_ids"])
valid = {r["id"]: r for r in load("v20", "valid.jsonl")}
fl = [valid[i] for i in ids if valid[i]["_cov"] is True]
out["flips_gold_true_n"] = len(fl)
out["flips_by_topic"] = dict(collections.Counter(r.get("topic") for r in fl).most_common())
out["flips_by_rule"] = dict(collections.Counter(r["rule_id"] for r in fl).most_common())
out["flips_by_origin"] = dict(collections.Counter(r.get("origin") for r in fl).most_common())
out["flips_by_qsrc"] = dict(collections.Counter(r.get("qsrc") or "-" for r in fl).most_common())
out["valid_gold_true_by_topic_denominator"] = dict(collections.Counter(r.get("topic") for r in valid.values() if r["_cov"] is True).most_common())
# v20 abstain rows added per topic vs v19
a19 = collections.Counter(r.get("topic") for r in tr["v19"] if r["_cov"] is False)
a20 = collections.Counter(r.get("topic") for r in tr["v20"] if r["_cov"] is False)
t19 = collections.Counter(r.get("topic") for r in tr["v19"])
t20 = collections.Counter(r.get("topic") for r in tr["v20"])
out["topic_delta"] = {t: {"abstain_v19": a19[t], "abstain_v20": a20[t], "answered_v19": t19[t] - a19[t], "answered_v20": t20[t] - a20[t], "flips": sum(1 for r in fl if r.get("topic") == t)} for t in sorted(set(t19) | set(t20), key=lambda x: str(x))}
out["flip_ids"] = sorted(r["id"] for r in fl)
json.dump(out, open(os.path.join(HERE, "abstain_balance_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k in ("overall", "by_rule", "by_sub_pattern", "by_origin", "by_w6_rule", "by_qsrc"):
    print(k, json.dumps(out[k], ensure_ascii=False)[:1800])
print("flips", out["flips_gold_true_n"], out["flips_by_topic"], out["flips_by_rule"], out["flips_by_origin"], out["flips_by_qsrc"])
print(json.dumps(out["topic_delta"], ensure_ascii=False))
