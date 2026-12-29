# -*- coding: utf-8 -*-
"""The stage-2 disclosure of the gate rows v21's retrieval work was aimed at (founder, 2026-12-28): report only, no bar reads it. And the alias wordings never enter training data."""
import glob
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_targeted_rows as T                                               # noqa: E402


def test_the_list_is_the_recorded_not_retrieved_and_not_selected_rows():
    hand = json.load(open(os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "hand_map_judge_wrong_out.json"), encoding="utf-8"))["rows"]
    rows = T.targeted_rows()
    assert set(rows) == {i for i, r in hand.items() if r["category"] in ("not_in_top4", "in_top4_not_selected")} and len(rows) == 18
    assert sum(r["alias_target"] for r in rows.values()) == 13 and not rows["eval_080"]["alias_target"]


def test_the_block_separates_targeted_from_the_rest_and_never_hides_a_missing_row():
    v = {"eval_%03d" % i: True for i in range(1, 401)}
    v.update(eval_029=False, eval_003=None, eval_001=False)
    b = T.block(v)
    assert b["all"] == {"correct": 397, "judged": 399, "n": 400} and b["targeted"] == {"correct": 16, "judged": 17, "n": 18}
    assert b["not_targeted"] == {"correct": 381, "judged": 382, "n": 382}
    del v["eval_057"]
    assert T.block(v)["targeted"] == {"correct": 15, "judged": 16, "n": 18} and T.block(v)["rows"]["eval_057"] == "NOT MEASURED"
    text = T.format_block(b)
    assert "REPORT ONLY" in text and all(i in text for i in T.targeted_rows()) and "eval_076" in text


def test_the_report_template_lists_every_targeted_row():
    doc = open(os.path.join(REPO, "docs", "stage2_v21_report_template.md"), encoding="utf-8").read()
    assert all("| `%s` |" % i in doc for i in T.targeted_rows()) and "no bar" in doc.lower()


def test_no_alias_wording_is_in_any_v21_training_file_and_the_check_can_fire():
    files = [f for f in glob.glob(os.path.join(REPO, "datasets", "qwen17*v21*", "*.jsonl"))]
    assert files, "no v21 dataset file found: the check would pass on nothing"
    for f in files:
        with open(f, encoding="utf-8") as fh:
            T.assert_no_alias_wordings((json.loads(x) for x in fh if x.strip()), f)
    w = T.alias_wordings()[0]
    with pytest.raises(ValueError, match="alias wording"):
        T.assert_no_alias_wordings([{"messages": [{"role": "user", "content": "Habari, " + w.upper() + "?"}]}], "plant")
    assert len(T.alias_wordings()) == 38, "35 kept wordings, and the dropped and replaced ones too"
