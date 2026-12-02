# -*- coding: utf-8 -*-
"""R16 live check for the 2026-12-02 deploy (936d6b7): out-of-scope gate + narrow terms + router escape + withholding + owned-fact terms.
Calls the DEPLOYED ChikeModel.run_v2 (phrase OFF). Writes the artifact after EVERY row, captures per-row errors, resumes. READ EVERY REPLY: `ok` is indicative only (R38).
    python eval/controls/verify_oos_terms_deploy_live_2026_12_02.py
"""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, ".")
from chike import classification as K
OUT = "eval/results/verify_oos_terms_deploy_live_2026_12_02.json"
# (id, limb, message, expectation)  expectation: "refuse" -> approved refusal on route refusal/action oos; "proceed" -> action != oos and reply != refusal text
P = [
    ("oos_dollar", "oos", "bei ya dola leo ni ngapi?", "refuse"),
    ("oos_kenya_paye", "oos", "Kiwango cha PAYE Kenya ni asilimia ngapi?", "refuse"),
    ("oos_stamp_duty_generic_only", "negative_generic", "Ushuru wa stempu kwa hati ya nyumba ni kiasi gani?", "refuse"),
    ("wht_interest", "withholding", "Kiwango cha kodi ya zuio ya riba ni asilimia ngapi?", "proceed"),
    ("wht_software_en", "withholding", "Withholding tax kwa programu za nje kiwango gani?", "proceed"),
    ("term_nssf_penalty", "supported", "Faini ya kuchelewa NSSF ni kiasi gani?", "proceed"),
    ("term_class_c", "owned_fact", "Ada ya kibali cha makazi Class C Tanzania ni kiasi gani?", "proceed"),
    ("term_amt", "owned_fact", "Kodi ya chini ya lazima (alternative minimum tax) Tanzania ni nini?", "proceed"),
    ("neg_in_scope_sdl", "negative", "Nina wafanyakazi 12, SDL inanihusu?", "proceed"),
    ("neg_nationality_not_jurisdiction", "negative", "Nina mfanyakazi raia wa Kenya, GN 487A inamhusu?", "proceed"),
]


def main():
    import modal
    model = modal.Cls.from_name("chike-inference", "ChikeModel")()
    done = {}
    if os.path.exists(OUT):
        done = {r["id"]: r for r in json.load(open(OUT, encoding="utf-8")).get("rows", []) if not r.get("error")}
    rows = []
    for rid, limb, msg, exp in P:
        if rid in done:
            rows.append(done[rid]); continue
        t0 = time.time()
        try:
            out = model.run_v2.remote(msg, None)
            err = None
        except Exception as e:                                               # noqa: BLE001
            out, err = {}, f"{type(e).__name__}: {str(e)[:150]}"
        reply = (out or {}).get("reply") or ""
        refused = reply == K.REFUSAL_TEXT
        ok = (not err) and ((refused and out.get("action") == "oos") if exp == "refuse" else (not refused and out.get("action") != "oos" and bool(reply.strip())))
        r = {"id": rid, "limb": limb, "q": msg, "expect": exp, "ok": ok, "error": err, "seconds": round(time.time() - t0, 1), "path": out.get("path"), "action": out.get("action"),
             "model_calls": out.get("model_calls"), "guards": out.get("guards"), "fallback_v1": out.get("fallback_v1"), "policy": (out.get("v2") or {}).get("policy"), "reply": reply}
        rows.append(r)
        json.dump({"harness": os.path.basename(__file__), "complete": False, "rows": rows}, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        print(f"[{'ok ' if ok else 'CHECK'}] {rid} ({r['seconds']}s) path={r['path']} action={r['action']} mc={r['model_calls']} policy={r['policy']}\n   Q: {msg}\n   A: {reply[:600]}\n", flush=True)
    json.dump({"harness": os.path.basename(__file__), "complete": True, "all_ok": all(r["ok"] for r in rows), "rows": rows}, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("ALL INDICATIVE CHECKS HELD" if all(r["ok"] for r in rows) else "SOME NEED A LOOK")


if __name__ == "__main__":
    main()
