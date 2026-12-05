# -*- coding: utf-8 -*-
"""TIN ROW 197: RANK FOR TWO PHRASINGS ON THE SERVED INDEX (founder, 2026-12-05; R18 committed with its result; CPU only, local e5 weights, no GPU, no live call).
Served files = chike-inference/rag_*; 'query: ' prefix exactly as modal_app.ChikeModel. Rank 1-3 = in the model's served context (CLAUDE.md step zero).
    python eval/index_quality/measure_tin_row197_rank_2026_12_05.py -> eval/results/tin_row197_rank_2026_12_05.json"""
import io, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
NEEDLE = "Nitapataje TIN?"
PHR = ["Nitapataje TIN?", "nimeajiriwa, nahitaji TIN lini?"]
def main():
    from sentence_transformers import SentenceTransformer
    t = json.load(io.open(os.path.join(REPO, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    e = np.load(os.path.join(REPO, "chike-inference", "rag_embeddings.npy"))
    idx = [i for i, x in enumerate(t) if x.startswith(NEEDLE)]
    assert len(t) == e.shape[0] == 224 and idx == [197], (len(t), idx)
    m = SentenceTransformer("intfloat/multilingual-e5-base")
    out = []
    for p in PHR:
        v = m.encode([f"query: {p}"], convert_to_numpy=True)[0]; v = v / (np.linalg.norm(v) + 1e-10)
        s = e @ v; o = np.argsort(s)[::-1]
        out.append({"q": p, "rank_of_197": int(np.where(o == 197)[0][0]) + 1, "score_197": round(float(s[197]), 4),
                    "top3": [(int(i), round(float(s[i]), 4), t[i][:70]) for i in o[:3]]})
        print(json.dumps(out[-1], ensure_ascii=False))
    json.dump(out, io.open(os.path.join(REPO, "eval", "results", "tin_row197_rank_2026_12_05.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
main()
