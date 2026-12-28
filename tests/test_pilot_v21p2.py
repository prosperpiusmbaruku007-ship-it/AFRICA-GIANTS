# -*- coding: utf-8 -*-
"""v21 PILOT 2 (replay-mixed pilot; design docs/decisions/2026-12-28_v21_pilot2_design.md). Offline, no model. Every refusal is planted and has a positive control (R26)."""
import collections
import hashlib
import io
import json
import os
import re
import shutil
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
import build_pilot_v21p as BP  # noqa: E402
import build_pilot_v21p2 as B2  # noqa: E402
import pilot2_gate as P2  # noqa: E402

DIRS = B2.OUT_DIRS


def jl(p):
    return BP.jl(p)


# ---- the allocation ------------------------------------------------------------------------------------------------------------------------------------------------
def test_alloc_is_proportional_capped_and_exact():
    got = B2.alloc({"a": 100, "b": 100, "c": 3}, {"a": 60, "b": 30, "c": 10}, 50)
    assert sum(got.values()) == 50 and got["c"] <= 3 and got["a"] > got["b"] >= 1
    assert B2.alloc({"a": 5, "b": 5}, {"a": 1, "b": 1}, 10) == {"a": 5, "b": 5}                          # POSITIVE CONTROL: it can take everything
    with pytest.raises(AssertionError):
        B2.alloc({"a": 2, "b": 2}, {"a": 1, "b": 1}, 5)                                                    # asking for more than exists refuses, never silently short


# ---- the builder's sets are the ones the design names ---------------------------------------------------------------------------------------------------------------
def test_the_advisor_dropped_set_is_exactly_the_one_in_the_arm_builder_source():
    src = io.open(os.path.join(REPO, "scripts", "qwen17", "build_pilot_v21p.py"), encoding="utf-8").read()
    got = set()
    for name in ("BASE_DROPPED", "BASE_DROPPED_LATE", "AN12_DROPPED"):
        m = re.search(name + r" = \{(.*?)\}", src, re.S)
        got |= set(re.findall(r'"(q\d\d_\d+)"', m.group(1)))
    assert got == B2.ADVISOR_DROPPED and len(got) == 13


def test_replay_size_and_quotas_are_the_designed_ones():
    assert B2.N_WRITER == 705 and B2.N_UNDERSTAND == 758 and B2.N_REPLAY == 1463
    assert B2.WRITER_QUOTA == {(1, False): 376, (1, True): 94, (2, False): 188, (2, True): 47} and all(k[0] < 3 for k in B2.WRITER_QUOTA)


def _rows(a):
    return jl(os.path.join(DIRS[a], "train.jsonl"))


def test_both_arms_carry_the_arm_rows_byte_for_byte_and_one_identical_replay_set():
    for a in "AB":
        have = {l.rstrip("\n") for l in io.open(os.path.join(DIRS[a], "train.jsonl"), encoding="utf-8") if l.strip()}
        src = [l.rstrip("\n") for l in io.open(os.path.join(B2.ARM_SRC[a], "train.jsonl"), encoding="utf-8") if l.strip()]
        assert len(src) == 1104 and all(l in have for l in src), "the v21p arm rows must be in the pilot-2 train file byte for byte"
        assert len(_rows(a)) == 1104 + 1463
        assert hashlib.sha256(open(os.path.join(DIRS[a], "valid.jsonl"), "rb").read()).hexdigest() == BP.sha_file(os.path.join(BP.V20, "valid.jsonl")), "valid is v20's byte for byte"
    ra = sorted(l for l in io.open(os.path.join(DIRS["A"], "train.jsonl"), encoding="utf-8") if '"pilot2_replay": true' in l)
    rb = sorted(l for l in io.open(os.path.join(DIRS["B"], "train.jsonl"), encoding="utf-8") if '"pilot2_replay": true' in l)
    assert len(ra) == 1463 and ra == rb, "the replay set must be identical in both arms"


def test_every_replay_row_is_a_v20_train_row_plus_exactly_the_three_added_keys():
    v20 = {r["id"]: r for r in jl(os.path.join(BP.V20, "train.jsonl"))}
    rep = [r for r in _rows("A") if r.get("pilot2_replay")]
    for r in rep:
        base = {k: v for k, v in r.items() if k not in ("pilot_kind", "pilot2_replay", "pilot2_group")}
        assert base == v20[r["id"]] and r["pilot_kind"] == B2.REPLAY_KIND and r["pilot2_group"] == B2.group_of(r)


def test_the_replay_excludes_every_named_set_and_has_no_dev_overlap():
    rep = [r for r in _rows("A") if r.get("pilot2_replay")]
    dnc = set(json.load(io.open(B2.DNC, encoding="utf-8"))["do_not_carry_all_ids"])
    flagged = {x["id"] for x in json.load(io.open(B2.AUDIT_ROWS, encoding="utf-8"))["v20_train"] if x["reasons"]}
    arms = jl(os.path.join(B2.ARM_SRC["A"], "train.jsonl")) + jl(os.path.join(B2.ARM_SRC["B"], "train.jsonl"))
    arm_q = {BP.norm(r["question"]) for r in arms}
    ids = {r["id"] for r in rep}
    assert not ids & dnc and not ids & flagged and not {i.split("_k")[0] for i in ids} & B2.ADVISOR_DROPPED
    assert not [r for r in rep if BP.norm(r["question"]) in arm_q]
    dev = json.load(io.open(BP.DEV_ITEMS, encoding="utf-8"))["items"]
    ov = BP.overlap(_rows("A"), dev)
    assert ov["exact"] == 0 and ov["near_duplicate_jaccard_ge_0_7"] == 0 and ov["shared_8gram"] == 0 and len(dev) == 194


def test_the_replay_writer_part_is_shape_neutral_and_the_exposure_view_keeps_arm_a_balanced():
    rep = [r for r in _rows("A") if r.get("pilot2_replay")]
    w = collections.Counter((len(BP.shown(r)), BP.cov(r) is False) for r in rep if r["kind"] == "answer")
    assert dict(w) == {k: v for k, v in B2.WRITER_QUOTA.items()} and sum(1 for r in rep if r["kind"] == "understand") == 758
    ev, _a, _r = P2.exposure_view(DIRS["A"])
    assert [round(ev[k]["share"], 4) for k in "123"] == [0.2, 0.2, 0.1994]
    evb, _a, _r = P2.exposure_view(DIRS["B"])
    assert evb["1"]["share"] > 0.3 and evb["3"]["abstain_rows"] == 0, "the control keeps the shape association"


def test_the_manifest_matches_the_files_and_the_builder_check_reports_the_committed_bytes():
    man = json.load(io.open(B2.MANIFEST, encoding="utf-8"))
    rep = [r for r in _rows("A") if r.get("pilot2_replay")]
    assert man["ids"] == sorted(r["id"] for r in rep) and man["replay_rows_sha256"] == P2.replay_sha(rep) and man["n"] == 1463
    assert man["rules_in_v20_train_with_no_replay_row"] == ["AN13", "H02"]
    for a in "AB":
        assert json.load(io.open(os.path.join(DIRS[a], "build_report.json"), encoding="utf-8"))["replay_manifest_sha256"] == hashlib.sha256(open(B2.MANIFEST, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


# ---- the signature --------------------------------------------------------------------------------------------------------------------------------------------------
def _signed(tmp_path, design_text="D", addendum_text="A"):
    d, a = tmp_path / "design.md", tmp_path / "add.md"
    d.write_text(design_text, encoding="utf-8")
    a.write_text(addendum_text, encoding="utf-8")
    s = tmp_path / "sign.json"
    json.dump({"design_sha256": hashlib.sha256(design_text.encode()).hexdigest(), "addendum_sha256": hashlib.sha256(addendum_text.encode()).hexdigest(), "signed_by": "founder", "signed_date": "2026-12-29"}, open(s, "w"))
    return str(s), str(d), str(a)


def test_the_signature_is_refused_each_for_its_own_reason_and_accepted_when_whole(tmp_path):
    s, d, a = _signed(tmp_path)
    assert P2.signoff_problems(s, d, a) == []                                                                # POSITIVE CONTROL
    assert any("has not signed" in p for p in P2.signoff_problems(str(tmp_path / "none.json"), d, a))
    (tmp_path / "design.md").write_text("D edited", encoding="utf-8")
    assert any("design.md no longer matches" in p for p in P2.signoff_problems(s, d, a))
    s, d, a = _signed(tmp_path / ".." / "x") if False else _signed(tmp_path)
    (tmp_path / "add.md").write_text("A edited", encoding="utf-8")
    assert any("add.md no longer matches" in p for p in P2.signoff_problems(s, d, a))
    s, d, a = _signed(tmp_path)
    j = json.load(open(s))
    j["signed_by"] = "assistant"
    json.dump(j, open(s, "w"))
    assert any("not recorded as the founder's" in p for p in P2.signoff_problems(s, d, a))


def test_the_real_design_has_not_been_signed_by_the_assistant():
    """The signature is recorded only on the founder's reply. While it is absent the gate refuses for that reason; once the founder signs, it must pin the current files."""
    if os.path.exists(P2.SIGNOFF):
        assert P2.signoff_problems() == []
    else:
        assert "has not signed" in P2.signoff_problems()[0]


# ---- the replay sample ---------------------------------------------------------------------------------------------------------------------------------------------
def _replay():
    return [r for r in _rows("A") if r.get("pilot2_replay")]


def test_the_replay_sample_draw_is_reproducible_and_covers_every_group():
    rep = _replay()
    a, b = P2.draw_replay_sample(rep), P2.draw_replay_sample(rep)
    assert a == b and len(a) == 20 and len({i for i, _ in a}) == 20
    assert {g for _, g in a} == {r["pilot2_group"] for r in rep} and len({g for _, g in a}) == 10


def test_replay_sample_refusals_are_planted_each_for_its_own_reason(tmp_path):
    rep = _replay()
    sha = P2.replay_sha(rep)
    base = {"scope": "x", "replay_rows_sha256": sha, "seed": int(sha[:8], 16), "n": 20, "picks": [{"id": i, "group": g, "verdict": None} for i, g in P2.draw_replay_sample(rep)], "recorded_by": None, "recorded_date": None}

    def run(mutate):
        s = json.loads(json.dumps(base))
        mutate(s)
        p = tmp_path / "s.json"
        json.dump(s, open(p, "w"))
        return P2.replay_sample_problems(rep, str(p))

    def approve_all(s):
        for p in s["picks"]:
            p["verdict"] = "approve"
        s["recorded_by"], s["recorded_date"] = "founder", "2026-12-29"
    assert run(approve_all) == []                                                                            # POSITIVE CONTROL
    assert any("awaiting" in p for p in run(lambda s: None))                                                  # as drawn: all pending
    assert any("awaiting" in p for p in run(lambda s: (approve_all(s), s["picks"][0].update(verdict=None))))
    assert any("rejected:" in p for p in run(lambda s: (approve_all(s), s["picks"][3].update(verdict="reject: wrong"))))
    assert any("not recorded as the founder's" in p for p in run(lambda s: (approve_all(s), s.update(recorded_by="assistant"))))
    assert any("different replay set" in p for p in run(lambda s: (approve_all(s), s.update(replay_rows_sha256="0" * 64))))
    assert any("not the reproducible draw" in p for p in run(lambda s: (approve_all(s), s["picks"].reverse())))
    assert any("not drawn" in p for p in P2.replay_sample_problems(rep, str(tmp_path / "missing.json")))


# ---- the gate on the real directories and on planted copies -------------------------------------------------------------------------------------------------------------
def _audit_isolated(d):
    """P2.audit runs v20's audit setup, which sets CHIKE_V19_SOURCES, chdirs to the repo and points audit_dataset.OUTDIR at v20 (R40). Undo all three so that no later test in the same process sees them."""
    import audit_dataset as AD
    cwd, env, outdir = os.getcwd(), os.environ.get("CHIKE_V19_SOURCES"), AD.OUTDIR
    try:
        return P2.audit(d, write=True)
    finally:
        os.chdir(cwd)
        AD.OUTDIR = outdir
        if env is None:
            os.environ.pop("CHIKE_V19_SOURCES", None)
        else:
            os.environ["CHIKE_V19_SOURCES"] = env


def _clone(tmp_path, arm, mutate=None):
    d = tmp_path / ("qwen17_pilot_v21p2_" + arm)
    shutil.copytree(DIRS[arm], d)
    if mutate:
        rows = [json.loads(l) for l in io.open(d / "train.jsonl", encoding="utf-8") if l.strip()]
        rows = mutate(rows)
        with open(d / "train.jsonl", "wb") as f:
            f.write(B2.file_bytes(rows))
        _audit_isolated(str(d))
    else:
        _audit_isolated(str(d))
    return str(d)


def _recorded(tmp_path):
    """A signature and an approved replay sample, as the founder's reply would record them (the real files are never touched)."""
    s, _d, _a = _signed(tmp_path)
    j = json.load(open(s))
    j["design_sha256"], j["addendum_sha256"] = P2.sha_text(P2.DESIGN), P2.sha_text(P2.ADDENDUM)
    json.dump(j, open(s, "w"))
    return s, P2.REPLAY_SAMPLE


def test_the_real_directories_are_refused_for_exactly_the_one_remaining_founder_step_and_nothing_else():
    for a in "AB":
        ok, rep = P2.check(DIRS[a])
        sig = os.path.exists(P2.SIGNOFF)
        expect_refused = not sig
        assert ok != expect_refused, rep["problems"]
        kinds = {p.split(":")[0] for p in rep["problems"]}
        assert kinds <= {"signature"}, rep["problems"]


def test_POSITIVE_CONTROL_both_arms_clear_with_the_signature_and_the_replay_sample_recorded(tmp_path):
    s, sp = _recorded(tmp_path)
    for a in "AB":
        ok, rep = P2.check(DIRS[a], signoff=s, replay_sample=sp)
        assert ok, rep["problems"]
        assert rep["sample_rows"] == 29 and rep["audit_failures"] == 0 and rep["dev_overlap"]["exact"] == 0


def test_planted_defects_are_refused_each_for_its_own_reason(tmp_path):
    s, sp = _recorded(tmp_path)
    arm_ids = {r["id"] for r in jl(os.path.join(B2.ARM_SRC["A"], "train.jsonl"))}
    dnc = sorted(json.load(io.open(B2.DNC, encoding="utf-8"))["do_not_carry_all_ids"])[0]

    def run(name, mutate):
        d = _clone(tmp_path / name, "A", mutate) if (tmp_path / name).mkdir() is None else None
        return P2.check(d, signoff=s, replay_sample=sp)

    def alter_arm_row(rows):
        r = next(x for x in rows if x["id"] in arm_ids)
        r["answer"] = (r.get("answer") or "") + " x"
        return rows

    ok, rep = run("arm", alter_arm_row)
    assert not ok and any("byte for byte" in p for p in rep["problems"]), rep["problems"]

    def drop_replay_row(rows):
        i = next(i for i, x in enumerate(rows) if x.get("pilot2_replay"))
        return rows[:i] + rows[i + 1:]
    ok, rep = run("drop", drop_replay_row)
    assert not ok and any("replay rows, expected" in p or "provenance" in p for p in rep["problems"])

    def edit_replay_row(rows):
        r = next(x for x in rows if x.get("pilot2_replay"))
        r["question"] = r["question"] + " ?"
        return rows
    ok, rep = run("edit", edit_replay_row)
    assert not ok and any("manifest" in p or "not v20 train rows" in p for p in rep["problems"])

    def three_fact(rows):
        v20 = [x for x in jl(os.path.join(BP.V20, "train.jsonl")) if x["kind"] == "answer" and len(BP.shown(x)) == 3]
        victim = next(i for i, x in enumerate(rows) if x.get("pilot2_replay") and x["kind"] == "answer")
        rows[victim] = dict(v20[0], pilot_kind=B2.REPLAY_KIND, pilot2_replay=True, pilot2_group=B2.group_of(v20[0]))
        return rows
    ok, rep = run("three", three_fact)
    assert not ok and any("3-fact" in p or "manifest" in p for p in rep["problems"])

    def stale_audit(rows):
        return rows
    d = _clone(tmp_path / "stale", "A") if (tmp_path / "stale").mkdir() is None else None
    with open(os.path.join(d, "valid.jsonl"), "ab") as f:
        f.write(b"")
    rep0 = json.load(open(os.path.join(d, "audit_report.json")))
    rep0["dataset_sha256"] = "0" * 64
    json.dump(rep0, open(os.path.join(d, "audit_report.json"), "w"))
    ok, rep = P2.check(d, signoff=s, replay_sample=sp)
    assert not ok and any("different bytes" in p for p in rep["problems"])
    assert dnc  # the do-not-carry list is non-empty: the exclusion test above pins it for the real files


# ---- the cells -----------------------------------------------------------------------------------------------------------------------------------------------------
def test_the_committed_cells_match_their_generators_and_carry_the_designed_settings():
    import make_pilot2_train_cell as MC
    import make_pilot2_eval_cell as ME
    for a in "AB":
        src = MC.derive(a)
        have = io.open(MC.OUT[a], encoding="utf-8", newline="").read().replace("\r\n", "\n")
        assert have == MC.render_md(a, src), "the committed training cell drifted from its generator"
        pins = MC.dataset_pins(a)
        assert pins["train"] in src and pins["dataset"] in src
        assert "EVAL_EVERY = 12 " in src and "SAVE_EVERY = 24 " in src and "CLEAN_STOP_VALUE = 0.0695" in src and "LEARNING_RATE = 5e-5" in src and "EPOCHS = 1" in src
        assert "LORA_R, LORA_ALPHA, LORA_DROPOUT = 32, 64" in src and "WARMUP_RATIO = 0.03" in src and "MAX_SEQ = 2560" in src and "GLOBAL_BATCH_ROWS = 16" in src
        assert 'START = "v20"' in src and "pilot2_gate.py" in src and "checkpoints_pilot2_%s" % a in src and "adapter_pilot2_%s" % a in src
        assert 'checkpoints_pilot_%s' % a not in src and "adapter_pilot_%s" % a not in src and "scripts/qwen17/pilot_gate.py" not in src
        assert "len(INFO_EVAL_IDS) == 60" in src
    assert io.open(ME.OUT, encoding="utf-8", newline="").read().replace("\r\n", "\n") == ME.render_md(ME.derive())
    ev = ME.derive()
    assert "adapter_pilot2_A" in ev and "adapter_pilot2_B" in ev and "adapter_pilot_" not in ev and "SPOT_SAMPLE_DONE = False" in ev


def test_the_cells_carry_the_recipe_of_the_pilot_cell_unchanged():
    import make_pilot_train_cell as MT
    import make_pilot2_train_cell as MC
    keys = ("LORA_R, LORA_ALPHA", "LEARNING_RATE", "EPOCHS", "GLOBAL_BATCH_ROWS", "WARMUP_RATIO", "WEIGHT_DECAY", "MAX_SEQ", "SEED", "PER_DEVICE_BATCH", "CLEAN_STOP_VALUE")
    for a in "AB":
        p = {l.split("=")[0].strip(): l.split("#")[0] for l in MT.derive(a).split("\n") if any(l.startswith(k + " ") or l.startswith(k + ",") for k in keys)}
        q = {l.split("=")[0].strip(): l.split("#")[0] for l in MC.derive(a).split("\n") if any(l.startswith(k + " ") or l.startswith(k + ",") for k in keys)}
        assert p == q and len(p) >= 9


def test_the_frozen_prediction_thresholds_are_untouched_and_the_addendum_says_so():
    score = io.open(os.path.join(REPO, "scripts", "qwen17", "score_pilot_v21p.py"), encoding="utf-8").read()
    for frag in ("0.08", "0.05", "0.5", "0.90", "0.85", "0.03", "0.75"):
        assert frag in score
    add = io.open(P2.ADDENDUM, encoding="utf-8").read()
    for frag in ("every threshold unchanged", "1.084", "NOT REACHED", "INCONCLUSIVE with (iv) not evaluated", "burned", "scripts/qwen17/score_pilot_v21p.py is not touched"):
        assert frag in add.replace("`", "")


def test_the_bundle_maker_refuses_while_the_gate_does_not_clear(tmp_path):
    import make_pilot2_bundle as MB
    if not os.path.exists(P2.SIGNOFF):
        with pytest.raises(SystemExit) as e:
            MB.build("A", str(tmp_path / "b"))
        assert "REFUSED" in str(e.value) and not os.path.exists(tmp_path / "b" / "train.jsonl")


def test_the_drift_composition_artifact_matches_the_files_it_describes():
    d = json.load(io.open(os.path.join(REPO, "eval", "controls", "v21_phase0", "pilot_drift_composition_out.json"), encoding="utf-8"))
    assert d["understand_rows_in_either_pilot_arm"] == 0 and d["clean_slice"]["n"] == 121 and d["clean_slice"]["by_kind"]["understand"]["rows"] == 86
    assert d["v20_train"]["by_kind"]["understand"]["rows"] == 2573 and d["warmup_steps"] == {"pilot_69_steps": 2, "v20_311_steps": 9}
    assert d["recorded_pilot_result"]["arm_A"]["clean_eval_loss"] == 0.07398 and d["recorded_pilot_result"]["arm_B"]["clean_eval_loss"] == 0.08129


def test_the_pinned_pilot2_files_are_protected_from_line_ending_rewrites():
    ga = io.open(os.path.join(REPO, ".gitattributes"), encoding="utf-8").read()
    for line in ("datasets/qwen17_pilot_v21p2_A/*.jsonl text eol=lf", "datasets/qwen17_pilot_v21p2_B/*.jsonl text eol=lf", "docs/pilot2_replay_manifest.json text eol=lf"):
        assert line in ga


# ---- the advisor's rejection of one replay row (2026-12-28): removed, refilled in place, the sample recorded as the frozen draw minus the rejected row -------------------------------
def test_the_rejected_replay_row_is_out_and_exactly_one_row_of_the_same_task_group_took_its_place():
    before = json.load(io.open(os.path.join(REPO, "docs", "pilot2_replay_before_refill.json"), encoding="utf-8"))
    man = json.load(io.open(B2.MANIFEST, encoding="utf-8"))
    out_, in_ = set(before["ids"]) - set(man["ids"]), set(man["ids"]) - set(before["ids"])
    assert out_ == {"q17_16380"} and in_ == {"q17_16400"} and len(man["ids"]) == 1463 == len(before["ids"])
    assert set(B2.REPLAY_REJECTED) == {"q17_16380"} and man["replay_rows_sha256"] != before["replay_rows_sha256"]
    v20 = {r["id"]: r for r in jl(os.path.join(BP.V20, "train.jsonl"))}
    a, b = v20["q17_16380"], v20["q17_16400"]
    assert B2.group_of(a) == B2.group_of(b) and (len(BP.shown(a)), BP.cov(a)) == (len(BP.shown(b)), BP.cov(b)) and a["rule_id"] == b["rule_id"] == "AN10"
    for x in "AB":
        assert "q17_16380" not in {r["id"] for r in _rows(x)}
    assert man["exclusions_from_the_pool"]["advisor_rejected_replay_row"] == 1


def test_the_replay_sample_is_recorded_as_the_19_approved_picks_of_the_original_draw_for_the_rebuilt_set():
    s = json.load(io.open(P2.REPLAY_SAMPLE, encoding="utf-8"))
    assert s["mode"] == P2.FROZEN_MODE and s["recorded_by"] == "founder" and s["recorded_date"] == "2026-12-28" and s["n"] == 19 == len(s["picks"])
    assert [r["id"] for r in s["rejected"]] == ["q17_16380"] and s["rejected"][0]["reason"] and s["rejected"][0]["verdict"].startswith("reject:")
    assert s["replay_rows_sha256"] == P2.replay_sha(_replay()) and s["original_draw"]["replay_rows_sha256"] == "f718992dbfc2e56f6c917c8099fbe9c58b58f4f72d3a9a7758fca7c3afbd8bad"
    assert [p["id"] for p in s["picks"]] == [i for i in s["original_draw"]["ids"] if i != "q17_16380"] and len(s["original_draw"]["ids"]) == 20
    ids = {r["id"] for r in _replay()}
    assert all(p["id"] in ids and p["verdict"] == "approve" for p in s["picks"])


def test_frozen_replay_sample_defects_are_refused_each_for_its_own_reason(tmp_path):
    rep = _replay()
    base = json.load(io.open(P2.REPLAY_SAMPLE, encoding="utf-8"))

    def run(mutate):
        s = json.loads(json.dumps(base))
        mutate(s)
        p = tmp_path / "s.json"
        json.dump(s, open(p, "w"))
        return P2.replay_sample_problems(rep, str(p))
    assert run(lambda s: None) == []                                                                         # POSITIVE CONTROL: the real record clears
    assert any("not exactly the original draw minus" in p for p in run(lambda s: (s["picks"].pop(), s.update(n=18))))
    assert any("with a reject verdict and a reason" in p for p in run(lambda s: s["rejected"][0].update(reason="")))
    assert any("original draw (20 ids" in p for p in run(lambda s: s["original_draw"].update(ids=s["original_draw"]["ids"][:-1])))
    assert any("still in the replay set" in p for p in run(lambda s: (s["rejected"][0].update(id=s["picks"][0]["id"]), s["picks"].__setitem__(0, dict(s["picks"][0], id="q17_16380")))))
    assert any("not rows of the current replay set" in p for p in run(lambda s: s["picks"].__setitem__(0, dict(s["picks"][0], id="zz_none"))))
    assert any("verdict other than approve" in p for p in run(lambda s: s["picks"][0].update(verdict="reject: x")))
    assert any("awaiting" in p for p in run(lambda s: s["picks"][0].update(verdict=None)))
    assert any("not recorded as the founder's" in p for p in run(lambda s: s.update(recorded_by="assistant")))
    assert any("different replay set" in p for p in run(lambda s: s.update(replay_rows_sha256="0" * 64)))


def test_the_signature_hash_reads_crlf_as_lf_so_it_verifies_on_both_checkouts(tmp_path):
    lf, crlf = "x" + chr(10) + "y" + chr(10), "x" + chr(13) + chr(10) + "y" + chr(13) + chr(10)
    a, b = tmp_path / "lf.md", tmp_path / "crlf.md"
    a.write_bytes(lf.encode())
    b.write_bytes(crlf.encode())
    assert P2.sha_text(str(a)) == P2.sha_text(str(b)) == hashlib.sha256(lf.encode()).hexdigest()
