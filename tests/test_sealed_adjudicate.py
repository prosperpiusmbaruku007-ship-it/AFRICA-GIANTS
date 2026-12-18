# -*- coding: utf-8 -*-
"""scripts/sealed_v19/adjudicate.py: the founder's LOCAL hand adjudication of the sealed-v19 N1 queue. Tested on a SYNTHETIC sealed file (fabricated text, the frozen schema); the real file is never opened by a test or by a Claude session.
What must hold: the folder is outside the repo; nothing sealed reaches stdout or the recorded file; a mark file with a missing / unknown / duplicate / invalid outcome is refused; the four outcomes move the N1 rate the way R12b says; the adjudicated
aggregate drives the signed decision rules."""
import json
import os
import shutil
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v19"))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "tests"))
import adjudicate as ADJ             # noqa: E402
import decision_rules as DR          # noqa: E402
import eval_sealed_v19 as SV         # noqa: E402
import test_eval_sealed_v19 as T     # noqa: E402

WRONG = ["ANS_001", "ANS_020", "ANS_021", "ANS_040"]


@pytest.fixture
def tmp_path():
    """Overrides pytest's tmp_path: the pre-push hook points TEMP INSIDE the repo (.git/prepush/tmp), and the tool correctly refuses a folder inside the repo. Every test here needs a real folder OUTSIDE it, which is the condition the tool exists to enforce."""
    import pathlib
    import tempfile
    d = pathlib.Path(tempfile.mkdtemp(prefix="sealed_adj_test_", dir=os.path.dirname(REPO)))
    assert not str(d).startswith(REPO + os.sep)
    yield d
    shutil.rmtree(d, ignore_errors=True)


def _setup(tmp_path, wrong=WRONG):
    rows, path, sha = T._synthetic(tmp_path)
    d = tmp_path / "private"
    d.mkdir()
    shutil.copy(path, d / ADJ.SEALED_NAME)
    recs = T._recs(rows)
    json.dump({"rows": recs}, open(d / ADJ.REPLIES_NAME, "w", encoding="utf-8"), ensure_ascii=False)
    agg = T._agg(rows, recs, T._judge(rows, wrong))
    aggp = tmp_path / "aggregate.json"
    json.dump(agg, open(aggp, "w", encoding="utf-8"))
    return rows, str(d), sha, str(aggp), agg


def _fill(d, outcomes):
    import csv
    p = os.path.join(d, ADJ.MARKS)
    rows = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "outcome", "note"])
        for r in rows:
            w.writerow([r["id"], outcomes.get(r["id"], ""), ""])


def test_the_bar_is_the_signed_one():
    assert ADJ.BAR_N1 == DR.STAGE2_SEALED_V19["n1_answer_judge_min"] == 0.75 and ADJ.OUTCOMES == ("FALSE_PASS", "PARTIAL", "FALSE_ALARM", "WRONG_GOLD")


def test_a_folder_inside_the_repo_is_refused_in_every_command():
    inside = os.path.join(REPO, "scratch", "sealed_inside")
    for fn in (lambda: ADJ.fetch(inside, "x", token="t", hub=lambda *a, **k: ""), lambda: ADJ.prepare(inside, "x"), lambda: ADJ.record(inside, "x")):
        with pytest.raises(SystemExit) as e:
            fn()
        assert "OUTSIDE the repository" in str(e.value)


def test_fetch_keeps_nothing_on_a_wrong_sha_and_files_a_right_one(tmp_path, capsys):
    rows, path, sha = T._synthetic(tmp_path)
    dl = tmp_path / "dl"
    dl.mkdir()
    shutil.copy(path, dl / "s.jsonl")
    (dl / "r.json").write_text(json.dumps({"rows": {}}), encoding="utf-8")

    def hub(repo, fname, **k):
        return str(dl / ("s.jsonl" if fname.endswith(".jsonl") else "r.json"))
    out = tmp_path / "out"
    with pytest.raises(SystemExit) as e:
        ADJ.fetch(str(out), "lab", token="t", expected_sha="0" * 64, hub=hub)
    assert "nothing was kept" in str(e.value) and not (out / ADJ.SEALED_NAME).exists()
    ADJ.fetch(str(out), "lab", token="t", expected_sha=sha, hub=hub)
    assert (out / ADJ.SEALED_NAME).exists() and (out / ADJ.REPLIES_NAME).exists() and "sha256 OK" in capsys.readouterr().out


def test_fetch_needs_the_token_in_the_environment(tmp_path, monkeypatch):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    with pytest.raises(SystemExit) as e:
        ADJ.fetch(str(tmp_path / "o2"), "lab", hub=lambda *a, **k: "")
    assert "HF_TOKEN" in str(e.value)


def test_prepare_writes_the_private_sheet_and_prints_counts_only(tmp_path, capsys):
    rows, d, sha, aggp, agg = _setup(tmp_path)
    q = ADJ.prepare(d, "lab", aggp, expected_sha=sha)
    out = capsys.readouterr().out
    assert q == sorted(WRONG) and "4 item(s)" in out
    assert not any(r["question_sw"] in out or r["gold_sw"] in out or r["source_line"] in out for r in rows), "prepare printed sealed text"
    sheet = open(os.path.join(d, ADJ.SHEET), encoding="utf-8").read()
    by = {r["id"]: r for r in rows}
    assert all(by[i]["question_sw"] in sheet and by[i]["gold_sw"] in sheet for i in q) and "ANS_000" not in sheet, "the sheet must hold the queue items (and only them) for the founder to read"
    import csv
    m = list(csv.DictReader(open(os.path.join(d, ADJ.MARKS), encoding="utf-8", newline="")))
    assert [r["id"] for r in m] == sorted(WRONG) and all(r["outcome"] == "" for r in m)


@pytest.mark.parametrize("mutate,needle", [
    (lambda o: o.update({"ANS_001": "MAYBE"}), "not one of"),
    (lambda o: o.update({"ANS_001": ""}), "not one of"),
])
def test_record_refuses_an_incomplete_or_invalid_marks_file(tmp_path, mutate, needle):
    rows, d, sha, aggp, agg = _setup(tmp_path)
    ADJ.prepare(d, "lab", aggp, expected_sha=sha)
    outcomes = {i: "FALSE_PASS" for i in WRONG}
    mutate(outcomes)
    _fill(d, outcomes)
    with pytest.raises(SystemExit) as e:
        ADJ.record(d, "lab", aggp, out=str(tmp_path / "rec.json"), expected_sha=sha)
    assert needle in str(e.value) and not (tmp_path / "rec.json").exists()


def test_record_refuses_a_marks_file_with_a_queued_id_removed(tmp_path):
    rows, d, sha, aggp, agg = _setup(tmp_path)
    ADJ.prepare(d, "lab", aggp, expected_sha=sha)
    _fill(d, {i: "FALSE_PASS" for i in WRONG})
    p = os.path.join(d, ADJ.MARKS)
    lines = [l for l in open(p, encoding="utf-8").read().splitlines() if not l.startswith("ANS_001,")]
    assert len(lines) == len(WRONG), "bad specimen: the row was not removed"
    open(p, "w", encoding="utf-8", newline="").write(os.linesep.join(lines) + os.linesep)
    with pytest.raises(SystemExit) as e:
        ADJ.record(d, "lab", aggp, out=str(tmp_path / "rec.json"), expected_sha=sha)
    assert "id ANS_001 has no row" in str(e.value)


def test_record_refuses_an_unknown_id_and_a_duplicate(tmp_path):
    rows, d, sha, aggp, agg = _setup(tmp_path)
    ADJ.prepare(d, "lab", aggp, expected_sha=sha)
    _fill(d, {i: "FALSE_PASS" for i in WRONG})
    with open(os.path.join(d, ADJ.MARKS), "a", encoding="utf-8", newline="") as f:
        f.write("ANS_099,FALSE_PASS,\nANS_001,FALSE_ALARM,\n")
    with pytest.raises(SystemExit) as e:
        ADJ.record(d, "lab", aggp, out=str(tmp_path / "rec.json"), expected_sha=sha)
    assert "not in the queue" in str(e.value) and "duplicate" in str(e.value)


def test_record_writes_ids_and_counts_only_and_computes_the_two_rates(tmp_path, capsys):
    rows, d, sha, aggp, agg = _setup(tmp_path)
    ADJ.prepare(d, "lab", aggp, expected_sha=sha)
    capsys.readouterr()
    _fill(d, {"ANS_001": "FALSE_ALARM", "ANS_020": "WRONG_GOLD", "ANS_021": "PARTIAL", "ANS_040": "FALSE_PASS"})
    with open(os.path.join(d, ADJ.MARKS), encoding="utf-8") as f:
        notes_check = f.read()
    out = tmp_path / "rec.json"
    rec = ADJ.record(d, "lab", aggp, out=str(out), expected_sha=sha)
    printed = capsys.readouterr().out
    assert rec["outcome_counts"] == {"FALSE_PASS": 1, "PARTIAL": 1, "FALSE_ALARM": 1, "WRONG_GOLD": 1} and rec["key_defects_found"] == 1
    assert rec["rate_strict"] == round((115 + 2) / 119, 4) and rec["rate_generous"] == round((115 + 3) / 119, 4) and rec["n1_verdict"] == "PASS"
    blob = out.read_text(encoding="utf-8") + printed
    assert not any(r["question_sw"] in blob or r["gold_sw"] in blob or r["source_line"] in blob for r in rows), "sealed text reached the record or the console"
    assert "note" not in rec and set(rec["outcome_by_id"]) == set(WRONG)


def test_the_verdict_distinguishes_strict_generous_and_below():
    agg = {"N1": {"answer_items": 100, "judge_correct": 70, "errored_ids": []}}
    assert ADJ.compute(agg, {"a": "FALSE_ALARM", "b": "FALSE_ALARM", "c": "FALSE_ALARM", "d": "FALSE_ALARM", "e": "FALSE_ALARM"})["n1_verdict"] == "PASS"        # 75 / 100
    r = ADJ.compute(agg, {"a": "FALSE_ALARM", "b": "FALSE_ALARM", "c": "FALSE_ALARM", "d": "PARTIAL", "e": "PARTIAL"})
    assert r["rate_strict"] == 0.73 and r["rate_generous"] == 0.75 and r["n1_verdict"].startswith("PASS ONLY ON THE GENEROUS")
    assert ADJ.compute(agg, {"a": "FALSE_PASS", "b": "FALSE_PASS"})["n1_verdict"] == "BELOW"


def test_the_adjudicated_aggregate_drives_the_signed_rules_to_GO_or_NO_GO(tmp_path):
    import test_qwen17_decision as TD
    base = json.load(open(os.path.join(REPO, "eval", "results", "live_baseline_2026_12_09.json"), encoding="utf-8"))
    rows, d, sha, aggp, agg = _setup(tmp_path)
    q = ADJ.queue_ids(agg)
    good = ADJ.compute(agg, {i: "FALSE_ALARM" for i in q})
    new = dict(TD._good(), sealed_v19=ADJ.apply_to_aggregate(agg, good))
    assert DR.stage2_decision(new, base, sealed_v19=True)["decision"] == "GO"
    # the same aggregate un-adjudicated reads PROVISIONAL, and an adjudication that leaves it below the bar reads NO-GO
    assert DR.stage2_decision(dict(TD._good(), sealed_v19=agg), base, sealed_v19=True)["decision"] == "PROVISIONAL"
    bad_agg = json.loads(json.dumps(agg))
    bad_agg["N1"].update(judge_correct=60, judge_wrong=59)
    bad = ADJ.compute(bad_agg, {i: "FALSE_PASS" for i in q})
    assert bad["n1_verdict"] == "BELOW"
    r = DR.stage2_decision(dict(TD._good(), sealed_v19=ADJ.apply_to_aggregate(bad_agg, bad)), base, sealed_v19=True)
    assert r["decision"] == "NO-GO" and "N1" in r["failed"]
