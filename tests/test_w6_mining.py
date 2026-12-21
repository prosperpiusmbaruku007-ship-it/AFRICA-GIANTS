# -*- coding: utf-8 -*-
"""W6 distractor mining (scripts/qwen17/w6_mine_distractors.py), offline: a FAKE tiny index and fake vectors, never e5 (R26: each limb planted both ways, so a limb that cannot fire is shown). The real-index test only loads the
committed files and checks the structure; it never encodes anything."""
import json
import os
import sys

import numpy as np
import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, REPO)
import w6_mine_distractors as M  # noqa: E402
from chike.core_v2 import phrase  # noqa: E402
from chike.served_dedupe import top_rows_distinct  # noqa: E402

KEYS = ["a_rate", "a_deadline", "b_rate", "b_old_alias", "c_other"]
KINDS = ["served", "served", "served", "entry", "served"]
TEXTS = ["T a rate", "T a deadline", "T b rate", "T b rate", "T c other"]          # row 3 is a retrieval-only entry serving row 2's text


def _unit(i, n=5):
    v = np.zeros(n)
    v[i] = 1.0
    return v


def _rank(q_vec, declared, floor=M.FLOOR):
    emb = np.stack([_unit(0), _unit(0) + 0.45 * _unit(1), _unit(2), _unit(2) + 0.02 * _unit(3), _unit(4)])           # rows 0 and 1 are close neighbours (cosine 0.91); rows 2 and 3 share a served text and a near-identical vector (an exact tie would make argsort order the test)
    emb_norm = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    return M.rank_question(np.asarray(q_vec, dtype="float64"), emb_norm, KEYS, KINDS, TEXTS, declared, phrase.select_facts, top_rows_distinct, floor)


def test_the_distractor_is_the_highest_ranked_selected_row_that_does_not_answer():
    q = _unit(0) * 1.0 + (_unit(0) + 0.45 * _unit(1)) * 0.8                          # between the two neighbours: both clear the floor and sit within the 0.03 margin, a_rate (row 0) the better
    r = _rank(q, ["a_rate"])
    assert [s["key"] for s in r["selected"]] == ["a_rate", "a_deadline"]
    assert r["distractor"]["key"] == "a_deadline" and r["distractor"]["rank"] == 2 and r["distractor_valid"] is True and r["answering_selected"] is True
    r2 = _rank(q, ["a_deadline"])                                                   # PLANTED the other way: declare the OTHER row as answering and the distractor flips
    assert r2["distractor"]["key"] == "a_rate" and r2["distractor"]["rank"] == 1


def test_a_selected_set_with_only_answering_rows_has_no_distractor_and_a_row_below_the_floor_is_never_one():
    r = _rank(_unit(0), ["a_rate"])
    assert r["distractor"] is None and r["distractor_valid"] is False, "nothing non-answering was handed: not an H11 abstain row"
    weak = _unit(0) + _unit(2) + _unit(4)                                           # cosine 0.577 with the best rows: below the 0.80 floor, so nothing is selected at all
    rw = _rank(weak, [])
    assert rw["selected"] == [] and rw["distractor"] is None
    low = _rank(weak, [], floor=0.5)                                                # the same question with the floor lowered DOES select it: proves the floor is the limb that removed it
    assert low["selected"] != []


def test_a_retrieval_only_entry_never_fills_a_second_slot_and_answers_through_its_served_text():
    q = _unit(2)
    r = _rank(q, ["b_rate"])
    assert [s["key"] for s in r["selected"]] == ["b_rate"], "the entry that repeats the served text is dropped after the first"
    r2 = _rank(q, ["b_old_alias"])                                                   # declaring the ENTRY's key answers through the shared served text
    assert r2["selected"][0]["answers"] is True and r2["distractor"] is None


def test_an_unknown_declared_key_is_an_error_never_skipped():
    with pytest.raises(KeyError):
        M.answering_rows(["not_a_key"], KEYS, TEXTS)
    assert M.answering_rows([], KEYS, TEXTS) == set()


def test_the_overlap_measure_equals_the_builders_and_the_record_holds_no_text():
    import outputs as O
    q = "Faini ya kuchelewa kulipa SDL ni kiasi gani kwa mwaka?"
    facts = ["SDL ni asilimia 3.5 ya mishahara yote.", "Faini ya kuchelewa ni asilimia 5 kwa mwezi."]
    assert M.overlap_of(q, facts) == O.overlap_share({"kind": "answer", "facts": facts, "question": q})
    assert M.overlap_of(q, []) is None and M.band(None) is None and M.band(0.4) == "high" and M.band(0.39) == "mid" and M.band(0.1) == "low"
    r = _rank(_unit(0) * 1.0 + (_unit(0) + 0.45 * _unit(1)) * 0.8, ["a_rate"])
    r["overlap"] = M.overlap_block("a rate question", r, KEYS, TEXTS)
    blob = json.dumps(r)
    assert "a rate question" not in blob and "T a rate" not in blob, "the artifact carries ids, keys, ranks and scores only"


def test_the_questions_loader_rejects_a_duplicate_id_and_a_missing_declaration(tmp_path):
    good = {"items": [{"id": "x1", "q": "swali la kwanza", "answering_keys": ["a_rate"]}, {"id": "x2", "q": "swali la pili", "answering_keys": []}]}
    (tmp_path / "q1.json").write_text(json.dumps(good), encoding="utf-8")
    items, shas = M.load_questions(str(tmp_path))
    assert [i["id"] for i in items] == ["x1", "x2"] and list(shas) == ["q1.json"]
    (tmp_path / "q2.json").write_text(json.dumps({"items": [{"id": "x1", "q": "tena", "answering_keys": []}]}), encoding="utf-8")
    with pytest.raises(AssertionError):
        M.load_questions(str(tmp_path))
    (tmp_path / "q2.json").write_text(json.dumps({"items": [{"id": "x3", "q": "bila tamko"}]}), encoding="utf-8")
    with pytest.raises(AssertionError):
        M.load_questions(str(tmp_path))


def test_the_real_index_loads_with_its_structure_and_the_production_constants_have_not_moved():
    keys, kinds, texts, emb = M.load_index()
    assert len(keys) == 383 and emb.shape == (383, 768) and kinds.count("entry") == 2
    assert phrase.DEFAULT_MIN_SCORE == M.FLOOR == 0.80 and phrase.MAX_FACTS == 3 and abs(phrase.SECOND_FACT_MARGIN - 0.03) < 1e-9
    assert M.answering_rows(["gn487a_salon_exception"], keys, texts) >= {keys.index("gn487a_salon_exception")}, "the entry answers through its successor's served text"


def test_main_end_to_end_with_a_fake_encoder_writes_after_every_question_and_resumes(tmp_path, monkeypatch, capsys):
    keys, kinds, texts, emb = M.load_index()
    k = "paye_band_2_rate"
    qdir = tmp_path / "q"
    qdir.mkdir()
    (qdir / "q.json").write_text(json.dumps({"items": [{"id": "e1", "q": "swali la jaribio moja", "answering_keys": [k]}, {"id": "e2", "q": "swali la jaribio mbili", "answering_keys": []}]}), encoding="utf-8")
    calls = []
    monkeypatch.setattr(M, "embed_questions_factory", lambda: (lambda q: (calls.append(q), emb[keys.index(k)])[1]))     # the "encoder" returns the vector of one real row: that row is rank 1, score 1.0
    out = tmp_path / "out.json"
    assert M.main(["--questions", str(qdir), "--out", str(out)]) == 0
    art = json.loads(out.read_text(encoding="utf-8"))
    r1, r2 = art["results"]
    assert art["complete"] is True and r1["top4"][0]["key"] == k and r1["top4"][0]["score"] == 1.0 and r1["answering_selected"] is True
    assert r2["answering_selected"] is False and r2["distractor"] is not None and r2["distractor"]["key"] == k, "declared nothing answering: the rank-1 row is the distractor"
    n_first = len(calls)
    assert M.main(["--questions", str(qdir), "--out", str(out)]) == 0
    assert len(calls) == n_first, "a complete artifact with the same input hashes is carried forward, not re-encoded"
    assert "swali la jaribio" not in out.read_text(encoding="utf-8")
