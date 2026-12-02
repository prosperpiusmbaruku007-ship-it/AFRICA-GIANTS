# -*- coding: utf-8 -*-
"""PRICE three constant guards BEFORE they run on the fact path (founder 2026-12-03, decision 3; R21/R22). Offline, deterministic. They already run on the COMPUTE path; each compares a body with a fixed statutory constant
(R19: a constant needs no engine result), so the fact path can run them, with replacement copy because blanking ships silence there. A guard that REPLACES text must not flag a gold answer or a correct training reply.
  nssf_deadline   fidelity.nssf_deadline_misstated  NSSF stated as due on the 7th / 10th (the 10th added 2026-12-03); the FACT form also needs a deadline cue in the clause
  levy_rate       the UNNARROWED compute-path rule vs the FACT form (fidelity.fact_path_wrong_levy_rate: the levy the question asks the rate of, no denial/penalty clause)
  levy_rate       fidelity.body_states_wrong_levy_rate  a rate attached to a levy the statute does not give it (D-FIDELITY-6)
  paye_band       fidelity.body_misnames_paye_band  a PAYE band edge assigned to the wrong band (D-FIDELITY-11)
Populations (each named, because a rate is only meaningful with its population): gate model replies (gate_production_c2143c0 `generated`), gate GOLD answers, the 142-row side-by-side replies (v1 and phrase arm),
and the SFT training outputs. Reports every flagged row for reading. Seen populations (designed against live specimens, not tuned on these): the independent test is the founder's hold-out."""
import json, os, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, ".")
from chike import fidelity
_asked = fidelity.asked_rate_levies
G = {"nssf_deadline_COMPUTE_form": lambda q, b: bool(fidelity.nssf_deadline_misstated(q, b)),
     "nssf_deadline_FACT_form": lambda q, b: bool(fidelity.nssf_deadline_misstated(q, b, require_cue=True)),
     "levy_rate_UNNARROWED": lambda q, b: fidelity.body_states_wrong_levy_rate(b),
     "levy_rate_FACT_form": lambda q, b: bool(fidelity.fact_path_wrong_levy_rate(b, _asked(q))),
     "paye_band": lambda q, b: fidelity.body_misnames_paye_band(b)}
pops = {}
gate = json.load(open("eval/results/gate_production_c2143c0.json", encoding="utf-8"))["rows"]
pops["gate_model_replies"] = [(r["id"], r["question_sw"], r.get("generated") or "") for r in gate]
pops["gate_gold_answers"] = [(r["id"], r["question_sw"], r.get("correct_answer_sw") or "") for r in gate]
sbs = json.load(open("eval/results/phrase_sidebyside_2026_12_02.json", encoding="utf-8"))["rows"]
for arm in ("v1", "v2"):
    pops[f"side_by_side_{arm}_replies"] = [(i, r["q"], (((r[arm] or {}).get("out") or {}).get("reply")) or "") for i, r in sbs.items()]
sft = []
for f in sorted(glob.glob("datasets/tier1a/sft/train_sft.jsonl")):
    for n, l in enumerate(open(f, encoding="utf-8")):
        if l.strip():
            d = json.loads(l)
            sft.append((f"sft:{n}", d.get("instruction") or d.get("input") or "", d.get("output") or ""))
pops["sft_training_outputs"] = sft
res = {"populations": {k: len(v) for k, v in pops.items()}, "flags": {}, "rows": {}}
for g, fn in G.items():
    res["flags"][g] = {}
    for p, rows in pops.items():
        hit = [(i, q, b) for i, q, b in rows if b and fn(q, b)]
        res["flags"][g][p] = len(hit)
        res["rows"][f"{g}|{p}"] = [{"id": i, "q": q[:200], "body": b[:400]} for i, q, b in hit]
json.dump(res, open("eval/results/price_all_paths_guards_2026_12_03.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({"populations": res["populations"], "flags": res["flags"]}, indent=1))
