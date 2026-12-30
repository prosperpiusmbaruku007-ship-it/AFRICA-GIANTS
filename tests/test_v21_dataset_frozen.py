# -*- coding: utf-8 -*-
"""The v21 dataset is frozen (founder, 2026-12-30): datasets/qwen17_v21/FROZEN.json pins train and valid, and the training gate clears on them. A red test here means a frozen row changed: put the file back, never the hash."""
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
DATA = os.path.join(REPO, "datasets", "qwen17_v21")
TRAIN = "13f59a2223d4ae3b1f9fc85b62092eaf929eb92952d939e3f55bfc1520d3736b"
VALID = "178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf"


@pytest.fixture(scope="module")
def frozen():
    with open(os.path.join(DATA, "FROZEN.json"), encoding="utf-8") as f:
        return json.load(f)


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def test_the_manifest_and_the_files_hold_the_frozen_hashes(frozen):
    assert (frozen["train_sha256"], frozen["valid_sha256"]) == (TRAIN, VALID)
    for name, want, n in (("train.jsonl", TRAIN, frozen["train_rows"]), ("valid.jsonl", VALID, frozen["valid_rows"])):
        b = _read(os.path.join(DATA, name))
        assert hashlib.sha256(b).hexdigest() == want and b.count(b"\n") == n and b"\r" not in b, name


def test_the_evidence_is_the_evidence_of_the_freeze(frozen):
    assert len(frozen["evidence_sha256"]) == 6
    for p, want in frozen["evidence_sha256"].items():
        assert hashlib.sha256(_read(os.path.join(REPO, p)).replace(b"\r\n", b"\n")).hexdigest() == want, p


def test_the_training_gate_clears_on_the_frozen_set(frozen):
    import training_gate as TG
    ok, rep = TG.check(DATA)
    assert ok and rep["problems"] == [] and rep["dataset_sha256"] == frozen["dataset_sha256"]
