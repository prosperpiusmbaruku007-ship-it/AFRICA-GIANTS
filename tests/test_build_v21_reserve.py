# -*- coding: utf-8 -*-
"""v21 builder 1 (reserve): the committed parts against the signed rules, re-derived from the files themselves."""
import collections
import json
import os
import re
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import build_v21_reserve as R  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

FACTS = re.compile(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", re.S)


def _rows(name):
    with open(os.path.join(R.PARTS, name), encoding="utf-8") as f:
        rows = [json.loads(ln) for ln in f]
    assert rows
    return rows


@pytest.fixture(scope="module")
def rows():
    return _rows("reserve_understand.jsonl") + _rows("reserve_writer.jsonl")


@pytest.fixture(scope="module")
def pool():
    """question + kind -> of the v17-v20 train rows, by round:id"""
    out = {}
    for v in V.ROUNDS:
        with open(os.path.join(REPO, "datasets", v, "train.jsonl"), encoding="utf-8") as f:
            for ln in f:
                r = json.loads(ln)
                out["%s:%s" % (v, r["id"])] = r
    return out


def test_no_row_and_no_source_is_used_twice(rows):
    """caught on the first build: 8 yes/no rows were written twice while the counts were right."""
    assert len({r["id"] for r in rows}) == len({r["v21_from"] for r in rows}) == len(rows)
    assert len({V.norm(r["question"]) for r in rows}) == len(rows)


def test_no_two_rows_are_near_duplicates(rows):
    assert V.near_neighbours([V.norm(r["question"]) for r in rows]) == {}


def test_a_re_rendered_row_has_no_near_copy_among_all_old_questions(rows, pool):
    qs = sorted({V.norm(r["question"]) for r in pool.values()})
    nb, ix = V.near_neighbours(qs), {q: i for i, q in enumerate(qs)}
    x = [r for r in rows if r["v21_origin"] == "re_rendered"]
    assert len(x) > 500 and not [r["id"] for r in x if nb.get(ix[V.norm(r["question"])])]


def test_a_reply_repeats_only_over_one_fact_and_at_most_six_times(rows):
    by = collections.defaultdict(list)
    for r in rows:
        if r["v21_family"] in DS.FAMILIES and r["kind"] == "answer" and r["covers"]:
            by[frozenset(r["facts"])].append(set(V.norm(r["answer"]).split()))
    assert not [k for k, v in by.items() if len(k) > 1 and any(V.jaccard(a, b) >= 0.8 for i, a in enumerate(v) for b in v[:i])]
    one = [max(collections.Counter(map(frozenset, v)).values()) for k, v in by.items() if len(k) == 1]
    assert 1 < max(one) <= 6                                                                                # B5(d) as resolved 2026-12-29


def test_a_carried_row_is_byte_for_byte_and_a_re_render_changes_only_the_facts(rows, pool):
    fixed = R.load_fixes()
    assert {r["v21_from"] for r in rows if r["v21_origin"] == "reply_renewed"} == {f["row"] for f in fixed} and len(fixed) == 13               # only the replies corrected by a G2 verdict differ (founder, 2026-12-30)
    worded = {(f["row"], f["kind"]): f for f in R.load_question_fixes()}                                     # the messages reworded after the R50 verdicts (founder, 2026-12-30)
    assert len(worded) == 9
    for r in rows:
        old = pool[r["v21_from"]]
        if r["v21_origin"] == "question_reworded":
            q = worded.pop((r["v21_from"], r["kind"]))
            assert r["question"] == q["question"] and old["question"] == q["was"] and [r["messages"][0], r["messages"][2]] == [old["messages"][0], old["messages"][2]] and r.get("history") == old.get("history"), r["id"]
            assert FACTS.sub("", r["messages"][1]["content"]) == FACTS.sub("", old["messages"][1]["content"]).replace(q["was"], q["question"]), r["id"]
            continue
        assert r["question"] == old["question"] and r["messages"][0] == old["messages"][0] and (r["messages"][2] == old["messages"][2]) == (r["v21_origin"] != "reply_renewed"), r["id"]
        if r["v21_origin"] == "carried":
            assert r["messages"] == old["messages"], r["id"]
        else:
            assert FACTS.sub("", r["messages"][1]["content"]) == FACTS.sub("", old["messages"][1]["content"]), r["id"]
    assert not worded


def test_every_shown_fact_is_a_current_index_row_and_is_pinned(rows):
    import v21_index as IX
    texts = set(IX.load().values())                                                                         # the FROZEN v21 index, not the served one (founder, 2026-12-29)
    w = [r for r in rows if r["kind"] == "answer"]
    for r in w:
        shown = [ln.split(". ", 1)[1] for ln in FACTS.search(r["messages"][1]["content"]).group(1).split("\n")]
        assert shown == r["facts"] and len(shown) == r["v21_shape"] == len(set(shown)) and set(shown) <= texts and r["fact_sha256"] == [R.sha(f) for f in shown], r["id"]
        assert r["topic"] in DS.TOPIC_ROWS and (r["covers"] is True) == (DS.FAMILIES[r["v21_family"]][0] == "answer")
        assert (r["answer"] == "") == (not r["covers"])


def test_do_not_carry_rows_are_absent_and_the_counts_match_the_report_and_the_fit(rows):
    dnc = set(json.load(open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))["do_not_carry_all_ids"])
    assert not {r["v21_from"].split(":")[1] for r in rows} & dnc
    rep = json.load(open(os.path.join(R.PARTS, "reserve_report.json"), encoding="utf-8"))
    assert rep["rows"] == len(rows) and rep["families"] == json.loads(json.dumps(R.counts(rows)))
    fit = json.load(open(V.OUT, encoding="utf-8"))["modes"]["strict"]["families"]
    out = collections.Counter(s["family"] for s in R.load_swaps())                                           # the formal rows that left for new real-user rows (founder, 2026-12-29, C)
    assert out == {"U": 26, "ABSTAIN_H08": 22, "ANSWER_2F": 1, "ANSWER_1F": 2, "YES_NO": 1}
    real = collections.Counter(s["family"] for s in R.load_swaps() if s.get("real_user"))                      # a real-user row that left (G2 final round, 2026-12-30)
    for f, c in rep["families"].items():
        assert (c["carried"] + c["re_rendered"] + c["reply_renewed"] + c["question_reworded"] + out[f], c["real_user"] + real[f], c["still_to_write"] - out[f]) == (fit[f]["carried_byte_for_byte"] + fit[f]["re_rendered"], fit[f]["real_user_filled"], fit[f]["new"]), f
        if not out[f]:                                                                                       # the 8 reworded CV rows were carried
            assert (c["carried"] + c["question_reworded"], c["re_rendered"] + c["reply_renewed"]) == (fit[f]["carried_byte_for_byte"], fit[f]["re_rendered"]), f


def _swap_rows():
    base = {"kind": "understand", "v21_family": "U", "rule_id": "U01", "topic": "vat", "v21_real_user": False}
    return [dict(base, v21_from="v17:a"), dict(base, v21_from="v17:b", v21_real_user=True), dict(base, v21_from="v17:c")]


def test_a_named_formal_row_leaves_and_nothing_else():
    s = {"row": "v17:a", "kind": "understand", "family": "U", "rule": "U01", "topic": "vat"}
    assert [r["v21_from"] for r in R.swap_out(_swap_rows(), [s])] == ["v17:b", "v17:c"]
    assert R.swap_out(_swap_rows(), []) == _swap_rows()


@pytest.mark.parametrize("change", [{"row": "v17:zzz"}, {"row": "v17:b"}, {"rule": "U02"}, {"topic": "sdl"}, {"family": "RT"}, {"kind": "answer"}, "twice"])
def test_a_swap_that_is_not_a_formal_row_of_that_cell_is_refused(change):
    s = {"row": "v17:a", "kind": "understand", "family": "U", "rule": "U01", "topic": "vat"}
    with pytest.raises(ValueError, match="not a reserve row of that cell and register"):
        R.swap_out(_swap_rows(), [s, dict(s)] if change == "twice" else [dict(s, **change)])


def test_a_real_user_row_leaves_only_when_the_entry_says_so():
    s = {"row": "v17:b", "kind": "understand", "family": "U", "rule": "U01", "topic": "vat", "real_user": True}
    assert [r["v21_from"] for r in R.swap_out(_swap_rows(), [s])] == ["v17:a", "v17:c"]
    with pytest.raises(ValueError):
        R.swap_out(_swap_rows(), [dict(s, row="v17:a")])


def test_every_swapped_cell_has_its_new_real_user_rows(rows):
    """each row that left is made good by a new real-user row of the same family, rule and topic (a corrected medical-VAT row may be formal: ANSWER_1F stays above its floor)."""
    new = [r for n in ("new_understand.jsonl", "new_writer.jsonl") for r in _rows(os.path.join("drafts", n))]
    have = collections.Counter((r["v21_family"], r["rule_id"], r["topic"]) for r in new if r["v21_real_user"])
    need = collections.Counter((s["family"], s["rule"], s["topic"]) for s in R.load_swaps())
    assert sum(need.values()) == 52 and {k: (n, have[k]) for k, n in need.items() if have[k] < n} == {}
    assert not {s["row"] for s in R.load_swaps()} & {r["v21_from"] for r in rows if r["v21_family"] in ("U", "ABSTAIN_H08", "ANSWER_2F", "ANSWER_1F", "YES_NO")}


# ---- reply fixes: the same row with a corrected reply (founder, 2026-12-30) ----
def _fix_row():
    return {"id": "v21_1", "kind": "answer", "covers": True, "question": "q", "answer": "zamani", "facts": ["f"], "v21_from": "v18:a", "v21_origin": "re_rendered", "v21_answering_key": "k", "source": "ap:k", "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}, {"role": "assistant", "content": '{"covers": true, "answer": "zamani"}'}]}


def test_a_reply_fix_changes_the_reply_everywhere_and_nothing_else():
    old = _fix_row()
    (r,) = R.fix_replies([old], [{"row": "v18:a", "reply": "mpya"}])
    assert r["answer"] == "mpya" and json.loads(r["messages"][-1]["content"]) == {"covers": True, "answer": "mpya"}
    assert old == _fix_row() and {k for k in r if r[k] != old.get(k)} == {"answer", "messages", "v21_origin", "source"} and r["v21_origin"] == "reply_renewed"


@pytest.mark.parametrize("fixes", [[{"row": "v18:none", "reply": "x"}], [{"row": "v18:a", "reply": "zamani"}], [{"row": "v18:a", "reply": " "}], [{"row": "v18:a", "reply": "x"}, {"row": "v18:a", "reply": "y"}]])
def test_a_reply_fix_that_does_not_apply_is_refused(fixes):
    with pytest.raises(ValueError):
        R.fix_replies([_fix_row()], fixes)


def test_a_reply_fix_never_touches_an_abstaining_row():
    with pytest.raises(ValueError):
        R.fix_replies([dict(_fix_row(), covers=False, answer="")], [{"row": "v18:a", "reply": "x"}])


def test_every_listed_fix_is_in_the_committed_reserve(rows):
    by = {r["v21_from"]: r for r in rows if r["kind"] != "understand"}
    fixes = R.load_fixes()
    assert len(fixes) == 13 and all(by[f["row"]]["answer"] == f["reply"] for f in fixes)


# ---- question fixes: the same row with a reworded message (founder, R50 of 2026-12-30) ----
def _q_row():
    return {"id": "v21_1", "kind": "understand", "question": "na usajili wa VAT pia?", "history": [["user", "x"]], "v21_from": "v18:a", "v21_origin": "carried", "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "Ujumbe: na usajili wa VAT pia?\nToa JSON"}, {"role": "assistant", "content": "{}"}]}


Q = {"row": "v18:a", "kind": "understand", "was": "na usajili wa VAT pia?", "question": "na kwa VAT je?"}


def test_a_question_fix_changes_the_message_and_nothing_else():
    old = _q_row()
    (r,) = R.fix_questions([old], [Q])
    assert old == _q_row() and {k for k in r if r[k] != old[k]} == {"question", "messages", "v21_origin"} and r["v21_origin"] == "question_reworded"
    assert r["messages"] == [old["messages"][0], {"role": "user", "content": "Ujumbe: na kwa VAT je?\nToa JSON"}, old["messages"][2]]


@pytest.mark.parametrize("fixes", [[dict(Q, row="v18:none")], [dict(Q, kind="answer")], [dict(Q, was="kitu kingine")], [dict(Q, question=" ")], [dict(Q, question=Q["was"])], [Q, Q]])
def test_a_question_fix_that_does_not_apply_is_refused(fixes):
    with pytest.raises(ValueError):
        R.fix_questions([_q_row()], fixes)
