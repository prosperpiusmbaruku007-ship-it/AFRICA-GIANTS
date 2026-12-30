# -*- coding: utf-8 -*-
"""The carry-over of G2 verdicts after a fix round (founder with the advisor, 2026-12-30): planted changes, and the committed ledger, re-read sheet and R50 record against the committed train file."""
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import make_v21_g2_sheets as G  # noqa: E402
import v21_g2_round as C  # noqa: E402

ROW = {"id": "v21_000000000001", "kind": "answer", "covers": True, "question": "q", "answer": "jibu", "facts": ["f1"], "v21_family": "ANSWER_1F", "rule_id": "AN01", "topic": "vat", "v21_origin": "new"}


def _sheet(row, verdict, cat="partial", det=None):
    return "# x\n\n" + "\n".join(G.show(7, row, cat, det)).replace("VERDICT: ", "VERDICT: " + verdict)


def _st(row, verdict="ok", **k):
    v, s, was = C.parse(_sheet(ROW, verdict))[ROW["id"]]
    return C.status(v, s, row, was, **k)


def test_a_verdict_stands_only_while_the_content_is_the_same():
    assert _st(ROW) == "stands" and _st(dict(ROW, v21_real_user=True)) == "stands"
    for change in ({"answer": "jibu lingine"}, {"question": "q2"}, {"facts": ["f2"]}, {"facts": ["f1", "f2"]}, {"covers": False}, {"history": [["user", "x"]]}):
        assert _st(dict(ROW, **change)) == "re-read", change
    assert _st(None) == "gone"


def test_an_empty_verdict_never_stands():
    assert _st(ROW, verdict="") == "awaiting"


def test_a_register_verdict_falls_when_the_detector_now_says_something_else():
    v, s, was = C.parse(_sheet(ROW, "agree", "register", "formal; signals: none"))[ROW["id"]]
    assert was == "formal; signals: none" and s == C.content_sha(ROW)
    assert C.status(v, s, ROW, was, "formal; signals: none") == "stands" and C.status(v, s, ROW, was, "real-user; signals: typo") == "register changed"


def test_a_sheet_with_a_missing_or_double_verdict_line_or_row_is_refused():
    t = _sheet(ROW, "ok")
    for bad in (t.replace("VERDICT: ok", ""), t + "\nVERDICT: ok\n", t + "\n" + t):
        with pytest.raises(ValueError):
            C.parse(bad)


def test_a_filled_sheet_or_record_is_never_replaced(tmp_path):
    p = tmp_path / "s.md"
    for v, want in (("", False), ("ok", True)):
        p.write_text(_sheet(ROW, v), encoding="utf-8")
        assert C.has_verdict(str(p)) is want
    assert not C.record_problems({"recorded_by": None, "picks": [{"verdict": None}]}) and C.record_problems({"recorded_by": None, "picks": [{"verdict": "approve"}]})


@pytest.fixture(scope="module")
def world():
    b = open(os.path.join(G.DATA, "train.jsonl"), "rb").read()
    return {r["id"]: r for r in map(json.loads, b.decode("utf-8").splitlines())}, hashlib.sha256(b).hexdigest(), json.loads(C.read(os.path.join(G.OUT, "ledger.json")))


def test_the_committed_ledger_is_of_this_train_file_and_no_changed_row_keeps_a_verdict(world):
    by, sha, led = world
    assert led["train_sha256"] == sha, "a rebuild: run v21_g2_round.py again"
    changed = set(led["changed_rows"])
    for i, xs in led["rows"].items():
        for x in xs:
            assert x["status"] not in ("stands", "awaiting", "register changed") or (i in by and i not in changed), i
            assert x["status"] != "stands" or (x["verdict"] and x["content_sha256"] == C.content_sha(by[i])), i
        assert i not in by or i in changed or any(x["status"] in ("stands", "register changed") for x in xs), i   # a sheet row that is still in the set has a standing verdict or is read again
    assert set(C.parse(C.read(C.REREAD))) == changed
    assert not any(x["status"] == "awaiting" for xs in led["rows"].values() for x in xs)                       # every sheet of the earlier rounds was read


def test_every_flagged_row_was_changed_or_its_register_was(world):
    _by, _sha, led = world
    flagged = {i: x["status"] for i, xs in led["rows"].items() for x in xs if x["verdict"] and x["verdict"] not in C.GOOD}
    assert flagged and set(flagged.values()) <= {"re-read", "gone", "register changed"}, flagged


def test_the_sheets_keep_what_was_written():
    n = {}
    for b in range(1, 23):
        x = json.loads(C.read(os.path.join(G.OUT, "index.json")))["batches"][b - 1]
        v = [v for v, _s, _d in C.parse(C.read(os.path.join(G.OUT, "batch_%02d_%s.md" % (b, x["category"])))).values()]
        n[b] = (sum(y in C.GOOD for y in v), len(v))
    assert n == {1: (30, 30), 2: (39, 40), 3: (39, 40), 4: (38, 40), **{b: (40, 40) for b in (5, 6, 7, 8, 9)}, 10: (37, 40), 11: (39, 40), 12: (30, 30), 13: (30, 30), 14: (30, 30), 15: (35, 37), 16: (35, 36), 17: (35, 36), 18: (36, 36),
                 19: (37, 38), 20: (38, 38), 21: (37, 37), 22: (37, 37)}
    assert [v for v, _s, _d in C.parse(C.read(os.path.join(G.OUT, "reread_02.md"))).values()] == ["ok"] * 36
    assert [v for v, _s, _d in C.parse(C.read(os.path.join(G.OUT, "reread_03.md"))).values()] == ["ok"] * 16
    assert [v for v, _s, _d in C.parse(C.read(os.path.join(G.OUT, "reread_04.md"))).values()] == ["ok"] * 13
