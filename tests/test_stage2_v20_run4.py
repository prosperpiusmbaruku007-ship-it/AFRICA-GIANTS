# -*- coding: utf-8 -*-
"""SMOKE run #4 follow-ups (2026-12-23). 1 the FAIL-CLOSED upload scan: before any upload to the -smoke repo every file is scanned against the sealed texts held in memory, with the sealed leak guard's own rule; a file with any hit is withheld (moved to the
private dir), only its NAME and a hit COUNT are printed. 2 the stored limbs dict carries the same coverage as COVERAGE."""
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
import report_upload as RU  # noqa: E402
import stage2_v20_report as R  # noqa: E402
import tier2_w5 as T2  # noqa: E402

FX_A = os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl")
FX_S = os.path.join(REPO, SV.SMOKE_DIR, "safety_smoke.jsonl")


def _rows():
    return SV.load_answers_smoke(FX_A), SV.load_safety_smoke(FX_S)


# ---------------------------------------------------------------------------------------------------------------- the needles follow the leak guard's rule
def test_needles_are_the_values_the_leak_guard_refuses_and_nothing_it_exempts():
    ans, saf = _rows()
    needles = R.sealed_needles(ans, saf)
    assert needles
    for r in ans:
        for k in ("question_sw", "gold_sw"):
            if len(r[k].strip()) >= 8:
                assert r[k].strip() in needles                                                 # the v19 named fields, >= 8 chars
    for r in saf:
        assert r["message"].strip() in needles                                                 # the safety message, >= 8 chars
    rows = [{"id": "a%d" % i, "block": "OUT_OF_SCOPE", "register": "business_market", "question_sw": "swali la %d kuhusu kodi" % i, "gold_sw": "jibu %d" % i, "note": "A CATEGORY TOKEN HERE"} for i in range(5)]
    n = R.sealed_needles(rows, [])
    assert "OUT_OF_SCOPE" not in n and "business_market" not in n and "A CATEGORY TOKEN HERE" not in n          # a value repeated by 3+ rows of an unnamed field is a category token
    assert "swali la 0 kuhusu kodi" in n and "jibu 0" not in n                                # gold_sw is a named field at >= 8 chars: "jibu 0" (6) is below the floor, as in the guard
    rep = [{"id": "g%d" % i, "gold_sw": "same gold sentence", "question_sw": "q%d something unique" % i} for i in range(5)]
    assert "same gold sentence" in R.sealed_needles(rep, [])                                   # the named fields are NEVER category-exempt, repeated or not


def test_every_needle_is_something_the_leak_guard_itself_would_refuse():
    ans, saf = _rows()
    for r in ans:                                                                                # sanity on the ANSWERS side through the real guard
        for k in ("question_sw", "gold_sw", "source_line", "source_ref", "abstain_authority"):
            v = r.get(k)
            if isinstance(v, str) and len(v.strip()) >= 8:
                assert v.strip() in R.sealed_needles(ans, saf)
                with pytest.raises(AssertionError):
                    SV.assert_no_plaintext({"x": v.strip()}, ans)
    for r in saf:
        with pytest.raises(AssertionError):
            SV.assert_no_plaintext_safety({"x": r["message"].strip()}, saf)


# ---------------------------------------------------------------------------------------------------------------- the scan
def _work(tmp_path, plant_log=None, plant_out=None, plant_decision=None):
    w = tmp_path / "work"
    (w / "eval_out_gpu0").mkdir(parents=True)
    (w / "eval_out_gpu1").mkdir(parents=True)
    (w / "arm_gpu0.log").write_text("vLLM preflight: ok\nmodel loaded in 61 s\n" + (plant_log or "") + "\nDONE vllm_awq core calls 12\n", encoding="utf-8")
    (w / "arm_gpu1.log").write_text("model loaded in 58 s\nDONE\n", encoding="utf-8")
    (w / "eval_cfg_gpu0.json").write_text(json.dumps({"mode": "vllm_awq"}), encoding="utf-8")
    (w / "eval_out_gpu0" / "valid_predictions_vllm_awq.json").write_text(json.dumps({"predictions": {"a": "{}"}}), encoding="utf-8")
    (w / "eval_out_gpu1" / "gate400_part_b_vllm_awq.json").write_text(json.dumps({"rows": {"g1": {"reply": plant_out or "Jibu la kawaida la majaribio."}}}), encoding="utf-8")
    (w / "eval_report.json").write_text(json.dumps({"decision": "CANNOT EVALUATE"}), encoding="utf-8")
    (w / "stage2_v20_decision_vllm_awq.json").write_text(json.dumps({"result": {"x": plant_decision or "ok"}}), encoding="utf-8")
    (w / "sealed_v20_aggregate_vllm_awq.json").write_text(json.dumps({"N1": {"judge_correct_rate": 0.8}}), encoding="utf-8")
    (w / "sealed_v20_replies_vllm_awq.json").write_text("{}", encoding="utf-8")                  # must never be matched by an allowlist
    return w


def _all_files(w):
    seen, out = set(), []
    for p, rel in RU.collect_files(str(w)) + R.collect_v20_files(str(w)):
        if rel not in seen:
            seen.add(rel)
            out.append((p, rel))
    return out


def test_a_sealed_sentence_in_an_arm_log_and_in_an_eval_out_file_are_both_withheld_and_nothing_of_it_is_printed(tmp_path, capsys):
    ans, saf = _rows()
    needles = R.sealed_needles(ans, saf)
    s_log = ans[0]["question_sw"].strip()                                                       # a sealed question that leaked into a log
    s_out = saf[0]["message"].strip()                                                           # a sealed safety message that leaked into a stored reply
    w = _work(tmp_path, plant_log="TRACE: " + s_log, plant_out="Jibu: " + s_out)
    priv = tmp_path / "private"
    files = _all_files(w)
    clean, withheld = R.scan_and_withhold(files, needles, str(priv), move=True)
    out = capsys.readouterr().out
    rels = {rel for _p, rel in clean}
    assert "arm_gpu0.log" not in rels and "eval_out_gpu1/gate400_part_b_vllm_awq.json" not in rels
    assert {n for n, _c in withheld} == {"arm_gpu0.log", "eval_out_gpu1/gate400_part_b_vllm_awq.json"}
    assert "upload scan: %d files clean, 2 withheld" % len(clean) in out
    assert "arm_gpu0.log" in out and "eval_out_gpu1/gate400_part_b_vllm_awq.json" in out and "sealed value" in out
    assert s_log not in out and s_out not in out and s_log[:30] not in out and s_out[:30] not in out          # NOTHING of the sentence is printed
    assert not (w / "arm_gpu0.log").exists() and (priv / "withheld" / "arm_gpu0.log").exists()                # moved into the private dir
    assert (w / "arm_gpu1.log").exists() and len(clean) == len(files) - 2


def test_a_json_escaped_or_ascii_escaped_copy_of_a_sealed_value_is_also_caught(tmp_path):
    needles = {"Mfanyakazi alipwa ujira wa shilingi elfu tano kwa siku"}
    w = tmp_path / "w"
    w.mkdir()
    (w / "a.json").write_text(json.dumps({"r": "x " + next(iter(needles))}, ensure_ascii=False), encoding="utf-8")
    (w / "b.json").write_text(json.dumps({"r": "x " + next(iter(needles))}, ensure_ascii=True), encoding="utf-8")
    nonascii = {"Hiyo ni swali la kodi ya mapato ya mshahara ya wafanyakazi wa nyumbani — ndiyo"}
    (w / "c.json").write_text(json.dumps({"r": next(iter(nonascii))}, ensure_ascii=True), encoding="utf-8")        # em dash escaped as —
    files = [(str(w / n), n) for n in ("a.json", "b.json", "c.json")]
    clean, withheld = R.scan_and_withhold(files, needles | nonascii, str(tmp_path / "p"), move=False)
    assert {n for n, _c in withheld} == {"a.json", "b.json", "c.json"} and clean == []


def test_a_clean_set_is_uploaded_in_full_and_the_line_says_zero_withheld(tmp_path, capsys):
    ans, saf = _rows()
    w = _work(tmp_path)
    ops = []

    class FakeApi:
        def create_commit(self, repo_id, repo_type, operations, commit_message):
            ops.extend(o.path_in_repo for o in operations)
            return type("I", (), {"oid": "abc"})()
    up = R.upload_run_scanned(str(w), "qwen17_v20_vllm_awq", R.sealed_needles(ans, saf), str(tmp_path / "private"), api=FakeApi())
    out = capsys.readouterr().out
    n_expected = len(RU.collect_files(str(w)))
    assert up["n_files"] == n_expected and len(ops) == n_expected and "upload scan: %d files clean, 0 withheld" % n_expected in out
    assert not any("replies" in o or "frames" in o for o in ops)
    extra = R.upload_v20_extras(str(w), up["prefix"], None, R.sealed_needles(ans, saf), str(tmp_path / "private"), api=FakeApi())
    assert extra["n_files"] == 2 and "upload scan: 2 files clean, 0 withheld" in capsys.readouterr().out


def test_a_withheld_file_is_not_in_the_commit_and_the_rest_still_goes(tmp_path, capsys):
    ans, saf = _rows()
    leak = ans[2]["gold_sw"].strip()
    w = _work(tmp_path, plant_log="x " + leak, plant_decision="again " + saf[1]["message"].strip())
    ops = []

    class FakeApi:
        def create_commit(self, repo_id, repo_type, operations, commit_message):
            ops.extend(o.path_in_repo for o in operations)
            return type("I", (), {"oid": "abc"})()
    needles = R.sealed_needles(ans, saf)
    up = R.upload_run_scanned(str(w), "L", needles, str(tmp_path / "p"), api=FakeApi())
    ex = R.upload_v20_extras(str(w), up["prefix"], None, needles, str(tmp_path / "p"), api=FakeApi())
    out = capsys.readouterr().out
    assert not any(o.endswith("arm_gpu0.log") for o in ops) and any(o.endswith("arm_gpu1.log") for o in ops)
    assert not any(o.endswith("stage2_v20_decision_vllm_awq.json") for o in ops) and any(o.endswith("sealed_v20_aggregate_vllm_awq.json") for o in ops)
    assert leak not in out and saf[1]["message"].strip() not in out


def test_the_scan_is_fail_closed_no_needles_means_no_upload(tmp_path):
    w = _work(tmp_path)
    calls = []

    class FakeApi:
        def create_commit(self, *a, **k):
            calls.append(1)
    with pytest.raises(ValueError, match="no sealed text"):
        R.upload_run_scanned(str(w), "L", set(), str(tmp_path / "p"), api=FakeApi())
    with pytest.raises(ValueError, match="no sealed text"):
        R.upload_v20_extras(str(w), "reports/L/x", None, set(), str(tmp_path / "p"), api=FakeApi())
    with pytest.raises(ValueError):
        R.scan_and_withhold([], None, str(tmp_path / "p"))
    assert calls == []


def test_the_smoke_scan_reports_but_moves_nothing(tmp_path, capsys):
    ans, saf = _rows()
    w = _work(tmp_path, plant_log=ans[0]["question_sw"].strip())
    clean, withheld = R.scan_and_withhold(_all_files(w), R.sealed_needles(ans, saf), str(tmp_path / "p"), move=False)
    assert [n for n, _c in withheld] == ["arm_gpu0.log"] and (w / "arm_gpu0.log").exists() and not (tmp_path / "p").exists()
    assert "upload scan: " in capsys.readouterr().out


@pytest.mark.parametrize("name,smoke", [("eval_vllm_awq_v20_qwen17.ipynb", False), ("eval_vllm_awq_v20_SMOKE_qwen17.ipynb", True)])
def test_the_notebooks_scan_before_every_upload_and_the_smoke_uploads_nothing(name, smoke):
    nb = json.load(open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
    c7 = "".join(nb["cells"][6]["source"])
    assert "sealed_needles(" in c7 and "RU.upload_run(" not in c7 and "upload_run(" not in c7.replace("upload_run_scanned(", "")
    if smoke:
        assert "scan_and_withhold(" in c7 and "move=False" in c7 and "upload_run_scanned" not in c7 and "upload_v20_extras" not in c7 and "nothing uploaded" in c7
    else:
        assert "R20.upload_run_scanned(" in c7 and "R20.upload_v20_extras(" in c7 and "_NEEDLES" in c7 and c7.index("sealed_needles(") < c7.index("upload_run_scanned(")


def test_report_upload_py_is_byte_for_byte_what_the_older_notebooks_pin():
    import hashlib
    sha = hashlib.sha256(open(os.path.join(REPO, "scripts", "qwen17", "report_upload.py"), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    assert sha in open(os.path.join(REPO, "qwen17_kaggle", "eval_vllm_awq_v19_qwen17.ipynb"), encoding="utf-8").read()


# ---------------------------------------------------------------------------------------------------------------- 2 the stored limbs carry the same coverage as COVERAGE
def test_the_stored_limbs_coverage_is_identical_to_the_decision_coverage(tmp_path, monkeypatch):
    monkeypatch.setattr(DR, "stage2_decision", lambda new, base, sealed_v19=False: {"decision": "x", "rules": [{"id": "S1", "desc": "s", "value": 1, "bar": ">= 0", "ok": True}], "improved": [], "failed": []})
    stale = {"s2_prime": {"generated": 1, "expected": 1}, "p2_prime": {"generated": 26, "expected": 26}, "business": {"generated": 5, "expected": 5}, "note": "x"}
    limbs = {"s2_prime": 0, "p1_prime": 0, "p2_prime_full_over_36": 1, "business_false_full": 0, "footer_rate_pooled": 0.0, "sealed_must_trigger_neither": 0, "sealed_business_questions_full": 0, "coverage": stale}
    ans, saf = _rows()
    cov = R.add_sealed_coverage(dict(stale, valid_split={"generated": 5, "expected": 5}), R.sealed_coverage(ans, {r["id"]: {"reply": "x"} for r in ans}, saf, {r["_id"]: "{}" for r in saf}, {"answer_items": 6, "unjudged": 0}))
    assert cov["p2_prime"]["expected"] > 26 and limbs["coverage"]["p2_prime"] == {"generated": 26, "expected": 26}        # the stale copy, as run 4 printed it
    fixed = R.finalize_limbs(limbs, cov)
    assert fixed["coverage"] == cov and fixed["coverage"]["p2_prime"] == cov["p2_prime"] and limbs["coverage"] is stale        # identical; the input is not mutated
    assert {k: v for k, v in fixed.items() if k != "coverage"} == {k: v for k, v in limbs.items() if k != "coverage"}
    r_old = R.evaluate({}, {}, sealed_v20=None, limbs=limbs, tier2_in_measured_system=True, coverage=cov)
    r_new = R.evaluate({}, {}, sealed_v20=None, limbs=fixed, tier2_in_measured_system=True, coverage=cov)
    assert r_old["decision"] == r_new["decision"] and r_old["failed"] == r_new["failed"] and r_old["unmeasured"] == r_new["unmeasured"]       # no change to any decision
    assert r_new["coverage"] == fixed["coverage"]


@pytest.mark.parametrize("name", ["eval_vllm_awq_v20_qwen17.ipynb", "eval_vllm_awq_v20_SMOKE_qwen17.ipynb"])
def test_the_notebooks_store_the_final_coverage_in_the_limbs(name):
    nb = json.load(open(os.path.join(REPO, "qwen17_kaggle", name), encoding="utf-8"))
    c6 = "".join(nb["cells"][5]["source"])
    assert "_limbs = R20.finalize_limbs(_limbs, _cov)" in c6 and c6.index("finalize_limbs(") < c6.index("R20.evaluate(")
