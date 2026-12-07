# -*- coding: utf-8 -*-
"""Step zero (CLAUDE.md R15): MEASURE row 57's rank before re-wording it. The 2026-12-08 dry run found the committed 'EFD threshold' guard (eval_347's question: 'Kizingiti cha kuanza kutumia EFD ni mauzo ya TZS 200,000,000,
sivyo?') has row 57 OUTSIDE the top 3 on the prospective index although it was rank 1 on the deployed one. This script swaps candidate texts into row 57 (one-row swap on the production builder's output) and reports the rank
of row 57 and of row 58 for the guard's query and the sibling phrasings. Varies LENGTH and lead only; the content (VAT always; 11,000,000 or more; listed groups; leftover-group manual receipt) is fixed.
    python eval/index_quality/measure_row57_candidates_2026_12_08.py  ->  eval/results/measure_row57_candidates_2026_12_08.json   (offline, CPU)"""
import json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO); sys.path.insert(0, os.path.join(REPO, "scripts"))
import precompute_rag_embeddings as P

W = "Wengine (si VAT, si sekta wala eneo lililoorodheshwa, mauzo chini ya TZS 11,000,000): risiti ya mkono yenye nakala. "
CANDS = {
    "A_current": None,
    "B_short_lists": "Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesajiliwa VAT anatumia EFD bila kujali kiasi. TRA pia imeorodhesha sekta teule (vipuri, vituo vya mafuta, maduka ya dawa, baa na migahawa, n.k.) na maeneo ya kati. " + W + "Mwongozo wa TRA.",
    "C_shortest": "Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa, vituo vya mafuta na vipuri. Wengine: risiti ya mkono yenye nakala.",
    "E_no_sector_list": "Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha sekta teule na maeneo ya kati. Wengine: risiti ya mkono yenye nakala.",
    "F_two_sectors": "Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi; aliyesajiliwa VAT bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.",
    "G_ask_led": "Kizingiti cha EFD ni kiasi gani? Asiyesajiliwa VAT: mauzo ya mwaka TZS 11,000,000 au zaidi; aliyesajiliwa VAT: bila kujali kiasi; TRA pia imeorodhesha maduka ya dawa, baa na migahawa. Wengine: risiti ya mkono yenye nakala.",
    "D_no_leftover": "Kizingiti cha kuanza kutumia mashine ya EFD: asiyesajiliwa VAT anatumia EFD mauzo yake ya mwaka yakiwa TZS 11,000,000 au zaidi. Aliyesajiliwa VAT anatumia EFD bila kujali kiasi. TRA pia imeorodhesha sekta teule (vipuri, vituo vya mafuta, maduka ya dawa, baa na migahawa, n.k.) na maeneo ya kati. Mwongozo wa TRA.",
}
QUERIES = {
    "eval_347 guard (200M, sivyo)": "query: Kizingiti cha kuanza kutumia EFD ni mauzo ya TZS 200,000,000, sivyo?",
    "15M non-VAT": "query: mauzo yangu ya mwaka ni milioni 15 na sijasajili VAT, nahitaji mashine ya EFD?",
    "threshold phrasing": "query: EFD inaanza kunihusu mauzo yakifika kiasi gani kwa mwaka?",
    "leftover 1": "query: sina VAT, duka langu si la sekta iliyoorodheshwa na mauzo ni chini ya milioni 11, natoa risiti gani?",
    "leftover 2": "query: mauzo yangu ni chini ya milioni 11 na sina VAT, ninahitaji mashine ya EFD au risiti ya mkono?",
}


def main():
    texts, keys, _ = P.build_fact_texts()
    i57, i58 = keys.index("efd_threshold_tzs_11m"), keys.index("efd_not_every_business")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(P.EMBED_MODEL)
    enc = lambda xs: (lambda e: e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-10))(model.encode(xs, batch_size=16, show_progress_bar=False, convert_to_numpy=True))
    emb = enc([f"passage: {t}" for t in texts])
    qe = enc(list(QUERIES.values()))
    out = {}
    for name, cand in CANDS.items():
        t = texts[i57] if cand is None else cand
        e = emb.copy(); e[i57] = enc([f"passage: {t}"])[0]
        rows = {}
        for (qn, _), q in zip(QUERIES.items(), qe):
            order = list(np.argsort(e @ q)[::-1])
            rows[qn] = {"rank_57": order.index(i57) + 1, "rank_58": order.index(i58) + 1}
        out[name] = {"chars": len(t), "ranks": rows, "contains_maduka_ya_dawa": "maduka ya dawa" in t}
        print(name, len(t), {k: (v["rank_57"], v["rank_58"]) for k, v in rows.items()})
    json.dump(out, open(os.path.join(REPO, "eval", "results", "measure_row57_candidates_2026_12_08.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
