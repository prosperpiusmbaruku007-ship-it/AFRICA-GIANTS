# -*- coding: utf-8 -*-
"""Puts the FINAL v22 index (scripts/v22_index_final.json, 389 rows) into a THROWAWAY clone's kaggle/ files, where the stage-2 harness reads its index. v21_install_index does the writing and the reading back; only the texts and the three new vectors differ.
The repo itself keeps the live index until the full v2 deploy. Importing this file does nothing (R40)."""
import base64
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (HERE, os.path.join(REPO, "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import v21_install_index as IX  # noqa: E402


def frozen():
    """(texts, vectors, receipt) of the final v22 index; refuses a changed text, a vector file that is not the founder's, or a matrix without its frozen hash"""
    import numpy as np
    import v22_index_final as F
    bad = F.vectors_problem()
    if bad:
        raise SystemExit("REFUSED: " + bad)
    keys, texts = F.load_frozen()
    with open(F.VECTORS, encoding="utf-8") as f:
        d = json.load(f)
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    from scripts import v21_index_final as V
    k21, _t, vec = V.load_frozen()
    vec = np.array(vec, dtype="float32")
    for k in d["kept"]:
        vec[keys.index(k)] = np.frombuffer(base64.b64decode(d["vectors"][k]), dtype="<f4")
    h = hashlib.sha256(np.ascontiguousarray(vec).tobytes()).hexdigest()
    if list(k21) != keys or h != d["full_matrix_sha256"]:
        raise SystemExit("REFUSED: the v22 search matrix is not the frozen one")
    return texts, vec, {"rows": len(texts), "rows_digest": hashlib.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8")).hexdigest(), "vectors_sha256": h}


def install(repo):
    """writes the three files into `repo` and returns the receipt READ BACK from disk."""
    import v22_gates
    v22_gates.require_all(REPO)
    old, IX.frozen = IX.frozen, frozen
    try:
        return IX.install(repo)
    finally:
        IX.frozen = old
