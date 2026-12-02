# -*- coding: utf-8 -*-
"""PRICE the locality+coverage guard on the 400 gate BEFORE it is deployed (R21/R22 -- a mechanism that can decline to answer a real user). Offline, deterministic.
Population: the 400 gate questions RESTRICTED TO the rows whose stored v1 path is the fact path; reply = the STORED model reply (gate_production_c2143c0.json `generated`; core_cp4_gate.json redacts model text as '[MODEL-WRITTEN TEXT]' -- the first run of this script read that and reported 0 flags: an INERT instrument, caught by counting figures in the replies it saw), path = core_cp4_gate `v1_path`; facts = the top-3 the SERVED index returned for the question
(phrase_calibration_2026_12_02.json, retrieved from the deployed stack). NOT the guard's exact in-container input (the orchestrator pools facts per sub-question), so this is an ESTIMATE; the live
side-by-side is the measurement. The gate is a SEEN population (the guard was designed against 5 live specimens, not tuned on this): the independent test is the founder's hold-out.
Reports flagged rows by answer_type and, for each, whether the stored reply was judged passing by the last gate (gate_production_c2143c0.json `pass`)."""
import json, os, sys, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, ".")
from chike import locality
cal = json.load(open("eval/results/phrase_calibration_2026_12_02.json", encoding="utf-8"))["rows"]
cp4 = {r["id"]: r for r in json.load(open("eval/results/core_cp4_gate.json", encoding="utf-8"))["rows"]}
gate = {r["id"]: r for r in json.load(open("eval/results/gate_production_c2143c0.json", encoding="utf-8"))["rows"]}
out, flagged, n, n_v1 = [], [], 0, 0
for rid, g in gate.items():
    c, r = cal.get(rid), cp4.get(rid)
    if not c or not c.get("scored") or not r:
        continue
    if not str(r.get("v1_path") or "").startswith("fact"):          # the guard acts ONLY on the v1 fact path (computation is None); engine / refusal / clarification replies are not its population
        continue
    n += 1
    facts = [t for t, _s in c["scored"]][:3]
    q, reply = g["question_sw"], g.get("generated") or ""
    ok, reasons = locality.verdict(q, reply, facts)                                 # GLOBAL form (the phrase checker)
    v1_ok, _v1r = locality.verdict(q, reply, facts, subject_only=True)               # the v1-path form
    n_v1 += (not v1_ok)
    if not ok:
        flagged.append({"id": rid, "answer_type": g["answer_type"], "gate_pass": g.get("pass"), "reasons": reasons, "q": q, "reply": reply[:300]})
by = collections.Counter((f["answer_type"], f["gate_pass"]) for f in flagged)
assert sum(1 for g in gate.values() if g.get("generated")) > 300 and any(locality.numbers(g.get("generated") or "") for g in gate.values()), "the replies must be real model text with figures, or this measures nothing"
res = {"v1_path_form_flagged": n_v1, "global_form_flagged": len(flagged), "population": "400 gate rows; stored v1 reply (core_cp4_gate) x top-3 facts (calibration); ESTIMATE of the in-container guard", "rows_measured": n, "flagged": len(flagged), "by_answer_type_and_gate_pass": {f"{k[0]}|pass={k[1]}": v for k, v in by.items()},
       "flagged_rows": flagged}
json.dump(res, open("eval/results/locality_guard_price_2026_12_02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rows measured", n, "| v1-path form (subject_only) flagged:", n_v1, "| GLOBAL form flagged:", len(flagged)); print(dict(res["by_answer_type_and_gate_pass"]))
for f in flagged: print(f["id"], f["answer_type"], "pass=", f["gate_pass"], f["reasons"], "\n   Q:", f["q"][:120], "\n   A:", f["reply"][:160].replace("\n", " "))
