# -*- coding: utf-8 -*-
"""PARAPHRASE GUARD (2026-12-05, from founder question 5): drop a kept training question whose e5 cosine to ANY question in the STRICT sealed set (suite v1/v2, hold-out v1/v2, live snapshot, *heldout* probe files)
is >= THRESHOLD. 0.95 because on short Swahili tax questions e5 has a high floor (0.88-0.92 is common between unrelated-but-same-topic questions, so 0.92 would drop most of the data without separating copies from
neighbours); 0.95 is where typo / word-order variants of ONE sentence live. Sealed embeddings are cached in scratch/ (keyed by a hash of the questions). Slow (model load), so build() runs it only from __main__."""
import hashlib
import os

import numpy as np

import build_dataset as B
import overlap_report as O

THRESHOLD = 0.95
STRICT = ("suite_", "holdout_", "live_questions_snapshot", "heldout")
_MODEL = None


def _enc(texts):
    global _MODEL
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    if _MODEL is None:
        from sentence_transformers import SentenceTransformer
        _MODEL = SentenceTransformer("intfloat/multilingual-e5-base")
    return _MODEL.encode([f"query: {t}" for t in texts], batch_size=64, convert_to_numpy=True, normalize_embeddings=True)


def strict_sealed():
    qs = sorted({q for f, (s, _ng) in O.per_file().items() if any(t in f for t in STRICT) for q in s if len(q) >= 4})
    return qs


def best_similarity(et, es, chunk=1024):
    """max over sealed of the cosine, per row of `et`, computed in row chunks so the full (rows x sealed) matrix is never held (2026-12-07: the full matrix hit MemoryError in a rebuild). Same maxima as (et @ es.T).max(axis=1)."""
    best = np.empty(len(et), dtype=np.float32)
    for i in range(0, len(et), chunk):
        best[i:i + chunk] = (et[i:i + chunk] @ es.T).max(axis=1)
    return best


def filter_rows(kept, threshold=THRESHOLD):
    """-> (rows_kept, dropped_count, report). Never raises on a cache problem: recomputes."""
    sealed = strict_sealed()
    key = hashlib.sha256("\n".join(sealed).encode()).hexdigest()[:16]
    cache = os.path.join(B.REPO, "scratch", f"strict_sealed_emb_{key}.npy")
    if os.path.exists(cache):
        es = np.load(cache)
    else:
        es = _enc(sealed)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        np.save(cache, es)
    uq = sorted({B.norm(r["question"]) for r in kept if len(B.norm(r["question"])) >= 4})
    et = _enc(uq)
    best = best_similarity(et, es)
    bad = {uq[i] for i in range(len(uq)) if best[i] >= threshold}
    out = [r for r in kept if B.norm(r["question"]) not in bad]
    return out, len(kept) - len(out), {"threshold": threshold, "sealed_strict_questions": len(sealed), "unique_questions_dropped": len(bad), "within_1e-5_of_threshold": int((abs(best - threshold) < 1e-5).sum())}
