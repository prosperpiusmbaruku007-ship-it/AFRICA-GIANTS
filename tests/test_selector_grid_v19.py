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


def test_the_cell_stops_when_the_baseline_does_not_reproduce_and_uploads_nothing(monkeypatch):
    _stub(monkeypatch)
    import selector_grid_v19 as G
    with pytest.raises(SystemExit) as e:
        G.main()
    assert e.value.code == 3
    assert os.path.exists(os.path.join(REPO, "selector_grid_STOPPED.json")) and not os.path.exists(os.path.join(REPO, "selector_grid_v19.json"))
    os.remove(os.path.join(REPO, "selector_grid_STOPPED.json"))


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
