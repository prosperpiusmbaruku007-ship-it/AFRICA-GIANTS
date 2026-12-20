# -*- coding: utf-8 -*-
"""W1c harness (eval/controls/stage2_diagnosis_2026_12_19/w1c_fact_language.py): the fixed classification rule is planted, the prompt-fact parser reads the training prompt format, and the pre-registered decision rule (>= 2x AND >= 30 replies) is exercised in every combination."""
import os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO)
import w1c_fact_language as W  # noqa: E402


def test_classification_rule_is_planted():
    assert W.fact_class("Kiwango cha VAT unachoweka kwenye bei ya bidhaa ni asilimia 18, kwa Tanzania Bara.") == "swahili"
    assert W.fact_class("VAT withholding on services is 6% of the consideration, which is the invoice value exclusive of VAT, and it is effective from 1 July 2025.") == "english"
    assert W.fact_class("Cheti kinatolewa NOT LATER THAN the date on which VAT becomes payable, na kiasi kinalipwa kwa TRA.") == "mixed"
    assert W.fact_class("nssf_employer_rate 10% 2026") == "unclassified"
    assert not set(W.EN_FUNC) & set(W.SW_FUNC), "the two function-word lists must not overlap"


def test_prompt_fact_parser_reads_the_training_prompt():
    u = "Swali: nini?\n\nUKWELI ULIOTHIBITISHWA (tumia hivi TU):\n1. Fact moja ni hii.\n2. Fact mbili ni ile.\n\nToa JSON."
    assert W.parse_prompt_facts(u) == ["Fact moja ni hii.", "Fact mbili ni ile."] and W.parse_prompt_facts("no facts here") == []


def test_decision_rule_needs_both_limbs_and_never_reports_an_infinite_ratio():
    def mk(n_en, ge2_en, n_sw, ge2_sw):
        return [(True, 2 if i < ge2_en else 0, 20) for i in range(n_en)] + [(False, 2 if i < ge2_sw else 0, 20) for i in range(n_sw)]
    assert W.compare(mk(40, 20, 100, 10))["workstream_W3b_fires"] is True                    # 50% vs 10%, 40 replies
    assert W.compare(mk(20, 15, 100, 10))["workstream_W3b_fires"] is False                   # 2x or more but only 20 replies
    assert W.compare(mk(40, 6, 100, 10))["workstream_W3b_fires"] is False                    # 15% vs 10%, under 2x
    r = W.compare(mk(40, 8, 100, 0))                                                         # Swahili group has zero: reported, ratio None, never inf
    assert r["ratio_share_ge2"] is None and r["any_english_or_mixed"]["share_ge2_oov"] == 0.2 and r["workstream_W3b_fires"] is True
    assert W.compare(mk(40, 0, 100, 0))["workstream_W3b_fires"] is False


def _fake_st(monkeypatch):
    import types
    import numpy as np

    class FakeST:
        def __init__(self, *a, **k): pass
        def encode(self, xs): return np.array([np.random.default_rng(abs(hash(x)) % 2**32).standard_normal(768).astype("float32") for x in xs])
    mod = types.ModuleType("sentence_transformers")
    mod.SentenceTransformer = FakeST
    monkeypatch.setitem(sys.modules, "sentence_transformers", mod)
    monkeypatch.chdir(REPO)


@__import__("pytest").mark.xfail(strict=False, reason="2026-12-21 (v20 package, R48): the cell is pinned to the 373-row v19 SERVED index and refuses when build_fact_texts() differs row for row; the BUILT index is now 382 rows (pending the CPU regen). Re-pin the cell when the regen lands, then delete this marker.")
def test_gate400_cell_stops_when_the_baseline_does_not_reproduce_and_uploads_nothing(monkeypatch):
    import pytest
    _fake_st(monkeypatch)
    with pytest.raises(SystemExit) as e:
        W.main_gate400()
    assert e.value.code == 3 and os.path.exists(os.path.join(REPO, "w1c_gate400_STOPPED.json")) and not os.path.exists(os.path.join(REPO, "w1c_gate400.json"))
    os.remove(os.path.join(REPO, "w1c_gate400_STOPPED.json"))


@__import__("pytest").mark.xfail(strict=False, reason="2026-12-21 (v20 package, R48): the cell is pinned to the 373-row v19 SERVED index and refuses when build_fact_texts() differs row for row; the BUILT index is now 382 rows (pending the CPU regen). Re-pin the cell when the regen lands, then delete this marker.")
def test_gate400_cell_runs_non_strict_without_upload_and_excludes_the_w1_rows(monkeypatch, capsys):
    _fake_st(monkeypatch)
    monkeypatch.setenv("HF_TOKEN", "hf_AMBIENT_MUST_NOT_BE_USED")
    r = W.main_gate400(strict=False)
    assert "NOTHING uploaded" in capsys.readouterr().out and r["excluded_w1_ids"] == 27
    os.remove(os.path.join(REPO, "w1c_gate400.json"))
