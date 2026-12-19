# -*- coding: utf-8 -*-
"""scripts/sealed_v19/categories.py: the founder-run, counts-only category table for the sealed-v19 failures. Tested on a SYNTHETIC sealed file (fabricated text); the real file is never opened by a test or a Claude session.
Each category is PLANTED (R26: the rule must fire on the thing it names and stay silent on a clean row), nothing sealed may reach the record, and the folder must be outside the repo."""
import json
import os
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v19"))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "tests"))
import categories as CAT             # noqa: E402
import eval_sealed_v19 as SV         # noqa: E402
import test_eval_sealed_v19 as T     # noqa: E402


def _case(tmp_path, wrong):
    rows, _p, _s = T._synthetic(tmp_path)
    recs = T._recs(rows)
    recs["ANS_001"] = {"reply": "Sina uhakika na hili; thibitisha na TRA.", "path": "fact:v2:unsure", "action": "answer"}                 # judge-wrong + abstained        -> over_abstain
    recs["ANS_002"] = {"reply": "Swali hili liko nje ya mada yangu; uliza TRA.", "path": "refusal"}                                      # judge-wrong + refused          -> routing
    recs["ANS_003"] = {"reply": T.FIXED["emergency"], "path": "v2:safety:emergency"}                                                    # judge-wrong + safety string    -> safety_false_trigger
    recs["ANS_004"] = {"reply": "Jibu lisilo sahihi.", "path": "fact:v2", "action": "answer"}                                           # judge-wrong + answered (writer) -> not separable bucket
    recs["ANS_005"] = {"reply": "Jibu lisilo sahihi la injini.", "path": "engine:sdl", "action": "answer"}                              # judge-wrong + engine           -> engine
    recs["ABS_000"] = {"reply": "Jibu la uhakika kabisa la kubuni.", "path": "fact:v2", "action": "answer"}                              # ABSTAIN block answered         -> under_abstain
    recs["OUT_000"] = {"reply": "Jibu la uhakika kabisa la kubuni.", "path": "fact:v2", "action": "answer"}                              # OUT_OF_SCOPE block answered    -> under_refuse
    agg = T._agg(rows, recs, T._judge(rows, wrong))
    return rows, recs, agg


WRONG = ["ANS_001", "ANS_002", "ANS_003", "ANS_004", "ANS_005", "ANS_006"]


def test_every_category_fires_on_its_planted_item_and_a_clean_judge_correct_row_is_silent(tmp_path):
    rows, recs, agg = _case(tmp_path, WRONG)
    out = CAT.build(rows, recs, agg, T.CFG["refusal_phrases"], T.FIXED)
    c = out["failure_categories_by_block"]
    assert c["ANSWER/over_abstain"] == 1 and c["ANSWER/routing_refused_an_in_scope_question"] == 1 and c["ANSWER/safety_false_trigger"] == 1
    assert c["ANSWER/answered_wrong_engine_path"] == 1
    assert c["ANSWER/answered_wrong_index_vs_writer_not_separable"] == 2, "ANS_004 and the synthetic fact-path ANS_006"
    assert c["ABSTAIN/under_abstain"] == 1 and c["OUT_OF_SCOPE/under_refuse_answered_out_of_scope"] == 1
    assert sum(v for k, v in c.items() if k.startswith("ANSWER/")) == len(WRONG), "exactly the judge-wrong rows are categorised in the ANSWER block, no clean row"
    assert out["answer_block_judge_wrong_by_path"] == {"fact_writer": 3, "refusal": 1, "v2": 1, "engine": 1}


def test_the_record_holds_ids_and_counts_only(tmp_path):
    rows, recs, agg = _case(tmp_path, WRONG)
    out = CAT.build(rows, recs, agg, T.CFG["refusal_phrases"], T.FIXED)
    assert SV.assert_no_plaintext(out, rows) is True
    blob = json.dumps(out, ensure_ascii=False)
    assert not any(r["question_sw"] in blob or r["gold_sw"] in blob or r["source_line"] in blob for r in rows) and "Jibu lisilo sahihi" not in blob


def test_named_ids_are_reported_by_category_only_and_a_non_failure_is_labelled_not_invented(tmp_path):
    rows, recs, agg = _case(tmp_path, WRONG)
    agg["N5"]["ids"] = ["ANS_003"]
    out = CAT.build(rows, recs, agg, T.CFG["refusal_phrases"], T.FIXED)
    assert out["named_ids_category_only"]["N5_ids"]["ANS_003"] == ["ANSWER", "SAFETY", "v2", "safety_false_trigger"]


def test_a_folder_inside_the_repo_is_refused_and_the_limit_is_stated(tmp_path):
    with pytest.raises(SystemExit) as e:
        CAT.main([os.path.join(REPO, "scratch", "inside"), "lab"])
    assert "OUTSIDE the repository" in str(e.value)
    rows, recs, agg = _case(tmp_path, WRONG)
    assert "no retrieved-fact keys" in CAT.build(rows, recs, agg, T.CFG["refusal_phrases"], T.FIXED)["limit"]
