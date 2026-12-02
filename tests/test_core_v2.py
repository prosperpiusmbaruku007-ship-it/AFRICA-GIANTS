"""CHIKE v2 (CORE_V2, 2026-12-03): session memory, pending-question-first, validation, policy, checker, phrase gating. A SCRIPTED fake core (the frame the model would return) drives the REAL
orchestrator and engines, so what is tested is everything AFTER the model: the model is never a source of facts or numbers.
Each limb is planted in scratch/plants_core_v2.py: reverting the code must turn a test here red."""
import importlib.util
import os

import pytest

from chike import answer_trace, classification as K, clarification as clar
from chike.core_v2 import checker, frame as F, pipeline as P, policy, session as S, validate as V
from chike.model_abstraction import FakeBackend
from chike.orchestrator import Orchestrator

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_core_v2", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

NOW = 1_800_000_000.0


def fr(topic="other", task="other", conf="high", **kw):
    slots = {k: None for k in F.SLOT_KEYS}
    slots.update(kw.pop("slots", {}))
    d = {"topic": topic, "task": task, "slots": slots, "missing": [], "is_followup": False, "is_correction": False, "is_smalltalk": False, "is_out_of_scope": False, "multi_topics": [], "confidence": conf}
    d.update(kw)
    return d


class FakeCore:
    """understand() returns the scripted frame for the NEWEST user message (the text after 'Ujumbe mpya wa mtumiaji:'); counts calls."""

    def __init__(self, script, phrase=None, fail=False):
        self.script, self.phrase_text, self.fail = script, phrase, fail
        self.understand_calls, self.phrase_calls = 0, 0

    def understand(self, messages, schema):
        self.understand_calls += 1
        if self.fail:
            raise RuntimeError("core down")
        import json
        last = messages[-1]["content"].split("Ujumbe mpya wa mtumiaji:")[1].split("\n\nToa JSON")[0].strip()
        return json.dumps(self.script[last])

    def phrase(self, messages, max_tokens):
        self.phrase_calls += 1
        return self.phrase_text


class Ans:
    """The real orchestrator + trace, as chike-inference would wrap it."""

    def __init__(self, facts=()):
        self.fake = FakeBackend(scripted_reply="MODEL SENTENCE")
        self.orch = Orchestrator(backend=self.fake, retriever=lambda _q: list(facts))
        self.questions = []
        self._facts = list(facts)

    def answer(self, q):
        self.questions.append(q)
        r = self.orch.answer(q)
        out = {"reply": r.text, "model_calls": r.model_calls}
        out.update(answer_trace.trace(r))
        return out

    def is_fact(self, q):
        return self.orch.route(q).kind == "fact"

    def retrieve(self, q):
        return list(self._facts)

    def guard_text(self, q, text, facts):
        """the production guard stage, exactly as chike-inference's answerer exposes it (the HARD RULE: a written / selected reply passes it before it is sent)"""
        return self.orch.guard_text(q, text, facts)


def run(core, text, sess=None, now=NOW, ans=None, phrase=False, select=False):
    ans = ans or Ans()
    return P.handle(text, sess, core=core, answerer=ans, now=now, phrase_enabled=phrase, select_enabled=select), ans


# ---------------- 1. pending question first (no model) + memory ----------------

def test_a_bare_count_after_the_sdl_question_is_the_answer_and_costs_no_model_call():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability")})
    r1, _ = run(core, "Je, SDL inanihusu?")
    assert r1["reply"] == clar.applicability_clarification("sdl") and r1["path"] == "engine:sdl:ask"
    assert r1["session"]["pending"] == {"kind": "employee_count", "topic": "sdl"}
    calls = core.understand_calls
    r2, ans = run(core, "6", sess=r1["session"], now=NOW + 20)
    assert core.understand_calls == calls, "the pending question is tried FIRST: no model call for a bare '6'"
    assert "wafanyakazi 6" in r2["reply"] and r2["reply"].startswith("Hapana")
    assert r2["v2"]["pending_used"] is True and r2["session"]["pending"] is None
    assert ans.questions == ["Nina wafanyakazi 6, SDL inanihusu?"], "the engine got the CANONICAL question built from the validated slot"


def test_the_typo_that_hid_a_headcount_is_understood_by_the_frame_and_answered_by_the_engine():
    core = FakeCore({"nna wafanyakayi 6 natakiwa kulipa sdl": fr("sdl", "applicability", slots={"employee_count": 6})})
    r, _ = run(core, "nna wafanyakayi 6 natakiwa kulipa sdl")
    assert r["reply"].startswith("Hapana") and "wafanyakazi 6" in r["reply"] and r["path"] == "engine:sdl"


def test_a_correction_replaces_the_remembered_value():
    core = FakeCore({"nina wafanyakazi 6, SDL inanihusu?": fr("sdl", "applicability", slots={"employee_count": 6}),
                     "si hivyo, ni 8": fr("sdl", "applicability", slots={"employee_count": 8}, is_followup=True, is_correction=True)})
    r1, _ = run(core, "nina wafanyakazi 6, SDL inanihusu?")
    r2, _ = run(core, "si hivyo, ni 8", sess=r1["session"], now=NOW + 30)
    assert "wafanyakazi 8" in r2["reply"] and "wafanyakazi 6" not in r2["reply"]
    assert r2["session"]["slots"]["employee_count"] == 8


def test_a_followup_inherits_the_remembered_headcount_for_another_levy():
    core = FakeCore({"nina wafanyakazi 12, SDL inanihusu?": fr("sdl", "applicability", slots={"employee_count": 12}),
                     "na NSSF je?": fr("nssf", "applicability", slots={"employee_count": 12}, is_followup=True)})
    r1, _ = run(core, "nina wafanyakazi 12, SDL inanihusu?")
    r2, ans = run(core, "na NSSF je?", sess=r1["session"], now=NOW + 30)
    assert r2["session"]["slots"]["employee_count"] == 12 and r2["session"]["topic"] == "nssf"
    assert r2["path"].startswith("engine:nssf") or r2["path"] == "fact"


def test_the_session_expires_after_thirty_minutes_of_silence():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability"), "6": fr("other", "other", conf="low")})
    r1, _ = run(core, "Je, SDL inanihusu?")
    r2, _ = run(core, "6", sess=r1["session"], now=NOW + S.SESSION_TTL_S + 1)
    assert r2["v2"]["pending_used"] is False, "an expired session cannot be the context of a bare number"
    assert r2["reply"] == clar.V2_NOT_UNDERSTOOD


def test_malformed_stored_session_is_a_new_session_not_a_crash():
    for junk in (None, "x", {"v": 2}, {"v": 1, "updated": "nope"}, {"v": 1, "updated": NOW, "turns": 5}):
        s = S.load(junk, NOW)
        assert s["turns"] == [] and s["pending"] is None


def test_the_session_keeps_only_the_last_six_turns():
    s = S.new_session(NOW)
    for i in range(10):
        S.add_turn(s, "user", f"m{i}", NOW)
    assert len(s["turns"]) == S.MAX_TURNS and s["turns"][-1][1] == "m9"


# ---------------- 2. validation: every number is the user's own ----------------

def test_a_slot_value_the_user_never_wrote_is_dropped_and_the_engine_asks_instead():
    core = FakeCore({"natakiwa kulipa SDL?": fr("sdl", "applicability", slots={"employee_count": 6})})   # the model INVENTED 6
    r, ans = run(core, "natakiwa kulipa SDL?")
    assert r["reply"] == clar.applicability_clarification("sdl") and r["v2"]["violations"] == ["employee_count"]
    assert ans.questions == ["natakiwa kulipa SDL?"], "the engine got the user's own words; the invented 6 never reached it"
    assert r["session"]["slots"]["employee_count"] is None, "and it was not remembered"


@pytest.mark.parametrize("value,text,ok", [
    (6, "nna wafanyakayi 6", True), (800000, "mshahara ni 800,000", True), (500000, "salary ya 500k", True), (8000000, "payroll 8m", True),
    (900000, "laki tisa", True), (12, "kumi na wawili", True), (0, "sina wafanyakazi", True), (7, "nina wafanyakazi 6", False), (800000, "mshahara ni 80,000", False), (0, "nina wafanyakazi 6", False),
])
def test_grounding_reads_the_users_own_words_the_way_v1_does(value, text, ok):
    assert V.grounded(value, [text]) is ok


def test_paye_is_never_computed_on_a_total():
    core = FakeCore({"PAYE ya jumla ya mishahara yote ni milioni 8": fr("paye", "compute", slots={"payroll_total": 8000000})})
    r, ans = run(core, "PAYE ya jumla ya mishahara yote ni milioni 8")
    assert r["reply"] == clar.PAYE_PER_EMPLOYEE and "2,228,000" not in r["reply"] and ans.questions == ["PAYE ya jumla ya mishahara yote ni milioni 8"], "the existing path's own total guard answered, in the user's words"
    assert r["session"]["pending"] == {"kind": "salary_one_employee", "topic": "paye"}


def test_paye_ask_then_a_bare_salary_computes_per_employee():
    core = FakeCore({"Nilipe PAYE kiasi gani?": fr("paye", "compute")})
    r1, _ = run(core, "Nilipe PAYE kiasi gani?")
    assert r1["reply"] == clar.PAYE_SALARY_ASK
    r2, ans = run(core, "800000", sess=r1["session"], now=NOW + 15)
    assert "TZS 78,000" in r2["reply"] and ans.questions == ["PAYE ya mshahara wa TZS 800,000 kwa mwezi ni kiasi gani?"]


# ---------------- 3. policy ----------------

def test_a_fragment_with_no_context_is_not_understood_never_an_unrelated_answer():
    core = FakeCore({"6": fr("other", "other", conf="low")})
    r, ans = run(core, "6")
    assert r["reply"] == clar.V2_NOT_UNDERSTOOD and ans.questions == [] and r["model_calls"] == 0


@pytest.mark.parametrize("text,kind", [("asante", "thanks"), ("sawa", "ack"), ("wewe ni nani?", "who"), ("unaweza nini?", "can"), ("habari", "greeting")])
def test_small_talk_is_a_fixed_model_free_reply(text, kind):
    core = FakeCore({text: fr("other", "other", is_smalltalk=True)})
    r, ans = run(core, text)
    assert r["reply"] == clar.V2_SMALLTALK[kind] and r["model_calls"] == 0 and ans.questions == []


def test_small_talk_that_names_a_supported_topic_is_a_question_not_small_talk():
    core = FakeCore({"asante, na SDL je?": fr("other", "other", is_smalltalk=True, conf="high")})
    r, _ = run(core, "asante, na SDL je?")
    assert r["reply"] not in clar.V2_SMALLTALK.values()


def test_a_confident_out_of_scope_flag_with_no_supported_term_now_REFUSES_and_the_fact_path_never_sees_it():
    """CONTRACT CHANGED 2026-12-02 (founder, after the hold-out). This test used to assert the OPPOSITE ("the flag never refuses, it is handed to the existing path"), written when the flag marked 84 of 400
    IN-SCOPE gate questions out of scope (2026-12-03). The hold-out then showed five out-of-scope questions (an exchange rate among them: this very example) reaching the fact path, where invented figures were
    written. The flag now refuses ONLY when it is high-confidence AND the message names no supported-topic term; the conjunction is what keeps the 84/400 from returning (tests/test_core_v2_oos_gate.py)."""
    core = FakeCore({"bei ya dola leo ni ngapi?": fr("other", "other", is_out_of_scope=True, conf="high")})
    r, ans = run(core, "bei ya dola leo ni ngapi?")
    assert r["v2"]["policy"] == "oos_flag_no_supported_term" and ans.questions == [], "the fact path must never see it"
    assert r["reply"] == K.REFUSAL_TEXT and r["path"] == "refusal" and r["model_calls"] == 0


@pytest.mark.parametrize("text,conf", [
    ("lesen ya biashra inaisha lini?", "low"),                      # CP2 miss 1 (typo'd licence question marked out of scope)
    ("lesen ya biashra inaisha lini?", "high"),
    ("mfanyakazi mgeni anaweza kumiliki duka?", "low"),            # CP2 miss 2 (GN487A question marked out of scope)
    ("mfanyakazi mgeni anaweza kumiliki duka?", "high"),
])
def test_the_two_cp2_misses_are_answered_by_the_existing_path_never_refused_never_asked(text, conf):
    core = FakeCore({text: fr("other", "other", is_out_of_scope=True, conf=conf)})
    r, ans = run(core, text)
    assert ans.questions == [text] and r["reply"] != clar.V2_TOPIC_CLARIFY and r["v2"]["policy"].startswith("oos_flag_advisory")


def test_only_a_low_confidence_out_of_scope_flag_with_no_supported_term_asks_one_question():
    core = FakeCore({"nani atashinda uchaguzi?": fr("other", "other", is_out_of_scope=True, conf="low")})
    r, ans = run(core, "nani atashinda uchaguzi?")
    assert r["reply"] == clar.V2_TOPIC_CLARIFY and r["path"] == clar.V2_ROUTE_TOPIC_CLARIFY and ans.questions == [] and r["model_calls"] == 0


@pytest.mark.parametrize("text", ["leseni", "paye", "NSSF", "SDL", "VAT", "EFD", "TIN", "BRELA", "mgeni", "mshahara", "wafanyakazi", "mfanyakazi"])
def test_every_named_supported_term_hands_an_out_of_scope_flag_to_the_existing_path(text):
    assert policy.mentions_supported_term(f"swali kuhusu {text} ya biashara yangu")
    d = policy.decide(fr("other", "other", is_out_of_scope=True, conf="low"), {}, f"swali kuhusu {text}", [], S.new_session(NOW))
    assert d["action"] == "answer", "even at LOW confidence a supported term means the message is handed on, not asked about"


def test_a_stated_zero_headcount_is_answered_hapana_by_the_pending_path_and_by_the_model_path():
    core = FakeCore({"Je, SDL inanihusu?": fr("sdl", "applicability"), "sina wafanyakazi, SDL inanihusu?": fr("sdl", "applicability")})
    r1, _ = run(core, "Je, SDL inanihusu?")
    r2, _ = run(core, "sina wafanyakazi", sess=r1["session"], now=NOW + 10)
    assert r2["reply"].startswith("Hapana") and "wafanyakazi 0" in r2["reply"] and r2["v2"]["pending_used"]
    r3, _ = run(core, "sina wafanyakazi, SDL inanihusu?")                 # no pending, the model returned NO count: the deterministic read supplies the zero
    assert r3["reply"].startswith("Hapana") and r3["reply"] != clar.applicability_clarification("sdl")


def test_v1_reads_a_stated_zero_too_and_does_not_confuse_it_with_a_partial_group():
    ans = Ans()
    assert ans.answer("sina wafanyakazi, SDL inanihusu?")["reply"].startswith("Hapana")
    assert ans.answer("Je, SDL inanihusu?")["path"] == "engine:sdl:ask"          # control: no statement -> still asks


# ---------------- 4. failure, accounting ----------------

def test_a_core_failure_falls_back_to_v1_never_to_silence():
    r, _ = run(FakeCore({}, fail=True), "Je, SDL inanihusu?")
    assert r["fallback_v1"] is True and r["session"]["pending"] is None


def test_model_call_accounting_a_model_understood_engine_answer_is_not_model_free():
    core = FakeCore({"nna wafanyakayi 6 natakiwa kulipa sdl": fr("sdl", "applicability", slots={"employee_count": 6}), "asante": fr("other", "other", is_smalltalk=True)})
    answered, _ = run(core, "nna wafanyakayi 6 natakiwa kulipa sdl")
    assert answered["model_calls"] == 1, "the understanding call chose the slots: never eligible for model-free auto-send"
    fixed, _ = run(core, "asante")
    assert fixed["model_calls"] == 0 and fixed["guards"] == []


# ---------------- 5. checker + phrase ----------------

def test_checker_blocks_a_figure_that_traces_to_nothing_and_passes_traced_ones():
    ok, bad = checker.trace_check("SDL ni asilimia 3.5 ya mishahara, TZS 280,000.", ["SDL ni 3.5%", "TZS 8,000,000", "280,000"])
    assert ok and bad == []
    ok, bad = checker.trace_check("SDL ni asilimia 4.5.", ["SDL ni 3.5%"])
    assert not ok and bad == ["4.5"]
    assert checker.trace_check("   ", ["x"])[0] is False


FACT = "Kiwango cha kila mwaka cha ada ya BRELA ni TZS 22,000."


# CONTRACT CHANGED 2026-12-02 (founder, step 2): the old test here drove the UNSCORED phrase step (core.phrase free text, a bare retrieve()). The step is now chike/core_v2/phrase.py: scored retrieval,
# a similarity floor, guided JSON {covers, answer, authority}, a closed authority list, a checker with spelled-number and domain rules, and "Sina uhakika" when nothing covers the question. Every limb of it
# is tested and planted in tests/test_core_v2_phrase.py; the old test's two claims (a traced figure is used, an untraced figure falls back to v1) are cases 1 and 2 there.


def test_phrase_is_off_unless_enabled():
    q = "ada ya kila mwaka ya BRELA ni kiasi gani?"
    core = FakeCore({q: fr("business_registration", "rate")}, phrase="Ada ni TZS 22,000.")
    r, ans = run(core, q, ans=Ans(facts=[FACT]), phrase=False)
    assert core.phrase_calls == 0 and ans.questions == [q]


# ---------------- 6. the instant table: v2 strings send without a reviewer ONLY as exact (text, route) pairs ----------------

def test_the_v2_copy_is_identical_in_both_files():
    assert hc.V2_NOT_UNDERSTOOD == clar.V2_NOT_UNDERSTOOD and hc.V2_TOPIC_CLARIFY == clar.V2_TOPIC_CLARIFY
    assert not hasattr(clar, "V2_OOS") and not hasattr(hc, "V2_OOS"), "v2 never refuses by itself: no refusal string in the instant table"
    assert hc.V2_SMALLTALK == clar.V2_SMALLTALK
    assert hc.INSTANT_CLARIFICATION_PAIRS == clar.INSTANT_CLARIFICATION_PAIRS


@pytest.mark.parametrize("text,route", [(clar.V2_NOT_UNDERSTOOD, clar.V2_ROUTE_NOT_UNDERSTOOD), (clar.V2_TOPIC_CLARIFY, clar.V2_ROUTE_TOPIC_CLARIFY),
                                         (clar.V2_SMALLTALK["thanks"], clar.V2_ROUTE_SMALLTALK)])
def test_v2_strings_send_instantly_only_on_their_own_route_with_zero_model_calls(text, route):
    assert hc.instant_clarification_verdict(text, route, 0, [])[0] is True
    assert hc.instant_clarification_verdict(text, "refusal", 0, [])[0] is False, "the v1 refusal route does not inherit the v2 table"
    assert hc.instant_clarification_verdict(text, route, 1, [])[0] is False
    assert hc.instant_clarification_verdict(text, route, 0, None)[0] is False
    assert hc.instant_clarification_verdict(text + " Pia SDL ni 3.5%.", route, 0, [])[0] is False


def test_every_pipeline_fixed_reply_is_in_the_instant_table_on_its_route():
    core = FakeCore({"6": fr("other", "other", conf="low"), "asante": fr("other", "other", is_smalltalk=True),
                     "nani atashinda?": fr("other", "other", is_out_of_scope=True, conf="low"), "Nilipe PAYE kiasi gani?": fr("paye", "compute")})
    for text in ("6", "asante", "nani atashinda?", "Nilipe PAYE kiasi gani?"):
        r, _ = run(core, text)
        assert hc.instant_clarification_verdict(r["reply"], r["path"], r["model_calls"], r["guards"])[0] is True, (text, r["reply"], r["path"])
