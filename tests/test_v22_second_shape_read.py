# -*- coding: utf-8 -*-
"""The sheet of the 40 second-shape refusals for the DEV reviewer session, and how its marks come back. No assert shows a DEV text."""
import io
import json
import os
import shutil
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v22_second_shape_read as R  # noqa: E402


@pytest.fixture
def repo(tmp_path):
    for f in (R.FACTS, R.LATE, "scripts/v22_index_final.json", "eval/dev_v22/dev_v22_items.json"):
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(os.path.join(REPO, f), tmp_path / f)
    (tmp_path / "eval" / "results").mkdir()
    p = R._json(str(tmp_path), R.LATE)
    p["dev_pins"]["second_shape_sha256"] = ""
    R.write(str(tmp_path / R.LATE), p)
    return str(tmp_path)


def marks(**w):
    return "\n".join("%s %s" % (i, w.get(i, "NONE")) for i, _q, _f in R.refusals())


def test_the_sheet_holds_all_40_with_three_facts_and_nothing_that_leads_the_reader():
    rows = R.refusals()
    with io.open(os.path.join(REPO, R.SHEET), encoding="utf-8") as f:
        page = f.read()
    same = page == R.sheet()
    assert same and len(rows) == 40 and all(len(f) == 3 for _i, _q, f in rows)
    why = [i["why_not_answered"] for i in R._json(REPO, "eval/dev_v22/dev_v22_items.json")["items"] if i["item_id"] in {r[0] for r in rows}]
    assert sum(bool(w) and w in page for w in why) == 0, "the author's reason is not shown"


def test_the_facts_file_is_the_founders():
    assert R.sha(os.path.join(REPO, R.FACTS)) == "14ec046bcacb163495708f94ce15585e8b7272229db37d875c7611b8c666be30"


def test_forty_times_none_pins_the_file_and_one_other_mark_does_not(repo):
    first = R.refusals()[0][0]
    assert R.record(marks(**{first: "ANSWERS 2 - a reason"}), repo) == {first: "ANSWERS 2"} and R._json(repo, R.LATE)["dev_pins"]["second_shape_sha256"] == ""
    assert "a reason" not in json.dumps(R._json(repo, R.READ))
    assert R.record(marks(), repo) == {} and R._json(repo, R.LATE)["dev_pins"]["second_shape_sha256"] == R.sha(os.path.join(repo, R.FACTS))


@pytest.mark.parametrize("text", [lambda m: m[:m.rindex("\n")], lambda m: m + "\n" + m.splitlines()[0], lambda m: m + "\ndv22_ss_900 NONE", lambda m: m.replace("NONE", "OK", 1), lambda m: m.replace("NONE", "ANSWERS 4", 1)])
def test_a_missing_doubled_unknown_or_unreadable_mark_is_refused(repo, text):
    with pytest.raises(SystemExit, match="REFUSED"):
        R.record(text(marks()), repo)
