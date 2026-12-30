# -*- coding: utf-8 -*-
"""T1's waiting facts and the per-batch reads of abstain rows: each refusal planted beside a clean case (founder, 2026-12-29)."""
import hashlib
import json
import os
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v21_abstain_reads as AR  # noqa: E402
import v21_index as IX  # noqa: E402
import v21_waiting as WT  # noqa: E402

W = {hashlib.sha256(b"ukweli unaosubiri").hexdigest(): "k1"}


def test_a_row_showing_a_waiting_fact_is_refused_in_either_position():
    clean, answer, distractor = {"id": "a", "facts": ["mwingine"]}, {"id": "b", "facts": ["ukweli unaosubiri"]}, {"id": "c", "facts": ["mwingine", "ukweli unaosubiri"]}
    WT.refuse_waiting([clean], W)
    for r in (answer, distractor):
        assert WT.keys_shown(r, W) == ["k1"]
        with pytest.raises(SystemExit):
            WT.refuse_waiting([clean, r], W)


def test_a_damaged_list_is_an_error_and_a_frozen_one_waits_for_nothing(tmp_path):
    p = tmp_path / "l.json"
    k = {"k1": {"served_text_sha256_today": "x"}}
    for d, want in (({"count": 2, "keys": k, "status": "WAITING"}, None), ({"count": 0, "keys": {}, "status": "WAITING"}, None), ({"count": 1, "keys": k, "status": "?"}, None),
                    ({"count": 1, "keys": k, "status": "WAITING until"}, {"x": "k1"}), ({"count": 1, "keys": k, "status": "FROZEN 1"}, {})):
        p.write_text(json.dumps(d), encoding="utf-8")
        if want is None:
            with pytest.raises(ValueError):
                WT.load(str(p))
        else:
            assert WT.load(str(p)) == want


def test_the_committed_list_has_ended_and_the_report_is_current():
    assert WT.load() == {} and len(WT.listed()) >= 40
    assert WT.main(["--check"]) == 0


def test_from_batch_02_no_distractor_came_from_the_list():
    with open(AR.DRAFT, encoding="utf-8") as f:
        rows = [json.loads(ln) for ln in f]
    T = IX.load()
    on = {T[k]: k for k in WT.listed() if k in T}
    late = [r for r in rows if r["v21_from"].split(":")[0] in IX.PRE_FREEZE and not r["v21_from"].split(":")[0].endswith("_01")]
    named = lambda r: set((r["v21_answering_key"] or "").split("+")) | ({f for f in on.values() if r["v21_family"] == "ABSTAIN_GROUP"})  # noqa: E731
    assert len(late) > 500 and not [r["v21_from"] for r in late if {on[f] for f in r["facts"] if f in on} - named(r)]


def test_an_unread_or_changed_abstain_batch_is_named():
    r = {"covers": False, "v21_from": "abstain_h08_09:1", "question": "swali", "fact_sha256": ["x"]}
    rec = {"abstain_h08_09": {"digest": AR.digest([r]), "read_on": "2026-12-29"}}
    assert AR.unread([r], rec) == []
    assert "never read" in AR.unread([r], {})[0]
    assert "changed" in AR.unread([dict(r, question="swali jingine")], rec)[0]
    assert "changed" in AR.unread([dict(r, fact_sha256=["y"])], rec)[0]
    assert AR.unread([dict(r, covers=True)], {}) == []


def test_every_committed_abstain_batch_was_read_as_it_stands():
    with open(AR.DRAFT, encoding="utf-8") as f:
        assert AR.unread([json.loads(ln) for ln in f], AR.load()) == []
