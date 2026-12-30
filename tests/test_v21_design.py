# -*- coding: utf-8 -*-
"""scripts/qwen17/design_v21.py equals the signed master plan's tables (section B2), so the code cannot drift from what the founder signed."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import design_v21 as DS  # noqa: E402

PLAN = open(os.path.join(REPO, "docs", "decisions", "2026-12-28_v21_master_plan.md"), encoding="utf-8").read()
B2 = PLAN[PLAN.index("### B2. Targets"):PLAN.index("### B3. Register floors")]
ROW = {"ANSWER_1F": "ANSWER single-fact", "ANSWER_2F": "ANSWER two-fact", "ANSWER_3F": "ANSWER three-fact", "COMPUTE": "COMPUTE from", "YES_NO": "YES/NO and", "MULTI_LIMB": "MULTI-LIMB", "PARTIAL": "PARTIAL (", "TWIN": "FULL-COVERAGE TWIN",
       "TOPIC_FLOOR_IP": "topic floor, trademarks_ip", "ABSTAIN_H08": "ABSTAIN: H08", "ABSTAIN_ADJACENT": "ABSTAIN: ADJACENT", "ABSTAIN_SCOPE_TRAP": "ABSTAIN: SCOPE_TRAP", "ABSTAIN_UNRELATED": "ABSTAIN: UNRELATED", "ABSTAIN_GROUP": "ABSTAIN: group", "ABSTAIN_NO_ROW": "ABSTAIN: no def",
       "U": "U topic", "RT": "RT engine", "CV": "CV memory", "SC": "SC scope", "ABTN": "AB + TN", "SAFETY_POS": "SAFETY positives", "SAFETY_HARD_NEG": "SAFETY hard negatives"}


def _target(label):
    hit = [ln for ln in B2.splitlines() if ln.startswith("| " + label)]
    assert len(hit) == 1, (label, len(hit))
    return int(re.sub(r"\D", "", hit[0].split("|")[2]))


def test_every_family_target_is_the_plan_table():
    assert set(ROW) == set(DS.SIGNED_FAMILIES)
    assert {f: _target(lab) for f, lab in ROW.items()} == {f: v[1] for f, v in DS.SIGNED_FAMILIES.items()}


def test_the_founders_move_changes_the_split_between_answer_families_and_nothing_else():
    assert set(DS.FAMILIES) == set(DS.SIGNED_FAMILIES) and all(DS.FAMILIES[f][::2] == DS.SIGNED_FAMILIES[f][::2] for f in DS.FAMILIES)
    plain = {"ANSWER_1F": 1, "ANSWER_2F": 2, "ANSWER_3F": 3}
    for a, b, shown, rows in DS.MOVES:
        assert plain[a] == shown and rows > 0 and b in (("YES_NO", "COMPUTE") if shown == 1 else ("YES_NO", "COMPUTE", "MULTI_LIMB"))
    assert sum(m[3] for m in DS.MOVES) == 475
    diff = {f: DS.FAMILIES[f][1] - DS.SIGNED_FAMILIES[f][1] for f in DS.FAMILIES}
    assert {f: d for f, d in diff.items() if d} == {"ANSWER_1F": -292, "ANSWER_2F": -121, "ANSWER_3F": -62, "YES_NO": 384, "MULTI_LIMB": 91}
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-29_v21_t3_family_split.md"), encoding="utf-8").read()
    for f in DS.FAMILIES:
        assert "| %s | %s | %s |" % (f, format(DS.SIGNED_FAMILIES[f][1], ","), format(DS.FAMILIES[f][1], ",")) in doc, f


def test_the_totals_shapes_and_the_twenty_percent_abstain_share():
    by = {k: sum(v[1] for v in DS.FAMILIES.values() if v[0] == k) for k in ("answer", "abstain", "understand")}
    assert by == {"answer": 7216, "abstain": 1804, "understand": 6180} and sum(by.values()) == DS.TOTAL
    assert sum(DS.ANSWER_BY_SHAPE.values()) == by["answer"] and sum(DS.ABSTAIN_BY_SHAPE.values()) == by["abstain"]
    for n in (1, 2, 3):
        assert DS.ABSTAIN_BY_SHAPE[n] * 5 == DS.ANSWER_BY_SHAPE[n] + DS.ABSTAIN_BY_SHAPE[n]
    assert "3,308 (1-fact) / 2,648 (2-fact) / 1,260 (3-fact)" in B2 and "827 / 662 / 315 = 1,804" in B2


def test_the_topic_rows_are_the_plan_table():
    got = {m.group(1): int(m.group(2).replace(",", "")) for m in re.finditer(r"^\| (\w+) \| [\d.]+% \| \**([\d,]+)", B2, re.M)}
    assert got == DS.TOPIC_ROWS


def test_the_floors_are_the_founders_plus_four():
    assert DS.FOUNDER_FLOOR == {"writer": 35, "understand": 50, "hard_negative": 60} and DS.MEASURED_FLOOR == {"writer": 39, "understand": 54, "hard_negative": 64}
