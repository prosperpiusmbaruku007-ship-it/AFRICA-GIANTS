# -*- coding: utf-8 -*-
"""Puts the FROZEN v21 index (scripts/v21_index_frozen.json, 389 rows) into a THROWAWAY clone's kaggle/ files, where the stage-2 harness reads its index. The repo itself keeps the live 383-row index until the full v2 deploy: `install` refuses the clone
it is imported from unless that clone is on Kaggle. Importing this file does nothing (R40)."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
WORK = "/kaggle/working/"


def frozen():
    """(texts, vectors, receipt): the receipt is what the notebook pins."""
    import numpy as np
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    from scripts import v21_index_final as V
    _keys, texts, vec = V.load_frozen()
    vec = np.asarray(vec, dtype="float32")
    return texts, vec, {"rows": len(texts), "rows_digest": hashlib.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8")).hexdigest(), "vectors_sha256": hashlib.sha256(np.ascontiguousarray(vec).tobytes()).hexdigest()}


def install(repo):
    """writes the three files into `repo` and returns the receipt READ BACK from disk."""
    import numpy as np
    import v21_g0
    v21_g0.require_g0()
    if os.path.realpath(repo) == os.path.realpath(REPO) and not os.path.realpath(repo).startswith(WORK):
        raise SystemExit("REFUSED: this is the repo, not a throwaway clone. The live index files are never overwritten here.")
    texts, vec, _r = frozen()
    k = os.path.join(repo, "kaggle")
    with io.open(os.path.join(k, "chike_config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["rag_fact_count"] = len(texts)
    for name, obj in (("rag_facts_text.json", texts), ("chike_config.json", cfg)):
        with io.open(os.path.join(k, name), "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    np.save(os.path.join(k, "rag_embeddings.npy"), vec)
    return on_disk(repo)


def on_disk(repo):
    import numpy as np
    k = os.path.join(repo, "kaggle")
    with io.open(os.path.join(k, "rag_facts_text.json"), encoding="utf-8") as f:
        texts = json.load(f)
    with io.open(os.path.join(k, "chike_config.json"), encoding="utf-8") as f:
        n = json.load(f).get("rag_fact_count")
    v = np.load(os.path.join(k, "rag_embeddings.npy"))
    assert len(texts) == n == v.shape[0], "the index rows, embeddings and config disagree"
    return {"rows": n, "rows_digest": hashlib.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8")).hexdigest(), "vectors_sha256": hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()}
