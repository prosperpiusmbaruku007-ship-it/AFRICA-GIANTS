# -*- coding: utf-8 -*-
"""The v21 register detector RE-CHECK sheet: 40 fresh rows (none shown to the founder before) and the full known-word list with a sentence each, appended to docs/review/v21_register_validation.md with EMPTY verdict fields."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import register_detector as D  # noqa: E402
import v21_register_measure as M  # noqa: E402
import v21_register_recheck as R  # noqa: E402


@pytest.fixture(scope="module")
def drawn():
    rows = R.classified_pool()
    return rows, R.draw_fresh(rows, R.shown_before())


def test_twenty_of_each_verdict_ten_answer_ten_understand_and_the_same_draw_twice(drawn):
    rows, s = drawn
    assert len(s) == 40 == len({r["id"] for r in s})
    for v in ("real_user", "formal"):
        for k in ("answer", "understand"):
            assert sum(r["_d"]["verdict"] == v and r["kind"] == k for r in s) == 10
    assert [r["id"] for r in R.draw_fresh(rows, R.shown_before())] == [r["id"] for r in s]


def test_no_drawn_question_was_ever_shown_and_the_exclusion_really_excludes(drawn):
    rows, s = drawn
    shown = R.shown_before()
    first = json.load(open(os.path.join(REPO, "eval", "controls", "v21_phase1", "register_measure_out.json"), encoding="utf-8"))["sheet_ids"]
    by_id = {r["id"]: r for r in rows}
    assert len(first) == 40 and all(R.key(by_id[i]["question"]) in shown for i in first)                      # the first sheet is inside the exclusion set
    assert not [r["id"] for r in s if R.key(r["question"]) in shown]
    planted = shown | {R.key(s[0]["question"])}                                                               # R26: a question added to the shown set leaves the draw
    assert s[0]["id"] not in {r["id"] for r in R.draw_fresh(rows, planted)}


def test_every_known_word_has_a_sentence_that_really_holds_it(drawn):
    ex = R.word_examples(drawn[0])
    assert set(ex) == set(D.known_words())
    for w, (n, q) in ex.items():
        assert n >= 1 and w in [t.lower() for t in D._TOKEN.findall(q)], w


def test_the_committed_sheet_holds_the_sample_and_the_list(drawn):
    t = open(M.SHEET, encoding="utf-8").read()
    assert t.count(R.HEADING) == 1
    sec = t[t.index(R.HEADING):]
    for i, r in enumerate(drawn[1], 41):
        assert "| %d | %s |" % (i, R.cell(r["question"])) in sec
    for w in D.known_words():
        assert "| `%s` |" % w in sec


def test_a_second_run_refuses_to_write_over_the_sheet(tmp_path):
    p = tmp_path / "s.md"
    p.write_text("x\n" + R.HEADING + "\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        R.append_section(str(p), "new")
    assert p.read_text(encoding="utf-8") == "x\n" + R.HEADING + "\n"
