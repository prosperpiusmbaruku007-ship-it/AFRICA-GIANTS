# -*- coding: utf-8 -*-
"""v21 NEW writer drafts: the committed file, and each refusal shown to fire on a planted row beside a clean one (R26)."""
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
import v21_new_writer as WW  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

RATE = "bwashee payroll yetu ya kiwandani, ile tozo ya SDL ni asilimia ngapi hasa"
RATE_REPLY = "Kiwango cha SDL ni asilimia 3.5 ya mishahara ya wafanyakazi."


@pytest.fixture(scope="module")
def rows():
    with open(os.path.join(RN.DRAFTS, "new_writer.jsonl"), encoding="utf-8") as f:
        out = [json.loads(ln) for ln in f]
    assert out
    return out


@pytest.fixture(scope="module")
def ctx():
    J = V.Judge()
    import build_dataset as BD
    return J, BD


def _run(ctx, tmp_path, name, line, others=(), answers=(), cells=()):
    """-> the reasons for the rows of one planted batch file."""
    J, BD = ctx
    (tmp_path / (name + ".txt")).write_text(line + "\n", encoding="utf-8")
    batch = WW.read_batches(str(tmp_path))
    made = [WW.make(J, BD, b) for b in batch]
    assert all(why is None for _r, why in made), made
    return [x[2] for x in WW.problems(J, BD, batch, [r for r, _ in made], list(others), answers, cells)]


def test_every_authored_line_is_a_marked_draft(rows):
    b = WW.read_batches()
    assert len(b) == len(rows) and {(x["question"], x["family"]) for x in b} == {(r["question"], r["v21_family"]) for r in rows}
    assert all(r["v21_origin"] == "new" and r["v21_gate_read"] is False for r in rows) and len({r["id"] for r in rows}) == len(rows)


def test_abstains_are_empty_a_group_rule_is_named_and_shapes_hold(rows):
    for r in rows:
        assert len(r["facts"]) == r["v21_shape"]
        if r["v21_family"].startswith("ABSTAIN"):
            assert r["covers"] is False and r["answer"] == ""
        if r["v21_family"] == "ABSTAIN_GROUP":
            assert r["v21_group_rule"]
    assert {r["v21_shape"] for r in rows if r["v21_family"] == "ANSWER_2F"} == {2}


def test_a_partial_and_its_twin_share_the_question_and_differ_in_the_facts(rows):
    pairs = {}
    for r in rows:
        if r.get("pair_id"):
            pairs.setdefault(r["pair_id"], {})[r["v21_family"]] = r
    assert pairs
    for p in pairs.values():
        a, t = p["PARTIAL"], p["TWIN"]
        assert a["question"] == t["question"] and a["answer"].count("Sina taarifa") == 1 and "Sina taarifa" not in t["answer"]
        assert not set(t["facts"]) <= set(a["facts"])


@pytest.mark.parametrize("reply,ok", [
    ("SDL ni 3.5% × TZS 2,000,000 = TZS 70,000.", True),
    ("SDL ni 3.5% × TZS 2,000,000 = TZS 75,000.", False),
    ("SDL ni 4.5% × TZS 2,000,000 = TZS 90,000.", False),
    ("SDL ni TZS 70,000.", False),
    ("SDL ni 3.5% × TZS 2,000,000 = TZS 70,000, na faini TZS 5,000.", False),
])
def test_arithmetic_must_be_shown_right_and_from_known_figures(reply, ok):
    got = WW.compute_problem("payroll ni milioni 2, SDL ngapi", ["SDL ni asilimia 3.5 ya mishahara."], reply)
    assert (got is None) == ok, got


def test_multiplication_comes_before_addition():
    facts = ["PAYE ni TZS 20,000 + 20% ya kinachozidi 520,000."]
    assert WW.compute_problem("kinachozidi ni TZS 120,000", facts, "TZS 20,000 + 20% × TZS 120,000 = TZS 44,000") is None
    assert "wrong equation" in WW.compute_problem("kinachozidi ni TZS 120,000", facts, "TZS 20,000 + 20% × TZS 120,000 = TZS 28,000")


def test_a_clean_answer_passes(ctx, tmp_path):
    assert _run(ctx, tmp_path, "answer_1f_99", "AN01|sdl_rate|r|%s|%s" % (RATE, RATE_REPLY)) == []


@pytest.mark.parametrize("name,line,reason", [
    ("answer_1f_99", "AN01|sdl_rate|r|%s|Kiwango cha SDL ni asilimia 4.5 ya mishahara ya wafanyakazi." % RATE, "A1_"),
    ("answer_1f_99", "AN01|sdl_rate|r|%s|Mwajiri huandikisha mikataba mipya bandarini kila alfajiri." % RATE, "A17"),
    ("answer_1f_99", "AN01|sdl_rate|r|%s|%s Sina taarifa kuhusu tozo." % (RATE, RATE_REPLY), "missing-part line"),
    ("yes_no_99", "AN08|sdl_rate|r|%s|%s" % (RATE, RATE_REPLY), "no yes/no lead"),
    ("multi_limb_99", "AN15|sdl_rate+wcf_new_employer_registration|r|%s|%s" % (RATE, RATE_REPLY), "does not need its fact"),
    ("abstain_h08_99", "H08|paye|d|PAYE inalipwa lini?|shown=paye_remittance_deadline", "a shown fact may answer"),
    ("abstain_group_99", "AN11|sdl|r|bwashee kanisa letu la mtaani lina watumishi kumi na wawili, tozo ya SDL ikoje|shown=sdl_rate", "group's own rule is not named"),
    ("abstain_no_row_99", "H04|sdl|r|bwashee kanisa letu la mtaani lina watumishi kumi na wawili, tozo ya SDL ikoje", "names a group"),
])
def test_a_planted_bad_row_is_refused(ctx, tmp_path, name, line, reason):
    got = _run(ctx, tmp_path, name, line)
    assert any(reason in x for x in got), got


def test_a_question_too_close_to_another_is_refused(ctx, tmp_path):
    line = "AN01|sdl_rate|r|%s|%s" % (RATE, RATE_REPLY)
    assert "exact_duplicate" in _run(ctx, tmp_path, "answer_1f_99", line, others=[RATE])[0]
    assert "near_duplicate" in _run(ctx, tmp_path, "answer_1f_99", line, others=[RATE + " leo"])[0]


def test_the_seventh_row_with_the_same_reply_is_refused(ctx, tmp_path):
    line, T = "AN01|sdl_rate|r|%s|%s" % (RATE, RATE_REPLY), ctx[0].T
    same = [([T["sdl_rate"]], RATE_REPLY)]
    assert _run(ctx, tmp_path, "answer_1f_99", line, answers=same * 5) == []
    assert any("same_reply" in x for x in _run(ctx, tmp_path, "answer_1f_99", line, answers=same * 6))


def test_a_full_fact_cell_is_refused(ctx, tmp_path):
    line = "AN01|sdl_rate|r|%s|%s" % (RATE, RATE_REPLY)
    assert _run(ctx, tmp_path, "answer_1f_99", line, cells=[("sdl_rate", 1)] * 5) == []
    assert any("fact_cell_full" in x for x in _run(ctx, tmp_path, "answer_1f_99", line, cells=[("sdl_rate", 1)] * 6))


def test_an_unknown_fact_and_an_unknown_file_name_are_refused(ctx, tmp_path):
    (tmp_path / "answer_1f_99.txt").write_text("AN01|no_such_fact|r|%s|%s\n" % (RATE, RATE_REPLY), encoding="utf-8")
    b = WW.read_batches(str(tmp_path))
    assert WW.make(ctx[0], ctx[1], b[0])[1].startswith("not a served fact")
    (tmp_path / "answr_1f_99.txt").write_text("AN01|sdl_rate|r|%s|%s\n" % (RATE, RATE_REPLY), encoding="utf-8")
    with pytest.raises(Exception):
        WW.read_batches(str(tmp_path))


def test_the_two_builders_share_the_folder_without_overlap():
    assert not WW.families() & set(W.FAMILIES)
    assert all(DS.FAMILIES[f][0] == "understand" for f, _c in W.FAMILIES.values())


GOOD = "Kiwango ni asilimia 5 ya malipo: 5% × TZS 2,000,000 = TZS 100,000. Hivyo zuio ni TZS 100,000."


@pytest.mark.parametrize("reply,lacking", [(GOOD, False), (GOOD.split(" Hivyo")[0], True), ("Ni TZS 12,000,000 × 12 = TZS 144,000,000. Hivyo hutavuka kizingiti cha miezi 12.", False),
                                           ("Ni TZS 12,000,000 × 12 = TZS 144,000,000. Tafadhali uliza tena hapa.", True)])
def test_a_compute_reply_ends_with_the_conclusion(reply, lacking):
    assert WW.lacks_conclusion(reply) is lacking


@pytest.mark.parametrize("q,key,engine", [("payroll yangu yote ni milioni 9.6 na tuko 14, SDL ya mwezi ni sh ngapi", "sdl_rate", "sdl"), ("nalipwa laki 4 kwa mwezi, PAYE yangu inakuja ngapi bro", "paye_bands_with_examples", "paye"),
                                          ("tuko staff 7 sasa hivi, bado watu wangapi SDL ituguse", "sdl_threshold", "sdl"), ("invoice ya ulinzi ni laki 25 bila VAT, zuio la VAT la huduma ni hela gani hapo", "vat_withholding_services", None)])
def test_a_question_an_engine_answers_is_named(ctx, q, key, engine):
    assert WW.engine_route(q, key, ctx[0].CH) == engine


def test_an_engine_question_is_refused_as_a_compute_row(ctx, tmp_path):
    got = _run(ctx, tmp_path, "compute_99", "AN01|sdl_rate|r|bwashee payroll ni milioni 7, SDL ya mwezi sh ngapi|Kiwango cha SDL ni asilimia 3.5 ya mishahara: 3.5% × TZS 7,000,000 = TZS 245,000. Hivyo SDL ni TZS 245,000.")
    assert any("engine route" in x for x in got), got


@pytest.mark.parametrize("reply,bad", [
    ("Ni tarehe 7 Machi, asilimia 3.5.", None), ("Ni tarehe 7 Aprili.", "date aprili"), ("Ni asilimia 4.", "figure 4"), ("Lipa kwa NBC.", "name NBC"), ("Lipa kwa benki ya Mwanga.", "name Mwanga"),
    ("Ni miaka mitano.", "number word mitano"), ("Ni siku saba.", None), ("Hivyo ni TZS 7.", None)])
def test_a_figure_date_or_name_from_nowhere_is_named(reply, bad):
    got = WW.from_nowhere("nalipa lini", ["SDL ni asilimia 3.5, ifikapo tarehe 7 Machi."], reply)
    assert (got == []) if bad is None else (bad in got), got


def test_no_family_takes_another_familys_share_of_the_same_topic_cap():
    def rows(fam, n, same=("k",)):
        return [{"v21_family": fam, "v21_same_topic_facts": list(same)}] * n
    assert WW.over_same_topic_share(rows("ABSTAIN_ADJACENT", 70) + rows("ABSTAIN_H08", 50) + rows("ABSTAIN_GROUP", 120)) == []
    assert "121 > 120" in WW.over_same_topic_share(rows("ABSTAIN_ADJACENT", 71) + rows("ABSTAIN_H08", 50))[0]
    assert "ABSTAIN_GROUP: 121 > 120" in WW.over_same_topic_share(rows("ABSTAIN_GROUP", 121))[0]
    assert WW.over_same_topic_share(rows("ABSTAIN_ADJACENT", 500, same=())) == []


def test_the_committed_drafts_keep_the_same_topic_shares():
    with open(os.path.join(RN.DRAFTS, "new_writer.jsonl"), encoding="utf-8") as f:
        rows = [json.loads(ln) for ln in f]
    assert rows and WW.over_same_topic_share(rows) == []
