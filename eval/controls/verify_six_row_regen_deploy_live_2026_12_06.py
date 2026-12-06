# -*- coding: utf-8 -*-
"""LIVE CHECK of the 2026-12-06 deploy (39c44b5): six index rows changed (62, 73, 75, 76, 80, 83). One question per row plus NEGATIVES.
Asks through the handler's own entry point, writes the artifact after EVERY row (R16). Every reply is READ by a person; pass/fail is only where to look (R12b)."""
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "eval", "conversation"))
import live_entry  # noqa: E402

OUT = os.path.join(REPO, "eval", "results", "verify_six_row_regen_deploy_live_2026_12_06.json")
PROBES = [
    # (id, question, must_contain (any-of lists), must_not_contain, why)
    ("r62", "Nisipojisajili VAT kwa wakati, faini ni shilingi ngapi?", [["20,000", "1,000,000", "2,000,000", "currency point", "pointi"]], [], "row 62: VAT late-registration penalty, currency point TZS 20,000 (FA2024 s.97)"),
    ("r73", "Kima cha chini cha mshahara ni sawa kwa kila sekta?", [["sekta"]], ["TANePS"], "row 73: GN605A is per sector"),
    ("r75", "Mshahara wa chini kwa mfanyakazi wa shamba ni kiasi gani?", [["175,000"]], [], "row 75: agriculture TZS 175,000"),
    ("r76", "Adhabu ya kuendesha mahali pa kazi bila usajili wa OSHA ni ipi?", [["1,000,000"], ["5,000,000"]], [], "row 76: OSHA penalty TZS 1M-5M or up to 12 months"),
    ("r80", "Cheti cha VAT ya zuio kinatolewa lini na kinalipwa TRA lini?", [["10"]], ["tarehe 20 ya mwezi unaofuata"], "row 80: certificate by VAT-payable date, remit within 10 days (FA2026 s.95)"),
    ("r83", "Leseni ya OSHA inahuishwa kila baada ya muda gani?", [["12", "mwaka"]], [], "row 83: OSHA licence every twelve months"),
    ("neg_01", "SDL inalipwa tarehe ngapi?", [["7"]], ["1,000,000"], "NEGATIVE: unrelated levy must be unchanged"),
    ("neg_02", "kiwango cha VAT ni asilimia ngapi?", [["18"]], ["175,000"], "NEGATIVE: VAT rate unchanged"),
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
            continue
        t0 = time.time()
        try:
            out = live_entry.run_like_handler(model, q)
            rec = {"id": pid, "q": q, "reply": out.get("reply"), "path": out.get("path"), "model_calls": out.get("model_calls"), "guards": out.get("guards"), "secs": round(time.time() - t0, 1), "error": None}
        except Exception as e:
            rec = {"id": pid, "q": q, "reply": None, "error": repr(e)[:200]}
        rows[pid] = rec
        json.dump({"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": list(rows.values())}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = 0
    for pid, q, must, must_not, why in PROBES:
        r = rows[pid]
        reply = r.get("reply") or ""
        ok = bool(reply) and all(any(m in reply for m in grp) for grp in must) and not any(m in reply for m in must_not)
        bad += 0 if ok else 1
        print(f"\n[{'ok ' if ok else 'LOOK'}] {pid}: {q}\n   ({why})\n   path={r.get('path')} model_calls={r.get('model_calls')} guards={r.get('guards')} secs={r.get('secs')} error={r.get('error')}\n   REPLY: {reply}")
    print(f"\n{len(PROBES) - bad}/{len(PROBES)} indicative checks held; READ every reply above.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
