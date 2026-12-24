# -*- coding: utf-8 -*-
"""v21 phase 0, section D inputs: every judge-wrong gate row (96) mapped to ONE primary cause and ONE fix type, totals per fix type. Reads the stored hand-map output and the B1 taxonomy; the retrieval-failure reasons (B4) are the hand read recorded below.
Fix types: IC index content | RT retrieval wording / ranking | PC pipeline code (selector cap, decomposition, slot extractor / route) | AS training-data answer skill | AB training-data abstain balance / abstain pattern | GJ gold or judge issue (candidate)
| UNCL unclear, needs a person. Run: python -I eval/controls/v21_phase0/d_root_cause.py"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
S = os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24")
H = json.load(open(os.path.join(S, "hand_map_judge_wrong_out.json"), encoding="utf-8"))["rows"]
B1 = json.load(open(os.path.join(HERE, "b1_gate46_taxonomy_out.json"), encoding="utf-8"))["rows"]
# B4: why the 18 retrieval failures (hand read of the query, the expected fact text and the top-4)
B4 = {"eval_003": ("RT", "competing near-duplicate threshold rows (annual / first-day / 6-month)"), "eval_151": ("RT", "15 templated sibling rows 'Shughuli ya N iliyozuiwa' compete"),
      "eval_164": ("RT", "GN 487A sibling rows with penalty content compete"), "eval_058": ("RT", "'VAT-registered business' wording pulls VAT / EFD rows"), "eval_057": ("RT", "four EFD rows compete; the target row is not in the top 4"),
      "eval_029": ("RT", "alias: the question says pembejeo / matokeo, the fact says VAT ya ziada"), "eval_065": ("RT", "alias: 'kupata EFD' vs a row about verifying approved suppliers"),
      "eval_076": ("RT", "alias: BRELA certificate + TIN comparison; the TIN rows carry neither word"), "eval_108": ("RT", "alias: riba (question) vs adhabu (fact); a WCF interest row outranks"),
      "eval_154": ("RT", "alias: 'kibali cha kuingia' vs 'visa na kibali cha ukazi'"), "eval_166": ("RT", "no GN 487A anchor word in the question; 'faini' rows outrank"),
      "eval_145": ("RT", "alias: nominee wording matches the business-name registration row"), "eval_224": ("RT", "alias: 'hatua ya kwanza' vs 'omba usajili ndani ya siku 30'"),
      "eval_080": ("RT", "no definitional row; the mapped rows are about structures, not what BRELA is"),
      "eval_027": ("PC", "multi-limb: the formula row is rank 4 within the 0.03 margin but MAX_FACTS = 3 drops it"), "eval_235": ("PC", "two-limb question (age + contributions) needs 2-3 facts; the cap and ties"),
      "eval_326": ("PC", "two-limb question (resident + non-resident PAYE); the non-resident limb is rank 46"), "eval_332": ("PC", "three-limb question; only the imprisonment limbs are shown")}
FIX = {"T5": "AS", "T6": "AS", "T2": "AS", "T3": "AS", "T7": "AB", "T10": "AB", "T9": "PC", "T8": "GJ"}
rows = {}
for i, r in H.items():
    c = r["category"]
    if c == "ABSENT_from_index":
        rows[i] = ("IC", "ABSENT")
    elif c in ("not_in_top4", "in_top4_not_selected"):
        rows[i] = B4[i]
    elif c == "UNCLEAR":
        rows[i] = ("UNCL", "unclear")
    else:
        rows[i] = (FIX[B1[i]["code"]], B1[i]["code"])
tot = collections.Counter(v[0] for v in rows.values())
out = {"fix_type_totals_of_96": dict(sorted(tot.items())), "rows": {i: {"fix_type": v[0], "cause": v[1]} for i, v in sorted(rows.items())},
       "retrieval_reason_totals": dict(collections.Counter(("alias/vocabulary" if "alias" in v[1] else "competing sibling rows" if ("compet" in v[1] or "sibling" in v[1] or "pulls" in v[1] or "outrank" in v[1]) else "multi-limb / cap" if v[0] == "PC" and i in B4 else "other")
                                                            for i, v in rows.items() if i in B4 for v in [v]))}
json.dump(out, open(os.path.join(HERE, "d_root_cause_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("fix_type_totals_of_96", "retrieval_reason_totals")}, ensure_ascii=False, indent=1))
