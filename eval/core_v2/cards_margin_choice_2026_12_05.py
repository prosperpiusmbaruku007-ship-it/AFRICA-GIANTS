# -*- coding: utf-8 -*-
"""CHOOSING MARGIN FOR THE JUDGE-FREE CARD STEP (2026-12-05). CPU only, local e5, no GPU, no live call. Committed BEFORE its result is read (R18).

Scores each of the 100 authored calibration probes against the 21 currently served cards exactly as `ChikeModel.card_scores` does ('query: ' / 'passage: ' prefixes, normalised cosine).
RULE FIXED BEFORE READING (R22/R33): among the grid {0.0, 0.01, 0.02, 0.03} take the SMALLEST margin m such that NO in_card probe has a CONFIDENT WRONG TOP CARD, i.e. a top card outside the probe's `ok` set
with gap (top - second) >= m. If no grid value achieves that, take 0.03 and say so. The ask_type / topic / scope gates are measured in the live window; this chooses only the retrieval margin, on the
authored probes (a lower bound: the builder wrote them; the hold-out is never used).
    python eval/core_v2/cards_margin_choice_2026_12_05.py -> eval/results/cards_margin_choice_2026_12_05.json"""
import io, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
from chike.core_v2 import cards as C  # noqa: E402
GRID = [0.0, 0.01, 0.02, 0.03]


def main():
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("intfloat/multilingual-e5-base")
    cards = C.load()["cards"]
    assert len(cards) == 21
    ce = {}
    for c in cards:
        e = m.encode([f"passage: {c['text_sw']}"])[0]; ce[c["id"]] = e / (np.linalg.norm(e) + 1e-10)
    probes = [json.loads(l) for l in io.open(os.path.join(REPO, "eval", "core_v2", "cards_calibration_probes_2026_12_04.jsonl"), encoding="utf-8") if l.strip()]
    rows = []
    for p in probes:
        q = m.encode([f"query: {p['q']}"])[0]; q = q / (np.linalg.norm(q) + 1e-10)
        sc = sorted(((i, float(np.dot(e, q))) for i, e in ce.items()), key=lambda x: -x[1])
        rows.append({**p, "top": sc[0][0], "top_score": round(sc[0][1], 4), "second": sc[1][0], "second_score": round(sc[1][1], 4), "gap": round(sc[0][1] - sc[1][1], 4)})
    inc = [r for r in rows if r["kind"] == "in_card"]
    wrong = [r for r in inc if r["top"] not in r["ok"]]
    table = []
    for g in GRID:
        confident_wrong = [r["id"] for r in wrong if r["top_score"] >= C.MIN_SCORE and r["gap"] >= g]
        right_kept = [r["id"] for r in inc if r["top"] in r["ok"] and r["top_score"] >= C.MIN_SCORE and r["gap"] >= g]
        table.append({"margin": g, "confident_wrong_top": len(confident_wrong), "ids": confident_wrong, "right_top_kept": len(right_kept)})
    chosen = next((t["margin"] for t in table if t["confident_wrong_top"] == 0), 0.03)
    out = {"rule": "smallest grid margin with no in_card probe having a wrong top card at score>=floor and gap>=margin; else 0.03", "floor": C.MIN_SCORE, "in_card": len(inc), "wrong_top_rows": len(wrong),
           "table": table, "chosen": chosen, "rows": rows}
    json.dump(out, io.open(os.path.join(REPO, "eval", "results", "cards_margin_choice_2026_12_05.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))


main()
