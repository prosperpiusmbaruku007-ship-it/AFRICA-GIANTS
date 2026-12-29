# -*- coding: utf-8 -*-
"""v21 builder 2 (reply-renewed drafts): the committed drafts against the founder's rule of 2026-12-28 (point 4) and reading A, re-derived from the files."""
import collections
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import build_v21_renewed as N  # noqa: E402
import build_v21_reserve as R  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_reserve_fit as V  # noqa: E402


def _jsonl(p):
    with open(p, encoding="utf-8") as f:
        out = [json.loads(ln) for ln in f]
    assert out
    return out


@pytest.fixture(scope="module")
def rows():
    return _jsonl(os.path.join(N.DRAFTS, "renewed_writer.jsonl"))


@pytest.fixture(scope="module")
def reserve():
    return N.load_reserve()


@pytest.fixture(scope="module")
def judge():
    return V.Judge()


@pytest.fixture(scope="module")
def old():
    return {"%s:%s" % (r["_round"], r["id"]): r for r in V.load_rows()}


def test_every_row_is_a_marked_draft_outside_the_parts_a_dataset_reads(rows):
    assert all(r["v21_gate_read"] is False and r["v21_origin"] == "reply_renewed" for r in rows)
    assert os.path.basename(N.DRAFTS) == "drafts" and not [f for f in os.listdir(R.PARTS) if "renewed" in f]


def test_the_question_is_the_old_one_and_the_reply_is_the_pinned_new_one(rows, old):
    rep = {o["old_row"]: o for o in json.load(open(N.REPLIES, encoding="utf-8"))["replies"]}
    changed = 0
    for r in rows:
        o, b = rep[r["v21_from"]], old[r["v21_from"]]
        assert r["question"] == b["question"] == o["question"] and r["answer"] == o["reply"] and r["v21_answering_key"] == o["key"]
        assert json.loads(r["messages"][2]["content"]) == {"covers": True, "answer": o["reply"]}
        assert o["fact_sha256"] in r["fact_sha256"] and r["fact_sha256"] == [R.sha(f) for f in r["facts"]] and len(set(r["facts"])) == r["v21_shape"]
        changed += r["answer"] != b["answer"]
    assert changed > 0.9 * len(rows)


def test_the_old_reply_really_fails_today_so_the_question_was_not_carryable(rows, old, judge):
    assert {judge.of(old[r["v21_from"]])[0] for r in rows} <= {"unsupported", "audit"}


def test_every_row_passes_every_audit_and_shows_only_current_facts(rows, judge):
    cur = set(judge.T.values())
    assert not [(r["id"], judge.why_not(r)) for r in rows if judge.why_not(r)]
    assert all(set(r["facts"]) <= cur for r in rows)


def test_no_near_duplicate_of_any_old_question_reserve_row_eval_question_or_other_draft(rows, reserve, old, judge):
    qs = sorted({V.norm(r["question"]) for r in list(old.values()) + reserve + rows})
    nb, ix = V.near_neighbours(qs), {q: i for i, q in enumerate(qs)}
    assert not [r["id"] for r in rows if nb.get(ix[V.norm(r["question"])]) or judge.ev.hit(V.norm(r["question"]))]
    assert not {V.norm(r["question"]) for r in rows} & {V.norm(r["question"]) for r in reserve}
    assert len({r["id"] for r in rows + reserve}) == len(rows) + len(reserve) and len({V.norm(r["question"]) for r in rows}) == len(rows)


def test_a_reply_repeats_only_over_one_fact_and_at_most_six_times_reserve_included(rows, reserve):
    by = collections.defaultdict(list)
    for r in rows + [x for x in reserve if x["kind"] == "answer" and x["covers"]]:
        by[frozenset(r["facts"])].append(N.words(r["answer"]))
    assert not [k for k, v in by.items() if len(k) > 1 and any(V.jaccard(a, b) >= 0.8 for i, a in enumerate(v) for b in v[:i])]
    assert max(max(collections.Counter(v).values()) for k, v in by.items() if len(k) == 1) <= 6


def test_no_family_or_fact_cell_is_overfilled(rows, reserve):
    c, per = collections.Counter(r["v21_family"] for r in rows + reserve), collections.Counter((r["v21_answering_key"], r["v21_shape"]) for r in rows if r["v21_family"] != "YES_NO")
    assert all(n <= DS.FAMILIES[f][1] - V.NEW_ONLY.get(f, 0) for f, n in c.items() if any(r["v21_family"] == f for r in rows))
    assert all(n <= V.PER_FACT[s] for (_k, s), n in per.items())


def test_a_changed_fact_or_a_wrong_reply_is_refused(judge, old):
    """planted: the gate must refuse a reply the fact does not support, and the build must drop a reply whose pinned fact moved."""
    o = json.load(open(N.REPLIES, encoding="utf-8"))["replies"][0]
    x = N.make(judge, old[o["old_row"]], o["key"], o["reply"])
    assert N.gate(judge, x, o["key"], o["reply"]) is None
    assert N.gate(judge, x, o["key"], "Kampuni hulipa ushuru wa forodha wa asilimia 45 bandarini kila robo mwaka.") == "unsupported"
    bad = judge.render(N.make(judge, old[o["old_row"]], o["key"], "Ni TZS 987,654,321."), [judge.T[o["key"]]])
    assert judge.why_not(bad)


def test_a_reply_whose_fact_moved_is_dropped(monkeypatch, tmp_path):
    d = json.load(open(N.REPLIES, encoding="utf-8"))
    d["replies"] = d["replies"][:3]
    d["replies"][0]["fact_sha256"] = "0" * 64
    p = tmp_path / "r.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    monkeypatch.setattr(N, "REPLIES", str(p))
    assert json.loads(N.build()["renewed_report.json"])["not_used"]["fact_changed_since_the_reply"] == 1


def test_the_report_counts_are_the_rows(rows):
    rep = json.load(open(os.path.join(N.DRAFTS, "renewed_report.json"), encoding="utf-8"))
    assert rep["rows"] == len(rows) == sum(v["reply_renewed"] for v in rep["families"].values()) and rep["real_user"] == sum(r["v21_real_user"] for r in rows)
