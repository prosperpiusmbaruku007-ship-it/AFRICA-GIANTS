# -*- coding: utf-8 -*-
"""Stage 1 of the post-training eval: the serving smoke (scripts/qwen17/serving_smoke_*.py, qwen17_kaggle/serving_smoke_qwen17.ipynb). CPU only."""
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import serving_smoke_report as SR   # noqa: E402
import serving_smoke_set as SS      # noqa: E402

NB = os.path.join(REPO, "qwen17_kaggle", "serving_smoke_qwen17.ipynb")
VALID = os.path.join(REPO, "datasets", "qwen17", "valid.jsonl")


def _cells():
    return ["".join(c["source"]) for c in json.load(open(NB, encoding="utf-8"))["cells"]]


def _rows():
    return [json.loads(l) for l in open(VALID, encoding="utf-8") if l.strip()]


def test_the_item_set_is_fixed_stratified_and_the_same_on_every_call():
    a, b = SS.select(_rows()), SS.select(_rows())
    assert [i["item"] for i in a] == [i["item"] for i in b] and SS.set_hash(a) == SS.set_hash(b)
    assert 55 <= len(a) <= 70 and SS.strata_counts(a) == SS.N
    assert len({i["item"] for i in a}) == len(a)
    assert {"frame", "answer", "gate", "conversation"} == {i["type"] for i in a}
    assert sum(1 for i in a if i["stratum"] == "frame_safety") == 6                    # the safety strata are really populated (R20: not an empty category)
    assert all(json.loads(i["row"]["messages"][-1]["content"]).get("covers") is False for i in a if i["stratum"] == "answer_abstain")


def test_the_item_set_changes_when_the_population_changes():
    rows = [r for r in _rows() if r["id"] not in {i["item"] for i in SS.select(_rows())}]
    assert SS.set_hash(SS.select(rows)) != SS.set_hash(SS.select(_rows()))


def _ran(setup, acc, vram, lat, safety, fits=True):
    return {"setup": setup, "ran": True, "frame_field_mean": acc, "covers_accuracy": acc, "json_valid": 1.0, "pipeline_indicative_pass": acc, "safety_misses": safety, "safety_items": 8,
            "vram_peak_gb": vram, "latency_median_s": lat, "l4_fit": {"fits": fits}}


def test_recommendation_is_accuracy_first_then_memory_then_speed_and_never_trades_safety():
    res = [_ran("hf_nf4", 0.95, 11.0, 9.0, 0), _ran("vllm_awq", 0.945, 10.5, 2.0, 0), _ran("vllm_nf4", 0.90, 9.0, 3.0, 0), {"setup": "vllm_fp8", "ran": False, "reason": "cc"}]
    r = SR.recommend(res)
    assert r["recommended"] == "vllm_awq", r                                          # within 0.01 of the best accuracy, so the tie goes to memory then speed
    assert [x["setup"] for x in r["ranked"]][:2] == ["vllm_awq", "hf_nf4"] and r["not_run"][0]["setup"] == "vllm_fp8"
    res2 = [_ran("hf_nf4", 0.90, 11.0, 9.0, 0), _ran("vllm_awq", 0.97, 10.5, 2.0, 2)]
    r2 = SR.recommend(res2)
    assert r2["recommended"] == "hf_nf4" and r2["excluded"][0]["setup"] == "vllm_awq"   # a safety regression is not bought with accuracy
    assert SR.recommend([_ran("a", 0.9, 30.0, 1.0, 0, fits=False)])["recommended"] is None


def test_l4_fit_arithmetic_matches_the_chike_core_settings():
    awq, fp8, big = SR.l4_fit(9.5), SR.l4_fit(15.0), SR.l4_fit(23.0)
    assert awq["fits"] and fp8["fits"] and not big["fits"]
    assert awq["full_length_sequences"] > fp8["full_length_sequences"] >= 1
    assert abs(SR.MAX_LEN * SR.KV_BYTES_PER_TOKEN / 2 ** 30 - 1.25) < 0.01             # 40 layers x 2 x 8 KV heads x 128 x 2 bytes x 8192 tokens
    assert SR.FP8_ESTIMATE["untested"] and not SR.FP8_ESTIMATE["ran"]


def test_notebook_is_cuda_free_pinned_and_chains_the_four_setups():
    heavy = {"torch", "transformers", "peft", "bitsandbytes", "accelerate", "vllm", "datasets"}
    for src in _cells():
        for n in ast.walk(ast.parse(src)):
            names = [a.name.split(".")[0] for a in n.names] if isinstance(n, ast.Import) else [n.module.split(".")[0]] if isinstance(n, ast.ImportFrom) and n.module else []
            assert not (set(names) & heavy), names
    cells = _cells()
    pins = json.loads(cells[1].split("PINS = ", 1)[1].split("\nbad = []", 1)[0])
    assert {os.path.basename(k) for k in pins} == {"eval_worker.py", "eval_local.py", "eval_scoring.py", "eval_suites.py", "serving_smoke_worker.py", "serving_smoke_set.py", "serving_smoke_report.py", "decision_rules.py", "vllm_env.py", "report_upload.py", "think_guard.py", "prompting.py"}
    for rel, want in pins.items():
        assert hashlib.sha256(open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest() == want, rel + ": regenerate (python scripts/qwen17/make_serving_smoke_notebook.py)"
    joined = "\n".join(cells)
    for m in ("hf_nf4", "vllm_awq", "vllm_nf4", "vllm_fp8"):
        assert m in joined
    assert "print(TOKEN" not in joined


def _worker(mode):
    cfg = {"mode": mode, "adapter_dir": ".", "repo_dir": REPO, "valid_path": VALID, "out_dir": tempfile.mkdtemp(), "gpu_index": 0}
    p = os.path.join(cfg["out_dir"], "cfg.json")
    json.dump(cfg, open(p, "w"))
    out = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "qwen17", "serving_smoke_worker.py"), p], capture_output=True, text=True, timeout=300, cwd=REPO)
    assert out.returncode == 0, out.stderr[-600:]
    return json.load(open(os.path.join(cfg["out_dir"], "smoke_%s.json" % mode), encoding="utf-8"))


def test_fp8_is_recorded_untested_and_a_setup_that_cannot_run_writes_its_reason():
    r = _worker("vllm_fp8")
    assert r["ran"] is False and r["untested"] and "8.9" in r["reason"] and r["estimate"]["fit"]["fits"]
    r2 = _worker("vllm_awq")                                                            # no vLLM / no GPU on this machine: a finding with the exact reason, not a crash
    assert r2["ran"] is False and r2["reason"]


def _L(path):
    return [json.loads(l) for l in open(os.path.join(REPO, path), encoding="utf-8") if l.strip()]


def test_the_stage_1_set_and_the_founder_holdout_are_disjoint_by_id_and_by_text():
    items = SS.select(_rows())
    ho = _L("eval/conversation/holdout_founder/holdout_v1.jsonl") + _L("eval/conversation/holdout_founder/holdout_v2.jsonl")
    ho_ids, ho_text = {c["id"] for c in ho}, {SS._norm(t["u"]) for c in ho for t in c["turns"]}
    assert len(ho_text) > 40, "the hold-out text set must be populated or the disjointness check is vacuous (R20)"
    convs = [i for i in items if i["type"] == "conversation"]
    assert len(convs) == 11 and SS.strata_counts(items)["multi_turn_b"] == 5 and "holdout" not in SS.strata_counts(items)
    for i in convs:
        assert i["conv"]["id"] not in ho_ids
        assert not ({SS._norm(t["u"]) for t in i["conv"]["turns"]} & ho_text), i["item"]
    for i in items:                                                                    # nothing else in the set may be a hold-out message either (gate questions, frame and answer rows)
        txt = {SS._norm(i["question"])} if i["type"] == "gate" else {SS._norm(i["row"].get("question", ""))} if i["type"] != "conversation" else set()
        assert not (txt & ho_text), i["item"]
    assert "holdout_run" not in open(os.path.join(REPO, "scripts", "qwen17", "serving_smoke_set.py"), encoding="utf-8").read().split('"""', 2)[2].replace("holdout_texts", "")


def test_the_disjointness_check_is_not_inert_a_planted_holdout_conversation_is_caught():
    ho_text = SS.holdout_texts()
    planted = {"id": "X", "turns": [{"u": next(iter(ho_text))}]}
    assert SS._touches(planted, ho_text) and not SS._touches({"id": "Y", "turns": [{"u": "swali jipya kabisa lisilo kwenye seti"}]}, ho_text)


def test_stage1_notebook_prints_the_decision_by_the_pre_written_rules():
    c6 = _cells()[5]
    assert "DR.stage1_decision(RES)" in c6 and "STAGE 1 DECISION" in c6 and "NO_STACK" in c6
