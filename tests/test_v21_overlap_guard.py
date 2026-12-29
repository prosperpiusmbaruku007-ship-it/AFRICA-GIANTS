# -*- coding: utf-8 -*-
"""The DEV guard: fires on a planted copy, passes a clean question, and never lets a DEV word out (stdout, stderr, the hits file). The tests use invented DEV files only."""
import json
import os
import re
import subprocess
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
Q = os.path.join(REPO, "scripts", "qwen17")
sys.path.insert(0, Q)
sys.path.insert(0, REPO)
import v21_overlap_guard as O  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

ITEMS = {"dv_1": "zebra saba wanalipa ushuru gani wakivuka daraja la mto usiku wa manane", "dv_2": "punda milia anaruhusiwa kuingia sokoni?"}


def test_a_near_copy_and_a_shared_run_are_hits_and_a_clean_question_is_not():
    h = O.hits(["Punda milia anaruhusiwa kuingia sokoni", "nauliza hivi, zebra saba wanalipa ushuru gani wakivuka daraja la bandia lililojengwa mwaka jana pembeni", "SDL inalipwa lini?"], ITEMS)
    assert sorted((x["dev_id"], x["run8"]) for x in h) == [("dv_1", True), ("dv_2", False)]
    assert {x["question_sha"] for x in h} == {V.qsha("punda milia anaruhusiwa kuingia sokoni"), V.qsha("nauliza hivi zebra saba wanalipa ushuru gani wakivuka daraja la bandia lililojengwa mwaka jana pembeni")}
    assert next(x for x in h if x["dev_id"] == "dv_2")["jaccard"] == 1.0


def test_the_report_holds_ids_scores_and_hashes_only():
    rep = json.dumps(O.report(ITEMS, {"x": {"path": "p", "items": 2, "sha256": "0", "from": "checkout"}}, list(ITEMS.values())))
    assert len(json.loads(rep)["hits"]) == 2
    for w in ("zebra", "punda", "daraja", "sokoni", "manane"):
        assert w not in rep
    for h in json.loads(rep)["hits"]:
        assert set(h) == {"question_sha", "dev_id", "jaccard", "run8"} and re.fullmatch(r"[0-9a-f]{16}", h["question_sha"])


def test_a_missing_or_broken_dev_is_never_a_pass_and_never_quoted(tmp_path):
    f = {"new_dev": "a.json"}
    with pytest.raises(O.DevUnavailable):
        O.read_dev(str(tmp_path), f, ())
    (tmp_path / "a.json").write_text('{"items": []}', encoding="utf-8")
    with pytest.raises(O.DevUnavailable):
        O.read_dev(str(tmp_path), f, ())
    (tmp_path / "a.json").write_text(json.dumps({"items": [{"item_id": "dv_2", "question": ITEMS["dv_2"]}]}), encoding="utf-8")
    assert O.read_dev(str(tmp_path), f, ())[0] == {"dv_2": ITEMS["dv_2"]}                                  # POSITIVE CONTROL
    (tmp_path / "a.json").write_text('{"items": [zebra', encoding="utf-8")
    code = "import sys; sys.path[:0] = %r; import v21_overlap_guard as O; r = O.read_dev; O.read_dev = lambda: r(%r, %r, ()); sys.exit(O.main([]))" % ([Q, REPO], str(tmp_path), f)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 2 and "not a pass" in r.stdout and "zebra" not in r.stdout + r.stderr


def test_only_the_waiting_set_may_be_empty_and_only_when_its_file_says_so(tmp_path):
    f = {"new_dev": "a.json", "new_dev_waiting": "w.json"}
    put = lambda n, d: (tmp_path / n).write_text(json.dumps(d), encoding="utf-8")  # noqa: E731
    main_set, none = {"items": [{"item_id": "dv_1", "question": "swali"}]}, {"items": [], "status": "none: built at the index freeze"}
    put("a.json", main_set), put("w.json", none)
    assert O.read_dev(str(tmp_path), f, ())[1]["new_dev_waiting"]["items"] == 0
    for a, w in ((main_set, {"items": []}), (main_set, {"items": [], "status": "WAITING"}), (main_set, {"items": [{}], "status": "none: x"}), (none, none)):
        put("a.json", a), put("w.json", w)
        with pytest.raises(O.DevUnavailable):
            O.read_dev(str(tmp_path), f, ())


def test_the_committed_hits_are_current_and_a_changed_source_refuses(tmp_path):
    h = V.load_hits()
    with open(V.HITS, encoding="utf-8") as f:
        rep = json.load(f)
    assert len(h) == len(rep["hits"]) and rep["questions_checked"] > 14000 and set(rep["dev"]) == set(O.DEV_FILES)
    pins = dict(V.source_pins())
    pins["docs/v21_renewed_replies.json"] = "0" * 64
    with pytest.raises(SystemExit):
        V.load_hits(pins=pins)


def test_no_part_or_draft_holds_a_question_the_guard_named():
    h, n = V.load_hits(), 0
    for d, _s, files in os.walk(os.path.join(REPO, "datasets", "v21_parts")):
        for x in files:
            if x.endswith(".jsonl"):
                with open(os.path.join(d, x), encoding="utf-8") as f:
                    for ln in f:
                        n += 1
                        assert V.qsha(json.loads(ln)["question"]) not in h
    assert n > 6000


def test_only_the_guard_reads_dev_and_no_builder_imports_it():
    for f in os.listdir(Q):
        if f.endswith(".py") and (f.startswith(("build_v21", "v21_new", "v21_reserve"))):
            with open(os.path.join(Q, f), encoding="utf-8") as s:
                assert not re.search(r"^\s*(?:import|from)\s+v21_overlap_guard", s.read(), re.M), f


def test_the_guard_checks_the_authored_questions_of_both_builders():
    import v21_new_rows as W
    import v21_new_writer as WW
    got = set(O.row_questions())
    assert {b[7] for b in W.read_batches()} <= got and {b["question"] for b in WW.read_batches()} <= got
