# -*- coding: utf-8 -*-
"""v18 stage-2 diagnosis, part 4: judge400 (gate 400 through run_v2). Per-row transitions against the LIVE gate 0e11c3d (v15 8B writer, judge overlay) and against the v17 stage-2 run, by path, plus a dump of the 37 queued
false-pass candidates for hand adjudication (method: eval/controls/adjudicate_false_passes_0e11c3d.py; the verdict is mine, by reading, never automatic). Offline.
    python -I eval/controls/stage2_diagnosis_2026_12_15/s18_judge.py"""
import collections, json, os
H = os.path.dirname(__file__)
R18 = "eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/"
R17 = "eval/results/runs/qwen17_final_vllm_awq_20261210T085357Z/"
L = json.load(open("eval/results/gate_production_0e11c3d.json", encoding="utf-8"))
live = {r["id"]: r for r in L["rows"]}; lj = L["judge_overlay"]["per_id"]
N18 = json.load(open(R18 + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
J18 = json.load(open(R18 + "judge_gate400_vllm_awq.json", encoding="utf-8"))
N17 = json.load(open(R17 + "eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
J17 = json.load(open(R17 + "judge_gate400_vllm_awq.json", encoding="utf-8"))["per_id"]
nj = J18["per_id"]
def lv(i):
    r = live[i]
    if r["reliable"]: return "correct" if r["pass"] else "wrong"
    v = lj.get(i, {}).get("verdict", "undet"); return "undet" if v.startswith("undet") else v
def jv(d, i):
    v = d.get(i, {}).get("verdict", "undet"); return "undet" if v.startswith("undet") else v
ids = sorted(live)
def pth(N, i): return (N[i].get("path") or "NONE") if i in N else "MISSING"
def pcls(p):
    if p.startswith("engine:"): return "engine"
    if p.startswith("fact:v2:card"): return "card"
    if p.startswith("fact"): return "fact_writer"
    if "refus" in p or p.startswith("oos") or "not_understood" in p.lower(): return "refusal"
    if "clarif" in p or p.startswith("clarify"): return "clarification"
    return p
out = {"n": len(ids)}
tr = collections.Counter((lv(i), jv(nj, i)) for i in ids); out["live_vs_v18"] = {"%s->%s" % k: v for k, v in sorted(tr.items())}
tr7 = collections.Counter((jv(J17, i), jv(nj, i)) for i in ids); out["v17_vs_v18"] = {"%s->%s" % k: v for k, v in sorted(tr7.items())}
bp = collections.defaultdict(collections.Counter)
for i in ids: bp[pcls(pth(N18, i))][(lv(i), jv(nj, i))] += 1
out["by_v18_path_class"] = {k: {"%s->%s" % a: b for a, b in sorted(v.items())} for k, v in bp.items()}
out["path_class_counts"] = collections.Counter(pcls(pth(N18, i)) for i in ids)
out["path_class_counts_v17"] = collections.Counter(pcls(pth(N17, i)) for i in ids)
reg = [i for i in ids if lv(i) == "correct" and jv(nj, i) == "wrong"]
imp = [i for i in ids if lv(i) == "wrong" and jv(nj, i) == "correct"]
out["live_correct_v18_wrong"] = len(reg); out["live_wrong_v18_correct"] = len(imp)
def rec(i):
    return {"id": i, "q": live[i]["question_sw"], "gold": live[i]["correct_answer_sw"], "v18": N18[i].get("reply"), "path18": pth(N18, i), "live": live[i].get("generated"), "live_v": lv(i), "v18_v": jv(nj, i), "v17_v": jv(J17, i),
            "votes": nj.get(i, {}).get("votes"), "subdomain": live[i].get("subdomain"), "regex18": N18[i].get("regex_pass"), "v17_reply": N17.get(i, {}).get("reply") if i in N17 else None}
out["regressions"] = [rec(i) for i in reg]; out["improvements"] = [rec(i) for i in imp]
fpc = J18["report"]["disagreement_queue"]["false_pass_candidates"]
out["false_pass_candidates"] = [dict(rec(i), v17_regex=N17.get(i, {}).get("regex_pass")) for i in fpc]
out["false_fail_candidates"] = J18["report"]["disagreement_queue"]["false_fail_candidates"]
# v17 vs v18 on the same rows by path class
out["wrong_by_path_v18"] = collections.Counter(pcls(pth(N18, i)) for i in ids if jv(nj, i) == "wrong")
out["wrong_by_path_live_on_same_rows"] = {k: sum(1 for i in ids if pcls(pth(N18, i)) == k and lv(i) == "wrong") for k in set(pcls(pth(N18, i)) for i in ids)}
out["abstain_replies"] = sum(1 for i in ids if "Sina uhakika" in (N18[i].get("reply") or ""))
json.dump(out, open(os.path.join(H, "s18_judge_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda o: dict(o) if isinstance(o, collections.Counter) else str(o))
for k in ("live_vs_v18", "v17_vs_v18", "by_v18_path_class", "path_class_counts", "path_class_counts_v17", "wrong_by_path_v18", "wrong_by_path_live_on_same_rows"): print(k, json.dumps(out[k]))
print("regressions", len(reg), "improvements", len(imp), "abstain replies", out["abstain_replies"], "fpc", len(fpc))
