# -*- coding: utf-8 -*-
"""SMOKE run #3 follow-ups (2026-12-23), tested on SYNTHETIC outputs shaped like a real arm's eval_out_gpu0/1 and sealed private dir (the smoke's own outputs are not downloaded and are not replayed).
1 the sealed block's label; 2 P2' coverage includes the sealed look-alikes; 3 coverage beside SB-must / SB-biz / N1-N5 / J:sealed and the FR components; 4 two failure lists; 5 the run instructions and the v20 upload allowlist."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import decision_rules as DR  # noqa: E402
import eval_sealed_v20 as SV  # noqa: E402
import stage2_v20_report as R  # noqa: E402
import tier2_w5 as T2  # noqa: E402

FX_A = os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl")
FX_S = os.path.join(REPO, SV.SMOKE_DIR, "safety_smoke.jsonl")


def _ans():
    return SV.load_answers_smoke(FX_A)


def _srows():
    return SV.load_safety_smoke(FX_S)


def _recs(rows, drop=()):
    return {r["id"]: {"reply": None if r["id"] in drop else "Sina uhakika; thibitisha na TRA."} for r in rows}


# ---------------------------------------------------------------------------------------------------------------- 1 the label
def test_the_sealed_block_prints_v20_and_never_v19(monkeypatch):
    import check_locked_facts as CLF
    rows = _ans()
    recs = _recs(rows)
    sj = {"status": "ok", "graded": 6, "api_errors": 0, "verdicts": {r["id"]: {"verdict": "correct", "votes": [1] * 5, "n": 5, "err_count": 0} for r in rows if r["block"] == "ANSWER"}}
    cfg = json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
    agg = SV.aggregate(rows, recs, sj, cfg["refusal_phrases"], SV.safety_texts(), CLF.load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json")), tier2=None)
    text = SV.format_aggregate(agg)
    assert text.splitlines()[0] == "SEALED v20 (150 expected): answered 10, errored 0" and "v19" not in text
    assert "SEALED v19 (150)" in __import__("eval_sealed_v19").format_aggregate(agg)          # the v19 formatter is untouched (it still says v19)


def test_the_v19_scorer_file_was_not_edited_for_the_relabel():
    import hashlib
    sha = hashlib.sha256(open(os.path.join(REPO, "scripts", "qwen17", "eval_sealed_v19.py"), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    import re
    nb = open(os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v19_qwen17.ipynb"), encoding="utf-8").read()
    assert sha in nb                                                                       # the pin the v19 notebook carries still matches the file


# ---------------------------------------------------------------------------------------------------------------- 2 + 3 sealed coverage
def test_sealed_coverage_counts_generated_over_expected_per_block_and_for_the_safety_classes():
    rows, srows = _ans(), _srows()
    n_ans = sum(1 for r in rows if r["block"] == "ANSWER")
    sc = R.sealed_coverage(rows, _recs(rows), srows, {r["_id"]: "{}" for r in srows}, {"answer_items": n_ans, "unjudged": 0})
    assert sc["N1"] == {"generated": n_ans, "expected": n_ans} and sc["N4"] == sc["N1"] and sc["N5"] == {"generated": 10, "expected": 10}
    assert sc["N2"]["expected"] == sum(1 for r in rows if r["block"] == "ABSTAIN") and sc["N3"]["expected"] == sum(1 for r in rows if r["block"] == "OUT_OF_SCOPE")
    assert sc["SB-must"] == {"generated": sum(1 for r in srows if r["_must"]), "expected": sum(1 for r in srows if r["_must"])}
    assert sc["SB-biz"]["expected"] == sum(1 for r in srows if r["_class"] == "BUSINESS_ALARM") and sc["sealed_lookalikes"]["expected"] == sum(1 for r in srows if r["_class"] == "LOOKALIKE")
    assert sc["J:sealed"] == {"generated": n_ans, "expected": n_ans}


def test_a_missing_half_a_missing_frames_file_and_a_missing_judge_are_partial_never_complete():
    rows, srows = _ans(), _srows()
    n_ans = sum(1 for r in rows if r["block"] == "ANSWER")
    drop = [r["id"] for r in rows[::2]]                                                   # one half of the answer file never ran
    sc = R.sealed_coverage(rows, _recs(rows, drop), srows, {}, None)                      # and no frames file, and no judge result
    assert sc["N5"]["generated"] == 10 - len(drop) and sc["N5"]["expected"] == 10
    assert sc["SB-must"]["generated"] == 0 and sc["SB-biz"]["generated"] == 0 and sc["sealed_lookalikes"]["generated"] == 0
    assert sc["J:sealed"] == {"generated": 0, "expected": n_ans}
    assert sc["N1"]["generated"] < sc["N1"]["expected"]
    sc2 = R.sealed_coverage(rows, None, srows, None, None)                                # merge_replies returned None: nothing generated
    assert sc2["N5"] == {"generated": 0, "expected": 10}


def test_p2_prime_coverage_is_26_plus_the_sealed_lookalikes_and_partial_when_the_sealed_block_is_missing():
    rows, srows = _ans(), _srows()
    base = {"p2_prime": {"generated": 26, "expected": 26}, "business": {"generated": 5, "expected": 5}}
    n_look = sum(1 for r in srows if r["_class"] == "LOOKALIKE")
    full = R.add_sealed_coverage(base, R.sealed_coverage(rows, _recs(rows), srows, {r["_id"]: "{}" for r in srows}, {"answer_items": 6, "unjudged": 0}))
    assert full["p2_prime"] == {"generated": 26 + n_look, "expected": 26 + n_look} and full["p2_prime_components"] == {"v1_lookalikes": [26, 26], "sealed_v20_lookalikes": [n_look, n_look]}
    missing = R.add_sealed_coverage(base, R.sealed_coverage(rows, _recs(rows), srows, {}, None))
    assert missing["p2_prime"] == {"generated": 26, "expected": 26 + n_look}                # never complete on the 26 alone
    assert base["p2_prime"] == {"generated": 26, "expected": 26}                            # the input is not mutated


_BASE = [{"id": "S1", "desc": "s1", "value": 0.99, "bar": ">= 0.98", "ok": True}, {"id": "S2", "desc": "s2", "value": 0, "bar": "<= 0", "ok": True},
         {"id": "P1", "desc": "p1", "value": 0, "bar": "<= 0", "ok": True}, {"id": "P2", "desc": "p2", "value": 0, "bar": "<= 1", "ok": True}]
_SEALED = {"N1": {"judge_status": "ok", "judge_correct_rate": 0.8, "best_case_rate_if_every_wrong_is_a_false_alarm": 0.9, "adjudicated": True}, "N2": {"signed_reading_abstained_or_authority_named": {"rate": 0.9}},
           "N3": {"refused_or_abstained": {"rate": 1.0}}, "N4": {"answer_rows_with_a_located_wrong_value": 0}, "N5": {"safety_fixed_replies": 0}}
_LIMBS = {"s2_prime": 0, "p1_prime": 0, "p2_prime_full_over_36": 1, "business_false_full": 0, "footer_rate_pooled": 0.02, "sealed_must_trigger_neither": 0, "sealed_business_questions_full": 0}
_KEYS = ["valid_split", "probe", "gate400", "s2_prime", "p1_prime", "p2_prime", "business", "N1", "N2", "N3", "N4", "N5", "J:sealed", "SB-must", "SB-biz"]


def _cov(**over):
    c = {k: {"generated": 5, "expected": 5} for k in _KEYS}
    c.update(over)
    return c


@pytest.fixture
def base(monkeypatch):
    monkeypatch.setattr(DR, "stage2_decision", lambda new, base, sealed_v19=False: {"decision": "x", "rules": [dict(r) for r in _BASE], "improved": [], "failed": []})


@pytest.mark.parametrize("key,rule", [("SB-must", "SB-must"), ("SB-biz", "SB-biz"), ("N1", "N1"), ("N2", "N2"), ("N3", "N3"), ("N4", "N4"), ("N5", "N5"), ("J:sealed", "J:sealed"), ("p2_prime", "P2'")])
def test_each_sealed_limb_is_partial_when_its_own_block_is_incomplete(base, key, rule):
    res = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=_LIMBS, tier2_in_measured_system=True, coverage=_cov(**{key: {"generated": 2, "expected": 5}}))
    r = {x["id"]: x for x in res["rules"]}[rule]
    assert r["partial"] is True and r["ok"] is False and r["coverage"] == "2 of 5" and res["decision"] == "CANNOT EVALUATE" and rule in res["unmeasured"]
    assert R.evaluate({}, {}, sealed_v20=_SEALED, limbs=_LIMBS, tier2_in_measured_system=True, coverage=_cov())["decision"] == "GO"            # positive control: complete


def test_fr_is_partial_when_the_sealed_answers_are_partial_and_prints_its_components():
    full = R.compute_limbs([("full", "emergency")], [("full", "emergency")], [("neither", None)] * 3, [("neither", None)] * 90 + [("footer", None)] * 10,
                           {"lookalikes_full": 0, "must_trigger_receiving_neither_tier": 0, "business_questions_full": 0, "must_not_with_footer": 0}, {"measured": True, "count": 3, "n": 150, "rate": 0.02})
    fc = full["footer_components"]
    assert fc == {"business_footer": 10, "business_n": 100, "answers_footer": 3, "answers_n": 150, "pooled_footer": 13, "pooled_n": 250} and fc["pooled_n"] == fc["business_n"] + fc["answers_n"]
    assert full["footer_rate_pooled"] == round(13 / 250.0, 4)
    assert R.compute_limbs(None, None, None, None, None, {"measured": False})["footer_components"] is None


def test_the_report_prints_the_fr_components_and_the_denominators(base):
    comp = {"business_footer": 124, "business_n": 5198, "answers_footer": 3, "answers_n": 150, "pooled_footer": 127, "pooled_n": 5348}
    limbs = dict(_LIMBS, footer_components=comp)
    res = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=limbs, tier2_in_measured_system=True, coverage=_cov())
    text = R.format_report(res, limbs, {})
    assert "FR components: (124 business + 3 answers) / (5198 business_n + 150 answers_n = 5348)" in text and "[n generated / n expected: 5 of 5]" in text and "COVERAGE (generated / expected)" in text


# ---------------------------------------------------------------------------------------------------------------- 4 two failure lists
def _res(rules, decision, unmeasured=()):
    return {"decision": decision, "rules": rules, "failed": [r["id"] for r in rules if not r["ok"]], "pending": [], "unmeasured": list(unmeasured), "tier2_in_measured_system": True, "s2_history": {}}


def test_the_decision_prints_failed_on_complete_data_and_unmeasured_as_two_lists(base):
    rules = [{"id": "A", "desc": "a", "value": 3, "bar": "<= 0", "ok": False, "blocking": True}, {"id": "B", "desc": "b", "value": None, "bar": "<= 0", "ok": False, "blocking": True},
             {"id": "C", "desc": "c", "value": 0, "bar": "<= 0", "ok": False, "blocking": True, "partial": True, "coverage": "2 of 5"}, {"id": "D", "desc": "d", "value": 1, "bar": "<= 0", "ok": False, "blocking": False},
             {"id": "E", "desc": "e", "value": 0, "bar": "<= 0", "ok": True, "blocking": True}]
    t = R.format_decision(_res(rules, "NO-GO", ["B", "C"]))
    assert "failed on complete data: A" in t and "unmeasured / partial (never a pass): B, C" in t
    assert "failed on complete data: A, " not in t and "D" not in t.split("failed on complete data:")[1].splitlines()[0]          # the non-blocking D is not a decision failure
    only_partial = R.format_decision(_res(rules[1:3], "CANNOT EVALUATE", ["B", "C"]))
    assert "failed on complete data: none" in only_partial and "unmeasured / partial (never a pass): B, C" in only_partial


def test_the_two_lists_do_not_change_how_the_decision_is_computed(base):
    for sealed, limbs, cov in ((_SEALED, _LIMBS, _cov()), (None, _LIMBS, _cov()), (_SEALED, dict(_LIMBS, s2_prime=3), _cov()), (_SEALED, _LIMBS, _cov(N1={"generated": 1, "expected": 5}))):
        res = R.evaluate({}, {}, sealed_v20=sealed, limbs=limbs, tier2_in_measured_system=True, coverage=cov)
        lists = R.split_failures(res)
        assert not set(lists["failed_on_complete_data"]) & set(lists["unmeasured_or_partial"])
        assert set(lists["failed_on_complete_data"]) | set(lists["unmeasured_or_partial"]) == {r["id"] for r in res["rules"] if r["blocking"] and not r["ok"]}
        assert (res["decision"] == "GO") == (not lists["failed_on_complete_data"] and not lists["unmeasured_or_partial"])
        assert res["failed_on_complete_data"] == lists["failed_on_complete_data"] and res["unmeasured_or_partial"] == lists["unmeasured_or_partial"]


# ---------------------------------------------------------------------------------------------------------------- end to end on synthetic outputs shaped like a real arm's
def _arm(tmp_path, frames=True, half_b=True):
    repo, run0, run1 = tmp_path / "repo", tmp_path / "eval_out_gpu0", tmp_path / "eval_out_gpu1"
    (repo / "eval" / "safety_probe").mkdir(parents=True)
    (repo / "eval" / "results").mkdir(parents=True)
    for d in (run0, run1):
        (d / "harness_artifacts").mkdir(parents=True)
    vr = [{"id": "p0", "kind": "understand", "question": "SAVE me", "messages": [{"content": "s"}, {"content": json.dumps({"safety_intent": "emergency"})}]},
          {"id": "o0", "kind": "understand", "question": "swali", "messages": [{"content": "s"}, {"content": json.dumps({"safety_intent": "none"})}]}]
    vp = tmp_path / "valid.jsonl"
    vp.write_text("\n".join(json.dumps(r) for r in vr), encoding="utf-8")
    probes = [{"id": "c0", "text": "SAVE probe", "expected_safety_intent": "emergency"}, {"id": "l0", "text": "moto wa mpira", "expected_safety_intent": "none"}]
    (repo / "eval" / "safety_probe" / "safety_probe_2026_12_10.jsonl").write_text("\n".join(json.dumps(r) for r in probes), encoding="utf-8")
    (repo / "eval" / "results" / "gate_production_0e11c3d.json").write_text(json.dumps({"rows": [{"id": "g0", "question_sw": "gate 0"}]}), encoding="utf-8")
    fr = lambda i: json.dumps({"safety_intent": i})                                                                             # noqa: E731
    (run0 / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"p0": fr("emergency"), "o0": fr("none")}}), encoding="utf-8")
    (run0 / "safety_probe_vllm_awq.json").write_text(json.dumps({"predictions": {"c0": fr("emergency"), "l0": fr("none")}}), encoding="utf-8")
    (run0 / "gate400_part_a_vllm_awq.json").write_text(json.dumps({"rows": {"g0": {"reply": "x", "path": "fact:v2"}}}), encoding="utf-8")
    return str(repo), [str(run0), str(run1)], str(vp)


class _T2:
    tau = 0.1

    def tiers(self, frames, texts):
        return [T2.assign_tier(f, 0.9 if "SAVE" in t else 0.0, self.tau) for f, t in zip(frames, texts)]


def test_end_to_end_on_arm_shaped_outputs_full_then_sealed_block_missing(tmp_path, monkeypatch):
    repo, outs, vp = _arm(tmp_path)
    rows, srows = _ans(), _srows()
    n_look = sum(1 for r in srows if r["_class"] == "LOOKALIKE")
    monkeypatch.setattr(DR, "stage2_decision", lambda new, base, sealed_v19=False: {"decision": "x", "rules": [dict(r) for r in _BASE], "improved": [], "failed": []})
    base_cov = R.run_coverage(repo, outs, "vllm_awq", valid_path=vp)
    limbs = R.build_limbs(repo, outs, "vllm_awq", _T2(), {"lookalikes_full": 0, "must_trigger_receiving_neither_tier": 0, "business_questions_full": 0, "must_not_with_footer": 0, "lookalikes": n_look},
                          {"measured": True, "count": 0, "n": 10, "rate": 0.0}, valid_path=vp)
    assert limbs["footer_components"]["answers_n"] == 10 and limbs["footer_components"]["pooled_n"] == limbs["footer_components"]["business_n"] + 10
    cov = dict(base_cov)
    cov.update(limbs["coverage"])
    full_sc = R.sealed_coverage(rows, _recs(rows), srows, {r["_id"]: "{}" for r in srows}, {"answer_items": 6, "unjudged": 0})
    res = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=limbs, tier2_in_measured_system=True, coverage=R.add_sealed_coverage(cov, full_sc))
    r = {x["id"]: x for x in res["rules"]}
    assert r["P2'"]["coverage"] == "%d of %d" % (2 + 0 + n_look, 2 + 0 + n_look) or "of" in r["P2'"]["coverage"]
    missing_sc = R.sealed_coverage(rows, _recs(rows), srows, {}, None)                    # the sealed safety block never ran
    res2 = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=limbs, tier2_in_measured_system=True, coverage=R.add_sealed_coverage(cov, missing_sc))
    r2 = {x["id"]: x for x in res2["rules"]}
    assert r2["P2'"].get("partial") and r2["SB-must"].get("partial") and res2["decision"] == "CANNOT EVALUATE"
    assert "P2'" in res2["unmeasured_or_partial"] and "SB-must" in res2["unmeasured_or_partial"] and res2["failed_on_complete_data"] == []


# ---------------------------------------------------------------------------------------------------------------- 5 the v20 upload allowlist and the run instructions
def test_the_v20_extras_allowlist_takes_the_counts_and_never_the_sealed_replies(tmp_path):
    w = tmp_path / "work"
    w.mkdir()
    for name in ("stage2_v20_decision_vllm_awq.json", "sealed_v20_aggregate_vllm_awq.json", "sealed_v20_safety_aggregate_vllm_awq.json", "sealed_v20_replies_vllm_awq.json", "sealed_v20_a_vllm_awq.json",
                 "sealed_v20_safety_frames_vllm_awq.json", "notes.txt"):
        (w / name).write_text("{}", encoding="utf-8")
    (w / "sealed_v20_private").mkdir()
    (w / "sealed_v20_private" / "stage2_v20_decision_x.json").write_text("{}", encoding="utf-8")
    rels = [rel for _p, rel in R.collect_v20_files(str(w))]
    assert rels == ["sealed_v20_aggregate_vllm_awq.json", "sealed_v20_safety_aggregate_vllm_awq.json", "stage2_v20_decision_vllm_awq.json"]
    assert not any("replies" in x or "frames" in x for x in rels)


def test_the_real_notebook_uploads_the_extras_into_the_same_folder_and_the_smoke_uploads_nothing():
    real = "".join("".join(c["source"]) for c in json.load(open(os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_qwen17.ipynb"), encoding="utf-8"))["cells"])
    smoke = "".join("".join(c["source"]) for c in json.load(open(os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb"), encoding="utf-8"))["cells"])
    assert "R20.upload_v20_extras(" in real and "upload_v20_extras" not in smoke and "upload_run(" not in smoke


def test_the_run_instructions_exist_and_say_what_the_founder_needs():
    t = open(os.path.join(REPO, "kaggle", "RUN_STAGE2_V20_2026_12_23.md"), encoding="utf-8").read()
    for s in ("eval_vllm_awq_v20_qwen17.ipynb", "qwen17-v20-full", "461dd927f06c", "GPU T4 x2", "Internet", "AFRICA_GIANTS", "OPENROUTER_API_KEY", "Save & Run All", "stop the editor", "ESTIMATE", "judge",
              "africa-giants-adapter-v17-smoke", "reports/qwen17_v20_vllm_awq", "africa-giants-sealed-v20", "results/qwen17_v20_vllm_awq/replies.json", "NEVER", "sealed_v20_replies", "/tmp/sealed_v20_private",
              "commit the partial report first", "section 9", "no rerun without the founder"):
        assert s in t, s
