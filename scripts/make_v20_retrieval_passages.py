# -*- coding: utf-8 -*-
"""Generates scripts/v20_retrieval_passages.json (2026-12-21, founder-approved design, W3b run 3 PASS on cdf44c6): for EVERY row of the 383-row retrieval index, the exact passage string to embed and the served text it maps to.

THE DESIGN: served text = the landed Swahili text; retrieval = the v19 passage for every v19 key, the v20 passage for the 21 new rows + the 5 batch-21 rows, plus 2 retrieval-only entries (the v19 passages of two removed keys, serving
their successors' landed text). Rows 0..380 are the landed v20 rows in landed order; rows 381-382 are the entries.
  * v19 passage strings = what the builder AT the v19 landing commit (8a6f345) embedded: embed_passages(texts, keys) run inside a `git archive` of that commit (never a module swap), the strings that reproduced the frozen v19
    vectors (cosine 1.00000, R24).
  * v20 passage strings = this tree's precompute_rag_embeddings.embed_passages for those rows.
Each row also names its REFERENCE VECTOR (source + row): the frozen v19 vector (373-row .npy at 8a6f345) or the landed v20 vector (381-row .npy at efc157e). The regen's reproduction gate re-embeds every passage and requires
cosine >= 0.9999 with that reference before it saves anything.
Run:  python scripts/make_v20_retrieval_passages.py          (writes the file)      python scripts/make_v20_retrieval_passages.py --check   (exit 1 if the committed file differs)
The file is pinned by a CANONICAL sha256 (json, sorted keys; independent of line endings), stored in the file and as RETRIEVAL_PASSAGES_SHA256 in kaggle/regenerate_rag_e5.py."""
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "v20_retrieval_passages.json")
V19_COMMIT, V19_TEXT_SHA, V19_EMB_SHA, V19_ROWS = "8a6f345", "d67c47fb", "cf4c5765", 373
V20_COMMIT, V20_TEXT_SHA, V20_EMB_SHA, V20_ROWS = "efc157e", "66cd74b5", "b4cd4611", 381
EXCEPTIONS = ["council_service_levy_non_corporate_schedule_conflict_current", "council_service_levy_who_pays_threshold", "penalty_fine_tanzanian_citizen", "gn487a_msaidizi_definition", "gn487a_penalty_noncitizen"]
ENTRIES = {"gn487a_salon_exception": "gn487a_prohibited_activity_4", "paye_all_bands_sequence": "paye_bands_monthly_2025_26"}
REPRODUCTION_COSINE_MIN = 0.9999


def canonical_sha(obj):
    """sha256 of the canonical JSON of `obj` (sorted keys, no spaces, ensure_ascii False, utf-8): the same value on every platform and line-ending setting."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def v19_builder_output():
    """(texts, keys, passages) of the v19 index, produced by the builder AT 8a6f345 inside a git archive of that commit (scripts/ and docs/answer_statements/, which the builder reads)."""
    blob = subprocess.run(["git", "archive", V19_COMMIT, "scripts", "docs/answer_statements"], cwd=REPO, check=True, capture_output=True).stdout
    d = tempfile.mkdtemp(prefix="v20rp_v19_")
    tarfile.open(fileobj=io.BytesIO(blob)).extractall(d)
    code = ("import sys, json; sys.path.insert(0, 'scripts'); import precompute_rag_embeddings as p; t, k, _ = p.build_fact_texts(); "
            "print(json.dumps({'texts': t, 'keys': k, 'passages': p.embed_passages(t, k)}))")
    out = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code], cwd=d, check=True, capture_output=True, text=True, encoding="utf-8").stdout
    o = json.loads(out.strip().splitlines()[-1])
    return o["texts"], o["keys"], o["passages"]


def build():
    sys.path.insert(0, HERE)
    import precompute_rag_embeddings as P
    t19, k19, p19 = v19_builder_output()
    assert len(t19) == len(k19) == len(p19) == V19_ROWS and len(set(k19)) == V19_ROWS
    blob = subprocess.run(["git", "show", V19_COMMIT + ":kaggle/rag_facts_text.json"], cwd=REPO, check=True, capture_output=True).stdout
    assert json.loads(blob.decode("utf-8")) == t19 and hashlib.sha256(blob).hexdigest().startswith(V19_TEXT_SHA), "the v19 builder does not reproduce the frozen v19 text"
    t20, k20, _ = P.build_fact_texts()
    p20 = P.embed_passages(t20, k20)
    blob20 = subprocess.run(["git", "show", V20_COMMIT + ":kaggle/rag_facts_text.json"], cwd=REPO, check=True, capture_output=True).stdout
    assert json.loads(blob20.decode("utf-8")) == t20 and hashlib.sha256(blob20).hexdigest().startswith(V20_TEXT_SHA) and len(t20) == V20_ROWS, "the builder does not reproduce the landed v20 text"
    pos19 = {k: j for j, k in enumerate(k19)}
    rows = []
    for j, (k, t) in enumerate(zip(k20, t20)):
        if k in pos19 and k not in EXCEPTIONS:
            rows.append({"key": k, "kind": "served", "served_text": t, "passage": p19[pos19[k]], "passage_from": "v19", "ref": {"source": "v19", "row": pos19[k]}})
        else:
            rows.append({"key": k, "kind": "served", "served_text": t, "passage": p20[j], "passage_from": "v20", "ref": {"source": "v20", "row": j}})
    for ek, succ in ENTRIES.items():
        assert ek in pos19 and ek not in set(k20) and succ in set(k20)
        rows.append({"key": ek, "kind": "entry", "served_text": t20[k20.index(succ)], "passage": p19[pos19[ek]], "passage_from": "v19", "ref": {"source": "v19", "row": pos19[ek]}, "successor": succ})
    doc = {"_what": "Retrieval passages of the 383-row index (W3b run 3 design, founder-approved 2026-12-21): the exact string to embed per row and the served text it maps to. Generated by scripts/make_v20_retrieval_passages.py; "
                    "pinned by `canonical_sha256`. NOT served text: only the served_text column is ever shown to a user or the model.",
           "design": {"served_text": "the landed Swahili text (rows 0-380 = the landed v20 index, in order; the two entry rows repeat their successors' text)", "retrieval_passages": "v19 passage for every v19 key except the 5 exceptions; v20 passage for the 21 new rows and the 5 exceptions; the 2 entries use their v19 passages",
                      "exceptions_batch_21": EXCEPTIONS, "entries": ENTRIES},
           "references": {"v19": {"commit": V19_COMMIT, "text_sha256_prefix": V19_TEXT_SHA, "embeddings_sha256_prefix": V19_EMB_SHA, "rows": V19_ROWS},
                          "v20": {"commit": V20_COMMIT, "text_sha256_prefix": V20_TEXT_SHA, "embeddings_sha256_prefix": V20_EMB_SHA, "rows": V20_ROWS}},
           "reproduction_cosine_min": REPRODUCTION_COSINE_MIN,
           "counts": {"rows": len(rows), "v19_passage_rows": sum(r["passage_from"] == "v19" for r in rows), "v20_passage_rows": sum(r["passage_from"] == "v20" for r in rows), "entries": len(ENTRIES)},
           "rows": rows}
    doc["canonical_sha256"] = canonical_sha({k: v for k, v in doc.items() if k != "canonical_sha256"})
    return doc


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    doc = build()
    text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        cur = json.load(open(OUT, encoding="utf-8"))
        ok = cur == json.loads(text)
        print("committed file %s the regenerated one (canonical sha %s)" % ("MATCHES" if ok else "DIFFERS FROM", doc["canonical_sha256"]))
        return 0 if ok else 1
    open(OUT, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote %s: %s; canonical sha256 %s" % (OUT, doc["counts"], doc["canonical_sha256"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
