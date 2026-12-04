"""The 2c decision rule and the blind read (founder, 2026-12-04), tested on SYNTHETIC artifacts before any real data touches them. Planted by scratch/plants_2c_decision.py.
Rule: (0) a candidate must convert >= 1 over-abstention into a right answer; (1) source (a) decides if it is informative, A winning only if at least as good as the best B there; (2) otherwise (b)+(c) combined,
an out-of-scope wrong answer counting DOUBLE; (3) a remaining tie, or no gain, ships NEITHER. Blind read: converted rows exported shuffled, with no arm / origin / source / id; the blind verdict is final unless it says unsure."""
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
_s = importlib.util.spec_from_file_location("m2c", os.path.join(ROOT, "eval", "controls", "measure_2c_2026_12_04.py"))
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)

ABS, ANS = "not_understood", "answer"


@pytest.fixture
def env(tmp_path, monkeypatch):
    for n, f in (("RES", str(tmp_path)), ("ARMS", str(tmp_path / "arms.json")), ("V1", str(tmp_path / "v1.json")), ("HANDREAD", str(tmp_path / "hand.json")),
                 ("BLIND_IN", str(tmp_path / "bin.jsonl")), ("BLIND_MAP", str(tmp_path / "bmap.json"))):
        monkeypatch.setattr(m, n, f)
    return tmp_path


def build(env, rows, arms_conv, verdicts, v1_reply="REPLY"):
    """rows: [(key, origin, want)] all abstained at baseline; arms_conv: {arm: set(keys turned to answer)}; verdicts: {key: right|wrong|acceptable}."""
    pop = {k: {"key": k, "q": f"q-{k}", "src": "probe", "want": w, "kind": "x", "id": f"id-{k}", "origin": o} for k, o, w in rows}
    base = {k: {"action": ABS, "path": "p", "why": "w"} for k in pop}
    arms = {"baseline": base}
    for name in ("A_typo_list", "B_long_6", "B_long_8", "B_long_10", "A+B_8"):
        arms[name] = {k: {"action": ANS if k in arms_conv.get(name, set()) else ABS, "path": "p", "why": "w"} for k in pop}
    json.dump({"dropped_holdout": 0, "n": len(pop), "arms": arms, "pop": pop, "changed_keys": []}, open(m.ARMS, "w"))
    json.dump({k: {"reply": v1_reply} for k in pop}, open(m.V1, "w"))
    json.dump({"verdicts": verdicts}, open(m.HANDREAD, "w"))


A_, B_, C_ = "a_live_or_founder", "b_authored", "c_generated"


def test_a_uninformative_and_a_clean_win_on_bc_ships_A(env):
    rows = [("1", B_, "answer"), ("2", C_, "answer"), ("3", B_, "answer")]
    build(env, rows, {"A_typo_list": {"1", "2"}, "B_long_8": {"1", "3"}}, {"1": "right", "2": "right", "3": "wrong"})
    assert m.decide() == "A_typo_list"


def test_a_uninformative_and_a_tie_on_everything_ships_NEITHER(env):
    rows = [("1", B_, "answer"), ("2", B_, "answer")]
    build(env, rows, {"A_typo_list": {"1"}, "B_long_8": {"2"}}, {"1": "right", "2": "right"})
    assert m.decide() is None, "A and B equal on (b)+(c): ship neither"


def test_an_out_of_scope_wrong_answer_counts_double(env):
    # A: one in-scope wrong (1). B: one out-of-scope wrong (2). B converts one more row but loses on the weighted count.
    rows = [("1", B_, "answer"), ("2", B_, "answer"), ("3", B_, "refuse_or_abstain")]
    build(env, rows, {"A_typo_list": {"1", "2"}, "B_long_8": {"2", "3"}}, {"1": "wrong", "2": "right", "3": "wrong"})
    assert m.decide() == "A_typo_list"
    st = json.load(open(os.path.join(m.RES, "measure_2c_decision_2026_12_04.json")))["totals"]
    assert st["A_typo_list"]["weighted_wrong"] == 1 and st["B_long_8"]["weighted_wrong"] == 2


def test_without_the_double_count_that_same_data_would_be_a_tie_positive_control(env):
    rows = [("1", B_, "answer"), ("2", B_, "answer"), ("3", B_, "answer")]       # the same shape with the third row IN scope: 1 vs 1 -> tie
    build(env, rows, {"A_typo_list": {"1", "2"}, "B_long_8": {"2", "3"}}, {"1": "wrong", "2": "right", "3": "wrong"})
    assert m.decide() is None


def test_no_measured_gain_ships_neither_even_with_zero_wrong(env):
    rows = [("1", B_, "refuse_or_abstain"), ("2", B_, "answer")]
    build(env, rows, {"A_typo_list": {"1"}}, {"1": "right"})                       # converted a row nobody wanted answered, gained nothing
    assert m.decide() is None


def test_source_a_decides_when_it_is_informative_and_A_must_be_at_least_as_good(env):
    rows = [("1", A_, "answer"), ("2", A_, "answer"), ("3", B_, "answer")]
    build(env, rows, {"A_typo_list": {"1", "3"}, "B_long_8": {"1", "2", "3"}}, {"1": "right", "2": "right", "3": "right"})
    # on (a): A abstains on 1 row (row 2), B_long_8 on 0 -> A is worse -> B_long_8 is the candidate
    assert m.decide() == "B_long_8"


def test_source_a_informative_and_A_at_least_as_good_ships_A(env):
    rows = [("1", A_, "answer"), ("2", A_, "answer")]
    build(env, rows, {"A_typo_list": {"1", "2"}, "B_long_8": {"1"}}, {"1": "right", "2": "right"})
    assert m.decide() == "A_typo_list"


def test_unread_converted_rows_block_the_decision(env):
    build(env, [("1", B_, "answer")], {"A_typo_list": {"1"}}, {})
    assert m.decide() is None
    assert not os.path.exists(os.path.join(m.RES, "measure_2c_decision_2026_12_04.json")), "no decision artifact when unread"


def test_the_blind_export_strips_every_label_and_is_shuffled_and_mapped(env):
    rows = [(str(i), [A_, B_, C_][i % 3], "answer") for i in range(12)]
    build(env, rows, {"A_typo_list": {str(i) for i in range(12)}}, {})
    m.phase_blind()
    out = [json.loads(l) for l in open(m.BLIND_IN, encoding="utf-8")]
    assert len(out) == 12
    for r in out:
        assert set(r) == {"id", "question", "expected", "gold_answer", "reply"}, "no arm, origin, source or row id"
        blob = json.dumps(r)
        assert "A_typo" not in blob and "B_long" not in blob and "b_authored" not in blob and "id-" not in blob
    mp = json.load(open(m.BLIND_MAP))
    assert set(mp) == {r["id"] for r in out} and set(mp.values()) == {str(i) for i in range(12)}
    assert [mp[r["id"]] for r in out] != sorted(str(i) for i in range(12)), "shuffled, not in the sorted-key order the export starts from"
    again = [r["id"] for r in out]
    m.phase_blind()
    assert [mp2 for mp2 in json.load(open(m.BLIND_MAP)).values()] == list(mp.values()), "the shuffle is seeded: re-exporting gives the same order"
    assert again == [r["id"] for r in [json.loads(l) for l in open(m.BLIND_IN, encoding="utf-8")]]


def test_ingest_uses_my_verdict_ONLY_where_the_blind_reader_said_unsure(env, monkeypatch):
    build(env, [("1", B_, "answer"), ("2", B_, "answer"), ("3", B_, "answer")], {"A_typo_list": {"1", "2", "3"}}, {})
    m.phase_blind()
    mp = json.load(open(m.BLIND_MAP))
    r1, r2, r3 = (next(rid for rid, k in mp.items() if k == str(i)) for i in (1, 2, 3))
    blind = env / "blind.json"
    mine = env / "mine.json"
    json.dump({r1: "right", r2: "unsure", r3: "wrong"}, open(blind, "w"))
    json.dump({r1: "wrong", r2: "acceptable", r3: "right"}, open(mine, "w"))       # mine DISAGREES on r1 and r3: it must be ignored there
    monkeypatch.setattr(sys, "argv", ["x", "ingest", str(blind), str(mine)])
    m.phase_ingest()
    h = json.load(open(m.HANDREAD))
    assert h["verdicts"] == {"1": "right", "2": "acceptable", "3": "wrong"}
    assert h["by"]["1"] == "blind" and h["by"]["3"] == "blind" and h["by"]["2"].startswith("claude")


def test_an_unsure_row_with_no_verdict_of_mine_is_unresolved_never_counted(env, monkeypatch):
    build(env, [("1", B_, "answer")], {"A_typo_list": {"1"}}, {})
    m.phase_blind()
    rid = next(iter(json.load(open(m.BLIND_MAP))))
    b = env / "b.json"
    json.dump({rid: "unsure"}, open(b, "w"))
    monkeypatch.setattr(sys, "argv", ["x", "ingest", str(b)])
    m.phase_ingest()
    h = json.load(open(m.HANDREAD))
    assert h["verdicts"] == {} and h["unresolved"] == [rid]
