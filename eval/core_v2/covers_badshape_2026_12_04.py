# -*- coding: utf-8 -*-
"""THE COVERS GATE'S `bad_shape` ON THE 62 FACT-PATH TURNS, BEFORE AND AFTER THE PARSE FIX (founder, 2026-12-04). Committed BEFORE either arm runs (R18).

On a bad-shape judgement `selection.run` returns kind "fallback"; the pipeline ignores a fallback, so v1's answer ships UNCHANGED: the gate FAILS OPEN and its protection is simply absent for that turn. 18 of the 62 turns
did this on 2026-12-04. This harness asks the same 62 turns (the questions of eval/results/covers_on_fact_rows_2026_12_04.json) LIVE through the handler's own entry point (cards OFF) and stores, per turn, the whole gate
diagnostic INCLUDING the raw judge output (the diag's own 120-char `raw`, which holds no participant text) so the exact failing shapes are on the record, then the reply v2 sent.

    python eval/core_v2/covers_badshape_2026_12_04.py before   ->  eval/results/covers_badshape_before_2026_12_04.json
    python eval/core_v2/covers_badshape_2026_12_04.py after    ->  eval/results/covers_badshape_after_2026_12_04.json   (run only after the fix is deployed)
Written after EVERY row and resumed on restart (R16); verdicts are re-derived, never stored."""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
import live_entry  # noqa: E402

SRC = os.path.join(REPO, "eval", "results", "covers_on_fact_rows_2026_12_04.json")


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "before"
    assert tag in ("before", "after")
    out_path = os.path.join(REPO, "eval", "results", f"covers_badshape_{tag}_2026_12_04.json")
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    turns = [(r["id"], r["u"]) for r in json.load(open(SRC, encoding="utf-8"))["rows"].values()]
    assert len(turns) == 62, len(turns)
    art = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {"rows": {}}
    for cid, u in turns:
        key = f"{cid}|{u}"
        if key in art["rows"] and art["rows"][key].get("error") is None and art["rows"][key].get("path") is not None:
            continue
        t0 = time.time()
        try:
            o = live_entry.run_like_handler(model, u, None, cards=False)
            ph = (o.get("v2") or {}).get("phrase") or {}
            art["rows"][key] = {"id": cid, "u": u, "path": o.get("path"), "reply": o.get("reply"), "model_calls": o.get("model_calls"), "why": ph.get("why"), "raw": ph.get("raw"), "n_cands": ph.get("n_cands"),
                                "best_score": ph.get("best_score"), "covers": ph.get("covers"), "picks": ph.get("picks"), "facts": o.get("facts"), "secs": round(time.time() - t0, 1), "error": None}
        except Exception as e:                                       # noqa: BLE001  one row lost, never the run
            art["rows"][key] = {"id": cid, "u": u, "path": None, "error": repr(e)[:160]}
        art["generated"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        json.dump(art, open(out_path + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(out_path + ".tmp", out_path)
        print(f"  {len(art['rows'])}/62", flush=True)
    rows = list(art["rows"].values())
    from collections import Counter
    print(tag, "gate reasons:", Counter(r.get("why") for r in rows if r.get("error") is None))
    print(tag, "paths:", Counter(r.get("path") for r in rows if r.get("error") is None), "errors:", sum(1 for r in rows if r.get("error")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
