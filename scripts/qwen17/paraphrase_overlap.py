# -*- coding: utf-8 -*-
"""PARAPHRASE-LEVEL OVERLAP between the builder's kept questions and every sealed eval question (founder question 5, 2026-12-05). The exact / 8-gram guard misses a near-paraphrase; this measures it: e5 cosine
(local CPU weights, 'query: ' prefix) of every unique kept question against the sealed set. Writes eval/results/qwen17_paraphrase_overlap_2026_12_05.json and prints the counts. Not a gate yet: it prices the risk.
    python scripts/qwen17/paraphrase_overlap.py"""
import collections
import glob
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
import build_dataset as B  # noqa: E402
import overlap_report as O  # noqa: E402


def main():
    from sentence_transformers import SentenceTransformer
    kept, _, _ = B.build()
    files = O.per_file()
    sealed = []                                   # (file, question)
    for f, (qs, _ng) in files.items():
        for q in sorted(qs):
            if len(q) >= 4:
                sealed.append((f, q))
    train_q = sorted({B.norm(r["question"]) for r in kept if len(B.norm(r["question"])) >= 4})
    m = SentenceTransformer("intfloat/multilingual-e5-base")

    def enc(xs):
        e = m.encode([f"query: {x}" for x in xs], batch_size=64, convert_to_numpy=True, normalize_embeddings=True)
        return e

    es, et = enc([q for _, q in sealed]), enc(train_q)
    sim = et @ es.T
    best = sim.argmax(axis=1)
    bs = sim.max(axis=1)
    thr = {"ge_0.95": 0.95, "ge_0.92": 0.92, "ge_0.90": 0.90, "ge_0.88": 0.88}
    counts = {k: int((bs >= v).sum()) for k, v in thr.items()}
    byfile = collections.Counter(sealed[best[i]][0] for i in range(len(train_q)) if bs[i] >= 0.92)
    worst = [{"train": train_q[i], "sealed": sealed[best[i]][1], "file": sealed[best[i]][0], "cos": round(float(bs[i]), 4)} for i in np.argsort(-bs)[:40]]
    strict_idx = [i for i, (f, _q) in enumerate(sealed) if any(t in f for t in ("suite_", "holdout_", "live_questions_snapshot", "heldout"))]
    ss = sim[:, strict_idx]
    sbs = ss.max(axis=1)
    strict = {k: int((sbs >= v).sum()) for k, v in thr.items()}
    strict_by_file = collections.Counter(sealed[strict_idx[int(ss[i].argmax())]][0] for i in range(len(train_q)) if sbs[i] >= 0.92)
    hold = [i for i, (f, _q) in enumerate(sealed) if "holdout_" in f]
    hbs = sim[:, hold].max(axis=1)
    holdout_counts = {k: int((hbs >= v).sum()) for k, v in thr.items()}
    rep = {"train_unique_questions": len(train_q), "sealed_questions": len(sealed), "counts_at_or_above": counts, "by_sealed_file_at_0.92": dict(byfile),
           "STRICT_SET (suite v1/v2, hold-out v1/v2, live snapshot, *heldout* probe files)": {"questions": len(strict_idx), "counts_at_or_above": strict, "nearest_file_at_0.92": dict(strict_by_file)},
           "HOLD_OUT_ONLY": {"questions": len(hold), "counts_at_or_above": holdout_counts}, "top_40": worst}
    out = os.path.join(B.REPO, "eval", "results", "qwen17_paraphrase_overlap_2026_12_05.json")
    json.dump(rep, io.open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "top_40"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
