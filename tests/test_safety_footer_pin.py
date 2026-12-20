# -*- coding: utf-8 -*-
"""THE TIER-2 SAFETY FOOTER is APPROVED and PINNED (founder, 2026-12-20) and is NOT WIRED and NOT ENABLED. This file is what keeps both of those true:
the pin is a dual-file constant pair that is NOT part of the closed table of strings that may be sent immediately, nothing reads it, and the approved text is exactly the one whose sha256 was recorded."""
import ast
import hashlib
import importlib.util
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, REPO)
from chike.core_v2 import safety as SAFE  # noqa: E402

_s = importlib.util.spec_from_file_location("hc_footer", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)
SHA = "77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3"
TEXT = "Kama uko hatarini au ni dharura, piga 112 au 115 sasa."
NAMES = {"FOOTER_TEXT", "FOOTER_APPROVED_SHA256", "SAFETY_FOOTER_TEXT", "SAFETY_FOOTER_APPROVED_SHA256"}


def test_the_two_copies_agree_and_the_pin_is_the_recorded_sha256():
    assert SAFE.FOOTER_TEXT == hc.SAFETY_FOOTER_TEXT == TEXT
    assert SAFE.FOOTER_APPROVED_SHA256 == hc.SAFETY_FOOTER_APPROVED_SHA256 == SHA
    assert SAFE.sha(SAFE.FOOTER_TEXT) == SHA == hashlib.sha256(TEXT.encode("utf-8")).hexdigest(), "the pin is the sha256 of the approved text, by the same convention as the other pins"
    assert set(re.findall(r"\d+", TEXT)) <= set(SAFE.VERIFIED_NUMBERS) and set(re.findall(r"\d+", TEXT)) == {"112", "115"}


def test_the_footer_is_not_in_the_closed_table_of_strings_that_may_be_sent_immediately():
    assert TEXT not in SAFE.TEXT.values() and TEXT not in hc.SAFETY_TEXTS.values()
    assert set(SAFE.TEXT) == set(SAFE.APPROVED_SHA256) == set(hc.SAFETY_TEXTS) == set(hc.SAFETY_APPROVED_SHA256) == set(hc.SAFETY_ROUTES) == {"emergency", "self_harm"}
    assert SHA not in SAFE.APPROVED_SHA256.values() and SHA not in hc.SAFETY_APPROVED_SHA256.values()
    # the existing equality the safety tests pin is untouched
    assert hc.SAFETY_TEXTS == SAFE.TEXT and hc.SAFETY_APPROVED_SHA256 == SAFE.APPROVED_SHA256


def test_the_footer_can_never_be_sent_by_the_immediate_safety_path():
    for path in ("v2:safety:emergency", "v2:safety:self_harm", "v2:safety:footer", "fact:v2", ""):
        ok, why, kind = hc.safety_reply_verdict(TEXT, path, 0, [])
        assert ok is False and why == "not a table string" and kind is None, (path, why)
    for frame in ({"safety_intent": "emergency"}, {"safety_intent": "self_harm"}, {"safety_intent": "footer"}, {"safety_intent": "none"}, {}):
        d = SAFE.decision(frame, True)
        assert d is None or d["reply"] != TEXT


def test_nothing_reads_the_footer_constants():
    """Not wired: no module outside the two that DEFINE them mentions them, and in those two they are assigned and never read."""
    for root in ("chike", "chike-whatsapp", "chike-inference", "chike-core", "scripts", "eval", "kaggle"):
        for dp, _d, fs in os.walk(os.path.join(REPO, root)):
            for f in fs:
                if not f.endswith(".py"):
                    continue
                p = os.path.join(dp, f)
                if os.path.basename(p) in ("safety.py", "handler_core.py"):
                    continue
                src = open(p, encoding="utf-8", errors="replace").read()
                assert not any(n in src for n in NAMES), p
    for p in (os.path.join(REPO, "chike", "core_v2", "safety.py"), os.path.join(REPO, "chike-whatsapp", "handler_core.py")):
        tree = ast.parse(open(p, encoding="utf-8").read())
        loads = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in NAMES]
        assert loads == [], (p, loads)


def test_the_approval_is_recorded_in_the_strings_document_and_the_note():
    s = open(os.path.join(REPO, "docs", "safety_reply_strings.md"), encoding="utf-8").read()
    i = s.index(SHA)
    assert "APPROVED" in s[i - 1800:i + 400] and "NOT WIRED" in s[i - 1800:i + 600]
    n = open(os.path.join(REPO, "docs", "decisions", "2026-12-20_v20_safety_two_tier_rule_PROPOSED.md"), encoding="utf-8").read()
    assert "SIGNED" in n and SHA in n
