# -*- coding: utf-8 -*-
"""The v21 reading sheets: the draw is the one the committed train file gives, every same-topic row is on a sheet, no verdict is filled in, and the draw functions hold on planted cases. Also the three reported-only topic lines and the token counter."""
import hashlib
import io
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import founder_sample as FS  # noqa: E402
import make_v21_g2_sheets as M  # noqa: E402
import qwen_tokens as Q  # noqa: E402
import topic_lines_v21 as TL  # noqa: E402

IX_SHA = "0fad43cfe1cc36fd133939261ec6a36f545d82962fe31ef811eeecbd2f7ee599"


@pytest.fixture(scope="module")
def world():
    b = open(os.path.join(M.DATA, "train.jsonl"), "rb").read()
    return [json.loads(x) for x in b.decode("utf-8").splitlines()], hashlib.sha256(b).hexdigest(), json.load(io.open(os.path.join(M.DATA, "build_report.json"), encoding="utf-8")), json.load(io.open(os.path.join(M.OUT, "index.json"), encoding="utf-8"))


def test_the_sheets_are_the_reproducible_draw(world):
    rows, sha, rep, ix = world
    assert ix["train_sha256"] == "0c116ef85861993179ceb9809d9c553597ba0c93cd9628c003e680425a300b16"      # the first draw, read by the founder and the advisor; a later train file carries its verdicts over (v21_g2_round.py)
    assert hashlib.sha256(json.dumps([(x["batch"], x["category"], x["ids"]) for x in ix["batches"]]).encode()).hexdigest() == IX_SHA
    d = M.draws(rows, rep["same_topic_rows"], [], sha)
    assert [(n, c, len(i)) for n, c, i in M.batches(d)] == [(x["batch"], x["category"], x["rows"]) for x in ix["batches"]]
    assert len(ix["batches"]) == 22 and all(x["rows"] <= M.SIZE for x in ix["batches"])
    assert set(d["same_topic"]) == set(rep["same_topic_rows"]) and len(d["same_topic"]) == 240
    assert {c: len(v) for c, v in d.items() if c != "same_topic"} == {c: v[0] for c, v in M.CATS.items() if c != "same_topic"}
    later = [i for c, v in d.items() if c not in ("r50", "same_topic") for i in v]
    assert len(set(later)) == len(later) and not set(later) & (set(d["r50"]) | set(d["same_topic"]))


def test_r50_is_drawn_from_train_only(world):
    rows, sha, _rep, ix = world
    rec = json.load(io.open(os.path.join(REPO, "docs", "founder_sample_v21_30.json"), encoding="utf-8"))
    assert [(p["id"], p["family"]) for p in rec["picks"]] == FS.draw(rows, sha) and len(rec["picks"]) == 30
    first = json.load(io.open(os.path.join(REPO, "docs", "founder_sample_v21_30_round1.json"), encoding="utf-8"))
    assert rec["train_sha256"] == sha and first["train_sha256"] == ix["train_sha256"] and [p["id"] for p in first["picks"]] == ix["batches"][0]["ids"]


def test_sheets_that_hold_verdicts_are_never_drawn_over():
    """in its own process: main() switches the DEV-read guard on for good, and that guard may not stay on for the tests that follow here"""
    p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "qwen17", "make_v21_g2_sheets.py")], capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 1 and "REFUSED: verdicts are written" in p.stderr


def test_no_verdict_is_filled_in_by_the_script(world):
    for x in world[3]["batches"]:
        t = io.open(os.path.join(M.OUT, "batch_%02d_%s.md" % (x["batch"], x["category"])), encoding="utf-8").read()
        assert t.count("\nVERDICT:") == x["rows"] and all(("`%s`" % i) in t for i in x["ids"])
    ids = {r["id"]: r for r in world[0]}
    r = next(r for r in ids.values() if r["kind"] == "answer" and len(r["facts"]) == 3)
    s = "\n".join(M.show(1, r, "r50"))
    assert all(f in s for f in r["facts"]) and s.rstrip().endswith("VERDICT:")


def test_a_flagged_row_is_always_read_and_a_pair_is_never_split(world):
    rows, sha, rep, _ix = world
    f = next(r["id"] for r in rows if r["v21_family"] == "ANSWER_1F" and r["v21_origin"] == "new")
    d = M.draws(rows, rep["same_topic_rows"], [f], sha)
    assert d["topic_vs_reply"][0] == f and len(d["topic_vs_reply"]) == 145
    by = {r["id"]: r for r in rows}
    for _n, c, ids in M.batches(d):
        if c == "partial":
            assert all(by[a]["pair_id"] == by[b]["pair_id"] and (by[a]["v21_family"], by[b]["v21_family"]) == ("PARTIAL", "TWIN") for a, b in zip(ids[::2], ids[1::2]))


def test_topic_lines(monkeypatch):
    monkeypatch.setattr(TL.ES, "score_understand", lambda r, t: {"exact": t == "good"})
    rows = [{"id": str(i), "kind": "understand", "topic": t} for i, t in enumerate(("paye", "paye", "sdl", "vat"))]
    got = TL.topic_lines(rows, {"0": "good", "1": "bad", "2": "good", "3": "good"})
    assert got["topics"] == {"paye": {"ok": 1, "n": 2, "rate": 0.5}, "sdl": {"ok": 1, "n": 1, "rate": 1.0}, "employment_terms": {"ok": 0, "n": 0, "rate": None}}
    assert "reported only" in got["note"] and "pass" not in json.dumps(got)
    with pytest.raises(ValueError):
        TL.topic_lines([{"id": "n", "kind": "understand"}], {})


def test_topic_lines_change_no_other_number():
    r = {"id": "a", "kind": "answer", "topic": "sdl", "question": "SDL ni ngapi", "facts": ["SDL ni asilimia 3.5."], "covers": True, "answer": "SDL ni asilimia 3.5.", "rule_id": "AN01", "category": "C07"}
    r["messages"] = [{"content": ""}, {"content": json.dumps({"covers": True, "answer": r["answer"]})}]
    p = {"a": r["messages"][-1]["content"]}
    got = TL.report([r], p)
    assert {k: v for k, v in got.items() if k != TL.KEY} == TL.S21.score([r], p)
    assert got[TL.KEY]["topics"]["sdl"] == {"ok": 1, "n": 1, "rate": 1.0}


def test_token_counter_refuses_anything_but_the_recorded_count(tmp_path):
    with pytest.raises(ValueError):
        Q.check(lambda row: 1)
    assert Q.render([{"role": "system", "content": "a"}, {"role": "user", "content": "b"}, {"role": "assistant", "content": "c"}]) == \
        "<|im_start|>system\na<|im_end|>\n<|im_start|>user\nb<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\nc<|im_end|>\n"
    p = tmp_path / "v"
    p.write_bytes(b"IQ== 0\n")
    with pytest.raises(ValueError):
        Q.token_len(str(p))
