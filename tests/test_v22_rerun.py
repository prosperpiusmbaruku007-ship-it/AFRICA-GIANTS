# -*- coding: utf-8 -*-
"""v22, 2027-01-01: the second pass, the never-pick rule, the freeze blockers, the two revised texts and the second search check."""
import collections
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "controls", "v22")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import embed_v22_rerun as E  # noqa: E402
import v22_index_draft as ID  # noqa: E402
import v22_index_revisions as RV  # noqa: E402
import v22_rows as R  # noqa: E402
import v22_verdicts as V  # noqa: E402

SHEET = "Reader\n\nSIGNED: founder, x\n\n### 1. `v22_a1`\n\nq\n\nVERDICT: ok (advisor, x)\n\n### 2. `v22_b2`\n\nq\n\nVERDICT: BAD: old reason. (advisor, x)\n"


# ---------------------------------------------------------------- the readers
def test_a_second_pass_may_only_turn_an_ok_into_a_bad():
    got = V.reader_list("## batch_05\n- 1. `v22_a1`: BAD (second pass): points to it.\n- 2. `v22_b2`: BAD: old reason.\n")["batch_05"]
    s = V.second_pass(SHEET, got, "advisor, y")
    assert "VERDICT: BAD: points to it. (advisor, y)" in s and "VERDICT: BAD: old reason. (advisor, x)" in s and "SIGNED: founder, x" in s
    with pytest.raises(ValueError, match="only turn ok into BAD"):
        V.second_pass(SHEET, {1: ("v22_a1", "ok"), 2: ("v22_b2", "ok")}, "advisor, y")
    with pytest.raises(ValueError, match="only turn ok into BAD"):
        V.second_pass(SHEET, {1: ("v22_a1", "ok"), 2: ("v22_b2", "BAD: another reason.")}, "advisor, y")
    with pytest.raises(ValueError, match="never read"):
        V.second_pass(SHEET.replace("ok (advisor, x)", ""), got, "advisor, y")
    with pytest.raises(ValueError, match="not of this sheet"):
        V.second_pass(SHEET, {1: got[2], 2: got[1]}, "advisor, y")


def test_a_bad_on_the_answered_half_is_read_as_bad():
    assert V.reader_list("## batch_14\n- 19. `v22_x`: BAD on the A half. No office.\n") == {"batch_14": {19: ("v22_x", "BAD: on the A half. No office.")}}


def test_every_new_row_is_read_and_23_are_dropped():
    a = V.accuracy()
    wait = {(b, n) for b in range(1, 18) for n, (_e, v) in enumerate(V.state(b)[0], 1) if not v}
    assert wait <= {(14, 1), (14, 5)}, "only the two pairs that follow the final index may be unread"
    assert a["new_rows"]["read"] == 680 - len(wait) and a["new_rows"]["bad_dropped"] >= 23 and a["new_rows"]["left"] == a["new_rows"]["read"] - a["new_rows"]["bad_dropped"]
    want = {(7, 8), (9, 29), (10, 11), (11, 24), (12, 34), (13, 24), (14, 19), (16, 16), (17, 14)}
    for b in range(7, 18):
        bad = {(b, n) for n, (_e, v) in enumerate(V.state(b)[0], 1) if v.startswith("BAD")}
        assert bad - {(7, 7), (7, 10), (8, 36), (14, 1), (14, 5)} == {x for x in want if x[0] == b}


def test_the_freeze_is_blocked_by_an_unsigned_sheet_and_by_a_missing_or_failed_search_check(tmp_path):
    left = V.freeze_blockers(rerun=str(tmp_path / "none.json"))
    assert "the second search check is not done" in left
    unsigned = {("batch_%02d" % b) for b in range(1, 18) if not V.state(b)[1]} | {b for b in V.reread_sheets() if not V.state(b)[1]}
    assert {x.split(":")[0] for x in left if "not signed" in x or "not read" in x} == unsigned
    for body, blocked in (('{"final_bar": {"zero": false}}', True), ('{"STOPPED": true}', True), ('{"final_bar": {"zero": true}}', False)):
        p = tmp_path / "r.json"
        p.write_text(body, encoding="utf-8")
        assert ("the second search check is not done" in V.freeze_blockers(rerun=str(p))) == blocked


def test_the_shareholder_fact_is_never_picked_again(monkeypatch):
    k = "gn487a_shareholder_vs_operator_distinction"
    assert R.NEVER_PICK == (k,) and k in ID.load_frozen()[0]
    row = {"id": "r1", "v21_shape": 1, "v21_real_user": True, "topic": "gn", "question": "kampuni ya wageni", "facts": []}
    offered = []
    monkeypatch.setattr(R, "pool", lambda *a, **kw: [row])
    monkeypatch.setattr(R, "answered", lambda rows: [])
    monkeypatch.setattr(R, "pick", lambda r, ranked, *a: offered.append(list(ranked)))
    ctx = {"by_text": {}, "topic_of": {}}
    for kw in ({"never": ()}, {}):
        with pytest.raises(ValueError, match="no question left"):
            R.hard_abstains([], {"r1": {"facts": [k, "near"], "answered": []}}, {}, ctx, **kw)
    assert offered == [[k, "near"], ["near"]], "batches read before the rule ask for it by name; any new batch gets it by default"


# ---------------------------------------------------------------- the first run, as sent
def test_the_first_run_is_the_founders_file_and_its_failures_lie_with_two_facts():
    with open(E.FIRST_RUN, "rb") as f:
        raw = f.read()
    b = json.loads(raw)["bar"]
    assert hashlib.sha256(raw).hexdigest() == E.FIRST_SHA
    moved = {(d["id"], k) for d in b["rank1_detail"] for k in (d["before"], d["after"]) if k in E.ORDER}
    assert collections.Counter(k for _i, k in moved) == {"OSHA_safety_officer_threshold": 3, "vat_standard_rate": 1} and len(b["rank1_changed"]) == 4
    lost = {x["id"] for x in b["lost_correct"]}
    assert lost == {"eval_216"} and [g["keys"] for g in b["gained"] if g["id"] in lost] == [["OSHA_safety_officer_threshold"]]


# ---------------------------------------------------------------- the revised texts
def test_only_the_two_failed_facts_are_revised():
    (k, new), (k0, old) = RV.texts(), ID.load_frozen()
    assert k == k0 and {x for x, a, b in zip(k, old, new) if a != b} == set(RV.FAILED)
    d = ID._json(RV.REVISIONS)["texts"]
    with pytest.raises(ValueError, match="only the two"):
        RV.revisions({**d, "efd_device_failure_steps": {"text": "x"}})
    with pytest.raises(ValueError, match="unchanged"):
        RV.revisions({**d, "vat_standard_rate": {"text": dict(zip(k0, old))["vat_standard_rate"]}})
    with pytest.raises(ValueError, match="R44"):
        RV.revisions({**d, "vat_standard_rate": {"text": d["vat_standard_rate"]["text"] + " Kifungu cha 5."}})
    assert RV.main(["--check"]) == 0


def test_the_revised_texts_make_every_claim_of_the_approved_ones():
    new = dict(zip(*RV.texts()))
    vat, osha = (new[k] for k in RV.FAILED)
    assert all(x in vat for x in ("asilimia 18", "Tanzania Bara", "asilimia 16", "1 Septemba 2025", "asiyesajiliwa VAT", "benki", "ulioidhinishwa", "yanasubiri tangazo la Kamishna Mkuu", "Sheria ya Fedha 2025"))
    assert all(x in osha for x in ("zaidi ya 20", "5 hadi 20", "uliza OSHA kwa maandishi", "inapozidi 4", "kwa maandishi mwakilishi", "kwa kila wafanyakazi 50", "1 kwa kila 100", "wafanyakazi 4 au chini", "wawakilishi 2 au zaidi"))
    assert "14%" not in vat and "NOT a" not in osha


# ---------------------------------------------------------------- the second search check
def test_the_order_keeps_what_clears_and_drops_what_fails():
    bar = lambda on: {"zero": "b" not in on and on != ["a", "c", "d"]}                     # noqa: E731
    kept, steps = E.adopt(bar, ("a", "b", "c", "d"))
    assert kept == ["a", "c"] and [s["kept"] for s in steps] == [True, False, True, False]


def _world():
    sys.path.insert(0, os.path.join(REPO, "eval", "controls", "v21_phase1"))
    import replay_retrieval_v21_v2 as RV2
    sys.path.pop(0)
    keys, texts, vec = ["a", "b", "c", "d", "e", "f"], ["t%d" % n for n in range(6)], np.eye(6, dtype="float32")
    table = {"query: qa": vec[0], "query: qb": vec[1], "query: qm": np.array([.9, 0, .4, 0, 0, 0]), "pass b": vec[1], "good": np.array([0, 0, 0, 1, .1, 0]), "bad": np.array([1, 0, .2, 0, 0, 0])}
    args = dict(old_index=(keys, texts, vec), v22_texts=["t0", "t1", "t2", "new d", "new e", "t5"], pending={"d": "good", "e": "bad"}, first_texts=["t0", "t1", "t2", "first d", "first e", "t5"],
                first_vectors={"d": np.array([1, 0, .2, 0, 0, 0], dtype="float32"), "e": vec[4]}, same=[(1, "pass b")], recorded=[("qa", [("a", 1.0), ("b", 0.0), ("c", 0.0), ("d", 0.0), ("e", 0.0)])],
                control_questions={"g1": "qm", "g2": "qb", "guard:x": "qb"}, gate={"g1": ["a"], "g2": []}, probes=[("g1", "a")], guards=[("x", ["t1"])], asks=[("r1", "qa", "a"), ("r2", "qb", "b")], V=RV2)
    return args, lambda xs: np.array([table[x] for x in xs], dtype=float)


def test_a_failing_text_falls_back_and_the_index_written_clears_the_bar():
    args, enc = _world()
    r = E.run(enc, order=("d", "e"), **args)
    assert r["kept"] == ["d"] and r["keeps_v21_text"] == ["e"] and r["final_bar"]["zero"] and not r["alone"]["e"]["zero"]
    full = np.eye(6, dtype="float32")
    full[3] = [0, 0, 0, 1, .1, 0]
    assert r["full_matrix_sha256"] == E.E.sha(full.tobytes()) and "qa" not in json.dumps(r)
    with pytest.raises(ValueError, match="order"):
        E.run(enc, order=("d",), **args)


def test_the_cell_stops_when_the_frozen_index_does_not_come_back():
    args, enc = _world()
    assert E.run(enc, order=("d", "e"), **{**args, "same": [(2, "pass b")]})["STOPPED"] and E.run(enc, order=("d", "e"), **{**args, "recorded": []})["STOPPED"]


def test_a_lost_training_question_names_what_took_its_place():
    args, _enc = _world()
    V2, (keys, texts, vec) = args["V"], args["old_index"]
    old = V2.R.Index(keys, texts, vec)
    q = np.array([[0, .96, 0, .28, 0, 0]])

    def go(d):
        v = np.array(vec)
        for k, x in d.items():
            v[keys.index(k)] = x
        return E.lost_training(old, V2.R.Index(keys, texts, v), [("r", "q", "b")], q, ["d", *(["b"] if "b" in d else [])])["lost"]
    assert go({}) == []
    assert go({"d": [0, .97, 0, .3, 0, 0]})[0]["because"] == ["d"]
    assert go({"b": [1, 0, 0, 0, 0, 0]})[0]["because"] == ["d", "its own text"]


def test_every_input_of_the_second_check_is_real():
    a = E.load()
    assert set(a["pending"]) == set(E.ORDER) == set(a["first_vectors"]) and (len(a["gate"]), len(a["probes"]), len(a["guards"])) == (400, 44, 109)
    old = ID._json(ID.FROZEN)["vectors"]["pending"]
    assert {k for k in old if old[k] != a["pending"][k]} == set(RV.FAILED) and all(t in a["pending"][k] for k, t in zip(*RV.texts()) if k in a["pending"])
    assert all(v.shape == (768,) for v in a["first_vectors"].values())


def test_the_page_is_current_and_pinned_to_the_script_and_the_texts():
    import make_v22_rerun_cell as M
    with open(M.OUT, encoding="utf-8") as f:
        assert f.read() == M.page()
    with open(M.PIN, encoding="utf-8") as f:
        pin = json.load(f)["pin"]
    for p in ("eval/controls/v22/embed_v22_rerun.py", "eval/controls/v22/embed_v22_rows.py", "docs/v22_index_revisions.json", "scripts/v22_index_revisions.py"):
        was = subprocess.run(["git", "show", pin + ":" + p], cwd=REPO, capture_output=True)
        with open(os.path.join(REPO, p), "rb") as f:
            assert was.returncode == 0 and was.stdout.replace(b"\r\n", b"\n") == f.read().replace(b"\r\n", b"\n"), "pin the page again after %s changes" % p
