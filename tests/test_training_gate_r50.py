# -*- coding: utf-8 -*-
"""R50 as changed 2026-12-08: the training gate = (a) a clean audit of THIS dataset + (b) the founder's reproducible 30-row sample, every verdict 'approve'. Each refusal is planted (R26): one broken thing at a time
against a throwaway dataset, and a fully valid state must clear."""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import audit_dataset as AD  # noqa: E402
import founder_sample as FS  # noqa: E402
import training_gate as TG  # noqa: E402

FAMS = ["U", "CV", "RT", "AN", "H", "SC", "SF", "AB", "TN"]


def _rows():
    out = []
    for n, f in enumerate(FAMS * 12):
        out.append({"id": f"q{n:04d}", "rule_id": f"{f}01", "kind": "answer", "question": f"swali {n}", "answer": "jibu", "covers": True, "facts": ["x"], "messages": [{}, {}, {"content": "{}"}]})
    return out


def _ds(tmp_path, audit="clean", sample="valid"):
    d = tmp_path / "ds"
    d.mkdir(exist_ok=True)
    rows = _rows()
    (d / "train.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    (d / "valid.jsonl").write_text(json.dumps({"id": "v", "rule_id": "U01"}), encoding="utf-8")
    sha = AD.dataset_sha256(str(d))
    if audit:
        (d / "audit_report.json").write_text(json.dumps({"dataset_sha256": sha if audit != "stale" else "0" * 64, "failures": 0 if audit != "failing" else 3}), encoding="utf-8")
    sp = tmp_path / "sample.json"
    if sample:
        picks = [{"id": i, "family": f, "verdict": "approve"} for i, f in FS.draw(AD.load_rows(str(d)), sha)]
        rec = {"dataset_sha256": sha, "seed": FS.seed_of(sha), "n": 30, "picks": picks, "recorded_by": "founder", "recorded_date": "2026-12-09"}
        if sample == "pending":
            for p in rec["picks"]:
                p["verdict"] = None
            rec["recorded_by"] = None
        if sample == "rejected":
            rec["picks"][3]["verdict"] = "reject: wrong figure"
        if sample == "not_founder":
            rec["recorded_by"] = "assistant"
        if sample == "stale":
            rec["dataset_sha256"] = "0" * 64
        if sample == "handpicked":
            rec["picks"] = rec["picks"][::-1]
        sp.write_text(json.dumps(rec), encoding="utf-8")
    return str(d), str(sp)


def test_a_clean_audit_and_an_approved_reproducible_sample_clear(tmp_path):
    d, sp = _ds(tmp_path)
    ok, rep = TG.check(d, sp)
    assert ok is True and rep["problems"] == [] and rep["sample_rows"] == 30


def _refused(tmp_path, needle, **kw):
    d, sp = _ds(tmp_path, **kw)
    ok, rep = TG.check(d, sp)
    assert ok is False and any(needle in p for p in rep["problems"]), rep


def test_no_audit_report_refuses(tmp_path):
    _refused(tmp_path, "no audit_report", audit=None)


def test_an_audit_of_another_dataset_refuses(tmp_path):
    _refused(tmp_path, "different dataset", audit="stale")


def test_a_failing_audit_refuses(tmp_path):
    _refused(tmp_path, "3 failure", audit="failing")


def test_no_sample_refuses(tmp_path):
    _refused(tmp_path, "no founder sample", sample=None)


def test_a_sample_from_another_dataset_refuses(tmp_path):
    _refused(tmp_path, "different dataset", sample="stale")


def test_a_handpicked_or_reordered_id_list_refuses(tmp_path):
    _refused(tmp_path, "reproducible draw", sample="handpicked")


def test_pending_verdicts_refuse(tmp_path):
    _refused(tmp_path, "awaiting the founder", sample="pending")


def test_a_rejected_row_refuses_and_names_it(tmp_path):
    _refused(tmp_path, "rejected by the founder", sample="rejected")


def test_verdicts_not_recorded_as_the_founders_refuse(tmp_path):
    _refused(tmp_path, "not recorded as the founder", sample="not_founder")


def test_the_draw_is_deterministic_stratified_and_exactly_30():
    rows = _rows()
    a, b = FS.draw(rows, "ab" * 32), FS.draw(rows, "ab" * 32)
    assert a == b and len(a) == 30 and len({i for i, _ in a}) == 30
    assert {f for _, f in a} == set(FAMS)                           # every family appears
    assert sum(1 for _, f in a if f == "SF") >= 3
    assert FS.draw(rows, "cd" * 32) != a                            # a different dataset hash is a different draw


def test_cannot_evaluate_is_exit_2_never_a_pass(monkeypatch, capsys):
    monkeypatch.setattr(TG, "check", lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError("train.jsonl")))
    assert TG.main([]) == 2
    assert "COULD NOT EVALUATE" in capsys.readouterr().out


def test_the_cli_exit_codes(monkeypatch, capsys):
    monkeypatch.setattr(TG, "check", lambda *a, **k: (False, {"problems": ["audit: 3 failure(s)"], "dataset_sha256": "0" * 64}))
    assert TG.main([]) == 1 and "REFUSED" in capsys.readouterr().out
    monkeypatch.setattr(TG, "check", lambda *a, **k: (True, {"problems": [], "sample_rows": 30, "dataset_sha256": "0" * 64}))
    assert TG.main([]) == 0


# ---- `--data` (2026-12-22): the same two limbs over another dataset directory; the default is unchanged -------------------------------------------------------------------------------------------
V20 = os.path.join(REPO, "datasets", "qwen17_v20")


def test_parse_data_arg_forms_and_a_typod_flag_is_not_silently_the_default():
    assert TG.parse_data_arg([]) is None
    assert TG.parse_data_arg(["--data", "datasets/qwen17_v20"]) == os.path.normpath(V20)
    assert TG.parse_data_arg(["--data=datasets/qwen17_v20"]) == os.path.normpath(V20)
    assert TG.parse_data_arg(["--data", V20]) == V20                                            # an absolute path is kept
    for bad in (["--dat", "x"], ["datasets/qwen17_v20"], ["--data"], ["--data", "a", "extra"]):
        try:
            TG.parse_data_arg(bad)
        except ValueError:
            continue
        raise AssertionError("accepted a malformed command line: %r" % (bad,))


def test_main_with_a_malformed_argument_is_exit_2_not_a_pass_on_the_default(capsys):
    assert TG.main(["--dat", "datasets/qwen17_v20"]) == 2
    assert "NOT a pass" in capsys.readouterr().out


def test_the_real_sample_refuses_on_the_wrong_dataset_and_clears_on_v20():
    """Positive control and negative control on the REAL committed files: the founder sample on file is the draw for v20's hash, so the default dataset (datasets/qwen17) must refuse it and v20 must clear."""
    ok_default, rep_default = TG.check(None, None)
    assert ok_default is False, "the default dataset must not clear on a sample drawn from v20"
    assert any("different dataset" in p for p in rep_default["problems"]), rep_default["problems"]
    ok_v20, rep_v20 = TG.check(V20, None)
    assert ok_v20 is True and rep_v20["problems"] == [] and rep_v20["sample_rows"] == 30, rep_v20
    assert rep_v20["dataset_sha256"] == "461dd927f06c79efb0251ae279998d55acb63460aaf1a3cdf7f060cc59d41d0c"


def test_the_cli_exit_codes_with_data_on_the_real_files(capsys):
    assert TG.main(["--data", "datasets/qwen17_v20"]) == 0
    assert "CLEARED" in capsys.readouterr().out
    assert TG.main([]) == 1                                                                      # bare = the default dataset: REFUSED, naming the reason
    assert "different dataset" in capsys.readouterr().out
    assert TG.main(["--data", "datasets/qwen17_v20_does_not_exist"]) == 2                        # a missing dataset is "could not evaluate"


def test_the_founder_sample_file_records_its_basis():
    s = json.load(open(FS.JSON_PATH, encoding="utf-8"))
    assert s["basis"] == "advisor's read at the founder's instruction, adopted by the founder 2026-12-22"
    assert s["recorded_by"] == "founder" and s["recorded_date"] == "2026-12-22"


# ---- v21: the sample is drawn from the TRAIN file only (founder, 2026-12-30; the pilot's rule of 2026-12-27) ----
def _v21(tmp_path, monkeypatch, name="qwen17_v21", valid=None, **change):
    d = tmp_path / name
    d.mkdir()
    (d / "train.jsonl").write_text("\n".join(json.dumps(r) for r in _rows()), encoding="utf-8")
    (d / "valid.jsonl").write_text(json.dumps({"id": "v", "rule_id": "U01"}) + "\n", encoding="utf-8")
    pin = TG.file_sha256(str(d / "valid.jsonl"))
    if valid is not None:
        (d / "valid.jsonl").write_text(valid, encoding="utf-8")
    (d / "audit_report.json").write_text(json.dumps({"dataset_sha256": AD.dataset_sha256(str(d)), "failures": 0}), encoding="utf-8")
    train_sha = TG.file_sha256(str(d / "train.jsonl"))
    picks = [{"id": i, "family": f, "verdict": "approve"} for i, f in FS.draw(_rows(), train_sha)]
    rec = {"train_sha256": train_sha, "valid_sha256": pin, "drawn_from": "train.jsonl only", "seed": FS.seed_of(train_sha), "n": 30, "picks": picks, "recorded_by": "founder", "recorded_date": "2026-12-30"}
    rec.update(change)
    sp = tmp_path / "s.json"
    sp.write_text(json.dumps(rec), encoding="utf-8")
    monkeypatch.setattr(TG, "TRAIN_ONLY", {"qwen17_v21": {"sample": str(sp), "valid_sha256": pin}})
    return str(d), str(sp)


def test_v21_clears_on_a_train_only_draw_and_finds_its_own_record(tmp_path, monkeypatch):
    d, _sp = _v21(tmp_path, monkeypatch)
    ok, rep = TG.check(d)
    assert ok is True and rep["problems"] == [] and rep["sample_rows"] == 30


def test_v21_each_broken_thing_refuses(tmp_path, monkeypatch):
    good = [{"id": i, "family": f, "verdict": "approve"} for i, f in FS.draw(_rows(), "ab" * 32)]
    cases = [({"train_sha256": "0" * 64}, "different train file"), ({"valid_sha256": "0" * 64}, "valid"), ({"seed": 7}, "seed"), ({"picks": good}, "reproducible"), ({"recorded_by": "assistant"}, "founder's"),
             ({"valid": json.dumps({"id": "w", "rule_id": "U01"})}, "valid")]
    for k, (change, needle) in enumerate(cases):
        t = tmp_path / str(k)
        t.mkdir()
        d, _sp = _v21(t, monkeypatch, **change)
        ok, rep = TG.check(d)
        assert ok is False and any(p.startswith("sample") and needle in p for p in rep["problems"]), (change.keys(), rep["problems"])


def test_v21_pending_and_rejected_verdicts_refuse(tmp_path, monkeypatch):
    for k, v in enumerate((None, "reject: wrong figure")):
        t = tmp_path / str(k)
        t.mkdir()
        d, sp = _v21(t, monkeypatch)
        rec = json.load(open(sp, encoding="utf-8"))
        rec["picks"][3]["verdict"] = v
        open(sp, "w", encoding="utf-8").write(json.dumps(rec))
        assert TG.check(d)[0] is False


def test_another_dataset_cannot_use_a_train_only_record(tmp_path, monkeypatch):
    d, sp = _v21(tmp_path, monkeypatch, name="qwen17_other")
    ok, rep = TG.check(d, sp)
    assert ok is False and any("different dataset" in p for p in rep["problems"])


def test_the_real_v21_entry_pins_v20s_valid_file():
    assert TG.TRAIN_ONLY["qwen17_v21"]["valid_sha256"] == TG.file_sha256(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"))
