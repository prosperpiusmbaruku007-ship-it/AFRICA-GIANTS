# -*- coding: utf-8 -*-
"""S1-S4 are founder-approved fixed strings pinned by sha256 (2026-12-07). An edit to the text without a new approval, or a doc that disagrees with the pinned text, fails."""
import hashlib
import io
import json
import os

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PINS = json.load(io.open(os.path.join(REPO, "docs", "answer_rule_strings.json"), encoding="utf-8"))
DOC = io.open(os.path.join(REPO, "docs", "answer_rule_strings.md"), encoding="utf-8").read()
IDS = ["S1", "S2a", "S2b", "S3", "S4"]


def test_all_five_strings_are_pinned():
    assert [k for k in PINS if not k.startswith("_")] == IDS


def test_each_pin_matches_its_text():
    for k in IDS:
        assert hashlib.sha256(PINS[k]["text"].encode("utf-8")).hexdigest() == PINS[k]["sha256"], k
        assert PINS[k]["by"] == "founder" and PINS[k]["date"] == "2026-12-07"


def test_the_doc_carries_exactly_the_pinned_text():
    for k in IDS:
        assert "`" + PINS[k]["text"] + "`" in DOC, k


def test_no_string_breaks_the_answer_rules():
    for k in IDS:
        t = PINS[k]["text"]
        low = t.lower()
        assert "thibitisha na" not in low and ".go.tz" not in low, k           # the authority line comes from code (AN06)
        assert "kifungu" not in low and "sihesabu" not in low, k               # no section number (R44); no day count (H07)
        assert "binadamu" not in low and "nimeangalia" not in low, k           # never claims to be human or to have checked


def test_a_planted_edit_would_void_the_pin():
    edited = PINS["S4"]["text"].replace("tu ", "")
    assert hashlib.sha256(edited.encode("utf-8")).hexdigest() != PINS["S4"]["sha256"]
