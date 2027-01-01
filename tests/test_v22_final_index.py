# -*- coding: utf-8 -*-
"""The final v22 index, the sheets that follow it, and the removal of the easy refusals (founder, 2027-01-01)."""
import collections
import json
import os
import re
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v22_reads as B  # noqa: E402
import build_v22_rereads as RR  # noqa: E402
import shape_check as SC  # noqa: E402
import v22_easy_abstains as EA  # noqa: E402
import v22_extra as X  # noqa: E402
import v22_index_draft as ID  # noqa: E402
import v22_index_final as FI  # noqa: E402
import v22_index_revisions as RV  # noqa: E402
import v22_rows as R  # noqa: E402

OSHA = "OSHA_safety_officer_threshold"


# ---- the index
def test_the_final_index_is_v21_with_four_new_texts():
    (k, t), old, rev = FI.load_frozen(), dict(ID.v21_rows()), dict(zip(*RV.texts()))
    assert k == list(old) and {x for x, y in zip(k, t) if y != old[x]} == set(FI.NEW) and all(dict(zip(k, t))[x] == rev[x] for x in FI.NEW)
    assert dict(zip(k, t))[OSHA] == old[OSHA] and FI.main(["--check"]) == 0


def test_a_moved_text_is_refused(tmp_path):
    d = ID._json(FI.FINAL)
    d["rows"][3]["text"] += "."
    p = tmp_path / "x.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    with pytest.raises(ValueError):
        FI.load_frozen(str(p))


def test_the_vectors_file_must_be_the_relayed_one(tmp_path, monkeypatch):
    assert "not in the repo" in FI.vectors_problem(str(tmp_path / "none.json"))
    import hashlib
    want = dict(FI.passages())
    d = {"kept": ["efd_device_failure_steps", "risk_assessment_frequency", "vat_standard_rate"], "keeps_v21_text": [OSHA]}
    d["passage_sha256"] = {k: ID.sha(want[k]) for k in d["kept"]}
    p = tmp_path / "v.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    assert "not the file" in FI.vectors_problem(str(p))
    for body, ok in ((d, True), ({**d, "keeps_v21_text": []}, False), ({**d, "passage_sha256": {**d["passage_sha256"], "vat_standard_rate": "x"}}, False)):
        p.write_text(json.dumps(body), encoding="utf-8")
        monkeypatch.setattr(FI, "VECTORS_SHA", hashlib.sha256(p.read_bytes()).hexdigest())
        assert (FI.vectors_problem(str(p)) is None) == ok


# ---- the sheets
def test_the_rows_that_show_only_the_osha_fact_are_v21_rows_again():
    again = {r["v22_from"] for r in B.load_json(RR.ROWS)["rows"]}
    gone = B.load_json(RR.EARLIER)["superseded"]
    back = {e["from"] for e in gone if e["changed"] == [OSHA]}
    assert len(gone) == 152 and len(back) == 33 and not back & again and {e["from"] for e in gone} - back <= again
    with open(os.path.join(B.READS, "osha_back_to_v21.md"), encoding="utf-8") as f:
        assert back <= set(re.findall(r"v21_\w{12}", f.read()))
    text = dict(ID.v21_rows())[OSHA]
    rows = {r["id"]: r for r in R.read_train()[0]}
    assert all(text in rows[i]["facts"] for i in back)


def test_only_cards_that_changed_are_read_again():
    stay, idx = B.load_json(RR.EARLIER)["stay"], B.load_json(RR.INDEX)["rows"]
    assert {e["id"]: e["sheet"] for e in idx if e["sheet"] < RR.NEW_FROM} == stay and len(stay) == 98
    assert all(set(e["changed"]) & {"vat_standard_rate"} or e["from"] == "v21_d3846cbf9783" for e in idx if e["sheet"] >= RR.NEW_FROM)


CARD = "# s\n\nSIGNED: %s\n\n### 1. `v22_a`\n\nx\n\nVERDICT: %s\n\n### 2. `v22_b`\n\ny\n\nVERDICT: %s\n"


def test_a_verdict_follows_its_card_and_a_changed_card_takes_the_signature_away():
    have, new = CARD % ("founder", "ok (a)", "ok (a)"), CARD % ("", "", "")
    assert B.carry(new, have, {"v22_a", "v22_b"}) == have
    assert B.carry(new, have, {"v22_a"}) == CARD % ("", "ok (a)", "")
    assert B.carry(new.replace("v22_b", "v22_c"), have, {"v22_a"}) == (CARD % ("", "ok (a)", "")).replace("v22_b", "v22_c")


def test_a_read_card_that_vanished_stops_the_build():
    with pytest.raises(ValueError, match="was read"):
        RR.sheets([{"id": "a", "v22_group": "b"}], {"a": 1, "z": 2})


# ---- the easy refusals
def _rows(n, k=1, **w):
    return [dict({"id": "%s%d_%03d" % (w.get("pattern", "P") or "new", k, i), "pattern": "P", "topic": "t", "k": k, "same": False, "on_topic": False, "pair": False, "easy": True, "overlap": i / 1000}, **w) for i in range(n)]


def test_the_lowest_overlap_leaves_first_and_only_as_many_as_needed():
    rows = _rows(100) + _rows(41, pattern=None, same=True, easy=False)
    gone, sizes = EA.choose(rows, {"P": 100})
    assert sizes == {1: [41, 41]} and gone == ["P1_%03d" % i for i in range(41)]


def test_a_row_with_an_on_topic_fact_a_pair_or_a_new_row_never_leaves():
    rows = _rows(30, easy=False) + _rows(30, pattern="Q", pair=True) + _rows(30, pattern=None) + _rows(10, pattern="S", same=True, easy=False)
    assert EA.choose(rows, {"P": 30, "Q": 30, "S": 10})[0] == []


def test_each_guardrail_stops_the_removal():
    same = _rows(10, pattern=None, same=True, easy=False, topic="other")
    gone, sizes = EA.choose(_rows(100) + same, {"P": 150})                                 # 50 are gone already: 25 more is half of 150
    assert len(gone) == 25 and sizes[1][0] > 25
    gone, _ = EA.choose(_rows(100) + same, {"P": 1000})                                    # already past half: nothing leaves
    assert gone == []
    gone, _ = EA.choose(_rows(50) + _rows(50, pattern="Q") + same, {"P": 50, "Q": 50})
    assert len(gone) == 40                                                                 # the topic keeps 60 of 100


def test_the_committed_report_is_current_and_says_whether_rows_left():
    got = EA.outputs()
    for p, t in got.items():
        with open(p, encoding="utf-8") as f:
            assert f.read() == t, p
    assert (EA.OUT in got) == os.path.exists(EA.OUT) == ("STOPPED" not in got[EA.REPORT])


def test_the_removal_breaks_no_guardrail_and_clears_the_check():
    rows, counts = EA.table()[:2]
    at, every = {r["id"]: r for r in rows}, collections.Counter(r["topic"] for r in rows)
    left = collections.Counter(r["pattern"] for r in rows if r["pattern"])
    gone, _s = EA.choose(rows, counts)
    p, t = collections.Counter(at[i]["pattern"] for i in gone), collections.Counter(at[i]["topic"] for i in gone)
    assert all(2 * (left[x] - p[x]) >= counts[x] for x in counts) and all(every[x] - t[x] >= 0.6 * every[x] for x in every)
    assert gone and all(at[i]["easy"] and not at[i]["on_topic"] for i in gone)
    assert not X.shapes_report()["flags"]


def test_the_check_knows_the_topic_of_every_final_text():
    final = SC.final_index_topics()
    changed = [t for k, t in zip(*FI.load_frozen()) if k in ("vat_standard_rate", "vat_reduced_rates")]
    assert len(final) >= 380 and [final[t] for t in changed] == ["vat", "vat"]
