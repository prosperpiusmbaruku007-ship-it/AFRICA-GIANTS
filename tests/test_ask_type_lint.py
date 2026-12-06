# -*- coding: utf-8 -*-
"""The ask-type lint (docs/ask_type_guide.md, 2026-12-06): its planted limbs behave (R26), no committed phrase bank or authored question contradicts the guide, and the guide's worked rule holds
('siku ngapi' for leave = threshold_count). Training-row violations are REPORTED by the lint, not asserted here (multi-part rows ask two things by design)."""
import importlib.util
import io
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("lint_ask", os.path.join(REPO, "eval", "controls", "lint_ask_types_2026_12_06.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def test_every_rule_fires_on_a_planted_violation_and_stays_quiet_on_a_clean_case():
    assert L.plant() >= 14


def test_the_worked_rule_leave_days_are_threshold_count():
    assert "L5_entitlement_days" in L.violations("likizo ya baba ni siku ngapi?", "other")
    assert L.violations("likizo ya baba ni siku ngapi?", "threshold_count") == []
    assert L.violations("nijisajili WCF ndani ya siku ngapi?", "deadline_when") == []           # days to ACT are a deadline


def test_no_phrase_bank_or_authored_question_contradicts_the_guide():
    bad = []
    bank_dir = os.path.join(REPO, "docs", "qwen17_phrase_banks")
    for f in sorted(os.listdir(bank_dir)):
        if f.startswith("step2") and f.endswith(".json"):
            for bn, bank in json.load(io.open(os.path.join(bank_dir, f), encoding="utf-8"))["banks"].items():
                for i, it in enumerate(bank["items"], 1):
                    ask = it.get("ask") or bank["frame"].get("ask")
                    if ask and L.violations(it["t"] + (" " + it["q"] if "q" in it else ""), ask):
                        bad.append((f, bn, i, it["t"]))
    adir = os.path.join(REPO, "docs", "qwen17_authored_questions")
    for fn in sorted(os.listdir(adir)):
        if fn.endswith(".json"):
            for k, qs in json.load(io.open(os.path.join(adir, fn), encoding="utf-8")).items():
                if not k.startswith("_"):
                    for qd in qs:
                        if L.violations(qd["q"], L.CODE.get(qd.get("ask"), "other")):
                            bad.append((fn, k, qd["q"]))
    assert bad == [], bad


def test_the_lint_patterns_contain_no_control_characters():
    for i, rx, bad, g in L._RX:
        assert not any(ord(c) < 32 for c in rx.pattern), (i, repr(rx.pattern))
    assert not any(ord(c) < 32 for c in L._COMPOUND.pattern)
