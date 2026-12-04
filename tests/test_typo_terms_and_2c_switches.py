"""The two 2c options (founder, 2026-12-04): the frozen typo-variant list (A) and the long-low-confidence hand-off (B). Both OFF by default. Planted by scratch/plants_2c.py.
R39 is why the compiled-pattern test exists: the first A regex compiled to a literal BACKSPACE where \\b was meant and matched nothing, with source that read correctly."""
import json
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from chike.core_v2 import policy, typo_terms as T  # noqa: E402


@pytest.fixture(autouse=True)
def _reset():
    policy.TYPO_VARIANTS_ON, policy.LONG_LOW_CONF_WORDS = False, 0
    yield
    policy.TYPO_VARIANTS_ON, policy.LONG_LOW_CONF_WORDS = False, 0


def test_both_options_are_off_by_default():
    assert policy.TYPO_VARIANTS_ON is False and policy.LONG_LOW_CONF_WORDS == 0
    assert policy.mentions_supported_term("nna wafanykazi 9") is False, "a typo is invisible until the option is on"


def test_the_frozen_list_equals_a_fresh_build():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_typo_terms.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_every_variant_is_one_edit_of_a_named_term_and_never_a_term_or_supported_word():
    d = json.load(open(T.FROZEN, encoding="utf-8"))
    assert 200 < len(d["variants"]) < 400
    terms = set(T.TERMS)
    for v, t in d["owner"].items():
        assert v not in terms and t in terms
        assert v in T.single_edits(t), (v, t)
        assert not policy._SUPPORTED.search(v), f"{v} is already a supported term"


def test_the_compiled_pattern_holds_no_control_character_and_matches_what_it_should():
    policy.TYPO_VARIANTS_ON = True
    rx = policy._typo_regex()
    assert not [c for c in rx.pattern if ord(c) < 32], "a literal backspace/control char in the compiled pattern (R39)"
    assert policy.mentions_supported_term("nna wafanykazi 9 natakiwa kulipa") is True
    assert policy.mentions_supported_term("nna xwafanykazix 9") is False, "word-bounded"
    assert policy.mentions_supported_term("habari za asubuhi") is False
    assert policy.mentions_supported_term("Wafanyakazi wangu ni 12") is True, "the real term still counts"


def test_option_A_turns_a_typo_only_message_from_unsupported_to_supported_and_changes_nothing_else():
    msgs = ["nna mfanykazi mmoja", "lesni inaisha lini", "habari", "nataka bei ya mchele", "SDL ni nini"]
    off = [policy.mentions_supported_term(m) for m in msgs]
    policy.TYPO_VARIANTS_ON = True
    on = [policy.mentions_supported_term(m) for m in msgs]
    assert off == [False, False, False, False, True] and on == [True, True, False, False, True]


def _frame(topic="other", conf="low", **kw):
    f = {"topic": topic, "task": "other", "confidence": conf, "is_out_of_scope": False, "is_followup": False, "is_smalltalk": False, "meta_intent": "none"}
    f.update(kw)
    return f


LONG = "nataka kujua jambo fulani kuhusu hali ya mambo mengi hapa nchini leo"      # 11 words, names no supported term
SHORT = "nataka kujua jambo"


def _decide(text, frame):
    return policy.decide(frame, {}, text, [], {"turns": [1]}, context=False)


def test_option_B_hands_only_a_LONG_low_confidence_message_to_v1():
    assert _decide(LONG, _frame())["action"] == "not_understood"
    policy.LONG_LOW_CONF_WORDS = 8
    long_d, short_d = _decide(LONG, _frame()), _decide(SHORT, _frame())
    assert long_d["action"] == "answer" and long_d["why"] == "long_low_confidence_to_v1"
    assert short_d["action"] == "not_understood", "a short low-confidence message still asks"


def test_option_B_covers_both_low_confidence_branches_and_never_touches_a_confident_frame():
    policy.LONG_LOW_CONF_WORDS = 8
    assert _decide(LONG, _frame("other", "low"))["why"] == "long_low_confidence_to_v1"
    assert _decide(LONG, _frame("vat", "low"))["why"] == "long_low_confidence_to_v1"        # the second branch: low confidence, a non-compute topic
    assert _decide(LONG, _frame("other", "high"))["why"] == "other_topic_handed_to_v1", "a confident frame is unchanged"


def test_option_B_never_overrides_an_out_of_scope_refusal_or_a_foreign_jurisdiction():
    policy.LONG_LOW_CONF_WORDS = 8
    d = _decide("nataka kujua kodi ya Kenya KRA inavyokatwa kwa wafanyakazi wa kigeni hapa leo", _frame("other", "low"))
    assert d["action"] == "oos" and d["why"] == "foreign_jurisdiction"
    d = _decide("ushuru wa stempu wa nyumba niliyonunua mwezi uliopita ni kiasi gani leo hii", _frame("other", "low"))
    assert d["action"] == "oos"


def test_the_word_count_boundary_is_exact():
    policy.LONG_LOW_CONF_WORDS = 5
    assert policy._long_low_confidence("a b c d e") is True and policy._long_low_confidence("a b c d") is False
    policy.LONG_LOW_CONF_WORDS = 0
    assert policy._long_low_confidence("a b c d e f g h i j") is False, "0 is OFF"
