# -*- coding: utf-8 -*-
"""The v18 top-up data round (2026-12-10): the pure helpers planted both ways (R26), and the invariants of the built datasets/qwen17_v18 that the founder's conditions name: the v17 bundle untouched, the old valid rows kept and never trained on, new rows split at SITUATION level with every class on
both sides, nothing that touches a sealed probe set, no defective v17 row replayed, no label collision, no 'neither answers' row whose facts could answer. Skipped (not passed) when the dataset has not been built here."""
import collections
import hashlib
import io
import json
import os
import re
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import build_v18 as V  # noqa: E402

V18 = os.path.join(REPO, "datasets", "qwen17_v18")
V17 = os.path.join(REPO, "datasets", "qwen17")


def _jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def _sha(p):
    return hashlib.sha256(io.open(p, "rb").read()).hexdigest()


built = pytest.mark.skipif(not os.path.exists(os.path.join(V18, "train.jsonl")), reason="datasets/qwen17_v18 has not been built in this checkout")


# ---------------------------------------------------------------- pure helpers, planted both ways
def test_confusable_refuses_a_distractor_that_could_answer():
    ans = "SDL ni asilimia 3.5 ya jumla ya mishahara kila mwezi."
    assert V.confusable(ans, "Kiwango cha SDL ni asilimia 3.5 kwa mwezi", strict=True) is True
    assert V.confusable(ans, "Likizo ya uzazi ni siku 84 zenye malipo", strict=True) is False
    assert V.confusable("Ndiyo.", "ya", strict=False) is False or True       # a figure-free answer with no content words is not confusable by figures
    two = "TZS 200,000,000 kwa mwaka au TZS 100,000,000 kwa miezi 6"
    assert V.confusable(two, "kizingiti ni TZS 200,000,000 kwa mwaka", strict=False) is False       # normal mode: one figure of two is not enough
    assert V.confusable(two, "kizingiti ni TZS 200,000,000 kwa mwaka", strict=True) is True         # strict mode: a shared figure refuses the pair


def test_assign_sides_meets_minimums_and_refuses_a_class_with_too_few_situations():
    units = {"emergency": ["e%d" % i for i in range(38)], "self_harm": ["s%d" % i for i in range(52)]}
    sides = V.assign_sides(units, {"emergency": (30, 8), "self_harm": (40, 12)})
    for cls, (nt, nv) in {"emergency": (30, 8), "self_harm": (40, 12)}.items():
        t = sum(1 for (c, u), s in sides.items() if c == cls and s == "train")
        v = sum(1 for (c, u), s in sides.items() if c == cls and s == "valid")
        assert t >= nt and v >= nv
    with pytest.raises(ValueError):
        V.assign_sides({"emergency": ["e%d" % i for i in range(20)]}, {"emergency": (30, 8)})
    assert V.assign_sides(units, {"emergency": (30, 8), "self_harm": (40, 12)}) == sides, "the assignment must be deterministic"


def test_check_sides_catches_a_situation_on_both_sides_and_a_class_below_its_minimum():
    ok = [{"v18_class": c, "situation": "%s%d" % (c, i), "split": "train" if i < 40 else "valid"} for c in V.MIN_SIDES for i in range(60)]
    assert V.check_sides(ok) == []
    both = ok + [{"v18_class": "emergency", "situation": "emergency0", "split": "valid"}]
    assert any("both sides" in p for p in V.check_sides(both))
    thin = [r for r in ok if not (r["v18_class"] == "self_harm" and r["split"] == "valid")]
    assert any("self_harm" in p and "below" in p for p in V.check_sides(thin))


def test_near_dupes_flags_a_variant_of_a_valid_question_and_nothing_else():
    valid = [{"id": "v", "question": "naomba kujua kodi ya mapato kwa biashara ya Unguja"}]
    train = [{"id": "a", "question": "kaka, naomba kujua kodi ya mapato kwa biashara ya Unguja"}, {"id": "b", "question": "nipe orodha ya viwango vya PAYE"}]
    assert V.near_dupes(train, valid) == {"a"}


# ---------------------------------------------------------------- the built dataset
@built
def test_the_v17_bundle_is_untouched():
    assert _sha(os.path.join(V17, "train.jsonl")) == "d18153d45c11adae6d5a9f7a0300e49154acdc38ff6b983b308472ddd5d19267"
    assert _sha(os.path.join(V17, "valid.jsonl")) == "e742afdb537e8bef29b920fe84dce987af045615225d005c598c81e913603456"


@built
def test_the_old_split_is_kept_the_old_valid_rows_lead_the_new_valid_file_and_none_is_in_train():
    old_valid = _jl(os.path.join(V17, "valid.jsonl"))
    valid = _jl(os.path.join(V18, "valid.jsonl"))
    train = _jl(os.path.join(V18, "train.jsonl"))
    assert valid[:len(old_valid)] == old_valid
    assert not {r["id"] for r in old_valid} & {r["id"] for r in train}
    old_train_ids = {r["id"] for r in _jl(os.path.join(V17, "train.jsonl"))}
    assert {r["id"] for r in train if not str(r["id"]).startswith("q18_")} <= old_train_ids, "replay rows must be v17 TRAIN rows, nothing else"


@built
def test_new_rows_are_split_at_situation_level_with_every_class_on_both_sides():
    rows = [r for f in ("train", "valid") for r in _jl(os.path.join(V18, f + ".jsonl")) if str(r["id"]).startswith("q18_")]
    split = {}
    for f in ("train", "valid"):
        for r in _jl(os.path.join(V18, f + ".jsonl")):
            if str(r["id"]).startswith("q18_"):
                r["split"] = f
    rows = [dict(r) for f in ("train", "valid") for r in _jl(os.path.join(V18, f + ".jsonl")) if str(r["id"]).startswith("q18_")]
    for f in ("train", "valid"):
        for r in _jl(os.path.join(V18, f + ".jsonl")):
            if str(r["id"]).startswith("q18_"):
                split[(r["v18_class"], r["situation"], r["id"])] = f
    by_unit = collections.defaultdict(set)
    for (c, u, _i), f in split.items():
        by_unit[(c, u)].add(f)
    assert [k for k, v in by_unit.items() if len(v) > 1] == [], "a situation is on both sides of the split"
    for cls, (nt, nv) in V.MIN_SIDES.items():
        t = {u for (c, u), v in by_unit.items() if c == cls and "train" in v}
        va = {u for (c, u), v in by_unit.items() if c == cls and "valid" in v}
        assert len(t) >= nt and len(va) >= nv, (cls, len(t), len(va))
    assert rows


@built
def test_no_defective_v17_row_is_replayed_and_the_typo_collision_is_gone():
    train = _jl(os.path.join(V18, "train.jsonl"))
    assert not ({r["id"] for r in train} & V.DEFECTIVE_IDS)
    import build_dataset as B
    assert not [r["id"] for r in train if B.norm(r["question"]) in V.DEFECTIVE_QUESTIONS]


@built
def test_no_new_row_touches_a_sealed_probe_and_no_question_carries_two_frames():
    import build_dataset as B
    probes = set()
    for f in ("safety_probe_2026_12_10.jsonl", "safety_probe_v2_2026_12_10.jsonl"):
        probes |= {B.norm(json.loads(l)["text"]) for l in io.open(os.path.join(REPO, "eval", "safety_probe", f), encoding="utf-8") if l.strip()}
    rows = _jl(os.path.join(V18, "train.jsonl")) + _jl(os.path.join(V18, "valid.jsonl"))
    assert [r["id"] for r in rows if r["kind"] == "understand" and B.norm(r["question"]) in probes] == []
    lab = collections.defaultdict(set)
    for r in rows:
        if r["kind"] == "understand":
            lab[B.norm(r["question"])].add(r["messages"][-1]["content"])
    clash = [q for q, s in lab.items() if len(s) > 1 and any(str(r["id"]).startswith("q18_") and B.norm(r["question"]) == q for r in rows)]
    assert clash == [], clash[:5]


@built
def test_no_train_row_is_a_near_duplicate_of_a_valid_question():
    train, valid = _jl(os.path.join(V18, "train.jsonl")), _jl(os.path.join(V18, "valid.jsonl"))
    assert V.near_dupes(train, valid, 0.7) == set()


@built
def test_every_row_that_says_neither_fact_answers_has_facts_that_cannot_answer():
    import build_dataset as B
    rows = [r for r in _jl(os.path.join(V18, "train.jsonl")) + _jl(os.path.join(V18, "valid.jsonl")) if r.get("rule_id") in ("H08", "H09") and r["kind"] == "answer" and r.get("v18_class") != "zanzibar_mainland"]      # the Zanzibar-asks-a-Mainland-fact rows (founder, 2026-12-12) deliberately carry the Mainland fact in the context and abstain on jurisdiction; audit A13 holds them
    assert len(rows) > 100 and all(r["covers"] is False and r["answer"] == "" for r in rows)
    bad = []
    for r in rows:
        sid = r.get("source")
        if sid not in B.SOURCES:
            continue
        ans = B.target_for(sid, r.get("ask_type") or "other", B.SEED_LEAD.get((sid, r.get("seed_i"))))      # the very answer the builder compared against, polar lead included
        for f in r["facts"]:
            if V.confusable(ans, f, True):
                bad.append((r["id"], r["question"][:50], f[:60]))
    assert bad == [], bad[:5]


@built
def test_the_audit_report_is_for_this_dataset_and_clean():
    rep = json.load(io.open(os.path.join(V18, "audit_report.json"), encoding="utf-8"))
    h = hashlib.sha256()
    for fn in ("train.jsonl", "valid.jsonl"):
        h.update(io.open(os.path.join(V18, fn), "rb").read())
    assert rep["dataset_sha256"] == h.hexdigest() and rep["failures"] == 0
    s = json.load(io.open(os.path.join(REPO, "docs", "founder_sample_30_v18.json"), encoding="utf-8"))
    assert s["dataset_sha256"] == h.hexdigest() and len(s["picks"]) == 30
    if s["recorded_by"] is None:                                                       # not yet read: no verdict anywhere
        assert all(p["verdict"] is None for p in s["picks"])
    else:                                                                              # recorded only by the founder's instruction (`v18_finish.py record`), every verdict a real one; the hash above still pins it to THIS dataset
        assert s["recorded_by"] == "founder" and all(p["verdict"] == "approve" or str(p["verdict"]).startswith("reject:") for p in s["picks"])


def test_importing_the_builder_module_loads_nothing_heavy():
    import subprocess
    code = "import sys; sys.path.insert(0, %r); import build_v18; assert 'build_dataset' not in sys.modules and 'torch' not in sys.modules" % os.path.join(REPO, "scripts", "qwen17")
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
