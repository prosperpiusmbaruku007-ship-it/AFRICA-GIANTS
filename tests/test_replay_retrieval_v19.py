# -*- coding: utf-8 -*-
"""The v19 stage-2 retrieval replay (eval/controls/stage2_diagnosis_2026_12_19/replay_retrieval_v19.py), tested OFFLINE with a stub embedder: the hand-mapping is well-formed, the run STOPS (exit 3, nothing uploaded) when the replay does not reproduce the recorded run, and it never uploads without the Kaggle secret."""
import json, os, sys, types
import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")


def _stub(monkeypatch):
    class FakeST:
        def __init__(self, *a, **k): pass
        def encode(self, xs): return np.array([np.random.default_rng(abs(hash(x)) % 2**32).standard_normal(768).astype("float32") for x in xs])
    mod = types.ModuleType("sentence_transformers"); mod.SentenceTransformer = FakeST
    monkeypatch.setitem(sys.modules, "sentence_transformers", mod)
    monkeypatch.syspath_prepend(D); monkeypatch.syspath_prepend(REPO)
    monkeypatch.chdir(REPO)


def test_the_hand_mapping_is_well_formed():
    m = json.load(open(os.path.join(D, "expected_fact_map.json"), encoding="utf-8"))
    ids = json.load(open(os.path.join(D, "s19_judge_out.json"), encoding="utf-8"))["v19"]["row_ids"]["live_right_model_wrong"]
    rows = {k: v for k, v in m.items() if not k.startswith("_")}
    assert set(rows) == set(ids) and len(rows) == 86
    keys = set(json.load(open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8")) and __import__("scripts.precompute_rag_embeddings", fromlist=["x"]).build_fact_texts()[1])
    for i, v in rows.items():
        assert v in ("ABSENT", "UNCLEAR") or (isinstance(v, list) and v and all(k in keys for k in v)), i
        assert m["_reasons"][i], "every row carries its reason"
    c = {"mapped": sum(isinstance(v, list) for v in rows.values()), "ABSENT": sum(v == "ABSENT" for v in rows.values()), "UNCLEAR": sum(v == "UNCLEAR" for v in rows.values())}
    assert c == m["_counts"] == {"mapped": 51, "ABSENT": 20, "UNCLEAR": 15}
    assert "NEVER author or word v20 facts" in m["_authorship_note"]


def test_the_run_stops_and_uploads_nothing_when_the_replay_does_not_reproduce_the_recorded_run(monkeypatch):
    _stub(monkeypatch)
    import replay_retrieval_v19 as R
    with pytest.raises(SystemExit) as e:
        R.main()
    assert e.value.code == 3
    assert os.path.exists(os.path.join(REPO, "retrieval_replay_v19_STOPPED.json"))
    assert not os.path.exists(os.path.join(REPO, "retrieval_replay_v19.json")), "a stopped run must not write the results file"
    os.remove(os.path.join(REPO, "retrieval_replay_v19_STOPPED.json"))


def test_no_upload_without_the_kaggle_secret_even_with_an_ambient_token(monkeypatch, capsys):
    _stub(monkeypatch)
    monkeypatch.setenv("HF_TOKEN", "hf_AMBIENT_MUST_NOT_BE_USED")
    import replay_retrieval_v19 as R
    R.main(enforce_agreement=False)
    out = capsys.readouterr().out
    assert "NOTHING uploaded" in out and "uploaded stage2_v19" not in out
    os.remove(os.path.join(REPO, "retrieval_replay_v19.json"))
