# -*- coding: utf-8 -*-
"""CALIBRATION of the card step's two embedding knobs (MIN_SCORE, MARGIN), 2026-12-04. Committed BEFORE its result is read (R18).

Scores every authored probe (eval/core_v2/cards_calibration_probes_2026_12_04.jsonl) against the 21 SERVED cards with the SAME model, 'query: '/'passage: ' prefixes and normalised cosine as
`ChikeModel.card_scores`, then tabulates a grid of (MIN_SCORE, MARGIN). Raw scores are written to the artifact so the choice is auditable.

WHAT THIS CAN AND CANNOT DECIDE (R21/R22/R33). The probes were authored by the person who built the step: a LOWER BOUND on what a stranger types. This stage only bounds what reaches the JUDGE; embedding
similarity cannot separate "SDL inalipwa tarehe ngapi?" from the SDL-rate card (same words, different fact): that is the judge's and the deterministic coverage's job, measured separately and live. So the knobs
are chosen to keep OFF-TOPIC and CROSS-TOPIC probes away from the judge and to break sibling ties, never to certify a card match. The measured populations (suite v2, K_live, the 62 covers-ON turns) are NOT
read here and the hold-out is never used.

    python eval/core_v2/cards_calibrate_2026_12_04.py      ->  eval/results/cards_calibration_2026_12_04.json"""
import io
import json
import os
import sys

import numpy as np

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
PROBES = os.path.join(REPO, "eval", "core_v2", "cards_calibration_probes_2026_12_04.jsonl")
OUT = os.path.join(REPO, "eval", "results", "cards_calibration_2026_12_04.json")
TS = [round(0.70 + 0.01 * i, 2) for i in range(0, 25)]
MS = [0.0, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from sentence_transformers import SentenceTransformer
    cards = json.load(io.open(os.path.join(REPO, "chike", "core_v2", "cards_served.json"), encoding="utf-8"))["cards"]
    probes = [json.loads(l) for l in io.open(PROBES, encoding="utf-8") if l.strip()]
    assert len(cards) >= 21 and len(probes) == 100, (len(cards), len(probes))
    model = SentenceTransformer("intfloat/multilingual-e5-base")

    def norm(v):
        return v / (np.linalg.norm(v) + 1e-10)
    cemb = [norm(model.encode([f"passage: {c['text_sw']}"])[0]) for c in cards]
    rows = []
    for p in probes:
        q = norm(model.encode([f"query: {p['q']}"])[0])
        sc = sorted(((c["id"], float(np.dot(e, q))) for c, e in zip(cards, cemb)), key=lambda x: -x[1])
        rows.append({**p, "top": sc[0][0], "top_score": round(sc[0][1], 4), "second": sc[1][0], "second_score": round(sc[1][1], 4), "gap": round(sc[0][1] - sc[1][1], 4)})

    def passes(r, t, m):
        return r["top_score"] >= t and r["gap"] >= m

    table = []
    for t in TS:
        for m in MS:
            reach = [r for r in rows if passes(r, t, m)]
            in_c = [r for r in rows if r["kind"] == "in_card"]
            reach_in = [r for r in reach if r["kind"] == "in_card"]
            rcorrect = [r for r in reach_in if r["top"] in r["ok"]]
            rmis = [r for r in reach_in if r["top"] not in r["ok"]]
            off_reach = [r for r in reach if r["kind"] == "off_topic"]
            nm_reach = [r for r in reach if r["kind"] == "near_miss"]
            # a near-miss reaching the judge with a top card that is NOT an allowed outcome is the judge's burden; counted, not decided here
            nm_burden = [r for r in nm_reach if r["top"] not in r["ok"]]
            table.append({"t": t, "m": m, "in_card_total": len(in_c), "in_card_reach_judge": len(reach_in), "in_card_reach_correct_card": len(rcorrect), "in_card_reach_WRONG_card": len(rmis),
                          "off_topic_reach_judge": len(off_reach), "near_miss_reach_judge": len(nm_reach), "near_miss_judge_burden": len(nm_burden)})
    json.dump({"rows": rows, "grid": table, "n_cards": len(cards)}, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def avg(kind, key):
        v = [r[key] for r in rows if r["kind"] == kind]
        return round(float(np.mean(v)), 4), round(min(v), 4), round(max(v), 4)
    print("top score  mean/min/max   in_card:", avg("in_card", "top_score"), " near_miss:", avg("near_miss", "top_score"), " off_topic:", avg("off_topic", "top_score"))
    print("gap        mean/min/max   in_card:", avg("in_card", "gap"), " near_miss:", avg("near_miss", "gap"), " off_topic:", avg("off_topic", "gap"))
    wrong = [r for r in rows if r["kind"] == "in_card" and r["top"] not in r["ok"]]
    print(f"in-card probes whose TOP-1 card is not the target at all (before any threshold): {len(wrong)} of {sum(r['kind'] == 'in_card' for r in rows)}")
    for r in wrong:
        print(f"    {r['id']} target={r['target']} top={r['top']}({r['top_score']}) second={r['second']}({r['second_score']}) gap={r['gap']} | {r['q']}")
    print("\n  T     M   | in-card reach (correct/wrong) of 63 | off-topic reach /12 | near-miss reach /25 (burden)")
    for g in table:
        if g["m"] in (0.0, 0.01, 0.02, 0.03) and g["t"] in (0.74, 0.76, 0.78, 0.80, 0.82, 0.84, 0.86):
            print(f"  {g['t']:.2f}  {g['m']:.3f} | {g['in_card_reach_judge']:2d} ({g['in_card_reach_correct_card']:2d}/{g['in_card_reach_WRONG_card']:d}) | {g['off_topic_reach_judge']:2d} | {g['near_miss_reach_judge']:2d} ({g['near_miss_judge_burden']:2d})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
