# -*- coding: utf-8 -*-
"""v22 batches 9-17, the advisor's rules of 2026-12-31, the re-read verdicts and the vector cell."""
import json
import os
import re
import subprocess
import sys

import numpy as np
import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "eval", "controls", "v22")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v22_reads as B  # noqa: E402
import build_v22_rereads as RR  # noqa: E402
import embed_v22_rows as E  # noqa: E402
import v22_batch_rules as BR  # noqa: E402
import v22_later_batches as L  # noqa: E402
import v22_pair_shares as SH  # noqa: E402
import v22_rows as R  # noqa: E402
import v22_verdicts as V  # noqa: E402


def batch(b):
    return B.load_json(os.path.join(R.OUT, "batch_%02d.json" % b))["rows"]


@pytest.fixture(scope="module")
def built():
    return {b: batch(b) for b in range(1, 18)}


# ---------------------------------------------------------------- rule a: other countries and Zanzibar
def test_the_place_detector_finds_the_advisors_count_in_batches_1_to_4(built):
    n = [sum(BR.elsewhere(r["question"]) for r in built[b]) for b in (1, 2, 3, 4)]
    assert n == [11, 14, 7, 9], "the advisor counted 10, 14, 7, 9 by hand"


@pytest.mark.parametrize("q", ["Mimi ni Mhindi, nina duka la jumla Mwanza", "mgeni anaruhusiwa kufungua saluni ya nywele Mwanza", "ada ya usajili BRELA ni sh ngapi", "nimepata 30, TRA wananidai interest"])
def test_a_foreigner_in_mainland_tanzania_is_not_another_country(q):
    assert not BR.elsewhere(q)


def test_five_other_country_questions_in_forty_stop_a_batch_and_four_do_not():
    ok = ["leseni ya duka"] * 36 + ["kenya VAT"] * 4
    assert not BR.hard_batch_problems(ok) and BR.hard_batch_problems(ok[1:] + ["Zanzibar leseni"])


# ---------------------------------------------------------------- rules b and c: replies written new
def test_a_new_reply_opens_with_its_conclusion():
    q = "Je, asilimia 30 ya hisa inatosha kuondoa zuio?"
    assert not BR.new_reply_problems(q, "Ndiyo, inatosha. Kanuni ni asilimia 25.", "Ndiyo, inatosha", [])
    assert BR.new_reply_problems(q, "Kanuni ni asilimia 25. Ndiyo, inatosha.", "Ndiyo, inatosha", [])
    assert BR.new_reply_problems(q, "Kanuni ni asilimia 25.", "", [])
    assert BR.new_reply_problems(q, "Kanuni ni asilimia 25.", "Kanuni ni asilimia 25", []), "a yes/no question opens with the yes or the no"


def test_a_risk_assessment_reply_for_an_ordinary_workplace_carries_the_condition():
    k, c = ["risk_assessment_frequency"], "Mara moja kwa mwaka"
    short, full = c + ".", c + ", ikiwa kuna shughuli, vifaa au kemikali hatarishi."
    assert BR.new_reply_problems("duka la nguo linafanya tathmini mara ngapi", short, c, k)
    assert not BR.new_reply_problems("duka la nguo linafanya tathmini mara ngapi", full, c, k)
    assert not BR.new_reply_problems("kiwanda cha kemikali kinafanya tathmini mara ngapi", short, c, k) and not BR.new_reply_problems("duka", short, c, ["other"])


# ---------------------------------------------------------------- the verdicts
def test_the_hard_abstains_pass_their_bar_and_the_nine_bad_rows_are_dropped(built):
    a = V.accuracy()
    h = a["halves"]["hard_abstains"]
    assert (h["ok"], h["bad"], h["result"], h["accuracy"]) == (151, 9, "PASS", 0.9437)
    bad = {(b, n) for b in (1, 2, 3, 4) for n, r in enumerate(built[b], 1) if r["id"] in {x["id"] for x in h["bad_rows"]}}
    assert bad == {(1, 7), (1, 19), (1, 37), (3, 17), (3, 19), (3, 34), (4, 7), (4, 8), (4, 27)}
    assert not {x["id"] for x in h["bad_rows"]} & V.usable_ids([r for b in (1, 2, 3, 4) for r in built[b]])
    assert a["rereads"]["ok"] >= 98, "the cards whose text did not change keep their verdict"


def test_a_reader_list_takes_reread_sheets_and_ignores_its_notes():
    s = "## reread_02\n- 1. `v22r_aa`: ok\n\n# Notes\n2. not a verdict\n"
    assert V.reader_list(s) == {"reread_02": {1: ("v22r_aa", "ok")}}
    with pytest.raises(ValueError):
        V.reader_list(s + "## reread_02\n- 1. `v22r_aa`: ok\n")


def test_the_two_second_rewrites_say_what_the_advisor_asked(built):
    rows = {r["v22_from"]: r for r in B.load_json(RR.ROWS)["rows"] if r["v22_group"] == "c"}
    vat, notice = rows["v21_3eb26b98ce6a"]["answer"], rows["v21_ad56e6abe2b4"]["answer"]
    assert vat.startswith("Ni asilimia 18") and "asilimia 16" in vat and "yanasubiri tangazo la Kamishna Mkuu" in vat
    assert all(x in notice for x in ("siku 7", "siku 4", "siku 28", "kwa siku au kwa wiki", "Sina taarifa kuhusu usafiri")) and len(rows) == 2


def test_a_16_percent_reply_without_the_notice_is_still_a_changed_claim():
    assert RR.changed_claim("Kiwango cha asilimia 16 kinatumika tangu 1 Septemba 2025.")
    assert not RR.changed_claim("Kiwango cha asilimia 16 kipo, matumizi yake yanasubiri tangazo la Kamishna Mkuu.")


# ---------------------------------------------------------------- batches 9-13
def test_every_sheet_and_row_file_is_what_the_sources_give():
    # in a process of its own: main() turns on the DEV block, which would stay on for the tests that follow
    for script in ("build_v22_reads.py", "build_v22_rereads.py"):
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(REPO, "scripts", "qwen17", script), "--check"], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stdout + r.stderr


def test_batches_9_to_13_are_new_abstain_rows_under_the_cap(built):
    ctx, rows = R.context(), [r for b in L.HARD for r in built[b]]
    first = [r for b in (1, 2, 3, 4) for r in built[b]]
    assert len(rows) == 200 and len({r["v22_replaces"] for r in rows + first}) == 360
    for b in L.HARD:
        assert not BR.hard_batch_problems([r["question"] for r in built[b]]) and [sum(r["v21_shape"] == k for r in built[b]) for k in (1, 2, 3)] == [11, 20, 9]
    for r in rows:
        keys = [ctx["by_text"][f] for f in r["facts"]]
        assert not set(keys) & R.UNDER_REVIEW and r["v22_search_rank"] <= L.MAX_RANK and sum(ctx["topic_of"].get(k) == r["topic"] for k in keys) == 1
    from build_v22_valid import held_out_ids
    assert not {r["v22_replaces"] for r in rows} & set(held_out_ids())
    use = {}
    for r in rows + first:
        use[r["v22_picked"]] = use.get(r["v22_picked"], 0) + 1
    assert max(use.values()) <= R.MAX_USE, "the count carries over from batches 1-4"


def test_no_refused_pick_is_on_a_sheet(built):
    no = {(q, k) for q, v in B.load_json(L.SCREEN)["questions"].items() for k in v["refused"]}
    assert len(no) > 15 and not no & {(r["v22_replaces"], r["v22_picked"]) for b in L.HARD for r in built[b]}


# ---------------------------------------------------------------- batches 14-17
def test_batches_14_to_17_keep_the_share_rule_and_repeat_nothing(built):
    pairs = [r for b in L.PAIRS for r in built[b]]
    for b in L.PAIRS:
        s = SH.require(b, [(r["pair_question"], r["question"], r["v22_change"]) for r in built[b]])
        assert s["pairs"] == 40 and not s["breaks"]
    every = pairs + [r for b in (5, 6, 7, 8) for r in built[b]]
    assert len({r["v22_picked"] for r in every}) == len({r["question"] for r in every}) == len({r["pair_id"] for r in every}) == 320


def test_a_pair_may_show_a_new_text_only_through_a_reread_that_was_ok(built):
    import v22_index_final as FI
    old = {t for k, t in zip(B.rank_keys(), [r["text"] for r in B.load_json(os.path.join(REPO, "scripts", "v21_index_frozen.json"))["rows"]]) if k in FI.NEW}
    ok = {**{r["id"]: r for r in L.reread_ok()}, "v21_08d8a6b66869": next(r for r in R.read_train()[0] if r["id"] == "v21_08d8a6b66869")}      # the OSHA fact keeps its v21 text, so its half is the v21 row
    shown = [r for b in L.PAIRS for r in built[b] if r["v22_picked"] in R.UNDER_REVIEW]
    assert {r["v22_picked"] for r in shown} == set(R.UNDER_REVIEW) and all(r["facts"] == ok[r["pair_of"]]["facts"] for r in shown)
    assert not old & {f for b in range(1, 18) for r in built[b] for f in r["facts"]}


def test_no_written_question_is_close_to_another_row(built):
    rows, _ = R.read_train()
    every = [(r["id"], set(R.words(r["question"]))) for r in rows if r.get("question") and not r.get("history_len")] + [(r["id"], set(R.words(r["question"]))) for b in (*range(5, 9), *L.PAIRS) for r in built[b]]
    near = [(r["id"], i) for b in L.PAIRS for r in built[b] for w in [set(R.words(r["question"]))] for i, x in every if x and i not in (r["id"], r["pair_of"]) and len(w & x) >= .8 * len(w | x)]
    assert not near


# ---------------------------------------------------------------- the vector cell
def test_every_input_of_the_vector_cell_is_real():
    a = E.load()
    assert sorted(a["pending"]) == ["OSHA_safety_officer_threshold", "efd_device_failure_steps", "risk_assessment_frequency", "vat_standard_rate"]
    assert (len(a["gate"]), len(a["probes"]), len(a["guards"]), len(a["same"]), len(a["recorded"])) == (400, 44, 109, 8, 25) and len(a["asks"]) > 7000
    assert set(a["pending"]) <= {k for _i, _q, k in a["asks"]}
    with pytest.raises(ValueError):
        E.moved_guards([(g, x[:1]) for g, x in a["guards"] if g in E.ANCHOR_MOVED], a["old_index"][0], a["old_index"][1], a["v22_texts"], moved={})


def _world():
    sys.path.insert(0, os.path.join(REPO, "eval", "controls", "v21_phase1"))
    import replay_retrieval_v21_v2 as RV
    sys.path.pop(0)
    keys, texts = ["a", "b", "c", "d", "e", "f"], ["t%d" % n for n in range(6)]
    vec = np.eye(6, dtype="float32")
    table = {"query: qa": vec[0] * 1.0, "query: qb": vec[1] * 1.0, "query: qc": vec[2] * .9 + vec[1] * .3, "pass b": vec[1] * 1.0}
    rec = [("qa", [("a", 1.0), ("b", 0.0), ("c", 0.0), ("d", 0.0), ("e", 0.0)])]
    args = dict(old_index=(keys, texts, vec), v22_texts=["t0", "t1", "t2", "new", "t4", "t5"], same=[(1, "pass b")], recorded=rec, control_questions={"g1": "qa", "g2": "qb", "guard:x": "qb"}, gate={"g1": ["a"], "g2": []},
                probes=[("g1", "a")], guards=[("x", ["t1"])], asks=[("r1", "qa", "a"), ("r2", "qc", "d")], V=RV)
    return args, table


def _go(new_vector, **change):
    args, table = _world()
    table["new passage"] = np.asarray(new_vector, dtype="float32")
    args.update(change)
    return E.run(lambda xs: np.array([table[x] for x in xs]), pending={"d": "new passage"}, **args)


def test_the_cell_passes_a_harmless_vector_and_returns_it():
    r = _go([0, 0, 1, 0, 0, 0])
    d = r["training"]["changed_facts"]["d"]
    assert r["verdict"] == "PASS" and d["questions"] == 1 and d["rows"]["r2"][1] <= 2 < d["rows"]["r2"][0] and (d["top4_before"], d["top4_after"]) == (0, 1)
    import base64
    got = np.frombuffer(base64.b64decode(r["vectors"]["d"]), dtype="<f4")
    full = np.eye(6, dtype="float32")
    full[3] = got
    assert got.tolist() == [0, 0, 1, 0, 0, 0] and r["full_matrix_sha256"] == E.sha(full.tobytes()) and "qa" not in json.dumps(r)


def test_the_cell_fails_a_vector_that_takes_over_another_question():
    args, table = _world()
    table.update({"new passage": np.array([1, 0, .2, 0, 0, 0], dtype="float32"), "query: qm": np.array([.9, 0, .4, 0, 0, 0], dtype="float32")})
    args["control_questions"] = {"g1": "qm", "g2": "qb", "guard:x": "qb"}
    r = E.run(lambda xs: np.array([table[x] for x in xs]), pending={"d": "new passage"}, **args)
    assert r["verdict"] == "FAIL" and "g1" in r["bar"]["rank1_changed"]


def test_the_cell_stops_when_a_frozen_vector_or_a_recorded_score_does_not_come_back():
    assert _go([0, 0, 1, 0, 0, 0], same=[(2, "pass b")])["STOPPED"] and _go([0, 0, 1, 0, 0, 0], same=[])["STOPPED"]
    assert _go([0, 0, 1, 0, 0, 0], recorded=[("qa", [("a", .5), ("b", 0.0), ("c", 0.0), ("d", 0.0), ("e", 0.0)])])["STOPPED"]


def test_the_vector_page_is_current_and_pinned_to_a_commit_that_holds_the_script():
    import make_v22_vectors_cell as M
    with open(M.OUT, encoding="utf-8") as f:
        assert f.read() == M.page()
    pin = B.load_json(M.PIN)["pin"]
    here = subprocess.run(["git", "show", pin + ":eval/controls/v22/embed_v22_rows.py"], cwd=REPO, capture_output=True)
    with open(E.__file__, "rb") as f:
        assert here.returncode == 0 and here.stdout.replace(b"\r\n", b"\n") == f.read().replace(b"\r\n", b"\n"), "the page must be pinned again after the script changes"
    assert re.search(r'PIN = "%s"' % pin, M.cell({"pin": pin}))
