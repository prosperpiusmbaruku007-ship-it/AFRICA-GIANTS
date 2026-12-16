"""The v2 PHRASE step (founder, 2026-12-02, step 2): Qwen writes the fact-path answer from the RETRIEVED VERIFIED FACTS ONLY, the checker has the last word, and "no covering fact" is
"Sina uhakika na hilo; thibitisha na <authority>", never a guess. The 8B v1 model stays the fallback. Run through the REAL pipeline with scripted fakes (what is tested is everything AFTER the model).
Planted on a throwaway copy by scratch/plants_core_v2_phrase.py. NO hold-out sentence is used (R21)."""
import importlib.util
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, FakeCore, NOW, fr  # noqa: E402

from chike.core_v2 import phrase as PH, pipeline as P  # noqa: E402

_hp = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_hs = importlib.util.spec_from_file_location("hc_phrase", _hp)
hc = importlib.util.module_from_spec(_hs)
_hs.loader.exec_module(hc)

Q = "ada ya kila mwaka ya BRELA ni kiasi gani?"          # routes to the FACT path in the real orchestrator (tests/test_core_v2.py relies on the same)
FACT = "Kiwango cha kila mwaka cha ada ya BRELA ni TZS 22,000."
OTHER = "Kampuni lazima iwe na mkurugenzi mmoja au zaidi."


class PhraseCore(FakeCore):
    """FakeCore plus the guided-JSON phrase call: returns `reply` (a dict -> JSON, or a raw string), raises when `boom`; records every prompt it was given."""

    def __init__(self, script, reply=None, boom=False, **kw):
        super().__init__(script, **kw)
        self.reply, self.boom, self.prompts, self.phrase_json_calls = reply, boom, [], 0

    def phrase_json(self, messages, schema, max_tokens):
        self.phrase_json_calls += 1
        self.prompts.append(messages)
        assert schema is PH.PHRASE_SCHEMA, "the phrase call must use the guided schema"
        if self.boom:
            raise RuntimeError("core down")
        return self.reply if isinstance(self.reply, str) else json.dumps(self.reply)


class ScoredAns(Ans):
    def __init__(self, scored, facts=()):
        super().__init__(facts=facts or [t for t, _ in scored])
        self.scored = scored
        self.score_calls = 0

    def retrieve_scored(self, q):
        self.score_calls += 1
        return self.scored                      # returned AS GIVEN: a malformed value must reach the code under test


GOOD = {"covers": True, "answer": "Ada ya kila mwaka ni TZS 22,000.", "authority": "brela"}


def go(core, ans, text=Q, enabled=True, floor=0.8):
    return P.handle(text, None, core=core, answerer=ans, now=NOW, phrase_enabled=enabled, phrase_min_score=floor)


def core_for(reply=GOOD, **kw):
    return PhraseCore({Q: fr("business_registration", "rate")}, reply=reply, **kw)


# ---- 1-2: the answer is written from the facts, and only a CHECKED answer is used ----

def test_a_covered_question_is_phrased_from_the_facts_and_v1_never_sees_it():
    ans = ScoredAns([(FACT, 0.91), (OTHER, 0.55)])
    r = go(core_for(), ans)
    assert r["reply"] == "Ada ya kila mwaka ni TZS 22,000.\nThibitisha na BRELA (brela.go.tz)." and r["path"] == "fact:v2"
    assert len(ans.questions) == 1 and "MODEL SENTENCE" not in r["reply"], "2026-12-04: v1 answers once BEFORE the step (outcome-based gating) and its text is discarded, never sent"
    assert r["model_calls"] == 3 and r["guards"] == [] and r["v2"]["phrase"]["why"] == "phrased"   # understanding + the discarded v1 answer + the phrase call
    assert r["facts"] == [FACT, OTHER], "the reviewer card shows what retrieval SERVED"


def test_an_untraced_figure_is_blocked_and_the_v1_answer_is_used():
    ans = ScoredAns([(FACT, 0.91)])
    r = go(core_for({**GOOD, "answer": "Ada ya kila mwaka ni TZS 25,000."}), ans)
    assert r["path"] != "fact:v2" and ans.questions == [Q], "an untraceable figure falls back to v1, unchanged"
    assert r["v2"]["phrase"]["why"] == "checker_rejected" and "untraced_number:25000" in r["v2"]["phrase"]["checker"][0]


def test_a_number_WORD_that_the_facts_do_not_contain_is_blocked():
    ans = ScoredAns([(FACT, 0.91)])
    for answer in ("Ada ni shilingi elfu ishirini na mbili kwa mwaka.", "Ada ni asilimia kumi ya mauzo."):
        r = go(core_for({**GOOD, "answer": answer}), ScoredAns([(FACT, 0.91)]))
        assert r["path"] != "fact:v2" and any("untraced_number_word" in x for x in r["v2"]["phrase"]["checker"]), answer


def test_a_number_word_that_the_facts_DO_contain_is_allowed():
    fact = "Michango ya NSSF hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi husika."
    core = PhraseCore({"nssf inalipwa lini?": fr("nssf", "deadline")}, reply={"covers": True, "answer": "Hulipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi.", "authority": "nssf"})
    ans = ScoredAns([(fact, 0.9)])
    r = P.handle("nssf inalipwa lini?", None, core=core, answerer=ans, now=NOW, phrase_enabled=True, phrase_min_score=0.8)
    assert r["path"] == "fact:v2" and "NSSF (nssf.go.tz)" in r["reply"]


def test_a_domain_or_url_the_facts_do_not_contain_is_blocked_but_one_they_contain_is_fine():
    r = go(core_for({**GOOD, "answer": "Ada ni TZS 22,000. Angalia immigration.go.tz kwa zaidi."}), ScoredAns([(FACT, 0.91)]))
    assert r["path"] != "fact:v2" and any("untraced_domain" in x for x in r["v2"]["phrase"]["checker"])
    r2 = go(core_for({**GOOD, "answer": "Ada ni TZS 22,000, angalia brela.go.tz."}), ScoredAns([(FACT + " Tovuti: brela.go.tz", 0.91)]))
    assert r2["path"] == "fact:v2"


def test_the_users_own_figures_trace():
    core = PhraseCore({"nina wafanyakazi 12, ada ya BRELA ni kiasi gani?": fr("business_registration", "rate")}, reply={"covers": True, "answer": "Una wafanyakazi 12; ada ni TZS 22,000.", "authority": "brela"})
    r = P.handle("nina wafanyakazi 12, ada ya BRELA ni kiasi gani?", None, core=core, answerer=ScoredAns([(FACT, 0.9)]), now=NOW, phrase_enabled=True, phrase_min_score=0.8)
    assert r["path"] == "fact:v2"


# ---- 3-4: nothing covers the question -> "Sina uhakika", never a guess ----

def test_below_the_floor_it_says_sina_uhakika_with_NO_model_call_and_no_v1_answer():
    core, ans = core_for(), ScoredAns([(FACT, 0.55), (OTHER, 0.50)])
    r = go(core, ans)
    assert r["reply"] == "Sina uhakika na hilo; thibitisha na BRELA (brela.go.tz)." and r["path"] == "fact:v2:unsure"
    assert core.phrase_json_calls == 0 and len(ans.questions) == 1 and "MODEL SENTENCE" not in r["reply"], "no phrase call; v1's text is discarded"
    assert r["model_calls"] == 2 and r["v2"]["phrase"]["why"] == "below_floor" and r["facts"] == [FACT, OTHER]


def test_when_the_model_says_the_facts_do_not_cover_it_the_answer_it_wrote_is_discarded():
    core, ans = core_for({"covers": False, "answer": "Ada ni TZS 99,999 (nadhani).", "authority": "tra"}), ScoredAns([(FACT, 0.91)])
    r = go(core, ans)
    assert r["reply"] == "Sina uhakika na hilo; thibitisha na BRELA (brela.go.tz)." and "99,999" not in r["reply"] and len(ans.questions) == 1 and "MODEL SENTENCE" not in r["reply"]
    assert r["v2"]["phrase"]["why"] == "model_says_not_covered" and r["model_calls"] == 3


def test_the_unsure_authority_is_chosen_by_code_not_by_the_model():
    r = go(core_for({"covers": False, "answer": "", "authority": "wcf"}), ScoredAns([(FACT, 0.91)]))
    assert "BRELA" in r["reply"] and "WCF" not in r["reply"]


@pytest.mark.parametrize("q,key", [
    ("NSSF inalipwa lini?", "nssf"), ("fidia ya wafanyakazi inalipwa wapi", "wcf"), ("usalama kazini unahitaji nini", "osha"), ("dawa zinasimamiwa na nani", "tmda"),
    ("zabuni za serikali nasajiliwaje", "ppra"), ("leseni ya biashara inaisha lini", "licence"), ("jina la biashara linasajiliwaje", "brela"), ("likizo ya mwaka ni siku ngapi", "kazi"),
    ("VAT ni kiasi gani", "tra"), ("habari yoyote tu", "general")])
def test_the_authority_mapping(q, key):
    assert PH.authority_for(q) == key


@pytest.mark.parametrize("q,key", [
    ("W.C.F inalipwa na nani?", "wcf"), ("w.c.f inalipwa na nani", "wcf"), ("N.S.S.F inalipwa lini?", "nssf"), ("P.A.Y.E ni kiasi gani?", "tra"), ("S.D.L inalipwa lini?", "tra"),
    ("O.S.H.A inahitaji nini", "osha"), ("T.R.A wanasema nini", "tra")])
def test_dotted_acronyms_map_to_their_authority(q, key):
    """R45 specimen, 2026-12-04 live: 'W.C.F inalipwa na nani?' got 'thibitisha na mamlaka husika' because \bwcf\b cannot match 'W.C.F'. A WCF question must name WCF (wcf.go.tz)."""
    assert PH.authority_for(q) == key


def test_undot_only_touches_single_letter_runs_so_domains_and_prose_are_unchanged():
    for t in ("wcf.go.tz ni tovuti ya WCF", "tra.go.tz", "Mwajiri analipa. Kisha anaenda.", "a.b.c.d ni mfano? hapana, e.g. no"):
        out = PH.undot_acronyms(t)
        assert ("go.tz" in out) == ("go.tz" in t) and out.count(".") >= t.count(".") - 4
    assert PH.undot_acronyms("wcf.go.tz ni tovuti ya W.C.F") == "wcf.go.tz ni tovuti ya WCF"


def test_the_unsure_reply_for_a_dotted_wcf_question_names_wcf():
    r = PH.unsure_reply(PH.authority_for("W.C.F inalipwa na nani?"))
    assert r == "Sina uhakika na hilo; thibitisha na WCF (wcf.go.tz)." and "mamlaka husika" not in r


def test_every_authority_is_a_government_portal_or_the_generic_phrase_and_the_model_names_none():
    """2026-12-03: the model no longer chooses the authority (the hand read: the Labour Ministry named on 42 of 264 phrased replies, 0 in the v1 arm). The schema has no authority field."""
    assert "authority" not in PH.PHRASE_SCHEMA["properties"] and "authority" not in PH.PHRASE_SCHEMA["required"]
    for k, v in PH.AUTHORITIES.items():
        assert k == "general" or ".go.tz" in v, (k, v)
    assert PH.PHRASE_SCHEMA["additionalProperties"] is False and set(PH.PHRASE_SCHEMA["required"]) == {"covers", "answer"}


def test_a_model_supplied_authority_is_ignored_the_line_is_deterministic():
    """the specimen: VAT / GN 487A / business-name questions got 'Thibitisha na Wizara ya Kazi (kazi.go.tz)' from the model's own pick"""
    for q, facts, want in [("Kiwango cha VAT Tanzania kwa bidhaa za kawaida ni asilimia ngapi?", ["Kiwango cha VAT ni asilimia 18."], "TRA (tra.go.tz)"),
                           ("GN 487A inazuia shughuli ngapi?", ["GN 487A inazuia shughuli 15."], "Idara ya Uhamiaji (immigration.go.tz)")]:
        core = PhraseCore({q: fr("vat", "applicability")}, reply={"covers": True, "answer": facts[0], "authority": "kazi"})
        out = PH.run(core, ScoredAns([(facts[0], 0.95)]), q, [q])
        assert out["kind"] == "phrased" and out["text"].endswith(f"Thibitisha na {want}.") and "kazi.go.tz" not in out["text"], out["text"]


# ---- the degenerate / echo detector (hand read 2026-12-02; measured on the 264 stored phrased replies) ----
@pytest.mark.parametrize("answer,reason", [
    ("Je, unahitaji mashine ya risiti (EFD)? Ndiyo, kwa default.", "question_in_answer"),
    ("Mnunuzi anayehitimu ni mwanachama anayetumia mfumo wa kuchukua VAT kwa kichwani kwa mengine, na kuchukua kwa kichwani huo kwa TRA kwa wakati wa kusajili kwa kichwani, haja ya kusajili kwa kichwani kwa TRA kwa wakati wa kusajili kwa kichwani.", "repetition"),
    ("Hali hii inaweza kushindwa kwa watumiaji wengine kwa sababu hajuiwe kwa mamlaka ya BRELA. Hali hii inaweza kushindwa kwa watumiaji wengine kwa sababu hajuiwe kwa mamlaka ya BRELA.", "repetition"),
])
def test_a_degenerate_or_echoing_answer_is_detected(answer, reason):
    assert reason in PH.degenerate(answer)
    ok, reasons = PH.check_phrased(answer, [answer], [])
    assert not ok and reason in reasons


@pytest.mark.parametrize("answer", ["Ada ya kila mwaka ni TZS 22,000.", "NSSF inalipwa ndani ya mwezi mmoja baada ya mwisho wa mwezi wa mishahara, si tarehe 10. Faini ni asilimia 5 ya kiasi kisicholipwa kwa kila mwezi.",
                                    "Kiwango cha VAT ni asilimia 18 kwa bidhaa na huduma za kawaida."])
def test_a_clean_answer_is_not_flagged_degenerate(answer):
    assert PH.degenerate(answer) == []


def test_a_degenerate_phrased_answer_falls_back_to_v1_unchanged():
    out = PH.run(core_for({"covers": True, "answer": "Je, ada ni kiasi gani? Ada ni TZS 22,000.", "authority": "brela"}), ScoredAns([(FACT, 0.91)]), Q, [Q])
    assert out["kind"] == "fallback" and out["diag"]["why"] == "checker_rejected" and any("question_in_answer" in r for r in out["diag"]["checker"])


# ---- 5: every failure falls back to the EXISTING v1 answer ----

@pytest.mark.parametrize("name,kw,why", [
    ("core error", dict(boom=True), "phrase_error:RuntimeError"),
    ("not JSON", dict(reply="this is not json"), "phrase_error:JSONDecodeError"),
    ("covers is not a boolean", dict(reply={"covers": "yes", "answer": "Ada ni TZS 22,000.", "authority": "tra"}), "bad_shape"),
    ("answer is not a string", dict(reply={"covers": True, "answer": 5, "authority": "tra"}), "bad_shape"),
    ("a blank answer that claims to cover", dict(reply={"covers": True, "answer": "   ", "authority": "tra"}), "checker_rejected"),
])
def test_any_phrase_failure_falls_back_to_the_v1_answer_unchanged(name, kw, why):
    core = core_for(**kw) if "reply" in kw else core_for(GOOD, **kw)
    ans = ScoredAns([(FACT, 0.91)])
    r = go(core, ans)
    assert r["path"] not in ("fact:v2", "fact:v2:unsure") and ans.questions == [Q] and r["v2"]["phrase"]["why"] == why, name


def test_no_scored_retrieval_or_malformed_scores_fall_back_never_phrase_unscored():
    class Unscored(Ans):
        pass
    ans = Unscored(facts=[FACT])
    r = go(core_for(), ans)
    assert r["path"] != "fact:v2" and ans.questions == [Q] and r["v2"]["phrase"]["why"] == "no_scored_retrieval"
    for bad in ([], None, [(FACT, "0.9")], [(FACT, True)], [(5, 0.9)], [(FACT,)], "x"):
        a2 = ScoredAns([])
        a2.scored = bad
        r2 = go(core_for(), a2)
        assert r2["path"] != "fact:v2" and a2.questions == [Q] and r2["v2"]["phrase"]["why"] == "no_scores", bad


def test_a_retrieval_error_falls_back():
    class Boom(ScoredAns):
        def retrieve_scored(self, q):
            raise RuntimeError("index vanished")
    ans = Boom([(FACT, 0.9)])
    r = go(core_for(), ans)
    assert r["path"] != "fact:v2" and ans.questions == [Q] and r["v2"]["phrase"]["why"] == "retrieval_error:RuntimeError"


# ---- the model sees ONLY the facts above the floor ----

def test_only_the_top_fact_and_a_close_second_reach_the_model_and_never_below_the_floor():
    """2026-12-03: top fact always (if above the floor); a second ONLY within SECOND_FACT_MARGIN of it; never more than MAX_FACTS (3 since 2026-12-16, v19 plan item 3; it was 2); never below the floor. The hand read found a fourth, unrelated fact bleeding in."""
    many = [(f"Ukweli namba {i} wa BRELA ni muhimu.", 0.95 - i * 0.01) for i in range(6)] + [("UKWELI USIOHUSIKA kuhusu mpira.", 0.40)]
    core = core_for()
    go(core, ScoredAns(many))
    prompt = core.prompts[0][1]["content"]
    assert "UKWELI USIOHUSIKA" not in prompt, "a fact below the floor must never be offered to the model"
    assert sum(1 for i in range(6) if f"Ukweli namba {i}" in prompt) == 3 == PH.MAX_FACTS, "at most MAX_FACTS"
    assert "Ukweli namba 0" in prompt and "Ukweli namba 1" in prompt and prompt.index("Ukweli namba 0") < prompt.index("Ukweli namba 1"), "best first"
    far = [("Ukweli wa kwanza wa BRELA ni muhimu.", 0.95), ("Ukweli wa pili wa BRELA ni mbali.", 0.95 - PH.SECOND_FACT_MARGIN - 0.01)]
    core2 = core_for()
    go(core2, ScoredAns(far))
    assert "Ukweli wa pili" not in core2.prompts[0][1]["content"], "a second fact further than the margin from the best is not offered"
    assert PH.select_facts([("a", 0.95), ("b", 0.93), ("c", 0.93)], 0.8)[0] == ["a", "b", "c"], "a third fact within the margin is kept since MAX_FACTS is 3 (2026-12-16)"
    assert PH.select_facts([("a", 0.95), ("b", 0.93), ("c", 0.91)], 0.8)[0] == ["a", "b"], "a third fact OUTSIDE the margin is still dropped: the margin, not only the cap, decides"
    assert PH.select_facts([("a", 0.95), ("b", 0.80)], 0.8)[0] == ["a"]


def test_the_reviewer_still_sees_the_top_four_retrieved_facts_whatever_the_model_was_shown():
    many = [(f"Ukweli namba {i} wa BRELA ni muhimu.", 0.95 - i * 0.01) for i in range(6)]
    r = go(core_for({"covers": True, "answer": "Ukweli namba 0 wa BRELA ni muhimu."}), ScoredAns(many))
    assert r["path"] == "fact:v2" and len(r["facts"]) == PH.EVIDENCE_FACTS == 4


def test_the_answers_own_closing_line_is_not_duplicated():
    r = go(core_for({**GOOD, "answer": "Ada ni TZS 22,000.\nThibitisha na TRA."}), ScoredAns([(FACT, 0.91)]))
    assert r["reply"].count("Thibitisha") == 1 and r["reply"].endswith("Thibitisha na BRELA (brela.go.tz).")


# ---- the flag and what the step must NOT touch ----

def test_the_phrase_step_is_off_unless_enabled():
    core, ans = core_for(), ScoredAns([(FACT, 0.91)])
    r = go(core, ans, enabled=False)
    assert core.phrase_json_calls == 0 and ans.score_calls == 0 and ans.questions == [Q] and r["path"] != "fact:v2"


def test_an_engine_answer_is_never_phrased():
    text = "PAYE ya mshahara wa 800000 ni ngapi?"
    core = PhraseCore({text: fr("paye", "compute", slots={"salary_one_employee": 800000})}, reply=GOOD)
    ans = ScoredAns([(FACT, 0.95)])
    r = P.handle(text, None, core=core, answerer=ans, now=NOW, phrase_enabled=True, phrase_min_score=0.8)
    assert r["path"].startswith("engine:paye") and core.phrase_json_calls == 0 and ans.score_calls == 0


def test_a_rewritten_follow_up_is_not_phrased():
    """the step runs only on a self-contained message that reaches the fact path UNCHANGED (q == text). A deadline follow-up is rewritten to "SDL: na inalipwa lini?" and is still a fact-path question:
    the case that makes the guard load-bearing (without it the step would answer a question the person did not literally ask)."""
    first = "Nina wafanyakazi 4, SDL inanihusu?"
    c1 = PhraseCore({first: fr("sdl", "applicability", slots={"employee_count": 4})})
    sess = P.handle(first, None, core=c1, answerer=Ans(), now=NOW)["session"]
    core = PhraseCore({"na inalipwa lini?": fr("sdl", "deadline", is_followup=True)}, reply=GOOD)
    ans = ScoredAns([(FACT, 0.95)])
    r = P.handle("na inalipwa lini?", sess, core=core, answerer=ans, now=NOW + 5, phrase_enabled=True, phrase_min_score=0.8)
    assert r["v2"]["canonical"] != "na inalipwa lini?" and r["v2"]["canonical"].startswith("SDL:"), "the follow-up WAS rewritten (else this test proves nothing)"
    assert ans.is_fact(r["v2"]["canonical"]), "and it is still a fact-path question (else the guard is not what stops the phrase step)"
    assert core.phrase_json_calls == 0 and r["path"] != "fact:v2"


def test_the_default_floor_is_used_when_none_is_given_and_a_floor_of_zero_phrases_anything():
    core, ans = core_for(), ScoredAns([(FACT, PH.DEFAULT_MIN_SCORE - 0.01)])
    r = P.handle(Q, None, core=core, answerer=ans, now=NOW, phrase_enabled=True)
    assert r["path"] == "fact:v2:unsure" and r["v2"]["phrase"]["min_score"] == PH.DEFAULT_MIN_SCORE
    r2 = go(core_for(), ScoredAns([(FACT, 0.01)]), floor=0.0)
    assert r2["path"] == "fact:v2"


# ---- never instant-sent: held for review like every model-path reply ----

@pytest.mark.parametrize("scored,reply", [([(FACT, 0.91)], GOOD), ([(FACT, 0.2)], GOOD)])
def test_neither_the_phrased_nor_the_unsure_reply_can_be_instant_sent(scored, reply):
    r = go(core_for(reply), ScoredAns(scored))
    assert r["model_calls"] >= 1 and r["path"] in ("fact:v2", "fact:v2:unsure")
    assert hc.instant_clarification_verdict(r["reply"], r["path"], r["model_calls"], r["guards"])[0] is False
    assert hc.instant_clarification_verdict(r["reply"], r["path"], 0, [])[0] is False, "even with a forged zero model_calls the string is not in the closed table"


def test_select_facts_edge_cases():
    assert PH.select_facts([("a", 0.9), ("b", 0.7)], 0.8) == (["a"], 0.9)
    assert PH.select_facts([("a", 0.8)], 0.8) == (["a"], 0.8), "a score AT the floor passes"
    assert PH.select_facts([("a", 0.79999)], 0.8) == ([], 0.79999)
    assert PH.select_facts([], 0.8) == ([], None) and PH.select_facts(None, 0.8) == ([], None) and PH.select_facts([("a", True)], 0.8) == ([], None)


# ---- the handler side: the per-sender flag ----

H1, H2 = "b5908217c09e", "0123456789ab"


def test_the_phrase_list_is_parsed_like_the_v2_list_and_fails_closed():
    assert hc.parse_core_v2_senders(f"{H1}") == frozenset({H1})
    assert hc.parse_core_v2_senders("oops, 255712345678") == frozenset() and hc.parse_core_v2_senders(None) == frozenset()
    s = hc.Settings() if hasattr(hc, "Settings") else None
    if s is not None:
        assert s.core_v2_phrase_senders == frozenset() and s.core_v2_senders == frozenset(), "both lists default to NOBODY"


def test_the_handler_passes_phrase_only_for_a_sender_on_the_phrase_list():
    import ast
    src = open(os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    assert "_phrase_on = bool(_v2_on and core.core_v2_enabled_for(_sh, settings.core_v2_phrase_senders))" in src, "v2 AND the sender's own list"
    assert "run_v2.remote.aio(message, _raw_session, _phrase_on, None, False, _covers_on, _cards_on)" in src, "the phrase flag stays the third argument; the covers gate rides in the sixth (tests/test_covers_gate_wiring.py); the card flag in the seventh (founder, 2026-12-04)"
    assert 'core_v2_phrase_senders=_core().parse_core_v2_senders(os.environ.get("CORE_V2_PHRASE_SENDERS"))' in src
    ast.parse(src)
    # the decision, as the handler computes it: on a list and in v2 -> True; in v2 only -> False; on the phrase list only (not v2) -> False
    en = hc.core_v2_enabled_for
    v2, ph = frozenset({H1, H2}), frozenset({H1})
    assert (en(H1, v2) and en(H1, ph)) is True and (en(H2, v2) and en(H2, ph)) is False
    assert (en("ffffffffffff", frozenset({"ffffffffffff"}) - v2) and en("ffffffffffff", ph)) is False
