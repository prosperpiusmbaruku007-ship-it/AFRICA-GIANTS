# -*- coding: utf-8 -*-
"""Rank of the row that SHOULD answer, for the three stage-2 index-gap families, in (A) the SERVED index (kaggle/rag_embeddings.npy, 184 rows) and (B) the prospective held-package index (precompute.build_fact_texts, embedded here with the regen's embedder). Two phrasings per family plus the gate questions.
Target rows are located by KEY in the prospective index and by an anchor phrase in the served index (served rows carry no key). Importing this module does nothing (R40).
    python eval/index_quality/measure_gap_rows_2026_12_10.py   ->   eval/results/measure_gap_rows_2026_12_10.json"""
import importlib.util, json, os, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAMILIES = [
    {"family": "NSSF self-employed", "key": "nssf_coverage_scope", "served_anchor": None, "queries": [
        "Je, mfanyabiashara anayejitegemea (self-employed) anaweza kujiunga NSSF kwa hiari bila mwajiri?", "naweza kujiunga NSSF mwenyewe nikiwa nimejiajiri?", "mtu aliyejiajiri anahusika na NSSF?"]},
    {"family": "VAT withholding certificate", "key": "vat_withholding_certificate_timing", "served_anchor": "Cheti cha VAT ya zuio kinatolewa lini", "queries": [
        "Tofauti kati ya tarehe ya kufungua VAT return (siku ya 20) na tarehe ya certificate ya VAT withholding ni ipi?", "certificate ya VAT withholding inatolewa lini?", "Je, certificate ya VAT withholding inatakiwa ifikishwe msambazaji ifikapo siku ya 20 ya mwezi unaofuata?"]},
    {"family": "GN 487A overview", "key": "gn487a_nature", "served_anchor": "gn487a nature", "queries": [
        "GN 487A inasema nini hasa — inazuia nini kwa wageni?", "GN 487A inahusu biashara zipi?", "biashara 15 zilizokatazwa kwa wageni ni zipi?"]},
]


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel)); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


def rank_of(sc, idx):
    return int((sc > sc[idx]).sum()) + 1


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from sentence_transformers import SentenceTransformer
    P = _load("scripts/precompute_rag_embeddings.py", "precompute_rag_embeddings")
    texts, keys, _dropped = P.build_fact_texts()
    e5 = SentenceTransformer(P.EMBED_MODEL, device="cpu")
    pe = e5.encode(["passage: " + t for t in texts], batch_size=16, show_progress_bar=False, convert_to_numpy=True)
    pe = pe / (np.linalg.norm(pe, axis=1, keepdims=True) + 1e-10)
    se = np.load(os.path.join(REPO, "kaggle", "rag_embeddings.npy")); se = se / (np.linalg.norm(se, axis=1, keepdims=True) + 1e-10)
    stexts = json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8"))
    out = {"prospective_rows": len(texts), "served_rows": len(stexts), "families": []}
    for fam in FAMILIES:
        pi = keys.index(fam["key"])
        si = next((i for i, t in enumerate(stexts) if fam["served_anchor"] and fam["served_anchor"].lower() in t.lower()), None)
        rows = []
        for q in fam["queries"]:
            v = e5.encode(["query: " + q])[0]; v = v / (np.linalg.norm(v) + 1e-10)
            rows.append({"query": q, "rank_served": None if si is None else rank_of(se @ v, si), "rank_prospective": rank_of(pe @ v, pi)})
        out["families"].append({"family": fam["family"], "key": fam["key"], "prospective_row": pi, "served_row": si, "rows": rows, "text": texts[pi][:300]})
    json.dump(out, open(os.path.join(REPO, "eval", "results", "measure_gap_rows_2026_12_10.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for f in out["families"]:
        print(f["family"], "| prospective row", f["prospective_row"], "| served row", f["served_row"])
        for r in f["rows"]:
            print("   served %-5s prospective %-5s | %s" % (r["rank_served"], r["rank_prospective"], r["query"][:80]))


if __name__ == "__main__":
    main()
