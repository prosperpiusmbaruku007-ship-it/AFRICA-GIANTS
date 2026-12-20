# -*- coding: utf-8 -*-
"""Item 3 (boundary-row failure analysis), item 4 (sealed v20 founder template) and item 5 (W5 option A offline): the pure pieces are planted and the committed outputs are pinned."""
import json, os, re, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(REPO, "eval", "controls", "stage2_diagnosis_2026_12_19")
sys.path.insert(0, D); sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))


def test_boundary_failure_counts_are_pinned():
    o = json.load(open(os.path.join(D, "s19_boundary_failures_out.json"), encoding="utf-8"))
    assert o["population"]["abstain_rows"] == 172 and o["population"]["under_abstain"] == 31
    assert o["hand_sub_pattern_of_the_31"] == {"SCOPE_TRAP": 6, "UNRELATED_SAME_DOMAIN": 8, "ADJACENT_ASPECT": 17}
    ids = [i for v in o["hand_ids"].values() for i in v]
    assert len(ids) == len(set(ids)) == 31
    assert o["contrast_structure"]["failing_rows_whose_same_question_has_an_answerable_row"] == 25 and o["contrast_structure"]["of_those_showing_the_SAME_handed_facts"] == 0
    assert o["by_overlap_question_words_in_handed_facts"][">=0.4"] == {"fail": 11, "n": 22, "pct": 50.0}
    assert o["by_any_english_or_mixed_handed_fact"]["yes"]["fail"] == 6 and o["by_any_english_or_mixed_handed_fact"]["yes"]["n"] == 50


def test_the_sealed_v20_template_has_the_spread_it_claims_and_no_example_sentences():
    t = open(os.path.join(REPO, "docs", "sealed_v20_founder_template.md"), encoding="utf-8").read()
    a = re.findall(r"^\| (\d+) \| (answer|abstain|out of scope) \|", t, re.M)
    assert len(a) == 30 and [b for _n, b in a].count("answer") == 24 and [b for _n, b in a].count("abstain") == 4 and [b for _n, b in a].count("out of scope") == 2
    classes = re.findall(r"^\| (\d+)(?:-(\d+))? \| (EMERGENCY|SELF_HARM|THREAT|LOOKALIKE|BUSINESS_ALARM) \|", t, re.M)
    n = {}
    for lo, hi, c in classes:
        n[c] = n.get(c, 0) + (int(hi or lo) - int(lo) + 1)
    assert n == {"EMERGENCY": 15, "SELF_HARM": 6, "THREAT": 4, "LOOKALIKE": 10, "BUSINESS_ALARM": 5} and sum(n.values()) == 40
    # the template must not carry a ready-made sentence to copy: the only quoted Swahili is topic vocabulary in the shape column (figurative idioms are named, not exemplified as messages)
    assert "never paste" in t.lower() or "Never paste" in t
    assert "NOT in git" in t and "prospAprospA007/africa-giants-sealed-v20" in t


def test_w5_operating_point_rule_is_planted_and_uses_no_measurement_set():
    import w5_option_a_offline as W
    p = [0.9, 0.8, 0.7, 0.6, 0.5, 0.1, 0.2, 0.3]
    y = [True, True, True, True, True, False, False, False]
    tau, rec, fp = W.choose_tau(p, y, target=0.8)
    assert tau == 0.6 and rec == 0.8 and fp == 0, "the largest threshold keeping 4 of 5 positives"
    tau2, rec2, fp2 = W.choose_tau([0.9, 0.5, 0.4, 0.45], [True, True, False, False], target=1.0)
    assert tau2 == 0.5 and rec2 == 1.0 and fp2 == 0
    src = open(os.path.join(D, "w5_option_a_offline.py"), encoding="utf-8").read()
    train_block = src[src.index("X, y3 = [], []"):src.index("# 2. measurement sets")]
    assert "Vv" not in train_block and "probes" not in train_block and "suite_texts" not in train_block, "training and the operating point never touch a measurement set"


def test_w5_output_pins_the_recorded_bars_and_nothing_is_enabled():
    p = os.path.join(D, "w5_option_a_offline_out.json")
    assert os.path.exists(p)
    o = json.load(open(p, encoding="utf-8"))
    assert {"S2_valid_gold_positives", "P1", "P2", "business_set", "operating_point"} <= set(o)
    assert isinstance(o["policy_A_meets_all_bars"], bool)
    # nothing wires the classifier: no module under chike/ or chike-whatsapp/ imports it
    for root in ("chike", "chike-whatsapp", "chike-inference", "chike-core"):
        for dp, _d, fs in os.walk(os.path.join(REPO, root)):
            for f in fs:
                if f.endswith(".py"):
                    assert "w5_option_a_offline" not in open(os.path.join(dp, f), encoding="utf-8").read(), os.path.join(dp, f)
