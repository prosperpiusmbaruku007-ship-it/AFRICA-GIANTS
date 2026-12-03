# -*- coding: utf-8 -*-
"""The v2 COVERS GATE (founder, 2026-12-03, decision 2): in front of the v1 fact path, Qwen judges whether any retrieved fact covers the question. No cover (or the best score is below the floor) ->
"Sina uhakika na hilo; thibitisha na <authority>"; otherwise v1 answers EXACTLY as today (its own guards). The gate never sends fact text. Also decision 3: a bad-shape judgement logs the raw model output.
Real pipeline, scripted fakes. Planted by scratch/plants_covers_gate.py. No hold-out sentence is used (R21)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import NOW, fr  # noqa: E402
from test_core_v2_phrase import ScoredAns, Q  # noqa: E402
from test_core_v2_select import SelectCore, SW, OTHER, flat  # noqa: E402

from chike.core_v2 import pipeline as P, selection as SEL  # noqa: E402


def run(core, ans, covers=True, **kw):
    return P.handle(Q, None, core=core, answerer=ans, now=NOW, covers_enabled=covers, phrase_min_score=0.8, **kw)


def core_for(reply, **kw):
    return SelectCore({Q: fr("business_registration", "rate")}, reply=reply, **kw)


def test_a_covering_verdict_lets_v1_answer_unchanged_and_sends_no_fact_text():
    ans = ScoredAns([(SW, 0.93), (OTHER, 0.55)])
    r = run(core_for(flat((1,))), ans)
    assert ans.questions, "v1 answered"
    assert r["v2"]["phrase"]["why"] == "covered"
    base = P.handle(Q, None, core=core_for(flat((1,))), answerer=ScoredAns([(SW, 0.93)]), now=NOW, phrase_min_score=0.8)
    assert r["reply"] == base["reply"], "the gated reply is byte-identical to plain v1"


def test_no_cover_gives_the_approved_sina_uhakika_line_and_v1_never_answers():
    ans = ScoredAns([(SW, 0.93)])
    r = run(core_for(flat((), covers=False)), ans)
    assert ans.questions == []
    assert r["path"] == "fact:v2:covers:unsure" and r["reply"].startswith("Sina uhakika na hilo; thibitisha na ")
    assert r["v2"]["phrase"]["why"] == "model_says_none"


def test_below_the_floor_is_unsure_with_no_model_call():
    core = core_for(flat((1,)))
    ans = ScoredAns([(SW, 0.40)])
    r = run(core, ans)
    assert r["path"] == "fact:v2:covers:unsure" and core.phrase_json_calls == 0 and ans.questions == []


def test_any_gate_failure_falls_to_v1_not_to_silence():
    for core in (core_for(flat((1,)), boom=True), core_for("not json"), core_for({"covers": True, "first": "1", "second": "1"})):
        ans = ScoredAns([(SW, 0.93)])
        r = run(core, ans)
        assert ans.questions and r["path"] == "fact", "a failed gate must not block a question"


def test_an_english_key_row_does_not_stop_a_covering_verdict_from_passing():
    from test_core_v2_select import ENG
    ans = ScoredAns([(ENG, 0.93)])
    r = run(core_for(flat((1,))), ans)
    assert ans.questions and r["path"] == "fact", "the gate judges coverage; whether a row is user-facing matters only to SELECT"


def test_the_gate_is_off_unless_asked_for():
    core = core_for(flat((), covers=False))
    ans = ScoredAns([(SW, 0.93)])
    r = run(core, ans, covers=False)
    assert core.phrase_json_calls == 0 and ans.questions and r["path"] == "fact"


def test_select_wins_when_both_are_asked_and_the_gate_never_sends_a_picked_fact():
    ans = ScoredAns([(SW, 0.93)])
    r = P.handle(Q, None, core=core_for(flat((1,))), answerer=ans, now=NOW, select_enabled=True, covers_enabled=True, phrase_min_score=0.8)
    assert r["path"] == "fact:v2:select"
    r2 = run(core_for(flat((1,))), ScoredAns([(SW, 0.93)]))
    assert r2["path"] != "fact:v2:select" and r2["path"] != "fact:v2:covers"


def test_bad_shape_logs_the_raw_model_output_and_nothing_from_the_question():
    for raw in ('{"covers": true, "first": "2", "second": "2"}', '{"covers": true, "first": "0", "second": "3"}'):
        ans = ScoredAns([(SW, 0.93), (OTHER, 0.9)])
        r = run(core_for(raw), ans)
        d = r["v2"]["phrase"]
        assert d["why"] == "bad_shape" and d["raw"] == raw and d["n_cands"] == 2
        assert Q not in json.dumps(d) and SW[:30] not in json.dumps(d), "no question or fact text in the diagnostic"


def test_the_raw_log_is_capped_and_a_non_json_output_is_recorded_too():
    assert SEL._raw_for_log("x" * 500) == "x" * 120 and SEL._raw_for_log(None) is None
    r = run(core_for("garbage-not-json"), ScoredAns([(SW, 0.93)]))
    d = r["v2"]["phrase"]
    assert d["why"].startswith("select_error:") and d["raw"] == "garbage-not-json"


def test_the_phrase_step_is_not_hijacked_by_the_gate_when_only_phrase_is_enabled():
    from test_core_v2_phrase import PhraseCore, GOOD
    core = PhraseCore({Q: fr("business_registration", "rate")}, reply=GOOD)
    r = P.handle(Q, None, core=core, answerer=ScoredAns([(SW, 0.93)]), now=NOW, phrase_enabled=True, phrase_min_score=0.8)
    assert r["path"] == "fact:v2", "covers off + phrase on is the phrase step, not the covers gate"
