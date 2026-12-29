# -*- coding: utf-8 -*-
"""The V2 replay, OFFLINE with a stub encoder: same bars as the first replay, facts compared by key, refusal before the verdicts, and a record that can name what outranks a fact."""
import copy
import json
import os
import re
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "eval", "controls", "v21_phase1")
for _p in (REPO, os.path.join(REPO, "scripts"), D, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import replay_retrieval_v21 as R                                                # noqa: E402
import replay_retrieval_v21_v2 as W                                             # noqa: E402
from scripts import v21_v2_texts as T                                           # noqa: E402
from test_replay_retrieval_v21 import _hash_vec, _ix, world                     # noqa: E402,F401


def _swap(ix, key, text):
    return R.Index(ix.keys, [text if k == key else t for k, t in zip(ix.keys, ix.texts)], ix.nf)


def test_a_reworded_fact_is_the_same_fact():
    old, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10})
    ix = _swap(old, "a", "new words for a")
    with pytest.raises(KeyError):                                               # the first script compares texts: it cannot read a reworded fact at all
        R.bar_b(old, ix, {"r": q}, {"r": ["a"]}, [], [])
    r = W.bar_b(old, ix, {"r": q}, {"r": ["a"]}, [], [])
    assert r["verdict"] == "PASS" and not r["rank1_detail"]


def test_bar_b_on_keys_fails_and_reads_exactly_like_the_first_script():
    old, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10})
    g = [("g", q, ["text of b"])]
    for rows in ({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10}, {"a": 0.95, "b": 0.96, "c": 0.93, "z": 0.10}, {"a": 0.95, "b": 0.90, "c": 0.93, "z": 0.94}, {"a": 0.95, "b": 0.94, "c": 0.90, "z": 0.93}, {"a": 0.95, "b": 0.1, "c": 0.93, "z": 0.94}):
        ix, _ = _ix(rows)
        one, two = R.bar_b(old, ix, {"r": q}, {"r": ["b"]}, [("p", q, "c")], g), W.bar_b(old, ix, {"r": q}, {"r": ["b"]}, [("p", q, "c")], g)
        detail = two.pop("rank1_detail")
        assert one == two and [x["id"] for x in detail] == one["rank1_changed"]
    ix, _ = _ix({"a": 0.95, "b": 0.96, "c": 0.93, "z": 0.10})
    assert W.bar_b(old, ix, {"r": q}, {"r": []}, [], [])["rank1_detail"] == [{"id": "r", "before": "a", "after": "b"}]


def test_a_text_on_two_rows_is_one_fact():
    old, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93})
    old = _swap(old, "b", "text of a")
    assert W.by_key(old, q)["order"] == ["a", "c"]
    r = W.record(old, {"r": q}, ["b", "c"])["r"]
    assert [k for k, _s in r["top"]] == ["a", "c"] and r["changed"] == [0.94, 0.93]


@pytest.fixture(scope="module")
def result(world):                                                              # noqa: F811
    encode, args = world
    return W.run(encode, T.index_v2(), *args), encode, args


def test_the_whole_run_reports_every_bar_and_names_the_top_ten(result):
    res, _e, args = result
    assert res["agreement"]["top4_match"] == 400 and list(res["arms"]) == ["V2", "V2A"]
    keys = set(args[0][0])
    for r in res["arms"].values():
        assert r["a"]["of"] == 14 and r["b"]["population"] == {"gate": 370, "probes": len(args[6]), "guards": 109} and len(r["c"]["ranks"]) == len(r["d"]["ranks"]) == 13 and r["e"]["pass"]
    assert res["arms"]["V2"]["alias_rows"] == [] and set(res["arms"]["V2A"]["alias_rows"]) == set(R.alias_keys(res["arms"]["V2"]["a"]["misses"], args[2]["targets"], args[2]["alias_candidates"]))
    rec = res["record"]
    assert len(rec["changed_rows"]) == 38 and len(rec["today_changed_rows"]) == 29
    n = 400 + len(args[6]) + 109 + 13 * 8
    for arm, m in (("today", 29), ("V", 38), ("V2", 38), ("V2A", 38)):
        assert len(rec[arm]) == n and all(len(x["top"]) == 10 and len(x["changed"]) == m and {k for k, _s in x["top"]} <= keys for x in rec[arm].values())
    for i, r in res["arms"]["V2"]["a"]["rows"].items():                         # the record and the bar agree on the rank of a target
        top = [k for k, _s in rec["V2"][i]["top"]]
        if r["rank"] <= 10:
            assert top[r["rank"] - 1] in args[2]["targets"][i]["expected"] + ["gn487a_prohibited_activity_4"], i


def test_only_ids_keys_and_numbers_leave_the_run(result):
    res, _e, args = result
    blob = json.dumps(res, ensure_ascii=False)
    keys, texts, _p, _c = T.index_v2()
    assert not [q for q in args[1].values() if q in blob] and not [t for t in texts + args[0][1] if t in blob]


def test_unchanged_rows_keep_their_landed_vectors(result, monkeypatch):
    _res, encode, args = result
    seen = []

    def spy(xs):
        seen.extend(x for x in xs if x.startswith("passage: "))
        return encode(xs)
    W.run(spy, T.index_v2(), *args)
    keys, _t, passages, changed = T.index_v2()
    allowed = set(args[0][2][383:]) | {passages[keys.index(k)] for k in changed} | {args[0][2][j] for j in R.VECTOR_SAMPLE}
    extra = [p for p in set(seen) - allowed if "Maneno ya kawaida ya swali:" not in p]
    assert not extra
    aliased = [p for p in set(seen) - allowed]
    assert len(aliased) <= len(args[2]["alias_candidates"])


def test_it_stops_like_the_first_one(result):
    _res, encode, args = result
    b = list(args)
    b[8] = np.array(args[8], copy=True)
    b[8][300] = _hash_vec("another passage")
    assert set(W.run(encode, T.index_v2(), *b)) == {"STOPPED", "agreement"}


def test_the_repeat_of_arm_v_is_compared_with_the_committed_result():
    first = R._read(W.FIRST_RESULT)
    v = copy.deepcopy(first["arms"]["V"])
    assert all(W.same_as_first(v, first).values())
    v["a"]["rows"]["eval_029"]["rank"] = 1
    v["b"]["rank1_changed"].pop()
    assert W.same_as_first(v, first) == {"a": False, "b": False, "c": True, "d": True}


def test_main_refuses_without_verdicts_and_encodes_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(T, "approved", lambda *a: (_ for _ in ()).throw(ValueError("0 of 38 V2 texts have a founder verdict")))

    def never(xs):
        raise AssertionError("encoded before the verdicts")
    assert W.main(encode=never, out_dir=str(tmp_path)) == 4
    assert os.listdir(tmp_path) == [] and "REFUSED" in capsys.readouterr().out


def test_importing_it_loads_no_model():
    head = open(os.path.join(D, "replay_retrieval_v21_v2.py"), encoding="utf-8").read().split("def main(")[0]
    assert "SentenceTransformer(" not in head and "reconfigure" not in head


NOTE = os.path.join(REPO, "kaggle", "RUN_V21_RETRIEVAL_REPLAY_V2.md")
PINNED_FILES = ["eval/controls/v21_phase1/replay_retrieval_v21_v2.py", "eval/controls/v21_phase1/replay_retrieval_v21.py", "eval/controls/v21_phase1/replay_inputs_v21.json", "eval/controls/v21_phase1/retrieval_replay_v21.json",
                "scripts/v21_v2_texts.py", "docs/answer_statements/v21_v2_texts_draft.json", "kaggle/regenerate_rag_e5.py", "scripts/v21_index_freeze.py", "scripts/v21_index_freeze.json", "scripts/v21_index_rows.py", "scripts/v21_index_rows.json",
                "scripts/v20_retrieval_passages.json", "scripts/precompute_rag_embeddings.py", "docs/answer_statements/v21_g1_facts_draft.json", "chike/core_v2/phrase.py", "chike/served_dedupe.py"]


def _git(*a):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git"] + list(a), cwd=REPO, env=env, capture_output=True)


def test_the_cell_pins_one_commit_that_holds_the_current_files_and_the_same_verdict_state():
    """If a text, the script or an input changes, this fails until the cell is pinned again. The same when the verdicts are recorded: the pinned commit must know them, or the cell would refuse to run."""
    cell = open(NOTE, encoding="utf-8").read()
    pins = re.findall(r"^PIN = '([0-9a-f]{40})'", cell, re.M)
    assert len(pins) == 1 and "['git', 'checkout', '-q', '--detach', PIN]" in cell and "== PIN" in cell and "replay_retrieval_v21_v2.py" in cell
    for f in PINNED_FILES:
        r = _git("show", pins[0] + ":" + f)
        assert r.returncode == 0, (f, r.stderr[-200:])
        assert r.stdout.replace(b"\r\n", b"\n") == open(os.path.join(REPO, f), "rb").read().replace(b"\r\n", b"\n"), "%s changed since the pinned commit: pin the cell again" % f
    then = json.loads(_git("show", pins[0] + ":docs/answer_statements/approvals.json").stdout.decode("utf-8")).get(T.BATCH, {})
    now = T._read(T.APPROVALS).get(T.BATCH, {})
    assert then == now, "verdicts were recorded after the pinned commit: pin the cell again"
    try:
        T.approved()
        ready = True
    except ValueError:
        ready = False
    assert ("**NOT READY" in cell) == (not ready), "the note must say whether the verdicts are in"
