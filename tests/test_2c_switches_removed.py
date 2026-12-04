"""The 2c switches and their product code are REMOVED (founder, 2026-12-04: neither option shipped). This pins it: no switch in policy, no typo module under chike/, and the record harness refuses to run an arm
(setting attributes a policy no longer reads would run every arm as the baseline, an inert control). Planted by scratch/plants_2c_removed.py."""
import importlib.util
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from chike.core_v2 import policy  # noqa: E402


def test_policy_has_no_2c_switch_and_reads_none():
    for name in ("TYPO_VARIANTS_ON", "LONG_LOW_CONF_WORDS", "_typo_regex", "_long_low_confidence", "_TYPO_RE"):
        assert not hasattr(policy, name), name
    src = open(os.path.join(ROOT, "chike", "core_v2", "policy.py"), encoding="utf-8").read()
    assert "typo_terms" not in src and "TYPO_VARIANTS" not in src and "long_low_confidence" not in src


def test_no_typo_module_remains_in_product_code_and_the_record_is_kept_in_eval():
    assert not os.path.exists(os.path.join(ROOT, "chike", "core_v2", "typo_terms.py"))
    assert not os.path.exists(os.path.join(ROOT, "chike", "core_v2", "typo_terms_frozen.json"))
    rec = os.path.join(ROOT, "eval", "records", "2c_2026_12_04")
    for f in ("typo_terms.py", "typo_terms_frozen.json", "build_typo_terms.py"):
        assert os.path.exists(os.path.join(rec, f)), f
    assert os.path.exists(os.path.join(ROOT, "eval", "results", "measure_2c_decision_2026_12_04.json"))


def test_the_record_harness_refuses_to_run_an_arm_instead_of_silently_running_the_baseline():
    s = importlib.util.spec_from_file_location("m2c_rm", os.path.join(ROOT, "eval", "controls", "measure_2c_2026_12_04.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    try:
        m.run_arm([], {}, {"A": True, "B": 8})
    except RuntimeError as e:
        assert "record only" in str(e)
    else:
        raise AssertionError("an arm ran against a policy that no longer has the switches")
    assert not hasattr(policy, "TYPO_VARIANTS_ON"), "the refused call must not have re-created the attribute"
