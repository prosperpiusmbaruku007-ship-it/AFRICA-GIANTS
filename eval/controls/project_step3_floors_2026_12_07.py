# -*- coding: utf-8 -*-
"""PROJECTION (measurement only, R18/R22): what the step-3 answer-rule banks WOULD do to the rules-under-floor count if the advisor's review were recorded today.

The real build admits a step-3 bank only with the advisor's pinned review. This script substitutes a stand-in for the gate IN-PROCESS (`PB.approved_answer_banks` returns the drafts) and runs the builder's own `build()`
(dedupe, sealed exact / 8-gram overlap, check_row; NOT the slow paraphrase guard, so the projected counts are an UPPER bound by the paraphrase drops the real build adds). It writes nothing to datasets/.

    python eval/controls/project_step3_floors_2026_12_07.py   ->  eval/results/step3_floor_projection_2026_12_07.json
"""
import collections
import io
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    os.chdir(REPO)
    import phrase_banks as PB
    import build_dataset as B
    import outputs as O

    drafts = [(f, json.load(io.open(os.path.join(PB.BANK_DIR, f), encoding="utf-8")), ["advisor", "founder_naturalness"]) for f in PB.answer_bank_files()]
    PB.approved_answer_banks = lambda: drafts                         # the stand-in for the gate: measurement only
    B.ROWS.clear()
    kept, dropped, _n = B.build()
    step3_all = [r for r in B.ROWS if str(r.get("bank_file", "")).startswith("step3")]
    reasons = collections.Counter()
    for r in step3_all:
        for f in B.check_row(dict(r, id="t")):
            reasons[f.split(":")[0]] += 1
    step3_kept = [r for r in kept if str(r.get("bank_file", "")).startswith("step3")]
    per_rule = collections.Counter(r["rule_id"] for r in kept)
    new_per_rule = collections.Counter(r["rule_id"] for r in step3_kept)
    floors = {}
    heavy = set(json.load(io.open(os.path.join(REPO, "scripts", "qwen17", "allocation.json"), encoding="utf-8"))["HEAVY"])
    bank_rules = sorted({b["rule"] for _f, _d, _a in drafts for b in _d["banks"].values()})      # every rule any step-3 bank (a-e) touches
    for rid in bank_rules:
        floor = O.FLOOR_OVERRIDES.get(rid, 200 if rid in heavy else 50)
        floors[rid] = {"floor": floor, "primary_after": per_rule.get(rid, 0), "from_step3": new_per_rule.get(rid, 0), "under_floor": per_rule.get(rid, 0) < floor}
    import re
    spec = io.open(os.path.join(REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    all_rules = re.findall(r"^\| ((?:U|CV|RT|AN|H|SC|SF|AB|TN)\d+) \|", spec, re.M)
    under_all = [r for r in all_rules if per_rule.get(r, 0) < O.FLOOR_OVERRIDES.get(r, 200 if r in heavy else 50)]
    out = {"projected_rules_under_floor": {"count": len(under_all), "rules": under_all}, "_what": "Projection with the step-3 drafts admitted in-process; no paraphrase guard (upper bound). Nothing written to datasets/.", "rows_generated_step3": len(step3_all), "rows_kept_step3": len(step3_kept),
           "check_row_failures_step3": dict(reasons), "dropped_all": dropped, "rules": floors}
    os.makedirs(os.path.join(REPO, "eval", "results"), exist_ok=True)
    with io.open(os.path.join(REPO, "eval", "results", "step3_floor_projection_2026_12_07.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
