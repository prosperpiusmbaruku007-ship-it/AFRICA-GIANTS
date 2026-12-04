# -*- coding: utf-8 -*-
"""VERIFY THE FETCHED 224-ROW R15 INDEX (TIN row 197) BEFORE IT IS COMMITTED (R15 step 4). Committed BEFORE its result is written up (R18).

  1. fetched rag_facts_text.json == build_fact_texts() over this tree, rows and order;
  2. it differs from the COMMITTED index in EXACTLY row 197; 224 rows; embeddings (224, 768), unit-normalised, the 223 unchanged rows equal the committed ones within 1e-5;
  3. the regen's own payload gates RUN on the fetched text (12 expected);
  4. the regen's own self-retrieval test is REPRODUCED from the fetched files (query = 'query: ' + first 100 chars; argmax over the fetched embeddings): the list of misses is printed;
  5. row 197's rank for "Nitapataje TIN?" and "nimeajiriwa, nahitaji TIN lini?" with the FETCHED embeddings and with the COMMITTED (old) ones.

    python eval/controls/verify_regen_landing_tin_2026_12_04.py <fetched_dir>  ->  eval/results/regen_landing_verification_tin_2026_12_04.json   (exit 1 on any failure)"""
import hashlib
import io
import json
import os
import sys

import numpy as np

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
FETCHED = sys.argv[1] if len(sys.argv) > 1 else "scratch/hf_tin"
CHANGED = [197]
QUERIES = ["Nitapataje TIN?", "nimeajiriwa, nahitaji TIN lini?"]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import precompute_rag_embeddings as pre
    import rag_payload_gates as g
    from sentence_transformers import SentenceTransformer
    fetched = json.load(io.open(os.path.join(FETCHED, "rag_facts_text.json"), encoding="utf-8"))
    femb = np.load(os.path.join(FETCHED, "rag_embeddings.npy"))
    built, keys, _ = pre.build_fact_texts()
    committed = json.load(io.open(os.path.join(REPO, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    cemb = np.load(os.path.join(REPO, "chike-inference", "rag_embeddings.npy"))
    res, fails = {}, []
    res["rows"] = {"fetched": len(fetched), "built": len(built), "committed": len(committed)}
    res["texts_identical_to_builder"] = fetched == built
    if fetched != built:
        fails.append("fetched text != build_fact_texts()")
    diff = [i for i in range(len(committed)) if committed[i] != fetched[i]]
    res["rows_differing_from_committed"] = diff
    if diff != CHANGED or len(fetched) != 224 or len(committed) != 224:
        fails.append(f"unexpected rows differ: {diff}")
    res["emb_shape"] = list(femb.shape)
    res["emb_unit_norm_max_dev"] = float(np.max(np.abs(np.linalg.norm(femb, axis=1) - 1.0)))
    if femb.shape != (224, 768) or res["emb_unit_norm_max_dev"] > 1e-3:
        fails.append("embedding shape / normalisation")
    same = [i for i in range(224) if i not in CHANGED]
    res["unchanged_rows_max_abs_dev_vs_committed"] = float(np.max(np.abs(femb[same] - cemb[same])))
    if res["unchanged_rows_max_abs_dev_vs_committed"] > 1e-5:
        fails.append("unchanged rows' embeddings moved")
    res["row_digest_sha256"] = hashlib.sha256(json.dumps(fetched, ensure_ascii=False).encode("utf-8")).hexdigest()
    res["row_197_text"] = fetched[197]

    # 3. payload gates, EXECUTED on the fetched text
    try:
        res["payload_gates_run"] = int(g.run_payload_gates(list(keys), list(fetched)))
        if res["payload_gates_run"] < 12:
            fails.append(f"only {res['payload_gates_run']} payload gates ran")
    except (AssertionError, SystemExit) as e:
        res["payload_gates_run"] = None
        fails.append(f"payload gate refused the fetched text: {str(e)[:200]}")

    model = SentenceTransformer(pre.EMBED_MODEL)

    def norm(v):
        return v / (np.linalg.norm(v) + 1e-10)

    # 4. the regen's own self-retrieval test, reproduced
    misses = []
    for i, t in enumerate(fetched):
        q = norm(model.encode([f"query: {t[:100]}"])[0])
        top = int(np.argmax(femb @ q))
        if top != i:
            misses.append({"row": i, "key": keys[i], "retrieved_instead": top})
    res["self_retrieval_misses_with_fetched_embeddings"] = misses

    # 5. rank of row 197 before / after
    ranks = {}
    for qtext in QUERIES:
        q = norm(model.encode([f"query: {qtext}"])[0])
        for name, emb in (("fetched", femb), ("committed_old", cemb)):
            order = list(np.argsort(emb @ q)[::-1])
            ranks.setdefault(qtext, {})[name] = order.index(197) + 1
            ranks[qtext][name + "_top3"] = [int(x) for x in order[:3]]
    res["row_197_rank"] = ranks
    res["verdict"] = "VERIFIED" if not fails else "FAILED: " + "; ".join(fails)
    json.dump(res, io.open(os.path.join(REPO, "eval", "results", "regen_landing_verification_tin_2026_12_04.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        if k != "row_197_text":
            print(f"  {k}: {v}")
    print("VERDICT:", res["verdict"])
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
