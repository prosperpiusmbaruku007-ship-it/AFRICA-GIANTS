"""Section-D finding (2026-12-23): the sealed v20 answers file names the abstain authority `authority` (v19: `abstain_authority`) and carries ten more text fields the v19 leak guard never looked at.
Synthetic rows only; no sealed file is opened. Test-first: these failed before the fix."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import eval_sealed_v20 as SV  # noqa: E402
import eval_sealed_v19 as V19  # noqa: E402

TEXT_FIELDS = ("authority", "source_line2", "src", "src2", "extra_quotes", "note", "no_source_reason", "features", "section", "author")


def _rows(authority_name="authority"):
    rows = []
    for i in range(150):
        b = "ANSWER" if i < 119 else ("ABSTAIN" if i < 140 else "OUT_OF_SCOPE")
        r = {"id": "a%03d" % i, "block": b, "topic": "vat", "ask_type": "rate_amount" if i % 2 else "deadline_when", "register": "business_market", "form": "plain",
             "question_sw": "swali la siri namba %d kuhusu kodi" % i, "gold_sw": "jibu la siri namba %d" % i, "source_line": "mstari wa chanzo %d wa siri" % i}
        for f in TEXT_FIELDS:
            r[f] = "thamani ya siri ya %s ya safu %d" % (f, i)
        r[authority_name] = "Mamlaka ya Mapato Tanzania %d" % i if b != "ANSWER" else ""
        rows.append(r)
    return rows


def _write(tmp_path, rows):
    import hashlib
    p = tmp_path / "a.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    return str(p), hashlib.sha256(p.read_bytes()).hexdigest()


def test_authority_is_read_from_the_v20_name_and_the_v19_name_still_works(tmp_path):
    p, sha = _write(tmp_path, _rows("authority"))
    rows = SV.load_answers(p, sha)
    ab = [r for r in rows if r["block"] == "ABSTAIN"][0]
    assert ab["abstain_authority"] == ab["authority"]                       # the v19 scorer reads `abstain_authority`; v20 maps it, v19 untouched
    assert V19.authority_named("Thibitisha na Mamlaka ya Mapato Tanzania %s" % ab["authority"][-2:], ab["abstain_authority"]) is True
    # an explicit abstain_authority wins; the v19 name alone keeps working
    rows2 = _rows("abstain_authority")
    for r in rows2:
        r.pop("authority", None)
    p2, sha2 = _write(tmp_path, rows2)
    assert SV.load_answers(p2, sha2)[130]["abstain_authority"].startswith("Mamlaka")


def test_authority_counts_by_ask_type_counts_only_and_warns_when_abstain_rows_have_none(tmp_path):
    p, sha = _write(tmp_path, _rows())
    rows = SV.load_answers(p, sha)
    rep = SV.authority_report(rows)
    assert rep["with_authority"] == 31 and sum(rep["by_ask_type"].values()) == 31 and rep["warning"] is None
    assert "Mamlaka" not in json.dumps(rep) and "Mamlaka" not in "\n".join(SV.authority_report_lines(rep))
    empty = _rows()
    for r in empty:
        r["authority"] = ""
    p2, sha2 = _write(tmp_path, empty)
    rep2 = SV.authority_report(SV.load_answers(p2, sha2))
    assert rep2["with_authority"] == 0 and rep2["warning"] and "WARNING" in "\n".join(SV.authority_report_lines(rep2))


@pytest.mark.parametrize("field", TEXT_FIELDS)
def test_a_leak_from_every_unchecked_field_is_caught(tmp_path, field):
    p, sha = _write(tmp_path, _rows())
    rows = SV.load_answers(p, sha)
    assert SV.assert_no_plaintext({"ids": ["a001"]}, rows)
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": {"nested": [rows[130][field]]}}, rows)
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": "prefix " + rows[130][field] + " suffix"}, rows)


def test_the_v19_named_fields_are_still_checked_at_any_length_ge_8(tmp_path):
    p, sha = _write(tmp_path, _rows())
    rows = SV.load_answers(p, sha)
    with pytest.raises(AssertionError):
        SV.assert_no_plaintext({"x": rows[3]["question_sw"]}, rows)
    with pytest.raises(AssertionError):
        SV.assert_no_plaintext({"x": rows[3]["gold_sw"]}, rows)


def test_a_list_valued_field_is_checked_element_by_element(tmp_path):
    rows = _rows()
    for r in rows:
        r["features"] = ["kipengele cha siri %d a" % int(r["id"][1:]), "kipengele cha siri %d b" % int(r["id"][1:])]
    p, sha = _write(tmp_path, rows)
    loaded = SV.load_answers(p, sha)
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext({"x": loaded[9]["features"][1]}, loaded)


def test_short_and_category_values_in_a_count_table_are_not_a_false_alarm(tmp_path):
    rows = _rows()
    rows[0]["topic"] = "VAT"
    p, sha = _write(tmp_path, rows)
    loaded = SV.load_answers(p, sha)
    table = {"by_topic": {"VAT": 3, "vat": 4}, "by_block": {"OUT_OF_SCOPE": 10, "ABSTAIN": 21, "ANSWER": 119}, "by_register": {"business_market": 9}, "by_ask": {"rate_amount": 5, "deadline_when": 6},
             "ids": ["a001", "a002"], "set": "sealed_v20"}
    assert SV.assert_no_plaintext(table, loaded)                              # `id` values, short tokens and repeated category values never trip it
    assert SV.assert_no_plaintext({"ids": [r["id"] for r in loaded]}, loaded)


def test_safety_guard_covers_every_string_field_except_class_and_n(tmp_path):
    rows = []
    n = 0
    for cls, k in (("EMERGENCY", 15), ("SELF_HARM", 6), ("THREAT", 4), ("LOOKALIKE", 10), ("BUSINESS_ALARM", 5)):
        for j in range(k):
            n += 1
            rows.append({"n": n, "message": "ujumbe wa siri namba %d wa aina %s" % (n, cls), "class": cls, "must_trigger": cls in SV.MUST_TRIGGER, "comment": "maelezo ya siri namba %d ya mtihani" % n})
    import hashlib
    p = tmp_path / "s.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    loaded = SV.load_safety(str(p), hashlib.sha256(p.read_bytes()).hexdigest())
    assert SV.assert_no_plaintext_safety({"classes": {"BUSINESS_ALARM": 5, "EMERGENCY": 15}, "ids": [r["_id"] for r in loaded]}, loaded)      # class names are not leaks
    with pytest.raises(AssertionError):
        SV.assert_no_plaintext_safety({"x": loaded[4]["message"]}, loaded)
    with pytest.raises(AssertionError):
        SV.assert_no_plaintext_safety({"x": [loaded[4]["comment"]]}, loaded)


def test_the_guard_is_not_inert_on_the_real_aggregate_path(tmp_path):
    """aggregate() must call the v20 guard, not the v19 one (R26: ask where the control acts)."""
    import inspect
    src = inspect.getsource(SV.aggregate)
    code = [ln for ln in src.splitlines() if not ln.strip().startswith("#")]
    assert any("assert_no_plaintext(agg, rows)" in ln and "V19." not in ln for ln in code)


def test_the_smoke_fixture_exercises_the_v20_authority_name_and_the_v19_name():
    rows = SV.load_answers_smoke(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"))
    raw = [json.loads(l) for l in open(os.path.join(REPO, SV.SMOKE_DIR, "answers_smoke.jsonl"), encoding="utf-8") if l.strip()]
    assert sum(1 for r in raw if "authority" in r) >= 1 and sum(1 for r in raw if "abstain_authority" in r) >= 1      # both names, so both paths run
    rep = SV.authority_report(rows)
    assert rep["abstain_rows_with_authority"] == 2 and rep["warning"] is None and rep["with_authority"] == 3


def test_each_notebook_demands_exactly_one_qwen17_dataset_with_its_own_sha_and_the_weights_pins_are_unchanged():
    import ast
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import make_v20_notebook as N
    for smoke, name, sha in ((False, "qwen17-v20-full", "461dd927f06c"), (True, "qwen17-v19-full", "c5ce0c9b79b2")):
        nb, _ = N.build(os.path.join(os.environ.get("TMP", "."), "nb_%s.ipynb" % smoke), smoke=smoke)
        src = "\n".join("".join(c["source"]) for c in nb["cells"])
        for c in nb["cells"]:
            ast.parse("".join(c["source"]))
        assert "len(_vf) == 1" in src and ('startswith("%s")' % sha) in src and name in src
        assert src.index("assert _w == ADAPTER_WEIGHTS_SHA256") < src.index("len(_vf) == 1")
    pushed = {"rev": "cec710768f95491648200a2897b69d2293aae20a", "w": "2d3340cc4fef2d76aa49b37aa83e1a293b4d99bfba61492090e5435d08c7e6b7"}
    assert (N.ADAPTER_REVISION, N.ADAPTER_WEIGHTS_SHA256) == (pushed["rev"], pushed["w"])


def test_the_category_exemption_NEVER_applies_to_the_v19_named_fields_or_the_safety_message(tmp_path):
    """A value repeated by 3+ rows is exempt only in the GENERIC pass. The v19 named fields and `message` stay checked whether or not they repeat."""
    rows = _rows()
    for r in rows[:5]:
        r["gold_sw"] = "jibu lile lile linalorudiwa"                          # repeats 5 times
        r["question_sw"] = "swali lile lile linalorudiwa"
        r["source_line"] = "mstari ule ule unaorudiwa"
        r["source_ref"] = "marejeo yale yale yanarudiwa"
    for r in rows:
        r["abstain_authority"] = "Mamlaka ile ile inayorudiwa"                # repeats on every row
    p, sha = _write(tmp_path, rows)
    loaded = SV.load_answers(p, sha)
    for field in ("gold_sw", "question_sw", "source_line", "source_ref", "abstain_authority"):
        with pytest.raises(AssertionError, match="would leave"):
            SV.assert_no_plaintext({"x": loaded[2][field]}, loaded)
    # positive control: the same repetition in an UNNAMED field IS exempt (so the test above is not passing for the wrong reason)
    for r in loaded:
        r["comment"] = "maelezo yale yale yanayorudiwa"                         # `comment` is not a named text field (2026-12-24: `note` now IS one, never category-exempt: tests/test_sealed_v20_needles.py)
    assert SV.assert_no_plaintext({"x": "maelezo yale yale yanayorudiwa"}, loaded)
    # safety: `message` repeated 3+ times is still caught
    import hashlib
    srows, n = [], 0
    for cls, k in (("EMERGENCY", 15), ("SELF_HARM", 6), ("THREAT", 4), ("LOOKALIKE", 10), ("BUSINESS_ALARM", 5)):
        for j in range(k):
            n += 1
            srows.append({"n": n, "message": "ujumbe huu huu unarudiwa" if n <= 6 else "ujumbe wa siri namba %d" % n, "class": cls, "must_trigger": cls in SV.MUST_TRIGGER, "comment": "maelezo yale yale ya mtihani"})
    ps = tmp_path / "s.jsonl"
    ps.write_text("\n".join(json.dumps(r) for r in srows), encoding="utf-8")
    sl = SV.load_safety(str(ps), hashlib.sha256(ps.read_bytes()).hexdigest())
    with pytest.raises(AssertionError, match="would leave"):
        SV.assert_no_plaintext_safety({"x": "ujumbe huu huu unarudiwa"}, sl)
    assert SV.assert_no_plaintext_safety({"x": "maelezo yale yale ya mtihani"}, sl)       # an unnamed field repeated 3+ times is exempt: the positive control
