# -*- coding: utf-8 -*-
"""v19 stage-2 diagnosis part 3: judge400 (gate 400 through run_v2). Per-row transitions vs the LIVE gate 0e11c3d and vs the v18 stage-2 run; every wrong row (and the queued false-pass candidates) is put in ONE mechanical category.
The same classifier is run on the v18 stage-2 artifacts with the index that run served, so the two tables are like for like. NO RETRIEVAL REPLAY (memory rule: the e5 model is not loaded when commit headroom is under 10 GB), so
'which fact was handed' is INFERRED from what the reply echoes; the retrieval-vs-writer split is therefore a PROXY (R22, R38). Categories locate rows; they are not hand verdicts. Writes ids + categories only (no reply or gold text).
    python -I -X utf8 eval/controls/stage2_diagnosis_2026_12_19/s19_judge.py"""
import collections, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from common19 import V19, V18, LIVE_GATE, jl, dump
L = jl(LIVE_GATE); live = {r["id"]: r for r in L["rows"]}; lj = L["judge_overlay"]["per_id"]
W = lambda s: set(re.findall(r"[\w']{3,}", (s or "").lower()))
def index_at(rev):
    raw = subprocess.run(["git", "show", "%s:kaggle/rag_facts_text.json" % rev], capture_output=True, check=True).stdout.decode("utf-8")
    x = json.loads(raw); x = x if isinstance(x, list) else list(x.values())
    return [t if isinstance(t, str) else json.dumps(t, ensure_ascii=False) for t in x]
def lv(i):
    r = live[i]
    if r["reliable"]: return "correct" if r["pass"] else "wrong"
    v = lj.get(i, {}).get("verdict", "undet"); return "undet" if v.startswith("undet") else v
def jv(d, i):
    v = d.get(i, {}).get("verdict", "undet"); return "undet" if v.startswith("undet") else v
def pcls(p):
    if p.startswith("engine:"): return "engine"
    if p.startswith("fact:v2:card"): return "card"
    if p.startswith("fact"): return "fact_writer"
    if "refus" in p: return "refusal"
    if "clarif" in p: return "clarification"
    return p
def categorise(i, row, IW):
    gold = live[i]["correct_answer_sw"]; rep = row.get("reply") or ""; pc = pcls(row.get("path") or "NONE")
    if pc in ("card", "clarification", "refusal"): return "routing", pc
    if pc == "engine": return "other", "engine_path_wrong"
    gw, rw = W(gold), W(rep)
    gov = lambda k: len(gw & IW[k]) / len(gw) if gw else 0.0
    best_gold = max(range(len(IW)), key=gov); g_best = gov(best_gold)
    answering = g_best >= 0.30
    abst = "Sina uhakika" in rep
    if abst: return ("over_abstain", "answering_row_in_index") if answering else ("missing_index_fact", "abstained_no_answering_row")
    if not rw: return "other", "empty"
    sc = [(len(rw & w) / len(rw), k) for k, w in enumerate(IW)]; s, k = max(sc)
    lead = re.match(r"\s*(Ndiyo|Hapana)", rep); glead = re.match(r"\s*(Ndiyo|Hapana)", gold or "")
    if s >= 0.60:
        if gov(k) >= 0.30: return "writer_misused_or_echoed", "echo_of_an_answering_row"
        return ("wrong_fact_retrieved", "echo_of_unrelated_row_answering_row_exists") if answering else ("missing_index_fact", "echo_of_unrelated_row_no_answering_row")
    if lead and glead and lead.group(1) != glead.group(1): return "writer_misused_or_echoed", "polarity_lead_against_gold"
    b = collections.Counter(zip(re.findall(r"\w+", rep.lower()), re.findall(r"\w+", rep.lower())[1:])); 
    if b and max(b.values()) >= 4: return "writer_misused_or_echoed", "garbled_repetition"
    return ("writer_misused_or_echoed", "answering_row_exists_reply_does_not_use_it") if answering else ("missing_index_fact", "no_answering_row_reply_synthesised")
def run(tag, run_dir, rev):
    IW = [W(x) for x in index_at(rev)]
    N = jl(run_dir + "eval_out_gpu1/gate400_vllm_awq.json")["rows"]; J = jl(run_dir + "judge_gate400_vllm_awq.json"); nj = J["per_id"]
    ids = sorted(live); q = set(J["report"]["disagreement_queue"]["false_pass_candidates"])
    wrong = [i for i in ids if jv(nj, i) == "wrong"]
    cat = lambda i: categorise(i, N[i], IW)
    o = {"tag": tag, "index_rows": len(IW), "judge_wrong": len(wrong), "queued_false_pass": len(q), "queued_not_in_wrong": len(q - set(wrong))}
    o["by_path_class_wrong"] = collections.Counter(pcls(N[i].get("path") or "NONE") for i in wrong)
    o["categories_upper_bracket_failures"] = collections.Counter(cat(i)[0] for i in wrong if i not in q)
    o["categories_lower_bracket_failures"] = collections.Counter(cat(i)[0] for i in set(wrong) | q)
    o["categories_queue_only"] = collections.Counter(cat(i)[0] for i in q)
    o["detail_lower"] = collections.Counter("%s/%s" % cat(i) for i in set(wrong) | q)
    reg = [i for i in ids if lv(i) == "correct" and jv(nj, i) == "wrong"]; imp = [i for i in ids if lv(i) == "wrong" and jv(nj, i) == "correct"]
    o["live_correct_to_wrong"] = len(reg); o["live_wrong_to_correct"] = len(imp)
    o["categories_live_right_model_wrong"] = collections.Counter(cat(i)[0] for i in reg); o["detail_live_right_model_wrong"] = collections.Counter("%s/%s" % cat(i) for i in reg)
    o["transitions_vs_live"] = {"%s->%s" % k: v for k, v in sorted(collections.Counter((lv(i), jv(nj, i)) for i in ids).items())}
    o["path_class_counts"] = collections.Counter(pcls(N[i].get("path") or "NONE") for i in ids)
    o["abstain_replies"] = sum(1 for i in ids if "Sina uhakika" in (N[i].get("reply") or ""))
    o["row_ids"] = {"wrong": {i: cat(i) for i in wrong}, "queue": {i: cat(i) for i in q}, "live_right_model_wrong": reg, "live_wrong_model_right": imp}
    return o, N, nj
o19, N19, nj19 = run("v19", V19, "6406516")
o18, N18, nj18 = run("v18", V18, "61a532c")
ids = sorted(live)
o19["v18_to_v19"] = {"%s->%s" % k: v for k, v in sorted(collections.Counter((jv(nj18, i), jv(nj19, i)) for i in ids).items())}
o19["reply_byte_identical_to_v18"] = sum(1 for i in ids if (N19[i].get("reply") or "") == (N18[i].get("reply") or ""))
dump({"v19": o19, "v18_same_classifier": o18}, "s19_judge_out.json")
for k in ("index_rows", "judge_wrong", "queued_false_pass", "queued_not_in_wrong", "by_path_class_wrong", "categories_upper_bracket_failures", "categories_lower_bracket_failures", "categories_queue_only", "live_correct_to_wrong", "live_wrong_to_correct", "categories_live_right_model_wrong", "transitions_vs_live", "path_class_counts", "abstain_replies"):
    print(k, "| v19:", json.dumps(o19[k]), "| v18:", json.dumps(o18[k]))
print("v18->v19", o19["v18_to_v19"], "byte-identical replies", o19["reply_byte_identical_to_v18"])
print("detail lower v19", dict(o19["detail_lower"])); print("detail lower v18", dict(o18["detail_lower"]))
