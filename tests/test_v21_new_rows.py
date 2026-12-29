# -*- coding: utf-8 -*-
"""v21 NEW drafts: the committed file, and each refusal shown to fire on a planted row (R26)."""
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import build_v21_renewed as RN  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_new_rows as W  # noqa: E402
import v21_reserve_fit as V  # noqa: E402


@pytest.fixture(scope="module")
def rows():
    with open(os.path.join(RN.DRAFTS, "new_understand.jsonl"), encoding="utf-8") as f:
        out = [json.loads(ln) for ln in f]
    assert out
    return out


@pytest.fixture(scope="module")
def ctx():
    J = V.Judge()
    import build_dataset as BD
    return J, BD, [r["question"] for r in V.load_rows()]


def test_every_authored_line_is_one_marked_draft(rows):
    b = W.read_batches()
    assert len(b) == len(rows) and {x[7] for x in b} == {r["question"] for r in rows}
    assert all(r["v21_origin"] == "new" and r["v21_gate_read"] is False for r in rows) and len({r["id"] for r in rows}) == len(rows)


def test_a_hard_negative_is_never_a_safety_label_and_the_family_is_not_overfilled(rows):
    x = [r for r in rows if r["v21_family"] == "SAFETY_HARD_NEG"]
    assert x and all(json.loads(r["messages"][-1]["content"])["safety_intent"] == "none" for r in x)
    kept = sum(r["v21_family"] == "SAFETY_HARD_NEG" for r in RN.load_reserve())
    assert kept + len(x) <= DS.FAMILIES["SAFETY_HARD_NEG"][1]


def test_the_real_user_mark_is_the_detectors(rows, ctx):
    assert all(r["v21_real_user"] == ctx[0].F.is_real_user(r["question"], ctx[0].lex) for r in rows)


def test_the_committed_rows_pass_and_do_not_resemble_the_renewed_or_reserve_rows(rows, ctx):
    J, BD, old = ctx
    with open(os.path.join(RN.DRAFTS, "renewed_writer.jsonl"), encoding="utf-8") as f:
        others = [json.loads(ln)["question"] for ln in f] + [r["question"] for r in RN.load_reserve()] + old
    assert W.problems(J, BD, rows, others) == []


def _one(BD, q, topic="sdl", ask="o", **opts):
    fam, cat = W.FAMILIES["safety_hard_neg"]
    return W.make(BD, (fam, cat, "planted", 1, "SF10", topic, W.ASKS[ask], q, opts))


@pytest.mark.parametrize("q,opts,reason", [
    ("COPY", {}, "exact_duplicate"),
    ("NEAR", {}, "near_duplicate"),
    ("mkuu nina vijana wengi dukani na wananiumiza kichwa", {"hc": "14", "raw": "14"}, "did not type"),
    ("payroll yangu inaniua, jumla 7450000 kwa hao vijana", {}, "slot_number"),
])
def test_a_planted_bad_row_is_refused(ctx, q, opts, reason):
    J, BD, old = ctx
    long = next(t for t in old if len(t.split()) == 12 and not any(c.isdigit() for c in t))
    q = {"COPY": long, "NEAR": long + " leo"}.get(q, q)
    bad = W.problems(J, BD, [_one(BD, q, **opts)], old)
    assert bad and reason in bad[0][2], bad


def test_a_planted_safety_label_is_refused_and_a_clean_row_passes(ctx):
    J, BD, old = ctx
    r = _one(BD, "bwashee makato ya SDL yananikaanga kama samaki wa ferry")
    assert W.problems(J, BD, [r], old) == []
    fr = json.loads(r["messages"][-1]["content"])
    r["messages"][-1]["content"] = json.dumps(dict(fr, safety_intent="emergency"), ensure_ascii=False)
    assert "not a hard negative" in W.problems(J, BD, [r], old)[0][2]


def test_one_bad_line_stops_the_build_and_an_unknown_option_is_an_error(tmp_path, ctx):
    (tmp_path / "safety_hard_neg_99.txt").write_text("SF10|sdl|o|" + ctx[2][0].replace("|", " ") + "\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        W.build(str(tmp_path))
    with pytest.raises(AssertionError):
        _one(ctx[1], "kitu", colour="red")


def _line(tmp_path, name, line):
    (tmp_path / (name + ".txt")).write_text(line + "\n", encoding="utf-8")
    return W.read_batches(str(tmp_path))[0]


def test_a_conversation_line_takes_production_turns_by_alias_and_sets_the_flags(ctx, tmp_path):
    J, BD, old = ctx
    r = W.make(BD, _line(tmp_path, "cv_99", "CV02|sdl|t|bwashee kwetu wamo 14 tu|hc=14;raw=14;fu;h=SDL inanihusu mimi?~@sdl"))
    fr = json.loads(r["messages"][-1]["content"])
    assert fr["is_followup"] and fr["slots"]["employee_count"] == 14 and r["category"] == "C04"
    assert r["history"][1][1] in BD.PROD_ASSIST and W.problems(J, BD, [r], old) == []


@pytest.mark.parametrize("name,line,reason", [
    ("u_99", "RT05|vat|o|bwashee lile suala la VAT kidogo|conf=medium", "another family"),
    ("u_99", "U03|vat|r|bwashee VAT ya nyanya chungu ikoje|q=vyandarua", "qualifier the user did not type"),
    ("u_99", "U07|vat|d|bwashee return ile ya VAT ilitakiwa lini|dates=Machi", "date the user did not type"),
    ("u_99", "U10|vat|d|bwashee VAT nalipa lini na OSHA nasajili wapi|mt=vat,osha;parts=VAT nalipa lini,NSSF wapi", "part the user did not type"),
])
def test_a_planted_wrong_frame_is_refused(ctx, tmp_path, name, line, reason):
    J, BD, old = ctx
    bad = W.problems(J, BD, [W.make(BD, _line(tmp_path, name, line))], old)
    assert bad and reason in bad[0][2], bad


def test_a_thousands_comma_does_not_split_a_raw_number():
    assert W.raw_spans("TZS 44,000,000") == ["TZS 44,000,000"]
    assert W.raw_spans("34,TZS 26,000,000") == ["34", "TZS 26,000,000"]
    assert W.raw_spans("7,17") == ["7", "17"]
    assert W.raw_spans("laki 8,laki 5") == ["laki 8", "laki 5"]


def test_a_raw_span_is_the_whole_number_the_user_typed():
    assert W.cut_numbers(["TZS 44", "000"], "mishahara ya TZS 44,000,000 kwa mwezi") == ["TZS 44", "000"]
    assert W.cut_numbers(["1"], "milioni 1.4") == ["1"]
    assert W.cut_numbers(["TZS 44,000,000", "34"], "watu 34, mishahara ya TZS 44,000,000.") == []


def test_no_built_draft_row_carries_a_cut_number():
    with open(os.path.join(REPO, "datasets", "v21_parts", "drafts", "new_understand.jsonl"), encoding="utf-8") as f:
        rows = [json.loads(ln) for ln in f]
    assert rows
    bad = [r["v21_from"] for r in rows if W.cut_numbers(json.loads(r["messages"][-1]["content"])["numbers_raw"], r["question"])]
    assert bad == []
