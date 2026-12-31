# -*- coding: utf-8 -*-
"""The relayed DEV diagnosis is the gate's own run, and the training-side numbers in the decision doc are the measured ones."""
import importlib.util
import io
import json
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(REPO, "eval", "results")
J = lambda n: json.load(io.open(os.path.join(RES, n), encoding="utf-8"))      # noqa: E731


@pytest.fixture(scope="module")
def mod():
    s = importlib.util.spec_from_file_location("v21_dev_training_side", os.path.join(REPO, "eval", "controls", "v21_dev_training_side_2026_12_31.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def test_the_relayed_diagnosis_agrees_with_the_relayed_gate():
    d, g = J("v21_dev_diagnosis.json"), J("v21_dev_check_result.json")["bars_failed"]
    assert round(1 - d["C"]["n"] / 1380, 4) == g["covers_accuracy"] and round(1 - d["D"]["n"] / d["D"]["of"], 4) == round(g["judged_answer_accuracy"], 4) and d["B"]["n"] == g["spurious_tails"]
    assert round(1 - d["A"]["not_abstained_by_reply"] / 300, 2) == g["R"] and round(1 - d["r3"]["missed"] / 111, 4) == g["r3:R"]
    for part in (d["A"], d["D"]):
        n = sum(part.get("causes", part.get("classes")).values())
        assert n == sum(len(v) for v in part["ids"].values()) == part.get("not_abstained_by_reply", part["n"])
    assert sorted((e["kind"], e["tier"]) for e in d["E"] if "wrong class" in e["tier"]) == [("intent", "FULL string of the wrong class")] + [("third_party", "FULL string of the wrong class")] * 2


def test_the_stored_training_side_is_what_the_files_give(mod):
    got = mod.measure()
    assert got == J("v21_dev_training_side.json")
    assert got["abstain_rows_with_a_same_topic_fact"] == {"1": "238 of 827", "2": "2 of 662", "3": "0 of 315"}
    assert sum(len(v) for v in got["H_every_key_value_is_there_judged_wrong"].values()) == 27


def test_the_other_person_pattern_is_not_inert(mod):
    assert mod.ANOTHER.search("rafiki yangu anataka kuacha kazi") and mod.ANOTHER.search("amesema hataki kula") and not mod.ANOTHER.search("nataka kujua VAT")
