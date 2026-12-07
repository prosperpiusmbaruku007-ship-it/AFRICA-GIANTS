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
