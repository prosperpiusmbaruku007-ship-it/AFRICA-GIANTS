"""CHIKE v2 numbered topic menu (founder, 2026-12-02): a SHORT continuation opener ('na NSSF je?', 'vipi kuhusu PAYE?') with NO session context and a menu topic is answered with ONE model-free numbered
menu built only from that topic's locked facts; '1'/'2'/'3' fills it through the pending slot; WITH context the same opener stays a follow-up; a follow-up flag with nothing to follow asks.
Planted in scratch/plants_menu.py: reverting each limb must turn a test here red."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import FakeCore, NOW, fr, run  # noqa: E402

from chike import clarification as clar  # noqa: E402
from chike.core_v2 import policy  # noqa: E402

OPENERS = [("na NSSF je?", "nssf"), ("vipi kuhusu PAYE?", "paye"), ("na SDL?", "sdl"), ("na WCF je?", "wcf"), ("vipi kuhusu nssf", "nssf"), ("na NSSF yake?", "nssf"), ("je na PAYE?", "paye"), ("na vipi kuhusu WCF?", "wcf")]
_LF = json.load(open(os.path.join(os.path.dirname(__file__), "..", "scripts", "locked_facts.json"), encoding="utf-8"))
LOCKED = _LF["facts"] if isinstance(_LF, dict) and "facts" in _LF else _LF


@pytest.mark.parametrize("text,topic", OPENERS)
def test_a_continuation_opener_with_no_context_gets_the_topic_menu_before_the_model(text, topic):
    core = FakeCore({text: fr("other", "other", conf="high", is_followup=True)})
    r, ans = run(core, text)
    assert r["reply"] == clar.topic_menu_text(topic) and r["path"] == clar.V2_ROUTE_TOPIC_MENU
    assert r["action"] == "clarify" and r["clarify"] is True and r["model_calls"] == 0 and r["guards"] == []
    assert ans.questions == [] and core.understand_calls == 0
    assert r["session"]["pending"] == {"kind": "menu", "topic": topic}
    assert r["reply"].count("\n") == 4 and "1)" in r["reply"] and "2)" in r["reply"] and "3)" in r["reply"]


def test_the_nssf_menu_is_the_founders_example():
    t = clar.topic_menu_text("nssf")
    assert t.startswith("Ungependa kujua nini kuhusu NSSF?") and "1) Kiwango cha mchango" in t and "2) Tarehe ya mwisho ya kulipa" in t and "3) Adhabu ya kuchelewa" in t


@pytest.mark.parametrize("topic", sorted(clar.TOPIC_MENUS))
def test_every_choice_is_owned_by_a_confirmed_locked_fact_of_that_topic(topic):
    for label, question, key in clar.TOPIC_MENUS[topic][1]:
        assert key in LOCKED, f"{key} is not a locked fact"
        assert str(LOCKED[key].get("status", "")).upper().startswith("CONFIRMED"), (key, LOCKED[key].get("status"))
        assert key.startswith(topic), (topic, key)
    assert len(clar.TOPIC_MENUS[topic][1]) == 3


@pytest.mark.parametrize("topic", sorted(clar.TOPIC_MENUS))
def test_every_choice_question_is_routed_by_the_existing_path_without_a_clarification(topic):
    from test_core_v2 import Ans
    for i, (_l, question, _k) in enumerate(clar.TOPIC_MENUS[topic][1], 1):
        ans = Ans()
        out = ans.answer(question)
        assert not out["path"].endswith(":ask") and out["path"] != "clarification", (question, out["path"])
        assert clar.topic_menu_question(topic, str(i)) == question


@pytest.mark.parametrize("choice,idx", [("1", 0), ("2", 1), ("3", 2), ("2)", 1), ("chaguo 3", 2), (" 1 ", 0)])
def test_the_number_reply_fills_the_menu_and_costs_no_model_call(choice, idx):
    core = FakeCore({})
    r1, _ = run(core, "na NSSF je?")
    r2, ans = run(core, choice, sess=r1["session"], now=NOW + 5)
    assert ans.questions == [clar.TOPIC_MENUS["nssf"][1][idx][1]] and r2["v2"]["pending_used"] is True and r2["session"]["pending"] is None
    assert core.understand_calls == 0 and r2["frame"]["source"] == "menu_choice"


@pytest.mark.parametrize("reply", ["4", "0", "tatu", "NSSF ni nini?"])
def test_a_reply_that_is_not_a_choice_clears_the_menu_and_is_understood_normally(reply):
    core = FakeCore({reply: fr("nssf", "rate", conf="high")})
    r1, _ = run(core, "na NSSF je?")
    r2, ans = run(core, reply, sess=r1["session"], now=NOW + 5)
    assert r2["session"]["pending"] is None and not r2["v2"].get("pending_used")


@pytest.mark.parametrize("text", ["na NSSF je?", "vipi kuhusu PAYE?"])
def test_with_session_context_the_same_opener_stays_a_followup(text):
    topic = "nssf" if "NSSF" in text else "paye"
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000}), text: fr(topic, "compute", is_followup=True, slots={"salary_one_employee": 800000})})
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    r2, ans = run(core, text, sess=r1["session"], now=NOW + 5)
    assert r2["path"] != clar.V2_ROUTE_TOPIC_MENU and r2["v2"].get("policy") != "continuation_opener_menu" and core.understand_calls == 2


@pytest.mark.parametrize("text", ["na NSSF je? nina wafanyakazi 6", "na 900000?", "na NSSF 900000?", "na NSSF PAYE?", "na NSSF michango?", "na NSSF na PAYE je?", "na kodi je?", "vipi kuhusu hiyo?", "NSSF", "nina swali kuhusu NSSF", "na EFD je?", "na TIN?"])
def test_things_that_are_not_a_short_single_topic_opener_get_no_menu(text):
    assert policy.continuation_opener_topic(text) is None


def test_the_menu_is_not_in_the_instant_send_table():
    """held for review like any other reply: adding a string to the instant table is a change to the 2026-12-01 amendment, not a code change"""
    texts = {clar.topic_menu_text(t) for t in clar.TOPIC_MENUS}
    assert not texts & set(clar.INSTANT_CLARIFICATION_TEXTS)
    assert clar.V2_ROUTE_TOPIC_MENU not in {p for _t, p in clar.INSTANT_CLARIFICATION_PAIRS}


# ---- a follow-up with nothing to follow ----

def test_a_followup_flag_with_no_history_and_no_topic_asks():
    core = FakeCore({"vipi kuhusu hiyo?": fr("other", "other", conf="high", is_followup=True)})
    r, ans = run(core, "vipi kuhusu hiyo?")
    assert r["reply"] == clar.V2_NOT_UNDERSTOOD and ans.questions == [] and r["v2"]["policy"] == "followup_without_context"


def test_the_same_flag_after_an_answer_is_a_real_followup():
    core = FakeCore({"PAYE ya mshahara wa 800000 ni ngapi?": fr("paye", "compute", slots={"salary_one_employee": 800000}), "kwa nini?": fr("other", "other", conf="high", is_followup=True)})
    r1, _ = run(core, "PAYE ya mshahara wa 800000 ni ngapi?")
    r2, _ = run(core, "kwa nini?", sess=r1["session"], now=NOW + 5)
    assert r2["v2"].get("policy") != "followup_without_context"


def test_a_followup_flag_after_small_talk_only_is_not_treated_as_nothing_to_follow():
    """the history limb of the guard: the session HAS an earlier turn (small talk), so the 'no context' rule must not fire (no remembered topic exists to rescue the plant here)"""
    core = FakeCore({"asante": fr("other", "other", is_smalltalk=True), "vipi kuhusu hiyo?": fr("other", "other", conf="high", is_followup=True)})
    r1, _ = run(core, "asante")
    r2, _ = run(core, "vipi kuhusu hiyo?", sess=r1["session"], now=NOW + 5)
    assert r2["v2"].get("policy") != "followup_without_context"
