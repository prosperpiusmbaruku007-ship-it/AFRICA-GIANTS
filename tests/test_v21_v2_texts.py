# -*- coding: utf-8 -*-
"""The drafted texts of replay arm V2: same claims, same figures, every guard anchor still unique, and nothing usable before the founder's verdicts."""
import contextlib
import copy
import importlib.util
import io
import json
import os
import re
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO, os.path.join(REPO, "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from scripts import v21_index_freeze as F                                       # noqa: E402
from scripts import v21_v2_texts as V                                           # noqa: E402


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def world():
    return V._read(V.DRAFT)["rows"], V.current(), V.index_v2()


def test_the_drafts_have_no_problem_and_planted_ones_are_seen(world):
    rows, now, _ = world
    assert len(rows) == 38 and V.problems() == []

    def one(k, **ch):
        r = copy.deepcopy(rows[k])
        r.update(ch)
        return V.problems({k: r}, now)
    k = "nssf_penalty"
    assert "new figures ['6']" in one(k, text=rows[k]["text"].replace("asilimia 5", "asilimia 6"))[0]
    assert any("figures left" in p for p in one(k, text="NSSF inatoza adhabu."))
    assert "has moved" in one(k, old_text_sha256="0" * 64)[0]
    assert "over 400" in one(k, text=rows[k]["text"] + " x" * 200)[0]
    assert "no reason" in one(k, why=" ")[0]
    assert V.problems({"entry:gn487a_salon_exception": rows["gn487a_prohibited_activity_4"]}, now)


def test_what_the_founder_named_is_drafted(world):
    rows, (keys, text, _p), _ = world
    d = V._read(V.DRAFT)
    first = json.load(open(os.path.join(REPO, "eval", "controls", "v21_phase1", "retrieval_replay_v21.json"), encoding="utf-8"))["arms"]["V"]["b"]
    took = {k for x in first["gained"] if x["id"] in first["rank1_changed"] for k in x["keys"]}
    assert len(took) == 9 and took <= set(rows), "every new fact that took rank 1 on a control row"
    for i, t in V._read(V.INPUTS)["targets"].items():
        assert set(t["expected"]) & set(rows), i
    for n in range(1, 16):
        k = "gn487a_prohibited_activity_%d" % n
        served = rows[k]["text"] if k in rows else text[k]
        assert not served.startswith("Shughuli ya") and (k in rows or k in d["left_unchanged"]), k
    assert not set(d["left_unchanged"]) & set(rows) and set(d["left_unchanged"]) <= set(keys)


def test_the_v2_index_changes_only_the_drafted_rows_and_their_twin(world):
    rows, (keys, text, passage), (k2, t2, p2, changed) = world
    assert k2 == keys and len(t2) == 396 and set(changed) == set(rows)
    diff = {k for k, a in zip(keys, t2) if a != text[k]}
    assert diff == set(rows) | set(V.TWINS)
    assert {k for k, p in zip(keys, p2) if p != passage[k]} == set(rows), "the twin keeps its own passage"
    t = dict(zip(keys, t2))
    assert t["entry:gn487a_salon_exception"] == t["gn487a_prohibited_activity_4"] and len(set(t2)) == len({text[k] for k in keys}), "no two facts became one text"


def test_a_changed_row_keeps_exactly_the_wordings_it_already_had(world):
    rows, (keys, _t, passage), (_k, _t2, p2, _c) = world
    mark = " Maneno ya kawaida ya swali: "
    p = dict(zip(keys, p2))
    for k in rows:
        assert p[k].startswith("passage: " + rows[k]["text"])
        assert p[k].partition(mark)[2] == passage[k].partition(mark)[2], k


def test_every_guard_anchor_and_payload_gate_still_holds(world):
    _r, _n, (keys, texts, _p, _c) = world
    assert F.anchor_problems(texts) == []
    G = _load("scripts/rag_payload_gates.py", "rag_payload_gates_v2")
    with contextlib.redirect_stdout(io.StringIO()):
        assert G.run_payload_gates(keys, texts)
    broken = list(texts)
    broken[keys.index("vat_refund_when")] = "VAT refund."
    assert F.anchor_problems(broken)


def test_the_texts_follow_the_standing_rules(world):
    rows, (_k, text, _p), _ = world
    sweep = _load("eval/controls/sweep_section_citations_2026_11_16.py", "sweep_sc_v2")
    new = [(k, r["text"]) for k, r in rows.items()]
    assert not sweep.served_swahili_violations(new) and not sweep.schedule_violations(new)
    from answer_cards import _REBUTTAL
    assert not [(k, _REBUTTAL.search(t).group(0)) for k, t in new if _REBUTTAL.search(t)]
    gate = [r["question_sw"] for r in json.load(open(os.path.join(REPO, "eval", "results", "gate_production_0e11c3d.json"), encoding="utf-8"))["rows"]]
    held = [w for v in V._read(V.INPUTS)["register_wordings"].values() for w in v]

    def grams(s, n=7):
        w = re.findall(r"\w+", s.lower())
        return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    asked = {g: q for q in gate + held for g in grams(q)}
    for k, t in new:
        hit = [g for g in grams(t.split("?")[0]) if g in asked and g not in grams(text[k])]
        assert not hit, "%s copies a test question: %s" % (k, asked[hit[0]])
    assert not [(k, w) for k, t in new for w in held if w.lower().strip("?") in t.lower()]


def test_nothing_is_usable_before_a_verdict_on_every_text(world):
    rows, _n, _i = world
    pins = {k: {"by": "founder", "date": "2026-12-30", "text_sha256": V.sha(r["text"])} for k, r in rows.items()}
    assert V.approved(rows, pins) is rows
    with pytest.raises(ValueError, match="0 of 38"):
        V.approved(rows, {})
    with pytest.raises(ValueError, match="37 of 38"):
        V.approved(rows, {k: v for k, v in pins.items() if k != "nssf_penalty"})
    for field, val in (("text_sha256", "0" * 64), ("by", "assistant"), ("date", "")):
        with pytest.raises(ValueError, match="nssf_penalty"):
            V.approved(rows, dict(pins, nssf_penalty=dict(pins["nssf_penalty"], **{field: val})))


def test_the_sheet_and_the_waiting_list_are_what_the_drafts_give(world):
    rows, (keys, text, _p), _ = world
    assert V.main(["--check"]) == 0
    s = V.sheet()
    assert s.count("- **Verdict:** \n") == s.count("- **Old:** ") == 38 and not V.has_verdicts(s) and V.has_verdicts(s.replace("- **Verdict:** ", "- **Verdict:** APPROVE", 1))
    w = json.load(open(V.WAITING, encoding="utf-8"))["keys"]
    assert set(rows) | set(V.TWINS) | set(keys[383:]) <= set(w) and {k for t in V._read(V.INPUTS)["targets"].values() for k in t["expected"]} <= set(w)
    assert {k for k, r in w.items() if r["changes_in_v2"]} == set(rows) | set(V.TWINS)
    assert all(r["served_text_sha256_today"] == V.sha(text[k]) for k, r in w.items())


def test_the_preregistration_names_the_control_rows_at_risk(world):
    """the control rows whose rank-1 fact today is a drafted one: predicted before the run, from the recorded baseline."""
    rows = world[0]
    inp = V._read(V.INPUTS)
    rec = V._read(os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "retrieval_replay_2026_12_24.json"))["rows"]
    own = {"eval_" + f["gate_row"] for f in V._read(os.path.join(REPO, "docs", "answer_statements", "v21_g1_facts_draft.json"))["facts"].values()}
    risk = sorted(i[5:] for i, r in rec.items() if r["top4"][0]["key"] in rows and i not in inp["targets"] and i not in inp["multi_limb"] and i not in own)
    doc = open(os.path.join(REPO, "docs", "decisions", "2026-12-29_v21_v2_preregistration.md"), encoding="utf-8").read()
    assert "%d control rows today: %s." % (len(risk), ", ".join(risk)) in doc or "%d control rows: %s." % (len(risk), ", ".join(risk)) in doc, (len(risk), ", ".join(risk))


def test_the_recorded_verdicts_are_the_founders_and_match_the_texts(world):
    rows = world[0]
    assert V.approved() == rows and V.problems() == []
    pins = V._read(V.APPROVALS)[V.BATCH]
    assert set(pins) == set(rows) and sorted(p["number"] for p in pins.values()) == list(range(1, 39))
    doc = open(V.SHEET, encoding="utf-8").read()
    got = dict(re.findall(r"(?ms)^### \d+\. `(.+?)`.*?^- \*\*Verdict:\*\* (.+?)$", doc))
    assert set(got) == set(rows)
    changed = {k for k, v in got.items() if v.startswith("CHANGE (founder with the advisor, 2026-12-29) to: ") and v.endswith(rows[k]["text"])}
    assert changed == {"nssf_penalty", "efd_device_failure_steps"} and all(v == "APPROVE (founder with the advisor, 2026-12-29)" for k, v in got.items() if k not in changed)
    assert rows["nssf_penalty"]["text"] == "NSSF inatoza kiasi gani mwajiri akichelewa kulipa michango (adhabu, wengi huiita riba)? Ni asilimia 5 ya michango isiyolipwa kwa kila mwezi."
    t = rows["efd_device_failure_steps"]["text"]
    assert "Toa taarifa kwa maandishi kwa msambazaji aliyeidhinishwa na kwa Kamishna Mkuu ndani ya saa 24; ukishatoa taarifa hiyo, unaweza kutumia risiti za mkono kwa muda." in t and "baada ya hapo" not in t


def test_row_164_is_recorded_as_a_training_defect():
    r = V._read(os.path.join(REPO, "docs", "v21_training_defects.json"))["rows"]["eval_164"]
    rec = V._read(os.path.join(REPO, "eval", "controls", "stage2_v20_diagnosis_2026_12_24", "retrieval_replay_2026_12_24.json"))["rows"]["eval_164"]
    assert r["fact_shown"] in {t["key"] for t in rec["top4"][:3]}
