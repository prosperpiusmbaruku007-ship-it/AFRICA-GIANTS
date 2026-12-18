# -*- coding: utf-8 -*-
"""The post-training eval (scripts/qwen17/eval_*.py, qwen17_kaggle/eval_qwen17.ipynb). CPU only; the model is a fake. The shim test runs a REAL existing harness (cp4_run) through the fake `modal` in a clean
subprocess so nothing leaks into the pytest process."""
import ast
import hashlib
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import eval_local as EL          # noqa: E402
import eval_scoring as ES        # noqa: E402
import eval_suites as SU         # noqa: E402

NB = os.path.join(REPO, "qwen17_kaggle", "eval_qwen17.ipynb")
HEAVY = {"torch", "transformers", "peft", "bitsandbytes", "accelerate", "vllm", "datasets"}


def _cells():
    return ["".join(c["source"]) for c in json.load(open(NB, encoding="utf-8"))["cells"]]


def test_registry_points_at_real_harnesses_and_baselines():
    assert SU.check_registry() == []
    assert {"valid_split", "holdout_v1", "holdout_v2", "conversation_v2", "gate400_a", "gate400_b"} <= {s["id"] for s in SU.SUITES}
    assert all(s["sealed"] or s["id"] == "valid_split" for s in SU.SUITES)
    assert "{label}" not in " ".join(SU.argv_for(SU.SUITES[1], "x"))


def test_parent_notebook_imports_no_cuda_library_and_never_prints_the_token():
    for src in _cells():
        tree = ast.parse(src)
        for n in ast.walk(tree):
            names = [a.name.split(".")[0] for a in n.names] if isinstance(n, ast.Import) else [n.module.split(".")[0]] if isinstance(n, ast.ImportFrom) and n.module else []
            assert not (set(names) & HEAVY), names
    joined = "\n".join(_cells())
    assert "print(TOKEN" not in joined and "print(\"token" not in joined.lower().replace("token found", "")
    assert 'allow_patterns' in joined and "AFRICA_GIANTS" in joined and "HF_TOKEN" in joined
    assert 'r") == 32' in joined.replace(" ", "") or "acfg.get(\"r\") == 32" in joined             # the approved rank is asserted on the downloaded adapter


def test_notebook_pins_match_the_eval_files_and_run_two_arms_in_parallel():
    cells = _cells()
    pins = json.loads(cells[1].split("PINS = ", 1)[1].split("\nbad = []", 1)[0])
    assert set(pins) == {"scripts/qwen17/" + f for f in ("eval_worker.py", "eval_local.py", "eval_scoring.py", "eval_suites.py", "eval_gate400.py", "eval_judge.py", "eval_sealed_v19.py", "decision_rules.py", "vllm_env.py", "safety_probe_score.py", "report_upload.py")} | {"eval/results/live_baseline_2026_12_09.json", "chike/think_guard.py", "chike/prompting.py", "eval/safety_probe/safety_probe_2026_12_10.jsonl", "eval/safety_probe/BARS.json"}
    for rel, want in pins.items():
        got = hashlib.sha256(open(os.path.join(REPO, rel), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
        assert got == want, rel + ": regenerate the notebook (python scripts/qwen17/make_eval_notebook.py)"
    assert cells[4].count("CUDA_VISIBLE_DEVICES") == 1 and "Popen" in cells[4]
    assert "dataset_sha256" in cells[2] and "CLEARED" in cells[2]


def test_the_fake_modal_serves_core_and_model_and_refuses_the_unknown():
    core = EL.LocalCore(lambda m, s, n: {"text": '{"a": 1}' if s else "hi"}, generate_batch=lambda jobs: [{"text": "b%d" % i} for i, _ in enumerate(jobs)])
    sys.path.insert(0, REPO)
    from chike.core_v2 import client as _client
    saved_modal, saved_core = sys.modules.get("modal"), _client.ModalCore
    try:
        _body(core)
    finally:                                                                          # the shim must never leak into the other tests of the pytest process
        _client.ModalCore = saved_core
        if saved_modal is None:
            sys.modules.pop("modal", None)
        else:
            sys.modules["modal"] = saved_modal


def _body(core):
    EL.install(core)
    import modal
    inst = modal.Cls.from_name("chike-core", "CoreQwen")()
    assert inst.generate.remote([{"role": "user", "content": "x"}], None, 5)["text"] == "hi"
    assert inst.generate.spawn([{"role": "user", "content": "x"}], {"t": 1}, 5).get(timeout=1)["text"] == '{"a": 1}'
    assert [o["text"] for o in inst.generate_batch.remote([{"messages": []}, {"messages": []}])] == ["b0", "b1"]
    try:
        modal.Cls.from_name("chike-inference", "ChikeModel")
        raise AssertionError("no stand-in was installed for ChikeModel, so asking for it must fail loudly")
    except KeyError:
        pass
    from chike.core_v2 import client
    assert client.ModalCore() is core


def test_unguided_json_failures_are_counted():
    core = EL.LocalCore(lambda m, s, n: {"text": "not json"})
    core.understand([], {"type": "object"})
    core.phrase([], 10)
    assert core.json_failures == 1 and core.calls == 2


def _row(kind, **kw):
    gold = {"topic": "sdl", "ask_type": "rate", "is_smalltalk": False, "slots": {"employee_count": 3, "amount": None}} if kind == "understand" else {"covers": False, "answer": ""}
    base = {"id": "r1", "kind": kind, "rule_id": "U01", "category": "C01", "question": "x?", "facts": ["SDL ni asilimia 3.5"],
            "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}, {"role": "assistant", "content": json.dumps(gold)}]}
    base.update(kw)
    return base


def test_scoring_perfect_and_perturbed_and_the_scorer_is_not_inert():
    u, a = _row("understand"), _row("answer", id="r2", rule_id="CV05", category="C09")
    perfect = {u["id"]: u["messages"][-1]["content"], a["id"]: a["messages"][-1]["content"]}
    s = ES.score([u, a], perfect)
    assert s["frame_field_accuracy"]["topic"]["rate"] == 1.0 and s["frame_field_accuracy"]["slots.employee_count"]["rate"] == 1.0
    assert s["covers_accuracy"]["rate"] == 1.0 and s["abstain"]["rate"] == 1.0 and s["valid_json"]["understand"]["rate"] == 1.0
    wrong = json.loads(u["messages"][-1]["content"])
    wrong["topic"] = "paye"
    wrong["slots"]["employee_count"] = 4
    bad_ans = json.dumps({"covers": True, "answer": "Kiwango ni asilimia 9 na TZS 777,000"})
    s2 = ES.score([u, a], {u["id"]: json.dumps(wrong), a["id"]: bad_ans})
    assert s2["frame_field_accuracy"]["topic"]["rate"] == 0.0 and s2["frame_field_accuracy"]["slots.employee_count"]["rate"] == 0.0
    assert s2["covers_accuracy"]["rate"] == 0.0 and s2["abstain"]["rate"] == 0.0
    assert s2["answer_figures_not_in_question_or_facts"]["n"] == 1               # the invented figure is flagged
    s3 = ES.score([u], {u["id"]: "garbage"})
    assert s3["valid_json"]["understand"]["rate"] == 0.0


def test_the_real_valid_split_scores_perfectly_against_itself():
    path = os.path.join(REPO, "datasets", "qwen17", "valid.jsonl")
    if not os.path.exists(path):
        return
    rows = ES.load_rows(path)[:200]
    s = ES.score(rows, {r["id"]: r["messages"][-1]["content"] for r in rows})
    assert s["valid_json"]["understand"]["rate"] == 1.0 and s["valid_json"]["answer"]["rate"] == 1.0
    assert all(v["rate"] == 1.0 for v in s["frame_field_accuracy"].values())
    assert s["covers_accuracy"]["rate"] == 1.0


def test_a_real_harness_runs_through_the_shim_in_a_clean_process():
    """cp4_run `oos` mode needs only chike-core: run it with a fake core that returns a fixed out-of-scope frame, from a throwaway cwd copy of the label so nothing in eval/results is overwritten."""
    probe = os.path.join(REPO, "tests", "_eval_shim_probe.py")
    out = subprocess.run([sys.executable, probe], capture_output=True, text=True, timeout=600, cwd=REPO)
    assert out.returncode == 0, (out.stdout[-500:], out.stderr[-900:])
    line = [x for x in out.stdout.splitlines() if x.startswith("PROBE_RESULT ")]
    assert line, out.stdout[-500:]
    res = json.loads(line[-1][len("PROBE_RESULT "):])
    assert res["core_calls"] >= 1 and res["harness_exit"] == "ok" and res["rows"] == 79, res


def test_local_model_serves_run_and_run_v2_with_the_production_return_contract():
    sys.path.insert(0, REPO)
    from chike.model_abstraction import FakeBackend
    from chike.orchestrator import Orchestrator
    core = EL.LocalCore(lambda m, s, n: {"text": "{}"})
    orch = Orchestrator(backend=FakeBackend(scripted_reply="MARKER"), retriever=lambda _q: [])
    model = EL.LocalModel(orch, core, lambda q, k=3: [("fact", 0.9)], lambda q, items: [(i, 0.1) for i, _ in items])
    v1 = model.run.remote("SDL ni asilimia ngapi?")
    assert "reply" in v1 and "path" in v1
    v2 = model.run_v2.remote("SDL ni asilimia ngapi?", None, phrase=True, covers=True, cards=True)
    assert "served_by" in v2 and v2["served_by"]["core"] == "local-eval"
    assert model.run_v2.remote("  ")["error"] == "No message provided"
    assert model.scored_facts.remote("q") == [("fact", 0.9)]


def test_stage2_notebook_reads_only_the_named_judge_secret_judges_inside_and_prints_the_decision():
    cells = _cells()
    joined = "\n".join(cells)
    assert 'JUDGE_SECRET_NAME = "OPENROUTER_API_KEY"' in cells[0] and "AFRICA_GIANTS" in cells[2] and "ATTACH IT, AND AFRICA_GIANTS" in cells[0]
    assert "get_secret(JUDGE_SECRET_NAME)" in cells[3] and "del _k" in cells[3]            # checked before the GPU hours; the value is not kept
    assert "get_secret(JUDGE_SECRET_NAME)" in cells[5] and "del key" in cells[5] and "EJ.run_judge(" in cells[5] and "DR.format_decision(RESULT)" in cells[5]
    assert "FALLBACK on the PC" in cells[5] and "gate400_" in cells[5]
    for bad in ("print(key", "print(_k", "print(TOKEN", "environ[JUDGE_SECRET_NAME]", "OPENROUTER_API_KEY=", "os.environ[\"OPENROUTER"):
        assert bad not in joined, bad
    assert "dict(os.environ" in cells[4] and "get_secret" not in cells[4]                  # the workers never see the judge key
