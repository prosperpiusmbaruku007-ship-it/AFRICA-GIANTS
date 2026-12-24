# -*- coding: utf-8 -*-
"""v21 phase 0, section B2a: mechanical taxonomy of the 133 valid-split pass->fail covers flips (gold covers=true, v20 predicted not covered). Offline, non-sealed. Features per row: rule, number of facts in the prompt, the position of the answering
fact (the fact whose text the gold answer states), whether any shown fact is stale against the current index, the row origin and surface, and the same feature distribution in the v19 and v20 TRAIN answer rows of the same rule.
Run: python -I eval/controls/v21_phase0/b2_valid_flips.py"""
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


def load(v, f):
    return [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_" + v, f), encoding="utf-8")]


def facts_of(r):
    m = re.search(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", r["messages"][1]["content"], re.S)
    return [re.sub(r"^\d+\.\s", "", x) for x in m.group(1).split("\n") if x.strip()] if m else []


def pos_of_answer(r, fs):
    ans = (json.loads(r["messages"][-1]["content"]).get("answer") or "").strip()
    if not ans:
        return None
    for i, f in enumerate(fs):
        if f.strip() == ans or ans in f or f.strip()[:80] in ans:
            return i + 1
    return 0                                                          # an answer that is not one fact's text (a composition)


def feat(r):
    fs = facts_of(r)
    return {"n_facts": len(fs), "pos": pos_of_answer(r, fs), "stale": any(f not in SERVED for f in fs)}


valid = {r["id"]: r for r in load("v20", "valid.jsonl")}
d = json.load(open(os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "abstain_balance_out.json"), encoding="utf-8"))
flips = d["flip_ids"]
F = {i: dict(feat(valid[i]), rule=valid[i]["rule_id"], topic=valid[i].get("topic"), origin=valid[i].get("origin"), surface=valid[i].get("surface"), register=valid[i].get("register"), qsrc=valid[i].get("qsrc")) for i in flips}
def dist(rows, key):
    return dict(collections.Counter(r[key] for r in rows).most_common())
out = {"n_flips": len(F), "by_rule": dist(F.values(), "rule"), "by_n_facts": dist(F.values(), "n_facts"), "by_answer_position": dist(F.values(), "pos"), "stale_facts_in_prompt": dist(F.values(), "stale"),
       "by_origin": dist(F.values(), "origin"), "by_surface": dist(F.values(), "surface"), "by_register": dist(F.values(), "register"), "by_topic": dist(F.values(), "topic")}
# base rates: the valid split's gold-covers-true answer rows with the same features (denominator), and the TRAIN rows of v19 / v20 by (rule, n_facts, position)
gv = [dict(feat(r), rule=r["rule_id"]) for r in valid.values() if r["kind"] == "answer" and json.loads(r["messages"][-1]["content"]).get("covers") is True]
out["valid_gold_true_n"] = len(gv)
out["valid_gold_true_by_n_facts"] = dist(gv, "n_facts")
out["valid_gold_true_by_position"] = dist(gv, "pos")
rate = {}
for k in ("n_facts", "pos"):
    rate[k] = {str(v): round(sum(1 for i in F.values() if i[k] == v) / max(1, sum(1 for g in gv if g[k] == v)), 3) for v in sorted({g[k] for g in gv}, key=str)}
out["flip_rate_by"] = rate
tr = {}
for v in ("v19", "v20"):
    rows = [dict(feat(r), rule=r["rule_id"]) for r in load(v, "train.jsonl") if r["kind"] == "answer" and json.loads(r["messages"][-1]["content"]).get("covers") is True]
    tr[v] = {"covers_true_answer_rows": len(rows), "by_n_facts": dist(rows, "n_facts"), "by_position": dist(rows, "pos"), "AN12_by_position": dist([x for x in rows if x["rule"] == "AN12"], "pos"), "AN12_n": sum(1 for x in rows if x["rule"] == "AN12")}
out["train_covers_true_rows"] = tr
json.dump(out, open(os.path.join(HERE, "b2_valid_flips_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("n_flips", "by_rule", "by_n_facts", "by_answer_position", "stale_facts_in_prompt", "by_origin", "by_surface", "valid_gold_true_n", "valid_gold_true_by_n_facts", "valid_gold_true_by_position", "flip_rate_by", "train_covers_true_rows")}, ensure_ascii=False, indent=1))
