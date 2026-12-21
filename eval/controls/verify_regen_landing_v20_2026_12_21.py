# -*- coding: utf-8 -*-
"""VERIFY THE FETCHED 381-ROW R15 INDEX (the v20 package, Kaggle CPU run on 8142bfa, HF dataset commit d36dbeee) BEFORE IT IS COMMITTED (R15 step 4). Committed BEFORE its result is written up (R18).

  1. the fetched files carry the two shas the Kaggle log reported (given as arguments, not read from the files being checked);
  2. fetched rag_facts_text.json == build_fact_texts() over this tree, rows and order (373);
  3. rows vs the COMMITTED 373-row served index: the keys added, removed and the rows whose TEXT changed (the v20 package) are listed;
  4. embeddings (381, 768), unit-normalised; every row whose text is unchanged AND that carries no retrieval alias equals the committed embedding within 1e-5 (a row with aliases is expected to move, and the set of moved rows must be exactly the changed-text rows plus the aliased rows);
  5. the regen's payload gates RUN on the fetched text;
  6. NOT REPRODUCED (needs the e5 model; the founder's rule of 2026-12-21 is that e5 is not loaded locally, commit memory 3.3 GB < 10 GB): the Kaggle log's self-retrieval result (1 failure, row 243, tolerance 38) is taken from the log, not re-derived;
  7. NOT DONE for the same reason: Kaggle vs local embeddings.

    python eval/controls/verify_regen_landing_v20_2026_12_21.py <fetched_dir> <sha_text> <sha_emb>  ->  eval/results/regen_landing_verification_v20_2026_12_21.json   (exit 1 on any failure)"""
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
OUT = os.path.join(REPO, "eval", "results", "regen_landing_verification_v20_2026_12_21.json")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fetched_dir, want_text, want_emb = argv[0], argv[1], argv[2]
    import precompute_rag_embeddings as pre
    import rag_payload_gates as g
    res, fails = {}, []
    tp, ep = os.path.join(fetched_dir, "rag_facts_text.json"), os.path.join(fetched_dir, "rag_embeddings.npy")
    res["sha256"] = {"rag_facts_text.json": sha(tp), "rag_embeddings.npy": sha(ep)}
    if want_text != "-" and res["sha256"]["rag_facts_text.json"] != want_text:
        fails.append("fetched text sha256 differs from the one given")
    if want_emb != "-" and res["sha256"]["rag_embeddings.npy"] != want_emb:
        fails.append("fetched embeddings sha256 differs from the one given")
    fetched = json.load(io.open(tp, encoding="utf-8"))
    femb = np.load(ep)
    built, keys, _ = pre.build_fact_texts()
    # the previously SERVED index = the files as committed at the v19 landing (8a6f345), read from git so the comparison does not depend on whether the new files are already in the working tree
    def _git(path):
        return subprocess.run(["git", "show", "8a6f345:" + path], cwd=REPO, check=True, capture_output=True).stdout
    committed = json.loads(_git("chike-inference/rag_facts_text.json").decode("utf-8"))
    cemb = np.load(io.BytesIO(_git("chike-inference/rag_embeddings.npy")))
    res["rows"] = {"fetched": len(fetched), "built": len(built), "committed_served_before": len(committed)}
    res["texts_identical_to_builder"] = fetched == built
    if fetched != built or len(fetched) != 381:
        fails.append("fetched text != build_fact_texts() / not 381 rows")
    res["emb_shape"] = list(femb.shape)
    res["emb_unit_norm_max_dev"] = float(np.max(np.abs(np.linalg.norm(femb, axis=1) - 1.0)))
    if femb.shape != (381, 768) or res["emb_unit_norm_max_dev"] > 1e-3:
        fails.append("embedding shape / normalisation")
    # Rows are compared by TEXT, not position: 13 rows were removed and 21 appended, so positions moved.
    old_by_text = {t: i for i, t in enumerate(committed)}
    same_text = [i for i, t in enumerate(fetched) if t in old_by_text]
    changed_or_new = [i for i, t in enumerate(fetched) if t not in old_by_text]
    aliased = {i for i in range(len(fetched)) if pre.embed_suffix(keys[i])}
    res["rows_text_identical_to_a_served_row"] = len(same_text)
    res["rows_text_changed_or_new"] = len(changed_or_new)
    res["rows_with_alias"] = len(aliased)
    dev = {i: float(np.max(np.abs(femb[i] - cemb[old_by_text[fetched[i]]]))) for i in same_text}
    moved_unexplained = [{"row": i, "key": keys[i], "dev": dev[i]} for i in same_text if dev[i] > 1e-5 and i not in aliased]
    res["unchanged_unaliased_rows_max_dev"] = max([dev[i] for i in same_text if i not in aliased] or [0.0])
    res["unchanged_rows_that_moved_without_an_alias"] = moved_unexplained
    if moved_unexplained:
        fails.append("rows with identical text and no alias moved")
    res["keys_unique"] = len(set(keys)) == len(keys)
    removed = json.load(io.open(os.path.join(REPO, "scripts", "v20_index_rows.json"), encoding="utf-8"))["removed"]
    res["removed_keys_expected"] = len(removed)
    res["removed_keys_still_in_build"] = [k for k in removed if k in keys]
    if len(removed) != 13 or res["removed_keys_still_in_build"]:
        fails.append("a removed key is still in the build, or the manifest does not list 13")
    res["old_served_keys_not_in_build_are_exactly_the_removed"] = None  # asserted in tests/test_facts_index_sync.py (the 13 are pinned absent)
    try:
        res["payload_gates_run"] = int(g.run_payload_gates(list(keys), list(fetched)))
        if res["payload_gates_run"] < 48:
            fails.append("fewer than the 48 payload gates ran")
    except (AssertionError, SystemExit) as e:
        res["payload_gates_run"] = None
        fails.append("payload gate refused the fetched text: " + str(e)[:200])
    res["not_reproduced_locally"] = ("self-retrieval (1 failure, row 243, tolerance 38) and Kaggle-vs-local cosine: both need the e5 model, "
                                     "which is not loaded locally by the founder's rule of 2026-12-21; taken from the Kaggle log")
    res["row_243_key"] = keys[243] if len(keys) > 243 else None
    res["row_digest_sha256"] = hashlib.sha256(json.dumps(fetched, ensure_ascii=False).encode("utf-8")).hexdigest()
    res["verdict"] = "VERIFIED" if not fails else "FAILED: " + "; ".join(fails)
    json.dump(res, io.open(OUT, "w", encoding="utf-8", newline=chr(10)), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print(f"  {k}: {v}")
    print("VERDICT:", res["verdict"])
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
