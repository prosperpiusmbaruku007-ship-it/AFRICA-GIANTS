# -*- coding: utf-8 -*-
"""The v21 tier-2 classifier: the relayed result against the frozen data and the signed rule, and the refusal of any other artifact by the two loaders' entry points."""
import collections
import hashlib
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")) if p not in sys.path]
import make_v21_notebook as NB  # noqa: E402
import make_v21_stage2_sources as MS  # noqa: E402
import tier2_v21 as T2  # noqa: E402
import v21_dev_run as D  # noqa: E402
import w5_train_classifier_v21 as W5  # noqa: E402


def _json(*rel):
    with io.open(os.path.join(REPO, *rel), encoding="utf-8") as f:
        return json.load(f)


REC, PIN = _json("eval", "results", "w5_classifier_v21.json"), _json("scripts", "qwen17", "v21_stage2_pin.json")


def test_the_pin_is_the_relayed_result():
    assert (PIN["tier2_tau"], PIN["tier2_artifact_sha256"], PIN["tier2_hf_commit"]) == (REC["tau"], REC["artifact_sha256"], REC["hf_commit"])
    assert (T2.HF_REPO, T2.ARTIFACT_PATH, T2.HF_COMMIT, T2.ARTIFACT_SHA256, T2.TRAIN_SHA256, T2.record_tau()) == (REC["hf_repo"], REC["hf_artifact_path"], REC["hf_commit"], REC["artifact_sha256"], REC["train_sha256"], REC["tau"])
    assert not [m for m in NB.missing(PIN) if "tier2" in m]


def test_the_result_agrees_with_the_frozen_train_file_and_the_signed_rule():
    """5-fold CV, the LARGEST threshold with out-of-fold recall >= 0.99: with 361 positives exactly 3 may be missed; the next larger threshold misses 4."""
    import w5_option_a_offline as H
    assert W5.sha256_file(os.path.join(REPO, W5.TRAIN_PATH)) == REC["train_sha256"] == PIN["train_jsonl_sha256"]
    rows = [json.loads(l) for l in io.open(os.path.join(REPO, W5.TRAIN_PATH), encoding="utf-8") if l.strip()]
    X, y = W5.build_training_set(rows, H.frame_of, H.user_text)
    c = dict(collections.Counter(y))
    assert len(X) == REC["training_rows"] == 15200 and c == REC["class_counts"]
    n = c["emergency"] + c["self_harm"]
    k = int(n * (1 - H.RECALL_TARGET) + 1e-9)
    assert (n, k, H.RECALL_TARGET, W5.N_FOLDS) == (361, 3, 0.99, REC["n_folds"])
    assert round((n - k) / n, 4) == REC["oof_recall"] >= 0.99 > (n - k - 1) / n
    assert 0 <= REC["oof_false_positives"] <= c["other"]


def _files(tmp_path, art=b"another classifier", **res):
    a, r = tmp_path / "a.joblib", tmp_path / "r.json"
    a.write_bytes(art)
    import sklearn
    r.write_text(json.dumps(dict({"tau": REC["tau"], "train_sha256": REC["train_sha256"], "versions": {"scikit_learn": sklearn.__version__}}, **res)), encoding="utf-8")
    calls = []

    def download(repo, name, revision, token=None):
        calls.append((repo, name, revision))
        return str(r if name.endswith(".json") else a)
    return download, calls


@pytest.fixture
def no_unpickle(monkeypatch):
    import joblib
    monkeypatch.setattr(joblib, "load", lambda p: pytest.fail("a refused artifact was opened"))


@pytest.mark.parametrize("entry", ["dev", "stage2"])
def test_another_artifact_is_refused_by_both_before_it_is_opened(tmp_path, monkeypatch, no_unpickle, entry):
    download, calls = _files(tmp_path)
    monkeypatch.setattr(T2, "default_downloader", download)
    monkeypatch.setattr(T2.load_classifier, "__defaults__", (None, download, None, None))
    with pytest.raises(T2.Tier2Refusal, match="not the pinned 2f9ce5c6a4ad"):
        D.tier2_scores({"items": []}, REPO, "t") if entry == "dev" else T2.load_classifier(token="t")
    assert calls[0] == (REC["hf_repo"], REC["hf_artifact_path"], REC["hf_commit"])


@pytest.mark.parametrize("res,word", [({"tau": 0.0533}, "tau in the results file"), ({"train_sha256": "0" * 64}, "not for the v21 train split"), ({"versions": {"scikit_learn": "0.1"}}, "scikit-learn")])
def test_another_results_file_is_refused(tmp_path, monkeypatch, no_unpickle, res, word):
    download, _ = _files(tmp_path, **res)
    monkeypatch.setattr(T2, "ARTIFACT_SHA256", hashlib.sha256(b"another classifier").hexdigest())
    with pytest.raises(T2.Tier2Refusal, match=word):
        T2.load_classifier(download=download)


def test_both_runs_read_this_pin():
    """the DEV check goes through tier2_v21.load; the real stage-2 notebook imports tier2_v21, whose hashes come from the pin file."""
    assert "tier2_v21.load(token)" in io.open(D.__file__, encoding="utf-8").read()
    src = "\n".join(NB.cells("c" * 40, False, dict(PIN, dev_verdict="PASS", **{k: "a" * n for k, n in NB.HEX.items() if not PIN.get(k)})))
    assert "import stage2_v21_report as R21, tier2_v21 as T2" in src and "tier2_w5 as T2" not in src
    assert MS.derive("tier2_v21.py") == io.open(T2.__file__, encoding="utf-8").read()
