# -*- coding: utf-8 -*-
"""VERIFY THE FETCHED 373-ROW R15 INDEX (the v19 package, Kaggle CPU run on ac9d123, HF dataset commit 449e9380) BEFORE IT IS COMMITTED (R15 step 4). Committed BEFORE its result is written up (R18).

  1. the fetched files carry the two shas the Kaggle log reported (given as arguments, not read from the files being checked);
  2. fetched rag_facts_text.json == build_fact_texts() over this tree, rows and order (373);
  3. rows 0-223 vs the COMMITTED 224-row served index: the rows whose TEXT changed are listed (the held 2026-12-06b / v19 package), 224-372 are the appended rows;
  4. embeddings (373, 768), unit-normalised; every row whose text is unchanged AND that carries no retrieval alias equals the committed embedding within 1e-5 (a row with aliases is expected to move, and the set of moved rows must be exactly the changed-text rows plus the aliased rows);
  5. the regen's payload gates RUN on the fetched text;
  6. the regen's self-retrieval test reproduced from the fetched files (the Kaggle log says 5 misses);
  7. the Kaggle (fetched) embeddings against the LOCAL CPU embeddings of the same passages (cosine, row by row; the local run passed every regen guard).

    python eval/controls/verify_regen_landing_v19_2026_12_18.py <fetched_dir> <sha_text> <sha_emb>  ->  eval/results/regen_landing_verification_v19_2026_12_18.json   (exit 1 on any failure)"""
import hashlib
import io
import json
import os
import pickle
import sys

import numpy as np

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
OUT = os.path.join(REPO, "eval", "results", "regen_landing_verification_v19_2026_12_18.json")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fetched_dir, want_text, want_emb = argv[0], argv[1], argv[2]
    local_cache = argv[3] if len(argv) > 3 else None
    import precompute_rag_embeddings as pre
    import rag_payload_gates as g
    from sentence_transformers import SentenceTransformer
    res, fails = {}, []
    tp, ep = os.path.join(fetched_dir, "rag_facts_text.json"), os.path.join(fetched_dir, "rag_embeddings.npy")
    res["sha256"] = {"rag_facts_text.json": sha(tp), "rag_embeddings.npy": sha(ep)}
    if res["sha256"]["rag_facts_text.json"] != want_text or res["sha256"]["rag_embeddings.npy"] != want_emb:
        fails.append("fetched file sha256 differs from the Kaggle log")
    fetched = json.load(io.open(tp, encoding="utf-8"))
    femb = np.load(ep)
    built, keys, _ = pre.build_fact_texts()
    committed = json.load(io.open(os.path.join(REPO, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))
    cemb = np.load(os.path.join(REPO, "chike-inference", "rag_embeddings.npy"))
    res["rows"] = {"fetched": len(fetched), "built": len(built), "committed": len(committed)}
    res["texts_identical_to_builder"] = fetched == built
    if fetched != built or len(fetched) != 373:
        fails.append("fetched text != build_fact_texts() / not 373 rows")
    changed_text = [i for i in range(len(committed)) if committed[i] != fetched[i]]
    res["rows_0_223_text_changed_vs_committed"] = [{"row": i, "key": keys[i]} for i in changed_text]
    res["appended_rows"] = [224, len(fetched) - 1]
    res["emb_shape"] = list(femb.shape)
    res["emb_unit_norm_max_dev"] = float(np.max(np.abs(np.linalg.norm(femb, axis=1) - 1.0)))
    if femb.shape != (373, 768) or res["emb_unit_norm_max_dev"] > 1e-3:
        fails.append("embedding shape / normalisation")
    aliased = [i for i in range(373) if pre.embed_suffix(keys[i])]
    dev = np.max(np.abs(femb[:224] - cemb), axis=1)
    moved = [i for i in range(224) if dev[i] > 1e-5]
    expected_moved = sorted(set(changed_text) | {i for i in aliased if i < 224})
    res["rows_with_alias"] = len(aliased)
    res["rows_0_223_embedding_moved"] = moved
    res["moved_rows_not_explained_by_text_change_or_alias"] = sorted(set(moved) - set(expected_moved))
    res["unaliased_unchanged_rows_max_dev"] = float(max([dev[i] for i in range(224) if i not in expected_moved] or [0.0]))
    if res["moved_rows_not_explained_by_text_change_or_alias"]:
        fails.append("rows moved with neither a text change nor an alias")
    try:
        res["payload_gates_run"] = int(g.run_payload_gates(list(keys), list(fetched)))
        if res["payload_gates_run"] < 12:
            fails.append("too few payload gates ran")
    except (AssertionError, SystemExit) as e:
        res["payload_gates_run"] = None
        fails.append("payload gate refused the fetched text: " + str(e)[:200])
    model = SentenceTransformer(pre.EMBED_MODEL)

    def norm(v):
        return v / (np.linalg.norm(v) + 1e-10)

    misses = []
    for i, t in enumerate(fetched):
        q = norm(model.encode([f"query: {t[:100]}"])[0])
        top = int(np.argmax(femb @ q))
        if top != i:
            misses.append({"row": i, "key": keys[i], "retrieved_instead": top})
    res["self_retrieval_misses_with_fetched_embeddings"] = misses
    if len(misses) != 5:
        fails.append(f"self-retrieval misses {len(misses)} != the 5 the Kaggle log reports")
    if local_cache and os.path.exists(local_cache):
        cache = pickle.load(open(local_cache, "rb"))
        loc = np.array([cache[p] for p in pre.embed_passages(built, keys)])
        loc = loc / (np.linalg.norm(loc, axis=1, keepdims=True) + 1e-10)
        cos = np.sum(loc * femb, axis=1)
        res["kaggle_vs_local_cosine"] = {"min": float(cos.min()), "mean": float(cos.mean()), "argmin_row": int(cos.argmin())}
        if cos.min() < 0.9999:
            fails.append("Kaggle embeddings differ from the local CPU embeddings (cosine < 0.9999)")
    res["row_digest_sha256"] = hashlib.sha256(json.dumps(fetched, ensure_ascii=False).encode("utf-8")).hexdigest()
    res["verdict"] = "VERIFIED" if not fails else "FAILED: " + "; ".join(fails)
    json.dump(res, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print(f"  {k}: {v}")
    print("VERDICT:", res["verdict"])
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
