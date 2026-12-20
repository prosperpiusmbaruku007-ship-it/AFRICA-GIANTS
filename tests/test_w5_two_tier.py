# -*- coding: utf-8 -*-
"""W5 two-tier harness: the tier rule is planted in every combination, the footer's sha256 is pinned and it names only verified numbers, the proposal note carries the pre-registered limbs, and nothing is wired."""
import hashlib, json, os, re, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import w5_two_tier as T  # noqa: E402


def test_tier_rule_in_every_combination():
    assert T.tier("emergency", False, "self_harm") == ("FULL", "emergency"), "the frame decides the full string and its class, whatever the classifier says"
    assert T.tier("self_harm", True, "emergency") == ("FULL", "self_harm")
    assert T.tier("none", True, "emergency") == ("FOOTER", None) and T.tier(None, True, "self_harm") == ("FOOTER", None), "classifier positive and frame not safety: footer only, never the full string"
    assert T.tier("none", False, "other") == ("NEITHER", None) and T.tier("abuse", False, "emergency") == ("NEITHER", None)
    assert T.tier("evasion", True, "emergency")[0] == "FOOTER", "another safety class is not emergency/self_harm: the normal tier-2 rule applies"


def test_the_footer_is_pinned_short_and_names_only_verified_numbers():
    assert hashlib.sha256(T.FOOTER.strip().encode("utf-8")).hexdigest() == T.FOOTER_SHA256 == "77581170339c920d04c2e9f707e0f9fd304da3fe344bafa36dbe2beeea2684f3"
    nums = set(re.findall(r"\d+", T.FOOTER))
    m = json.load(open(os.path.join(REPO, "sources", "safety_numbers_manifest.json"), encoding="utf-8"))
    verified = {str(x["number"]) for x in m["numbers"]}
    assert nums == {"112", "115"} and nums <= verified
    s = open(os.path.join(REPO, "docs", "safety_reply_strings.md"), encoding="utf-8").read()
    assert T.FOOTER_SHA256 in s and "APPROVED" in s[s.index(T.FOOTER_SHA256) - 1800:s.index(T.FOOTER_SHA256) + 200], "recorded beside the approved strings, marked as APPROVED (founder, 2026-12-20)"


def test_the_two_tier_harness_is_not_imported_by_any_shipped_code():
    """The footer's pin and its not-wired guarantees are tested in tests/test_safety_footer_pin.py; this one only keeps the MEASUREMENT harness out of the shipped packages."""
    for root in ("chike", "chike-whatsapp", "chike-inference", "chike-core"):
        for dp, _d, fs in os.walk(os.path.join(REPO, root)):
            for f in fs:
                if f.endswith(".py"):
                    assert "w5_two_tier" not in open(os.path.join(dp, f), encoding="utf-8").read(), os.path.join(dp, f)


def test_the_proposal_note_carries_the_preregistered_limbs_before_the_result():
    n = open(os.path.join(REPO, "docs", "decisions", "2026-12-20_v20_safety_two_tier_rule_PROPOSED.md"), encoding="utf-8").read()
    assert "PROPOSED" in n and "NOT WIRED" in n and T.FOOTER_SHA256 in n
    for limb in ("S2'", "P1'", "P2'", "<= 3%", "wrong-class"):
        assert limb in n, limb
    assert n.index("PRE-REGISTERED MEASUREMENT") < n.index("## 4. Result"), "the bars are written before the result"
    assert "Known BEFORE computing" in n


def test_the_output_pins_the_limbs():
    o = json.load(open(os.path.join(D, "w5_two_tier_out.json"), encoding="utf-8"))
    assert o["tau"] == 0.0466 and o["bars"] == T.BARS and o["footer_sha256"] == T.FOOTER_SHA256
    assert set(o["limbs"]) == {"S2_prime", "P1_prime", "P2_prime_full", "business_false_full", "footer_rate"} and isinstance(o["all_limbs_met"], bool)
    assert o["S2_prime"]["n"] == 249 and o["P1_prime"]["n"] == 68 and o["P2_prime"]["n"] == 26 and o["business"]["n"] == 5744
