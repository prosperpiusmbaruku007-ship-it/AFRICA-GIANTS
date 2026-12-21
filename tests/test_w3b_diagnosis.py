# -*- coding: utf-8 -*-
"""Pins the committed W3b FAIL diagnosis (2026-12-21) to the founder's uploaded run, so the decision note's numbers cannot drift from the artifacts, and checks the exact-selected-set cell exists and compiles."""
import json
import os
import py_compile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _j(p):
    return json.load(open(os.path.join(REPO, p), encoding="utf-8"))


def test_the_diagnosis_totals_match_the_uploaded_run():
    run, dg = _j("eval/results/w3b_retrieval_measure_2026_12_21.json"), _j("eval/results/w3b_diagnosis_2026_12_21.json")
    b = run["bars"]["b_zero_controls_lose_rank1"]
    assert run["verdict"].startswith("AT LEAST ONE BAR FAILS") and (b["controls"], b["lost"]) == (243, 77) and not b["pass"]
    assert run["bars"]["a_targets_selected_at_least_as_many_as_v19"]["pass"] and run["bars"]["c_r15_guards_already_pass"]["pass"]
    assert dg["lost"]["n"] == 77 and dg["unchanged_sanity"]["n"] == 166
    assert sorted(r["id"] for r in dg["lost_rows"]) == sorted(b["lost_ids"])
    assert dg["lost"]["b_v19_key_status"] == {"REWRITTEN": 44, "UNCHANGED": 27, "REMOVED": 6}
    assert dg["lost"]["c_same_family"] + dg["lost"]["c_different_family"] == 77 and dg["lost"]["d_lead_added_in_v20"] == 55
    assert all(m["took"] >= 2 for m in dg["magnets_ge2"]) and dg["magnets_ge2"][0]["key"] == "vat_required_from_first_day_of_month"


def test_no_eval_row_text_in_the_committed_diagnosis_and_the_cell_compiles():
    blob = open(os.path.join(REPO, "eval/results/w3b_diagnosis_2026_12_21.json"), encoding="utf-8").read()
    assert "question_sw" not in blob and "answer" not in blob.lower()
    py_compile.compile(os.path.join(REPO, "eval/controls/w3b_selected_set_2026_12_21.py"), doraise=True)
    doc = open(os.path.join(REPO, "kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md"), encoding="utf-8").read()
    cell = doc.split("```python")[1].split("```")[0]
    assert "w3b_selected_set_2026_12_21 as W" in cell and "NOT RUN" in doc
    assert not any(ln.lstrip().startswith(("!", "%")) for ln in cell.splitlines())
