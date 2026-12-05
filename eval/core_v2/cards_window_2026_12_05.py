# -*- coding: utf-8 -*-
"""THE ASK-TYPE CARD PATH, MEASURED IN ONE GPU WINDOW (founder, 2026-12-05; R46 estimate ~$2 approved). Committed BEFORE it runs (R18).

WHAT RUNS WHERE. The understanding frame (topic, ask_type) comes from the REAL Qwen on the deployed `chike-core` (the frame schema and prompt are CLIENT-SIDE code, `chike/core_v2/frame.py`, so the working-tree frame is
what is measured; chike-core itself is unchanged by this commit). Everything else is the REAL pipeline in-process: `chike.core_v2.pipeline.handle` with `cards_enabled=True`, the real Orchestrator for routing / is_fact /
n_parts / guard_text, and the SAME e5 model and 'query: ' / 'passage: ' prefixes as `ChikeModel.card_scores` (local CPU weights). No chike-inference call is made, so the only GPU is chike-core (one L4).
A live confirmation through the deployed handler entry point is a separate, later step (after the deploy).

POPULATIONS (never the hold-out, R22: each is named with why it is where the decision applies):
  probes   the 100 authored calibration probes (eval/core_v2/cards_calibration_probes_2026_12_04.jsonl): 63 in-card, 25 near-miss, 12 off-topic. Used for ask_type accuracy against GOLD LABELS written by the builder
           (eval/core_v2/cards_ask_gold_2026_12_05.jsonl, committed before this runs; one labeller, `amb:true` marks the judgement calls) and for the card path.
  named    the founder's five must-include probes plus two two-part / typo variants of them.
Per row, stored: the frame's topic and ask_type, the card diag (top, second, every gate), the path, the reply, the wall time. VERDICTS ARE NOT STORED, they are re-derived every run (R16). Written after EVERY row and
resumed on restart; measurements are carried forward, never conclusions.

    python eval/core_v2/cards_window_2026_12_05.py   ->  eval/results/cards_window_2026_12_05.json"""
import io
import json
import os
import sys
import time

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
HERE = os.path.join(REPO, "eval", "core_v2")
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

OUT = os.path.join(REPO, "eval", "results", "cards_window_2026_12_05.json")
PROBES = os.path.join(HERE, "cards_calibration_probes_2026_12_04.jsonl")

NAMED = [
    ("named_wcf_who", "W.C.F inalipwa na nani?", "card_011"),
    ("named_sdl_when", "SDL inalipwa tarehe ngapi?", None),
    ("named_mining_wage", "kima cha chini cha mshahara sekta ya madini ni kiasi gani?", "card_018"),
    ("named_tin_two_part", "Nitapataje TIN? Nianze lini kuomba?", "card_020"),
    ("named_vat_professional", "nisajili VAT? mimi ni mshauri", None),
    ("named_tin_one_part", "Nianze lini kuomba TIN?", "card_020"),
    ("named_wcf_who_dotted_typo", "W.C.F inalipiwa na nani?", "card_011"),
]


def load_rows():
    if os.path.exists(OUT):
        return {r["id"]: r for r in json.load(io.open(OUT, encoding="utf-8"))["rows"]}
    return {}


def save(rows, meta):
    tmp = OUT + ".tmp"
    json.dump({"meta": meta, "rows": list(rows.values())}, io.open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import numpy as np
    import modal
    from sentence_transformers import SentenceTransformer
    import cp4_run as CP
    from chike.core_v2 import cards as CARDS, pipeline as P

    inst = modal.Cls.from_name("chike-core", "CoreQwen")()
    core = CP.BatchingCore(inst, max_batch=24)
    e5 = SentenceTransformer("intfloat/multilingual-e5-base")
    emb_cache = {}

    class Answerer(CP.Ans):
        def is_fact(self, q):
            o = self.orch
            try:
                return bool(o.classify(q)) and all(sq.kind == "fact" for sq in (o.route(p) for p in o.decompose(q)))
            except Exception:                                        # noqa: BLE001
                return False

        def n_parts(self, q):
            return len(self.orch.decompose(q))

        def guard_text(self, q, text, facts):
            return self.orch.guard_text(q, text, facts)

        def card_scores(self, question, items):
            qv = e5.encode([f"query: {question}"])[0]
            qv = qv / (np.linalg.norm(qv) + 1e-10)
            out = []
            for cid, text in items:
                if text not in emb_cache:
                    e = e5.encode([f"passage: {text}"])[0]
                    emb_cache[text] = e / (np.linalg.norm(e) + 1e-10)
                out.append((str(cid), float(np.dot(emb_cache[text], qv))))
            return sorted(out, key=lambda x: -x[1])

    ans = Answerer()
    items = [json.loads(l) for l in io.open(PROBES, encoding="utf-8") if l.strip()]
    items += [{"id": i, "q": q, "kind": "named", "expect_card": c} for i, q, c in NAMED]
    rows = load_rows()
    meta = {"harness": "eval/core_v2/cards_window_2026_12_05.py", "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "margin": CARDS.MARGIN, "floor": CARDS.MIN_SCORE,
            "frame_prompt_sha": __import__("hashlib").sha256((json.dumps(__import__("chike.core_v2.frame", fromlist=["x"]).SCHEMA, sort_keys=True)).encode()).hexdigest()[:12]}
    for it in items:
        if it["id"] in rows and rows[it["id"]].get("error") is None and rows[it["id"]].get("path") is not None:
            continue
        t0 = time.time()
        try:
            res = P.handle(it["q"], None, core=core, answerer=ans, now=time.time(), cards_enabled=True, covers_enabled=False)
            fr = res.get("frame") or {}
            rec = {**it, "path": res.get("path"), "reply": res.get("reply"), "card": res.get("card"), "model_calls": res.get("model_calls"),
                   "frame": {"topic": fr.get("topic"), "task": fr.get("task"), "ask_type": fr.get("ask_type"), "confidence": fr.get("confidence")},
                   "card_diag": ((res.get("v2") or {}).get("card")), "action": res.get("action"), "secs": round(time.time() - t0, 1), "error": None}
        except Exception as e:                                       # noqa: BLE001  one row lost, never the run
            rec = {**it, "path": None, "reply": None, "error": repr(e)[:200], "secs": round(time.time() - t0, 1)}
        rows[it["id"]] = rec
        save(rows, meta)
    errs = [r for r in rows.values() if r.get("error")]
    print(f"{len(rows)} rows, {len(errs)} errors, core understand calls {core.calls}")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
