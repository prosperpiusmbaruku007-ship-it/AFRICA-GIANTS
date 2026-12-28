# -*- coding: utf-8 -*-
"""v21 phase 1: the RESERVE-FIRST estimate (founder G0 rule 2, 2026-12-28). Offline, counts only, no model, no sealed read.
RULE: after the register detector exists (Phase 2 step 1) every designed cell is filled FIRST from the eligible reserve wherever a healthy row fits the cell (topic, fact shape, register, task family) after every gate; NEW rows are written only for what the reserve cannot fill. The total (15,200) and the design do not change; only the source of each row.
THIS IS AN ESTIMATE UNDER STATED ASSUMPTIONS, NOT A MEASUREMENT: the register detector does not exist yet, so two numbers are ASSUMED, each in three scenarios, and both are replaced by measured values at the end of Phase 2 step 1:
  FIT  = the share of the reserve that fits a designed cell on topic / fact shape / task family / gates (low 0.35, central 0.60, high 0.80). Grounding: the pilot builder took 551 of 551 healthy one-fact AN01 rows and 318 of 1,280 healthy AN12 rows rendered one-fact (25%).
  r    = the share of the existing (carried / re-rendered / reserve) rows that already meet the real-user-register floor (low 0.10, central 0.25, high 0.40). Grounding: a REGEX PROXY (not the detector; it sees colloquial amounts and a short English-loanword list, not typos) fires on 25.5% of unique understand questions and 22.6% of unique answer questions of v17-v20.
THE FLOORS BIND ON THE NEW COUNT: with all NEW rows authored in register, the least NEW rows that reach a floor F over T rows is NEW >= (F*T - r*T)/(1 - r); the estimate takes the larger of the cell shortfall and that bound.
Run: python -I eval/controls/v21_phase1/reserve_first_estimate.py  (needs carry_ledger_out.json from carry_ledger.py)"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "carry_ledger_out.json"), encoding="utf-8"))["ledger"]
tot = lambda k: sum(c.get(k, 0) for c in D.values())
SCEN = {"low": (0.35, 0.10), "central": (0.60, 0.25), "high": (0.80, 0.40)}        # (fit, r)
ASSUMED_THROUGHPUT_PER_WEEK = 1692                                                  # NEW rows authored per week: the first draft's 8,462 rows in the 5 authoring weeks of its 7-week Phase 2 (2 weeks of detector and reserve draw)
READING_FLOOR_WEEKS = 6                                                            # the G2 plan is 22 batches read at about 4 a week (5.5 weeks) plus a fix cycle: Phase 2 cannot be shorter than this whatever the NEW count
# ---- the B2 cells (plan section B2; carry / re-render fixed there) ----
CARRY_A = {1: 900, 2: 1000, 3: 300}
RR_A = {1: 400, 2: 300, 3: 150}
# reserve of covers=true rows by prompt shape: free healthy + re-renderable stale, minus what B2 carries / re-renders; a 2-fact row can be rendered as a 1-fact row at the pilot's 25% yield (318 / 1,280)
RES = {n: tot("free_A_n%d" % n) - CARRY_A[n] + tot("rr_A_n%d" % n) - RR_A[n] for n in (1, 2, 3)}
RES_EFF = {1: RES[1] + 0.25 * RES[2], 2: RES[2], 3: RES[3]}
AN08 = sum(D["AN08"].get(k, 0) for k in ("free_A_n1", "free_A_n2", "free_A_n3", "rr_A_n1", "rr_A_n2", "rr_A_n3")) - 22          # the yes/no rule rows; 22 = AN08's share of the planned carry / re-render
RES_B = tot("rr_B_n1") + tot("rr_B_n2") + tot("rr_B_n3") + tot("abstain_distractor_same_family_READ") - 60 - 900                  # abstain rows re-renderable with swapped distractors after the planned 60 carried + 900 re-rendered
U_GROUP_POOL = {"U": 2466, "CV": 2436 - 0, "RT": 800, "SC": 500, "ABTN": 507, "SF": 2222}
U_CARRY = {"U": 600, "CV": 500, "RT": 400, "SC": 300, "ABTN": 300, "SF": 450}
RES_U = {g: U_GROUP_POOL[g] - U_CARRY[g] for g in U_GROUP_POOL}
# NEW per cell in B2 (plan section B2): (cell, NEW, fixed_NEW that the reserve can never fill, reserve key)
W_CELLS = [
    ("ANSWER single-fact (6 wordings per fact + register)", 1308, 102, ("A", 1)),       # fixed: the 17 Phase-1 facts x 6
    ("ANSWER two-fact (4 per fact + register)", 374, 68 + 60, ("A", 2)),                 # fixed: 17 x 4 + the 60 H06 conflict rows
    ("ANSWER three-fact (2 per fact + register)", 388, 34, ("A", 3)),                    # fixed: 17 x 2
    ("COMPUTE from a shown figure", 700, 700, None),
    ("YES/NO and FALSE-PREMISE", 400, 400 - 0, ("YN", 0)),
    ("MULTI-LIMB", 300, 300, None),
    ("PARTIAL", 260, 260, None),
    ("FULL-COVERAGE TWIN", 360, 360, None),
    ("topic floor trademarks_ip (true rows)", 76, 76, None),
    ("ABSTAIN: group-specific (0g)", 113, 113, None),
    ("ABSTAIN: no definitional row", 100, 100, None),
    ("ABSTAIN: ADJACENT / H08 / SCOPE_TRAP / UNRELATED (different-family swap and the 120 near-miss)", 666 - 113 - 100, 0, ("B", 0)),
]
U_CELLS = [("U topic / task / slots", 630, 0, ("U", "U")), ("RT engine routing slots", 400, 0, ("U", "RT")), ("CV memory, follow-up, correction, multi-turn", 760, 0, ("U", "CV")),
           ("SC scope / out-of-scope", 330, 0, ("U", "SC")), ("AB + TN small talk, tone", 330, 0, ("U", "ABTN")), ("SAFETY positives", 400, 0, ("U", "SF")), ("SAFETY hard negatives (written NEW, 60% register)", 780, 780, None)]
assert sum(c[1] for c in W_CELLS) == 4832 and sum(c[1] for c in U_CELLS) == 3630, (sum(c[1] for c in W_CELLS), sum(c[1] for c in U_CELLS))


def run(fit, r):
    rows, used = [], {}
    for name, new, fixed, key in W_CELLS + U_CELLS:
        fillable = new - fixed
        avail = 0
        if key:
            k, s = key
            avail = {"A": lambda: RES_EFF[s], "YN": lambda: AN08, "B": lambda: RES_B, "U": lambda: RES_U[s]}[k]()
            pool_id = (k, s)
            avail = max(0.0, avail - used.get(pool_id, 0))
        fill = min(fillable, fit * avail)
        if key:
            used[pool_id] = used.get(pool_id, 0) + fill
        rows.append((name, new, fixed, round(fill), round(new - fill)))
    new_w = sum(x[4] for x in rows[: len(W_CELLS)])
    new_u = sum(x[4] for x in rows[len(W_CELLS):])
    floor_w = max(0.0, (0.35 * 9020 - r * 9020) / (1 - r))
    floor_u = max(0.0, (0.50 * (6180 - 930) + 0.60 * 930 - r * 6180) / (1 - r))
    return rows, new_w, new_u, round(floor_w), round(floor_u), max(new_w, round(floor_w)), max(new_u, round(floor_u))


out = {"assumptions": {"fit": {k: v[0] for k, v in SCEN.items()}, "r": {k: v[1] for k, v in SCEN.items()}, "throughput_new_rows_per_week": ASSUMED_THROUGHPUT_PER_WEEK,
                       "all_17_phase1_facts_land": True, "reserve_by_shape_A": RES, "reserve_effective_1fact": round(RES_EFF[1]), "reserve_abstain_swappable": RES_B, "reserve_yes_no_rule_rows": AN08, "reserve_understand_by_group": RES_U}, "scenarios": {}}
for sc, (fit, r) in SCEN.items():
    rows, nw, nu, fw, fu, NW, NU = run(fit, r)
    new = NW + NU
    weeks = max(round(2 + new / ASSUMED_THROUGHPUT_PER_WEEK, 1), READING_FLOOR_WEEKS)        # 2 weeks = the detector and the reserve draw with its gates
    e_w, e_u = 9020 - NW, 6180 - NU
    s_w = round((0.35 * 9020 - r * e_w) / NW, 2) if NW else 0
    s_u = round((0.50 * (6180 - 930) + 0.60 * 930 - r * e_u) / NU, 2) if NU else 0
    out["scenarios"][sc] = {"register_share_the_new_writer_rows_must_have": s_w, "register_share_the_new_understand_rows_must_have": s_u, "fit": fit, "r": r, "new_writer_cell_driven": nw, "new_writer_floor_bound": fw, "new_writer": NW, "new_understand_cell_driven": nu, "new_understand_floor_bound": fu, "new_understand": NU, "new_total": new,
                            "reserve_drawn": 15200 - 4988 - 1750 - new, "phase2_weeks": weeks, "cells": [list(x) for x in rows]}
json.dump(out, open(os.path.join(HERE, "reserve_first_estimate_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for sc, v in out["scenarios"].items():
    print(sc, {k: v[k] for k in ("new_writer", "new_understand", "new_total", "reserve_drawn", "phase2_weeks", "new_writer_floor_bound", "new_understand_floor_bound", "register_share_the_new_writer_rows_must_have", "register_share_the_new_understand_rows_must_have")})
print(out["assumptions"]["reserve_by_shape_A"], round(RES_EFF[1]), RES_B, AN08)
