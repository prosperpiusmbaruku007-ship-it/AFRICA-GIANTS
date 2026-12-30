# -*- coding: utf-8 -*-
"""The v21 assembly: every pure gate is shown refusing a planted fault and passing the clean case, and the committed candidate is checked against its own report."""
import hashlib
import io
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import build_v21_dataset as A  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

DIR = os.path.join(REPO, "datasets", "qwen17_v21")


@pytest.fixture(scope="module")
def rows():
    with io.open(os.path.join(DIR, "train.jsonl"), encoding="utf-8") as f:
        out = [json.loads(x) for x in f]
    assert len(out) >= DS.FLOOR_ROWS
    return out


@pytest.fixture(scope="module")
def report():
    with io.open(os.path.join(DIR, "build_report.json"), encoding="utf-8") as f:
        return json.load(f)


def test_the_candidate_is_the_one_its_report_describes(rows, report):
    b = {n: open(os.path.join(DIR, n), "rb").read() for n in ("train.jsonl", "valid.jsonl")}
    assert hashlib.sha256(b["train.jsonl"]).hexdigest() == report["train_sha256"]
    assert b["valid.jsonl"] == open(A.V20_VALID, "rb").read(), "the pre-registration scores V1-V4 on v20's valid file"
    assert report["status"].startswith("CANDIDATE, NOT FROZEN")
    assert len(report["gates"]) == 25 and not [g for g in report["gates"] if g["result"] == "REFUSED"]
    want = "\n".join(sorted(r["id"] for r in A.X.load_parts()))
    assert "\n".join(sorted(r["id"] for r in rows)) == want, "the parts changed after the assembly"


def test_counts(rows):
    assert not A.gate_counts(rows)[1]
    assert any("designed" in x for x in A.gate_counts(rows[1:])[1])
    assert any("twice" in x for x in A.gate_counts(rows[1:] + [rows[1]])[1])
    assert any("floor" in x for x in A.gate_counts(rows[:14999])[1])


def test_shapes(rows):
    assert not A.gate_shapes(rows)[1]
    i = next(i for i, r in enumerate(rows) if r["kind"] == "answer" and not r["covers"])
    assert A.gate_shapes(rows[:i] + rows[i + 1:])[1]
    assert any("recorded" in x for x in A.gate_shapes(rows[:i] + [dict(rows[i], v21_shape=9)] + rows[i + 1:])[1])


def _a(i, q, a, facts=("F",), **k):
    return dict({"id": i, "kind": "answer", "covers": True, "question": q, "answer": a, "facts": list(facts), "v21_family": "YES_NO", "v21_origin": "new", "v21_answering_key": "k", "v21_shape": len(facts), "v21_real_user": False}, **k)


W = "moja mbili tatu nne tano sita saba nane tisa kumi alfa beta gama delta kilo lita gramu".split()


def _far(n):
    return [_a("r%d" % i, "swali%d %s namba%d" % (i, W[i], i), "Jibu ni TZS 5,000 kwa mwezi.") for i in range(n)]


def test_near_duplicate_questions():
    r = [_a("a", "nauza viatu na nguo sokoni kariakoo kila siku", "Jibu moja."), _a("b", "nauza viatu na nguo sokoni kariakoo kila wiki", "Kitu kingine kabisa hapa.")]
    assert A.gate_near_duplicates(r, [])[1]
    assert not A.gate_near_duplicates([dict(x, pair_id="p") for x in r], [])[1], "the two rows of one designed pair"
    assert not A.gate_near_duplicates(r[:1], [])[1]
    assert A.gate_near_duplicates(r[:1], [r[0]["question"]])[1], "a new row may not repeat an old question"
    assert A.gate_near_duplicates(r[:1], [r[1]["question"]])[1]
    own = {"a": A.V.norm(r[1]["question"])}                                                    # a reworded row may be near the one old question it rewords, and near no other
    x = [dict(r[0], v21_origin="question_reworded")]
    third = "nauza viatu na nguo sokoni kariakoo kila mwezi"
    assert A.gate_near_duplicates(x, [r[1]["question"]])[1] and not A.gate_near_duplicates(x, [r[1]["question"]], own)[1] and A.gate_near_duplicates(x, [r[1]["question"], third], own)[1]
    old = [{"_round": "v18", "id": "1", "question": "Q!"}]
    assert A.own_questions([dict(x[0], v21_from="v18:1"), dict(r[1], v21_from="v18:1")], old) == {"a": "q"}, "new rows get no exemption"


def test_reply_shared_by_a_seventh_row():
    assert not A.gate_near_duplicates(_far(6), [])[1]
    assert A.gate_near_duplicates(_far(7), [])[1]
    two = [dict(r, facts=["F", "G"], v21_shape=2) for r in _far(2)]
    assert A.gate_near_duplicates(two, [])[1], "two-fact rows: no shared reply"


def test_the_middle_of_a_chain_counts_too():
    """likeness is not transitive: B is near A and near C, A is not near C. The joining row alone looked fine and B reached 11 sharers."""
    mid = frozenset(range(20))
    left = [mid - {i, i + 1} for i in range(0, 6, 2)] + [mid - {19 - i} for i in range(2)]
    assert len(left) == 5 and not V.reply_shared_too_often(mid, left, 1)
    far = frozenset(set(range(2, 20)) | {50, 51})                                                 # near the middle, not near all the others
    group = [mid] + left
    assert V.reply_shared_too_often(far, group, 1) == (sum(V.jaccard(far, x) >= .8 for x in group) >= 6 or any(V.jaccard(far, x) >= .8 and sum(V.jaccard(x, y) >= .8 for y in group) >= 6 for x in group))
    assert V.reply_shared_too_often(far, group, 1), "the middle row would get a 7th sharer"


def test_wordings_per_fact_and_the_one_real_user_extra():
    def cell(n, real):
        return [dict(r, v21_family="ANSWER_1F", answer=" ".join([W[i]] * 1 + ["neno%d" % i, "jambo%d" % i]), v21_real_user=real) for i, r in enumerate(_far(n))]
    assert not A.gate_near_duplicates(cell(6, False), [])[1]
    assert A.gate_near_duplicates(cell(7, False), [])[1]
    assert not A.gate_near_duplicates(cell(7, True), [])[1]
    assert A.gate_near_duplicates(cell(8, True), [])[1]


def test_topic_share(rows):
    assert not A.gate_topic_caps(rows)[1]
    g = [dict(r, topic="vat") if r["v21_family"] == "ABSTAIN_GROUP" else r for r in rows]
    assert A.gate_topic_caps(g)[1]


def test_dev_gate(rows):
    assert not A.gate_dev(rows[:50], {"0"}, 0)[1]
    assert A.gate_dev(rows[:50], {V.qsha(rows[3]["question"])}, 0)[1]
    assert A.gate_dev(rows[:50], set(), 1)[1], "a guard that is not current is a refusal"


def test_source_rows():
    s = {"_round": "v18", "id": "1", "messages": [1], "question": "q", "history": [], "answer": "a", "covers": True}
    r = dict(s, id="n", v21_origin="carried", v21_from="v18:1")
    assert not A.gate_sources([r], [s])[1]
    assert A.gate_sources([dict(r, messages=[2])], [s])[1] and A.gate_sources([dict(r, v21_from="v18:2")], [s])[1]
    assert not A.gate_sources([dict(r, v21_origin="re_rendered", messages=[2])], [s])[1] and A.gate_sources([dict(r, v21_origin="re_rendered", answer="b")], [s])[1]
    w = dict(r, v21_origin="question_reworded", question="q2", messages=[2, 1])
    assert not A.gate_sources([w], [s])[1]
    for bad in ({"question": "q"}, {"messages": [1, 2]}, {"history": [1]}, {"answer": "b"}):
        assert A.gate_sources([dict(w, **bad)], [s])[1], bad


def test_max_seq_drops_long_rows_and_never_passes_unmeasured():
    r = [{"id": "a", "n": 2560}, {"id": "b", "n": 2561}]
    line, bad, kept, drop = A.gate_max_seq(r, lambda x: x["n"])
    assert drop == ["b"] and [x["id"] for x in kept] == ["a"] and line.startswith("1 rows dropped")
    assert A.gate_max_seq(r, None)[0].startswith(A.NOT_EVALUATED) and A.gate_max_seq(r, None)[3] is None


def test_training_defects(rows):
    T = A.IX.checker().T
    assert not A.gate_defects(rows, T)[1]
    d = A.defects(rows, T)
    assert len(d) == 5
    for k, ids in d.items():
        assert any("no row teaches" in x for x in A.gate_defects([r for r in rows if r["id"] not in set(ids)], T)[1]), k
    bad = dict(_a("z", "EFD ni kwa nani", "EFD ni kwa mauzo ya TZS 11,000,000.", [T["efd_threshold_tzs_11m"]]))
    assert any("without the year" in x for x in A.gate_defects(rows + [bad], T)[1])


def test_the_row_gates_catch_a_figure_from_nowhere(rows):
    J = V.Judge()
    A._J = J
    try:
        r = next(x for x in rows if x["v21_family"] == "COMPUTE")
        assert not {k for k, v in A._row_gates(r).items() if v and k not in ("worked", "same_topic")}
        a = r["answer"] + " Jumla ni TZS 98,765,432."
        m = r["messages"][:-1] + [dict(r["messages"][-1], content=json.dumps(dict(json.loads(r["messages"][-1]["content"]), answer=a), ensure_ascii=False))]
        assert A._row_gates(dict(r, answer=a, messages=m))["figures"]
    finally:
        A._J = None
