# -*- coding: utf-8 -*-
"""v18 stage-2 diagnosis, part 4b: mechanical FEATURES for the 100 live-correct -> v18-wrong rows (abstain string, best-matching served-index fact by word overlap, overlap of that fact with the gold, polarity lead, repeated bigram).
Features locate the rows to READ; the classification in the decision note is by hand (R38). The index is kaggle/rag_facts_text.json (the 224-row served index text; word overlap is a proxy, not retrieval replay).
    python -I eval/controls/stage2_diagnosis_2026_12_15/s18_classify.py"""
import collections, json, os, re
H = os.path.dirname(__file__)
J = json.load(open(os.path.join(H, "s18_judge_out.json"), encoding="utf-8"))
IDX = json.load(open("kaggle/rag_facts_text.json", encoding="utf-8"))
IDX = IDX if isinstance(IDX, list) else list(IDX.values())
IDX = [x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in IDX]
W = lambda s: set(re.findall(r"[\w']{3,}", (s or "").lower()))
IW = [W(x) for x in IDX]
def best(reply):
    rw = W(reply)
    if not rw: return (-1, 0.0)
    sc = [(len(rw & w) / len(rw), k) for k, w in enumerate(IW)]
    s, k = max(sc); return (k, s)
def gold_ov(k, gold):
    gw = W(gold); return len(gw & IW[k]) / len(gw) if gw and k >= 0 else 0.0
def rep_bigram(t):
    w = re.findall(r"\w+", (t or "").lower()); b = collections.Counter(zip(w, w[1:])); return max(b.values()) if b else 0
rows = []
for r in J["regressions"]:
    rep = r["v18"] or ""
    k, s = best(rep)
    lead = re.match(r"\s*(Ndiyo|Hapana)", rep)
    f = {"id": r["id"], "path": r["path18"], "abstain": "Sina uhakika" in rep, "best_fact": k, "reply_in_fact": round(s, 2), "fact_gold_overlap": round(gold_ov(k, r["gold"]), 2), "lead": lead.group(1) if lead else None,
         "gold_lead": (re.match(r"\s*(Ndiyo|Hapana)", r["gold"] or "") or [None, None])[1], "rep_bigram": rep_bigram(rep), "reply_len": len(rep), "gold_len": len(r["gold"] or "")}
    f["auto"] = "abstain" if f["abstain"] else ("echo_unrelated_fact" if s >= 0.6 and f["fact_gold_overlap"] < 0.3 else ("garbled" if f["rep_bigram"] >= 4 else ("polarity_flip" if f["lead"] and f["gold_lead"] and f["lead"] != f["gold_lead"] else "READ")))
    rows.append(f)
json.dump(rows, open(os.path.join(H, "s18_classify_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(collections.Counter(r["auto"] for r in rows)); print(collections.Counter((r["auto"], r["path"].split(":")[0]) for r in rows))
