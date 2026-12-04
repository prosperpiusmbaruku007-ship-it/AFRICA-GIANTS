# -*- coding: utf-8 -*-
"""The v2 SELECT step (founder, 2026-12-03): "SELECT, don't write". The model PICKS which retrieved verified fact answers the question (guided JSON {covers, picks}); the reply is that fact's OWN text plus
the deterministic authority line. And THE HARD RULE (founder, 2026-12-02): every final reply, however produced (v1, phrase, select), passes the production guard stage before it is sent.
Run through the REAL pipeline with scripted fakes. Planted on a throwaway copy by scratch/plants_select.py. NO hold-out sentence is used (R21)."""
import json
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, FakeCore, NOW, fr  # noqa: E402
from test_core_v2_phrase import PhraseCore, ScoredAns, Q  # noqa: E402

from chike.core_v2 import phrase as PH, pipeline as P, selection as SEL  # noqa: E402

SW = "Ada ya kila mwaka ya BRELA ni kiasi gani? Ada ya kuwasilisha annual return ni TZS 22,000. Thibitisha na BRELA (brela.go.tz). Ukichelewa, faini ni TZS 2,500 kwa mwezi."
SW_BODY = "Ada ya kuwasilisha annual return ni TZS 22,000. Ukichelewa, faini ni TZS 2,500 kwa mwezi."
ENG = "brela annual return fee: The annual return filing fee is TZS 22,000 (item 7 of the BRELA schedule)."
OTHER = "Kampuni lazima iwe na mkurugenzi mmoja au zaidi."


class SelectCore(PhraseCore):
    """PhraseCore whose guided call is the SELECT schema"""

    def phrase_json(self, messages, schema, max_tokens):
        self.phrase_json_calls += 1
        self.prompts.append(messages)
        assert schema is SEL.SELECT_SCHEMA, "the select call must use the select schema"
        if self.boom:
            raise RuntimeError("core down")
        return self.reply if isinstance(self.reply, str) else json.dumps(self.reply)


def flat(picks=(), covers=True):
    """the model's reply in the FLAT schema: first / second are string digits, "0" = no pick (no array: the array form made the live core raise ExecutionError)"""
    p = list(picks) + [0, 0]
    return {"covers": covers, "first": str(p[0]), "second": str(p[1])}


def core_for(picks=(1,), covers=True, **kw):
    return SelectCore({Q: fr("business_registration", "rate")}, reply=flat(picks, covers), **kw)


def go(core, ans, text=Q, floor=0.8, ans_cls=None):
    return P.handle(text, None, core=core, answerer=ans, now=NOW, select_enabled=True, phrase_min_score=floor)


# ---- 1: the reply is the fact's own words, trimmed, plus the deterministic authority ----
def test_the_reply_is_the_selected_facts_own_text_plus_the_deterministic_authority_line():
    ans = ScoredAns([(SW, 0.93), (OTHER, 0.55)])
    core = core_for()
    r = go(core, ans)
    assert r["path"] == "fact:v2:select" and len(ans.questions) == 1 and "MODEL SENTENCE" not in r["reply"], "2026-12-04: v1 answers once first (outcome-based gating); its text is discarded"
    assert r["reply"] == SW_BODY + "\nThibitisha na BRELA (brela.go.tz)."
    assert r["model_calls"] == 3 and r["v2"]["phrase"]["why"] == "picked" and r["v2"]["phrase"]["picks"] == [1]
    assert r["facts"] == [SW, OTHER], "the reviewer sees what retrieval SERVED"


def test_no_word_of_the_reply_comes_from_the_model():
    """the model returns only integers; every word a participant reads is the fact's or the fixed authority line"""
    r = go(core_for(), ScoredAns([(SW, 0.93)]))
    allowed = set(re.findall(r"\w+", (SW + " " + PH.AUTHORITIES["brela"]).lower())) | {"thibitisha", "na"}
    assert set(re.findall(r"\w+", r["reply"].lower())) <= allowed


def test_the_trim_drops_a_leading_question_and_an_inner_thibitisha_sentence_and_never_rewrites_a_word():
    assert SEL.trim(SW) == SW_BODY
    assert SEL.trim("Ada ni TZS 22,000.") == "Ada ni TZS 22,000."
    assert SEL.trim("Hakuna kizingiti. Thibitisha na TRA (tra.go.tz).") == "Hakuna kizingiti."
    q_only = "Ada ni kiasi gani?"
    assert SEL.trim(q_only) == q_only, "a fact that is only a question is left alone (nothing to keep otherwise)"


def test_the_authority_is_deterministic_never_the_models():
    core = SelectCore({Q: fr("business_registration", "rate")}, reply={**flat((1,)), "authority": "kazi"})
    r = go(core, ScoredAns([(SW, 0.93)]))
    assert r["reply"].endswith("Thibitisha na BRELA (brela.go.tz).") and "kazi.go.tz" not in r["reply"]


# ---- 2: an English model-facing row is NEVER sent to a participant ----
def test_an_english_key_row_is_not_sent_and_the_cost_is_counted():
    assert not SEL.is_user_facing(ENG) and SEL.is_user_facing(SW)
    r = go(core_for(), ScoredAns([(ENG, 0.93)]))
    assert r["reply"].startswith("Sina uhakika na hilo; thibitisha na ") and r["path"] == "fact:v2:select:unsure"
    d = r["v2"]["phrase"]
    assert d["why"] == "picked_english_row" and d["english_pick"] is True and r["model_calls"] == 3, "(understanding + the discarded v1 answer + the pick) counted, so the case for Swahili renderings can be priced"


def test_a_mixed_pick_sends_only_the_user_facing_row():
    r = go(core_for(picks=(1, 2)), ScoredAns([(ENG, 0.93), (SW, 0.92)]))
    assert r["path"] == "fact:v2:select" and "TZS 22,000" in r["reply"] and "brela annual return fee" not in r["reply"] and r["v2"]["phrase"]["english_pick"] is True


# ---- 3: "none" and every refusal path ----
@pytest.mark.parametrize("name,core_kw,scored,why,calls", [
    ("model says it covers nothing", dict(picks=(), covers=False), [(SW, 0.93)], "model_says_none", 2),
    ("covers true but no pick", dict(picks=(), covers=True), [(SW, 0.93)], "model_says_none", 2),
    ("below the floor: no model call", dict(), [(SW, 0.50)], "below_floor", 1),
])
def test_none_is_the_unsure_reply_never_a_guess(name, core_kw, scored, why, calls):
    core = core_for(**core_kw)
    r = go(core, ScoredAns(scored))
    assert r["reply"].startswith("Sina uhakika na hilo; thibitisha na BRELA (brela.go.tz).") and r["path"] == "fact:v2:select:unsure" and r["v2"]["phrase"]["why"] == why, name
    assert r["model_calls"] == calls + 1 and core.phrase_json_calls == (0 if why == "below_floor" else 1)


@pytest.mark.parametrize("reply,why", [
    ({"covers": True, "first": "5", "second": "0"}, "bad_shape"), ({"covers": True, "first": "0", "second": "1"}, "bad_shape"),
    ({"covers": True, "first": "x", "second": "0"}, "bad_shape"), ({"covers": True, "first": 1, "second": "0"}, "bad_shape"), ({"covers": True, "first": True, "second": "0"}, "bad_shape"),
    ({"covers": "yes", "first": "1", "second": "0"}, "bad_shape"), ({"covers": True, "first": "1"}, "bad_shape"), ({"covers": True, "picks": [1]}, "bad_shape"), ("not json", "select_error:JSONDecodeError"),
])
def test_a_bad_selection_falls_back_to_the_v1_answer_unchanged(reply, why):
    ans = ScoredAns([(SW, 0.93), (OTHER, 0.9)])
    r = go(SelectCore({Q: fr("business_registration", "rate")}, reply=reply), ans)
    assert r["path"] != "fact:v2:select" and ans.questions == [Q] and r["v2"]["phrase"]["why"] == why


def test_a_core_error_falls_back_to_v1():
    ans = ScoredAns([(SW, 0.93)])
    r = go(core_for(boom=True), ans)
    assert ans.questions == [Q] and r["v2"]["phrase"]["why"] == "select_error:RuntimeError"


# ---- 4: coverage and locality are deterministic and run around the model ----
def test_an_uncovered_subject_is_refused_before_any_model_call():
    core = SelectCore({}, reply=flat((1,)))
    out = SEL.run(core, ScoredAns([("Class C ni kwa watafiti, wastaafu na wamishonari.", 0.95)]), "Ada ya kibali cha makazi Class C ni kiasi gani?", ["Ada ya kibali cha makazi Class C ni kiasi gani?"])
    assert out["kind"] == "unsure" and core.phrase_json_calls == 0 and out["diag"]["why"].startswith("uncovered:ask_fee_no_figure") and out["text"].endswith("Idara ya Uhamiaji (immigration.go.tz).")


def test_a_pick_of_an_unrelated_row_that_carries_another_figure_is_blocked_by_locality():
    q = "Kiwango cha kodi ya zuio ya riba ni asilimia ngapi?"
    interest = "Kodi ya zuio ya riba (interest withholding) ni asilimia 7 (mfano wa majaribio)."
    rent = "Unalipa pango? Kata asilimia 10 ya pango kabla ya kumlipa mwenye nyumba."
    out = SEL.run(SelectCore({}, reply=flat((2,))), ScoredAns([(interest, 0.96), (rent, 0.95)]), q, [q])
    assert out["kind"] == "unsure" and out["diag"]["why"].startswith("locality:untraced_number:10")
    ok = SEL.run(SelectCore({}, reply=flat((1,))), ScoredAns([(interest, 0.96), (rent, 0.95)]), q, [q])
    assert ok["kind"] == "picked" and "asilimia 7" in ok["text"], "positive control: the right pick passes the same checks"


# ---- 5: THE HARD RULE ----
class GuardAns(ScoredAns):
    """records the guard call; `mode` = 'real' (the production stage) | 'rewrite' | 'raise' | 'absent'"""

    def __init__(self, scored, mode="real"):
        super().__init__(scored)
        self.mode, self.guard_calls = mode, []

    def guard_text(self, q, text, facts):
        self.guard_calls.append((q, text, list(facts)))
        if self.mode == "raise":
            raise RuntimeError("guard stage down")
        if self.mode == "rewrite":
            return "TEXT AFTER THE GUARD", "replaced"
        return self.orch.guard_text(q, text, facts)


def test_every_selected_reply_passes_the_guard_stage_and_its_output_is_what_is_sent():
    ans = GuardAns([(SW, 0.93)], mode="rewrite")
    r = go(core_for(), ans)
    assert len(ans.guard_calls) == 1 and ans.guard_calls[0][1].endswith("Thibitisha na BRELA (brela.go.tz).")
    assert r["reply"] == "TEXT AFTER THE GUARD" and r["guards"] == ["replaced"] and r["path"] == "fact:v2:select"


def test_every_phrased_reply_passes_the_guard_stage_too():
    ans = GuardAns([(SW_BODY, 0.93)], mode="rewrite")
    r = P.handle(Q, None, core=PhraseCore({Q: fr("business_registration", "rate")}, reply={"covers": True, "answer": "Ada ni TZS 22,000."}), answerer=ans, now=NOW, phrase_enabled=True)
    assert len(ans.guard_calls) == 1 and r["reply"] == "TEXT AFTER THE GUARD" and r["path"] == "fact:v2"


def test_if_the_guard_stage_cannot_run_nothing_unguarded_is_sent():
    ans = GuardAns([(SW, 0.93)], mode="raise")
    r = go(core_for(), ans)
    assert r["path"] != "fact:v2:select" and ans.questions == [Q], "fell through to the v1 answer, which has its own guards"
    assert r["v2"]["phrase"]["guard_error"] == "RuntimeError"


def test_an_answerer_with_no_guard_stage_never_sends_a_selected_reply():
    class NoGuard(ScoredAns):
        guard_text = None
    ans = NoGuard([(SW, 0.93)])
    r = go(core_for(), ans)
    assert r["path"] != "fact:v2:select" and ans.questions == [Q]


def test_the_real_guard_stage_corrects_a_selected_row_that_states_a_wrong_constant():
    """the specimen: a verified-looking row that gives a non-resident dividend rate of 15% is REPLACED by the locked statement (D-FIDELITY-16, a constant), on the select path exactly as on v1"""
    q = "Gawio kwa mwekezaji asiye mkazi linakatwa kodi ya zuio asilimia ngapi?"
    wrong = "Gawio kwa asiye mkazi linakatwa asilimia 15."
    ans = GuardAns([(wrong, 0.95)], mode="real")
    assert ans.is_fact(q), "the specimen must be on the fact path or the select step is never entered"
    r = P.handle(q, None, core=SelectCore({q: fr("dividend", "rate")}, reply=flat((1,))), answerer=ans, now=NOW, select_enabled=True)
    assert r["path"] == "fact:v2:select" and r["guards"] == ["replaced"] and "5%" in r["reply"] and "asilimia 15" not in r["reply"], r["reply"]
    ans2 = GuardAns([(wrong, 0.95)], mode="real")
    r2 = P.handle(q, None, core=PhraseCore({q: fr("dividend", "rate")}, reply={"covers": True, "answer": wrong}), answerer=ans2, now=NOW, phrase_enabled=True)
    assert r2["guards"] == ["replaced"] and "asilimia 15" not in r2["reply"], "and on the phrase path"


def test_an_unsure_reply_is_fixed_copy_and_is_not_sent_through_the_guard_stage():
    ans = GuardAns([(SW, 0.50)], mode="rewrite")
    r = go(core_for(), ans)
    assert ans.guard_calls == [] and r["reply"].startswith("Sina uhakika na hilo")


def test_select_wins_when_both_are_asked_for():
    ans = GuardAns([(SW, 0.93)], mode="real")
    r = P.handle(Q, None, core=core_for(), answerer=ans, now=NOW, phrase_enabled=True, select_enabled=True)
    assert r["path"] == "fact:v2:select"


def test_select_off_leaves_everything_as_it_was():
    ans = ScoredAns([(SW, 0.93)])
    r = P.handle(Q, None, core=core_for(), answerer=ans, now=NOW)
    assert r["path"] != "fact:v2:select" and ans.questions == [Q]


def test_two_distinct_picks_are_the_most_and_the_schema_has_no_array():
    """MAX two picks by construction (first / second); and the schema uses only constructs the live backend has accepted (object, boolean, string enum): no array, no uniqueItems, no integer enum"""
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                yield k, v
                yield from walk(v)
    keys = {k for k, _v in walk(SEL.SELECT_SCHEMA)}
    assert "uniqueItems" not in keys and "maxItems" not in keys and "items" not in keys
    assert {v["type"] for k, v in SEL.SELECT_SCHEMA["properties"].items()} == {"boolean", "string"}
    rows = [(f"Ada ya kila mwaka ya BRELA ni kiasi gani? Ada namba {i} ni TZS 22,000.", 0.95 - i * 0.005) for i in range(3)]
    r = go(core_for(picks=(1, 2)), ScoredAns(rows))
    assert r["path"] == "fact:v2:select" and r["v2"]["phrase"]["picks"] == [1, 2], "positive control: two picks are fine"
    assert SEL._parse_picks({"covers": True, "first": "3", "second": "0"}, 3) == [3] and SEL._parse_picks({"covers": True, "first": "3", "second": "0"}, 2) is None
    assert SEL._parse_picks({"covers": True, "first": "1", "second": "1"}, 3) == [1], "a repeated index is ONE pick (2026-12-04)"
    assert SEL._parse_picks({"covers": True, "first": "2", "second": "2"}, 1) is None, "...but still range-checked"
