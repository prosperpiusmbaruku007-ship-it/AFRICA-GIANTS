# -*- coding: utf-8 -*-
"""The signed v21 design (master plan section B2, G0 2026-12-28) as constants: the row families with their targets, and the REGISTER FLOORS with the 4-point margin. A copy for code to read, not a second source: tests/test_v21_design.py re-reads the plan's tables and fails if they differ. Constants only: it builds and writes nothing, so it is not named like a v21 build step (those must call require_g0).
MEASURED FLOORS (docs/decisions/2026-12-28_v21_register_validation_verdicts.md): the founder's floors are 35 / 50 / 60; the detector must read at least 39 / 54 / 64, because about 1 in 10 of its real-user calls was false."""
TOTAL, FLOOR_ROWS = 15200, 15000
FOUNDER_FLOOR = {"writer": 35, "understand": 50, "hard_negative": 60}
MARGIN = 4
MEASURED_FLOOR = {k: v + MARGIN for k, v in FOUNDER_FLOOR.items()}
TOPIC_CELL_MIN = 40                                         # a writer topic with at least this many rows must meet the floor on its own

# family -> (kind, target rows, floor group), AS SIGNED
SIGNED_FAMILIES = {
    "ANSWER_1F": ("answer", 2608, "writer"), "ANSWER_2F": ("answer", 1674, "writer"), "ANSWER_3F": ("answer", 838, "writer"),
    "COMPUTE": ("answer", 700, "writer"), "YES_NO": ("answer", 400, "writer"), "MULTI_LIMB": ("answer", 300, "writer"),
    "PARTIAL": ("answer", 260, "writer"), "TWIN": ("answer", 360, "writer"), "TOPIC_FLOOR_IP": ("answer", 76, "writer"),
    "ABSTAIN_H08": ("abstain", 350, "writer"), "ABSTAIN_ADJACENT": ("abstain", 609, "writer"), "ABSTAIN_SCOPE_TRAP": ("abstain", 330, "writer"),
    "ABSTAIN_UNRELATED": ("abstain", 295, "writer"), "ABSTAIN_GROUP": ("abstain", 120, "writer"), "ABSTAIN_NO_ROW": ("abstain", 100, "writer"),
    "U": ("understand", 1230, "understand"), "RT": ("understand", 800, "understand"), "CV": ("understand", 1260, "understand"),
    "SC": ("understand", 630, "understand"), "ABTN": ("understand", 630, "understand"), "SAFETY_POS": ("understand", 700, "understand"),
    "SAFETY_HARD_NEG": ("understand", 930, "hard_negative"),
}
# THE FOUNDER'S MOVE (2026-12-29, point B; docs/decisions/2026-12-29_v21_t3_family_split.md): the frozen index's facts x the signed 6 / 4 / 2 wordings cannot hold the three plain answer families, 468 rows short. The rows move to other answer families WITH THE SAME NUMBER OF SHOWN FACTS:
# (from, to, shown facts, rows). Nothing else of the design changes: total, answer rows, rows by shape, abstain share, floors.
MOVES = (("ANSWER_1F", "YES_NO", 1, 285), ("ANSWER_2F", "YES_NO", 2, 61), ("ANSWER_2F", "MULTI_LIMB", 2, 60), ("ANSWER_3F", "YES_NO", 3, 31), ("ANSWER_3F", "MULTI_LIMB", 3, 31))
FAMILIES = {f: (k, n + sum(m for _a, b, _s, m in MOVES if b == f) - sum(m for a, _b, _s, m in MOVES if a == f), fl) for f, (k, n, fl) in SIGNED_FAMILIES.items()}
ANSWER_BY_SHAPE = {1: 3308, 2: 2648, 3: 1260}               # covers=true writer rows by number of shown facts
ABSTAIN_BY_SHAPE = {1: 827, 2: 662, 3: 315}                 # exactly 20.0% of the writer rows of each shape
TOPIC_ROWS = {"vat": 1215, "employment_terms": 1118, "non_citizen_rules": 837, "nssf": 790, "paye": 767, "tax_administration": 637, "company_registration": 609, "wcf": 604, "sdl": 593, "income_tax": 531,
              "withholding_tax": 338, "minimum_wage": 303, "osha": 213, "business_licence_levies": 209, "efd": 196, "trademarks_ip": 156}
