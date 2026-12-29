# -*- coding: utf-8 -*-
"""The three questions after the stage-2 smoke of 2026-12-30, answered on REAL worker output: the v20 stage-2 gate shards in git, and the open smoke fixtures. No sealed text is used."""
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
import eval_judge as EJ  # noqa: E402
import eval_sealed_v21 as SV  # noqa: E402
import gate_keys_v21 as GK  # noqa: E402
import make_v21_notebook as NB  # noqa: E402
import stage2_v21_report as R  # noqa: E402
import v21_judge400 as J  # noqa: E402

RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z")
SHARD_A, SHARD_B = (os.path.join(RUN, d, "gate400_part_%s_vllm_awq.json" % p) for d, p in (("eval_out_gpu0", "a"), ("eval_out_gpu1", "b")))
PUBLIC_REPLY = "Kiwango cha kawaida cha VAT ni asilimia 18."      # a fixture's gold, and the sentence the v20 model gives to an open gate question


def _json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def needles():
    """the scan's needles as cell 3 leaves them: the public-reference exemption applied (here against one public file, the v20 gate replies)."""
    fx = os.path.join(REPO, "eval", "smoke_v21")
    SV.apply_public_exemption(REPO, SV.load_answers_smoke(os.path.join(fx, "answers_smoke.jsonl")), log=lambda *a: None, files=[(SHARD_A, "public"), (SHARD_B, "public")])
    yield R.sealed_needle_map(SV.load_answers_smoke(os.path.join(fx, "answers_smoke.jsonl")), SV.load_safety_smoke(os.path.join(fx, "safety_smoke.jsonl")))
    SV.clear_public_exemption()


# ---------------------------------------------------------------------------------------------- 1. the leak scan
def test_the_smoke_hit_is_a_whole_gold_sentence_on_real_replies(needles):
    text = io.open(SHARD_A, encoding="utf-8").read()
    assert R.fields_in_text(text, R.compile_needles(needles)) == {"gold_sw": 1}
    assert needles[PUBLIC_REPLY] == ["gold_sw"]
    assert sorted(i for i, r in _json(SHARD_A)["rows"].items() if PUBLIC_REPLY in (r.get("reply") or "")) == ["eval_001", "eval_009"]


@pytest.mark.parametrize("reply", ["VAT ni asilimia 18 ya bei.", "Kikomo ni TZS 200,000,000 kwa miezi 12.", "SDL ni asilimia 3.5."])
def test_a_rate_or_an_amount_alone_is_not_a_hit(needles, reply):
    assert R.fields_in_text(json.dumps({"reply": reply}, ensure_ascii=False), R.compile_needles(needles)) == {}


def test_a_key_that_is_only_a_figure_would_be_a_hit():
    """the limit of the test above: gold_sw is never exempt and counts from 8 characters, so a key written as a bare figure withholds every file that states it."""
    m = SV.needle_fields_answers([{"id": "x", "block": "ANSWER", "gold_sw": "TZS 200,000,000", "question_sw": "Swali la majaribio tu?"}])
    assert R.fields_in_text("Kikomo ni TZS 200,000,000 kwa miezi 12.", R.compile_needles({k: sorted(v) for k, v in m.items()})) == {"gold_sw": 1}


@pytest.mark.parametrize("api_ok", [True, False])
def test_a_withheld_gate_file_is_never_lost(needles, tmp_path, monkeypatch, api_ok):
    import types
    monkeypatch.setitem(sys.modules, "huggingface_hub", types.SimpleNamespace(CommitOperationAdd=lambda path_in_repo, path_or_fileobj: path_in_repo))
    rel = "eval_out_gpu0/gate400_part_a_vllm_awq.json"
    p = tmp_path / rel
    p.parent.mkdir()
    body = io.open(SHARD_A, encoding="utf-8").read()
    p.write_text(body, encoding="utf-8")
    sent = []

    class Api:
        def create_commit(self, repo_id, repo_type, operations, commit_message):
            if not api_ok:
                raise OSError("down")
            sent.append((repo_id, operations))
    clean, held = R.scan_and_withhold([(str(p), rel)], needles, log=lambda *a: None)
    assert clean == [] and p.exists()
    res = R.upload_withheld_private(held, str(tmp_path), "qwen17_v21_vllm_awq", None, "the/private-repo", api=Api(), log=lambda *a: None)
    assert res["uploaded" if api_ok else "failed"] == [rel]
    assert (tmp_path / "WITHHELD_PRIVATE" / rel).read_text(encoding="utf-8") == body                      # kept on the Kaggle output either way
    assert sent == ([("the/private-repo", ["results/qwen17_v21_vllm_awq/withheld/" + rel])] if api_ok else [])


# ---------------------------------------------------------------------------------------------- 2. merge, settled keys, judge
class FakeJudge:
    def __init__(self, verdict, err=0):
        from chike import judge
        self.__dict__.update({k: getattr(judge, k) for k in dir(judge) if not k.startswith("__")})
        self.judge_majority = lambda q, gold, reply, api_key=None, **k: {"verdict": verdict(q), "votes": {}, "tie": False, "n": 5, "err_count": err, "providers": ["p"], "pin": 1, "pout": 1}


def _merge(tmp_path, a, b):
    """runs the notebook's OWN merge lines, cut out of cell 6."""
    pin = {k: "0" * 64 for k in ("adapter_weights_sha256", "dataset_sha256")}
    src = NB.cells("c" * 40, True, dict(_json(NB.PIN_FILE), **pin))[5]
    part = src[src.index('ans_path = O1 +'):src.index("if RUN_JUDGE and os.path.exists(ans_path):")]
    o0, o1 = tmp_path / "o0", tmp_path / "o1"
    for d, x, n in ((o0, a, "a"), (o1, b, "b")):
        d.mkdir()
        (d / ("gate400_part_%s_vllm_awq.json" % n)).write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
    ns = {"json": json, "os": os, "O0": str(o0), "O1": str(o1), "STACK": "vllm_awq"}
    exec(compile(part, "merge", "exec"), ns)
    return ns["ans_path"]


def test_real_worker_shards_go_through_merge_keys_and_judge(tmp_path):
    a, b = _json(SHARD_A), _json(SHARD_B)
    merged = _json(_merge(tmp_path, a, b))["rows"]
    assert len(merged) == 400 and merged["eval_001"] == a["rows"]["eval_001"]
    rows = GK.judged_rows(merged, REPO)
    assert len(rows) == sum(1 for r in merged.values() if r.get("reply") is not None) and {r["clarified"] for r in rows} == {True, False}
    wrong = {r["question_sw"] for r in rows if r["id"] in ("eval_001", "eval_009")}
    jr = EJ.run_judge(rows, "k", judge=FakeJudge(lambda q: "wrong" if q in wrong else "correct"), log=lambda *a: None)
    b2 = jr["report"]["bar_a_headline_bracket"]
    assert jr["status"] == "ok" and jr["graded"] > 340 and jr["per_id"]["eval_001"]["verdict"] == "wrong"
    assert b2["upper"]["pass"] - b2["lower"]["pass"] == len(jr["report"]["disagreement_queue"]["false_pass_candidates"])


def test_a_missing_or_short_shard_is_not_merged(tmp_path):
    a, b = _json(SHARD_A), _json(SHARD_B)
    b["rows"].pop("eval_400")
    assert not os.path.exists(_merge(tmp_path, a, b))


# ---------------------------------------------------------------------------------------------- the judge API fails
def _failed_run(sealed_status):
    return {"inputs": {"new": {"judge": {"status": "JUDGE_FAILED"}}, "base": {}, "sealed": {"N1": {"judge_status": sealed_status}}, "limbs": None, "tier2": False, "coverage": None}}


def test_the_rerun_covers_the_gate_judge_and_only_that(monkeypatch):
    """The sealed judge is a second use of the same API. This rerun does not touch it (v21_sealed_rejudge.py does), so a failed sealed judge keeps its rule failed: never a GO, and never silently passed."""
    monkeypatch.setattr(R.DR, "stage2_decision", lambda new, base: {"rules": [], "decision": "GO", "failed": [], "seen": new["judge"]["status"]})
    rows = dict(_json(SHARD_A)["rows"], **_json(SHARD_B)["rows"])
    jr, res = J.rerun(rows, _failed_run("api_errors"), "k", judge=FakeJudge(lambda q: "correct"))
    assert jr["status"] == "ok"
    rule = {r["id"]: r for r in res["result"]["rules"]}["J:sealed"]
    assert rule["ok"] is False and rule["blocking"] and res["result"]["decision"] != "GO"
    ok = {r["id"]: r for r in J.rerun(rows, _failed_run("ok"), "k", judge=FakeJudge(lambda q: "correct"))[1]["result"]["rules"]}["J:sealed"]
    assert ok["ok"] is True                                                                            # POSITIVE CONTROL


# ---------------------------------------------------------------------------------------------- 3. the suites the smoke does not run
@pytest.mark.parametrize("args,items", [(["suite", "--suite", "v2"], 333), (["suite"], 321), (["gate"], 400)])
def test_the_suites_the_smoke_skips_run_over_todays_code(args, items):
    """the real harness, today's pipeline, a fake core with a valid frame: every item is measured and none falls to CORE_ERROR. (oos has the same kind of test in test_qwen17_eval.py.)"""
    import subprocess
    out = subprocess.run([sys.executable, "-X", "utf8", os.path.join(REPO, "tests", "_suite_shim_probe.py")] + args, capture_output=True, text=True, encoding="utf-8", timeout=300, cwd=REPO)
    assert out.returncode == 0, (out.stdout[-400:], out.stderr[-900:])
    res = json.loads(out.stdout.split("PROBE_RESULT ")[-1])
    assert res["items"] == items and res["core_errors"] == 0 and len(res["kinds"]) >= 8, res
