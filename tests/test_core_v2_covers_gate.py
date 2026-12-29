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


def test_no_cover_gives_the_approved_sina_uhakika_line_and_v1_text_is_never_sent():
    # 2026-12-04: the gate now runs AFTER the existing path, so v1 answers once and its text is DISCARDED when the gate abstains (it decides by outcome, not by prediction)
    ans = ScoredAns([(SW, 0.93)])
    r = run(core_for(flat((), covers=False)), ans)
    assert len(ans.questions) == 1 and "MODEL SENTENCE" not in r["reply"]
    assert r["path"] == "fact:v2:covers:unsure" and r["reply"].startswith("Sina uhakika na hilo; thibitisha na ")
    assert r["v2"]["phrase"]["why"] == "model_says_none"


def test_below_the_floor_is_unsure_with_no_model_call():
    core = core_for(flat((1,)))
    ans = ScoredAns([(SW, 0.40)])
    r = run(core, ans)
    assert r["path"] == "fact:v2:covers:unsure" and core.phrase_json_calls == 0 and len(ans.questions) == 1 and "MODEL SENTENCE" not in r["reply"]


def test_any_gate_failure_falls_to_v1_not_to_silence():
    for core in (core_for(flat((1,)), boom=True), core_for("not json"), core_for({"covers": True, "first": "0", "second": "1"})):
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
    for raw in ('{"covers": true, "first": "5", "second": "0"}', '{"covers": true, "first": "0", "second": "3"}'):      # out of range / a second pick with no first (a REPEATED index is no longer a bad shape, 2026-12-04)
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


# ---- 2026-12-04 (the 10:42 phone failure, R45): the gate applies ONLY to a result that is still the plain v1 FACT path ----

def _no_cover_core(text, frame):
    return SelectCore({text: frame}, reply=flat((), covers=False))


def _gate_ran(r):
    return (r.get("v2") or {}).get("phrase") is not None


def test_R45_nna_wafanyakazi_9_sdl_reaches_the_engine_even_when_the_judge_says_not_covered():
    text = "nna wafanyakazi 9 sdl"
    core = _no_cover_core(text, fr("sdl", "applicability", slots={"employee_count": 9}))
    ans = ScoredAns([(SW, 0.93)])
    r = P.handle(text, None, core=core, answerer=ans, now=NOW, covers_enabled=True, phrase_min_score=0.8)
    assert r["path"] == "engine:sdl" and r["reply"].startswith("Hapana") and "wafanyakazi 9" in r["reply"], r["reply"]
    assert r["path"] != "fact:v2:covers:unsure" and "Sina uhakika" not in r["reply"]


def test_an_engine_answer_reached_by_recovery_is_never_gated():
    text = "tuna wafannyakkayi 6 natakiwa kulipa sdl"                    # beyond the v21 PC3 repair, so the recovery step still runs
    core = _no_cover_core(text, fr("sdl", "applicability", slots={"employee_count": 6}))
    r = P.handle(text, None, core=core, answerer=ScoredAns([(SW, 0.93)]), now=NOW, covers_enabled=True, phrase_min_score=0.8)
    assert r["v2"].get("recovered_headcount") is True and r["path"].startswith("engine:sdl") and not _gate_ran(r)


def test_an_engine_compute_answer_is_never_gated():
    text = "Nilipe PAYE kiasi gani? mshahara wangu ni 800000"
    core = _no_cover_core(text, fr("paye", "compute", slots={"salary_one_employee": 800000}))
    r = P.handle(text, None, core=core, answerer=ScoredAns([(SW, 0.93)]), now=NOW, covers_enabled=True, phrase_min_score=0.8)
    assert r["path"].startswith("engine:paye") and not _gate_ran(r) and "Sina uhakika" not in r["reply"]


def test_a_clarification_is_never_gated():
    text = "Je, SDL inanihusu?"
    core = _no_cover_core(text, fr("sdl", "applicability"))
    r = P.handle(text, None, core=core, answerer=ScoredAns([(SW, 0.93)]), now=NOW, covers_enabled=True, phrase_min_score=0.8)
    assert r["path"].endswith(":ask") and not _gate_ran(r)


def test_a_plain_fact_answer_is_still_gated_positive_control():
    # without this the tests above would pass if the gate were simply deleted
    r = run(core_for(flat((), covers=False)), ScoredAns([(SW, 0.93)]))
    assert _gate_ran(r) and r["path"] == "fact:v2:covers:unsure"


# ---- 2026-12-04, second phone failure (11:22): the founder's phone is ALSO on the PHRASE list, and the PHRASE step had the same defect. Every step must be outcome-gated, each with a REFUSING judge ----

def _refusing_core(mode, text, frame):
    from test_core_v2_phrase import PhraseCore
    if mode == "phrase":
        return PhraseCore({text: frame}, reply={"covers": False, "answer": "", "authority": "tra"})
    return SelectCore({text: frame}, reply=flat((), covers=False))


import pytest  # noqa: E402


@pytest.mark.parametrize("mode", ["phrase", "select", "covers"])
def test_R45_phone_message_reaches_the_engine_under_every_step_with_a_refusing_judge(mode):
    text = "nna wafanyakazi 9 sdl"
    core = _refusing_core(mode, text, fr("sdl", "applicability", slots={"employee_count": 9}))
    flags = {"phrase": dict(phrase_enabled=True), "select": dict(select_enabled=True), "covers": dict(covers_enabled=True)}[mode]
    r = P.handle(text, None, core=core, answerer=ScoredAns([(SW, 0.93)]), now=NOW, phrase_min_score=0.8, **flags)
    assert r["path"] == "engine:sdl" and r["reply"].startswith("Hapana") and "wafanyakazi 9" in r["reply"], (mode, r["path"], r["reply"])
    assert (r.get("v2") or {}).get("phrase") is None, "the step never ran: the final answer was an engine's"


@pytest.mark.parametrize("mode", ["phrase", "select"])
def test_a_plain_fact_question_is_still_judged_by_the_phrase_and_select_steps_positive_control(mode):
    core = _refusing_core(mode, Q, fr("business_registration", "rate"))
    flags = {"phrase": dict(phrase_enabled=True), "select": dict(select_enabled=True)}[mode]
    r = P.handle(Q, None, core=core, answerer=ScoredAns([(SW, 0.93)]), now=NOW, phrase_min_score=0.8, **flags)
    assert r["path"].endswith(":unsure") and r["reply"].startswith("Sina uhakika na hilo"), (mode, r["path"])


# ---- 2026-12-04: the EXACT shapes the live judge returned on 18 of 62 fact turns (eval/results/covers_badshape_before_2026_12_04.json) ----
# A repeated index is ONE pick. Before the fix each was a `bad_shape`, the gate returned a fallback, and v1's answer shipped UNCHANGED (the gate failed OPEN).
LIVE_SHAPES = [
    ('{\n  "covers": true,\n  "first":  "1",\n  "second": "1"\n}', "covered"),             # 14 of 18
    ('{\n  "covers": true,\n  "first":  "2",\n  "second": "2"\n}', "covered"),             # 3 of 18 (4 candidates)
    ('{\n  "covers": false,\n  "first":  "1",\n  "second": "1"\n}', "model_says_none"),    # 1 of 18: a "does not cover" that the old parse threw away
]


def test_the_exact_live_repeated_index_shapes_are_judged_not_failed_open():
    for raw, why in LIVE_SHAPES:
        ans = ScoredAns([(SW, 0.93), (OTHER, 0.9), (SW + " a", 0.88), (SW + " b", 0.86)])
        r = run(core_for(raw), ans)
        assert r["v2"]["phrase"]["why"] == why, (raw, r["v2"]["phrase"])


def test_a_live_does_not_cover_with_a_repeated_index_now_abstains_instead_of_shipping_v1():
    ans = ScoredAns([(SW, 0.93)])
    r = run(core_for(LIVE_SHAPES[2][0]), ans)
    assert r["path"] == "fact:v2:covers:unsure" and r["reply"].startswith("Sina uhakika na hilo; thibitisha na ") and "MODEL SENTENCE" not in r["reply"]


def test_a_covering_repeated_index_lets_v1_answer_unchanged_exactly_like_any_covering_verdict():
    ans = ScoredAns([(SW, 0.93), (OTHER, 0.9)])
    r = run(core_for(LIVE_SHAPES[0][0]), ans)
    base = P.handle(Q, None, core=core_for(flat((1,))), answerer=ScoredAns([(SW, 0.93), (OTHER, 0.9)]), now=NOW, phrase_min_score=0.8)
    assert r["path"] == "fact" and r["reply"] == base["reply"] and r["v2"]["phrase"]["why"] == "covered"
