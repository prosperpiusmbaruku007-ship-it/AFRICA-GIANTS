# -*- coding: utf-8 -*-
"""R16 live check for the SELECT / hard-rule / phrase-fix deploy (30f56b8). Calls the DEPLOYED ChikeModel. Limbs: SELECT (picks, reply is a fact's own text + the deterministic authority), PHRASE (no model authority),
UNCHANGED (the default run_v2 and run: no flag, no new path). Artifact after every row. READ EVERY REPLY: `ok` is indicative only (R38). python eval/controls/verify_select_deploy_live_2026_12_03.py"""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = "eval/results/verify_select_deploy_live_2026_12_03.json"
# (id, limb, call, message, path_must_be, must_contain, must_not_contain)
P = [
    ("sel_brela_fee", "select", "select", "Ada ya kila mwaka ya BRELA ni kiasi gani?", "fact:v2:select", ["22,000", "Thibitisha na BRELA"], ["kazi.go.tz"]),
    ("sel_class_c_fee", "select", "select", "Ada ya kibali cha makazi Class C Tanzania ni kiasi gani?", "fact:v2:select:unsure", ["Sina uhakika", "Uhamiaji"], ["250,000"]),
    ("sel_vat_rate", "select", "select", "Kiwango cha VAT Tanzania ni asilimia ngapi?", "fact:v2:select", ["18"], ["kazi.go.tz"]),
    ("phr_vat_rate", "phrase", "phrase", "Kiwango cha VAT Tanzania kwa bidhaa za kawaida ni asilimia ngapi?", "fact:v2", ["18", "Thibitisha na TRA"], ["kazi.go.tz"]),
    ("phr_gn487a", "phrase", "phrase", "GN 487A inazuia shughuli ngapi kwa wasio raia?", "fact:v2", ["15"], ["kazi.go.tz"]),
    ("unch_run_v2_default", "unchanged", "default", "Ada ya kila mwaka ya BRELA ni kiasi gani?", None, ["22,000"], []),
    ("unch_run_v1", "unchanged", "v1", "Ada ya kila mwaka ya BRELA ni kiasi gani?", "fact", ["22,000"], []),
    ("unch_engine_sdl_select_flag", "unchanged", "select", "Nina wafanyakazi 12, SDL inanihusu?", "engine:sdl", ["Ndiyo", "3.5"], []),
]


def main():
    import modal
    m = modal.Cls.from_name("chike-inference", "ChikeModel")()
    done = {}
    if os.path.exists(OUT):
        done = {r["id"]: r for r in json.load(open(OUT, encoding="utf-8")).get("rows", []) if not r.get("error")}
    rows = []
    for rid, limb, call, q, want_path, must, must_not in P:
        if rid in done:
            rows.append(done[rid]); continue
        t0 = time.time()
        try:
            out = {"select": lambda: m.run_v2.remote(q, None, False, 0.80, True), "phrase": lambda: m.run_v2.remote(q, None, True, 0.80, False),
                   "default": lambda: m.run_v2.remote(q, None), "v1": lambda: m.run.remote(q)}[call]()
            err = None
        except Exception as e:                                               # noqa: BLE001
            out, err = {}, f"{type(e).__name__}: {str(e)[:150]}"
        reply = (out or {}).get("reply") or ""
        path = (out or {}).get("path")
        ok = (not err) and bool(reply.strip()) and (want_path is None or path == want_path) and all(x in reply for x in must) and not any(x in reply for x in must_not)
        r = {"id": rid, "limb": limb, "call": call, "q": q, "ok": ok, "error": err, "seconds": round(time.time() - t0, 1), "path": path, "model_calls": out.get("model_calls"), "guards": out.get("guards"),
             "phrase_diag": ((out.get("v2") or {}).get("phrase")), "reply": reply}
        rows.append(r)
        json.dump({"harness": os.path.basename(__file__), "complete": False, "rows": rows}, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        print(f"[{'ok ' if ok else 'CHECK'}] {rid} ({r['seconds']}s) path={path} mc={r['model_calls']} guards={r['guards']}\n   Q: {q}\n   A: {reply[:600]}\n", flush=True)
    json.dump({"harness": os.path.basename(__file__), "complete": True, "all_ok": all(r["ok"] for r in rows), "rows": rows}, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("ALL INDICATIVE CHECKS HELD" if all(r["ok"] for r in rows) else "SOME NEED A LOOK")


if __name__ == "__main__":
    main()
