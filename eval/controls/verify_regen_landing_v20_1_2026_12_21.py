# -*- coding: utf-8 -*-
"""VERIFY THE FETCHED 383-ROW v20.1 INDEX (Kaggle CPU run on ff7e51f, HF dataset commit 8a50652257) BEFORE IT IS COMMITTED (R15 step 4). Committed BEFORE its result is written up (R18). NO e5 model is loaded: everything here is
file arithmetic.

  1. the fetched files carry the two shas the Kaggle log reported (given as arguments, not read from the files being checked);
  2. fetched rag_facts_text.json == the passage file's served-text column, row for row (383: 381 served + the 2 retrieval-only entries, 2 texts repeated), and its first 381 rows == build_fact_texts() over this tree;
  3. embeddings (383, 768), unit-normalised;
  4. EVERY row's vector matches its run-3 reference vector (the frozen v19 vector at 8a6f345 for the 357 v19-passage rows, the landed v20 vector at efc157e for the 26 v20-passage rows) at cosine >= 0.9999, recomputed HERE
     from the committed references (the Kaggle run's own gate said min cosine 1.000000);
  5. the 26 v20-passage rows equal the landed 381-row index's vectors within 1e-5 (the same passage strings);
  6. the regen's payload gates RUN on the 381 served rows of the fetched text (48);
  7. NOT REPRODUCED here (needs the e5 model; e5 is not loaded locally): the Kaggle log's self-retrieval result (5 failures, tolerance 38) and the guards (taken from the founder-relayed log and the replay uploaded 5879ac0095).

    python eval/controls/verify_regen_landing_v20_1_2026_12_21.py <fetched_dir> <sha_text> <sha_emb>  ->  eval/results/regen_landing_verification_v20_1_2026_12_21.json   (exit 1 on any failure)"""
import hashlib
import io
import json
import os
import subprocess
import sys

import numpy as np

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
OUT = os.path.join(REPO, "eval", "results", "regen_landing_verification_v20_1_2026_12_21.json")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _git(commit, path):
    return subprocess.run(["git", "show", commit + ":" + path], cwd=REPO, check=True, capture_output=True).stdout


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fetched_dir, want_text, want_emb = argv[0], argv[1], argv[2]
    import precompute_rag_embeddings as pre
    import rag_payload_gates as g
    res, fails = {}, []
    tp, ep = os.path.join(fetched_dir, "rag_facts_text.json"), os.path.join(fetched_dir, "rag_embeddings.npy")
    res["sha256"] = {"rag_facts_text.json": sha(tp), "rag_embeddings.npy": sha(ep)}
    if want_text != "-" and not res["sha256"]["rag_facts_text.json"].startswith(want_text):
        fails.append("fetched text sha256 differs from the one given")
    if want_emb != "-" and not res["sha256"]["rag_embeddings.npy"].startswith(want_emb):
        fails.append("fetched embeddings sha256 differs from the one given")
    fetched = json.load(io.open(tp, encoding="utf-8"))
    femb = np.load(ep)
    pf = json.load(io.open(os.path.join(REPO, "scripts", "v20_retrieval_passages.json"), encoding="utf-8"))
    served_col = [r["served_text"] for r in pf["rows"]]
    keys = [r["key"] for r in pf["rows"]]
    built, bkeys, _ = pre.build_fact_texts()
    res["rows"] = {"fetched": len(fetched), "passage_file": len(served_col), "built_served": len(built)}
    res["texts_identical_to_passage_file_column"] = fetched == served_col
    res["first_381_identical_to_builder"] = fetched[:381] == list(built) and keys[:381] == list(bkeys)
    res["texts_repeated"] = len(fetched) - len(set(fetched))
    if fetched != served_col or len(fetched) != 383 or not res["first_381_identical_to_builder"] or res["texts_repeated"] != 2:
        fails.append("fetched text != the passage file's served-text column / not 383 rows / first 381 != build_fact_texts() / repeated texts != 2")
    res["emb_shape"] = list(femb.shape)
    res["emb_unit_norm_max_dev"] = float(np.max(np.abs(np.linalg.norm(femb, axis=1) - 1.0)))
    if femb.shape != (383, 768) or res["emb_unit_norm_max_dev"] > 1e-3:
        fails.append("embedding shape / normalisation")
    refs = pf["references"]
    v19b, v20b = _git(refs["v19"]["commit"], "kaggle/rag_embeddings.npy"), _git(refs["v20"]["commit"], "kaggle/rag_embeddings.npy")
    if not hashlib.sha256(v19b).hexdigest().startswith(refs["v19"]["embeddings_sha256_prefix"]) or not hashlib.sha256(v20b).hexdigest().startswith(refs["v20"]["embeddings_sha256_prefix"]):
        fails.append("a reference embeddings file does not match its pinned sha256")
    mats = {"v19": np.load(io.BytesIO(v19b)), "v20": np.load(io.BytesIO(v20b))}
    cos = []
    for j, r in enumerate(pf["rows"]):
        ref = mats[r["ref"]["source"]][r["ref"]["row"]]
        cos.append(float(np.dot(femb[j] / (np.linalg.norm(femb[j]) + 1e-10), ref / (np.linalg.norm(ref) + 1e-10))))
    res["reproduction"] = {"rows": len(cos), "min_cosine": min(cos), "below_0.9999": [keys[j] for j, c in enumerate(cos) if c < pf["reproduction_cosine_min"]]}
    if res["reproduction"]["below_0.9999"]:
        fails.append("rows below the reproduction cosine: %s" % res["reproduction"]["below_0.9999"][:5])
    v20_rows = [j for j, r in enumerate(pf["rows"]) if r["passage_from"] == "v20"]
    dev = {keys[j]: float(np.max(np.abs(femb[j] - mats["v20"][pf["rows"][j]["ref"]["row"]]))) for j in v20_rows}
    res["v20_passage_rows"] = {"n": len(v20_rows), "max_dev_vs_landed_v20": max(dev.values())}
    if len(v20_rows) != 26 or max(dev.values()) > 1e-5:
        fails.append("the 26 v20-passage rows moved vs the landed v20 vectors")
    res["keys_unique"] = len(set(keys)) == len(keys)
    entries = [r for r in pf["rows"] if r["kind"] == "entry"]
    res["entries"] = {r["key"]: r["successor"] for r in entries}
    try:
        res["payload_gates_run"] = int(g.run_payload_gates(list(keys[:381]), list(fetched[:381])))
        if res["payload_gates_run"] < 48:
            fails.append("fewer than the 48 payload gates ran")
    except (AssertionError, SystemExit) as e:
        res["payload_gates_run"] = None
        fails.append("payload gate refused the fetched text: " + str(e)[:200])
    res["not_reproduced_locally"] = ("self-retrieval (5 failures, tolerance 38), the 111 guards and the replay: all need the e5 model, which is not loaded locally; taken from the Kaggle log "
                                     "and the replay uploaded 5879ac0095 (44/44 probes, (a) 3, b'' 0 real)")
    res["row_digest_sha256"] = hashlib.sha256(json.dumps(fetched, ensure_ascii=False).encode("utf-8")).hexdigest()
    res["verdict"] = "VERIFIED" if not fails else "FAILED: " + "; ".join(fails)
    json.dump(res, io.open(OUT, "w", encoding="utf-8", newline=chr(10)), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print(f"  {k}: {v}")
    print("VERDICT:", res["verdict"])
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
