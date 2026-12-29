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
    for r in rows:
        old = pool[r["v21_from"]]
        assert r["question"] == old["question"] and r["messages"][0] == old["messages"][0] and r["messages"][2] == old["messages"][2], r["id"]
        if r["v21_origin"] == "carried":
            assert r["messages"] == old["messages"], r["id"]
        else:
            assert FACTS.sub("", r["messages"][1]["content"]) == FACTS.sub("", old["messages"][1]["content"]), r["id"]


def test_every_shown_fact_is_a_current_index_row_and_is_pinned(rows):
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts = set(build_fact_texts()[0])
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
    for f, c in rep["families"].items():
        assert (c["carried"], c["re_rendered"], c["real_user"], c["still_to_write"]) == (fit[f]["carried_byte_for_byte"], fit[f]["re_rendered"], fit[f]["real_user_filled"], fit[f]["new"]), f
