# -*- coding: utf-8 -*-
"""The gate-key sidecar (2026-12-10): pinned to the gate file, refuses a changed file, changes exactly the three rows, and the repaired VAT arithmetic is the locked fact's."""
import io
import json
import os
import shutil
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import gate_key_sidecar as GK  # noqa: E402


def _rows():
    return [json.loads(l) for l in io.open(os.path.join(REPO, GK.GATE), encoding="utf-8") if l.strip()]


def test_the_sidecar_loads_against_the_real_gate_file_and_changes_exactly_three_rows():
    doc = GK.load()
    rows = _rows()
    new = GK.apply(rows, doc)
    changed = sorted(a["id"] for a, b in zip(rows, new) if a != b)
    assert changed == ["eval_027", "eval_176", "eval_190"]
    assert all(r["_key_sidecar"]["was"]["correct_answer_sw"] for r in new if "_key_sidecar" in r)


def test_the_gate_file_itself_is_untouched_by_apply():
    rows = _rows()
    GK.apply(rows, GK.load())
    assert [r for r in _rows() if "_key_sidecar" in r] == []


def test_a_changed_gate_file_is_refused(tmp_path):
    fake = tmp_path / "repo"
    (fake / "eval" / "accuracy_gate").mkdir(parents=True)
    shutil.copy(os.path.join(REPO, GK.GATE), fake / GK.GATE)
    with io.open(fake / GK.GATE, "a", encoding="utf-8") as f:
        f.write("\n")
    with pytest.raises(ValueError):
        GK.load(repo=str(fake))


def test_the_repaired_vat_withholding_key_is_the_facts_arithmetic():
    k = GK.load()["key_corrections"]["eval_027"]["corrected"]["correct_answer_sw"]
    assert "TZS 60,000" in k and "TZS 1,120,000" in k and "10,800" not in k and "1,169,200" not in k
    assert 0.06 * 1_000_000 == 60_000 and 1_180_000 - 60_000 == 1_120_000 and 1_000_000 + 0.12 * 1_000_000 == 1_120_000


def test_the_osha_keys_no_longer_hedge_the_threshold_the_statute_states():
    c = GK.load()["key_corrections"]
    for rid in ("eval_176", "eval_190"):
        k = c[rid]["corrected"]["correct_answer_sw"]
        assert "hakijathibitishwa" not in k and "zaidi ya 20" in k and "wakilishi" in k
        assert "hakijathibitishwa" in c[rid]["was"]["correct_answer_sw"]
