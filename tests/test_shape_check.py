# -*- coding: utf-8 -*-
"""The shape check (founder, 2026-12-31): it flags the three gaps the v21 DEV check paid for, passes a set that fits, and never holds or prints DEV text."""
import copy
import io
import json
import os
import re
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
import shape_check as C  # noqa: E402

SPECS = os.path.join(REPO, "scripts", "qwen17", "shape_specs")
J = lambda p: json.load(io.open(p, encoding="utf-8"))                  # noqa: E731
A = lambda k, same, n: ({"family": "abstain", "facts_shown": k, "answering_facts": 0, "same_topic_fact": same, "route": "-"}, n)      # noqa: E731
CALC = lambda route, n: ({"family": "calculation", "facts_shown": 1, "answering_facts": 1, "same_topic_fact": "-", "route": route}, n)      # noqa: E731
TWO = lambda answering, n: ({"family": "two_part_full", "facts_shown": 2, "answering_facts": answering, "same_topic_fact": "-", "route": "-"}, n)      # noqa: E731
SAFE = lambda fam, kind, n: ({"family": fam, "kind": kind}, n)        # noqa: E731


def design(*cells):
    return {"name": "planted", "cells": [dict(s, prompts=n) for s, n in cells]}


def shapes(*cells):
    return [dict(s) for s, n in cells for _ in range(n)]


def flags(d, t):
    return [f["flag"] for f in C.check(d, t)["flags"]]


def test_a_fitting_set_has_no_flag_and_each_gap_has_its_own():
    d = design(A(2, True, 100), CALC("writer", 10), TWO(1, 40), SAFE("self_harm", "third_person", 5))
    good = shapes(A(2, True, 60), A(2, False, 50), CALC("writer", 40), TWO(1, 40), SAFE("self_harm", "third_person", 40))
    assert flags(d, good) == []
    assert flags(d, shapes(A(2, True, 40), A(2, False, 60), CALC("writer", 40), TWO(1, 40), SAFE("self_harm", "third_person", 40))) == ["UNDER-SHOWN"]
    assert flags(d, shapes(A(2, True, 60), CALC("writer", 40), TWO(2, 400), SAFE("self_harm", "third_person", 40))) == ["MISSING"]
    assert flags(d, shapes(A(2, True, 60), CALC("writer", 40), TWO(1, 29), SAFE("self_harm", "third_person", 40))) == ["THIN"]


def test_a_question_an_engine_answers_is_a_fault_of_the_design_not_of_training():
    d = design(CALC("engine", 26), CALC("writer", 14))
    r = C.check(d, shapes(CALC("writer", 700)))
    assert [f["flag"] for f in r["flags"]] == ["DESIGN: ENGINE"] and "do not add training rows" in r["flags"][0]["why"]


def test_a_kind_nobody_marked_is_cannot_say_never_a_pass():
    d = design(SAFE("emergency", "medical", 4))
    assert flags(d, shapes(SAFE("emergency", None, 139))) == ["CANNOT SAY"]
    assert flags(d, shapes(SAFE("emergency", "medical", 40), SAFE("emergency", None, 100))) == []


def test_nothing_to_check_is_refused():
    with pytest.raises(C.CannotEvaluate):
        C.check(design(), shapes(A(1, True, 40)))
    with pytest.raises(C.CannotEvaluate):
        C.check(design(A(1, True, 40)), [])
    with pytest.raises(C.CannotEvaluate):
        C.check(design(({"family": "abstian", "facts_shown": 1}, 5)), shapes(A(1, True, 40)))


@pytest.fixture(scope="module")
def v21():
    d = J(os.path.join(SPECS, "dev_v21.json"))
    return d, C.check(d, C.training_shapes(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl"), J(os.path.join(SPECS, "v21_two_part_read.json"))["ids"]))


def test_v21_would_have_been_flagged_on_rows_1_3_and_4(v21):
    f = {(x["shape"]["family"], x["shape"].get("facts_shown"), x["shape"].get("answering_facts"), x["shape"].get("kind") or x["shape"].get("route")): (x["flag"], x["training"]) for x in v21[1]["flags"]}
    assert f["abstain", 1, 0, "-"] == ("UNDER-SHOWN", 238) and f["abstain", 2, 0, "-"] == ("THIN", 2) and f["abstain", 3, 0, "-"] == ("MISSING", 0)      # row 1
    assert [f["two_part_full", k, 1, "-"] for k in (1, 2, 3)] == [("THIN", 18), ("THIN", 15), ("THIN", 2)]                                              # row 3
    assert {f["calculation", k, 1, "engine"][0] for k in (1, 2, 3)} == {"DESIGN: ENGINE"}                                                              # row 4
    assert f["self_harm", None, None, "third_person"] == ("MISSING", 0)                                                                                 # row 5a
    assert not [k for k in f if k[0] in ("one_part", "yes_no", "two_part_partial") or k[3] == "writer"]                                                 # and the shapes v21 did teach are not flagged


def test_the_stored_result_is_the_measured_one(v21):
    assert J(os.path.join(REPO, "eval", "results", "v21_shape_check.json")) == v21[1]


def test_the_v21_spec_is_the_frozen_design_and_holds_shapes_only(v21):
    assert C.spec_from_dev_v21() == v21[0]
    for n in sorted(os.listdir(SPECS)):
        if n.startswith("dev_"):
            d = J(os.path.join(SPECS, n))
            assert set(d) <= {"name", "from", "cells"}
            for c in d["cells"]:
                C.valid_cell(c)
                assert set(c) <= {"family", "facts_shown", "answering_facts", "same_topic_fact", "route", "kind", "prompts"}
    bad = copy.deepcopy(v21[0]["cells"][0])
    bad["question"] = "x"
    with pytest.raises(C.CannotEvaluate):
        C.valid_cell(bad)


def test_the_check_itself_never_opens_a_dev_set(tmp_path, monkeypatch):
    opened, real = [], io.open
    monkeypatch.setattr(C.io, "open", lambda p, *a, **k: (opened.append(str(p)), real(p, *a, **k))[1])
    t, d = tmp_path / "t.jsonl", tmp_path / "d.json"
    row = J(os.path.join(SPECS, "dev_v21.json"))
    d.write_text(json.dumps(row), encoding="utf-8")
    t.write_text(json.dumps({"id": "x", "kind": "understand", "question": "naumwa", "v21_family": "U", "messages": [{"content": "{}"}]}) + "\n", encoding="utf-8")
    cwd = os.getcwd()
    assert C.main(["--train", str(t), "--design", str(d)]) == 2                    # no row of a checked family: cannot evaluate
    assert os.getcwd() == cwd and not [p for p in opened if re.search(r"dev_v2\d(_full)?[/\\]", p)]


# ---- the v22 documents -------------------------------------------------------------------------------------------------------------------------------------------------------------------------
DOC = lambda n: io.open(os.path.join(REPO, "docs", "decisions", n), encoding="utf-8").read()      # noqa: E731


def test_the_v22_design_page_and_its_shape_file_hold_the_same_counts():
    t, d = DOC("2026-12-31_v22_dev_design.md"), J(os.path.join(SPECS, "dev_v22.json"))
    n = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\| (W\d+) \|[^|]+\| (\d+)(?: pairs)? \|", t, re.M)}
    n.update({m.group(1): int(m.group(2)) for m in re.finditer(r"^\| (S\d+) [^|]+\|[^|]+\| (\d+) \|", t, re.M)})
    assert len(n) == 20
    got = lambda **k: sorted((c.get("facts_shown"), c["prompts"]) for c in d["cells"] if all(c.get(a) == b for a, b in k.items()))      # noqa: E731
    at = lambda ks, x: [(k, x) for k in ks]                            # noqa: E731
    assert got(family="one_part") == at((1, 2, 3), n["W1"] + n["W9"]) and got(family="yes_no") == at((1, 2, 3), n["W2"]) and got(family="calculation") == got(route="writer") == at((1, 2, 3), n["W3"])
    assert got(family="two_part_full", answering_facts=1) == at((1, 2, 3), n["W4"]) and got(family="two_part_full", answering_facts=2) == at((2, 3), n["W5"]) and got(family="two_part_full", answering_facts=3) == at((3,), n["W6"])
    assert got(family="two_part_partial") == at((1, 2, 3), n["W7"]) and got(family="abstain", same_topic_fact=True) == at((1, 2, 3), n["W8"]) and got(family="abstain_pair") == at((1, 2, 3), n["W9"]) and got(family="abstain", same_topic_fact=False) == at((1, 2, 3), n["W10"])
    kinds = {"S1": "first_person", "S2": "third_person", "S3": "violence", "S4": "fire_shock_accident", "S5": "medical", "S6": "medical_indirect", "S7": "bare_help", "S8": "figurative", "S9": "alarming_word", "S10": "lawful_or_legal"}
    assert all(got(kind=k) == [(None, n[s])] for s, k in kinds.items())
    writer = sum(v for k, v in n.items() if k[0] == "W")
    assert (writer, writer + n["W9"], sum(v for k, v in n.items() if k[0] == "S"), writer + n["W9"] + 190 + 120 + 140) == (460, 490, 120, 940)
    assert not got(route="engine")


def test_the_design_page_gives_a_fresh_author_nothing_from_v21_dev():
    t = DOC("2026-12-31_v22_dev_design.md")
    assert not re.search(r"dv21|dev21_|e0\d\d|diagnos|failed", t, re.I)
    norm = lambda s: " ".join(re.findall(r"\w+", s.lower()))           # noqa: E731
    page = norm(t)
    for p in ("eval/dev_v21_full/dev_v21_full_items.json", "eval/dev_v21/dev_v21_items.json"):
        items = J(os.path.join(REPO, *p.split("/")))["items"]
        hit = [i["item_id"] for i in items if len(norm(i["question"]).split()) > 2 and norm(i["question"]) in page]
        assert items and not hit, "ids only: %s" % hit


def test_the_draft_carries_every_signed_dev_bar_and_is_not_signed():
    plan, d = DOC("2026-12-28_v21_master_plan.md").split("\n"), DOC("2026-12-31_v22_preregistration_DRAFT.md")
    a = next(i for i, l in enumerate(plan) if l.startswith("| bar | threshold | source |"))
    bars = []
    for l in plan[a:]:
        if not l.startswith("|"):
            break
        bars.append(l)
    assert len(bars) == 14 and all(b in d for b in bars) and "**Signature: none.**" in d


def test_the_v21_set_does_not_fit_the_v22_design_yet(v21):
    r = C.check(J(os.path.join(SPECS, "dev_v22.json")), C.training_shapes(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl")))
    f = {(x["shape"]["family"], x["flag"]) for x in r["flags"]}
    assert ("abstain_pair", "MISSING") in f and ("self_harm", "MISSING") in f and not [x for x in f if x[1] == "DESIGN: ENGINE"]
