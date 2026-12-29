# -*- coding: utf-8 -*-
"""The gate-key check against the frozen index, and the loader that applies the founder's answers: each detector planted firing and passing, the refusals, the committed artifacts."""
import copy
import importlib.util
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QW = os.path.join(REPO, "scripts", "qwen17")


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def K():
    old = list(sys.path)
    m = _mod("t_check_gate_keys_v21", os.path.join(REPO, "eval", "controls", "v21_gate_keys", "check_gate_keys_v21.py"))
    m.data = m.load()
    yield m
    sys.path[:] = old


@pytest.fixture()
def L():
    old = list(sys.path)
    yield _mod("t_gate_keys_v21", os.path.join(QW, "gate_keys_v21.py"))
    sys.path[:] = old


def _hits(K, q, key, facts, locked=None):
    ks = list(facts) + ["pad%d" % i for i in range(max(0, 4 - len(facts)))]
    F = dict({k: "Maelezo mengine." for k in ks}, **facts)
    return {x["detector"] for x in K.candidates([{"id": "x", "question_sw": q, "correct_answer_sw": key}], F, {"x": [[k, 1.0] for k in ks]}, K.data[3], locked or {})}


BAD_GOOD = [
    ("A", "Adhabu ni ngapi?", "Ni TZS 700,000.", "Ni TZS 300,000.", "Adhabu ni TZS 300,000 kwa kampuni."),
    ("E", "Kiwango ni kipi?", "Ni asilimia 7.", "Ni asilimia 5.", "Kiwango ni asilimia 5."),
    ("F", "VAT ya zuio inalipwa lini?", "VAT ya zuio inapelekwa ifikapo tarehe 20.", "VAT ya zuio inapelekwa ndani ya siku 10.", "VAT ya zuio inapelekwa TRA ndani ya siku 10."),
    ("F", "NSSF inalipwa lini?", "NSSF inalipwa ifikapo tarehe 10.", "NSSF inalipwa ndani ya mwezi mmoja.", "NSSF inalipwa ndani ya mwezi mmoja, si tarehe 10."),
    ("C", "Je, OSHA inaweza kufunga duka langu dogo?", "Hapana. Haiwezi.", "Ndiyo. Inaweza.", "Je, OSHA inaweza kufunga duka langu dogo? Ndiyo. Inaweza."),
    ("D", "Je, cheti cha BRELA kinatosha bila TIN?", "Hapana. Ni nyaraka mbili tofauti.", "Namba ya BRELA inatosha.", "Namba ya usajili ya BRELA ndiyo TIN ya kampuni."),
]


@pytest.mark.parametrize("d,q,bad,good,fact", BAD_GOOD)
def test_detector_fires_on_the_planted_conflict_and_not_on_the_agreeing_key(K, d, q, bad, good, fact):
    assert d in _hits(K, q, bad, {"f": fact})
    assert d not in _hits(K, q, good, {"f": fact})


def test_detector_b_uses_the_locked_wrong_patterns(K):
    locked = {"facts": {"p45": {"fact": "x", "correct_value": "cheti cha zuio", "wrong_patterns": ["fomu ya P9"]}}} if "facts" in K.data[4] else {"p45": {"fact": "x", "correct_value": "cheti cha zuio", "wrong_patterns": ["fomu ya P9"]}}
    assert "B" in _hits(K, "Nimpe nini?", "Mpe fomu ya P9.", {"f": "Mpe cheti."}, locked)
    assert "B" not in _hits(K, "Nimpe nini?", "Mpe cheti cha zuio.", {"f": "Mpe cheti."}, locked)


def test_a_computed_figure_is_followed_but_a_wrong_one_is_not(K):
    fact = {"f": "Kiwango cha SDL ni asilimia 3.5. Mfano: TZS 21,000."}
    q = "Watu 3 wanapata TZS 1,200,000 na watu 9 wanapata TZS 500,000, SDL ni ngapi?"
    assert "A" not in _hits(K, q, "3 x 1,200,000 + 9 x 500,000 = 3,600,000 + 4,500,000 = TZS 8,100,000. SDL = 3.5% = TZS 283,500.", fact)
    assert "A" in _hits(K, q, "SDL = TZS 291,777.", fact)


def test_the_real_check_is_not_inert_and_finds_the_row_that_started_it(K):
    found = {(x["id"], x["detector"]) for x in K.candidates(*K.data)}
    assert {("eval_076", "D"), ("eval_205", "F"), ("eval_328", "F"), ("eval_397", "F"), ("eval_089", "F"), ("eval_203", "B"), ("eval_235", "B")} <= found


def test_every_candidate_is_read_and_the_sheet_is_current():
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(REPO, "eval", "controls", "v21_gate_keys", "check_gate_keys_v21.py"), "--check"], capture_output=True, text=True, encoding="utf-8", cwd=REPO)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "problems 0" in r.stdout


def _verdicts():
    with open(os.path.join(REPO, "eval", "controls", "v21_gate_keys", "verdicts.json"), encoding="utf-8") as f:
        return json.load(f)


def test_the_loader_refuses_while_one_conflict_is_open(L):
    v = _verdicts()
    for c in v["conflicts"].values():
        c["founder"] = "fix"
    v["conflicts"]["eval_076"]["founder"] = ""
    with pytest.raises(ValueError, match="1 gate-key conflicts have no founder answer .*eval_076"):
        L.questions(REPO, v)
    with pytest.raises(ValueError, match="REFUSED"):
        L.questions(REPO, {"conflicts": {}})
    v["conflicts"]["eval_076"]["founder"] = "Fix?"
    with pytest.raises(ValueError, match="REFUSED"):
        L.questions(REPO, v)


def test_the_loader_applies_fix_and_keep_and_nothing_else(L):
    v = _verdicts()
    for c in v["conflicts"].values():
        c["founder"] = "fix"
    v["conflicts"]["eval_131"]["founder"] = "keep"
    before = copy.deepcopy(v)
    rows, s = L.questions(REPO, v)
    import eval_gate400 as G
    raw = {r["id"]: r for r in G.load_questions(REPO)}
    changed = {r["id"] for r in rows if r["correct_answer_sw"] != raw[r["id"]]["correct_answer_sw"]}
    assert len(rows) == 400 and v == before
    assert changed == set(v["conflicts"]) - {"eval_131"} == set(s["fixed"]) and s["kept"] == ["eval_131"]
    r = next(x for x in rows if x["id"] == "eval_205")
    assert "siku 30" in r["correct_answer_sw"] and "siku 15" in r["_key_was"] and r["correct_answer_en"] == ""


def test_the_loader_refuses_a_changed_gate_file(L, monkeypatch):
    monkeypatch.setitem(L.GATE_SHA256, "eval/accuracy_gate/eval_questions_003.jsonl", "0" * 64)
    with pytest.raises(ValueError, match="changed after its keys were checked"):
        L.questions(REPO, _verdicts())
