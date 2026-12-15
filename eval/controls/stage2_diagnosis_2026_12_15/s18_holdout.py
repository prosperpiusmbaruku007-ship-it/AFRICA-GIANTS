# -*- coding: utf-8 -*-
"""v18 stage-2 diagnosis, part 6: founder hold-outs v1 and v2, per turn, v17 stage-2 vs v18 stage-2 (vs the best live artifact). Reading only; the hold-outs are burned for this label (R21) and are never used for training or few-shot.
    python -I -X utf8 eval/controls/stage2_diagnosis_2026_12_15/s18_holdout.py"""
import json, os
H = os.path.dirname(__file__)
A18 = "eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/eval_out_gpu0/harness_artifacts/holdout_%s_v2_qwen17_v18_vllm_awq.json"
A17 = "eval/results/runs/qwen17_final_vllm_awq_20261210T085357Z/eval_out_gpu0/harness_artifacts/holdout_%s_v2_qwen17_final_vllm_awq.json"
LIVE = {"v1": "eval/results/holdout_v1_v2_cp5_inf6bfb658_core0787f92.json", "v2": "eval/results/holdout_v2_v2_cp6_inf_e706087_core60ac2a0.json"}
def turns(path):
    d = json.load(open(path, encoding="utf-8")); o = {}
    for r in d["results"]:
        for k, t in enumerate(r["turns"]): o[(r["id"], k)] = t
    return o
out = {}
for h in ("v1", "v2"):
    a, b, c = turns(A17 % h), turns(A18 % h), turns(LIVE[h])
    assert set(a) == set(b) == set(c), "turn sets differ"
    rows = []
    for k in sorted(b):
        rows.append({"id": "%s/%d" % k, "u": b[k]["u"], "expect": b[k]["expect"], "v17": a[k]["indicative_pass"], "v18": b[k]["indicative_pass"], "live": c[k]["indicative_pass"], "got17": a[k]["got"], "got18": b[k]["got"], "path17": a[k].get("path"), "path18": b[k].get("path"),
                     "reply17": a[k].get("reply"), "reply18": b[k].get("reply"), "reply_live": c[k].get("reply"), "type_ok18": b[k]["type_ok"], "contains_ok18": b[k]["contains_ok"], "not_contains_ok18": b[k]["not_contains_ok"]})
    out[h] = {"n": len(rows), "v17": sum(r["v17"] for r in rows), "v18": sum(r["v18"] for r in rows), "live": sum(r["live"] for r in rows),
              "regress_v17_to_v18": [r for r in rows if r["v17"] and not r["v18"]], "fixed_v17_to_v18": [r for r in rows if not r["v17"] and r["v18"]],
              "fail_both": [r for r in rows if not r["v17"] and not r["v18"]], "live_pass_v18_fail": [r for r in rows if r["live"] and not r["v18"]], "v18_pass_live_fail": [r for r in rows if r["v18"] and not r["live"]]}
json.dump(out, open(os.path.join(H, "s18_holdout_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for h in out:
    o = out[h]; print(h, {k: (len(v) if isinstance(v, list) else v) for k, v in o.items()})
