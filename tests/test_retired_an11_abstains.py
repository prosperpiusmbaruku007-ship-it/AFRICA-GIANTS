# -*- coding: utf-8 -*-
"""The AN11 abstains retired on 2026-12-07 never appear in the BUILT dataset (advisor's condition for retiring them in code only).

WHY. The ELRA scope fact (elra_application_scope: the Act covers all workers of Tanzania Bara except the listed uniformed services) makes 'Likizo ya mwaka kwa mfanyakazi wa mgahawa / walimu / mfanyakazi wa nyumbani'
ANSWERABLE from annual_leave_days, so an abstain ('Sina taarifa') on them would now teach a false refusal. They are retired in code (gen_floors_step3.RETIRED_QUALIFIERS and one hardcoded entry in build_dataset) and not
in the pinned bank file, so the advisor's hash-pinned review stays valid. A retirement that nothing checks is a hold that lapses (R35): this test reads the built rows.

Planted (R26): the row-level check flags a planted abstain row, and passes a planted ANSWERED row for the same subject; `dormant()` is True for each retired bank item and False for a non-retired one."""
import io
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import gen_floors_step3 as G3  # noqa: E402

RETIRED_QUESTION_CORES = ("likizo ya mwaka kwa mfanyakazi wa mgahawa", "likizo ya mwaka kwa walimu", "likizo ya mwaka kwa mfanyakazi wa nyumbani")


def _rows():
    for fn in ("train.jsonl", "valid.jsonl"):
        for line in io.open(os.path.join(REPO, "datasets", "qwen17", fn), encoding="utf-8"):
            if line.strip():
                yield json.loads(line)


def _is_retired_abstain(row):
    """An ANSWER-kind row (an abstain or its twin) whose question is one of the retired qualifier questions. UNDERSTAND rows (the frame with a qualifier) stay by design."""
    q = (row.get("question") or "").lower()
    return row.get("kind") != "understand" and any(core in q for core in RETIRED_QUESTION_CORES) and row.get("rule_id") == "AN11"


def test_the_check_fires_on_a_planted_abstain_and_passes_an_answered_row():
    assert _is_retired_abstain({"kind": "answer", "rule_id": "AN11", "question": "Likizo ya mwaka kwa walimu ni siku ngapi?"})
    assert not _is_retired_abstain({"kind": "answer", "rule_id": "AN01", "question": "walimu wa shule binafsi wanapewa likizo ya mwaka ya siku ngapi kisheria?"})
    assert not _is_retired_abstain({"kind": "understand", "rule_id": "AN11", "question": "Likizo ya mwaka kwa mfanyakazi wa nyumbani ni siku ngapi?"})


def test_the_retired_items_are_dormant_and_a_live_one_is_not():
    bank = json.load(io.open(os.path.join(REPO, "docs", "qwen17_phrase_banks", "step3_answer_rules_ab.json"), encoding="utf-8"))["banks"]["AN11_qualifier_abstain"]["items"]
    retired = [it for it in bank if it.get("qual") in G3.RETIRED_QUALIFIERS]
    assert {it["qual"] for it in retired} == set(G3.RETIRED_QUALIFIERS), "a retired qualifier names no bank item (stale entry) or an item was renamed"
    for it in retired:
        assert G3.dormant(it, {}), it["t"]
    live = [it for it in bank if it.get("qual") not in G3.RETIRED_QUALIFIERS and it["fact"] not in G3.REAPPROVAL_PENDING]
    assert live and not G3.dormant(live[0], {}), "dormant() has become unconditional"


def test_no_retired_abstain_is_in_the_built_dataset():
    rows = list(_rows())
    assert len(rows) > 5000, "the built dataset is missing or tiny; rebuild it before trusting this test"
    bad = [(r["id"], r["question"]) for r in rows if _is_retired_abstain(r)]
    assert bad == [], bad


def test_the_retirement_replaced_the_abstains_with_answered_questions():
    """The conversion is real: the leave fact answers the same occupations (batch_01r), so the questions were moved, not just dropped."""
    d = json.load(io.open(os.path.join(REPO, "docs", "qwen17_authored_questions", "batch_01r.json"), encoding="utf-8"))
    qs = " ".join(q["q"].lower() for q in d["annual_leave_days"])
    for word in ("mgahawa", "duka", "shule binafsi", "nyumbani"):
        assert word in qs, word
