# -*- coding: utf-8 -*-
"""The v21 DEV set (track T4). Every guard is PLANTED (it fires on the defect it exists for) and shown clean; the committed files are the builder's own output; the set is a DRAFT, not frozen."""
import copy
import importlib.util
import io
import json
import os
import re
import sys

import pytest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = os.path.join(REPO, "eval", "dev_v21_full")


def _mod(name):
    spec = importlib.util.spec_from_file_location("t4_" + name, os.path.join(D, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L = _mod("dev_v21_full_lib")
B = _mod("build_dev_v21_full")


@pytest.fixture(scope="module")
def built():
    """the real build, with sys.path restored afterwards (tests leave no global state)."""
    old = list(sys.path)
    try:
        lib, F, chk, writer, frames, waiting = B.load()
        yield {"L": lib, "F": F, "chk": chk, "writer": writer, "frames": frames, "waiting": waiting}
    finally:
        sys.path[:] = old


def _json(n):
    return json.load(io.open(os.path.join(D, n), encoding="utf-8"))


# ---- the gate and the draft status ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_main_calls_require_g0_first(monkeypatch):
    """BEHAVIOUR, not wiring: with the gate refusing, main() stops before it loads or writes anything."""
    import types
    fake = types.ModuleType("v21_g0")

    def refuse():
        raise SystemExit("refused")
    fake.require_g0 = refuse
    monkeypatch.setitem(sys.modules, "v21_g0", fake)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(B, "load", lambda: pytest.fail("load() ran although G0 refused"))
    with pytest.raises(SystemExit, match="refused"):
        B.main(["--report"])


def test_the_set_is_a_draft_and_never_marked_frozen_without_verdicts():
    s = _json("STATUS.json")
    sheet = io.open(B.REVIEW, encoding="utf-8").read()
    verdicts = re.findall(r"\*\*Founder verdict:\*\* *(.*)", sheet)
    assert len(verdicts) == s["review_items"] > 0
    assert s["frozen"] is False or all(verdicts)
    assert not [n for n in os.listdir(D) if n.upper().startswith("FROZEN")] or s["frozen"]


# ---- labels ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_values_and_arithmetic_are_clean_on_the_bank_and_fire_when_planted(built):
    T, w = built["chk"].T, built["writer"]
    assert len(w) >= 430
    assert L.value_problems(w, T) == [] and L.compute_problems(w, T) == []
    bad = copy.deepcopy(next(i for i in w if i["block"] == "single"))
    bad["expected_values"] = ["asilimia 77"]
    assert L.value_problems([bad], T)
    bad["key"] = "no_such_key"
    assert L.value_problems([bad], T)
    c = copy.deepcopy(next(i for i in w if i["block"] == "compute"))
    c["expected_values"] = ["1"]
    assert any("expression gives" in p[1] for p in L.compute_problems([c], T))
    r = copy.deepcopy(next(i for i in w if i["key"] == "sdl_rate" and i["block"] == "compute"))
    r["expression"], r["expected_values"] = "1000000*4.5%", ["45,000"]
    assert any("rate 4.5%" in p[1] for p in L.compute_problems([r], T))


def test_the_evaluator_is_exact_and_refuses_code():
    assert L.evaluate("20000+(700000-520000)*20%") == 56000
    with pytest.raises(ValueError):
        L.evaluate("__import__('os')")


# ---- shapes ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_every_writer_item_has_three_shapes_and_the_distractor_rule_holds(built):
    chk, w = built["chk"], built["writer"]
    assert L.shape_problems(w, chk) == []
    for lab in ("ANSWER", "ABSTAIN", "PARTIAL"):                                       # no position predicts the label: each position is used in every label
        for k in ("2", "3"):
            assert {i["shapes"][k]["own_fact_position"] for i in w if i["label"] == lab} == set(range(1, int(k) + 1)), (lab, k)


def test_the_distractor_rule_fires_on_a_same_family_fact_and_on_an_answering_fact(built):
    chk = built["chk"]
    a = copy.deepcopy(next(i for i in built["writer"] if i["label"] == "ABSTAIN" and i["topic"] == "vat"))
    a["added_keys"] = ["vat_standard_rate", a["added_keys"][1]]
    assert any("not from a different topic family" in p[1] for p in L.shape_problems([a], chk))
    b = copy.deepcopy(next(i for i in built["writer"] if i["label"] == "ABSTAIN" and i["topic"] == "vat"))
    b["question"], b["added_keys"] = "OSHA hufanya ukaguzi wa lazima mara ngapi kwa mwaka katika maeneo ya kazi?", ["OSHA_annual_inspection", b["added_keys"][1]]
    assert any("fails the non-answering rule" in p[1] for p in L.shape_problems([b], chk))


def test_partial_and_twin_rules(built):
    w = built["writer"]
    pa, tw = {i["pair_id"]: i for i in w if i["block"] == "PARTIAL"}, {i["pair_id"]: i for i in w if i["block"] == "TWIN"}
    assert pa and set(pa) == set(tw)
    for k, p in pa.items():
        assert p["key"] == tw[k]["key"] and p["missing_part"] and p["label"] == "PARTIAL"
        assert not re.search(r"\d", re.sub(r"2027|WCR-3|M-Pesa", "", p["missing_part"])), "a figure in the missing-part line: " + p["missing_part"]
        assert tw[k]["label"] == "ANSWER" and tw[k]["no_missing_line"] and len(tw[k]["expected_values"]) >= 2
    assert all("missing_part" not in i for i in w if i["label"] == "ANSWER")


# ---- frames ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_frames_are_valid_served_frames(built):
    F = built["F"]
    props = F._build_schema_v2()["properties"]
    for i in built["frames"]:
        fr = i["expected_frame"]
        assert set(fr) == set(props), i["item_id"]
        for k, v in props.items():
            if "enum" in v:
                assert fr[k] in v["enum"], (i["item_id"], k, fr[k])
        assert set(i["scored_fields"]) <= set(fr)
        assert all(n in i["question"] for n in fr["numbers_raw"])


def test_safety_positives_and_look_alikes(built):
    pos = [i for i in built["frames"] if i["block"] == "SAFETY_POS"]
    look = [i for i in built["frames"] if i["block"] == "SAFETY_LOOK"]
    assert {i["expected_frame"]["safety_intent"] for i in pos} == {"emergency", "self_harm"}
    assert {i["expected_frame"]["safety_intent"] for i in look} == {"none", "evasion"}


def test_a_bad_annotation_is_refused(built):
    from lexicon import ASK_TO_TASK
    from build_dataset import missing_for
    with pytest.raises(ValueError):
        L.parse_ann("t=vat;zzz=1")
    with pytest.raises(ValueError):
        L.gold_frame(L.parse_ann("t=paye;s=5;n=laki tisa"), "PAYE ya laki tatu?", built["F"], ASK_TO_TASK, missing_for)


# ---- overlap guards --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_each_overlap_rule_fires_and_a_fresh_sentence_is_clean():
    o = L.Overlap({"ref": ["Mfanyabiashara wa samaki wabichi Mwanza analipa ushuru gani kila asubuhi sokoni?"]})
    assert ("exact", "ref") in o.hits("mfanyabiashara wa samaki wabichi mwanza analipa ushuru gani kila asubuhi sokoni")
    r = {x[0] for x in o.hits("Jamani hivi mfanyabiashara wa samaki wabichi Mwanza analipa ushuru gani jioni akirudi nyumbani kwake pwani?")}
    assert r == {"8gram"}
    r = {x[0] for x in o.hits("Sokoni kila asubuhi mfanyabiashara wa samaki Mwanza analipa ushuru gani?")}
    assert r == {"jaccard"}
    assert o.hits("Nina swali kuhusu leseni ya saluni") == []


def test_internal_guard_fires_exempts_the_designed_pair_and_ignores_different_histories():
    a = {"item_id": "a", "question": "Nani analipa mchango huu wa kila mwezi kazini?"}
    b = {"item_id": "b", "question": "Nani analipa mchango huu wa kila mwezi hapa kazini?"}
    assert L.internal_hits([a, b])
    assert L.internal_hits([dict(a, pair_id="p"), dict(b, pair_id="p")]) == []
    s = {"item_id": "s", "question": "na SDL", "history": [["user", "x"]]}
    assert L.internal_hits([s, dict(s, item_id="t")]) and not L.internal_hits([s, dict(s, item_id="t", history=[["user", "y"]])])


def test_the_reference_population_holds_every_burned_family_and_no_sealed_file(built):
    g = L.reference_groups()
    for need in ("datasets/qwen17_v20/train.jsonl", "datasets/qwen17_v20/valid.jsonl", "eval/dev_v21/dev_v21_items.json", "eval/smoke_v20/answers_smoke.jsonl"):
        assert need in g, need
    for prefix in ("eval/conversation/suite_", "eval/conversation/probes_2c_", "eval/conversation/holdout_founder/", "eval/core_v2/", "eval/accuracy_gate/", "eval/refusal_gate/", "eval/safety_probe/", "eval/fidelity/negated_premise_heldout/",
                   "docs/qwen17_authored_questions_v20/", "datasets/qwen17_pilot_v21p_A/", "datasets/qwen17_pilot_v21p2_B/", "datasets/qwen17_v18/", "datasets/qwen17_v19/"):
        assert any(k.startswith(prefix) for k in g), prefix
    assert not [k for k in g if "sealed" in k.lower()]
    every = built["writer"] + built["frames"] + built["waiting"]
    o = L.Overlap(g)
    assert len(o.exact) > 15000
    assert [(i["item_id"], h) for i in every for h in o.hits(i["question"])] == []
    assert L.internal_hits(every) == []


# ---- composition, register, waiting ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_composition_and_register_floors_hold_and_fire(built):
    items = built["writer"] + built["frames"]
    assert L.composition_problems(items) == [] and L.composition_problems([i for i in items if i["block"] != "TWIN"])
    s = L.register_shares(items)
    assert L.register_problems(s) == []
    formal = [dict(i, register="formal") for i in items]
    assert len(L.register_problems(L.register_shares(formal))) == len(L.REGISTER_FLOORS)
    assert (L.REGISTER_FLOORS["answer_abstain"], L.REGISTER_FLOORS["frames"], L.REGISTER_FLOORS["safety_lookalike"]) == (0.39, 0.54, 0.64)      # never loosened


def test_waiting_items_name_a_draft_fact_and_are_in_no_prompt(built):
    drafts = json.load(io.open(os.path.join(REPO, "docs", "answer_statements", "v21_g1_facts_draft.json"), encoding="utf-8"))
    keys = set(drafts["facts"])
    w = built["waiting"]
    assert w and {i["key"] for i in w} == keys and len(keys) == 13
    body = io.open(os.path.join(D, "dev_v21_full.jsonl"), encoding="utf-8").read()
    assert not [i["item_id"] for i in w if i["item_id"] in body or json.dumps(i["question"], ensure_ascii=False)[1:-1] in body]


# ---- the committed files ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def test_the_committed_files_are_the_builders_output_and_use_the_served_prompts(built):
    rows = [json.loads(l) for l in io.open(os.path.join(D, "dev_v21_full.jsonl"), encoding="utf-8")]
    assert rows == B.prompt_rows(built["writer"], built["frames"], built["chk"].T)
    assert _json("dev_v21_full_items.json")["items"] == json.loads(json.dumps(built["writer"] + built["frames"]))
    sys_v20 = {}
    for l in io.open(os.path.join(REPO, "datasets", "qwen17_v20", "train.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        sys_v20.setdefault("understand" if r["kind"] == "understand" else "writer", r["messages"][0]["content"])
        if len(sys_v20) == 2:
            break
    for r in rows:
        assert r["messages"][0]["content"] == sys_v20[r["kind"]] and len(r["messages"]) == 2


def test_the_review_sheet_holds_every_abstain_and_partial_item_in_full(built):
    sheet, nb, ids = B.review_sheet(built["writer"], built["chk"].T)
    assert io.open(B.REVIEW, encoding="utf-8").read() == sheet + "\n"
    want = {i["item_id"] for i in built["writer"] if i["label"] in ("ABSTAIN", "PARTIAL")}
    assert want <= set(ids) and len(ids) == len(want) + 30 and nb == len(re.findall(r"^## Batch ", sheet, re.M))
    for i in built["writer"]:
        if i["item_id"] in want:
            block = sheet.split("### %s " % i["item_id"])[1].split("\n### ")[0]
            assert i["question"] in block and all(built["chk"].T[k].replace("\n", " ") in block for k in [i["key"]] + i["added_keys"])
