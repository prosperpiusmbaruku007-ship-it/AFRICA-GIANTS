# -*- coding: utf-8 -*-
"""Per-change adoption, OFFLINE with a stub encoder: the fixed order, every keep rule seen to reject and to accept, a rejected step leaves no trace, refusal before the verdicts, and the final check."""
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

DOC = os.path.join(REPO, "docs", "decisions", "2026-12-29_v21_v2_preregistration.md")


def _swap(ix, key, text):
    return R.Index(ix.keys, [text if k == key else t for k, t in zip(ix.keys, ix.texts)], ix.nf)


def _controls(old, q, correct, key="c", anchors=("text of b",)):
    return W.Controls(old, {"r": q}, {"r": correct}, [("p", q, key)], [("g", q, list(anchors))])


# ---- bar (b)
def test_bar_b_on_keys_counts_exactly_what_the_first_script_counts():
    old, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10})
    c, seen = _controls(old, q, ["b"]), set()
    for rows in ({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10}, {"a": 0.95, "b": 0.96, "c": 0.93, "z": 0.10}, {"a": 0.95, "b": 0.90, "c": 0.93, "z": 0.94}, {"a": 0.95, "b": 0.94, "c": 0.90, "z": 0.93}, {"a": 0.95, "b": 0.1, "c": 0.93, "z": 0.94}):
        ix, _ = _ix(rows)
        one, two = R.bar_b(old, ix, {"r": q}, {"r": ["b"]}, [("p", q, "c")], [("g", q, ["text of b"])]), c.bar_b(ix)
        assert all(one[f] == two[f] for f in ("rank1_changed", "lost_correct", "guards_broken", "lost_other_to_read", "gained", "population"))
        assert two["zero"] is (one["verdict"] != "FAIL") and [x["id"] for x in two["rank1_detail"]] == two["rank1_changed"]
        seen.add((bool(two["rank1_changed"]), bool(two["lost_correct"]), bool(two["guards_broken"]), two["zero"]))
    assert {True, False} == {s[0] for s in seen} == {s[1] for s in seen} == {s[2] for s in seen} == {s[3] for s in seen}, "each limb was seen both ways"


def test_a_reworded_fact_is_the_same_fact_and_a_text_on_two_rows_is_one():
    old, q = _ix({"a": 0.95, "b": 0.94, "c": 0.93, "z": 0.10})
    assert _controls(old, q, ["a"]).bar_b(_swap(old, "a", "new words for a"))["zero"]
    two = _swap(old, "b", "text of a")
    assert W.by_key(two, q)["order"] == ["a", "c", "z"] and [k for k, _s in W.top10(two, {"r": q})["r"]] == ["a", "c", "z"]


# ---- the keep rule, one limb at a time
def _r(rank, reached=False):
    return {"rank": rank, "in_top4": reached, "shown": reached}


def test_raised_and_fell():
    b = {"x": _r(9), "y": _r(4), "z": _r(None), "w": _r(2, True)}
    assert W.raised(b, {"x": _r(5), "y": _r(4, True), "z": _r(7), "w": _r(2, True)}) == ["x", "y", "z"]
    assert W.raised(b, b) == [] and W.fell(b, b) == []
    a = {"x": _r(10), "y": _r(4), "z": _r(None), "w": _r(2)}
    assert W.fell(b, a) == ["w", "x"] and W.raised(b, a) == []
    assert not W.reached({"in_top4": True, "shown": False}) and not W.reached({"in_top4": False, "shown": True})


def _world(base, cand, kind, target=None, own=None, reg=None, correct=("a",), anchors=("text of a",), problems=lambda t: []):
    """a small index: `base` {key: cosine to the one query}; the candidate changes one row to the cosine `cand` (key, cosine). Returns the step and the final state."""
    keys = list(base) + ([cand[0]] if kind == W.FACT else [])
    n = len(keys) + 2

    def row(j, c):
        v = np.zeros(n)
        v[0], v[j + 1] = c, (1 - c * c) ** 0.5
        return v
    vec = np.vstack([row(j, c) for j, c in enumerate(base.values())])
    q0 = row(0, 1.0)
    texts, passages = ["text of " + k for k in keys], ["passage: %s." % k for k in keys]
    st = W.State(keys, texts, passages, vec)
    old = st.index()
    c = W.Controls(old, {"ctl": q0}, {"ctl": list(correct)}, [], [("g", q0, list(anchors))])
    j = keys.index(cand[0])
    far = row(n - 2, 0.0)
    t = {"T": {"expected": [target or cand[0]]}}
    steps = W.adopt(st, [(1, kind, cand[0])], ["NEW " + x for x in texts], ["passage: NEW %s." % k for k in keys], {}, lambda ps: np.vstack([row(j, cand[1])]), c.bar_b, problems, {"T": q0, "own": far if own is False else q0}, t,
                    {cand[0]: [q0] * 5}, {cand[0]: [q0 if x else -q0 for x in (reg or (1, 1, 1))]}, {cand[0]: "own"}, {cand[0]: ["wording"]}, say=lambda *_: None)
    return steps[1][0], steps[0], st


BASE = {"a": 0.95, "b": 0.90, "c": 0.89, "d": 0.88, "e": 0.87, "t": 0.50}


def test_a_text_that_raises_its_target_and_moves_no_control_is_kept():
    step, final, _ = _world(BASE, ("t", 0.895), W.TEXT)
    assert step["kept"] and step["targets_raised"] == ["T"] and step["target_ranks"] == {"T": [6, 3]}
    ix = final.index()
    assert ix.texts[5] == "NEW text of t" and final.passages[5] == "passage: NEW t."


@pytest.mark.parametrize("cand, why", [(("t", 0.97), "(b) rank-1 changed on ctl"), (("t", 0.40), "raises no target row"), (("a", 0.91), None)])
def test_a_text_is_rejected_and_leaves_no_trace(cand, why):
    if why is None:                                                              # a control fact made weaker, and no target raised by it: both the loss of nothing and the missing gain are read
        step, final, st = _world(dict(BASE, b=0.93), cand, W.TEXT, target="a")
        assert not step["kept"] and any("rank-1 changed" in w for w in step["why"]) and step["targets_fell"] == ["T"]
    else:
        step, final, st = _world(BASE, cand, W.TEXT)
        assert not step["kept"] and any(why in w for w in step["why"])
    assert final is st and final.texts == ["text of " + k for k in BASE] and np.array_equal(final.vec, st.vec)


def test_a_lost_correct_fact_a_broken_guard_and_an_unclear_anchor_each_reject():
    base = {"a": 0.95, "b": 0.94, "c": 0.93, "d": 0.88, "t": 0.50}
    step, _f, _s = _world(base, ("t", 0.945), W.TEXT, correct=("c",), anchors=("text of zz", "text of a"))
    assert [w for w in step["why"] if "correct fact lost on ctl" in w] and not [w for w in step["why"] if "guard broken" in w]
    step, _f, _s = _world(base, ("t", 0.945), W.TEXT, correct=("a",), anchors=("text of c",))
    assert [w for w in step["why"] if "guard broken: g" in w]
    step, _f, _s = _world(BASE, ("t", 0.895), W.TEXT, problems=lambda t: ["x"])
    assert step["why"] == ["(e) 1 anchors no longer name one fact"]


def test_a_new_fact_needs_c_d_and_its_own_gate_row():
    base = {"a": 0.95, "b": 0.94, "c": 0.60, "d": 0.55, "e": 0.50}
    keep = _world(base, ("n", 0.945), W.FACT, target="n")[0]
    assert not keep["kept"] and keep["why"] == ["(c) own wordings"], "rank 2 on its own wordings"
    q_first = _world({"a": 0.95, "b": 0.30}, ("n", 0.96), W.FACT, target="n")[0]
    assert not q_first["kept"] and all("rank-1" in w for w in q_first["why"]) and q_first["own_gate_row"]["shown"]
    assert "(d) register wordings" in _world(base, ("n", 0.945), W.FACT, target="n", reg=(1, 0, 0))[0]["why"]
    assert "(d) register wordings" not in _world(base, ("n", 0.945), W.FACT, target="n", reg=(1, 1, 0))[0]["why"]
    assert "own gate row own not reached" in _world(base, ("n", 0.945), W.FACT, target="n", own=False)[0]["why"]


def test_a_new_fact_that_meets_every_rule_is_kept_and_enters_the_index():
    """two questions: the control sits on axis 0, the fact's own questions on axis 1."""
    e = np.eye(4)
    st = W.State(["a", "b", "n"], ["text of a", "text of b", "old n"], ["passage: a.", "passage: b.", "passage: old n."], np.vstack([e[0], e[2]]))
    c = W.Controls(st.index(), {"ctl": e[0]}, {"ctl": ["a"]}, [], [])
    args = (["-", "-", "text of n"], ["-", "-", "passage: n."], {}, lambda ps: np.vstack([e[1]]), c.bar_b, lambda t: [], {"own": e[1]}, {"T": {"expected": ["n"]}}, {"n": [e[1]] * 5}, {"n": [e[1]] * 3}, {"n": "own"}, {})
    final, steps = W.adopt(st, [(3, W.FACT, "n")], *(args[:6] + ({"own": e[1], "T": e[1]},) + args[7:]), say=lambda *_: None)
    assert steps[0]["kept"] and steps[0]["why"] == [] and final.index().keys == ["a", "b", "n"] and final.index().texts[2] == "text of n" and st.index().keys == ["a", "b"]


def test_an_alias_is_tried_only_while_a_target_row_still_needs_it():
    step, final, _ = _world(BASE, ("t", 0.895), W.ALIAS)
    assert step["kept"] and final.passages[5] == "passage: t. Maneno ya kawaida ya swali: wording." and final.texts[5] == "text of t", "an alias never changes the served text"
    step, final, st = _world(dict(BASE, b=0.94), ("b", 0.945), W.ALIAS)
    assert not step["kept"] and step["why"][0].startswith("not needed") and final is st


# ---- the fixed order
def test_the_order_is_the_registered_one():
    keys, _t, _p, changed = T.index_v2()
    inp = R._read(R.INPUTS)
    c = W.candidates(keys, 383, changed, inp["targets"], inp["alias_candidates"])
    assert [sum(x[0] == s for x in c) for s in (1, 2, 3, 4)] == [17, 12, 13, 12] and len(set(c)) == 54
    assert [k for s, _k, k in c if s == 1] == sorted(k for s, _k, k in c if s == 1) and [k for s, _k, k in c if s == 3] == sorted(keys[383:])
    want = ["vat_registration_threshold_six_months", "vat_refund_when", "efd_device_failure_steps", "efd_customer_must_demand_receipt", "efd_approved_supplier_verification", "tin_apply_duty_scope", "nssf_penalty", "gn487a_msaidizi_definition",
            "gn487a_prohibited_activity_2", "gn487a_visa_revocation", "gn487a_penalty_noncitizen", "tra_vat_registration_online"]                # rows 003 029 057 058 065 076 108 145 151 154 164 224
    assert [k for s, _k, k in c if s == 2] == want == [k for s, _k, k in c if s == 4]
    assert W.candidates(keys, 383, changed[::-1], dict(reversed(list(inp["targets"].items()))), inp["alias_candidates"]) == c, "the order does not depend on how the files are sorted"
    doc = open(DOC, encoding="utf-8").read()
    listed = re.findall(r"(?m)^(\d+)\. \((\d)\) (text|new fact|alias) `(.+)`$", doc)
    assert [(int(n), int(s), kind, k) for n, s, kind, k in listed] == [(n, s, kind, k) for n, (s, kind, k) in enumerate(c, 1)], "the pre-run doc lists the same order"


# ---- the whole run on the stub world
@pytest.fixture(scope="module")
def result(world):                                                              # noqa: F811
    encode, args = world
    res, vec = W.run(encode, T.index_v2(), *args, twins=T.TWINS)
    return res, vec, encode, args


def test_the_whole_run_reports_every_step_every_bar_and_every_top_ten(result):
    res, vec, _e, args = result
    assert len(res["steps"]) == 54 and any(s["kept"] for s in res["steps"]) and any(not s["kept"] for s in res["steps"]) and all(s["kept"] is (s["why"] == []) for s in res["steps"])
    f, b = res["final_index"], res["final_bars"]
    assert vec.shape == (len(f["keys"]), 768) and f["keys"][:383] == args[0][0][:383] and vec.dtype == np.float32
    assert set(f["keys"][383:]) == {s["key"] for s in res["steps"] if s["kind"] == W.FACT and s["kept"]}
    assert b["b"]["population"] == {"gate": 370, "probes": len(args[6]), "guards": 109} and len(b["a_reported"]["rows"]) == 14 and {"b", "c", "d", "e", "f_report", "PC1", "multi_limb"} <= set(b)
    assert b["b"]["zero"] and b["e"]["pass"] and res["freeze_allowed"], "true by construction, and checked"
    n = 400 + len(args[6]) + 109 + 13 * 8
    assert all(len(t) == n and all(len(x) == 10 for x in t.values()) for t in res["top10"].values())
    for i, r in b["a_reported"]["rows"].items():
        rank = r["final"]["rank"]
        assert rank is None or rank > 10 or res["top10"]["final"][i][rank - 1][0] in args[2]["targets"][i]["expected"]


def test_the_final_index_is_today_plus_exactly_the_kept_changes(result):
    res, _v, _e, args = result
    keys, texts2, _p, _c = T.index_v2()
    sha = dict(zip(res["final_index"]["keys"], res["final_index"]["text_sha256"]))
    kept = {(s["kind"], s["key"]) for s in res["steps"] if s["kept"]}
    for k, t0, t2 in zip(keys, args[0][1], texts2):
        if k in sha:
            new = (W.TEXT, k) in kept or (W.FACT, k) in kept or (W.TEXT, T.TWINS.get(k)) in kept
            assert sha[k] == T.sha(t2 if new else t0), k


def test_only_ids_keys_and_numbers_are_in_the_json(result):
    res, _v, _e, args = result
    blob = json.dumps(res, ensure_ascii=False)
    assert not [q for q in args[1].values() if q in blob] and not [t for t in T.index_v2()[1] + args[0][1] if t in blob]


def test_the_twin_row_follows_its_text_and_keeps_its_vector():
    keys, texts, passages = ["x", "twin"], ["old", "old"], ["passage: x.", "passage: twin."]
    e = np.eye(3)
    st = W.State(keys, texts, passages, np.vstack([e[2], e[1]]))
    c = W.Controls(st.index(), {}, {}, [], [])
    final, steps = W.adopt(st, [(1, W.TEXT, "x")], ["new", "new"], ["passage: new x.", "-"], {"twin": "x"}, lambda ps: np.vstack([e[0]]), c.bar_b, lambda t: [], {"T": W.R._unit(e[0] + 0.1 * e[2])}, {"T": {"expected": ["x"]}}, {}, {}, {}, {}, say=lambda *_: None)
    assert final.texts == (["new", "new"] if steps[0]["kept"] else ["old", "old"]) and np.array_equal(final.vec[1], e[1]) and final.passages[1] == "passage: twin."


def test_it_stops_like_the_first_one(result):
    _r0, _v, encode, args = result
    b = list(args)
    b[8] = np.array(args[8], copy=True)
    b[8][300] = _hash_vec("another passage")
    res, vec = W.run(encode, T.index_v2(), *b)
    assert set(res) == {"STOPPED", "agreement"} and vec is None


def test_main_refuses_without_verdicts_and_encodes_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(T, "approved", lambda *a: (_ for _ in ()).throw(ValueError("0 of 38 V2 texts have a founder verdict")))

    def never(xs):
        raise AssertionError("encoded before the verdicts")
    assert W.main(encode=never, out_dir=str(tmp_path)) == 4
    assert os.listdir(tmp_path) == [] and "REFUSED" in capsys.readouterr().out


def test_main_writes_the_two_files_and_their_hashes_agree(result, tmp_path, monkeypatch):
    import hashlib
    r0, v0, encode, args = result
    seen = []
    monkeypatch.setattr(W, "run", lambda enc, *a, **k: seen.append((enc, len(a), k)) or (r0, v0))        # the run itself is measured above
    assert W.main(encode=encode, out_dir=str(tmp_path), upload=False) == 0
    assert seen == [(encode, 10, {"twins": T.TWINS})], "main hands the run the real, approved inputs"
    res, vec = json.load(open(tmp_path / W.NAME, encoding="utf-8")), np.load(tmp_path / W.VEC_NAME)
    assert hashlib.sha256(vec.tobytes()).hexdigest() == res["final_index"]["vectors_sha256"]


def test_importing_it_loads_no_model():
    head = open(os.path.join(D, "replay_retrieval_v21_v2.py"), encoding="utf-8").read().split("def main(")[0]
    assert "SentenceTransformer(" not in head and "reconfigure" not in head

NOTE = os.path.join(REPO, "kaggle", "RUN_V21_RETRIEVAL_REPLAY_V2.md")
# THE CELL HAS RUN (2026-12-29). scripts/v21_v2_texts.py left this list because it now also ends the waiting list; the texts it gave the run are proved by tests/test_v21_index_final.py, which rebuilds the result's index hash for hash.
PINNED_FILES = ["eval/controls/v21_phase1/replay_retrieval_v21_v2.py", "eval/controls/v21_phase1/replay_retrieval_v21.py", "eval/controls/v21_phase1/replay_inputs_v21.json",
                "docs/answer_statements/v21_v2_texts_draft.json", "kaggle/regenerate_rag_e5.py", "scripts/v21_index_freeze.py", "scripts/v21_index_freeze.json", "scripts/v21_index_rows.py", "scripts/v21_index_rows.json",
                "scripts/v20_retrieval_passages.json", "scripts/precompute_rag_embeddings.py", "docs/answer_statements/v21_g1_facts_draft.json", "chike/core_v2/phrase.py", "chike/served_dedupe.py"]


def _git(*a):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git"] + list(a), cwd=REPO, env=env, capture_output=True)


def test_the_cell_pins_one_commit_that_holds_the_current_files_and_the_same_verdict_state():
    """If a text, the script or an input changes, this fails until the cell is pinned again. The same when the verdicts are recorded: the pinned commit must know them, or the cell would refuse to run."""
    cell = open(NOTE, encoding="utf-8").read()
    pins = re.findall(r"^PIN = '([0-9a-f]{40})'", cell, re.M)
    assert len(pins) == 1 and "['git', 'checkout', '-q', '--detach', PIN]" in cell and "== PIN" in cell and "replay_retrieval_v21_v2.py" in cell
    assert pins[0].startswith("fe31e68b"), "the pin is the commit the recorded result came from"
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
