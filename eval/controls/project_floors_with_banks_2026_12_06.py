# -*- coding: utf-8 -*-
"""PROJECTION (2026-12-06): what the floors look like IF every committed phrase bank were approved. Approval is simulated IN MEMORY (phrase_banks.approved_banks patched); NOTHING is written to
datasets/ or docs/ except eval/results/floors_projection_2026_12_06.json. Also runs the builder's own check_row on every bank row and reports any failure (a bank row that cannot pass the
builder's checks is a defect in the bank, found here instead of after review).

    python eval/controls/project_floors_with_banks_2026_12_06.py
"""
import collections
import io
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "scripts"), REPO):
    sys.path.insert(0, p)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import phrase_banks as PB  # noqa: E402

PB.approved_banks = lambda: [(f, json.load(io.open(os.path.join(PB.BANK_DIR, f), encoding="utf-8")), []) for f in PB.bank_files()]
import build_dataset as B  # noqa: E402
import outputs as O  # noqa: E402
import paraphrase_guard as PG  # noqa: E402

OUT = os.path.join(REPO, "eval", "results", "floors_projection_2026_12_06.json")


def main():
    kept, dropped, nsealed = B.build()
    bank_fail = collections.Counter()
    for r in B.ROWS:
        if str(r.get("template", "")).startswith("bank:"):
            f = B.check_row(r)
            for x in (f if isinstance(f, list) else ([f] if f else [])):
                bank_fail[(r["rule_id"], x)] += 1
    kept, ndrop, _ = PG.filter_rows(kept)
    prim = collections.Counter(r["rule_id"] for r in kept)
    heavy = set(json.load(io.open(os.path.join(REPO, "scripts", "qwen17", "allocation.json"), encoding="utf-8"))["HEAVY"])
    rules = sorted({r["rule_id"] for r in B.ROWS})
    rep = {}
    for rid in rules:
        floor = O.FLOOR_OVERRIDES.get(rid, 200 if rid in heavy else 50)
        rep[rid] = {"floor": floor, "primary": prim.get(rid, 0), "under": prim.get(rid, 0) < floor}
    cur = json.load(io.open(os.path.join(REPO, "datasets", "qwen17", "build_report.json"), encoding="utf-8"))["per_rule"]
    out = {"_what": "Projected per-rule primary rows with every committed bank approved (in memory). 'now' is the committed build_report.", "kept_rows": len(kept),
           "bank_row_check_failures": {f"{k[0]}:{k[1]}": v for k, v in bank_fail.items()},
           "rules": {rid: dict(v, now=cur.get(rid, {}).get("primary")) for rid, v in rep.items()},
           "under_floor_projected": sorted(r for r, v in rep.items() if v["under"])}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("projected under-floor rules:", len(out["under_floor_projected"]), out["under_floor_projected"])
    print("bank row check failures:", dict(bank_fail) or "none")
    for rid in sorted(rep):
        if rid.startswith(("SC", "AB", "SF")) or rid in ("U03", "U04", "U12"):
            print(f"{rid:5s} now {cur.get(rid, {}).get('primary')} -> projected {rep[rid]['primary']} (floor {rep[rid]['floor']}){' UNDER' if rep[rid]['under'] else ''}")


if __name__ == "__main__":
    main()
