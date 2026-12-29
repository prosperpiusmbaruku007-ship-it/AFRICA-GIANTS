# -*- coding: utf-8 -*-
"""The review sheet of the V replay: built from the committed result, complete, with every verdict still the founder's to write, and never overwritten once one is written."""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "eval", "controls", "v21_phase1")
for _p in (REPO, os.path.join(REPO, "scripts"), D):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v_reading as B                                                     # noqa: E402


def _doc():
    return open(B.OUT, encoding="utf-8").read()


def test_the_sheet_is_what_the_result_and_the_notes_give_until_a_verdict_is_written():
    doc = _doc()
    if not B.has_verdicts(doc):
        assert doc == B.render()


def test_every_row_is_there():
    b = json.load(open(os.path.join(D, "retrieval_replay_v21.json"), encoding="utf-8"))["arms"]["V"]["b"]
    doc = _doc()
    assert len(b["rank1_changed"]) == 18 and all("### %s\n" % i in doc for i in b["rank1_changed"])
    table = [x for x in doc.split("## D.")[1].splitlines() if x.startswith("| ")][1:]
    assert len(table) == len(b["lost_other_to_read"]) == 52
    assert doc.count("- **Verdict:**") == 19                                    # 18 rank-1 changes and the VA loss


def test_new_facts_above_a_target_are_the_rank_difference():
    from replay_retrieval_v21 import RECORDED, _read
    rows = {t["id"]: t for t in B.target_rows(_read(os.path.join(D, "retrieval_replay_v21.json")), _read(RECORDED)["rows"], 383)}
    assert len(rows) == 14 and rows["eval_029"]["new_above"] == 3 and rows["eval_003"]["new_above"] == 0
    for t in rows.values():
        if t["baseline"]:
            assert len(t["above"]) + t["unnamed_old"] == t["baseline"] - 1 and t["new_above"] >= 0


def test_a_written_verdict_is_seen_and_blocks_regeneration(tmp_path, monkeypatch):
    doc = B.render()
    assert not B.has_verdicts(doc)
    one = doc.replace("- **Verdict:** ", "- **Verdict:** agree", 1)
    row = next(x for x in doc.splitlines() if x.endswith("|  |") and "HARMLESS" in x)
    two = doc.replace(row, row[:-3] + "| agree |", 1)
    for d in (one, two):
        assert B.has_verdicts(d)
        p = tmp_path / "s.md"
        p.write_text(d, encoding="utf-8")
        monkeypatch.setattr(B, "OUT", str(p))
        monkeypatch.setattr(B, "REPO", REPO)
        assert B.main() == 1 and p.read_text(encoding="utf-8") == d
