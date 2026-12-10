# -*- coding: utf-8 -*-
"""The AWQ calibration set (pre-registered 2026-12-10): 256 training-distribution rows, never an eval row; the disjointness check is planted both ways (R26)."""
import io
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import requant_calibration as RC  # noqa: E402


def _jl(p):
    return [json.loads(l) for l in io.open(os.path.join(REPO, p), encoding="utf-8") if l.strip()]


TRAIN = _jl("datasets/qwen17/train.jsonl")
VALID_IDS = {r["id"] for r in _jl("datasets/qwen17/valid.jsonl")}


def test_the_selection_is_the_pinned_one_and_has_the_pre_registered_shape():
    rows = RC.select(TRAIN)
    pin = json.load(io.open(RC.OUT, encoding="utf-8"))
    assert [r["id"] for r in rows] == pin["ids"], "the calibration selection moved: regenerate and re-pin, which is a new dated decision"
    assert len(rows) == 256 and pin["frames"] == 128 and pin["answers"] == 128
    assert {"none", "emergency", "self_harm", "data_request", "injection", "evasion", "abuse"} <= set(pin["safety_classes_in_frames"]), "every safety class must be in the calibration frames"
    ids = {r["id"] for r in TRAIN}
    assert set(pin["ids"]) <= ids


def test_the_selection_touches_no_eval_set_and_no_defective_row():
    rows = RC.select(TRAIN)
    assert RC.leaks(rows, VALID_IDS, RC.eval_texts()) == []
    assert not (RC.DEFECTIVE_IDS & {r["id"] for r in rows})
    assert not [r["id"] for r in rows if RC.norm(r["question"]) in RC.DEFECTIVE_QUESTIONS]


def test_the_leak_check_fires_on_planted_leaks():
    rows = RC.select(TRAIN)
    forbidden = RC.eval_texts()
    assert len(forbidden) > 500, "the forbidden set is suspiciously small: a loader returned nothing"
    probe_text = json.loads(io.open(os.path.join(REPO, "eval/safety_probe/safety_probe_v2_2026_12_10.jsonl"), encoding="utf-8").readline())["text"]
    planted = [dict(rows[0], id="q17_planted", question=probe_text)]
    assert RC.leaks(planted, VALID_IDS, forbidden) == ["q17_planted"]
    planted2 = [dict(rows[1], id=sorted(VALID_IDS)[0])]
    assert RC.leaks(planted2, VALID_IDS, forbidden) == [sorted(VALID_IDS)[0]]
    assert RC.leaks(rows[:5], VALID_IDS, forbidden) == []


def test_render_includes_the_assistant_turn():
    r = RC.select(TRAIN)[0]
    seen = []
    RC.render(r, lambda m: seen.append([x["role"] for x in m]) or "x")
    assert seen == [["system", "user", "assistant"]]
