# -*- coding: utf-8 -*-
"""The v22 DEV freeze on invented items in an invented git repository."""
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import v22_dev_freeze as D  # noqa: E402


def item(i, q="siri ya swali"):
    return json.dumps({"item_id": i, "block": "w1", "question": q + " " + i}) + "\n"


def repo_with(tmp_path, files):
    r = str(tmp_path / "src")
    os.makedirs(os.path.join(r, "eval", "dev_v22"))
    for n, s in files.items():
        with open(os.path.join(r, "eval", "dev_v22", n), "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    git = lambda *a: subprocess.run(["git", "-C", r, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)  # noqa: E731
    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "-m", "x")
    return r


GOOD = {"README.md": "text", "w1.jsonl": item("a") + item("b"), "s1.jsonl": item("c")}


def test_it_freezes_every_file_and_builds_one_combined_file(tmp_path, capsys):
    r, out = repo_with(tmp_path, GOOD), str(tmp_path / "out")
    rec = D.freeze("HEAD", r, out)
    assert len(rec["commit"]) == 40 and rec["by_file"] == {"s1.jsonl": 1, "w1.jsonl": 2} and rec["items"] == 3
    assert set(rec["files"]) == {"eval/dev_v22/" + n for n in (*GOOD, D.COMBINED)}
    with open(os.path.join(out, "eval", "dev_v22", D.COMBINED), encoding="utf-8") as f:
        assert [x["item_id"] for x in json.load(f)["items"]] == ["c", "a", "b"]
    assert D.problem(out) == "" and "siri" not in json.dumps(rec) + capsys.readouterr().out
    with pytest.raises(SystemExit, match="already frozen"):
        D.freeze("HEAD", r, out)


@pytest.mark.parametrize("name, text", [("w1.jsonl", item("a")), ("new.jsonl", item("z")), ("README.md", "other"), (D.COMBINED, "{}")])
def test_any_later_change_is_seen(tmp_path, name, text):
    out = str(tmp_path / "out")
    D.freeze("HEAD", repo_with(tmp_path, GOOD), out)
    with open(os.path.join(out, "eval", "dev_v22", name), "w", encoding="utf-8") as f:
        f.write(text)
    assert name in D.problem(out)


def test_a_combined_file_that_is_not_the_blocks_is_seen_even_with_its_own_hash(tmp_path):
    out = str(tmp_path / "out")
    D.freeze("HEAD", repo_with(tmp_path, GOOD), out)
    d = os.path.join(out, "eval", "dev_v22")
    with open(os.path.join(d, D.COMBINED), "wb") as f:
        f.write(b"{}")
    with open(os.path.join(d, D.FROZEN), encoding="utf-8") as f:
        rec = json.load(f)
    rec["files"]["eval/dev_v22/" + D.COMBINED] = D._sha(b"{}")
    with open(os.path.join(d, D.FROZEN), "w", encoding="utf-8") as f:
        json.dump(rec, f)
    assert "not the block files" in D.problem(out)


@pytest.mark.parametrize("change, why", [({"s1.jsonl": item("a")}, "ids used twice"), ({"s1.jsonl": '{"siri": '}, "s1.jsonl"), ({"s1.jsonl": '{"item_id": "c", "question": ""}'}, "s1.jsonl"), ({"s1.jsonl": ""}, "s1.jsonl"), ({D.FROZEN: "{}"}, "already holds")])
def test_it_refuses_a_bad_set_without_quoting_it(tmp_path, change, why):
    with pytest.raises(SystemExit, match=why) as e:
        D.freeze("HEAD", repo_with(tmp_path, dict(GOOD, **change)), str(tmp_path / "out"))
    assert "siri" not in str(e.value) and not os.path.exists(str(tmp_path / "out" / "eval"))


def test_a_file_that_is_not_in_the_commit_stops_it(tmp_path):
    d = tmp_path / "out" / "eval" / "dev_v22"
    d.mkdir(parents=True)
    (d / "old.jsonl").write_text(item("q"))
    with pytest.raises(SystemExit, match="old.jsonl"):
        D.freeze("HEAD", repo_with(tmp_path, GOOD), str(tmp_path / "out"))


def test_a_calculation_item_an_engine_answers_goes_back_to_the_author(tmp_path):
    """founder, 2026-12-31: before the freeze. Only W3 is asked; the same question elsewhere, and a calculation the writer does, both pass."""
    rent = {"item_id": "x1", "block": "w3", "question": "Nalipa pango la ofisi TZS 500,000 kwa mwezi, kodi ya zuio ya pango ni kiasi gani?"}
    vat = {"item_id": "x2", "block": "w3", "question": "Bei ya bidhaa ni TZS 200,000 kabla ya VAT, jumla na VAT ni kiasi gani?"}
    assert D.engine_answers([rent, vat, dict(rent, item_id="x3", block="w1")]) == ["x1"]
    with pytest.raises(SystemExit, match="back to the author.*x1") as e:
        D.freeze("HEAD", repo_with(tmp_path, dict(GOOD, **{"w3.jsonl": json.dumps(rent) + "\n"})), str(tmp_path / "out"))
    assert "pango" not in str(e.value) and not os.path.exists(str(tmp_path / "out"))


def test_the_frozen_set_is_intact_and_the_report_only_list_belongs_to_it():
    assert D.problem() == ""
    with open(os.path.join(REPO, *D.ENGINE_ITEMS.split("/")), encoding="utf-8") as f:
        doc = json.load(f)
    d = os.path.join(REPO, "eval", "dev_v22")
    with open(os.path.join(d, D.FROZEN), "rb") as f:
        assert doc["dev_frozen_sha256"] == D._sha(f.read())
    with open(os.path.join(d, D.COMBINED), encoding="utf-8") as f:
        block = {x["item_id"]: x["block"] for x in json.load(f)["items"]}
    assert doc["n"] == len(set(doc["ids"])) and "w3" not in {block[i] for i in doc["ids"]}
