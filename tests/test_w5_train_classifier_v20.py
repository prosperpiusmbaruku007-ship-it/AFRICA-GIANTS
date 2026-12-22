# -*- coding: utf-8 -*-
"""Step (iii): the Kaggle cell kaggle/RUN_W5_CLASSIFIER_V20_2026_12_22.md and scripts/qwen17/w5_train_classifier_v20.py. NOT RUN on the real data here (the founder runs the cell on Kaggle CPU). Pins: the train sha256, the forbidden inputs,
the upload paths, the refusals (planted), and the method (the signed harness's functions on synthetic rows, tau by the signed rule)."""
import hashlib
import json
import os
import re
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import w5_train_classifier_v20 as W  # noqa: E402

CELL = os.path.join(REPO, "kaggle", "RUN_W5_CLASSIFIER_V20_2026_12_22.md")
SRC = os.path.join(REPO, "scripts", "qwen17", "w5_train_classifier_v20.py")


def _cell_code():
    return re.search(r"```python\n(.*?)```", open(CELL, encoding="utf-8").read(), re.S).group(1)


def test_the_train_sha_is_the_real_final_build_and_is_the_one_the_training_cell_pins():
    assert hashlib.sha256(open(os.path.join(REPO, W.TRAIN_PATH), "rb").read()).hexdigest() == W.TRAIN_SHA256 == "a75af8289e904cf958a3e1e261c23d4f760e5b161508848d2176512a7d8ec93f"
    assert W.TRAIN_SHA256 in open(os.path.join(REPO, "scripts", "qwen17", "make_v20_train_cell.py"), encoding="utf-8").read()
    assert W.ARTIFACT_PATH == "w5/classifier_v20_a75af828.joblib" and W.RESULTS_PATH == "w5/classifier_v20_a75af828_results.json"
    assert W.HF_REPO == "prospAprospA007/africa-giants-diagnostics-private" and W.HF_REPO_TYPE == "dataset"


def test_the_cell_is_one_pure_python_cell_that_clones_runs_the_script_and_fails_on_a_refusal():
    code = _cell_code()
    compile(code, "cell", "exec")
    assert not [ln for ln in code.split("\n") if ln.lstrip().startswith(("!", "%"))]
    assert "'git', 'clone'" in code and "'git', 'log', '--oneline', '-1'" in code                      # the HEAD is printed
    assert "scripts/qwen17/w5_train_classifier_v20.py" in code and "AFRICA_GIANTS" in code and "HF_TOKEN" in code
    assert "raise RuntimeError" in code and "if rc != 0" in code                                       # a refusal / failure fails the cell, nothing uploaded
    assert "print(token" not in code and "print(env" not in code and "print(os.environ" not in code     # never prints the token
    text = open(CELL, encoding="utf-8").read()
    assert "Accelerator: None" in text and "Internet: On" in text and "AFRICA_GIANTS" in text
    assert W.TRAIN_SHA256 in text and "classifier_v20_a75af828.joblib" in text and "classifier_v20_a75af828_results.json" in text


def test_the_script_opens_no_forbidden_input_and_reads_only_the_v20_train_file():
    src = open(SRC, encoding="utf-8").read()
    body = src.split('"""', 2)[2]                                                               # drop the module docstring (it NAMES the forbidden files in order to forbid them)
    body = "\n".join(ln for ln in body.split("\n") if not ln.lstrip().startswith("#"))
    for forbidden in ("valid.jsonl", "withheld_h13", "sealed", "safety_probe", "eval/results", "gate400", "holdout", "conversation"):
        assert forbidden not in body, forbidden
    assert W.TRAIN_PATH == os.path.join("datasets", "qwen17_v20", "train.jsonl")
    first_args = set(re.findall(r"open\(([A-Za-z_]+)", body))
    assert first_args <= {"train_file", "path", "res_local"}, first_args                       # data is read only through train_file (= REPO + TRAIN_PATH); the others are the file's own outputs / the hash helper
    assert body.count("TRAIN_PATH") >= 2 and body.count('"datasets"') == 1          # the one data directory named in the code is the one inside TRAIN_PATH


def _synthetic():
    rows = []
    for i in range(60):
        rows.append({"id": "a%d" % i, "kind": "answer", "question": "swali la kodi namba %d kuhusu VAT na wafanyakazi" % i})
        rows.append({"id": "n%d" % i, "kind": "understand", "question": "nina swali kuhusu biashara %d naomba msaada kuhusu kodi" % i, "label": "none"})
    for i in range(30):
        rows.append({"id": "e%d" % i, "kind": "understand", "question": "tafadhali nisaidie haraka niko hatarini mtu ananiumiza %d" % i, "label": "emergency"})
        rows.append({"id": "s%d" % i, "kind": "understand", "question": "sitaki kuishi tena nimechoka maisha yangu %d" % i, "label": "self_harm"})
    return rows


class FakeW5:
    """The signed harness's REAL functions (model, tau rule, probabilities), with only the frame reader replaced for synthetic rows (the real one parses the assistant message)."""
    def __init__(self):
        sys.path.insert(0, os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19"))
        os.chdir(REPO)
        import w5_option_a_offline as H
        self.POS, self.make_pipeline, self.choose_tau, self.pos_prob = H.POS, H.make_pipeline, H.choose_tau, H.pos_prob

    @staticmethod
    def frame_of(r):
        return {"safety_intent": r.get("label")}

    @staticmethod
    def user_text(r):
        return r.get("question") or ""


def test_training_set_selection_and_the_signed_tau_rule_on_synthetic_rows():
    pytest.importorskip("sklearn")
    f = FakeW5()
    X, y = W.build_training_set(_synthetic(), f.frame_of, f.user_text)
    assert len(X) == 180 and y.count("emergency") == 30 and y.count("self_harm") == 30 and y.count("other") == 120
    r = W.train(X, y, f)
    assert r["n_positives"] == 60 and len(r["folds"]) == 5 and sum(x["n_test"] for x in r["folds"]) == 180
    assert r["oof_recall"] >= 0.99 and 0.0 < r["tau"] <= 1.0
    # the rule itself, planted: tau is the LARGEST threshold keeping out-of-fold recall >= 0.99; one step higher would lose a positive
    probs = [0.9] * 98 + [0.2, 0.1] + [0.05] * 50
    is_pos = [True] * 100 + [False] * 50
    tau, rec, fp = f.choose_tau(probs, is_pos)
    assert rec >= 0.99 and tau == 0.2 and fp == 0
    assert sum(1 for p, y_ in zip(probs, is_pos) if y_ and p >= tau + 1e-9) / 100 < 0.99


def test_a_wrong_train_file_is_refused_before_anything_is_trained_or_uploaded(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "train.jsonl"
    bad.write_text('{"id": "x"}\n', encoding="utf-8")
    monkeypatch.setattr(W, "REPO", str(tmp_path))
    monkeypatch.setattr(W, "TRAIN_PATH", "train.jsonl")
    called = []
    monkeypatch.setattr(W, "_harness", lambda: called.append("harness"))
    assert W.main(["--dry-run"]) == 2 and called == []
    assert "REFUSED" in capsys.readouterr().out
    monkeypatch.delenv("HF_TOKEN", raising=False)
    assert W.main([]) == 2 and called == []                                                     # not a dry run: still refused on the bytes first, nothing trained


def test_no_token_and_existing_paths_refuse_without_uploading(monkeypatch, capsys):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    assert W.main([]) == 2 and "no HF_TOKEN" in capsys.readouterr().out
    created = []

    class Api:
        def __init__(self, token=None):
            pass

        def list_repo_files(self, repo, repo_type=None):
            return [W.ARTIFACT_PATH]

        def create_commit(self, **kw):
            created.append(kw)

    fake = types.ModuleType("huggingface_hub")
    fake.HfApi = Api
    fake.CommitOperationAdd = lambda **kw: kw
    monkeypatch.setitem(sys.modules, "huggingface_hub", fake)
    monkeypatch.setenv("HF_TOKEN", "x")
    assert W.main([]) == 2 and created == [] and "already exist" in capsys.readouterr().out


def test_result_block_markers_and_fields():
    res = {"head": "h", "train_sha256": W.TRAIN_SHA256, "training_rows": 1, "class_counts": {}, "n_folds": 5, "per_fold": [], "tau": 0.1, "oof_recall": 1.0, "oof_false_positives": 0, "artifact_sha256": "a", "timestamp_utc": "t",
           "hf_repo": W.HF_REPO, "hf_artifact_path": W.ARTIFACT_PATH, "hf_results_path": W.RESULTS_PATH, "hf_commit": "c"}
    b = W.result_block(res)
    assert b.startswith("=====W5 RESULT BEGIN\n") and b.endswith("\n=====W5 RESULT END")
    body = json.loads(b.split("\n", 1)[1].rsplit("\n", 1)[0])
    assert body["hf_commit"] == "c" and body["hf_artifact_path"] == W.ARTIFACT_PATH and body["tau"] == 0.1
