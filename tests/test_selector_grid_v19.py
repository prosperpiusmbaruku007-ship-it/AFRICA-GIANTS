# -*- coding: utf-8 -*-
"""W2 selector grid cell (eval/controls/stage2_diagnosis_2026_12_19/selector_grid_v19.py), tested OFFLINE with a stub embedder: it STOPS (exit 3) when the baseline does not reproduce the recorded run, the variant machinery equals the production selector at w=0 / bonus=0,
the variants do what they claim on planted scores, and nothing uploads without the Kaggle secret."""
import os, random, sys, types
import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO)


def _stub(monkeypatch):
    class FakeST:
        def __init__(self, *a, **k): pass
        def encode(self, xs): return np.array([np.random.default_rng(abs(hash(x)) % 2**32).standard_normal(768).astype("float32") for x in xs])
    mod = types.ModuleType("sentence_transformers"); mod.SentenceTransformer = FakeST
    monkeypatch.setitem(sys.modules, "sentence_transformers", mod)
    monkeypatch.chdir(REPO)


def test_variant_machinery_equals_the_production_selector_at_zero_weight_and_zero_bonus():
    import selector_grid_v19 as G
    from chike.core_v2 import phrase as PH
    rnd = random.Random(7)
    for _ in range(300):
        cos = [rnd.uniform(0.70, 0.93) for _ in range(40)]
        assert G.select_variant(cos, [0.0] * 40, set(), 0.0, 0.0) == G.select_prod(cos, 3, 0.03, 0.80, PH)
    assert (PH.MAX_FACTS, PH.SECOND_FACT_MARGIN) == (3, 0.03), "the cell restores the production constants"


def test_planted_behaviour_of_the_variants():
    import selector_grid_v19 as G
    from chike.core_v2 import phrase as PH
    cos = [0.90, 0.88, 0.86, 0.84, 0.83, 0.79] + [0.5] * 10
    assert G.select_prod(cos, 3, 0.03, 0.80, PH) == [0, 1] and G.select_prod(cos, 4, 0.08, 0.80, PH) == [0, 1, 2, 3]
    assert G.select_prod(cos, 5, 0.08, 0.76, PH) == [0, 1, 2, 3, 4] and G.select_prod(cos, 5, 0.08, 0.76, PH) != G.select_prod(cos, 3, 0.03, 0.80, PH)
    # a topic bonus can promote a row that is within the margin, never one under the raw floor
    cos2 = [0.90, 0.885, 0.70] + [0.3] * 5
    assert G.select_variant(cos2, [0.0] * 8, {1}, 0.04, 0.0)[0] == 1 and 2 not in G.select_variant(cos2, [0.0] * 8, {2}, 0.04, 0.0)
    # hybrid: a lexically strong row inside the cosine margin is promoted; a row below the floor is never shown
    bm = [0.0, 9.0, 0.0] + [0.0] * 5
    assert G.select_variant(cos2, bm, set(), 0.0, 0.7)[0] == 1
    assert G.topic_of_key("gn487a_penalty_noncitizen") == "non_citizen_rules" and G.topic_of_key("vat_standard_rate") == "vat" and G.topic_of_key("brela_business_structures") == "company_registration" and G.topic_of_key("zzz") is None


@pytest.mark.xfail(strict=False, reason="2026-12-21 (v20 package, R48): the selector grid cell is pinned to the 373-row v19 SERVED index and refuses when build_fact_texts() differs row for row; the BUILT index is now 382 rows (pending the CPU regen). Re-pin the cell when the regen lands, then delete this marker.")
def test_the_cell_stops_when_the_baseline_does_not_reproduce_and_uploads_nothing(monkeypatch):
    _stub(monkeypatch)
    import selector_grid_v19 as G
    with pytest.raises(SystemExit) as e:
        G.main()
    assert e.value.code == 3
    assert os.path.exists(os.path.join(REPO, "selector_grid_STOPPED.json")) and not os.path.exists(os.path.join(REPO, "selector_grid_v19.json"))
    os.remove(os.path.join(REPO, "selector_grid_STOPPED.json"))


@pytest.mark.xfail(strict=False, reason="2026-12-21 (v20 package, R48): the selector grid cell is pinned to the 373-row v19 SERVED index and refuses when build_fact_texts() differs row for row; the BUILT index is now 382 rows (pending the CPU regen). Re-pin the cell when the regen lands, then delete this marker.")
def test_no_upload_without_the_kaggle_secret_even_with_an_ambient_token(monkeypatch, capsys):
    _stub(monkeypatch)
    monkeypatch.setenv("HF_TOKEN", "hf_AMBIENT_MUST_NOT_BE_USED")
    import selector_grid_v19 as G
    p = G.main(strict=False)
    out = capsys.readouterr().out
    assert "NOTHING uploaded" in out and "uploaded stage2_v19" not in out
    assert any(s["label"].startswith("A max=3 margin=0.03 floor=0.80") and s["changed_params"] == 0 for s in p["settings"])
    assert all(len(s["guard_regressions"]) == 0 for s in p["settings"] if s["label"].startswith("A"))
    os.remove(os.path.join(REPO, "selector_grid_v19.json"))


def _rows_without_n_facts():
    import json
    R = json.load(open(os.path.join(REPO, "eval", "results", "runs", "qwen17_v19_vllm_awq_20261219T064144Z", "eval_out_gpu1", "gate400_vllm_awq.json"), encoding="utf-8"))["rows"]
    return {i: r["v2"]["phrase"] for i, r in R.items() if "best_score" in ((r.get("v2") or {}).get("phrase") or {}) and "n_facts" not in r["v2"]["phrase"]}


def test_the_two_kaggle_stop_rows_are_phrase_errors_and_the_refined_implied_rule_models_them():
    """2026-12-20 Kaggle stop at cb731ec: implied 81 of 83. The 2 failures are eval_012 and eval_201: the writer WAS reached (phrase.run returns phrase_error only after select_facts and locality.coverage passed and the model was called),
    but its JSON failed to parse, so no `covers` was ever stored. The old rule required `covers`; this pins the cause, the control (old rule fails on exactly these two) and the fix."""
    import selector_grid_v19 as G
    rows = _rows_without_n_facts()
    assert len(rows) == 83
    whys = {}
    for i, p in rows.items():
        k = "phrase_error" if p["why"].startswith("phrase_error:") else p["why"]
        whys[k] = whys.get(k, 0) + 1
    assert whys == {"model_says_not_covered": 51, "checker_rejected": 30, "phrase_error": 2}
    old_rule_fails = sorted(i for i, p in rows.items() if "covers" not in p)
    assert old_rule_fails == ["eval_012", "eval_201"], "positive control: the old rule (needs a stored covers) fails on exactly these two rows"
    cov_ok, cov_bad = (lambda q, f: (True, [])), (lambda q, f: (False, ["subject_not_in_facts:x"]))
    for i in ("eval_012", "eval_201"):
        assert rows[i]["why"] == "phrase_error:JSONDecodeError" and "covers" not in rows[i]
        assert G.implied_check(rows[i], ["a fact"], "q", cov_ok) is True
        assert G.implied_check(rows[i], [], "q", cov_ok) is False, "writer reached but the replay shows no fact: a real difference, must fail"
        assert G.implied_check(rows[i], ["a fact"], "q", cov_bad) is False, "coverage failing on the replayed facts contradicts a reached writer: must fail"
    assert all(G.implied_check(p, ["a fact"], "q", cov_ok) for p in rows.values()), "every one of the 83 stored implied rows is consistent with its own route when the replay shows facts that pass coverage"


def test_implied_rule_follows_the_other_production_routes_and_fails_closed():
    import selector_grid_v19 as G
    ok, bad = (lambda q, f: (True, [])), (lambda q, f: (False, ["subject_not_in_facts:x"]))
    assert G.implied_check({"why": "below_floor"}, [], "q", ok) is True and G.implied_check({"why": "below_floor"}, ["x"], "q", ok) is False
    assert G.implied_check({"why": "uncovered:subject_not_in_facts:vat"}, ["x"], "q", bad) is True and G.implied_check({"why": "uncovered:subject_not_in_facts:vat"}, ["x"], "q", ok) is False
    for w in ("bad_shape", "model_says_not_covered", "checker_rejected"):
        assert G.implied_check({"why": w}, ["x"], "q", ok) is True and G.implied_check({"why": w}, ["x"], "q", bad) is False
    assert G.implied_check({"why": "something_new"}, ["x"], "q", ok) is False and G.implied_check({}, ["x"], "q", ok) is False and G.implied_check(None, ["x"], "q", ok) is False
