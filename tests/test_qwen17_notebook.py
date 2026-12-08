"""Item 12: the Kaggle notebook is plain Python, writes only to the v17 repo, resumes, has a smoke mode, and its data bundle refuses without the R50 gate."""
import ast
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
NB = os.path.join(REPO, "qwen17_kaggle", "train_qwen17.ipynb")


def _cells():
    return json.load(open(NB, encoding="utf-8"))["cells"]


def _code():
    return [("".join(c["source"])) for c in _cells() if c["cell_type"] == "code"]


def test_the_committed_notebook_is_what_the_generator_writes():
    import make_kaggle_notebook as G
    fresh = G.build()
    assert json.load(open(NB, encoding="utf-8")) == fresh


def test_every_code_cell_is_plain_python():
    for src in _code():
        ast.parse(src)
        bad = [l for l in src.split("\n") if l.lstrip().startswith(("!", "%"))]
        assert not bad, bad


def test_it_writes_only_to_the_v17_repo():
    text = "\n".join(_code())
    assert "africa-giants-adapter-v17" in text
    for other in ("adapter-v15", "adapter-v16", "africa-giants-dataset"):
        assert other not in text
    assert text.count('assert ADAPTER_REPO == "prospAprospA007/africa-giants-adapter-v17"') >= 1                  # the parent notebook pins both repos
    assert text.count('assert SMOKE_REPO == "prospAprospA007/africa-giants-adapter-v17-smoke"') >= 1
    worker = open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8").read()                 # the embedded worker does the uploads: every one goes through upload_guard
    assert 'V17_REPO = "prospAprospA007/africa-giants-adapter-v17"' in worker and 'SMOKE_REPO = "prospAprospA007/africa-giants-adapter-v17-smoke"' in worker
    for other in ("adapter-v15", "adapter-v16", "africa-giants-dataset"):
        assert other not in worker


def test_resume_smoke_and_gate_pieces_exist():
    t = "\n".join(_code())
    for needle in ("resume_from_checkpoint", "def find_resume", "save_steps=save_every", "SMOKE REPORT", "sessions_needed", "full_run_hours", "dpo_memory_allows", "training_receipt.json",
                   'RECEIPT.get("training_gate") == "CLEARED"', "sealed_eval_files_in_bundle", "Qwen/Qwen3-14B", "nf4", "SESSION_LIMIT_HOURS"):
        assert needle in t, needle
    assert "prepare_model_for_kbit_training(" not in t.replace("NOT peft.prepare_model_for_kbit_training", "")


def test_the_notebook_opens_no_eval_file():
    t = "\n".join(_code())
    for w in ("accuracy_gate", "refusal_gate", "holdout", "eval_questions", "/eval/"):
        assert w not in t, w


def test_the_bundle_refuses_without_a_cleared_gate(tmp_path):
    import make_kaggle_bundle as MB
    d = tmp_path / "ds"
    d.mkdir()
    (d / "train.jsonl").write_text("{}\n", encoding="utf-8")
    (d / "valid.jsonl").write_text("{}\n", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        MB.build(str(tmp_path / "out"), str(d), str(tmp_path / "no_sample.json"))
    assert "REFUSED" in str(e.value)


def test_smoke_bundle_is_accepted_in_smoke_mode_only_and_never_looks_like_a_cleared_gate(tmp_path):
    """Founder 2026-12-08: smoke runs BEFORE the R50 gate clears. The smoke receipt must not read as CLEARED, must carry the full dataset size for the projection, and the notebook must refuse it in full mode."""
    import json
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "qwen17"))
    import make_kaggle_bundle as MB
    rec = MB.build_smoke(str(tmp_path), token_len=lambda r: len(r["messages"][-1]["content"]))          # a cheap length: the tokenizer is not needed to test the receipt
    assert rec["training_gate"] == "SMOKE_ONLY_NOT_CLEARED" and rec["training_gate"] != "CLEARED" and rec["full_train_rows"] > rec["train_rows"] == 192
    assert rec["sealed_eval_files_in_bundle"] == [] and sorted(os.listdir(tmp_path)) == ["train.jsonl", "training_receipt.json", "valid.jsonl"]
    nb = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "qwen17_kaggle", "train_qwen17.ipynb"), encoding="utf-8"))
    src = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    assert 'SMOKE_ONLY_NOT_CLEARED' in src and 'assert MODE == "smoke"' in src and 'RECEIPT["full_train_rows"]' in src
