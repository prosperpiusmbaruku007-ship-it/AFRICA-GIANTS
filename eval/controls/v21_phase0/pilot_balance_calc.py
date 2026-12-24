# -*- coding: utf-8 -*-
"""v21 phase 0b task 3b: the arithmetic behind the PILOT's data design (nothing is built or trained here). Counts, from the committed datasets, the abstain share of the v20 train answer rows by prompt shape, the healthy v19 one-fact answer rows that v20 did not carry,
and the rows the pilot would ADD (never cut: P2) to bring every shape's abstain share to the same level. Run: python -I eval/controls/v21_phase0/pilot_balance_calc.py"""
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
load = lambda v, f="train.jsonl": [json.loads(l) for l in open(os.path.join(REPO, "datasets", "qwen17_" + v, f), encoding="utf-8")]  # noqa: E731


def facts(r):
    m = re.search(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", r["messages"][1]["content"], re.S)
    return [re.sub(r"^\d+\.\s", "", x) for x in m.group(1).split("\n") if x.strip()] if m else []
cov = lambda r: json.loads(r["messages"][-1]["content"]).get("covers")  # noqa: E731
v19, v20 = load("v19"), load("v20")
ids20 = {r["id"] for r in v20}
shape = collections.defaultdict(lambda: [0, 0])
for r in v20:
    if r["kind"] == "answer":
        n = len(facts(r))
        shape[n][0] += 1
        shape[n][1] += 0 if cov(r) else 1
avail = [r for r in v19 if r["kind"] == "answer" and r["id"] not in ids20 and cov(r) and len(facts(r)) == 1 and all(f in SERVED for f in facts(r))]
avail_by_rule = collections.Counter(r["rule_id"] for r in avail)
v20_ab1 = [r for r in v20 if r["kind"] == "answer" and not cov(r) and len(facts(r)) == 1]
out = {"v20_train_by_shape": {str(k): {"answer_rows": a, "abstain_rows": b, "abstain_share": round(b / a, 3)} for k, (a, b) in sorted(shape.items())},
       "healthy_v19_one_fact_covers_true_rows_not_in_v20": len(avail), "by_rule": dict(avail_by_rule.most_common(10)), "v20_one_fact_abstain_rows_available_to_rerender": len(v20_ab1)}
# plan: ADD R1 healthy one-fact answer rows; ADD A2 / A3 re-rendered abstain rows (the same abstain wordings shown with 2 and 3 facts, the extra facts from the production top-4 of the mining result)
target = 0.20
n1, a1 = shape[1]
R1 = len(avail)
n2, a2 = shape[2]
n3, a3 = shape[3]
# the healthy v19 one-fact rows (all AN01) do not reach the target alone: the rest are ONE-FACT RENDERS of healthy v19 AN12 rows (the answering fact shown alone, the answer unchanged: it is verbatim that fact)
R1b = max(0, -(-int(a1 / target) // 1) - (n1 + R1))
an12 = [r for r in v19 if r["kind"] == "answer" and r["rule_id"] == "AN12" and r["id"] not in ids20 and cov(r) and all(f in SERVED for f in facts(r))]
out["healthy_v19_AN12_rows_not_in_v20"] = len(an12)
R1b = min(R1b, len(an12))
share1 = a1 / (n1 + R1 + R1b)
# abstain rows to add on 2 / 3 facts to reach the target share (answer rows fixed), capped by the number of re-renderable one-fact abstain wordings
need2 = max(0, round((target * n2 - a2) / (1 - target)))
need3 = max(0, round((target * n3 - a3) / (1 - target)))
cap = len(v20_ab1)
out["plan_ADD_ONLY"] = {"add_healthy_one_fact_answer_rows_AN01": R1, "add_one_fact_renders_of_healthy_AN12_rows": R1b, "one_fact_abstain_share_after": round(share1, 3), "add_abstain_rows_on_2_fact_prompts": min(need2, cap), "add_abstain_rows_on_3_fact_prompts": min(need3, cap),
                        "two_fact_share_after": round((a2 + min(need2, cap)) / (n2 + min(need2, cap)), 3), "three_fact_share_after": round((a3 + min(need3, cap)) / (n3 + min(need3, cap)), 3),
                        "total_added_rows": R1 + R1b + min(need2, cap) + min(need3, cap), "note": "targets: every shape at about 20% abstain; nothing is removed from v20's train"}
tot = out["plan_ADD_ONLY"]["total_added_rows"]
out["token_estimate"] = {"avg_tokens_per_row_low": 470, "avg_tokens_per_row_high": 525, "added_rows": tot, "added_tokens_M": [round(tot * 470 / 1e6, 2), round(tot * 525 / 1e6, 2)],
                         "hours_at_197_tok_s_plus_0.5_load": [round(tot * 470 / 197 / 3600 + 0.5, 1), round(tot * 525 / 197 / 3600 + 0.5, 1)]}
json.dump(out, open(os.path.join(HERE, "pilot_balance_calc_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
