# -*- coding: utf-8 -*-
"""THE SERVED-TEXT DEDUPE for every retrieval path that reads the 383-row index (2026-12-21, v20.1). A leaf module: numpy only, no other chike import, so chike/retrieval.py and the stage-2 harness can use it without a cycle.

A retrieval-only index entry carries a removed key's old vector but SERVES its successor's text, so one served text can occupy two rows. Every path takes the `top_k` rows FIRST and drops the repeats after, which is exactly what the
W3b gates measured; with no repeated text the result is exactly np.argsort(scores)[-top_k:][::-1]. The same body is inlined in chike-inference/modal_app.py (`_top_rows_distinct`) and kaggle/eval.py, which cannot import chike at
module load; tests/test_served_text_dedupe.py pins the three bodies identical."""
import numpy as np


def top_rows_distinct(scores, texts, top_k):
    """Row indices of the `top_k` best-scoring rows, a repeated SERVED text counted once at its best row (2026-12-21, v20.1 landing). A retrieval-only index entry carries a removed key's old vector but SERVES its
    successor's text, so the same sentence must never fill two slots. The `top_k` rows are taken FIRST and the repeats dropped after, which is exactly what the W3b gates measured (top-4 rows, then phrase.select_facts
    dedupes); with no repeated text this is exactly np.argsort(scores)[-top_k:][::-1]. IDENTICAL BODY in kaggle/eval.py, chike-inference/modal_app.py and chike/served_dedupe.py (R12 dual-file sync, pinned by tests/test_served_text_dedupe.py)."""
    out, seen = [], set()
    for i in np.argsort(scores)[-top_k:][::-1]:
        t = texts[int(i)]
        if t in seen:
            continue
        seen.add(t)
        out.append(int(i))
    return out
