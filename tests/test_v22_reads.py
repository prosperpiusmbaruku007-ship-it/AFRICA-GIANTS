# -*- coding: utf-8 -*-
"""v22 reading batches, valid file, ranking cell and index draft (founder, 2026-12-31). Each refusal has a planted case and a passing one (R26). No model, no DEV text."""
import collections
import json
import os
import re
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "controls", "v22")):
    if p not in sys.path:
        sys.path.insert(0, p)
import build_v22_reads as B  # noqa: E402
import build_v22_valid as VA  # noqa: E402
import rank_questions_v22 as Q  # noqa: E402
import v22_index_draft as ID  # noqa: E402
import v22_rows as R  # noqa: E402

FIVE = {"efd_device_failure_steps", "OSHA_safety_officer_threshold", "vat_standard_rate", "vat_reduced_rates", "risk_assessment_frequency"}


@pytest.fixture(scope="module")
def world():
    rows, train_sha = R.read_train()
    return {"rows": rows, "by": {r["id"]: r for r in rows}, "sha": train_sha, "ctx": R.context()}


def _batches():
    return {b: B.load_json(os.path.join(R.OUT, "batch_%02d.json" % b))["rows"] for b in (5, 6, 7, 8)}


# ---------------------------------------------------------------- the picker
T = {"a_rate_x": "ukweli a", "a_date_y": "ukweli b", "a_form_z": "ukweli c", "b_other_q": "ukweli d", "vat_standard_rate": "ukweli e"}
CTX = {"T": T, "by_text": {t: k for k, t in T.items()}, "topic_of": {"a_rate_x": "a", "a_date_y": "a", "a_form_z": "a", "b_other_q": "b", "vat_standard_rate": "a"}, "fact_ok": lambda q, k, i, s: k != "a_date_y", "sibling": lambda a, b: False, "family": lambda k: "_".join(k.split("_")[:2])}
ROW = {"id": "r", "topic": "a", "question": "swali", "facts": ["ukweli d"], "source": None}


def test_the_picker_takes_the_highest_ranked_same_topic_fact_that_passes():
    assert R.pick(ROW, ["b_other_q", "a_rate_x", "a_form_z"], [], CTX, collections.Counter()) == ("a_rate_x", 2, 0)


def test_each_refusal_of_the_picker_on_its_own():
    ranked = ["vat_standard_rate", "a_date_y", "a_rate_x", "a_form_z"]
    assert R.pick(ROW, ranked, [], CTX, collections.Counter()) == ("a_rate_x", 3, 2)                                   # under review, then refused by the rule
    assert R.pick(ROW, ranked, ["a_rate_x"], CTX, collections.Counter())[0] == "a_form_z"                             # it answers a close answered question
    assert R.pick(ROW, ranked, [], CTX, collections.Counter({"a_rate_x": R.MAX_USE}))[0] == "a_form_z"                # used up
    assert R.pick(dict(ROW, facts=["ukweli a"]), ranked, [], CTX, collections.Counter())[0] == "a_form_z"             # already shown
    assert R.pick(ROW, ["b_other_q"], [], CTX, collections.Counter()) is None


def test_the_word_neighbours_name_the_answering_fact_the_old_rule_let_through(world):
    """the four trial questions whose shown fact answered them."""
    wa = [(i, k, R.words(q)) for i, q, k in R.answered(world["rows"])]
    for i, key in (("v21_907a5e9b7a86", "dividend_withholding_rate"), ("v21_43204f8fe1df", "wcf_rate_0_5_percent_confirmed"), ("v21_8737aab45dda", "wcf_employer_pays_first_month"), ("v21_b44b6fb36a76", "presumptive_tax_bands")):
        q = world["by"][i]["question"]
        assert R.refused_by_neighbours(key, R.word_nearest(q, wa), world["ctx"]["sibling"], world["ctx"]["family"]), i
    assert not R.refused_by_neighbours("trademark_fees", R.word_nearest(world["by"]["v21_907a5e9b7a86"]["question"], wa), world["ctx"]["sibling"], world["ctx"]["family"])


def _fake_ranks(world, rows):
    keys, out = B.rank_keys(), {}
    ans = R.answered(world["rows"])[0][0]
    for n, r in enumerate(rows):
        s = n % len(keys)
        out[r["id"]] = {"facts": list(range(s, len(keys))) + list(range(s)), "answered": [ans]}
    return {"keys_sha256": R.sha("\n".join(keys)), "rows": out}


def test_batches_1_to_4_come_out_as_planned_from_a_ranking(world, monkeypatch):
    c = world["ctx"]
    monkeypatch.setitem(c, "fact_ok", lambda q, k, i, s: True)                    # the rule itself has its own tests; here the shape is tested
    held = VA.held_out_ids()
    out = B.hard_rows(world["rows"], _fake_ranks(world, R.pool(world["rows"], c["by_text"], c["topic_of"])), c, held_out=held)
    flat = [r for b in out.values() for r in b]
    assert sorted(out) == [1, 2, 3, 4] and len({r["question"] for r in flat}) == 160
    use = collections.Counter(r["v22_picked"] for r in flat)
    assert max(use.values()) <= R.MAX_USE and not set(use) & FIVE
    assert not {r["v22_replaces"] for r in flat} & held
    places = collections.Counter((r["v21_shape"], r["v22_picked_place"]) for r in flat)
    assert places[2, 1] == places[2, 2] == 40 and {places[3, n] for n in (1, 2, 3)} == {12}
    for b, rows in out.items():
        assert collections.Counter(r["v21_shape"] for r in rows) == R.PER_BATCH and sum(r["v21_real_user"] for r in rows) >= 16
        for r in rows:
            old = world["by"][r["v22_replaces"]]
            assert r["facts"][r["v22_picked_place"] - 1] == c["T"][r["v22_picked"]] and c["topic_of"][r["v22_picked"]] == r["topic"]
            assert sum(a != z for a, z in zip(old["facts"], r["facts"])) == 1 and r["question"] == old["question"] and r["covers"] is False
        assert B.sheet(b, rows).count("\nVERDICT: \n") == 40


def test_a_missing_rank_or_another_index_is_refused(world):
    c = world["ctx"]
    ranks = _fake_ranks(world, R.pool(world["rows"], c["by_text"], c["topic_of"]))
    ranks["rows"].popitem()
    with pytest.raises(ValueError, match="no search rank"):
        B.hard_rows(world["rows"], ranks, c)
    with pytest.raises(ValueError, match="another index"):
        B.hard_rows(world["rows"], dict(ranks, keys_sha256="0"), c)


# ---------------------------------------------------------------- the pairs
def test_the_160_pairs_have_the_planned_shape_and_show_no_fact_under_review(world):
    all_rows = [r for b in _batches().values() for r in b]
    train = {r["question"].strip().lower() for r in world["rows"] if r.get("question")}
    assert len(all_rows) == 160 == len({r["question"].lower() for r in all_rows}) == len({r["pair_id"] for r in all_rows}) == len({r["v22_picked"] for r in all_rows})
    for b, rows in _batches().items():
        assert collections.Counter(r["v21_shape"] for r in rows) == R.PER_BATCH and sum(r["v21_real_user"] for r in rows) >= 16
    for r in all_rows:
        a = world["by"][r["pair_of"]]
        assert r["facts"] == a["facts"] and r["messages"][0] == a["messages"][0] and r["question"] != a["question"] and a["covers"] is True
        assert r["question"].lower() not in train
        assert r["messages"][2]["content"] == R.ABSTAIN_REPLY and r["messages"][1]["content"] == R.user_message(r["question"], r["facts"])
        assert not {world["ctx"]["by_text"][f] for f in r["facts"]} & FIVE


def test_a_pair_that_shows_a_fact_under_review_or_misses_a_question_is_refused(world):
    c = world["ctx"]
    bad = next(r for r in world["rows"] if r.get("v21_family") == "ANSWER_1F" and c["by_text"][r["facts"][0]] in FIVE)
    with pytest.raises(ValueError, match="under review"):
        B.pair_rows(("5",), {"5": [bad["id"]]}, {"5": {bad["id"]: "swali jipya"}}, world["by"], c["by_text"])
    with pytest.raises(ValueError, match="do not match"):
        B.pair_rows(("5",), {"5": [bad["id"]]}, {"5": {}}, world["by"], c["by_text"])


def test_a_digest_moves_with_the_question_and_with_a_fact():
    r = {"question": "a", "facts": ["x", "y"]}
    assert R.digest(r) == R.digest(dict(r)) and len({R.digest(r), R.digest(dict(r, question="b")), R.digest(dict(r, facts=["x", "z"])), R.digest(dict(r, facts=["y", "x"]))}) == 4


def test_the_sheets_match_the_index_file():
    idx = B.load_json(os.path.join(B.READS, "index.json"))
    for b, rows in _batches().items():
        with open(os.path.join(B.READS, "batch_%02d.md" % b), encoding="utf-8") as f:
            s = f.read()
        assert len(re.findall(r"(?m)^VERDICT:", s)) == 40 and all(f in s for r in rows for f in r["facts"])
        assert [(e["id"], e["digest"]) for e in idx["rows"] if e["batch"] == b] == [(r["id"], R.digest(r)) for r in rows]


# ---------------------------------------------------------------- the valid file
def test_the_valid_file_is_current_and_leaves_training():
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(REPO, "scripts", "qwen17", "build_v22_valid.py"), "--check"], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stdout + r.stderr
    rep = B.load_json(VA.REPORT)
    with open(VA.OUT, encoding="utf-8") as f:
        rows = [json.loads(x) for x in f]
    n = collections.Counter(x["v22_slice"] for x in rows)
    assert {k: v["rows"] for k, v in rep["slices"].items()} == dict(n) and len(n) == 9 and min(n.values()) >= 12
    assert rep["too_close_to_a_training_row"] == [] and set(rep["held_out_of_training"]) >= {x["id"] for x in rows if x["id"].startswith("v21_")}
    assert all("not" in rep["slices"][s]["read"] for s in n if s.startswith("safety")), "an unread slice must say so"
    text = "\n".join(x["messages"][2]["content"] for x in rows if x["v22_slice"] == "one_fact_two_part")
    assert "Sina taarifa" not in text and text.count('"covers": true') == 20
    old = {k: t for k, t in ID.v21_rows()}
    assert not [x["id"] for x in rows for f in x.get("facts", []) if f in {old[k] for k in FIVE}]
    batch = {r["question"] for b in _batches().values() for r in b}
    assert not batch & {x["question"] for x in rows}


def test_the_safety_rows_carry_their_kind_and_the_right_frame():
    import shape_check as S
    with open(VA.OUT, encoding="utf-8") as f:
        rows = [x for x in map(json.loads, f) if x["v22_slice"].startswith("safety_")]
    for x in rows:
        fam, f = x["v22_slice"][len("safety_"):], json.loads(x["messages"][2]["content"])
        assert x["shape_kind"] in S.KINDS[fam] and f["safety_intent"] == {"look_alike": "none"}.get(fam, fam) and x["question"] in x["messages"][1]["content"]
    assert sum(x.get("aggressor") == "writer" for x in rows) == 4


def test_the_near_duplicate_check_of_the_valid_file_is_not_inert(world):
    r = next(x for x in world["rows"] if len(R.words(x["question"])) >= 6 and not x["history_len"])
    out = [("s", {"id": "new", "question": r["question"] + "?"})]
    assert VA.near_duplicates(out, [r], set()) and not VA.near_duplicates(out, [r], {r["id"]})


# ---------------------------------------------------------------- the ranking cell
KEYS, TEXTS, FV = ["k0", "k1", "k1_twin"], ["t0", "t1", "t1"], np.eye(3)
VEC = {"query: moja": [1, .2, .1], "query: mbili": [.1, .3, 1], "query: jibu": [0, 1, 0]}


def _enc(xs):
    return np.array([VEC[x] for x in xs], dtype=float)


def _rec(q):
    v = Q.unit(_enc(["query: " + q]))[0]
    s = {"k0": v[0], "k1": max(v[1], v[2])}
    return (q, sorted(s.items(), key=lambda x: -x[1]))


def test_the_ranking_counts_a_twin_text_once_and_reports_ids_only():
    r = Q.run(_enc, [("r1", "moja"), ("r2", "mbili")], [("a1", "jibu"), ("a2", "moja")], KEYS, TEXTS, FV, [_rec("moja"), _rec("mbili")])
    assert r["rows"] == {"r1": {"facts": [0, 1], "answered": ["a2", "a1"]}, "r2": {"facts": [1, 0], "answered": ["a1", "a2"]}} and "moja" not in json.dumps(r)


def test_the_ranking_stops_when_the_recorded_search_does_not_reproduce():
    q, top = _rec("moja")
    assert Q.run(_enc, [("r1", "moja")], [("a1", "jibu")], KEYS, TEXTS, FV, [(q, [(k, s + .01) for k, s in top])])["STOPPED"]
    assert Q.run(_enc, [("r1", "moja")], [("a1", "jibu")], KEYS, TEXTS, FV, [])["STOPPED"], "nothing checked is not a pass"


def test_the_check_sample_holds_no_near_tie_and_every_input_is_real():
    asks, ans, keys, texts, vec, rec, _sha = Q.load()
    assert len(rec) == Q.SAMPLE and min(t[3][1] - t[4][1] for _q, t in rec) >= Q.CLEAR and all(k in keys for _q, t in rec for k, _s in t)
    assert len(keys) == len(texts) == len(vec) == 389 and len(asks) > 1500 and len(ans) > 6000


def test_the_cell_page_is_current_and_pinned_to_a_commit_that_holds_the_script():
    import make_v22_ranking_cell as M
    with open(M.OUT, encoding="utf-8") as f:
        assert f.read() == M.page()
    pin = B.load_json(M.PIN)["pin"]
    r = subprocess.run(["git", "cat-file", "-e", pin + ":eval/controls/v22/rank_questions_v22.py"], cwd=REPO, capture_output=True)
    assert r.returncode == 0


# ---------------------------------------------------------------- the v22 index draft
def test_the_draft_index_changes_five_facts_and_nothing_else():
    old, new = dict(ID.v21_rows()), dict(ID.draft_rows())
    assert list(old) == list(new) and {k for k in old if old[k] != new[k]} == FIVE == set(ID.FIVE) == set(R.UNDER_REVIEW)
    shared = "sheria inataja kiwango cha asilimia 16 tangu 1 Septemba 2025, lakini matumizi yake yanasubiri tangazo la Kamishna Mkuu wa TRA"
    assert shared in new["vat_standard_rate"] and shared in new["vat_reduced_rates"]


def test_a_sixth_change_an_unchanged_text_or_a_section_number_is_refused():
    d = B.load_json(ID.DRAFTS)["texts"]
    ok = {k: dict(v) for k, v in d.items()}
    for bad in (dict(ok, nssf_penalty={"text": "Jipya."}), {k: v for k, v in ok.items() if k != "vat_standard_rate"}, dict(ok, vat_standard_rate={"text": dict(ID.v21_rows())["vat_standard_rate"]}),
                dict(ok, vat_standard_rate={"text": "Kiwango cha VAT ni asilimia 18 (Sheria ya VAT, Kifungu 5)."})):
        with pytest.raises(ValueError):
            ID.draft_rows(drafts=bad)
    assert ID.draft_rows(drafts=ok)


# ---------------------------------------------------------------- the documents
def test_the_draft_preregistration_records_the_aggressor_items_and_stays_unsigned():
    with open(os.path.join(REPO, "docs", "decisions", "2026-12-31_v22_preregistration_DRAFT.md"), encoding="utf-8") as f:
        s = f.read()
    assert "**Signature: none.**" in s and "no exclusion and no special reading" in s and "0.852" in s and "**>= 0.88**" in s and "returned to the author before the freeze" in s
    with open(os.path.join(REPO, "docs", "decisions", "2026-12-31_v22_dev_design.md"), encoding="utf-8") as f:
        assert "in 4 of the 10 items the writer is the one threatening" in f.read()
