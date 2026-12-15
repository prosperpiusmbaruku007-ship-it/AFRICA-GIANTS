# -*- coding: utf-8 -*-
"""v18 stage-2 diagnosis, part 5: replay the harness's retrieval on CPU for every phrase-path row of the 400 (multilingual-e5-base, kaggle/rag_embeddings.npy, chike.core_v2.phrase.select_facts) and record whether
the facts HANDED to the writer overlap the gold (word overlap proxy). R24: the replay must reproduce the recorded n_facts on every row or the run is not used. Offline apart from the cached e5 model.
    python -X utf8 eval/controls/stage2_diagnosis_2026_12_15/s18_retr.py (not -I: sentence_transformers lives in the user site)"""
import json, os, re, sys
sys.path.insert(0, os.getcwd())
import numpy as np
from sentence_transformers import SentenceTransformer
from chike.core_v2 import phrase as P
H = os.path.dirname(__file__)
N = json.load(open("eval/results/runs/qwen17_v18_vllm_awq_20261215T034546Z/eval_out_gpu1/gate400_vllm_awq.json", encoding="utf-8"))["rows"]
L = {r["id"]: r for r in json.load(open("eval/results/gate_production_0e11c3d.json", encoding="utf-8"))["rows"]}
emb = np.load("kaggle/rag_embeddings.npy"); texts = json.load(open("kaggle/rag_facts_text.json", encoding="utf-8"))
norm = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
e5 = SentenceTransformer("intfloat/multilingual-e5-base", device="cpu")
tok = lambda t: set(re.findall(r"[a-z0-9]{4,}", (t or "").lower()))
out, mism = {}, []
for i, r in N.items():
    ph = (r.get("v2") or {}).get("phrase")
    if not ph or r["path"] not in ("fact:v2", "fact:v2:unsure"): continue
    q = (r["v2"].get("canonical")) or L[i]["question_sw"]
    v = e5.encode(["query: " + q])[0]; v = v / (np.linalg.norm(v) + 1e-10); sc = norm @ v
    top = [(texts[k], float(sc[k]), int(k)) for k in np.argsort(sc)[-6:][::-1]]
    facts, best = P.select_facts([(t, s) for t, s, _ in top[:4]], P.DEFAULT_MIN_SCORE)
    g = tok(L[i]["correct_answer_sw"]); ov = lambda t: round(len(g & tok(t)) / max(1, len(g)), 2)
    rec = ph.get("n_facts")
    if rec is not None and rec != len(facts): mism.append((i, rec, len(facts)))
    sel_idx = [k for t, s, k in top if t in facts]
    out[i] = {"n_sel": len(facts), "recorded_n": rec, "sel_idx": sel_idx, "sel_ov": [ov(t) for t in facts], "top6_ov": [ov(t) for t, s, k in top], "top6_idx": [k for t, s, k in top], "top6_sc": [round(s, 3) for t, s, k in top], "path": r["path"]}
json.dump({"rows": out, "n_mismatch_vs_recorded_n_facts": len(mism), "mismatch": mism}, open(os.path.join(H, "s18_retr_out.json"), "w"), indent=1)
print("replayed", len(out), "mismatch vs recorded n_facts", len(mism), mism[:5])
