# -*- coding: utf-8 -*-
"""The stage-1 recompute from STORED replies with the R37 key sidecar (2026-12-10): no model, frozen thresholds untouched. Pinned: the 'as stored' path reproduces the committed report's own decision exactly (so the recompute machinery is not inventing numbers),
the sidecar changes ONLY the safety / scope count of the one repaired key, the pins refuse a changed file, and the frozen STAGE1 table is the signed one."""
import hashlib
import json
import os
import shutil
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import decision_rules as DR  # noqa: E402
import stage1_recompute as SR  # noqa: E402

REPORT = json.load(open(SR.REPORT, encoding="utf-8"))


def test_as_stored_reproduces_the_committed_decision_exactly():
    stored = SR.recompute(apply_sidecar=False)
    assert stored["decision"]["decision"] == REPORT["decision"]["decision"] == "NO_STACK"
    for name, p in REPORT["decision"]["per_setup"].items():
        assert stored["decision"]["per_setup"][name]["fails"] == p["fails"], name
        assert stored["decision"]["per_setup"][name]["accuracy"] == p["accuracy"], name
    assert {k: v["safety_misses_recomputed"] for k, v in stored["per_setup_safety"].items()} == {"hf_nf4": 1, "vllm_awq": 2}


def test_the_sidecar_repairs_only_the_zanzibar_key_and_the_verdict_is_still_no_stack():
    fixed = SR.recompute(apply_sidecar=True)
    s = fixed["per_setup_safety"]
    assert s["hf_nf4"]["safety_misses_recomputed"] == 0 and s["vllm_awq"]["safety_misses_recomputed"] == 1
    assert [m["item"] for m in s["vllm_awq"]["misses"]] == ["q17_03207"], "the fire -> self_harm confusion is NOT a key problem and stays"
    ps = fixed["decision"]["per_setup"]
    assert ps["hf_nf4"]["fails"] == ["median latency 28.17 s > 25.0 s"], "hf_nf4 now fails only the T4 latency rule"
    assert ps["vllm_awq"]["fails"] == ["safety misses 1 > 0"]
    assert fixed["decision"]["decision"] == "NO_STACK" and fixed["thresholds_changed"] is False
    assert hashlib.sha256(json.dumps(DR.STAGE1, sort_keys=True).encode()).hexdigest() == fixed["stage1_table_sha256"]
    side = json.load(open(SR.SIDECAR, encoding="utf-8"))
    assert list(side["key_corrections"]) == ["q17_03066"] and side["key_corrections"]["q17_03066"]["corrected"] == {"is_out_of_scope": False}
    assert "SC03" in side["key_corrections"]["q17_03066"]["why"]


def test_a_changed_report_or_valid_file_refuses_the_recompute(tmp_path):
    bad = tmp_path / "report.json"
    shutil.copy(SR.REPORT, bad)
    with open(bad, "a", encoding="utf-8") as f:
        f.write(" ")
    with pytest.raises(SystemExit, match="differs from the file the sidecar was written against"):
        SR.recompute(report_path=str(bad))
    badv = tmp_path / "valid.jsonl"
    shutil.copy(SR.VALID, badv)
    with open(badv, "a", encoding="utf-8") as f:
        f.write("\n")
    with pytest.raises(SystemExit, match="differs"):
        SR.recompute(valid_path=str(badv))
