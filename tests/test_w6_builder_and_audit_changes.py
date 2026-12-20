# -*- coding: utf-8 -*-
"""The builder / audit changes that follow the approved W6 spec (founder, 2026-12-20): the dataset-level abstain ceiling (H14), the property-rule exemption and floors in the build report, and the four new grid axes. NO v20 rows exist; these tests plant both directions."""
import os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17")); sys.path.insert(0, REPO)
import audit_dataset as A  # noqa: E402
import outputs as O  # noqa: E402


NOOP = [("noop", lambda r, B: [])]       # `checks=[]` is falsy and would fall back to the full CHECKS list


def _rows(n_ab, n_an, f="train.jsonl"):
    base = {"kind": "answer", "answer": "jibu", "question": "swali", "id": "p", "_file": f}          # the fields a real row carries (the audit's capture-date loop reads `answer`)
    return [dict(base, covers=False) for _ in range(n_ab)] + [dict(base, covers=True) for _ in range(n_an)]


def test_the_ceiling_fails_above_20_percent_passes_at_or_below_and_ignores_the_valid_file():
    assert A.abstain_ceiling(_rows(25, 75))["ok"] is False
    assert A.abstain_ceiling(_rows(21, 79))["ok"] is False and A.abstain_ceiling(_rows(20, 80))["ok"] is True and A.abstain_ceiling(_rows(16, 84))["ok"] is True
    assert A.abstain_ceiling(_rows(90, 10, "valid.jsonl") + _rows(10, 90))["ok"] is True, "only the TRAIN file is bounded"
    assert A.abstain_ceiling([])["ok"] is True and A.abstain_ceiling([{"kind": "understand"}])["share"] is None, "nothing to bound is not a failure"


def test_the_ceiling_reproduces_the_v19_figure_on_the_real_dataset():
    r = A.abstain_ceiling(A.load_rows(os.path.join(REPO, "datasets", "qwen17_v19")))
    assert (r["answer_rows"], r["abstain_rows"]) == (3896, 654) and r["share"] == 0.1679 and r["ok"] is True, r


def test_the_audit_counts_a_ceiling_breach_as_a_build_failure_and_a_clean_set_as_none():
    rep = A.audit(_rows(30, 70), None, checks=NOOP)
    assert rep["failures"] == 1 and rep["dataset_checks"]["H14_abstain_ceiling"]["ok"] is False, "build_dataset exits non-zero on audit failures"
    rep = A.audit(_rows(10, 90), None, checks=NOOP)
    assert rep["failures"] == 0 and rep["dataset_checks"]["H14_abstain_ceiling"]["ok"] is True


def test_floors_and_property_rules_in_the_build_report():
    assert O.FLOOR_OVERRIDES["H10"] == 200 and O.FLOOR_OVERRIDES["SF14"] == 100
    assert O.PROPERTY_RULES == {"H11", "H13", "H14"} and not (O.PROPERTY_RULES & set(O.FLOOR_OVERRIDES)), "a property rule has no floor to override"
    assert O.FLOOR_OVERRIDES["AN09"] == 15 and O.FLOOR_OVERRIDES["H06"] == 30, "the earlier founder floors are untouched"


def test_the_new_grid_axes_read_the_balance_of_answer_and_abstain_rows():
    facts = ["Ritani za SDL zinawasilishwa ifikapo tarehe 7 ya mwezi unaofuata."]
    high = {"kind": "answer", "covers": False, "question": "ritani za SDL zinawasilishwa wapi mwezi unaofuata", "facts": facts}
    low = {"kind": "answer", "covers": True, "question": "kiwango cha adhabu ya NSSF ni asilimia ngapi", "facts": facts}
    assert O.overlap_band(high) == "high >=0.4" and O.overlap_band(low) == "low <0.2"
    assert O.target_by_band(high) == "abstain / high >=0.4" and O.target_by_band(low) == "answer / low <0.2"
    assert O.overlap_band({"kind": "understand", "question": "x"}) == "-" and O.target_by_band({"kind": "answer", "covers": True, "question": "x", "facts": []}) == "-"
    assert O._ZNZ.search("kodi ya zuio ya unguja") and not O._ZNZ.search("kodi ya zuio ya mwajiri")
