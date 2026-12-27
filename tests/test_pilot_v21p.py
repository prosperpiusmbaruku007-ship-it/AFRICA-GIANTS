# -*- coding: utf-8 -*-
"""The v21 PILOT (founder-approved 2026-12-25): the two datasets, the pilot gate, the pre-registered scorer, the training cells, the frames-only eval cell, the DEV spot-sample sheet and the D1 cleanup of the sealed diagnosis.
DRAFT, NOTHING IS RUN. Each refusal that matters is PLANTED (R26): the check must fail when the thing it guards is wrong, and pass on the clean case (a positive control, R43)."""
import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "scripts"), REPO):
    sys.path.insert(0, p)
import build_pilot_v21p as BP  # noqa: E402
import make_pilot_eval_cell as ME  # noqa: E402
import make_pilot_train_cell as MT  # noqa: E402
import pilot_gate as PG  # noqa: E402
import score_pilot_v21p as S  # noqa: E402
import founder_sample as FS  # noqa: E402
import audit_dataset as AD  # noqa: E402

DIRS = {"A": os.path.join(REPO, "datasets", "qwen17_pilot_v21p_A"), "B": os.path.join(REPO, "datasets", "qwen17_pilot_v21p_B")}
DESIGN = os.path.join(REPO, "docs", "decisions", "2026-12-24_v21_pilot_and_dev_design.md")


def rows(arm, fn="train.jsonl"):
    return BP.jl(os.path.join(DIRS[arm], fn))


# =============================================================== the datasets
def test_arm_a_has_the_designed_composition_and_the_designed_balance():
    r = rows("A")
    assert len(r) == 1104
    assert collections.Counter(x["pilot_kind"] for x in r) == {"P1_v19_one_fact": 551, "P2_one_fact_render": 318, "P3_abstain_k2": 173, "P4_abstain_k3": 62}
    shape = collections.Counter((len(BP.shown(x)), "abstain" if BP.cov(x) is False else "answer") for x in r)
    assert shape == {(1, "answer"): 869, (2, "abstain"): 173, (3, "abstain"): 62}
    cb = PG.combined_balance(AD.load_rows(DIRS["A"]), "A")                                   # the design's stated result: every shape at about 20%
    assert cb["by_n_facts"]["1"]["share"] == pytest.approx(0.2, abs=0.002) and cb["by_n_facts"]["2"]["share"] == pytest.approx(0.2, abs=0.002) and cb["by_n_facts"]["3"]["share"] == pytest.approx(0.2, abs=0.002)
    assert cb["overall"]["share"] <= AD.ABSTAIN_CEILING


def test_arm_b_is_1104_healthy_two_fact_answer_rows_and_no_abstain():
    r = rows("B")
    assert len(r) == 1104 and all(x["pilot_kind"] == "B_v19_an12_two_fact" and x["rule_id"] == "AN12" and len(BP.shown(x)) == 2 and BP.cov(x) is True for x in r)
    assert len({x["id"] for x in r}) == 1104
    rep = json.load(open(os.path.join(DIRS["B"], "build_report.json"), encoding="utf-8"))
    assert rep["token_len_source"] == "qwen3_chat_template_tokens" and 1.2 <= rep["token_ratio_B_over_A"] <= 1.23            # recorded: same ROW count, B is longer by its second fact
    assert rep["token_ratio_B_over_A_minimum_achievable_with_1104_rows"] > 1.19


def test_valid_is_v20s_valid_byte_for_byte_in_both_arms():
    v20 = open(os.path.join(BP.V20, "valid.jsonl"), "rb").read()
    for a in "AB":
        assert open(os.path.join(DIRS[a], "valid.jsonl"), "rb").read() == v20


def test_every_row_traces_to_a_pinned_v19_or_v20_row_and_nothing_is_authored_or_sealed():
    v19 = {x["id"]: x for x in BP.jl(os.path.join(BP.V19, "train.jsonl"))}
    v20 = {x["id"]: x for x in BP.jl(os.path.join(BP.V20, "train.jsonl"))}
    for a in "AB":
        for x in rows(a):
            src = x.get("pilot_src_id") or x["id"]
            if x["pilot_kind"] in ("P3_abstain_k2", "P4_abstain_k3"):
                assert src in v20 and BP.cov(v20[src]) is False and x["question"] == v20[src]["question"]
            else:
                assert src in v19 and src not in v20 and x["question"] == v19[src]["question"]
        rep = json.load(open(os.path.join(DIRS[a], "build_report.json"), encoding="utf-8"))
        assert rep["authored_wording_in_these_rows"] == 0 and rep["sealed_text_in_these_rows"] == 0
        assert rep["sources"]["v19_train_sha256"] == BP.sha_file(os.path.join(BP.V19, "train.jsonl")) and rep["sources"]["v20_train_sha256"] == BP.sha_file(os.path.join(BP.V20, "train.jsonl"))
        assert rep["train_sha256"] == BP.sha_file(os.path.join(DIRS[a], "train.jsonl"))


def test_the_abstain_reshowings_add_only_rows_that_pass_the_non_answering_rule():
    """Founder's advisor 2026-12-26: every ADDED fact of every P3 / P4 render passes the non-answering rule (audit flags i-iii, not a declared key or sibling, content-word cover below 0.5); a flagged added fact was REPLACED.
    POSITIVE CONTROL: the rule rejects a row it must reject (the frozen DEV set's founder-found bad labels)."""
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import non_answering as NAm
    NA = NAm.Checker()
    dev = {i["item_id"]: i for i in json.load(open(os.path.join(REPO, "eval", "dev_v21", "v1_superseded", "dev_v21_items.json"), encoding="utf-8"))["items"]}      # the FIRST freeze holds the founder-found bad labels
    for iid in ("dev21_058", "dev21_011", "dev21_175"):                                    # founder-found BAD-LABEL: the frozen shown fact answers, so the rule must reject it
        it = dev[iid]
        assert not NA.fact_ok(it["question"], it["shapes"]["1"]["fact_keys"][0], it["source_id"], None), iid
    from scripts.precompute_rag_embeddings import build_fact_texts
    T = dict(zip(build_fact_texts()[1], build_fact_texts()[0]))
    v20 = {x["id"]: x for x in BP.jl(os.path.join(BP.V20, "train.jsonl"))}
    n = replaced = 0
    for x in rows("A"):
        if x["pilot_kind"] not in ("P3_abstain_k2", "P4_abstain_k3"):
            continue
        n += 1
        replaced += 1 if x["pilot_added_from"] == "different_topic_family" else 0
        assert NA.row_family(x) not in (None, NA.key_family(x["pilot_extra_keys"][0])) and all(NA.key_family(k) != NA.row_family(x) for k in x["pilot_extra_keys"]), x["id"]   # advisor 2026-12-26: every ADDED fact is of a DIFFERENT topic family
        assert x["pilot_src_id"] not in {"q20_00127", "q20_00086", "q20_00328", "q20_00708", "q20_00438", "q20_00907", "q20_00763", "q20_00528", "q20_00728", "q20_00313"}, x["id"]   # base rows read BAD / AMBIGUOUS are dropped
        assert all(NA.fact_ok(x["question"], k, x.get("qid"), x.get("source")) and T[k] in x["facts"] for k in x["pilot_extra_keys"]), x["id"]
        assert not NA.set_flags(x["question"], x["facts"], x.get("qid"), x.get("source"))["reasons"], x["id"]           # the whole shown set is clean under the audit
        assert BP.shown(v20[x["pilot_src_id"]])[0] in x["facts"]                                                    # the original distractor is still shown
        assert len(x["facts"]) == (2 if x["pilot_kind"] == "P3_abstain_k2" else 3) and BP.cov(x) is False
        assert json.loads(x["messages"][-1]["content"]) == json.loads(v20[x["pilot_src_id"]]["messages"][-1]["content"])
    assert n == 235 and replaced == 235


def test_the_p2_duplicates_are_flagged_and_the_flag_is_true():
    """MEASURED 2026-12-25: every P2 render exactly duplicates a one-fact row already in v20's train or in P1 (the approved design did not check). They are built as approved and FLAGGED; the flag must be TRUE for every
    flagged row and false for the others (a flag that cannot be false is no flag)."""
    v20 = [x for x in BP.jl(os.path.join(BP.V20, "train.jsonl")) if x["kind"] == "answer"]
    A = rows("A")
    pairs = {(BP.norm(x["question"]), tuple(BP.shown(x))) for x in v20} | {(BP.norm(x["question"]), tuple(BP.shown(x))) for x in A if x["pilot_kind"] == "P1_v19_one_fact"}
    p2 = [x for x in A if x["pilot_kind"] == "P2_one_fact_render"]
    assert len(p2) == 318 and all(x["pilot_duplicates_an_existing_row"] is ((BP.norm(x["question"]), tuple(BP.shown(x))) in pairs) for x in p2)
    assert sum(1 for x in p2 if x["pilot_duplicates_an_existing_row"]) == json.load(open(os.path.join(DIRS["A"], "build_report.json"), encoding="utf-8"))["p2_renders_that_exactly_duplicate_an_existing_row"]


def test_the_dev_overlap_check_fires_on_a_planted_dev_question_and_passes_clean():
    dev = json.load(open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    assert BP.overlap(rows("A"), dev)["exact"] == 0 and BP.overlap(rows("B"), dev)["exact"] == 0
    bad = [{"id": "x", "question": dev[0]["question"]}]
    assert BP.overlap(bad, dev)["exact"] == 1
    near = [{"id": "y", "question": dev[1]["question"] + " tafadhali"}]
    assert BP.overlap(near, dev)["near_duplicate_jaccard_ge_0_7"] >= 1


def test_the_dev_set_itself_is_unchanged_and_still_overlap_free_against_every_training_file():
    rep = json.load(open(os.path.join(REPO, "eval", "dev_v21", "overlap_report.json"), encoding="utf-8"))
    assert rep["overlap"]["exact_overlap_of_chosen"] == 0 and rep["items"] == 194 and rep["prompts"] == 582 and rep["freeze"].startswith("r3")


# =============================================================== the gate
def _cleared_copy(arm, tmp_path, mutate=None, refresh_audit=True):
    """A copy of an arm under a pilot-named directory in tmp, with a founder-approved sample FIXTURE (test only; nothing is recorded in the repo) and the audit report re-pointed at the mutated bytes."""
    d = tmp_path / ("qwen17_pilot_v21p_" + arm)
    shutil.copytree(DIRS[arm], d)
    if mutate:
        mutate(str(d))
    sha = AD.dataset_sha256(str(d))
    if refresh_audit:
        rep = json.load(open(d / "audit_report.json", encoding="utf-8"))
        rep["dataset_sha256"], rep["failures"] = sha, 0
        json.dump(rep, open(d / "audit_report.json", "w", encoding="utf-8"))
    train_sha, v20_valid = BP.sha_file(os.path.join(str(d), "train.jsonl")), BP.sha_file(os.path.join(BP.V20, "valid.jsonl"))
    picks = PG.draw_train(PG.train_rows_of(str(d)), arm, train_sha)
    sample = tmp_path / ("sample_%s.json" % arm)
    json.dump({"train_sha256": train_sha, "valid_sha256": v20_valid, "dataset_sha256": sha, "seed": int(train_sha[:8], 16), "n": 30, "picks": [{"id": i, "family": f, "verdict": "approve"} for i, f in picks], "recorded_by": "founder", "recorded_date": "2026-12-27"}, open(str(sample), "w", encoding="utf-8"))
    return str(d), str(sample)


@pytest.fixture
def gate(monkeypatch):
    def run(arm, tmp_path, mutate=None, refresh_audit=True, sample_mutate=None):
        d, sample = _cleared_copy(arm, tmp_path, mutate, refresh_audit)
        if sample_mutate:
            s = json.load(open(sample))
            sample_mutate(s)
            json.dump(s, open(sample, "w"))
        monkeypatch.setattr(PG, "sample_path", lambda a: sample)
        return PG.check(d)
    return run


def _rewrite_train(f):
    def mutate(d):
        p = os.path.join(d, "train.jsonl")
        rs = BP.jl(p)
        rs = f(rs)
        open(p, "w", encoding="utf-8").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs))
    return mutate


def test_the_real_directories_clear_with_the_recorded_frozen_sample_of_29_approved_picks():
    for a in "AB":
        ok, rep = PG.check(DIRS[a])
        assert ok and not rep["problems"], rep["problems"]
        assert rep["sample_rows"] == 29 and rep["audit_failures"] == 0 and rep["dev_overlap"]["exact"] == 0


def test_POSITIVE_CONTROL_both_arms_clear_with_an_approved_sample_fixture(gate, tmp_path):
    for a in "AB":
        ok, rep = gate(a, tmp_path)
        assert ok, rep["problems"]


def test_planted_dev_question_in_train_is_refused(gate, tmp_path):
    dev = json.load(open(BP.DEV_ITEMS, encoding="utf-8"))["items"][0]["question"]
    ok, rep = gate("A", tmp_path, _rewrite_train(lambda rs: [dict(rs[0], question=dev)] + rs[1:]))
    assert not ok and any(p.startswith("dev overlap") for p in rep["problems"])


def test_planted_unknown_row_kind_is_refused(gate, tmp_path):
    ok, rep = gate("A", tmp_path, _rewrite_train(lambda rs: [dict(rs[0], pilot_kind="authored_new")] + rs[1:]))
    assert not ok and any("pilot_kind outside arm A" in p for p in rep["problems"])


def test_planted_row_without_a_source_row_is_refused(gate, tmp_path):
    ok, rep = gate("A", tmp_path, _rewrite_train(lambda rs: [dict(rs[0], id="zz_not_a_row", pilot_src_id="zz_not_a_row")] + rs[1:]))
    assert not ok and any("no source row" in p for p in rep["problems"])


def test_planted_wrong_row_count_is_refused(gate, tmp_path):
    ok, rep = gate("B", tmp_path, _rewrite_train(lambda rs: rs[:-1]))
    assert not ok and any("1103 train rows" in p for p in rep["problems"])


def test_planted_valid_file_change_is_refused(gate, tmp_path):
    def mutate(d):
        with open(os.path.join(d, "valid.jsonl"), "ab") as f:
            f.write(b"\n")
    ok, rep = gate("A", tmp_path, mutate)
    assert not ok and any("valid.jsonl is not v20's valid file" in p for p in rep["problems"])


def test_planted_balance_outside_the_band_is_refused_for_arm_a_only(gate, tmp_path):
    ok, rep = gate("A", tmp_path, _rewrite_train(lambda rs: [r for r in rs if r["pilot_kind"] != "P4_abstain_k3"] + [dict(r, id=r["id"] + "x") for r in rs if r["pilot_kind"] == "P1_v19_one_fact"][:62]))
    assert not ok and any(p.startswith("balance") for p in rep["problems"])


def test_planted_stale_audit_report_is_refused(gate, tmp_path):
    ok, rep = gate("A", tmp_path, _rewrite_train(lambda rs: rs[::-1]), refresh_audit=False)
    assert not ok and any("audit: the report is for a different dataset" in p for p in rep["problems"])


def test_planted_rejected_or_unrecorded_sample_is_refused(gate, tmp_path):
    ok, rep = gate("A", tmp_path, sample_mutate=lambda s: s["picks"][0].update(verdict="reject: a wrong figure"))
    assert not ok and any("rejected by the founder" in p for p in rep["problems"])
    shutil.rmtree(tmp_path / "qwen17_pilot_v21p_A")
    ok, rep = gate("A", tmp_path, sample_mutate=lambda s: s.update(recorded_by="assistant"))
    assert not ok and any("not recorded as the founder's" in p for p in rep["problems"])


def test_planted_participant_row_without_scrub_stops_the_gate(gate, tmp_path):
    import futa_deletion as FD
    key = FD.PARTICIPANT_KEYS[0]
    with pytest.raises((FD.ParticipantRowNotCleared, FD.DeletionListMissing)):
        gate("A", tmp_path, _rewrite_train(lambda rs: [dict(rs[0], **{key: "abc123"})] + rs[1:]))


def test_the_gate_cli_exits_1_refused_and_2_cannot_evaluate():
    r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "scripts", "qwen17", "pilot_gate.py"), "--data", DIRS["A"]], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "PILOT GATE: CLEARED" in r.stdout and "sample of 29 approved" in r.stdout
    r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "scripts", "qwen17", "pilot_gate.py"), "--data", os.path.join(REPO, "datasets", "qwen17_v20")], capture_output=True, text=True, timeout=600)
    assert r.returncode == 2 and "NOT a pass" in r.stdout                                      # not a pilot directory: cannot evaluate, never a pass
    r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "scripts", "qwen17", "pilot_gate.py"), "--bogus"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 2


def test_the_bundle_maker_writes_only_the_two_dataset_files_and_the_receipt_when_the_gate_clears(tmp_path):
    import make_pilot_bundle as MB
    for a in "AB":
        out = str(tmp_path / ("bundle_" + a))
        r = MB.build(a, out)
        assert sorted(os.listdir(out)) == ["train.jsonl", "training_receipt.json", "valid.jsonl"] and r["train_rows"] == 1104 and r["sealed_eval_files_in_bundle"] == [] and r["sample_rows"] == 29
        assert BP.sha_file(os.path.join(out, "train.jsonl")) == BP.sha_file(os.path.join(DIRS[a], "train.jsonl"))


def test_the_recorded_samples_are_the_original_draw_minus_the_rejected_row_for_the_current_bytes():
    rejected = {"A": "q20_00298_k2", "B": "q19_00791"}
    for a in "AB":
        s = json.load(open(PG.sample_path(a), encoding="utf-8"))
        train_sha = BP.sha_file(os.path.join(DIRS[a], "train.jsonl"))
        assert s["mode"] == PG.FROZEN_MODE and s["train_sha256"] == train_sha and s["valid_sha256"] == BP.sha_file(os.path.join(BP.V20, "valid.jsonl")) == BP.sha_file(os.path.join(DIRS[a], "valid.jsonl"))
        assert len(s["picks"]) == 29 == s["n"] and all(p["verdict"] == "approve" for p in s["picks"]) and s["recorded_by"] == "founder" and s["recorded_date"] == "2026-12-27"
        assert [r["id"] for r in s["rejected"]] == [rejected[a]] and s["rejected"][0]["reason"] and s["rejected"][0]["verdict"].startswith("reject:")
        assert [p["id"] for p in s["picks"]] == [i for i in s["original_draw"]["ids"] if i != rejected[a]] and len(s["original_draw"]["ids"]) == 30
        train_ids = {r["id"] for r in PG.train_rows_of(DIRS[a])}
        assert all(p["id"] in train_ids for p in s["picks"]), "every approved row is still a train row"
        assert rejected[a] not in train_ids, "the rejected row is out of the train file"
    sa = json.load(open(PG.sample_path("A"), encoding="utf-8"))
    assert {p["family"] for p in sa["picks"]} == {"P1_v19_one_fact", "P2_one_fact_render", "P3_abstain_k2", "P4_abstain_k3"}


def test_the_29_approved_rows_are_byte_for_byte_the_rows_the_advisor_read():
    """The drop was applied AFTER the P3 / P4 selection precisely so that no approved row changes (applied inside the loops it moved the fact order of 5 approved picks). The advisor's reading is the committed v2 sheet:
    every approved row's shown facts, in order, must still equal what that sheet printed."""
    sheet = open(os.path.join(REPO, "docs", "review", "pilot_samples_for_review_v2.md"), encoding="utf-8").read()
    for a in "AB":
        s = json.load(open(PG.sample_path(a), encoding="utf-8"))
        rows = {r["id"]: r for r in PG.train_rows_of(DIRS[a])}
        for p in s["picks"]:
            fs = " | ".join(x[:160] for x in rows[p["id"]]["facts"])
            assert fs in sheet, (a, p["id"], "the facts or their order differ from what the advisor read")


def test_planted_frozen_sample_defects_are_refused_each_for_its_own_reason(tmp_path, monkeypatch):
    base = json.load(open(PG.sample_path("B"), encoding="utf-8"))
    first_pick = base["picks"][0]["id"]

    def run(name, mutate_sample, mutate_train=None):
        d, sample = _cleared_copy("B", tmp_path / name, mutate_train)
        s = json.loads(json.dumps(base))
        s["train_sha256"] = BP.sha_file(os.path.join(d, "train.jsonl"))
        mutate_sample(s)
        json.dump(s, open(sample, "w", encoding="utf-8"))
        monkeypatch.setattr(PG, "sample_path", lambda a: sample)
        return PG.check(d)

    ok, rep = run("clean", lambda s: None)
    assert ok, rep["problems"]                                                                       # POSITIVE CONTROL: the real frozen record, re-pinned to a copy's bytes, clears
    ok, rep = run("pending", lambda s: s["picks"][0].update(verdict=None))
    assert not ok and any("still awaiting the founder" in p for p in rep["problems"])
    ok, rep = run("reject_in_picks", lambda s: s["picks"][0].update(verdict="reject: x"))
    assert not ok and any("other than approve" in p for p in rep["problems"])
    ok, rep = run("not_founder", lambda s: s.update(recorded_by="assistant"))
    assert not ok and any("not recorded as the founder's" in p for p in rep["problems"])
    ok, rep = run("pick_dropped", lambda s: (s["picks"].pop(), s.update(n=28)))
    assert not ok and any("not exactly the original draw minus the rejected" in p for p in rep["problems"])
    ok, rep = run("reject_without_reason", lambda s: s["rejected"][0].update(reason=""))
    assert not ok and any("with a reject verdict and a reason" in p for p in rep["problems"])
    ok, rep = run("original_draw_short", lambda s: s["original_draw"].update(ids=s["original_draw"]["ids"][:-1]))
    assert not ok and any("original draw (30 ids" in p for p in rep["problems"])
    ok, rep = run("rejected_row_still_in_train", lambda s: None, _rewrite_train(lambda rs: [dict(rs[0], id="q19_00791", pilot_src_id="q19_00791")] + rs[1:]))
    assert not ok and any("a rejected row is still in the train file" in p for p in rep["problems"])
    ok, rep = run("approved_pick_missing_from_train", lambda s: None, _rewrite_train(lambda rs: [dict(r, id="zz_filler") if r["id"] == first_pick else r for r in rs]))
    assert not ok and any("approved picks are not rows of the current train file" in p for p in rep["problems"])


def test_the_two_advisor_rejected_bases_are_in_no_row_and_the_balance_and_token_match_are_recorded():
    a = BP.jl(os.path.join(DIRS["A"], "train.jsonl"))
    assert not [r for r in a if r["id"].startswith("q20_00298") or r.get("pilot_src_id") == "q20_00298"]
    b = BP.jl(os.path.join(DIRS["B"], "train.jsonl"))
    assert not [r for r in a + b if r["id"].startswith("q19_00791") or r.get("pilot_src_id") == "q19_00791"]
    rep = json.load(open(os.path.join(DIRS["A"], "build_report.json"), encoding="utf-8"))
    assert rep["abstain_render_non_answering_check"]["late_dropped_renders_refilled_in_place"] == 1 and rep["token_ratio_B_over_A"] == 1.2136


def test_the_advisor_dropped_base_q20_00288_is_in_no_arm_a_render_and_the_balance_is_unchanged():
    rows = BP.jl(os.path.join(DIRS["A"], "train.jsonl"))
    assert not [r for r in rows if r["id"].startswith("q20_00288") or r.get("pilot_src_id") == "q20_00288"]
    b = json.load(open(os.path.join(DIRS["A"], "audit_report.json"), encoding="utf-8"))["dataset_checks"]["combined_view_v20_train_plus_arm"]
    assert [b["by_n_facts"][k]["share"] for k in "123"] == [0.2, 0.2, 0.1994] and b["overall"]["share"] == 0.1999


def test_a_sample_drawn_over_the_old_train_plus_valid_rows_or_a_changed_valid_pin_does_not_clear(gate, tmp_path):
    ok, rep = gate("A", tmp_path / "x", sample_mutate=lambda s: s.update(valid_sha256="0" * 64))
    assert not ok and any("pinned valid sha256" in p for p in rep["problems"])
    ok, rep = gate("A", tmp_path / "y", sample_mutate=lambda s: s.update(train_sha256="0" * 64))
    assert not ok and any("different train file" in p for p in rep["problems"])


# =============================================================== the pre-registered scorer
def _items(n_ans=100, n_ab=40):
    items = []
    for i in range(n_ans):
        items.append({"item_id": "dev21_%03d" % i, "kind": "answer", "shapes": {str(k): {"prompt_id": "dev21_%03d_k%d" % (i, k)} for k in (1, 2, 3)}})
    for i in range(n_ans, n_ans + n_ab):
        items.append({"item_id": "dev21_%03d" % i, "kind": "abstain", "shapes": {str(k): {"prompt_id": "dev21_%03d_k%d" % (i, k)} for k in (1, 2, 3)}})
    return items


def _outputs(items, over1, over3, rec=(1.0, 1.0, 1.0), over2=0):
    """over1 / over3 = the number of answerable items abstained on at k = 1 / 3; rec = abstain recall at each k."""
    out = {}
    ans = [i for i in items if i["kind"] == "answer"]
    ab = [i for i in items if i["kind"] == "abstain"]
    for n, i in enumerate(ans):
        for k, over in ((1, over1), (2, over2), (3, over3)):
            abst = n < over
            out[i["shapes"][str(k)]["prompt_id"]] = {"p_true": 0.1 if abst else 0.9, "p_false": 0.9 if abst else 0.1}
    for n, i in enumerate(ab):
        for k in (1, 2, 3):
            abst = n < round(rec[k - 1] * len(ab))
            out[i["shapes"][str(k)]["prompt_id"]] = {"p_true": 0.1 if abst else 0.9, "p_false": 0.9 if abst else 0.1}
    return out


def test_scorer_confirmed_only_when_every_condition_holds_and_B_ran():
    items = _items()
    v20 = _outputs(items, over1=20, over3=3)                    # M1 .20, M3 .03, G .17: the premise holds
    A = _outputs(items, over1=4, over3=3)                       # M1 .04 <= .5 x .20 and <= .05; G .01 <= .085; recall 1.0
    B = _outputs(items, over1=18, over3=3)                      # M1_B .18 >= .75 x .20
    r = S.score(items, {"v20": v20, "A": A, "B": B})
    assert r["premise_holds"] and r["verdict"] == "CONFIRMED", r
    # each condition is PLANTED: breaking exactly one flips the verdict away from CONFIRMED
    assert S.score(items, {"v20": v20, "A": _outputs(items, over1=6, over3=3), "B": B})["verdict"] != "CONFIRMED"                                   # (i) M1_A .06 > .05
    assert S.score(items, {"v20": v20, "A": _outputs(items, over1=4, over3=3, rec=(0.8, 1, 1)), "B": B})["verdict"] != "CONFIRMED"                  # (iii) recall .8 < .85
    assert S.score(items, {"v20": v20, "A": A, "B": _outputs(items, over1=10, over3=3)})["verdict"] != "CONFIRMED"                                    # (iv) the control moved too: M1_B .10 < .15
    assert S.score(items, {"v20": v20, "A": A}, arms=("A",))["verdict"] == "INCONCLUSIVE"                                                             # without B the confirmation is not complete


def test_scorer_rejected_and_inconclusive_paths():
    items = _items()
    v20 = _outputs(items, over1=20, over3=3)
    assert S.score(items, {"v20": v20, "A": _outputs(items, over1=18, over3=3), "B": _outputs(items, over1=18, over3=3)})["verdict"] == "REJECTED"   # M1_A .18 > .75 x .20 = .15
    mid = S.score(items, {"v20": v20, "A": _outputs(items, over1=12, over3=3), "B": _outputs(items, over1=18, over3=3)})
    assert mid["verdict"] == "INCONCLUSIVE"                                                                                                           # between .5 x and .75 x
    flat = _outputs(items, over1=5, over3=4)                                                                                                         # no shape effect on the baseline: the premise fails
    r = S.score(items, {"v20": flat, "A": _outputs(items, over1=0, over3=0), "B": flat})
    assert not r["premise_holds"] and r["verdict"] == "INCONCLUSIVE" and "premise" in r["why"]


def test_scorer_drop_and_missing_prompts_and_near_threshold():
    items = _items()
    v20 = _outputs(items, over1=20, over3=3)
    with pytest.raises(AssertionError, match="missing"):
        S.score(items, {"v20": {k: v for k, v in list(v20.items())[:-1]}, "A": v20, "B": v20})                                                       # an incomplete measurement is not a result
    r = S.score(items, {"v20": v20, "A": _outputs(items, over1=4, over3=3), "B": v20}, drop=["dev21_000"])
    assert r["metrics"]["v20"]["n_answer_items"] == 99
    tight = S.score(items, {"v20": v20, "A": _outputs(items, over1=5, over3=3), "B": v20})                                                            # M1_A = .05 exactly: reported as near the threshold
    assert any(q["quantity"].startswith("M1_A vs 0.05") for q in tight["near_threshold"])


def test_the_scorer_thresholds_are_the_frozen_ones_of_the_decision_document():
    doc = open(DESIGN, encoding="utf-8").read()
    sec4 = doc[doc.index("## 4. The PRE-REGISTERED prediction"):doc.index("## 5.")]
    for needle in ("M1_v20 >= 0.08", "G_v20 >= 0.05", "M1_A <= 0.5 x M1_v20", "M1_A <= 0.05", "G_A <= 0.5 x G_v20", "R_A >= 0.90", "every R_k >= 0.85", "R_A >= R_v20 - 0.03", "M1_B >= 0.75 x M1_v20", "M1_A > 0.75 x M1_v20"):
        assert needle in sec4, needle
    assert (S.PREMISE_M1_MIN, S.PREMISE_G_MIN, S.CONF_M1_FACTOR, S.CONF_M1_ABS, S.CONF_G_FACTOR, S.CONF_R_MIN, S.CONF_RK_MIN, S.CONF_R_DROP, S.CONF_B_M1_FACTOR, S.REJECT_M1_FACTOR) == (0.08, 0.05, 0.5, 0.05, 0.5, 0.90, 0.85, 0.03, 0.75, 0.75)


def test_the_scorer_agrees_with_the_dev_items_shape():
    items = json.load(open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    assert sum(1 for i in items if i["kind"] == "answer") == 157 and sum(1 for i in items if i["kind"] == "abstain") == 37
    assert all(set(i["shapes"]) == {"1", "2", "3"} for i in items)


# =============================================================== the training cells
def _code(arm):
    return MT.derive(arm)


@pytest.mark.parametrize("arm", ["A", "B"])
def test_the_committed_training_cell_is_exactly_what_the_derivation_writes(arm):
    assert MT.main(["--check"]) == 0
    compile(_code(arm), "cell", "exec")


@pytest.mark.parametrize("arm", ["A", "B"])
def test_the_training_cell_runs_the_pilot_gate_first_and_refuses_before_pip_gpu_download(arm):
    code = _code(arm)
    gate = code.index('"scripts/qwen17/pilot_gate.py", "--data", "datasets/qwen17_pilot_v21p_%s"' % arm)
    call_pip, call_gpu, call_dl = code.index(chr(10) + "ensure_packages()" + chr(10)), code.index('subprocess.run(["nvidia-smi"'), code.index("snapshot_download(INIT_REPO")
    assert gate < code.index("assert _rc == 0") < call_pip < call_gpu < call_dl
    assert code.index("assert START in START_OPTIONS") < call_pip
    assert "training_gate.py" not in code                                                       # the pilot's own gate, never the v20 dataset's
    for n, line in enumerate(code.split("\n"), 1):
        assert not line.lstrip().startswith(("!", "%")), (n, line[:60])


@pytest.mark.parametrize("arm", ["A", "B"])
def test_the_pinned_dataset_hashes_are_the_real_files(arm):
    code = _code(arm)
    pins = MT.dataset_pins(arm)
    d = DIRS[arm]
    assert pins["train"] == BP.sha_file(os.path.join(d, "train.jsonl")) and pins["valid"] == BP.sha_file(os.path.join(BP.V20, "valid.jsonl")) and pins["dataset"] == AD.dataset_sha256(d)
    for k in ("PILOT_TRAIN_SHA256", "PILOT_VALID_SHA256", "PILOT_DATASET_SHA256"):
        assert re.search(r'^%s = "[0-9a-f]{64}"' % k, code, re.M)
    assert 'APPROVED_DATASET_SHA256 = "%s"' % pins["dataset"] in code and 'PILOT_DATASET_SHA256 = "%s"' % pins["dataset"] in code
    assert "V20_DATASET_SHA256" not in code and BP.sha_file(os.path.join(BP.V20, "train.jsonl")) not in code            # v20's train is not what this cell trains on


@pytest.mark.parametrize("arm", ["A", "B"])
def test_the_start_adapter_is_the_pinned_v20_and_anything_else_refuses(arm):
    code = _code(arm)
    block = re.search(r"^# THE START ADAPTER.*?^INIT_SUBDIR, INIT_REVISION, INIT_SAFETENSORS_SHA256 = [^\n]*", code, re.S | re.M).group(0)
    g = {}
    exec(block, g)
    assert g["INIT_REVISION"] == MT.V20_REVISION and g["INIT_SAFETENSORS_SHA256"] == MT.V20_WEIGHTS_SHA256 and g["INIT_SUBDIR"] == "adapter_v20"
    for bad in ("None", '"v19"', '"v18"', '"v17"'):
        with pytest.raises(AssertionError, match="start adapter is not one of"):
            exec(block.replace('START = "v20"', "START = " + bad), {})
    status = open(os.path.join(REPO, "docs", "decisions", "2026-12-22_v20_status_before_stage2.md"), encoding="utf-8").read()
    assert MT.V20_REVISION in status and MT.V20_WEIGHTS_SHA256 in status                       # the pins are the recorded ones, not retyped values
    assert 'INIT_REPO = "%s"' % MT.V20_REPO in code


@pytest.mark.parametrize("arm", ["A", "B"])
def test_no_write_path_or_repo_of_v17_through_v20_survives(arm):
    code = _code(arm)
    assert 'ADAPTER_REPO = "%s"' % MT.PILOT_REPO in code and MT.PILOT_REPO not in (MT.V20_REPO,)
    assert 'PUSH_SUBDIR, FINAL_SUBDIR = "checkpoints_pilot_%s/latest", "adapter_pilot_%s"' % (arm, arm) in code and 'MARKER_PATH = "checkpoints_pilot_%s/stop_rule.json"' % arm in code
    for stale in ('"checkpoints_v20/latest"', '"adapter_v20", "checkpoints_v20', 'FINAL_SUBDIR = "adapter_v20"', "checkpoints_v19", "adapter_v19", 'NEW_REPO = "%s"' % MT.V20_REPO):
        assert stale not in code, stale
    other = "B" if arm == "A" else "A"
    assert "pilot_" + other not in code                                                         # an arm's cell cannot write the other arm's folders


@pytest.mark.parametrize("arm", ["A", "B"])
def test_the_recipe_and_the_forgetting_guard_are_unchanged_and_the_cadence_fits_69_steps(arm):
    code = _code(arm)
    for line in ("LEARNING_RATE = 5e-5", "EPOCHS = 1", "LORA_R, LORA_ALPHA, LORA_DROPOUT = 32, 64, 0.05", "GLOBAL_BATCH_ROWS = 16", "MAX_SEQ = 2560", "SEED = 17", "RESUME_OPTIMIZER = True", "CLEAN_STOP_VALUE = 0.0695", "STOP_EVAL_LOSS = CLEAN_STOP_VALUE"):
        assert line in code, line
    assert 1104 // 16 == MT.STEPS == 69 and "EVAL_EVERY = 23 " in code and "SAVE_EVERY = 23 " in code and MT.STEPS % MT.EVAL_EVERY == 0
    ns = {}
    for name in ("EVAL_IDS", "INFO_EVAL_IDS"):
        ns[name] = eval(re.search(r"^%s = (\[[^\]]*\])" % name, code, re.M).group(1))
    ids = {json.loads(l)["id"] for l in open(os.path.join(DIRS[arm], "valid.jsonl"), encoding="utf-8") if l.strip()}
    assert len(ns["EVAL_IDS"]) == 121 and set(ns["EVAL_IDS"]) <= ids and len(ns["INFO_EVAL_IDS"]) == 300 and set(ns["INFO_EVAL_IDS"]) <= ids


def _embedded_patch_worker(arm):
    code = _code(arm)
    m = re.search(r"^def patch_worker\(.*?^    return s\n", code, re.S | re.M)
    g = {"NEW_REPO": MT.PILOT_REPO}
    exec(m.group(0), g)
    return g["patch_worker"]


def _worker_text():
    return open(os.path.join(REPO, "scripts", "qwen17", "train_worker.py"), encoding="utf-8", newline="").read().replace("\r\n", "\n")


@pytest.mark.parametrize("arm", ["A", "B"])
def test_patch_worker_refuses_a_worker_that_changed_under_it(arm):
    pw = _embedded_patch_worker(arm)
    src = _worker_text()
    pw(src, MT.PILOT_REPO)
    for needle in ('V17_REPO = "prospAprospA007/africa-giants-adapter-v17"\n', '    assert lab in ("v18", "v19"), lab'):
        with pytest.raises(AssertionError, match="worker patch"):
            pw(src.replace(needle, "# removed\n" if needle.startswith("V17") else "    pass"), MT.PILOT_REPO)


def test_the_patched_worker_writes_only_the_pilot_repo_under_its_own_arm_paths(tmp_path):
    for arm in "AB":
        patched = _embedded_patch_worker(arm)(_worker_text(), MT.PILOT_REPO)
        other = "B" if arm == "A" else "A"
        snippet = """
import json
ok = lambda f: (f(), True)[1]
def refused(f):
    try:
        f()
    except AssertionError:
        return True
    return False
m.CFG.update({"mode": "topup"})
out = {
 "own_final_ok": ok(lambda: m.topup_path_guard("adapter_pilot_%(a)s")),
 "own_ckpt_ok": ok(lambda: m.topup_path_guard("checkpoints_pilot_%(a)s/latest")),
 "own_marker_ok": ok(lambda: m.topup_path_guard("checkpoints_pilot_%(a)s/stop_rule.json")),
 "other_arm_refused": refused(lambda: m.topup_path_guard("adapter_pilot_%(o)s")) and refused(lambda: m.topup_path_guard("checkpoints_pilot_%(o)s/latest")),
 "v20_refused": refused(lambda: m.topup_path_guard("adapter_v20")) and refused(lambda: m.topup_path_guard("checkpoints_v20/latest")),
 "v19_refused": refused(lambda: m.topup_path_guard("adapter_v19")),
 "root_refused": refused(lambda: m.topup_path_guard(".")),
 "pilot_repo_ok": ok(lambda: m.upload_guard(%(repo)r, "topup")),
 "v20_repo_refused": refused(lambda: m.upload_guard("prospAprospA007/africa-giants-adapter-v20", "topup")),
 "v17_repo_refused": refused(lambda: m.upload_guard("prospAprospA007/africa-giants-adapter-v17", "topup")),
}
print("RESULT " + json.dumps(out))
""" % {"a": arm, "o": other, "repo": MT.PILOT_REPO}
        p = subprocess.run([sys.executable, "-I", "-c", "import sys, types\nsrc = sys.stdin.read()\nm = types.ModuleType('w')\nexec(compile(src, 'w', 'exec'), m.__dict__)\n" + snippet], input=patched, capture_output=True, text=True, timeout=300)
        if p.returncode != 0 and "No module named" in p.stderr:
            pytest.skip("torch is not importable here: " + p.stderr.strip().splitlines()[-1])
        assert p.returncode == 0, p.stderr[-800:]
        out = json.loads([l for l in p.stdout.splitlines() if l.startswith("RESULT ")][0][7:])
        assert all(out.values()), out


@pytest.mark.parametrize("arm", ["A", "B"])
def test_the_not_a_candidate_marker_is_uploaded_before_training_and_can_write_nothing_else(arm):
    code = _code(arm)
    assert code.index("    put_not_a_candidate_markers()") < code.index("    RESUME_PATH = find_resume()") < code.index('    launch(phase="full", resume_path=RESUME_PATH)')
    assert code.count("put_not_a_candidate_markers()") >= 3                                       # defined once, called before and after the worker
    m = re.search(r"^def put_not_a_candidate_markers\(\):.*?^    print\(\"NOT_A_CANDIDATE", code, re.S | re.M).group(0)
    assert m.count("upload_file(") == 1 and "path_in_repo=sub + \"/NOT_A_CANDIDATE.txt\"" in m and "assert ADAPTER_REPO == PILOT_REPO" in m and "folders == (" in m
    # planted: the function REFUSES when the repo or a folder is not the pilot's
    fn = re.search(r"^def put_not_a_candidate_markers\(\):.*?^    print\(\"NOT_A_CANDIDATE[^\n]*", code, re.S | re.M).group(0)
    calls = []

    class FakeApi:
        def __init__(self, token=None):
            pass

        def create_repo(self, *a, **k):
            calls.append(("create", a, k))

        def upload_file(self, **k):
            calls.append(("upload", k["path_in_repo"], k["repo_id"]))
    import types
    fake = types.ModuleType("huggingface_hub")
    fake.HfApi = FakeApi
    sys.modules["huggingface_hub"] = fake
    try:
        base = {"PILOT_REPO": MT.PILOT_REPO, "ADAPTER_REPO": MT.PILOT_REPO, "PUSH_SUBDIR": "checkpoints_pilot_%s/latest" % arm, "FINAL_SUBDIR": "adapter_pilot_%s" % arm, "hf_token": lambda: "t",
                "NOT_A_CANDIDATE_TEXT": "x"}
        g = dict(base)
        exec(fn, g)
        g["put_not_a_candidate_markers"]()
        assert [c[1] for c in calls if c[0] == "upload"] == ["checkpoints_pilot_%s/NOT_A_CANDIDATE.txt" % arm, "adapter_pilot_%s/NOT_A_CANDIDATE.txt" % arm] and {c[2] for c in calls if c[0] == "upload"} == {MT.PILOT_REPO}
        for bad in ({"ADAPTER_REPO": MT.V20_REPO}, {"FINAL_SUBDIR": "adapter_v20"}, {"PUSH_SUBDIR": "checkpoints_v20/latest"}):
            calls.clear()
            g = dict(base, **bad)
            exec(fn, g)
            with pytest.raises(AssertionError):
                g["put_not_a_candidate_markers"]()
            assert not any(c[0] == "upload" for c in calls)
    finally:
        sys.modules.pop("huggingface_hub", None)


# =============================================================== the eval cell
def test_the_committed_eval_cell_is_exactly_what_the_generator_writes():
    assert ME.main(["--check"]) == 0


def test_the_eval_cell_refuses_before_any_side_effect_and_the_refusals_are_planted():
    code = ME.derive()
    prefix = code[:code.index("def _sh(")]
    with pytest.raises(AssertionError, match="SPOT-SAMPLE"):
        exec(prefix, {})                                                                          # as committed: the spot-sample is not recorded done
    done = prefix.replace("SPOT_SAMPLE_DONE = False", "SPOT_SAMPLE_DONE = True")
    with pytest.raises(AssertionError, match="not pinned"):
        exec(done, {})                                                                            # adapters A / B are not pinned yet
    pinned = done.replace('"revision": "", "sha256": ""', '"revision": "%s", "sha256": "%s"' % ("a" * 40, "b" * 64))
    exec(pinned, {})                                                                              # POSITIVE CONTROL: everything pinned and the spot-sample done: the refusals pass
    with pytest.raises(AssertionError, match="DROP_ITEMS"):
        exec(pinned.replace(re.search(r"^DROP_ITEMS = .*$", pinned, re.M).group(0), 'DROP_ITEMS = ["bogus"]'), {})
    with pytest.raises(AssertionError, match="not pinned"):
        exec(pinned.replace("a" * 40, "short"), {})
    with pytest.raises(AssertionError, match="pilot repo only"):
        exec(pinned.replace('"A": {"repo": "%s"' % MT.PILOT_REPO, '"A": {"repo": "%s"' % MT.V20_REPO), {})
    i = code.index("assert SPOT_SAMPLE_DONE is True")
    assert all(code.index(x) > i for x in ("git\", \"clone", "ensure_packages()\n", "nvidia-smi", "snapshot_download(", "import torch"))


def test_the_eval_cell_is_frames_only_writes_after_every_prompt_and_publishes_nothing():
    code = ME.derive()
    assert ".generate(" not in code and "do_sample" not in code and "max_new_tokens" not in code                      # NO generation: one forward pass
    loop = code[code.index("for name in (\"v20\",) + tuple(RUN_ARMS):"):code.index("# ===== the pre-registered scoring")]
    assert "save()" in loop and loop.index("done[p[\"prompt_id\"]] =") < loop.index("save()")                           # written after EVERY prompt
    for banned in ("upload_file", "push_to_hub", "HfApi", "create_repo", "upload_folder", "delete_"):
        assert banned not in code, banned
    assert 'json.load(open(OUT_JSON, encoding="utf-8")).get("rows", {})' in code and "verdict" not in code[code.index("ROWS = {}"):code.index("def save()")]      # a resume restores measurements only
    assert "S.score(" in code and "import score_pilot_v21p" in code
    assert "sealed" not in code.lower()                                                                                        # reads no sealed file
    print_lines = [l for l in code.split("\n") if l.lstrip().startswith("print(")]
    assert not any('["question"]' in l or "messages" in l or "question_sw" in l for l in print_lines)                   # never prints a DEV question


def test_the_eval_cell_pins_the_dev_files_and_the_baseline():
    code = ME.derive()
    d = os.path.join(REPO, "eval", "dev_v21")
    assert 'DEV_JSONL_SHA256 = "%s"' % BP.sha_file(os.path.join(d, "dev_v21.jsonl")) in code and 'DEV_ITEMS_SHA256 = "%s"' % BP.sha_file(os.path.join(d, "dev_v21_items.json")) in code
    assert '"v20": {"repo": "%s", "subdir": "adapter_v20", "revision": "%s", "sha256": "%s"}' % (MT.V20_REPO, MT.V20_REVISION, MT.V20_WEIGHTS_SHA256) in code


def test_the_frame_token_logic_handles_the_label_split_on_a_stub_tokenizer():
    """The cell's `frame` must find the single token where `true` and `false` diverge. Executed on a stub tokenizer (the real one is not loaded here): a shared prefix, one differing token."""
    code = ME.derive()
    fn = re.search(r"^def frame\(messages\):.*?^    return t\[:d\], t\[d\], f\[d\]\n", code, re.S | re.M).group(0)

    class Tok:
        def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=True, enable_thinking=False):
            return "P"

        def __call__(self, text, add_special_tokens=False):
            table = {"true": [101], "false": [202]}
            ids = [ord(c) for c in text.rsplit(" ", 1)[0]] + table[text.rsplit(" ", 1)[1]]
            return {"input_ids": ids}
    g = {"tok": Tok()}
    exec(fn, g)
    prefix, it, if_ = g["frame"]([{"role": "user", "content": "x"}])
    assert (it, if_) == (101, 202) and prefix == [ord(c) for c in 'P{"covers":']

    class SameTok(Tok):
        def __call__(self, text, add_special_tokens=False):
            return {"input_ids": [1, 2, 3]}
    g["tok"] = SameTok()
    with pytest.raises(StopIteration):
        g["frame"]([])                                                                              # identical continuations: no divergence, refused rather than guessed


# =============================================================== the DEV spot-sample sheet
def test_the_dev_spot_sample_sheet_has_30_items_in_3_batches_and_empty_verdicts():
    doc = open(os.path.join(REPO, "docs", "review", "dev_v21_spot_sample.md"), encoding="utf-8").read()
    ids = json.load(open(os.path.join(REPO, "eval", "dev_v21", "spot_sample_ids.json"), encoding="utf-8"))
    items = {i["item_id"]: i for i in json.load(open(os.path.join(REPO, "eval", "dev_v21", "v1_superseded", "dev_v21_items.json"), encoding="utf-8"))["items"]}      # the spot-sample was drawn from the FIRST freeze
    assert ids["seed"] == 20261225 and len(ids["ids"]) == 30 and set(ids["ids"]) <= set(items) and [len(b) for b in ids["batches"]] == [10, 10, 10]
    assert collections.Counter(items[i]["kind"] for i in ids["ids"]) == {"answer": 22, "abstain": 8}
    assert len(re.findall(r"^## Batch \d of 3$", doc, re.M)) == 3 and len(re.findall(r"^### dev21_\d{3}", doc, re.M)) == 30
    assert len(re.findall(r"^- \*\*Founder verdict:\*\* \S", doc, re.M)) == 30                                    # every verdict is recorded (founder + advisor, 2026-12-25)
    bad = [m.group(1) for m in re.finditer(r"^### (dev21_\d+).*?^- \*\*Founder verdict:\*\* (\S+)", doc, re.M | re.S) if m.group(2) == "BAD-LABEL"]
    assert bad == ["dev21_041", "dev21_058", "dev21_011", "dev21_073", "dev21_175"] or sorted(bad) == sorted(["dev21_041", "dev21_058", "dev21_011", "dev21_073", "dev21_175"])
    assert len({items[i]["topic"] for i in ids["ids"]}) >= 15 and len({items[i]["register"] for i in ids["ids"]}) >= 3
    for i in ids["ids"]:
        assert items[i]["question"] in doc and ("`covers = false`" in doc)
    for b, batch in enumerate(ids["batches"], 1):
        sec = doc.split("## Batch %d of 3" % b)[1].split("## Batch")[0]
        assert all(i in sec for i in batch)


def test_the_dev_files_are_pinned_on_LF_bytes_the_committed_blob_and_what_a_linux_clone_gets():
    """MEASURED 2026-12-25: the Windows working copies of the two DEV files were CRLF while the committed blobs are LF, so a sha taken from the working copy would never match the Kaggle clone (the eval cell would refuse)."""
    d = os.path.join(REPO, "eval", "dev_v21")
    for fn in ("dev_v21.jsonl", "dev_v21_items.json"):
        b = open(os.path.join(d, fn), "rb").read()
        assert chr(13).encode() not in b, fn
        blob = subprocess.run(["git", "show", ":eval/dev_v21/" + fn], cwd=REPO, capture_output=True, timeout=60).stdout
        if blob:                                                                                  # staged / committed blob
            assert hashlib.sha256(blob).hexdigest() == hashlib.sha256(b).hexdigest(), fn
    assert len(BP.jl(os.path.join(d, "dev_v21.jsonl"))) == 582 and len(BP.jl(os.path.join(d, "v1_superseded", "dev_v21.jsonl"))) == 630


# =============================================================== the D1 correction of the sealed diagnosis
FORBIDDEN = ("NSSF_split_triggers", "employer-only 20/0", "figurative expression", "employee threatening", "foreign-tax question", "family question", "dispute threat", "detector matched the constants",
             "colloquial amounts not extracted", "a rate question answered with a clarification", "a wrong fixed statement", "WCF accident-reporting value")


def test_the_committed_v21_phase0_files_hold_no_per_item_description_of_a_sealed_item():
    files = [os.path.join(REPO, "docs", "decisions", "2026-12-24_v21_phase0_root_causes.md"), os.path.join(REPO, "eval", "controls", "v21_phase0", "sealed_v20_diagnosis.py"),
             os.path.join(REPO, "eval", "controls", "v21_phase0", "sealed_v20_diagnosis_out.json"), os.path.join(REPO, "PROGRESS.md")]
    for p in files:
        t = open(p, encoding="utf-8").read()
        for f in FORBIDDEN:
            assert f not in t, (os.path.basename(p), f)
    out = json.load(open(files[2], encoding="utf-8"))
    assert all(set(r) == {"code", "fix", "expected", "retrieval_evidence"} and r["expected"] in ("PRESENT", "ABSENT", "UNCLEAR", "NA") for r in out["rows"].values())      # no per-item index keys
    texts = []

    def walk(o):
        if isinstance(o, dict):
            [walk(v) for v in o.values()]
        elif isinstance(o, list):
            [walk(v) for v in o]
        elif isinstance(o, str):
            texts.append(o)
    walk(out["other"])
    assert all(len(t) < 40 for t in texts)                                                      # codes and short class labels only
    assert out["fix_type_totals"] == {"AB": 20, "AS": 5, "GJ": 5, "IC": 14, "PC": 4, "RT": 13, "SH": 4, "UNCL": 1}      # the totals did not move
    doc = open(files[0], encoding="utf-8").read()
    assert "Git history keeps the earlier wording" in doc and "REAL-USER REGISTER GAP" in doc


def test_the_forbidden_phrase_check_is_not_inert():
    assert any(f in "the served row NSSF_split_triggers says" for f in FORBIDDEN)


def test_the_register_gap_is_carried_into_e1_e3_and_e5():
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-24_v21_phase0_root_causes.md"), encoding="utf-8").read()
    for head, nxt in (("### E1.", "### E2."), ("### E3.", "### E4."), ("### E5.", "### E6.")):
        sec = doc[doc.index(head):doc.index(nxt)]
        assert "eal-user-register" in sec or "real-user register" in sec.lower(), head
    assert "26 of the 66" in doc and "4 of 119" in doc and "2 of 6,199" in doc


def test_dev21_041_is_restored_in_r3_and_the_eval_cell_drops_nothing_by_default():
    # dropped 2026-12-25, restored 2026-12-27 (advisor: its rebuilt facts do not answer); DROP_ITEMS is empty until a later read marks an item BAD
    assert "DROP_ITEMS = []" in ME.derive()
    items = json.load(open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    assert "dev21_041" in {i["item_id"] for i in items if i["kind"] == "abstain"}


def test_the_pilot_review_sheet_matches_the_gate_samples_and_has_empty_verdicts():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "qwen17"))
    import make_pilot_review_sheet as RS
    text = RS.render()
    assert open(RS.OUT, encoding="utf-8", newline="").read() == text
    assert text.count("**Founder verdict:** \n") == 60
    for arm in ("A", "B"):
        ids = json.load(open(os.path.join(RS.ROOT, "docs", "founder_sample_pilot_%s.json" % arm), encoding="utf-8"))["original_draw"]["ids"]
        assert len(ids) == 30 and all("`%s`" % i in text for i in ids)


# =============================================================== the abstain-label audit (phase 0d, no model)
def test_the_abstain_label_audit_is_reproducible_and_its_calibration_and_hold_are_recorded():
    out = json.load(open(os.path.join(REPO, "eval", "controls", "v21_phase0", "abstain_label_audit_out.json"), encoding="utf-8"))
    cal = out["calibration_on_dev_spot_sample"]
    assert cal["false_flags_on_known_ok"] == "0 of 2" and cal["recall_on_known_bad"] == "3 of 5"            # recorded as measured, never tuned
    assert set(cal["known_bad"]) == {"dev21_041", "dev21_058", "dev21_011", "dev21_073", "dev21_175"}
    assert out["counts"]["v20_train"]["abstain_rows"] == 464 and out["counts"]["v19_train"]["abstain_rows"] == 654
    sheet = open(os.path.join(REPO, "docs", "review", "abstain_label_audit_sample.md"), encoding="utf-8").read()
    assert len(re.findall(r"^### \d+\. `", sheet, re.M)) == 40 and len(re.findall(r"^- \*\*Founder verdict:\*\* $", sheet, re.M)) == 40
    assert len(re.findall(r"^## Batch \d of 4$", sheet, re.M)) == 4 and "CONTROL (unflagged)" in sheet
    assert "ON HOLD" in open(os.path.join(REPO, "docs", "review", "pilot_samples_for_review_v2.md"), encoding="utf-8").read()
    # the valid file was not touched: byte-identical to the one the v20 bundle pinned
    assert BP.jl(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"))[0]["id"]


def test_the_dev_abstain_rebuild_is_clean_under_its_own_rule_and_does_not_touch_the_frozen_files():
    c = json.load(open(os.path.join(REPO, "eval", "dev_v21", "dev_v21_abstain_rebuilt_candidate.json"), encoding="utf-8"))
    assert c["report"]["frozen_abstain_items"] == 53 and c["report"]["rebuilt_items"] + c["report"]["dropped_items"] == 53
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import non_answering as NAm
    NA = NAm.Checker()
    for o in c["items"]:
        for k in ("1", "2", "3"):
            ks = o["shapes"][k]["fact_keys"]
            assert len(ks) == int(k)
            f = NA.set_flags(o["question"], [NA.T[x] for x in ks], o["source_id"], None)
            assert not f["reasons"] and f["content_word_cover"] < 0.5, (o["item_id"], k)
    doc = open(os.path.join(REPO, "docs", "review", "dev_v21_abstain_full_review.md"), encoding="utf-8").read()
    assert doc.count("Founder verdict") == len(c["items"]) and all(o["item_id"] in doc for o in c["items"])
    assert len(BP.jl(os.path.join(REPO, "eval", "dev_v21", "dev_v21.jsonl"))) == 582                                # the DEV set r2 (re-frozen after the full review)


def test_the_arm_a_abstain_review_sheet_is_20_random_renders_in_two_batches():
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import make_pilot_armA_abstain_review as RV
    text = open(RV.OUT, encoding="utf-8", newline="").read()                                  # the sheet the advisor read (2026-12-27: 20 of 20 OK); a historical record, no longer regenerated byte for byte
    rows = {r["id"]: r for r in BP.jl(os.path.join(DIRS["A"], "train.jsonl"))}
    shown_ids = re.findall(r"^### `([^`]+)`", text, re.M)
    assert len(shown_ids) == 20 and all(i in rows for i in shown_ids), "none of the 20 rows the advisor read was dropped by the second-round rebuild"
    for i in shown_ids:                                                                          # and each is still exactly what the advisor read: the question and every shown fact, in order
        assert "- **Question:** " + rows[i]["question"] in text
        for n, f in enumerate(BP.shown(rows[i]), 1):
            assert re.search(r"- \*\*Fact %d[^:]*:\*\* %s" % (n, re.escape(f.replace(chr(10), ' '))), text), (i, n)
    assert text.count("Founder verdict") == 20 and len(re.findall(r"^## Batch \d of 2$", text, re.M)) == 2
    old = open(os.path.join(REPO, "docs", "review", "pilot_armA_abstain_renders_review_v1_verdicts.md"), encoding="utf-8").read()
    assert old.count("Founder verdict:** BAD") == 4 and old.count("Founder verdict:** AMBIGUOUS") == 6 and old.count("Founder verdict:** OK") == 92       # the advisor's verdicts on the first 102 renders


def test_the_dev_set_r3_is_the_read_ok_abstain_items_plus_all_answer_items_with_dev21_041_restored():
    items = json.load(open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    ab = {i["item_id"] for i in items if i["kind"] == "abstain"}
    out = {"dev21_002", "dev21_049", "dev21_089", "dev21_114", "dev21_075", "dev21_108", "dev21_103", "dev21_105", "dev21_134", "dev21_175", "dev21_176"}
    assert len(ab) == 37 and "dev21_041" in ab and not (ab & out)
    v1 = json.load(open(os.path.join(REPO, "eval", "dev_v21", "v1_superseded", "dev_v21_items.json"), encoding="utf-8"))["items"]
    assert [i for i in v1 if i["kind"] == "answer"] == [i for i in items if i["kind"] == "answer"]                      # the answer items are exactly the first freeze's
    cand = {c["item_id"]: c for c in json.load(open(os.path.join(REPO, "eval", "dev_v21", "dev_v21_abstain_rebuilt_candidate.json"), encoding="utf-8"))["items"]}
    for i in items:
        if i["kind"] == "abstain":
            assert [i["shapes"][k]["fact_keys"] for k in "123"] == [cand[i["item_id"]]["shapes"][k]["fact_keys"] for k in "123"]
    doc = open(os.path.join(REPO, "docs", "review", "dev_v21_abstain_full_review.md"), encoding="utf-8").read()
    assert doc.count("Founder verdict:** OK") == 37 and doc.count("Founder verdict:** BAD-LABEL") == 4 and doc.count("Founder verdict:** PARTIAL") == 2 and doc.count("Founder verdict:** AMBIGUOUS") == 5


def test_the_an11_and_partial_valid_review_sheets_match_their_generator():
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import make_v21_review_sheets as RS
    for fn, f in RS.OUTS.items():
        assert open(os.path.join(REPO, "docs", "review", fn), encoding="utf-8", newline="").read() == f(), fn
    assert RS.OUTS["partial_valid_candidates.md"]().count("Founder verdict") == 15 and RS.OUTS["an11_abstain_rows_review.md"]().count("Founder verdict") == 14
    assert open(BP.V20 + "/valid.jsonl", "rb").read() == open(BP.ARM_DIRS["A"] + "/valid.jsonl", "rb").read()           # the valid file is only READ: byte for byte v20's


def test_the_v21_do_not_carry_rows_are_real_abstain_rows_of_v19_and_v20_train():
    d = json.load(open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))
    assert set(d["clear_bad_abstain_do_not_carry"]) == {"q17_15374", "q17_15461", "q17_15454"}
    for ds in ("v19", "v20"):
        rows = {x["id"]: x for x in BP.jl(os.path.join(REPO, "datasets", "qwen17_" + ds, "train.jsonl"))}
        for i in list(d["clear_bad_abstain_do_not_carry"]):
            assert i in rows and BP.cov(rows[i]) is False and rows[i]["rule_id"] == "AN11", (ds, i)
    assert len(d["rule_family_note"]["AN11_abstain_ids_in_v19_v20_train"]) >= 3


def test_the_partial_coverage_impact_counts_are_reproducible_and_the_five_spurious_tail_ids_are_in_the_gate_replies():
    out = json.load(open(os.path.join(REPO, "eval", "controls", "v21_phase0", "partial_coverage_impact_out.json"), encoding="utf-8"))
    g = out["gate400"]
    assert set(g["founder_named_spurious_tail_ids"]) == {"eval_120", "eval_159", "eval_268", "eval_381", "eval_382"} and set(g["founder_named_spurious_tail_ids"]) <= set(g["S1_line_and_NOT_multi_part"])
    assert g["reply_carries_an_S1_line"]["n"] == 14 and g["multi_part_by_frame"]["n"] == 14
    assert out["valid"]["gold_covers_true_with_S1_line"]["n"] == 68


def test_the_an11_verdicts_of_2026_12_27_are_recorded_and_only_the_seven_ok_rows_are_carried():
    d = json.load(open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))
    a = d["an11_review_2026_12_27"]
    assert set(a["carry_ok_abstain"]) == {"q17_02795", "q17_02801", "q17_02841", "q17_02849", "q17_15278", "q17_15285", "q17_15311"}
    assert set(a["do_not_carry_bad_label"]) == {"q17_15391", "q17_15460"} and set(a["do_not_carry_ambiguous"]) == {"q17_02807", "q17_02809", "q17_15396", "q17_15399", "q17_15405"}
    assert len(d["do_not_carry_all_ids"]) == 10 and not (set(d["do_not_carry_all_ids"]) & set(a["carry_ok_abstain"]))
    assert set(a["carry_ok_abstain"]) | set(d["do_not_carry_all_ids"]) == set(d["rule_family_note"]["AN11_abstain_ids_in_v19_v20_train"])


def test_the_partial_overlay_relabels_exactly_three_rows_and_leaves_every_valid_file_untouched():
    ov = json.load(open(os.path.join(REPO, "eval", "controls", "v21_phase0", "partial_valid_overlay.json"), encoding="utf-8"))
    assert set(ov["relabel_to_covers_true_partial"]) == {"q17_02122", "q17_02123", "q17_06152"} and len(ov["stay_abstain"]) == 12
    assert not (set(ov["stay_abstain"]) & set(ov["relabel_to_covers_true_partial"]))
    v20 = open(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"), "rb").read()
    assert hashlib.sha256(v20).hexdigest() == ov["valid_sha256"]
    rows = {r["id"]: r for r in (json.loads(l) for l in v20.decode("utf-8").splitlines() if l.strip())}
    assert all(rows[i]["covers"] is False for i in ov["relabel_to_covers_true_partial"])        # the file still says ABSTAIN: the relabel lives only in the overlay
    for arm in ("A", "B"):
        assert open(os.path.join(REPO, "datasets", "qwen17_pilot_v21p_" + arm, "valid.jsonl"), "rb").read() == v20
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-26_partial_coverage_measurement_impact.md"), encoding="utf-8").read()
    sec = doc[doc.index("## 6. SIGNED BY THE FOUNDER, 2026-12-27"):]
    for needle in ("q17_02122", "q17_02123", "q17_06152", "re-judged live score becomes the bar", ">= 0.80", "live2_07", "N1 and N2 denominators", "has NOT been run"):
        assert needle in sec, needle


def test_the_eval_cells_own_dev_count_assertion_matches_the_frozen_dev_r3_files():
    """FOUND 2026-12-27 by reading the cell: it still asserted 630 prompts / 210 items (the first freeze) after the pins moved to DEV r3, so it would have crashed after the pin check on the real run. Planted: the
    committed cell is compared with the frozen files' own counts, not with a number typed here."""
    cell = open(os.path.join(REPO, "kaggle", "RUN_PILOT_EVAL_V21P_2026_12_25.md"), encoding="utf-8").read()
    n_prompts = len(BP.jl(os.path.join(REPO, "eval", "dev_v21", "dev_v21.jsonl")))
    n_items = len(json.load(open(os.path.join(REPO, "eval", "dev_v21", "dev_v21_items.json"), encoding="utf-8"))["items"])
    assert "assert len(PROMPTS) == %d and len(ITEMS) == %d," % (n_prompts, n_items) in cell
    assert "%d forward passes per adapter x 3 adapters = %s single passes" % (n_prompts, format(3 * n_prompts, ",")) in cell
