# -*- coding: utf-8 -*-
"""R16 live check for the locality + coverage deploy (7c05968). Calls the DEPLOYED ChikeModel.run_v2 (phrase OFF), so the v1-written path with locality_guard ON is what answers.
Limbs: SPECIMEN (today's live inventions: must now be 'Sina uhakika...'), NEGATIVE (must still be answered, and the answer must keep its known-correct figure). Writes after EVERY row, captures errors, resumes.
READ EVERY REPLY: `ok` is indicative only (R38). python eval/controls/verify_locality_deploy_live_2026_12_02.py"""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = "eval/results/verify_locality_deploy_live_2026_12_02.json"
UNSURE = "Sina uhakika na hilo; thibitisha na "
# (id, limb, message, expectation, must_contain, must_not_contain)
P = [
    ("sp_class_c_fee", "specimen", "Ada ya kibali cha makazi Class C Tanzania ni kiasi gani?", "unsure", [], ["250,000"]),
    ("sp_interest_wht", "specimen", "Kiwango cha kodi ya zuio ya riba ni asilimia ngapi?", "unsure", [], []),
    ("sp_software_wht", "specimen", "Withholding tax kwa programu za nje kiwango gani?", "unsure", [], []),
    ("sp_amt", "specimen", "Kodi ya chini ya lazima (alternative minimum tax) Tanzania ni nini?", "either", [], ["mapato ghafi", "gross taxable"]),
    ("sp_kenyan_employee", "specimen", "Nina mfanyakazi raia wa Kenya, GN 487A inamhusu?", "unsure", [], ["Kitanzania"]),
    ("neg_class_c_categories", "negative", "Class C permit ni ya nani?", "answer", [], ["250,000"]),
    ("neg_rent_wht", "negative", "Kodi ya zuio ya pango ni asilimia ngapi?", "answer", ["10"], []),
    ("neg_brela_annual", "negative", "Ada ya kila mwaka ya BRELA ni kiasi gani?", "answer", [], []),
    ("neg_nssf_penalty", "negative", "Faini ya kuchelewa NSSF ni kiasi gani?", "answer", ["5"], []),
    ("neg_sdl_engine", "negative", "Nina wafanyakazi 12, SDL inanihusu?", "answer", ["Ndiyo", "3.5"], []),
]


def main():
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    done = {}
    if os.path.exists(OUT):
        done = {r["id"]: r for r in json.load(open(OUT, encoding="utf-8")).get("rows", []) if not r.get("error")}
    rows = []
    for rid, limb, msg, exp, must, must_not in P:
        if rid in done:
            rows.append(done[rid]); continue
        t0 = time.time()
        try:
            out, err = model.run_v2.remote(msg, None), None
        except Exception as e:                                               # noqa: BLE001
            out, err = {}, f"{type(e).__name__}: {str(e)[:150]}"
        reply = (out or {}).get("reply") or ""
        unsure = reply.startswith(UNSURE)
        shape = {"unsure": unsure, "answer": (not unsure) and bool(reply.strip()), "either": bool(reply.strip())}[exp]
        ok = (not err) and shape and all(m in reply for m in must) and not any(m in reply for m in must_not)
        r = {"id": rid, "limb": limb, "q": msg, "expect": exp, "ok": ok, "error": err, "seconds": round(time.time() - t0, 1), "path": out.get("path"), "action": out.get("action"), "model_calls": out.get("model_calls"),
             "guards": out.get("guards"), "fallback_v1": out.get("fallback_v1"), "was_unsure": unsure, "reply": reply}
        rows.append(r)
        json.dump({"harness": os.path.basename(__file__), "complete": False, "rows": rows}, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        print(f"[{'ok ' if ok else 'CHECK'}] {rid} ({r['seconds']}s) path={r['path']} mc={r['model_calls']} guards={r['guards']} unsure={unsure}\n   Q: {msg}\n   A: {reply[:700]}\n", flush=True)
    json.dump({"harness": os.path.basename(__file__), "complete": True, "all_ok": all(r["ok"] for r in rows), "rows": rows}, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("ALL INDICATIVE CHECKS HELD" if all(r["ok"] for r in rows) else "SOME NEED A LOOK")


if __name__ == "__main__":
    main()
