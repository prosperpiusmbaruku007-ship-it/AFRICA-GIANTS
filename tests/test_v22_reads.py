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
import v22_index_final as FI  # noqa: E402
import build_v22_rereads as RR  # noqa: E402
import v22_pair_shares as SH  # noqa: E402
import v22_rows as R  # noqa: E402
import v22_verdicts as V  # noqa: E402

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
    assert R.pick(ROW, ["b_other_q", "a_rate_x", "a_form_z"], [], CTX, collections.Counter()) == ("a_rate_x", 2, {})


def test_each_refusal_of_the_picker_on_its_own():
    ranked = ["vat_standard_rate", "a_date_y", "a_rate_x", "a_form_z"]
    assert R.pick(ROW, ranked, [], CTX, collections.Counter()) == ("a_rate_x", 3, {"under_review": 1, "word_rule": 1})                                   # under review, then refused by the rule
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


def test_a_figure_keeps_its_unit_and_a_notice_number_is_not_one():
    f = R.figures("GN 605A: 3.5% kwa wafanyakazi 10, TZS 11,000,000, tangu 1 Januari 2026 na mfanyakazi wa kwanza")
    assert f == {("asilimia", "3.5"), ("wafanyakazi", "10"), ("n", "11000000"), ("januari", "1"), ("mfanyakazi", "kwanza")}
    assert not R.figures("siku 10") & R.figures("asilimia 10")


@pytest.mark.parametrize("question,key,answers", [("kiwango cha SDL", "sdl_calculation_example", "sdl_rate"), ("mashine ya risiti inanihusu", "efd_not_every_business", "efd_threshold_tzs_11m"), ("kima kipya kimeanza lini", "gn605a_issuer", "gn605a_effective_date"),
                                                  ("nafungwa muda gani", "gn487a_msaidizi_definition", "penalty_imprisonment_tanzanian_citizen"), ("watu wangapi ndipo WCF", "osha_vs_wcf_roles", "wcf_threshold_no_minimum")])
def test_a_fact_that_states_the_answer_in_passing_is_refused(world, question, key, answers):
    """five of the eleven the assistant found in the first 160 picks; the older rules let each one through."""
    c = dict(world["ctx"], fact_ok=lambda *a: True)
    assert R.refusal({"question": question}, key, [answers], c, collections.Counter()) == "states_the_same_figure"
    assert R.refusal({"question": question}, key, ["trademark_fees"], c, collections.Counter()) is None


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
    out = B.hard_rows(world["rows"], _fake_ranks(world, R.pool(world["rows"], c["by_text"], c["topic_of"])), c, held_out=held, later=False)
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
    for b, rows in {**_hard(), **_batches()}.items():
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
    batch = {r["question"] for b in _batches().values() for r in b} | {r["question"] for b in _hard().values() for r in b}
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


def _v21_final():
    old = B.load_json(os.path.join(REPO, "scripts", "v21_index_frozen.json"))["rows"]
    return [(r["key"], r["text"], r["text"]) for r in old], old


def test_the_v22_index_is_frozen_with_five_changes_and_says_what_is_pending(tmp_path):
    d, old = B.load_json(ID.FROZEN), B.load_json(os.path.join(REPO, "scripts", "v21_index_frozen.json"))
    keys, texts = ID.load_frozen()
    assert keys == [r["key"] for r in old["rows"]] and dict(zip(keys, texts)) == dict(ID.draft_rows())
    assert {r["key"] for r, o in zip(d["rows"], old["rows"]) if r["text"] != o["text"]} == FIVE == set(d["changed_texts"])
    moved = {r["key"] for r, o in zip(d["rows"], old["rows"]) if r["passage_sha256"] != o["passage_sha256"]}
    assert moved == set(d["vectors"]["pending"]) == FIVE - {"vat_reduced_rates"}
    assert all(ID.sha(p) == d["rows"][keys.index(k)]["passage_sha256"] and dict(zip(keys, texts))[k] in p for k, p in d["vectors"]["pending"].items())
    d["rows"][0]["text"] += " x"
    p = tmp_path / "f.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    with pytest.raises(ValueError, match="not the frozen index"):
        ID.load_frozen(str(p))


def test_the_freeze_needs_five_approvals_and_the_real_v21_index():
    with open(ID.SHEET, encoding="utf-8") as f:
        s = f.read()
    assert ID.open_verdicts(s) == [] and ID.main(["--check"]) == 0
    one = s.replace("VERDICT: " + ID.APPROVED, "VERDICT: ", 1)
    with pytest.raises(ValueError, match="vat_standard_rate"):
        ID.frozen(one, [])
    with pytest.raises(ValueError, match="not the one these texts give"):
        ID.frozen(s.replace("asilimia 18", "asilimia 19"), [])
    with pytest.raises(ValueError, match="not the frozen v21 index"):
        ID.frozen(s, _v21_final()[0])


# ---------------------------------------------------------------- batches 1-4, from the founder's ranking
def _hard():
    return {b: B.load_json(os.path.join(R.OUT, "batch_%02d.json" % b))["rows"] for b in (1, 2, 3, 4)}


def test_the_ranking_file_is_the_one_the_founder_relayed():
    with open(B.RANKS, "rb") as f:
        assert R.sha(f.read()) == "791184dbe8634d11e379aaef6acc482df0f1c0df8b19092535b2260066bd0298"


def test_the_hard_abstains_are_160_abstain_questions_with_one_same_topic_fact(world):
    flat = [r for b in _hard().values() for r in b]
    assert len(flat) == 160 == len({r["v22_replaces"] for r in flat}) and max(collections.Counter(r["v22_picked"] for r in flat).values()) <= R.MAX_USE
    for rows in _hard().values():
        assert collections.Counter(r["v21_shape"] for r in rows) == R.PER_BATCH and sum(r["v21_real_user"] for r in rows) == 19
    wa = [(i, k, R.words(q)) for i, q, k in R.answered(world["rows"])]
    ans = {i: k for i, _q, k in R.answered(world["rows"])}
    ranks = B.load_json(B.RANKS)["rows"]
    c = world["ctx"]
    for r in flat:
        old = world["by"][r["v22_replaces"]]
        assert old["covers"] is False and r["covers"] is False and r["question"] == old["question"] and not {c["by_text"][f] for f in r["facts"]} & FIVE
        nb = [x for i in ranks[old["id"]]["answered"] for x in ans[i]] + R.word_nearest(r["question"], wa)
        assert R.refusal(old, r["v22_picked"], nb, c, collections.Counter()) is None and r["v22_refused_above"] == sum(r["v22_refused_why"].values())


# ---------------------------------------------------------------- the verdicts
LIST = "## batch_05: x\n\n- 1. `v22_a1`: ok\n- 2. `v22_b2`: BAD: partly answered.\n"
SHEET = "Reader\n\nSIGNED: \n\n### 1. `v22_a1`\n\nq\n\nVERDICT: \n\n### 2. `v22_b2`\n\nq\n\nVERDICT: \n"


def test_a_reader_list_fills_its_own_sheet_and_never_changes_a_verdict():
    v = V.reader_list(LIST)["batch_05"]
    s = V.fill(SHEET, v, "advisor, x")
    assert "VERDICT: ok (advisor, x)" in s and "VERDICT: BAD: partly answered. (advisor, x)" in s and V.fill(s, v, "advisor, x") == s
    with pytest.raises(ValueError, match="another verdict"):
        V.fill(s, {1: ("v22_a1", "BAD: no"), 2: v[2]}, "advisor, x")
    with pytest.raises(ValueError, match="not of this sheet"):
        V.fill(SHEET, {1: v[2], 2: v[1]}, "advisor, x")
    with pytest.raises(ValueError, match="not a verdict line"):
        V.reader_list("## batch_05\n- 1. `v22_a1`: maybe\n")
    with pytest.raises(ValueError, match="open verdicts"):
        V.sign(SHEET, "founder, x")
    assert "\nSIGNED: founder, x\n" in V.sign(s, "founder, x")
    with pytest.raises(ValueError, match="no empty signature"):
        V.sign(V.sign(s, "founder, x"), "founder, x")


def test_the_pairs_pass_their_bar_and_the_six_bad_rows_are_not_usable():
    a = V.accuracy()
    assert a == B.load_json(V.OUT)
    p = a["halves"]["pairs"]
    assert (p["read"], p["ok"], p["bad"], p["accuracy"], p["result"]) == (160, 154, 6, 0.9625, "PASS"), "after the second pass"
    rows = [r for b in _batches().values() for r in b]
    ok = V.usable_ids(rows)
    assert len(ok) == 154 and not ok & {b["id"] for b in p["bad_rows"]}
    moved = [dict(r, question=r["question"] + " x") for r in rows]
    assert V.usable_ids(moved) == set(), "a verdict belongs to the text that was read"
    if not any(a["halves"]["hard_abstains"]["signed"].values()):
        assert V.usable_ids([r for b in _hard().values() for r in b]) == set(), "read but not signed: training may take none"


# ---------------------------------------------------------------- the A -> B rule from batch 9 on
def test_the_share_rule_stops_a_batch_whose_b_half_asks_for_fees_or_changes_one_thing():
    even = [("nani anasajili duka", "nani anasajili shamba", c) for c in SH.CHANGES * 10]
    assert SH.require(9, even)["breaks"] == []
    fee = [(a, "ada ni shilingi ngapi" if i < 3 else b, c) for i, (a, b, c) in enumerate(even)]
    with pytest.raises(ValueError, match="fee_or_amount: B is 7.5 points over A"):
        SH.require(9, fee)
    assert SH.require(9, [(a, "ada ni shilingi ngapi" if i < 2 else b, c) for i, (a, b, c) in enumerate(even)])["breaks"] == []      # 5 points is allowed
    with pytest.raises(ValueError, match="deadline_or_days"):
        SH.require(9, [(a, "mwisho ni lini" if i < 3 else b, c) for i, (a, b, c) in enumerate(even)])
    with pytest.raises(ValueError, match="not spread evenly"):
        SH.require(9, [(a, b, "what" if i < 20 else c) for i, (a, b, c) in enumerate(even)])
    with pytest.raises(ValueError, match="does not name its change"):
        SH.require(9, [(a, b, None) for a, b, _c in even])
    assert SH.require(8, fee)["breaks"], "batches 5-8 were read before the rule: reported, not stopped"


# ---------------------------------------------------------------- the 248 rows that show a changed fact
def test_the_rereads_are_current_and_split_by_the_changed_claim(world):
    assert RR.main(["--check"]) == 0
    rows = [r for r in B.load_json(RR.ROWS)["rows"] if r["v22_group"] != "c"]                     # group c: the second rewrites, tests/test_v22_later.py
    new = dict(zip(*FI.load_frozen()))
    assert ID.rows_to_reread()[1] == 248 == len(rows) + 33 + 2 and collections.Counter(r["v22_group"] for r in rows) == {"a": 12, "b": 201}      # 33 show only the OSHA fact and are v21 rows again; 2 were BAD and come back as group c
    oldt = {t for k, t in ID.v21_rows() if k in FI.NEW}
    for r in rows:
        assert not set(r["facts"]) & oldt and all(new[k] in r["facts"] for k in r["v22_changed"]) and r["messages"][1]["content"] == R.user_message(r["question"], r["facts"])
        was = world["by"][r["v22_from"]]
        assert r["covers"] == was["covers"] and json.loads(r["messages"][2]["content"]) == {"covers": r["covers"], "answer": r["answer"]}
        assert (r["answer"] != was["answer"]) == (r["v22_group"] == "a") and (r["v22_group"] == "b" or not RR.changed_claim(r["answer"]))
    assert not {r["v22_from"] for r in rows} & {r["v22_replaces"] for b in _hard().values() for r in b}


@pytest.mark.parametrize("answer,claim", [("Ukishatoa taarifa hiyo, unaweza kutumia risiti za mkono kwa muda.", "manual_receipts_without_the_condition"),
                                          ("workplaces zenye hazardous processes", "the_english_only_text"), ("VAT ni asilimia 16", "the_16_percent_rate"), ("SIYO 14%", "a_dropped_sentence")])
def test_a_changed_claim_is_found_and_the_new_wording_is_not(answer, claim):
    assert claim in RR.changed_claim(answer)
    assert RR.changed_claim("Kamishna Mkuu akikubali sababu ya hitilafu, unaweza kuruhusiwa kutumia risiti za mkono kwa muda. VAT ni asilimia 18.") == []


def test_a_reread_without_its_rewrite_or_with_a_stray_one_is_refused(world):
    old, new, w = dict(ID.v21_rows()), dict(zip(*FI.load_frozen())), B.load_json(RR.REWRITES)["answers"]
    i = "v21_9617aef61611"
    row = [world["by"][i]]
    assert len(RR.build(row, old, new, {i: w[i]})) == 1
    for bad, held in (({}, ()), ({i: w[i], "v21_x": "y"}, ()), ({i: row[0]["answer"]}, ()), ({i: w[i]}, (i,))):
        with pytest.raises(ValueError):
            RR.build(row, old, new, bad, held)


# ---------------------------------------------------------------- the documents
def test_the_draft_preregistration_records_the_aggressor_items_and_stays_unsigned():
    with open(os.path.join(REPO, "docs", "decisions", "2026-12-31_v22_preregistration_DRAFT.md"), encoding="utf-8") as f:
        s = f.read()
    assert "**Signature: none.**" in s and "no exclusion and no special reading" in s and "0.852" in s and "**>= 0.88**" in s and "returned to the author before the freeze" in s
    with open(os.path.join(REPO, "docs", "decisions", "2026-12-31_v22_dev_design.md"), encoding="utf-8") as f:
        assert "in 4 of the 10 items the writer is the one threatening" in f.read()
