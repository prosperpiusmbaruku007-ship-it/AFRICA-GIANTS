# -*- coding: utf-8 -*-
"""LIVE CALIBRATION of the card step (2026-12-04). Committed BEFORE its result is read (R18).

Asks each of the 100 authored calibration probes through the HANDLER'S OWN ENTRY POINT (`live_entry.run_like_handler`, cards ON) against the deployed inference, whose card constants are in their CALIBRATION
PHASE (floor 0.84, margin 0.0: the judge sees every probe above the floor). The artifact is written after EVERY row and resumed on restart (R16): a dropped link costs a row, never the run. Per row it stores the
path, the reply, the card diag (top / second card and score, the judge's verdict, the reason it fell through) and the wall time. VERDICTS ARE NOT STORED, they are re-derived on every run.

THE RULE FOR CHOOSING THE MARGIN, FIXED BEFORE THE RESULT IS READ (R22/R33): among the grid margins {0.0, 0.01, 0.02, 0.03}, take the SMALLEST margin at which every card actually served on these calibration probes is
adjudicated, by reading it, to be a CORRECT answer to the question asked (a card other than the probe's target counts as correct only if it states what was asked). The popular alternative, picking the margin that
maximises the served count, is not allowed. These probes are authored by the builder (a lower bound); the measured populations are not read here and the hold-out is never used.

    python eval/core_v2/cards_live_calibration_2026_12_04.py     ->  eval/results/cards_live_calibration_2026_12_04.json"""
import io
import json
import os
import sys
import time

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
import live_entry  # noqa: E402

PROBES = os.path.join(REPO, "eval", "core_v2", "cards_calibration_probes_2026_12_04.jsonl")
OUT = os.path.join(REPO, "eval", "results", "cards_live_calibration_2026_12_04.json")
MARGINS = [0.0, 0.01, 0.02, 0.03]


def save(rows):
    json.dump({"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": list(rows.values())}, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def derive(row, margin):
    """(reached_judge, judge_yes, served_at_margin). Pure function of the stored data; never stored."""
    card = ((row.get("v2") or {}).get("card")) or {}
    judge = card.get("judge")
    top, second = card.get("top"), card.get("second")
    gap = None if not top else round(top[1] - (second[1] if second else 0.0), 4)
    reached = judge is not None
    yes = bool(judge and judge.get("covers") and judge.get("picks") == [1])
    served_row = str(row.get("path") or "").startswith("fact:v2:card:")
    return reached, yes, (served_row and gap is not None and gap >= margin), gap


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    probes = [json.loads(l) for l in io.open(PROBES, encoding="utf-8") if l.strip()]
    rows = {}
    if os.path.exists(OUT):
        rows = {r["id"]: r for r in json.load(io.open(OUT, encoding="utf-8"))["rows"]}
    for p in probes:
        if p["id"] in rows and rows[p["id"]].get("error") is None and rows[p["id"]].get("path") is not None:
            continue
        t0 = time.time()
        try:
            out = live_entry.run_like_handler(model, p["q"], None, cards=True)
            rec = {**p, "path": out.get("path"), "reply": out.get("reply"), "model_calls": out.get("model_calls"), "card": out.get("card"), "v2": {"card": (out.get("v2") or {}).get("card"), "policy": (out.get("v2") or {}).get("policy")},
                   "secs": round(time.time() - t0, 1), "error": None}
        except Exception as e:                                       # noqa: BLE001  one row lost, never the run
            rec = {**p, "path": None, "reply": None, "error": repr(e)[:200], "secs": round(time.time() - t0, 1)}
        rows[p["id"]] = rec
        save(rows)
    errs = [r for r in rows.values() if r.get("error")]
    print(f"{len(rows)} rows, {len(errs)} errors")
    print("margin | served | of which target card | served for a near-miss/off-topic probe | in-card recall")
    for m in MARGINS:
        served = [r for r in rows.values() if derive(r, m)[2]]
        tgt = [r for r in served if r["kind"] == "in_card" and r["card"] in r["ok"]]
        nm = [r for r in served if r["kind"] != "in_card"]
        print(f"{m:5.2f} | {len(served):3d} | {len(tgt):3d} | {len(nm):2d} | {len(tgt)}/{sum(r['kind'] == 'in_card' for r in rows.values())}")
    print("\nEVERY card actually served at margin 0.0 (READ each; the margin rule needs a verdict per row):")
    for r in sorted(rows.values(), key=lambda r: r["id"]):
        if derive(r, 0.0)[2]:
            _re, _y, _s, gap = derive(r, 0.0)
            print(f"\n[{r['id']} {r['kind']} gap={gap}] target/ok={r['ok']} served={r['card']}\n   Q: {r['q']}\n   R: {(r['reply'] or '')[:300]}")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
