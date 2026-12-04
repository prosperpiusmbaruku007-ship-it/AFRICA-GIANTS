# -*- coding: utf-8 -*-
"""ask_type in the UNDERSTAND frame (founder, 2026-12-04, step (a) of the ask-type card path). NOTHING SERVES FROM IT YET: this only pins what the model is asked for and the authored examples that teach it.
What must hold, each planted (R26): the field is in the guided-JSON schema as a CLOSED enum of exactly the seven values and is REQUIRED; every authored few-shot frame carries a valid value; every value is demonstrated
at least once (a value with no example is a value the model has only the prompt sentence for); the prompt names every value; and no example's wording duplicates a question from the probe sets, suite v2 or the committed
calibration (the hold-out is NEVER read here or anywhere for few-shot, so it is not compared)."""
import glob
import json
import os
import re
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
from chike.core_v2 import frame as F  # noqa: E402

SEVEN = ["rate_amount", "deadline_when", "who_pays", "penalty", "threshold_count", "how_process", "other"]


def test_the_schema_has_a_closed_seven_value_ask_type_and_it_is_required():
    prop = F.SCHEMA["properties"]["ask_type"]
    assert prop == {"type": "string", "enum": SEVEN} and F.ASK_TYPES == SEVEN
    assert "ask_type" in F.SCHEMA["required"] and F.SCHEMA["additionalProperties"] is False


def test_every_authored_example_frame_is_valid_against_the_schema():
    props, req = F.SCHEMA["properties"], set(F.SCHEMA["required"])
    for _h, msg, fr in F.FEWSHOT:
        assert set(fr) == req, (msg, set(fr) ^ req)
        assert fr["ask_type"] in SEVEN, (msg, fr["ask_type"])
        assert fr["topic"] in F.TOPICS and fr["task"] in F.TASKS and fr["confidence"] in props["confidence"]["enum"]


def test_every_ask_type_is_demonstrated_at_least_once_and_other_is_not_the_only_one():
    seen = {fr["ask_type"] for _h, _m, fr in F.FEWSHOT}
    assert seen == set(SEVEN), set(SEVEN) - seen


def test_the_system_prompt_names_every_value():
    for v in SEVEN:
        assert v in F.SYSTEM, v


def test_a_followup_or_smalltalk_example_does_not_invent_an_ask_type():
    for _h, msg, fr in F.FEWSHOT:
        if fr["is_smalltalk"] or fr["is_out_of_scope"] or fr["meta_intent"] != "none":
            assert fr["ask_type"] == "other", msg


def _known_questions():
    out = set()
    pats = ["eval/conversation/suite_2026_12_04.jsonl", "eval/conversation/probes_2c_2026_12_04.jsonl", "eval/results/cards_*calibration*.json", "eval/results/cards_live_calibration_2026_12_04.json"]
    for pat in pats:
        for path in glob.glob(os.path.join(_ROOT, pat)):
            text = open(path, encoding="utf-8").read()
            for m in re.findall(r'"(?:u|q|question)":\s*"((?:[^"\\]|\\.)+)"', text):
                out.add(re.sub(r"\W+", " ", m.lower()).strip())
    return out


def test_no_example_duplicates_a_probe_suite_or_calibration_question():
    known = _known_questions()
    assert len(known) > 300, "setup: the comparison population must be real (R20), got %d" % len(known)
    for _h, msg, _fr in F.FEWSHOT:
        assert re.sub(r"\W+", " ", msg.lower()).strip() not in known, f"example {msg!r} duplicates a measured question"


def test_PLANT_the_duplicate_detector_would_catch_a_copied_question():
    known = _known_questions()
    assert re.sub(r"\W+", " ", "W.C.F inalipwa na nani?".lower()).strip() in known, "the detector must see a question that really is in suite v2"


def test_PLANT_an_example_without_ask_type_fails_the_validity_check():
    fr = dict(F.FEWSHOT[0][2])
    del fr["ask_type"]
    assert set(fr) != set(F.SCHEMA["required"])
