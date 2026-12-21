# -*- coding: utf-8 -*-
"""The W3b retrieval measurement (eval/controls/w3b_retrieval_measure_2026_12_21.py), tested OFFLINE with a stub embedder: its decision rule fires both ways (R26), its populations and pins are the committed ones, it never
uses a copy of the production selector, and it STOPS (exit 3, nothing uploaded, nothing written) when the baseline arm does not reproduce the recorded v19 run, which a random-embedding stub cannot."""
import hashlib
import json
import os
import re
import subprocess
import sys
import types

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
import w3b_retrieval_measure_2026_12_21 as W  # noqa: E402


def _t(sel19, sel20):
    return {"v19_selected": sel19, "v20_selected": sel20}


def test_the_decision_rule_passes_a_clean_case_and_each_bar_fires_when_planted():
    targets = {"a": _t(True, True), "b": _t(False, True), "c": _t(False, False)}
    controls = {"x": {"lost": False}, "y": {"lost": False}}
    bars, verdict = W.evaluate_bars(targets, controls, True)
    assert verdict == "ALL THREE BARS PASS" and bars["a_targets_selected_at_least_as_many_as_v19"] == {"v19": 1, "v20": 2, "pass": True}
    # (a) fires: v20 selects fewer than v19
    bars, verdict = W.evaluate_bars({"a": _t(True, False), "b": _t(False, True), "c": _t(True, False)}, controls, True)
    assert not bars["a_targets_selected_at_least_as_many_as_v19"]["pass"] and "a_targets" in verdict
    # (a) EQUAL is a pass ("at least as many")
    assert W.evaluate_bars({"a": _t(True, True)}, controls, True)[0]["a_targets_selected_at_least_as_many_as_v19"]["pass"]
    # (b) fires on ONE lost control, and names it
    bars, verdict = W.evaluate_bars(targets, {"x": {"lost": False}, "y": {"lost": True}}, True)
    assert not bars["b_zero_controls_lose_rank1"]["pass"] and bars["b_zero_controls_lose_rank1"]["lost_ids"] == ["y"] and "b_zero" in verdict
    # (c) fires when the landing verification is not VERIFIED
    bars, verdict = W.evaluate_bars(targets, controls, False)
    assert not bars["c_r15_guards_already_pass"]["pass"] and "c_r15" in verdict


def test_the_populations_are_the_committed_ones():
    tg = json.load(open(os.path.join(REPO, W.TARGET_FILE), encoding="utf-8"))["rows"]
    J = json.load(open(os.path.join(REPO, W.D, "s19_judge_out.json"), encoding="utf-8"))["v19"]["row_ids"]
    want = sorted(i for i in J["wrong"] if i not in J["queue"] and J["wrong"][i][0] == "wrong_fact_retrieved")
    assert sorted(tg) == want and len(tg) == W.EXPECT_TARGETS == 15
    for i, r in tg.items():
        assert r["expected_keys"] and r["source"], i
    live = {r["id"]: r for r in json.load(open(os.path.join(REPO, W.LIVE_GATE), encoding="utf-8"))["rows"]}
    controls = [i for i, r in live.items() if r["pass"] and i not in set(J["live_right_model_wrong"]) and i not in J["wrong"] and i not in J["queue"]]
    assert len(controls) == W.EXPECT_CONTROLS == 243 and not set(controls) & set(tg)


def test_every_expected_key_is_a_real_key_of_the_v19_or_the_v20_index():
    from scripts.precompute_rag_embeddings import build_fact_texts
    keys = set(build_fact_texts()[1]) | set(json.load(open(os.path.join(REPO, "scripts", "v20_index_rows.json"), encoding="utf-8"))["removed"])
    tg = json.load(open(os.path.join(REPO, W.TARGET_FILE), encoding="utf-8"))["rows"]
    for i, r in tg.items():
        for k in r["expected_keys"]:
            assert k in keys, (i, k)
    for removed, successors in W.REMOVED_SUCCESSORS.items():
        assert removed in json.load(open(os.path.join(REPO, "scripts", "v20_index_rows.json"), encoding="utf-8"))["removed"] and set(successors) <= keys


def test_resolve_rows_follows_a_removed_key_to_its_successors_and_only_those():
    keys = ["a", "vat_registration_threshold_annual", "b", "vat_registration_threshold_six_months"]
    assert W.resolve_rows("vat_registration_threshold", keys) == [1, 3]
    assert W.resolve_rows("a", keys) == [0]
    assert W.resolve_rows("course_fee", keys) == [], "a removed key with no successor can never be selected"


def test_the_pins_are_the_committed_index_files():
    # 2026-12-21 (v20.1 landing): the v20 pins are the LANDED 381-row index, read from git (efc157e); the working tree now holds the 383-row v20.1 index
    for label, pins, getter in (("v20", W.V20_PINS, lambda f: subprocess.run(["git", "show", "efc157e:kaggle/" + f], cwd=REPO, capture_output=True, check=True).stdout),
                                ("v19", W.V19_PINS, lambda f: subprocess.run(["git", "show", W.V19_COMMIT + ":kaggle/" + f], cwd=REPO, capture_output=True, check=True).stdout)):
        assert hashlib.sha256(getter("rag_facts_text.json")).hexdigest().startswith(pins[0]), label
        assert hashlib.sha256(getter("rag_embeddings.npy")).hexdigest().startswith(pins[1]), label
    assert len(json.loads(subprocess.run(["git", "show", "efc157e:kaggle/rag_facts_text.json"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8"))) == W.V20_PINS[2] == 381


def test_the_measurement_calls_the_production_selector_and_never_a_copy():
    src = open(os.path.join(REPO, "eval", "controls", "w3b_retrieval_measure_2026_12_21.py"), encoding="utf-8").read()
    assert "from chike.core_v2 import phrase as PH" in src and "PH.select_facts(" in src and "def select_facts" not in src
    assert "os.environ" not in src.split("def main")[1], "no environment-token fallback anywhere in the measurement"
    assert not re.search(r'print\([^)]*texts\[[^\]]+\]\[', src), "row text must never be printed"


def test_the_run_REFUSES_on_the_383_row_checkout_after_the_v20_1_landing(monkeypatch, capsys):
    """After the landing the working tree holds the 383-row index, so the recorded instrument (pinned to the 381-row index) must REFUSE rather than measure the wrong system."""
    monkeypatch.chdir(REPO)
    monkeypatch.setattr(W, "REPO_DIR", REPO)
    with pytest.raises(SystemExit) as e:
        W.main()
    assert isinstance(e.value.code, str) and e.value.code.startswith("REFUSED: the index in this checkout is not the pinned R15 v20 index")


def test_the_run_STOPS_with_exit_3_when_the_baseline_arm_does_not_reproduce_the_recorded_run(monkeypatch, capsys, tmp_path):
    """A random-embedding stub cannot reproduce the recorded v19 run, so the R24 precondition must stop the run: exit 3, no output file, nothing uploaded."""
    class FakeST:
        def __init__(self, *a, **k): pass
        def encode(self, xs): return np.array([np.random.default_rng(abs(hash(x)) % 2**32).standard_normal(768).astype("float32") for x in xs])
    mod = types.ModuleType("sentence_transformers"); mod.SentenceTransformer = FakeST
    monkeypatch.setitem(sys.modules, "sentence_transformers", mod)
    monkeypatch.chdir(REPO)
    monkeypatch.setattr(W, "REPO_DIR", REPO)
    for name in ("rag_facts_text.json", "rag_embeddings.npy"):      # point the instrument at the LANDED 381-row index (git efc157e): the checkout now holds the 383-row index
        (tmp_path / name).write_bytes(subprocess.run(["git", "show", "efc157e:kaggle/" + name], cwd=REPO, check=True, capture_output=True).stdout)
    monkeypatch.setattr(W, "V20_TEXT_PATH", str(tmp_path / "rag_facts_text.json"))
    monkeypatch.setattr(W, "V20_EMB_PATH", str(tmp_path / "rag_embeddings.npy"))
    with pytest.raises(SystemExit) as e:
        W.main()
    assert e.value.code == 3
    out = capsys.readouterr().out
    assert "STOP: THE v19 ARM DOES NOT REPRODUCE THE RECORDED RUN" in out and "uploaded" not in out
    assert not os.path.exists(os.path.join(REPO, "w3b_retrieval_measure.json"))


def test_the_run_doc_cell_is_pure_python_one_cell_and_points_at_the_committed_script():
    doc = open(os.path.join(REPO, "kaggle", "RUN_W3B_MEASURE_2026_12_21.md"), encoding="utf-8").read()
    cells = re.findall(r"```python\n(.*?)```", doc, re.S)
    assert len(cells) == 1, "exactly ONE cell"
    import ast
    ast.parse(cells[0])
    assert not [l for l in cells[0].splitlines() if l.lstrip().startswith(("!", "%"))], "no ! or % lines"
    assert "w3b_retrieval_measure_2026_12_21" in cells[0] and "AFRICA-GIANTS.git" in cells[0]
    for needle in ("Accelerator: None", "Internet: On", "AFRICA_GIANTS", "(a)", "(b)", "(c)"):
        assert needle in doc, needle


def test_removed_key_map_is_the_13_removed_keys_and_is_pinned():
    """2026-12-21 (founder, before any result): each removed key is MOVED (named successors) or DROPPED (NONE), decided from the package's recorded reasons. Pins the map, its coverage of v20_index_rows.json 'removed', that
    every successor is a key of the landed 381-row index, and that the map is printed first in main()."""
    removed = json.load(open(os.path.join(REPO, "scripts", "v20_index_rows.json"), encoding="utf-8"))["removed"]
    assert sorted(k for k, _, _, _ in W.REMOVED_MAP) == sorted(removed) and len(removed) == 13
    assert all(why and src for _, _, why, src in W.REMOVED_MAP)
    assert {k: s for k, s, _, _ in W.REMOVED_MAP} == {
        "vat_registration_threshold": ["vat_registration_threshold_annual", "vat_registration_threshold_six_months"],
        "gn487a_transitional_provision": ["gn487a_licensing_authority_no_issue_renew"],
        "paye_all_bands_sequence": ["paye_bands_monthly_2025_26"],
        "gn487a_salon_exception": ["gn487a_prohibited_activity_4"],
        "council_service_levy_non_corporate_conflict": ["council_service_levy_who_pays_threshold", "council_service_levy_non_corporate_schedule_conflict_current"],
        "brela_partnership_registration": [], "_unresolved_items": [], "brave_search_blocked_tanzania": [], "BRELA_fees_hedge": [], "course_fee": [],
        "minimum_contribution_months_health_insurance": [], "beneficial_owner_information_penalty_maximum": [], "trademark_renewal_period": []}
    assert set(W.REMOVED_SUCCESSORS) == {k for k, s, _, _ in W.REMOVED_MAP if s}
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    from precompute_rag_embeddings import build_fact_texts
    keys = set(build_fact_texts()[1])
    assert all(s in keys for ss in W.REMOVED_SUCCESSORS.values() for s in ss) and not (set(removed) & keys)
    body = open(os.path.join(REPO, "eval", "controls", "w3b_retrieval_measure_2026_12_21.py"), encoding="utf-8").read()
    assert "    print_removed_map()\n" in body.split("def main():", 1)[1][:300]
