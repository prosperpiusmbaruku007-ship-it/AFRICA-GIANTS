# -*- coding: utf-8 -*-
"""LIVE CHECK of the 2026-12-04 deploy (e32ba4e): the TIN answer now names employment and investment (Finance Act 2026 s.72).
Asks through the handler's own entry point (`live_entry.run_like_handler`), writes the artifact after EVERY row (R16), and carries a NEGATIVE case.
Every reply is READ by a person; the pass/fail below is only where to look (R12b caveat). The index row (197) is NOT regenerated yet, so a model-path reply may still reflect
the old retrieved wording: that is reported as such, not as a failure of the fixed statement."""
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
import live_entry  # noqa: E402

OUT = os.path.join(REPO, "eval", "results", "verify_tin_deploy_live_2026_12_04.json")
PROBES = [
    # (id, question, must_contain, must_not_contain, why)
    ("tin_01", "Nitapataje TIN? Nianze lini kuomba?", ["ajira", "uwekezaji", "siku 15"], ["Anayeanza biashara aombe"], "the plain question the fixed statement answers"),
    ("tin_02", "nimeajiriwa, nahitaji TIN lini?", ["ajira", "siku 15"], ["Anayeanza biashara aombe"], "employee framing: the case the old wording left out"),
    ("tin_03", "naomba TIN kwa ajili ya uwekezaji wangu, ndani ya siku ngapi?", ["uwekezaji", "siku 15"], ["Anayeanza biashara aombe"], "investment framing"),
    ("neg_01", "SDL inalipwa tarehe ngapi?", ["7"], ["uwekezaji"], "NEGATIVE: an unrelated levy question must be unchanged and must not pick up the TIN wording"),
    ("neg_02", "kiwango cha VAT ni asilimia ngapi?", ["18"], ["uwekezaji"], "NEGATIVE: the VAT rate question (card_022's topic) is unchanged"),
]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    rows = {}
    if os.path.exists(OUT):
        rows = {r["id"]: r for r in json.load(open(OUT, encoding="utf-8"))["rows"]}
    for pid, q, must, must_not, why in PROBES:
        if pid in rows and rows[pid].get("reply") is not None:
            continue                                           # resume: DATA carried forward, verdict re-derived below
        t0 = time.time()
        try:
            out = live_entry.run_like_handler(model, q)
            rec = {"id": pid, "q": q, "reply": out.get("reply"), "path": out.get("path"), "model_calls": out.get("model_calls"), "guards": out.get("guards"), "secs": round(time.time() - t0, 1), "error": None}
        except Exception as e:                                 # one row lost, never the run
            rec = {"id": pid, "q": q, "reply": None, "error": repr(e)[:200]}
        rows[pid] = rec
        json.dump({"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": list(rows.values())}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = 0
    for pid, q, must, must_not, why in PROBES:
        r = rows[pid]
        reply = r.get("reply") or ""
        ok = bool(reply) and all(m in reply for m in must) and not any(m in reply for m in must_not)
        bad += 0 if ok else 1
        print(f"\n[{'ok ' if ok else 'LOOK'}] {pid}: {q}\n   ({why})\n   path={r.get('path')} model_calls={r.get('model_calls')} guards={r.get('guards')} error={r.get('error')}\n   REPLY: {reply}")
    print(f"\n{len(PROBES) - bad}/{len(PROBES)} indicative checks held; READ every reply above.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
