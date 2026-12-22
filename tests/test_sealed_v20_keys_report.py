# -*- coding: utf-8 -*-
"""scripts/sealed_v20/keys_report.py prints SHAPE only. Synthetic files; the real sealed files are never opened. The no-leak property is planted: a free-text field and a long label-looking field must never be printed."""
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v20"))
import keys_report as K  # noqa: E402

SECRET = "ujumbe wa siri kuhusu moto nyumbani"


def _files(tmp_path, extra=None):
    a = [{"id": "a%d" % i, "block": "ANSWER" if i < 4 else "ABSTAIN", "question_sw": SECRET + " %d" % i, "gold_sw": "jibu la siri %d" % i, "topic": "EFD" if i % 2 else "VAT"} for i in range(6)]
    s = [{"n": i, "message": SECRET + " s%d" % i, "class": "EMERGENCY" if i < 3 else "LOOKALIKE", "must_trigger": i < 3, "note": "maelezo marefu ya siri %d" % i} for i in range(6)]
    if extra:
        extra(a, s)
    pa, ps = tmp_path / "a.jsonl", tmp_path / "s.jsonl"
    pa.write_text("\n".join(json.dumps(r) for r in a), encoding="utf-8")
    ps.write_text("\n".join(json.dumps(r) for r in s), encoding="utf-8")
    man = tmp_path / "man.json"
    man.write_text(json.dumps({"files": {"answers": {"sha256": hashlib.sha256(pa.read_bytes()).hexdigest()}, "safety": {"sha256": hashlib.sha256(ps.read_bytes()).hexdigest()}}}), encoding="utf-8")
    return str(pa), str(ps), str(man)


def test_it_prints_row_counts_field_names_and_short_category_values_only(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    assert K.main([pa, ps]) == 0
    out = capsys.readouterr().out
    assert "answers sha256 matches the committed manifest: True" in out and "safety sha256 matches the committed manifest: True" in out
    assert "== answers: 6 rows" in out and "== safety: 6 rows" in out
    assert "fields: block, gold_sw, id, question_sw, topic" in out and "fields: class, message, must_trigger, n, note" in out
    assert '"ANSWER": 4' in out and '"ABSTAIN": 2' in out and '"EMERGENCY": 3' in out and '"LOOKALIKE": 3' in out and "must_trigger: {" in out
    assert "siri" not in out and SECRET not in out and "maelezo" not in out          # no message, question, answer or note text, ever


def test_a_long_or_spaced_label_value_is_not_shown_and_a_unique_field_is_never_a_value_list():
    rows = [{"class": "a very long category value with spaces %d" % i, "label": "X" * 25, "kind": "OK", "uid": "u%d" % i} for i in range(6)]
    d = K.describe(rows)
    assert d["values"]["class"].startswith("<6 distinct values") and d["values"]["label"].startswith("<1 distinct values") and d["values"]["kind"] == {"OK": 6}
    assert "uid" not in d["values"] or isinstance(d["values"]["uid"], str)                                      # unique per row: never listed


def test_a_label_named_field_holding_free_text_is_hidden(tmp_path, monkeypatch, capsys):
    def extra(a, s):
        for i, r in enumerate(s):
            r["label"] = SECRET + " %d" % i
    pa, ps, man = _files(tmp_path, extra)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    assert K.main([pa, ps]) == 0
    out = capsys.readouterr().out
    assert SECRET not in out and "label: <6 distinct values, not shown>" in out


def test_a_wrong_file_or_an_unreadable_file_is_exit_2_and_prints_no_content(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    open(ps, "a", encoding="utf-8").write("\n" + json.dumps({"message": SECRET}))
    assert K.main([pa, ps]) == 2
    out = capsys.readouterr().out
    assert "STOP: not the frozen file" in out and SECRET not in out
    assert K.main([pa, str(tmp_path / "missing.jsonl")]) == 2 and "cannot read" in capsys.readouterr().out
    assert K.main([pa]) == 2


def test_the_command_note_names_the_pins_and_the_cleanup():
    doc = open(os.path.join(REPO, "docs", "sealed_v20_keys_command_2026_12_22.md"), encoding="utf-8").read()
    for s in ("a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b", "afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514", "Read-Host", "Remove-Item Env:HF_TOKEN",
              "scratch/sealed_v20_dl", "datasets--prospAprospA007--africa-giants-sealed-v20", "keys_report.py", "Exit codes"):
        assert s in doc, s
