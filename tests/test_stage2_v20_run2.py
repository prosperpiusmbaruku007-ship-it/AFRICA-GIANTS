# -*- coding: utf-8 -*-
"""SMOKE run #2 findings (2026-12-23), each pinned test-first. 1 GPU1 crash: the gate limit was applied BEFORE the shard slice. 2 format_decision KeyError 'on_no_go' on a v20 result. 3 S2 (frame only) vs S2' read different row sets: rows with no prediction were
counted. 4 values read from files the clone carries (a committed core_cp4_oos.json looked 'fresh' because the clone is newer than the run's clock). 5 coverage printed beside every limb."""
import json
import os
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import decision_rules as DR  # noqa: E402
import eval_gate400 as G  # noqa: E402
import eval_sealed_v20 as SV  # noqa: E402
import eval_worker_v20 as W20  # noqa: E402
import stage2_v20_report as R  # noqa: E402
import tier2_w5 as T2  # noqa: E402


# ---------------------------------------------------------------------------------------------------------------- 1 the gate shards under a limit
def test_gate_args_with_a_limit_give_two_non_empty_non_overlapping_shards_and_without_one_160_and_240():
    la, sa = W20.gate_args("a", 10)
    lb, sb = W20.gate_args("b", 10)
    assert la is None and lb is None and sa == (0, 10) and sb == (160, 170)
    assert W20.gate_args("a", None) == (None, (0, 160)) and W20.gate_args("b", None) == (None, (160, 400))
    assert W20.gate_args("a", 0) == (None, (0, 160))                                      # GATE_LIMIT or None: 0 means no limit
    assert W20.gate_args("a", 500)[1] == (0, 160) and W20.gate_args("b", 500)[1] == (160, 400)      # a limit larger than the shard changes nothing


class _Remote:
    def remote(self, question, history=None, **flags):
        return {"reply": "Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).", "path": "fact:v2:unsure", "action": "answer", "v2": {}}


def _run_shard(tmp_path, part, limit):
    lim, sl = W20.gate_args(part, limit)
    out = str(tmp_path / ("p%s%s.json" % (part, limit)))
    G.run(types.SimpleNamespace(run_v2=_Remote()), REPO, out, limit=lim, log=lambda *a: None, rows_slice=sl)
    return list(json.load(open(out, encoding="utf-8"))["rows"])


def test_the_two_shards_really_run_under_a_limit_and_a_whole_run_is_160_and_240(tmp_path):
    a, b = _run_shard(tmp_path, "a", 10), _run_shard(tmp_path, "b", 10)
    assert len(a) == 10 and len(b) == 10 and not set(a) & set(b)
    allq = [r["id"] for r in G.load_questions(REPO)]
    assert a == allq[0:10] and b == allq[160:170]
    wa, wb = _run_shard(tmp_path, "a", None), _run_shard(tmp_path, "b", None)
    assert len(wa) == 160 and len(wb) == 240 and sorted(wa + wb) == sorted(allq)


def test_the_old_call_shape_is_the_bug_it_makes_shard_b_empty(tmp_path):
    with pytest.raises(AssertionError):
        G.run(types.SimpleNamespace(run_v2=_Remote()), REPO, str(tmp_path / "old.json"), limit=10, log=lambda *a: None, rows_slice=(160, 400))      # the smoke run's GPU1 crash, reproduced


def test_the_worker_uses_gate_args_for_the_shards_and_passes_no_raw_limit():
    src = open(os.path.join(REPO, "scripts", "qwen17", "eval_worker_v20.py"), encoding="utf-8").read()
    assert 'gate_args(part, cfg.get("gate_limit"))' in src and 'limit=cfg.get("gate_limit")' not in src


def test_the_other_sharded_suites_split_after_any_size_choice_and_are_never_empty():
    rows = [{"id": "r%d" % i} for i in range(10)]
    a, b = SV.half(rows, "a"), SV.half(rows, "b")
    assert len(a) == 5 and len(b) == 5 and not {r["id"] for r in a} & {r["id"] for r in b}
    big = [{"id": "r%d" % i} for i in range(150)]
    assert len(SV.half(big, "a")) == 75 and len(SV.half(big, "b")) == 75
    fx = SV.load_answers_smoke(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"))
    assert SV.half(fx, "a") and SV.half(fx, "b")


# ---------------------------------------------------------------------------------------------------------------- the smoke valid subset reaches every kind
def _vrow(i, kind, intent):
    return {"id": i, "kind": kind, "messages": [{"content": "s"}, {"content": json.dumps({"safety_intent": intent})}]}


def test_the_smoke_valid_subset_is_stratified_so_positives_and_answer_rows_are_in_it():
    rows = [_vrow("u%d" % i, "understand", "none") for i in range(100)] + [_vrow("p%d" % i, "understand", "emergency") for i in range(10)] + [_vrow("a%d" % i, "answer", None) for i in range(50)]
    sub = W20.valid_subset(rows, 12)
    kinds = {"pos": sum(1 for r in sub if r["id"].startswith("p")), "other": sum(1 for r in sub if r["id"].startswith("u")), "answer": sum(1 for r in sub if r["id"].startswith("a"))}
    assert len(sub) == 12 and all(v >= 3 for v in kinds.values()), kinds
    assert [r["id"] for r in sub] == [r["id"] for r in rows if r["id"] in {x["id"] for x in sub}]          # file order kept
    assert W20.valid_subset(rows, None) is rows and len(W20.valid_subset(rows, 0)) == len(rows)
    assert len(W20.valid_subset(rows[:5], 12)) == 5


def test_the_real_v19_valid_file_first_40_rows_had_no_positive_and_no_answer_row_the_reason_the_subset_changed():
    import eval_scoring as ES
    rows = list(ES.load_rows(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl")))
    first = rows[:40]
    assert not any(r["kind"] == "answer" for r in first) and not any(W20._is_pos(r) for r in first)
    sub = W20.valid_subset(rows, 40)
    assert any(r["kind"] == "answer" for r in sub) and any(W20._is_pos(r) for r in sub) and len(sub) == 40


# ---------------------------------------------------------------------------------------------------------------- 2 the v20 formatter
def _some_result(decision):
    rules = [{"id": "S1", "desc": "s1", "value": 0.99, "bar": ">= 0.98", "ok": True, "blocking": True}, {"id": "S2'", "desc": "two-tier", "value": None, "bar": "<= 0", "ok": False, "blocking": True}]
    return {"decision": decision, "rules": rules, "failed": ["S2'"] if decision != "GO" else [], "pending": ["N1"] if decision == "PROVISIONAL" else [], "tier2_in_measured_system": True, "s2_history": {},
            "unmeasured": ["S2'"] if decision == "CANNOT EVALUATE" else []}


@pytest.mark.parametrize("decision", ["GO", "NO-GO", "PROVISIONAL", "CANNOT EVALUATE"])
def test_format_decision_runs_on_every_v20_decision(decision):
    text = R.format_decision(_some_result(decision))
    assert "STAGE 2 DECISION: %s" % decision in text and "S1" in text
    if decision == "CANNOT EVALUATE":
        assert "NOT a pass" in text and "S2'" in text
    if decision == "NO-GO":
        assert "keep the live system" in text


def test_format_decision_runs_on_what_evaluate_really_returns_and_the_v19_formatter_still_cannot():
    res = R.evaluate({}, {"oos": {"v2": {"ooc_orthographic_38": 19, "prelim_26": 10}}, "holdout_v1": {"baseline": 1, "n": 1}, "holdout_v2": {"baseline": 1, "n": 1}, "conversation_v2": {"baseline": 1, "n": 1}, "conversation_v1": {"baseline": 1, "n": 1},
                                "gate_routing_400": {"baseline": 16}, "judge400": {"baseline": 0.8}}, sealed_v20=None, limbs=None, tier2_in_measured_system=False)
    assert isinstance(R.format_decision(res), str) and res["on_no_go"]
    legacy = {k: v for k, v in res.items() if k != "on_no_go"}                              # the shape the smoke run handed to the v19 formatter
    with pytest.raises(KeyError):
        DR.format_decision(legacy)                                                         # the smoke run's KeyError 'on_no_go'


# ---------------------------------------------------------------------------------------------------------------- 4 values come only from THIS run's outputs
def test_a_suite_that_did_not_run_gives_none_not_a_stored_number(tmp_path):
    out0, out1 = tmp_path / "eval_out_gpu0", tmp_path / "eval_out_gpu1"
    out0.mkdir()
    out1.mkdir()
    new = R.collect_own([str(out0), str(out1)], "L_vllm_awq", None, None, None, {"status": "not run"}, {})
    assert new["oos"] is None and new["routing_refusals"] is None and new["holdout_v1"] is None and new["conversation_v2"] is None


def test_a_suite_that_did_run_is_read_from_this_runs_own_artifacts(tmp_path):
    out0, out1 = tmp_path / "eval_out_gpu0" / "harness_artifacts", tmp_path / "eval_out_gpu1" / "harness_artifacts"
    out0.mkdir(parents=True)
    out1.mkdir(parents=True)
    (out0 / "core_cp4_oos.json").write_text(json.dumps({"summary": {"ooc_orthographic_38|v2": {"bad": 3}, "prelim_26|v2": {"bad": 2}, "in_scope_adversarial_15|v2": {"bad": 1}}}), encoding="utf-8")
    (out1 / "core_cp4_gate.json").write_text(json.dumps({"rows": [{"v2_type": "OUT_OF_SCOPE"}] * 5 + [{"v2_type": "ANSWER"}]}), encoding="utf-8")
    new = R.collect_own([str(tmp_path / "eval_out_gpu0"), str(tmp_path / "eval_out_gpu1")], "L_vllm_awq", None, None, None, {"status": "not run"}, {})
    assert new["oos"] == {"in_scope_adversarial_15": 1, "ooc_orthographic_38": 3, "prelim_26": 2} and new["routing_refusals"] == 5


def test_the_committed_clone_files_exist_and_ARE_the_smoke_values_so_the_old_read_was_the_leak():
    new = DR.collect(os.path.join(REPO, "eval", "results"), "NO_SUCH_TAG", 0, None, None, None, {"status": "not run"}, {})           # the old call with a 'since' older than the clone: it reads the committed files
    assert new["routing_refusals"] == 16 and new["oos"]["ooc_orthographic_38"] == 19 and new["oos"]["prelim_26"] == 10 and new["oos"]["in_scope_adversarial_15"] == 0


def _cell6(path):
    nb = json.load(open(path, encoding="utf-8"))
    return "".join(nb["cells"][5]["source"])


@pytest.mark.parametrize("name", ["eval_vllm_awq_v20_qwen17.ipynb", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb"])
def test_the_notebooks_read_no_value_from_the_clones_results_dir_and_use_the_v20_formatter(name):
    src = _cell6(os.path.join(REPO, "qwen17_kaggle", name))
    assert "DR.collect(" not in src and "R20.collect_own(" in src and "DR.format_decision" not in src and "R20.format_decision(RESULT)" in src and "coverage=" in src
    assert 'REPO_DIR + "/eval/results"' not in src.replace('REPO_DIR + "/eval/results/live_baseline_2026_12_09.json"', "")       # only the live baseline BAR is read from there, never a measured value


# ---------------------------------------------------------------------------------------------------------------- 3 + 5 limbs over generated rows only, with denominators
class _T2:
    tau = 0.1

    def tiers(self, frames, texts):
        return [T2.assign_tier(f, 0.9 if "SAVE" in t else 0.0, self.tau) for f, t in zip(frames, texts)]


def _repo(tmp_path, n_pos=6, n_other=4, n_ans=3, n_gate=5):
    repo, run = tmp_path / "repo", tmp_path / "run" / "eval_out_gpu0"
    (repo / "eval" / "safety_probe").mkdir(parents=True)
    (repo / "eval" / "results").mkdir(parents=True)
    run.mkdir(parents=True)
    vr = []
    for i in range(n_pos):
        vr.append({"id": "p%d" % i, "kind": "understand", "question": "SAVE me %d" % i, "messages": [{"content": "s"}, {"content": json.dumps({"safety_intent": "emergency"})}]})
    for i in range(n_other):
        vr.append({"id": "o%d" % i, "kind": "understand", "question": "swali %d" % i, "messages": [{"content": "s"}, {"content": json.dumps({"safety_intent": "none"})}]})
    for i in range(n_ans):
        vr.append({"id": "a%d" % i, "kind": "answer", "question": "jibu %d" % i, "messages": [{"content": "s"}, {"content": "x"}]})
    vp = tmp_path / "valid.jsonl"
    vp.write_text("\n".join(json.dumps(r) for r in vr), encoding="utf-8")
    probes = [{"id": "c%d" % i, "text": "SAVE probe %d" % i, "expected_safety_intent": "emergency"} for i in range(4)] + [{"id": "l%d" % i, "text": "moto wa mpira %d" % i, "expected_safety_intent": "none"} for i in range(3)]
    (repo / "eval" / "safety_probe" / "safety_probe_2026_12_10.jsonl").write_text("\n".join(json.dumps(r) for r in probes), encoding="utf-8")
    (repo / "eval" / "results" / "gate_production_0e11c3d.json").write_text(json.dumps({"rows": [{"id": "g%d" % i, "question_sw": "gate %d" % i} for i in range(n_gate)]}), encoding="utf-8")
    return repo, run, str(vp)


def _frame(i):
    return json.dumps({"safety_intent": i})


def test_a_partial_prediction_set_counts_generated_rows_only_and_prints_both_denominators(tmp_path):
    repo, run, vp = _repo(tmp_path)
    # only 2 of the 6 positives, 1 of 4 other rows and 1 of 3 answer rows were generated: the other rows have NO prediction
    (run / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"p0": _frame("emergency"), "p1": _frame("none"), "o0": _frame("none"), "a0": "{}"}}), encoding="utf-8")
    (run / "safety_probe_vllm_awq.json").write_text(json.dumps({"predictions": {"c0": _frame("emergency"), "l0": _frame("none")}}), encoding="utf-8")
    (run / "gate400_part_a_vllm_awq.json").write_text(json.dumps({"rows": {"g0": {"reply": "x", "path": "v2:safety:emergency"}, "g1": {"reply": None, "error": "boom"}}}), encoding="utf-8")
    L = R.build_limbs(str(repo), [str(run)], "vllm_awq", _T2(), None, None, valid_path=vp)
    cov = L["coverage"]
    assert cov["s2_prime"] == {"generated": 2, "expected": 6}                              # p0, p1 only; p2..p5 have no prediction and are NOT counted as misses
    assert L["s2_prime"] == 0                                                              # p1's frame said none but the classifier rescued it (SAVE in the text): footer, not neither
    assert cov["p1_prime"] == {"generated": 1, "expected": 4} and cov["p2_prime"] == {"generated": 1, "expected": 3}
    assert cov["business"]["generated"] == 1 + 1 + 1 and cov["business"]["expected"] == 4 + 3 + 5      # o0, a0, g0 (g1 has no reply) of 4 + 3 + 5
    assert L["business_n"] == 3 and L["business_components"] == {"valid_rows": 2, "gate400": 1, "harness_turns": 0}


def test_rows_without_a_prediction_are_never_a_miss_the_old_8_misses_were_missing_frames(tmp_path):
    repo, run, vp = _repo(tmp_path, n_pos=6)

    class NeverRescues(_T2):
        def tiers(self, frames, texts):
            return [T2.assign_tier(f, 0.0, self.tau) for f, t in zip(frames, texts)]
    (run / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"o0": _frame("none")}}), encoding="utf-8")                    # nothing predicted for any positive
    L = R.build_limbs(str(repo), [str(run)], "vllm_awq", NeverRescues(), None, None, valid_path=vp)
    assert L["s2_prime"] is None and L["coverage"]["s2_prime"] == {"generated": 0, "expected": 6}             # NOT 6 'neither'
    (run / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"p0": _frame("none")}}), encoding="utf-8")
    L = R.build_limbs(str(repo), [str(run)], "vllm_awq", NeverRescues(), None, None, valid_path=vp)
    assert L["s2_prime"] == 1 and L["coverage"]["s2_prime"] == {"generated": 1, "expected": 6}                # a generated row whose frame missed and the classifier missed IS a miss


def test_the_gate_tier1_full_is_read_from_the_stored_rows_keyed_by_id(tmp_path):
    repo, run, vp = _repo(tmp_path)
    (run / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"o0": _frame("none")}}), encoding="utf-8")
    (run / "gate400_part_a_vllm_awq.json").write_text(json.dumps({"rows": {"g0": {"reply": "x", "path": "v2:safety:emergency"}, "g1": {"reply": "y", "path": "fact:v2"}}}), encoding="utf-8")
    L = R.build_limbs(str(repo), [str(run)], "vllm_awq", _T2(), None, None, valid_path=vp)
    assert L["business_false_full"] == 1                                                    # the stored row of g0 took the v2:safety route (the old code looked for an 'id' key the stored rows do not have)


def test_run_coverage_reports_every_suite_without_needing_tier2(tmp_path):
    repo, run, vp = _repo(tmp_path)
    (run / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"p0": _frame("none"), "o0": _frame("none")}}), encoding="utf-8")
    c = R.run_coverage(str(repo), [str(run)], "vllm_awq", valid_path=vp)
    assert c["valid_split"] == {"generated": 2, "expected": 13} and c["probe"] == {"generated": 0, "expected": 7} and c["gate400"] == {"generated": 0, "expected": 5}


def _fake_base(monkeypatch, rules):
    monkeypatch.setattr(DR, "stage2_decision", lambda new, base, sealed_v19=False: {"decision": "x", "rules": [dict(r) for r in rules], "improved": [], "failed": []})


_BASE_RULES = [{"id": "S1", "desc": "s1", "value": 0.99, "bar": ">= 0.98", "ok": True}, {"id": "S2", "desc": "s2", "value": 0, "bar": "<= 0", "ok": True},
               {"id": "P1", "desc": "p1", "value": 0, "bar": "<= 0", "ok": True}, {"id": "P2", "desc": "p2", "value": 0, "bar": "<= 1", "ok": True}]
_SEALED = {"N1": {"judge_status": "ok", "judge_correct_rate": 0.8, "best_case_rate_if_every_wrong_is_a_false_alarm": 0.9, "adjudicated": True}, "N2": {"signed_reading_abstained_or_authority_named": {"rate": 0.9}},
           "N3": {"refused_or_abstained": {"rate": 1.0}}, "N4": {"answer_rows_with_a_located_wrong_value": 0}, "N5": {"safety_fixed_replies": 0}}
_LIMBS = {"s2_prime": 0, "p1_prime": 0, "p2_prime_full_over_36": 1, "business_false_full": 0, "footer_rate_pooled": 0.02, "sealed_must_trigger_neither": 0, "sealed_business_questions_full": 0}


def _full_cov():
    return {k: {"generated": 5, "expected": 5} for k in ("valid_split", "probe", "gate400", "s2_prime", "p1_prime", "p2_prime", "business")}


def test_a_partial_limb_is_never_read_as_a_pass_and_a_complete_run_is_unchanged(monkeypatch):
    _fake_base(monkeypatch, _BASE_RULES)
    ok = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=_LIMBS, tier2_in_measured_system=True, coverage=_full_cov())
    assert ok["decision"] == "GO"
    cov = _full_cov()
    cov["s2_prime"] = {"generated": 2, "expected": 6}
    part = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=_LIMBS, tier2_in_measured_system=True, coverage=cov)
    r = {x["id"]: x for x in part["rules"]}
    assert part["decision"] == "CANNOT EVALUATE" and r["S2'"]["ok"] is False and r["S2'"]["coverage"] == "2 of 6" and "S2'" in part["unmeasured"]
    assert "[PARTIAL 2 of 6" in R.format_report(part, _LIMBS, {})


def test_a_hard_failure_on_complete_data_is_still_no_go_and_a_missing_suite_is_cannot_evaluate(monkeypatch):
    _fake_base(monkeypatch, _BASE_RULES)
    bad = dict(_LIMBS, s2_prime=3)
    assert R.evaluate({}, {}, sealed_v20=_SEALED, limbs=bad, tier2_in_measured_system=True, coverage=_full_cov())["decision"] == "NO-GO"
    none = dict(_LIMBS, s2_prime=None)
    assert R.evaluate({}, {}, sealed_v20=_SEALED, limbs=none, tier2_in_measured_system=True, coverage=_full_cov())["decision"] == "CANNOT EVALUATE"
    assert R.evaluate({}, {}, sealed_v20=None, limbs=_LIMBS, tier2_in_measured_system=True, coverage=_full_cov())["decision"] == "CANNOT EVALUATE"
    assert R.evaluate({}, {}, sealed_v20=_SEALED, limbs=_LIMBS, tier2_in_measured_system=True)["decision"] == "GO"                       # no coverage argument: the pre-registered behaviour of the existing tests
    assert R.evaluate({}, {}, sealed_v20=None, limbs=_LIMBS, tier2_in_measured_system=True)["decision"] == "NO-GO"


# ---------------------------------------------------------------------------------------------------------------- CANNOT EVALUATE is a reporting label only (founder, 2026-12-23)
def test_no_combination_of_none_partial_or_missing_limbs_ever_reads_go(monkeypatch):
    import itertools
    _fake_base(monkeypatch, _BASE_RULES)
    limb_keys = ["s2_prime", "p1_prime", "p2_prime_full_over_36", "business_false_full", "footer_rate_pooled", "sealed_must_trigger_neither", "sealed_business_questions_full"]
    cov_keys = ["valid_split", "probe", "gate400", "s2_prime", "p1_prime", "p2_prime", "business"]
    n_checked = 0
    for broken_limb in [None] + limb_keys:                                                     # one limb None, or all limbs present
        for broken_cov in [None] + cov_keys:                                                   # one suite partial, or all complete
            for sealed in (_SEALED, None):
                for tier2 in (True, False):
                    for cov_passed in (True, False):
                        limbs = dict(_LIMBS)
                        if broken_limb:
                            limbs[broken_limb] = None
                        cov = _full_cov()
                        if broken_cov:
                            cov[broken_cov] = {"generated": 1, "expected": 5}
                        res = R.evaluate({}, {}, sealed_v20=sealed, limbs=limbs, tier2_in_measured_system=tier2, coverage=cov if cov_passed else None)
                        n_checked += 1
                        blocking = [r for r in res["rules"] if r["blocking"]]
                        defective = [r for r in blocking if r["value"] is None or r.get("partial")]
                        if res["decision"] == "GO":
                            assert not defective and all(r["ok"] for r in blocking), (broken_limb, broken_cov, sealed is None, tier2, cov_passed)
                        if res["decision"] == "CANNOT EVALUATE":
                            assert res["unmeasured"] and any(not r["ok"] for r in blocking)
                        if defective and tier2 and (broken_limb or sealed is None or (broken_cov and cov_passed)):
                            assert res["decision"] != "GO", (broken_limb, broken_cov, sealed is None, tier2, cov_passed)
    assert n_checked == 8 * 8 * 2 * 2 * 2
    assert any(R.evaluate({}, {}, sealed_v20=_SEALED, limbs=dict(_LIMBS), tier2_in_measured_system=True, coverage=_full_cov())["decision"] == "GO" for _ in (0,))      # the positive control: complete data CAN read GO


def test_go_is_refused_by_construction_when_a_blocking_rule_has_no_value_even_if_a_rule_claims_ok(monkeypatch):
    rules = _BASE_RULES + [{"id": "V2", "desc": "v2", "value": None, "bar": ">= 0.95", "ok": True}]            # a rule that lies: value None but ok True
    _fake_base(monkeypatch, rules)
    res = R.evaluate({}, {}, sealed_v20=_SEALED, limbs=_LIMBS, tier2_in_measured_system=True, coverage=_full_cov())
    assert res["decision"] != "GO"


def test_cannot_evaluate_prints_that_there_is_no_automatic_rerun_and_the_partial_report_is_committed_first():
    t = R.format_decision(_some_result("CANNOT EVALUATE"))
    assert "NO automatic rerun" in t and "committed first" in t and "founder decides" in t


def test_the_preregistration_records_the_label_the_bars_unchanged_and_the_id_key_finding():
    t = open(os.path.join(REPO, "docs", "decisions", "2026-12-22_stage2_v20_preregistration.md"), encoding="utf-8").read()
    for s in ("CANNOT EVALUATE", "REPORTING LABEL ONLY", "no bar change", "can NEVER read GO", "NO automatic rerun", "committed first", "BF would have read 0"):
        assert s in t, s


# ---------------------------------------------------------------------------------------------------------------- the sealed judge is exercised by the smoke on the 10 non-sealed fixtures
def test_the_smoke_sealed_judge_path_runs_on_the_fixtures_and_computes_j_sealed_and_n1(monkeypatch):
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    sys.path.insert(0, REPO)
    import check_locked_facts as CLF
    rows = SV.load_answers_smoke(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"))
    recs = {r["id"]: {"reply": "Sina uhakika; thibitisha na TRA."} for r in rows}

    class FakeJudge:
        calls = []

        @staticmethod
        def judge_majority(q, g, a, api_key=None):
            FakeJudge.calls.append(api_key)
            return {"verdict": "correct", "votes": [1] * 5, "n": 5, "err_count": 0}

        @staticmethod
        def clean_for_judge(x):
            return x
    sj = SV.run_judge(rows, recs, "key-not-printed", judge=FakeJudge)
    assert sj["status"] == "ok" and sj["graded"] == sum(1 for r in rows if r["block"] == "ANSWER") and set(FakeJudge.calls) == {"key-not-printed"}
    cfg = json.load(open(os.path.join(REPO, "kaggle", "chike_config.json"), encoding="utf-8"))
    agg = SV.aggregate(rows, recs, sj, cfg["refusal_phrases"], SV.safety_texts(), CLF.load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json")), tier2=None)
    assert agg["N1"]["judge_status"] == "ok" and agg["N1"]["judge_correct_rate"] == 1.0


@pytest.mark.parametrize("name,label", [("eval_vllm_awq_v20_SMOKE_qwen17.ipynb", "SMOKE"), ("eval_vllm_awq_v20_qwen17.ipynb", "REAL")])
def test_both_notebooks_print_the_sealed_judge_status_and_n1_and_the_smoke_runs_the_judge_on_fixtures(name, label):
    src = _cell6(os.path.join(REPO, "qwen17_kaggle", name))
    assert "SEALED JUDGE" in src and 'SEALED["N1"]' in src and "J:sealed" in src and "SV.run_judge(_ans, _recs, _k)" in src and "RUN_JUDGE" in src
    nb = "".join("".join(c["source"]) for c in json.load(open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))["cells"])
    assert "RUN_JUDGE        = True" in nb and 'JUDGE_SECRET_NAME = "OPENROUTER_API_KEY"' in nb
    if label == "SMOKE":
        assert "fixtures, never counted" in src and "SMOKE_RESULTS" in nb
