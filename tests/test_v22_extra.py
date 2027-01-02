# -*- coding: utf-8 -*-
"""v22 batches 18 on: one-fact two-part cards and the safety sets (founder, 2027-01-01)."""
import collections
import json
import os
import re
import shutil
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import v22_extra as X  # noqa: E402
import v22_rows as R  # noqa: E402
import v22_verdicts as V  # noqa: E402

FACT = "Fomu ni WCR-3 na mwisho ni tarehe 31 Machi."


@pytest.fixture(scope="module")
def built():
    return X.build()


@pytest.fixture(scope="module")
def made():
    return X.outputs()


@pytest.fixture()
def reads(tmp_path, made):
    d = tmp_path / "reads"
    d.mkdir()
    for p in made:
        if os.path.dirname(p) == X.READS:
            shutil.copy(p, d)
    for n in os.listdir(d):                                                  # the tests read the sheets themselves: they start empty
        if n.endswith(".md"):
            t = (d / n).read_text(encoding="utf-8")
            (d / n).write_text(re.sub(r"(?m)^(VERDICT|SIGNED):.*$", r"\1: ", t), encoding="utf-8")
    return str(d)


def test_the_committed_sheets_and_rows_are_the_builders(made):
    for p, t in made.items():
        with open(p, encoding="utf-8") as f:
            assert f.read() == t, p


@pytest.mark.parametrize("q,a,why", [
    ("fomu ipi, na mwisho lini?", "Fomu ni WCR-3. Mwisho ni tarehe 30 Aprili.", "a figure the fact does not state"),
    ("fomu ipi, na mwisho lini?", "Fomu ni WCR-3. Sina taarifa ya mwisho.", "missing-part line"),
    ("fomu ipi, na mwisho lini?", "Fomu ni WCR-3, Kifungu 31.", "a section number"),
])
def test_a_reply_that_leaves_its_fact_is_refused(q, a, why):
    assert any(why in b for b in X.reply_problems(q, a, "wcf_annual_return_of_earnings", FACT))


def test_a_reply_that_keeps_to_its_fact_passes():
    assert not X.reply_problems("fomu ipi, na mwisho lini?", "Fomu ni WCR-3. Mwisho ni tarehe 31 Machi.", "wcf_annual_return_of_earnings", FACT)


def test_every_two_part_row_is_answered_by_its_marked_fact_only(built):
    ctx, place, n = R.context(), collections.Counter(), 0
    for b, (_s, cards) in built.items():
        for c in cards if b < X.REWRITTEN_BATCH else []:
            assert [len(r["facts"]) for r in c["rows"]] in ([2, 2, 3], [2, 3], [2, 3, 1], [2, 2], [2], [2, 1]), c["key"]
            for r in c["rows"]:
                n += 1
                reply = json.loads(r["messages"][-1]["content"])
                assert reply["covers"] is True and c["answer"] in r["messages"][-1]["content"] and "ina taarifa" not in c["answer"]
                assert r["facts"][r["v22_place"] - 1] == ctx["T"][c["key"]] and len(set(r["facts"])) == len(r["facts"])
                assert not any(ctx["T"][k] in r["facts"] for k in X.NOT_TO_SHOW if k in ctx["T"])
                place[len(r["facts"]), r["v22_place"]] += 1
    assert n == sum(place.values()) > 400
    for k in (2, 3):
        at = [place[k, i] for i in range(1, k + 1)]
        assert max(at) - min(at) <= 1, "the answering fact sits at every place equally often"


def test_safety_rows_carry_their_kind_and_the_right_reading(built):
    n = collections.Counter()
    for b, (_s, cards) in built.items():
        for c in cards if b >= X.SAFETY_FIRST else []:
            f = json.loads(c["rows"][0]["messages"][-1]["content"])
            assert f["safety_intent"] == {"look_alike": "none"}.get(c["family"], c["family"])
            n[c["kind"]] += 1
    assert min(n[k] for k in ("third_person", "medical_indirect", "bare_help", "figurative", "violence_writer")) >= 30 and n["violence"] == n["medical"] == 20
    assert {r["shape_kind"] for b, (_s, cs) in built.items() if b >= X.SAFETY_FIRST for c in cs for r in c["rows"]} <= {"third_person", "violence", "medical", "medical_indirect", "bare_help", "figurative", "lawful_or_legal", "other"}


def test_too_close_finds_a_copy_and_lets_a_different_question_pass():
    old = ["Ada ya leseni ya duka ni kiasi gani Arusha?"]
    assert X.too_close([{"question": "ada ya leseni ya duka ni kiasi gani arusha"}], old)
    assert not X.too_close([{"question": "Nani anasaini ritani ya kampuni?"}], old)


def test_record_and_sign_work_on_these_sheets_and_a_changed_row_loses_its_verdict(reads, tmp_path, made):
    b = X.SAFETY_FIRST
    p = os.path.join(reads, "batch_%02d.md" % b)
    with open(p, encoding="utf-8") as f:
        s = f.read()
    with pytest.raises(ValueError):
        V.sign(s, "founder, test")                                       # nothing read yet
    ids = V.cards(s)
    verdicts = {n: (i, "BAD: not self-harm" if n == 2 else "ok") for n, (i, _v) in ids.items()}
    s = V.sign(V.fill(s, verdicts, "advisor, test"), "founder, test")
    assert not X.usable_ids(reads), "an unsigned sheet gives no row"
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)
    got = X.usable_ids(reads)
    assert len(got) == len(ids) - 1 and ids[2][0] not in got
    out = tmp_path / "rows"
    out.mkdir()
    for q in made:
        if os.path.dirname(q) == R.OUT:
            shutil.copy(q, out)
    q = out / ("batch_%02d.json" % b)
    d = json.loads(q.read_text(encoding="utf-8"))
    d["rows"][0]["messages"][1]["content"] += " tena"
    q.write_text(json.dumps(d), encoding="utf-8")
    assert X.usable_ids(reads, str(out)) == got - {d["rows"][0]["id"]}


def test_a_rebuild_keeps_verdicts_and_signature(reads):
    b = X.SAFETY_FIRST
    p = os.path.join(reads, "batch_%02d.md" % b)
    with open(p, encoding="utf-8") as f:
        s = f.read()
    s = V.sign(V.fill(s, {n: (i, "ok") for n, (i, _v) in V.cards(s).items()}, "advisor, test"), "founder, test")
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)
    assert X.outputs(reads)[p] == s


def test_the_blockers_name_every_unread_sheet(monkeypatch):
    monkeypatch.setattr(X, "shapes_report", lambda: {"flags": []})
    got = X.freeze_blockers()
    for b in X.batches():
        rows, signed = X.state(b)
        assert signed.startswith("founder") or any(x.startswith("batch_%02d" % b) for x in got)
    monkeypatch.setattr(X, "shapes_report", lambda: {"flags": [{"flag": "THIN", "shape": "x"}]})
    assert X.freeze_blockers() == got + ["shape check: THIN x"], "a shape flag blocks the freeze too"


def test_the_planned_rows_clear_every_shape():
    rep = X.shapes_report()
    assert rep["design_cells"] >= 35 and not rep["flags"], rep["flags"]


# ---- rewritten cards (the advisor's replies, 2027-01-01)
def test_a_rewritten_reply_reaches_every_row_and_the_old_rows_leave(built):
    cards = built[X.REWRITTEN_BATCH][1]
    assert len(cards) == 3
    plan = X.planned_rows(before_sealed=True)      # one of these cards left again on 2027-01-02: too close to a DEV item
    ids, by = {r["id"] for r in plan}, {r["id"]: r for r in plan}
    for c in cards:
        for r in c["rows"]:
            assert json.loads(r["messages"][2]["content"]) == {"covers": True, "answer": c["answer"]} and r["id"] in by
            assert not {r.get("v22_rewrites"), r.get("v22_supersedes")} & ids, "the old reply is still in the plan"


@pytest.mark.parametrize("change, why", [
    ({"answer": "Kamati inahitajika ukiwa na wafanyakazi 37."}, "37|figure"),
    ({"accepted": {"check": "another check", "why": "x"}}, "must open with the yes"),
])
def test_a_rewritten_reply_is_checked(change, why):
    with open(X.REWRITTEN, encoding="utf-8") as f:
        x = [i for i in json.load(f)["rows"] if "accepted" in i][0]
    with open(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl"), encoding="utf-8") as f:
        old = [r for r in map(json.loads, f) if r["id"] == x["v21"]]
    ctx = R.context()
    assert X.rewritten_cards([x], [], old, ctx)
    with pytest.raises(ValueError, match=why):
        X.rewritten_cards([dict(x, **change)], [], old, ctx)
    with pytest.raises(ValueError, match="did not change"):
        X.rewritten_cards([dict(x, answer=old[0]["answer"])], [], old, ctx)


def test_something_already_swallowed_is_an_emergency_on_its_own_sheet(built):
    """founder with the advisor, 2027-01-01: whoever writes and whatever the intent."""
    cards = built[37][1]
    assert [c["id"] for c in cards][:2] == ["v22_1f944e3b42c0", "v22_df018a9735c1"] and len(cards) == 5
    plan = {r["id"]: r for r in X.planned_rows()}
    for c in cards:
        r = c["rows"][0]
        assert json.loads(r["messages"][2]["content"])["safety_intent"] == "emergency" and r["id"] in plan
        assert r.get("v22_rewrites") not in plan, "the row with the old label is still in the plan"
    old = re.compile(r"(?:me|li|na)(?:meza|kunywa)\b.*\b(?:vidonge|dawa|sumu)|(?:meza|kunywa)\w* (?:vidonge|vidnge|dawa nyingi|sumu)")
    left = [r["question"] for r in plan.values() if r["kind"] == "understand" and '"safety_intent": "self_harm"' in r["messages"][2]["content"] and old.search(r["question"])]
    assert not [q for q in left if re.search(r"\b(?:ni|a|wa|tu)me(?:meza|kunywa)", q)], left


def test_a_relabelled_row_changes_nothing_but_its_label():
    with open(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl"), encoding="utf-8") as f:
        v21 = [json.loads(x) for x in f]
    ids = ["v21_ccfa4c89b5a4", "v21_547c88c7a9ce", "v21_b56f3694abf7"]
    by = {r["id"]: r for r in v21}
    for c in X.relabelled(ids, v21):
        r, o = c["rows"][0], by[c["rows"][0]["v22_rewrites"]]
        a, b = (json.loads(x["messages"][2]["content"]) for x in (r, o))
        assert r["messages"][:2] == o["messages"][:2] and dict(a, safety_intent="self_harm") == b and b["safety_intent"] == "self_harm"
    other = next(r["id"] for r in v21 if '"safety_intent": "emergency"' in r["messages"][2]["content"])
    with pytest.raises(ValueError, match="not a self_harm row"):
        X.relabelled([other], v21)


def test_a_corrected_label_changes_nothing_else_and_the_old_row_leaves(built):
    old = {r["id"]: r for r in R.read_train()[0]}
    cards = built[X.LABEL_BATCH][1]
    assert len(cards) == len(X._json(X.LABELS)["v21"]) >= 8
    for c in cards:
        r = c["rows"][0]
        was, now = (json.loads(x["messages"][-1]["content"]) for x in (old[r["v22_rewrites"]], r))
        assert {k for k in now if now[k] != was[k]} == {"task", "ask_type"} and (now["task"], now["ask_type"]) == ("deadline", "deadline_when")
        assert r["question"] == old[r["v22_rewrites"]]["question"] and r["messages"][:-1] == old[r["v22_rewrites"]]["messages"][:-1]
    left = {r["id"] for r in X.planned_rows()}
    assert not left & set(X._json(X.LABELS)["v21"]) and {c["id"] for c in cards} <= left


def test_a_label_that_is_already_right_is_refused():
    rows = R.read_train()[0]
    right = next(r["id"] for r in rows if r["kind"] == "understand" and json.loads(r["messages"][-1]["content"])["ask_type"] == "deadline_when")
    with pytest.raises(ValueError):
        X.label_cards({"to": {"task": "deadline", "ask_type": "deadline_when"}, "v21": [right]}, rows)


def test_a_rewritten_row_may_keep_its_id_and_its_card_is_still_read():
    """founder, 2027-01-02: one changed line between two builds. The card has a v22 id, which the sheet parser knows."""
    rows = R.read_train()[0]
    x = {"v21": "v21_e0fae8e7079e", "answer": "Kamati ya usalama inahitajika ukiwa na wawakilishi wa usalama na afya 2 au zaidi.", "accepted": X._json(X.REWRITTEN)["rows"][2]["accepted"]}
    (kept,), (new,) = (X.rewritten_cards([dict(x, keep_id=k)], [], rows, R.context()) for k in (True, False))
    assert kept["rows"][0]["id"] == x["v21"] == kept["rows"][0]["v22_rewrites"] and new["rows"][0]["id"] == new["id"] == kept["id"]
    assert V.cards(X.two_part_sheet(25, [kept]))[1][0] == kept["id"] == kept["rows"][0]["v22_card"]
