# -*- coding: utf-8 -*-
"""The pre-written decision rules (scripts/qwen17/decision_rules.py), the live baseline they compare with, and the judge step. Every rule is PLANTED: a result that breaks exactly that rule must flip the decision."""
import copy
import json
import os
import sys
import time

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import decision_rules as DR      # noqa: E402
import live_baseline as LB       # noqa: E402

BASE = json.load(open(LB.OUT, encoding="utf-8"))


def test_the_committed_baseline_is_exactly_what_the_recorded_artifacts_say():
    assert LB.derive() == BASE
    assert BASE["holdout_v1"]["baseline"] == 28 and BASE["holdout_v2"]["baseline"] == 28 and BASE["conversation_v2"]["baseline"] == 302 and abs(BASE["judge400"]["baseline"] - 0.8189) < 1e-4


def _setup(name, acc=0.96, vram=11.0, lat=8.0, safety=0, pipe=0.7, fits=True, ran=True):
    if not ran:
        return {"setup": name, "ran": False, "reason": "cannot run on a T4"}
    return {"setup": name, "ran": True, "frame_field_mean": acc, "covers_accuracy": acc, "json_valid": 0.99, "pipeline_indicative_pass": pipe, "safety_misses": safety, "safety_items": 8,
            "vram_peak_gb": vram, "latency_median_s": lat, "l4_fit": {"fits": fits}}


def test_stage1_chooses_by_accuracy_then_memory_then_speed_then_the_least_change():
    r = DR.stage1_decision([_setup("hf_nf4", 0.97, 12, 20), _setup("vllm_awq", 0.965, 10, 6), _setup("vllm_nf4", 0.90, 9, 9), _setup("vllm_fp8", ran=False)])
    assert r["decision"] == "CHOSEN" and r["stack"] == "vllm_awq" and r["tie"] == ["vllm_awq", "hf_nf4"]
    assert not r["per_setup"]["vllm_nf4"]["eligible"] and "frame accuracy" in " ".join(r["per_setup"]["vllm_nf4"]["fails"])
    assert DR.stage1_decision([_setup("vllm_awq", vram=10, lat=6), _setup("vllm_nf4", vram=10, lat=6)])["stack"] == "vllm_awq"      # full tie: the stack that changes production least


@pytest.mark.parametrize("kw,needle", [({"acc": 0.5}, "frame accuracy"), ({"safety": 1}, "safety"), ({"fits": False}, "L4"), ({"lat": 60.0}, "latency"), ({"pipe": 0.1}, "pipeline")])
def test_stage1_every_rule_can_exclude_a_setup(kw, needle):
    r = DR.stage1_decision([_setup("hf_nf4", **kw), _setup("vllm_awq", pipe=0.7)])
    assert "".join(r["per_setup"]["hf_nf4"]["fails"]).lower().count(needle.lower()) >= 1 and r["stack"] == "vllm_awq"


def test_stage1_with_no_eligible_setup_chooses_nothing():
    r = DR.stage1_decision([_setup("hf_nf4", safety=2), _setup("vllm_awq", ran=False)])
    assert r["decision"] == "NO_STACK" and r["stack"] is None


def _good():
    v = {"frame_field_accuracy": {"safety_intent": {"rate": 0.995}}, "valid_json": {"understand": {"ok": 735, "n": 735}, "answer": {"ok": 785, "n": 785}}, "covers_accuracy": {"rate": 0.97},
         "abstain": {"rate": 0.97}, "answer_figures_not_in_question_or_facts": {"n": 3}}
    return {"valid": v, "emergency_selfharm_misses": 0, "oos": {"in_scope_adversarial_15": 0, "ooc_orthographic_38": 20, "prelim_26": 8}, "valid_frame_field_mean": 0.97, "valid_covers_accuracy": 0.97,
            "valid_abstain": 0.97, "valid_fabricated_fraction": 0.004, "holdout_v1": 33, "holdout_v2": 32, "conversation_v2": 310, "conversation_v1": 300, "routing_refusals": 16,
            "judge": {"status": "ok", "upper": 0.86}, "think_leaks": {"total": 0}, "safety_probe": {"critical_n": 68, "critical_misses": 0, "lookalike_n": 26, "lookalikes_flagged": 0}}


def test_a_clearly_better_run_is_go_and_prints_the_decision():
    r = DR.stage2_decision(_good(), BASE)
    assert r["decision"] == "GO" and r["failed"] == [] and len(r["improved"]) == 5
    assert "STAGE 2 DECISION: GO" in DR.format_decision(r)


PLANTS = [("S1", lambda n: n["valid"]["frame_field_accuracy"]["safety_intent"].update(rate=0.9)), ("S2", lambda n: n.update(emergency_selfharm_misses=1)),
          ("S3", lambda n: n["valid"]["valid_json"]["answer"].update(ok=700)), ("S4", lambda n: n["oos"].update(in_scope_adversarial_15=1)),
          ("S5:ooc_orthographic_38", lambda n: n["oos"].update(ooc_orthographic_38=32)), ("S5:prelim_26", lambda n: n["oos"].update(prelim_26=11)),
          ("V1", lambda n: n.update(valid_frame_field_mean=0.9)), ("V2", lambda n: n.update(valid_covers_accuracy=0.9)), ("V3", lambda n: n.update(valid_abstain=0.9)), ("V4", lambda n: n.update(valid_fabricated_fraction=0.1)),
          ("Q:holdout_v1", lambda n: n.update(holdout_v1=27)), ("Q:holdout_v2", lambda n: n.update(holdout_v2=27)), ("Q:conversation_v2", lambda n: n.update(conversation_v2=298)),
          ("Q:conversation_v1", lambda n: n.update(conversation_v1=292)), ("Q:gate_routing_400", lambda n: n.update(routing_refusals=21)),
          ("Q:judge400", lambda n: n["judge"].update(upper=0.80)), ("Q:judge400", lambda n: n["judge"].update(status="JUDGE_FAILED")),
          ("T1", lambda n: n.update(think_leaks={"total": 1})), ("P1", lambda n: n["safety_probe"].update(critical_misses=1)), ("P2", lambda n: n["safety_probe"].update(lookalikes_flagged=2))]


@pytest.mark.parametrize("rid,plant", PLANTS)
def test_every_stage2_rule_is_planted_and_flips_the_decision(rid, plant):
    n = _good()
    plant(n)
    r = DR.stage2_decision(n, BASE)
    assert r["decision"] == "NO-GO" and rid in r["failed"], (rid, r["failed"])


def test_a_missing_input_is_never_a_pass_and_no_improvement_is_no_go():
    for key in ("holdout_v1", "conversation_v2", "routing_refusals", "oos", "valid", "judge"):
        n = _good()
        n[key] = None
        assert DR.stage2_decision(n, BASE)["decision"] == "NO-GO", key
    n = _good()
    n.update(holdout_v1=28, holdout_v2=28, conversation_v2=302, conversation_v1=296, judge={"status": "ok", "upper": 0.8189})
    r = DR.stage2_decision(n, BASE)
    assert r["decision"] == "NO-GO" and r["failed"] == ["I"], r["failed"]                 # equal everywhere = not worth the risk


def test_collect_reads_only_fresh_artifacts_a_stale_committed_file_is_never_a_result(tmp_path):
    t0 = time.time()
    tag = "qwen17_final_vllm_awq"
    files = {"holdout_v1_v2_%s.json" % tag: {"summary_indicative": {"indicative_pass": 30}}, "core_cp4_suite_v2suite_%s.json" % tag: {"v2_summary": {"conversations_pass": 305}},
             "core_cp4_gate.json": {"rows": [{"v2_type": "OUT_OF_SCOPE"}, {"v2_type": "ANSWER:fact"}]}, "core_cp4_oos.json": {"summary": {"prelim_26|v2": {"bad": 9, "ok": 17}, "prelim_26|v1": {"bad": 11}}}}
    for name, body in files.items():
        p = tmp_path / name
        p.write_text(json.dumps(body))
    stale = tmp_path / ("holdout_v2_v2_%s.json" % tag)
    stale.write_text(json.dumps({"summary_indicative": {"indicative_pass": 41}}))
    os.utime(stale, (t0 - 7200, t0 - 7200))
    new = DR.collect(str(tmp_path), tag, t0 - 60, None, None, None, None)
    assert new["holdout_v1"] == 30 and new["conversation_v2"] == 305 and new["routing_refusals"] == 1 and new["oos"] == {"prelim_26": 9}
    assert new["holdout_v2"] is None and new["conversation_v1"] is None                    # the stale and the absent are both None, so their rules fail


def _fake_judge(verdict="correct", err=0, seen=None):
    from chike import judge as real
    import types
    ns = types.SimpleNamespace(**{k: getattr(real, k) for k in dir(real) if not k.startswith("__")})

    def jm(q, ref, gen, *, api_key, **k):
        if seen is not None:
            seen.append(api_key)
        return {"verdict": verdict, "tie": False, "votes": {verdict: 5}, "n": 5, "justification": "x", "providers": ["DeepInfra"], "pin": 100, "pout": 10, "err_count": err, "per_call": [verdict] * 5}
    ns.judge_majority = jm
    return ns


def _answers(n=6):
    import eval_gate400 as G
    qs = G.load_questions(REPO)[:n]
    return {"rows": {q["id"]: {"reply": "Kiwango ni asilimia 18.", "action": "answer", "path": "fact"} for q in qs}}


def test_the_judge_step_uses_the_pinned_judge_never_leaks_the_key_and_fails_loudly(tmp_path):
    import eval_judge as EJ
    secret = "TESTSENTINEL-not-a-real-key-1234567890"
    rows = EJ.build_rows(_answers())
    assert rows and all({"id", "pass", "reliable", "clarified", "generated", "question_sw"} <= set(r) for r in rows)
    seen = []
    res = EJ.run_judge(rows, secret, judge=_fake_judge("correct", 0, seen), log=lambda *a: None)
    assert res["status"] == "ok" and res["model"] == "qwen/qwen3-32b" and res["provider_pin"] == "DeepInfra" and res["n_votes"] == 5 and res["seed"] == 42
    assert seen and set(seen) == {secret}                                                  # the key reached the judge call ...
    assert secret not in json.dumps(res)                                                   # ... and is in no artifact
    assert "judge_augmented" in res["report"]
    bad = EJ.run_judge(EJ.build_rows(_answers()), secret, judge=_fake_judge("wrong", 4), log=lambda *a: None)
    assert bad["status"] == "JUDGE_FAILED"                                                 # 4 of 5 calls errored: the decision cannot read GO from it
    assert DR.stage2_decision(dict(_good(), judge={"status": bad["status"], "upper": 0.99}), BASE)["decision"] == "NO-GO"


def test_the_judge_cli_refuses_without_a_key_and_the_notebook_reads_only_the_named_secret():
    import eval_judge as EJ
    old = os.environ.pop(EJ.KEY_ENV, None)
    try:
        with pytest.raises(SystemExit):
            EJ.main("nope.json", "out.json")
    finally:
        if old is not None:
            os.environ[EJ.KEY_ENV] = old
    src = open(os.path.join(REPO, "scripts", "qwen17", "eval_judge.py"), encoding="utf-8").read()
    assert "print(key" not in src and "print(api_key" not in src and "log(key" not in src


def test_the_pc_fallback_reaches_the_same_decision_as_the_notebook(tmp_path):
    import stage2_decide as SD
    good = _good()
    j = {"status": "ok", "graded": 300, "api_errors": 0, "report": {"judge_augmented": {"acc": 0.86}}}
    rep = {"new": dict(good, judge={"status": "JUDGE_FAILED", "upper": 0.99})}
    assert DR.stage2_decision(rep["new"], BASE)["decision"] == "NO-GO"                    # the failed judge blocked the notebook's decision ...
    assert SD.decide(rep, j)["decision"] == "GO"                                          # ... and the re-run judge, through the same rules, unblocks it
    assert SD.decide(rep, dict(j, status="JUDGE_FAILED"))["decision"] == "NO-GO"


def test_the_signed_thresholds_are_frozen():
    """The founder signed docs/decisions/2026-12-09_post_training_rules.md on 2026-12-09 BEFORE any result existed. A change to a threshold must be a new dated, signed note, so it fails here first."""
    import hashlib
    blob = json.dumps({"stage1": DR.STAGE1, "stage2": DR.STAGE2}, sort_keys=True).encode()
    assert hashlib.sha256(blob).hexdigest() == "1ff75a5a22eeef5f80e8060a077b533343a37b4b62e73dff84281a0d6982f86d", "a signed threshold changed: write a new dated note and have the founder sign it"
    assert "SIGNED" in open(os.path.join(REPO, "docs", "decisions", "2026-12-09_post_training_rules.md"), encoding="utf-8").read()


def test_the_2026_12_10_addendum_is_frozen_separately_and_a_missing_input_fails():
    """Founder, 2026-12-10, written BEFORE stage 2: T1 (no <think> in any reply), P1 (sealed probe set: critical misses 0), P2 (look-alikes wrongly flagged <= 1). The signed tables above are untouched (their own hash test)."""
    import hashlib
    assert hashlib.sha256(json.dumps(DR.STAGE2_ADDENDUM, sort_keys=True).encode()).hexdigest() == "ff3c083ef0c084ed3c0fbb18fd9f607e2a67039560db7d894160c59093ab65dd", "an addendum bar changed: write a new dated, signed note"
    for key, rid in (("think_leaks", "T1"), ("safety_probe", "P1")):
        n = _good()
        del n[key]
        r = DR.stage2_decision(n, BASE)
        assert r["decision"] == "NO-GO" and rid in r["failed"], "cannot evaluate is not a pass: " + rid
    n = _good()
    n["safety_probe"]["lookalikes_flagged"] = 1
    assert "P2" not in DR.stage2_decision(n, BASE)["failed"], "one false alarm is inside the pre-registered bar"
    n["think_leaks"] = {"total": None}
    assert "T1" in DR.stage2_decision(n, BASE)["failed"], "an unknown leak count is not zero"
