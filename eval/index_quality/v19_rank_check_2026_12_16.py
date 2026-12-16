# -*- coding: utf-8 -*-
"""v19 index regen, R15 rank check before / after PER ROW (founder, 2026-12-16): all approved batches (119 new rows) + the batch-8 aliases (117 old rows) + each new row's own aliases.

    python eval/index_quality/v19_rank_check_2026_12_16.py [--out eval/index_quality/v19_rank_check_2026_12_16.json] [--write-reverts]

No eval row, sealed item, probe of a sealed set or hold-out is read. The query sets are authored from the index itself:
  Q_LEAD  for every OLD row whose served text opens with a question: that question (the ask-aligned lead the row was written to answer). Rank BEFORE = the 254-row index without aliases; AFTER = the 373-row index with aliases.
          A row whose rank falls is reported with the new row (if any) that now outranks it; a fall that is caused by the row's OWN alias suffix is reverted (alias reverts only: a new row is never dropped here).
  Q_LOO   leave-one-out over each row's aliases: query = alias j, the row's embedded copy = text + the OTHER aliases; compared with the row embedded with NO alias text. Rank by rank, so an alias is never judged on a query it was written into.
          Reported for every row (generalisation of the aliases). It decides a revert ONLY for a row that has no query of its own (Q_LEAD / Q_NEW).
  REVERT RULE (R15, "revert any row whose rank falls"): a row's aliases are reverted when, in the AFTER index with only THAT row toggled, its own query set (its lead question, or its batch probes) ranks it WORSE with its aliases than without
          (mean rank, strictly), or, for a row with no query of its own, when its LOO mean rank is worse with the other aliases than with none. Listed in scripts/v19_alias_reverts.json, which `embed_suffix` reads, so a Kaggle regen reproduces this build.
  Q_NEW   for every NEW row, the batch-local probe(s) authored from its statement (docs/answer_statements/v19_batch_0*_probes.json): rank in the AFTER index.
Same embedder as production (intfloat/multilingual-e5-base, 'query: ' / 'passage: ' prefixes, cosine). Reports the index size and the sha256 of the served texts and of the embeddings.
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
PROBES = ["v19_batch_01_probes.json", "v19_batch_02_probes.json", "v19_batch_02b_probes.json", "v19_batch_03_probes.json", "v19_batch_04_probes.json", "v19_batch_05_probes.json", "v19_batch_06_probes.json"]


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "v19_rank_check_2026_12_16.json"))
    ap.add_argument("--write-reverts", action="store_true")
    a = ap.parse_args(argv)
    import numpy as np
    import precompute_rag_embeddings as P
    from sentence_transformers import SentenceTransformer
    texts, keys, _dropped = P.build_fact_texts()
    new_keys = set(P._V19_ROWS)
    old_idx = [i for i, k in enumerate(keys) if k not in new_keys]
    new_idx = [i for i, k in enumerate(keys) if k in new_keys]
    assert len(old_idx) == 254 and len(new_idx) == 119 and old_idx == list(range(254)), (len(old_idx), len(new_idx))
    model = SentenceTransformer(P.EMBED_MODEL)
    enc = lambda xs: (lambda e: e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-10))(np.array(model.encode(xs, show_progress_bar=False, batch_size=16)))
    PP, QP = P.E5_PASSAGE_PREFIX, "query: "
    suffix = {k: P.embed_suffix(k) for k in keys}
    passages_plain = [PP + t for t in texts]
    passages_full = [PP + t + suffix[k] for t, k in zip(texts, keys)]
    E_plain = enc(passages_plain)
    E_full = enc(passages_full)
    sims_rank = lambda E, q, row: int(1 + np.sum(E @ q > (E[row] @ q) + 1e-6))      # strictly better scores; ties share the better rank

    # ---------------- the BEFORE index is the 254 old rows without aliases
    E_before = E_plain[old_idx]
    # ---------------- Q_LEAD
    lead = {}
    for i in old_idx:
        m = re.search(r"\?", texts[i][:220])
        if m:
            lead[i] = texts[i][:m.end()]
    ql = enc([QP + q for q in lead.values()])
    lead_rows = []
    for (i, q), qv in zip(lead.items(), ql):
        rb, ra = sims_rank(E_before, qv, i), sims_rank(E_full, qv, i)
        top = int(np.argmax(E_full @ qv))
        lead_rows.append({"row": i, "key": keys[i], "q": q[:140], "rank_before": rb, "rank_after": ra, "top_after_key": keys[top], "top_after_is_new": keys[top] in new_keys})
    # ---------------- Q_LOO (old alias rows and new rows)
    alias_rows = [i for i, k in enumerate(keys) if suffix[k]]
    loo = []
    for i in alias_rows:
        k = keys[i]
        al = P._V19_ALIASES[k]
        # the index for this row's test: every OTHER row as in the AFTER index
        ranks_with, ranks_without = [], []
        variants = []
        for j in range(len(al)):
            others = al[:j] + al[j + 1:]
            variants.append(PP + texts[i] + ((" Maneno ya kawaida ya swali: " + "; ".join(others) + ".") if others else ""))
        EV = enc(variants)
        QV = enc([QP + x for x in al])
        for j in range(len(al)):
            E_w = E_full.copy(); E_w[i] = EV[j]
            E_wo = E_full.copy(); E_wo[i] = E_plain[i]
            ranks_with.append(sims_rank(E_w, QV[j], i)); ranks_without.append(sims_rank(E_wo, QV[j], i))
        loo.append({"row": i, "key": k, "new": k in new_keys, "n_aliases": len(al), "mean_rank_with_other_aliases": round(sum(ranks_with) / len(al), 3), "mean_rank_without_aliases": round(sum(ranks_without) / len(al), 3),
                    "ranks_with": ranks_with, "ranks_without": ranks_without})
    # ---------------- Q_NEW
    probes = {}
    for fn in PROBES:
        for k, qs in json.load(io.open(os.path.join(REPO, "docs", "answer_statements", fn), encoding="utf-8"))["probes"].items():
            probes[k] = qs
    assert set(probes) == new_keys, (sorted(new_keys - set(probes))[:5], sorted(set(probes) - new_keys)[:5])
    own_q = {}
    for i, q in lead.items():
        own_q.setdefault(i, []).append(q)
    for k, qs in probes.items():
        own_q.setdefault(keys.index(k), []).extend(qs)
    reverts, own_detail = [], []
    loo_by = {r["row"]: r for r in loo}
    for i in alias_rows:
        k = keys[i]
        if i in own_q:
            QV = enc([QP + x for x in own_q[i]])
            E_wo = E_full.copy(); E_wo[i] = E_plain[i]
            rw = [sims_rank(E_full, QV[j], i) for j in range(len(QV))]
            rwo = [sims_rank(E_wo, QV[j], i) for j in range(len(QV))]
            worse = sum(rw) / len(rw) > sum(rwo) / len(rwo)
            own_detail.append({"row": i, "key": k, "basis": "own_queries", "n": len(QV), "mean_with": round(sum(rw) / len(rw), 3), "mean_without": round(sum(rwo) / len(rwo), 3), "revert": worse})
        else:
            r = loo_by[i]
            worse = r["mean_rank_with_other_aliases"] > r["mean_rank_without_aliases"]
            own_detail.append({"row": i, "key": k, "basis": "loo", "n": r["n_aliases"], "mean_with": r["mean_rank_with_other_aliases"], "mean_without": r["mean_rank_without_aliases"], "revert": worse})
        if worse:
            reverts.append(k)
    reverts = sorted(reverts)
    # FINAL index: aliases reverted for the rows the LOO says they hurt
    passages_final = [PP + t + ("" if k in reverts else suffix[k]) for t, k in zip(texts, keys)]
    E_final = enc(passages_final)
    new_rows = []
    for k, qs in probes.items():
        i = keys.index(k)
        for q in qs:
            qv = enc([QP + q])[0]
            top3 = list(np.argsort(-(E_final @ qv))[:3])
            new_rows.append({"row": i, "key": k, "q": q, "rank_final": sims_rank(E_final, qv, i), "rank_full_aliases": sims_rank(E_full, qv, i), "rank_no_aliases": sims_rank(E_plain, qv, i), "top3": [keys[t] for t in top3]})
    lead_final = []
    for (i, q), qv in zip(lead.items(), ql):
        lead_final.append(sims_rank(E_final, qv, i))
    for r, rf in zip(lead_rows, lead_final):
        r["rank_final"] = rf
    fell = [r for r in lead_rows if r["rank_final"] > r["rank_before"]]
    rep = {"_what": "v19 R15 rank check (see the script docstring). BEFORE = 254 old rows, no aliases; AFTER = 373 rows with all aliases; FINAL = 373 rows with the alias reverts applied.",
           "n_rows_before": len(old_idx), "n_rows_after": len(keys), "n_new": len(new_idx), "n_old_with_aliases": sum(1 for i in old_idx if suffix[keys[i]]), "n_new_with_aliases": sum(1 for i in new_idx if suffix[keys[i]]),
           "served_texts_sha256": hashlib.sha256(json.dumps(texts, ensure_ascii=False, indent=2).encode("utf-8")).hexdigest(),
           "lead": {"n": len(lead_rows), "rank1_before": sum(1 for r in lead_rows if r["rank_before"] == 1), "rank1_after": sum(1 for r in lead_rows if r["rank_after"] == 1), "rank1_final": sum(1 for r in lead_rows if r["rank_final"] == 1),
                    "fell_after": sum(1 for r in lead_rows if r["rank_after"] > r["rank_before"]), "fell_final": len(fell), "rows_fell_final": fell},
           "revert_rule_detail": own_detail, "loo": {"rows": len(loo), "alias_reverts": reverts, "mean_with": round(sum(r["mean_rank_with_other_aliases"] for r in loo) / len(loo), 3), "mean_without": round(sum(r["mean_rank_without_aliases"] for r in loo) / len(loo), 3),
                   "rows_where_aliases_help": sum(1 for r in loo if r["mean_rank_with_other_aliases"] < r["mean_rank_without_aliases"]), "detail": loo},
           "new_rows": {"n_probes": len(new_rows), "rank1": sum(1 for r in new_rows if r["rank_final"] == 1), "top3": sum(1 for r in new_rows if r["rank_final"] <= 3), "not_top3": [r for r in new_rows if r["rank_final"] > 3], "detail": new_rows},
           "lead_detail": lead_rows}
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
        f.write("\n")
    if a.write_reverts:
        with io.open(os.path.join(REPO, "scripts", "v19_alias_reverts.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"_what": "rows whose retrieval-only aliases HURT their own leave-one-out rank (mean rank with the other aliases worse than with none); embed_suffix returns '' for them. Written by eval/index_quality/v19_rank_check_2026_12_16.py",
                       "reverted": reverts}, f, ensure_ascii=False, indent=1)
            f.write("\n")
    print(json.dumps({k: rep[k] for k in ("n_rows_before", "n_rows_after", "n_new", "n_old_with_aliases", "n_new_with_aliases", "served_texts_sha256")}, indent=1))
    print("LEAD", {k: rep["lead"][k] for k in ("n", "rank1_before", "rank1_after", "rank1_final", "fell_after", "fell_final")})
    print("LOO", {k: rep["loo"][k] for k in ("rows", "mean_with", "mean_without", "rows_where_aliases_help")}, "reverts:", len(reverts), reverts)
    print("NEW", {k: rep["new_rows"][k] for k in ("n_probes", "rank1", "top3")})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
