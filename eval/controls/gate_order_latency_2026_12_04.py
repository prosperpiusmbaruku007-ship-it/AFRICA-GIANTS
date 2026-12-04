# -*- coding: utf-8 -*-
"""LATENCY COST of moving the covers/phrase/select steps AFTER the v1 answer (founder, 2026-12-04). Only gated fact rows that ABSTAIN pay it: before, "understand + gate" ended the turn; now v1 also generates
an answer that is then discarded ("understand + v1 + gate"). A covered row paid v1 in both orders, so it is unchanged.

The OLD order is not deployed, so "before" is reconstructed from its COMPONENTS measured live on the same warm stack, N times each, per abstaining question:
    understand  = ModalCore.understand (frame prompt)            -> chike-core Qwen
    gate        = ModalCore.phrase_json (covers judge prompt)    -> chike-core Qwen
    v1          = ChikeModel.run(q)                              -> chike-inference fact answer (orchestrator + 8B generation)
    NEW (end to end) = the real handler call (live_entry.run_like_handler) on the deployed build
    before (derived) = understand + gate        after (derived) = understand + v1 + gate        measured after = NEW
Authored messages only (no participant text, no hold-out). Artifact written after EVERY call; errors recorded per row; resume re-derives every number.
    python eval/controls/gate_order_latency_2026_12_04.py [N]"""
import json
import os
import statistics
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
from chike.core_v2 import frame as F, selection as SEL  # noqa: E402
from chike.core_v2.client import ModalCore  # noqa: E402
from live_entry import run_like_handler  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 3
OUT = os.path.join(REPO, "eval", "results", "gate_order_latency_2026_12_04.json")
QS = ["cheti cha tin kimepotea nfanyeje", "nimepoteza risiti ya EFD nifanyeje", "mashine yangu ya EFD imeharibika nifanyeje", "nimepoteza cheti cha usajili wa biashara nifanyeje"]
FACTS = [("Cheti cha usajili wa TIN hutolewa na TRA baada ya kusajili mlipakodi.", 0.88), ("Ada ya kila mwaka ya BRELA ni TZS 22,000.", 0.84), ("NSSF: asilimia 10 mwajiri na asilimia 10 mfanyakazi.", 0.82)]

import modal  # noqa: E402
model = modal.Cls.from_name("chike-inference", "ChikeModel")()
core = ModalCore()
res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}


def save():
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def timed(fn):
    t0 = time.time()
    try:
        out = fn()
        return {"s": round(time.time() - t0, 3), "out": out}
    except Exception as e:  # noqa: BLE001
        return {"s": None, "error": type(e).__name__}


def arm(key, fn):
    rows = res.setdefault(key, [])
    while len(rows) < N:
        rows.append(timed(fn))
        save()


# warm every tier once so a cold start is never measured as a gate cost
core.understand(F.build_messages([], QS[0]), F.SCHEMA)
model.run.remote(QS[0])
for q in QS:
    msgs_u = F.build_messages([], q)
    cands, _ = SEL.candidates(FACTS, 0.8)
    msgs_g = SEL.build_messages(q, cands)
    arm(f"understand|{q}", lambda: core.understand(msgs_u, F.SCHEMA)[:0])
    arm(f"gate|{q}", lambda: core.phrase_json(msgs_g, SEL.SELECT_SCHEMA, 40)[:0])
    arm(f"v1|{q}", lambda: model.run.remote(q).get("path"))
    arm(f"new_end_to_end|{q}", lambda: (run_like_handler(model, q, None) or {}).get("path"))


def p50(prefix):
    xs = [r["s"] for k, rows in res.items() if k.startswith(prefix + "|") for r in rows if r.get("s") is not None]
    return round(statistics.median(xs), 2) if xs else None


per_q = {}
for q in QS:
    g = lambda p: [r["s"] for r in res.get(f"{p}|{q}", []) if r.get("s") is not None]
    if all(g(p) for p in ("understand", "gate", "v1", "new_end_to_end")):
        u, ga, v, n = (statistics.median(g(p)) for p in ("understand", "gate", "v1", "new_end_to_end"))
        per_q[q] = {"understand": round(u, 2), "gate": round(ga, 2), "v1": round(v, 2), "before_derived": round(u + ga, 2), "after_derived": round(u + v + ga, 2), "after_measured": round(n, 2)}
paths = sorted({str(r.get("out")) for k, rows in res.items() if k.startswith("new_end_to_end|") for r in rows})
summary = {"N_per_arm": N, "p50_understand": p50("understand"), "p50_gate": p50("gate"), "p50_v1": p50("v1"), "p50_new_end_to_end": p50("new_end_to_end"),
           "p50_before_derived": round(statistics.median(x["before_derived"] for x in per_q.values()), 2) if per_q else None,
           "p50_after_derived": round(statistics.median(x["after_derived"] for x in per_q.values()), 2) if per_q else None,
           "new_paths_seen": paths, "per_question": per_q}
res["_summary"] = summary
save()
print(json.dumps(summary, ensure_ascii=False, indent=1))
