# -*- coding: utf-8 -*-
"""scripts/sealed_v20/keys_report.py prints SHAPE only, by an ALLOW-LIST. Synthetic files; the real sealed files are never opened.
ANSWERS file: the row count and the sorted field NAMES, never a value of any kind. SAFETY file: the row count, the field NAMES, and values ONLY for the fields named exactly class, label, must_trigger, block or tier (an allow-list, not a name pattern), and only
if every value is a bool or a string of <= 20 characters with no space and there are <= 12 distinct; every other field is names only, with no count of distinct values either.
The no-leak property is planted in BOTH files with the shapes that a name pattern or a cardinality rule would have printed: an `expected_amount` int field, an `expected` short-token field, a low-cardinality unnamed int field and a free-text field."""
import hashlib
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "sealed_v20"))
import keys_report as K  # noqa: E402

SECRET = "ujumbe wa siri kuhusu moto nyumbani"
AMOUNT = 7311555                  # an int that must never be printed
RATE_TOKEN = "ASILIMIA_ZA_SIRI"   # a short no-space token in an `expected` field: the old rule printed it
LOWCARD = 424242                  # a low-cardinality unnamed int: the old rule printed it
SECRETS = (SECRET, str(AMOUNT), RATE_TOKEN, str(LOWCARD), "maelezo marefu")


def _plant(rows):
    for i, r in enumerate(rows):
        r["expected_amount"] = AMOUNT + (i % 2)
        r["expected"] = RATE_TOKEN if i % 2 else RATE_TOKEN + "2"
        r["lowcard"] = LOWCARD + (i % 3)
        r["note"] = "maelezo marefu ya siri %d" % i
        r["gold_bool"] = bool(i % 2)                                                     # an unnamed bool: no value, no count


def _files(tmp_path, plant=True):
    a = [{"id": "a%d" % i, "block": "ANSWER" if i < 4 else "ABSTAIN", "form": "plain" if i % 2 else "mixed", "type": "t%d" % (i % 2), "question_sw": SECRET + " %d" % i, "gold_sw": "jibu la siri %d" % i} for i in range(6)]
    s = [{"n": i, "message": SECRET + " s%d" % i, "class": "EMERGENCY" if i < 3 else "LOOKALIKE", "must_trigger": i < 3, "tier": "T%d" % (i % 2), "block": "B1"} for i in range(6)]
    if plant:
        _plant(a)
        _plant(s)
    pa, ps = tmp_path / "a.jsonl", tmp_path / "s.jsonl"
    pa.write_text("\n".join(json.dumps(r) for r in a), encoding="utf-8")
    ps.write_text("\n".join(json.dumps(r) for r in s), encoding="utf-8")
    man = tmp_path / "man.json"
    man.write_text(json.dumps({"files": {"answers": {"sha256": hashlib.sha256(pa.read_bytes()).hexdigest()}, "safety": {"sha256": hashlib.sha256(ps.read_bytes()).hexdigest()}}}), encoding="utf-8")
    return str(pa), str(ps), str(man)


def _run(tmp_path, monkeypatch, capsys, **kw):
    pa, ps, man = _files(tmp_path, **kw)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    rc = K.main([pa, ps])
    return rc, capsys.readouterr().out


def test_no_planted_value_appears_in_the_output_of_either_file(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    assert rc == 0
    for s in SECRETS:
        assert s not in out, s
    assert "answers sha256 matches the committed manifest: True" in out and "safety sha256 matches the committed manifest: True" in out


def test_the_answers_file_prints_only_the_row_count_and_the_sorted_field_names(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    block = out.split("== answers:")[1].split("== safety:")[0]
    assert block.startswith(" 6 rows") and "fields: block, expected, expected_amount, form, gold_bool, gold_sw, id, lowcard, note, question_sw, type" in block
    assert len([ln for ln in block.strip().splitlines()]) == 2                              # the header line and the field-names line: nothing else
    for value in ("ANSWER", "ABSTAIN", "plain", "mixed", "t0", "t1", "True", "False"):
        assert value not in block, value                                                      # not even the block / form / type values the old pattern printed


def test_the_safety_file_prints_values_only_for_the_allow_listed_fields(tmp_path, monkeypatch, capsys):
    rc, out = _run(tmp_path, monkeypatch, capsys)
    block = out.split("== safety:")[1]
    assert block.startswith(" 6 rows") and "fields: block, class, expected, expected_amount, gold_bool, lowcard, message, must_trigger, n, note, tier" in block
    assert '"EMERGENCY": 3' in block and '"LOOKALIKE": 3' in block and "class: " in block
    assert "must_trigger: " in block and "tier: " in block and "block: " in block
    printed = {ln.strip().split(":")[0] for ln in block.splitlines() if ":" in ln and not ln.strip().startswith(("fields", "=="))}
    assert printed == {"class", "must_trigger", "tier", "block"}, printed                    # exactly the allow-listed names carry values; every other field is names only
    assert "distinct" not in block                                                           # no count of distinct values for any other field


def test_an_allow_listed_field_that_fails_the_value_rule_prints_no_values_and_no_counts(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    rows = [json.loads(ln) for ln in open(ps, encoding="utf-8")]
    for i, r in enumerate(rows):
        r["label"] = SECRET + " %d" % i                                                     # an allow-listed NAME holding free text
        r["tier"] = "x" * 25                                                                 # too long
    open(ps, "w", encoding="utf-8").write("\n".join(json.dumps(r) for r in rows))
    import hashlib as h
    mp = json.loads(open(man, encoding="utf-8").read())
    mp["files"]["safety"]["sha256"] = h.sha256(open(ps, "rb").read()).hexdigest()
    open(man, "w", encoding="utf-8").write(json.dumps(mp))
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    assert K.main([pa, ps]) == 0
    out = capsys.readouterr().out
    assert SECRET not in out and "x" * 25 not in out
    assert "label: <values not shown>" in out and "tier: <values not shown>" in out and "distinct" not in out


def test_more_than_twelve_distinct_values_in_an_allow_listed_field_are_not_shown():
    rows = [{"class": "C%d" % i, "must_trigger": bool(i % 2)} for i in range(13)]
    d = K.describe_safety(rows)
    assert d["values"]["class"] == "<values not shown>" and d["values"]["must_trigger"] == {"False": 7, "True": 6}
    rows = [{"class": "A B"} for _ in range(3)]
    assert K.describe_safety(rows)["values"]["class"] == "<values not shown>"               # a space: not a category token
    rows = [{"class": 7} for _ in range(3)]
    assert K.describe_safety(rows)["values"]["class"] == "<values not shown>"               # an int is neither a bool nor a string


def test_describe_answers_has_no_values_key_at_all():
    d = K.describe_answers([{"block": "ANSWER", "expected": "X"} for _ in range(3)])
    assert d == {"rows": 3, "fields": ["block", "expected"]}


def test_a_wrong_file_or_an_unreadable_file_is_exit_2_and_prints_no_content(tmp_path, monkeypatch, capsys):
    pa, ps, man = _files(tmp_path)
    monkeypatch.setenv("OVERLAP_MANIFEST", man)
    open(ps, "a", encoding="utf-8").write("\n" + json.dumps({"message": SECRET}))
    assert K.main([pa, ps]) == 2
    out = capsys.readouterr().out
    assert "STOP: not the frozen file" in out and SECRET not in out
    assert K.main([pa, str(tmp_path / "missing.jsonl")]) == 2 and "cannot read" in capsys.readouterr().out
    assert K.main([pa]) == 2


def test_the_command_note_matches_the_allow_list_and_names_the_pins_and_the_cleanup():
    doc = open(os.path.join(REPO, "docs", "sealed_v20_keys_command_2026_12_22.md"), encoding="utf-8").read()
    for s in ("a8dc5cca5d5a46b968203e59afd99f1208848e1e81cf3d64ff7d85818416f28b", "afbb9314c3ab95ccc6384ae13deb39686283225a3851bc9acd944d93af778514", "Read-Host", "Remove-Item Env:HF_TOKEN",
              "scratch/sealed_v20_dl", "datasets--prospAprospA007--africa-giants-sealed-v20", "keys_report.py", "Exit codes",
              "class, label, must_trigger, block, tier", "answers file", "never any value"):
        assert s in doc, s
    for stale in ("looks like a label", "short category tokens (at most 20 characters, no spaces)\n"):
        assert stale not in doc, stale
