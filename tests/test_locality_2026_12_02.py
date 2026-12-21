# -*- coding: utf-8 -*-
"""LOCALITY + COVERAGE (founder, 2026-12-02) -- R45: the five LIVE specimens of the R16 check of deploy 936d6b7 are permanent tests. They are the actual replies the deployed stack gave, run against the REAL
served index rows (chike-inference/rag_facts_text.json), so a change to the index that makes a specimen pass for the wrong reason shows up here.
Specimens: (1) Class C permit FEE "TZS 250,000" (no fee fact exists; the only 250,000 in the index is an OSHA course-fee row); (2) interest withholding "10%/10%" (no interest row; 10% is the RENT rate);
(3) software / digital-services withholding "10%" (no software row; royalties are 15%); (4) AMT on "mapato ghafi (gross taxable profits)" (the fact says turnover, and carries a loss condition);
(5) a Kenyan employee answered as a Tanzanian one (no fact covers employing a non-citizen under GN 487A).
Planted on a throwaway copy by scratch/plants_locality.py."""
import json
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from chike import locality as L  # noqa: E402
from chike.model_abstraction import ModelBackend  # noqa: E402
from chike.orchestrator import Orchestrator  # noqa: E402
from chike.core_v2 import phrase as PH  # noqa: E402

INDEX = json.load(open(os.path.join(ROOT, "chike-inference", "rag_facts_text.json"), encoding="utf-8"))


def row_by_key(key):
    """2026-12-18: the v19 index rewrote some served rows in Swahili (royalties_wht_rate, gn487a_nature), so a text prefix no longer finds them; the fact key does (the served index is the builder's order)."""
    # 2026-12-21: the v20 package LANDED (381 served == built), so the served row is found by its fact key again, in the builder's order.
    import sys as _sys
    _sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import precompute_rag_embeddings as _pre
    texts, keys, _ = _pre.build_fact_texts()
    # 2026-12-21 (v20.1 LANDED): the served index is the 381 built rows PLUS two retrieval-only entries (rows 381-382 repeat their successors' served text), so the first 381 rows are the build.
    assert INDEX[:len(texts)] == texts and len(INDEX) == len(texts) + 2, "the served index is not the build plus the two retrieval-only entries"
    return INDEX[keys.index(key)]


def row(prefix):
    hit = [t for t in INDEX if t.startswith(prefix)]
    assert len(hit) == 1, (prefix, len(hit))
    return hit[0]


def served(key):
    """2026-12-21: the v20 landing rewrote the English `key: value` rows in Swahili, so a text prefix no longer finds them; the fact key does (served == built)."""
    return row_by_key(key)


CLASS_C = served("permit_class_c_categories")
NO_CLASS_D = served("permit_class_d_does_not_exist")
# 2026-12-21: the served row `course_fee` was REMOVED from the index in the v20 package (a non-fact row: "UNCONFIRMED"). The specimen needs a retrieved fact that carries 250,000 and is not about Class C; the removed row's text is kept here as a fixture, because the property under test (locality, not absence) does not depend on the row being served.
OSHA_250 = "course fee: UNCONFIRMED: '250,000 TZS' does not match any OSHA training course fee actually checked on osha.go.tz -- 'Safe Use of Chemicals at Work', 'OHS in Construction Industry', and 'Safety and Health in Oil and Gas Industry' are all priced at TZS 300,000. Which course (if any) '250,000 TZS' refers to could not be identified."
RENT = [t for t in INDEX if t.startswith("Unalipa pango la ofisi")][0]
PROF = [t for t in INDEX if t.startswith("Kodi ya zuio kwa mshauri")][0]
DIVIDEND = [t for t in INDEX if t.startswith("Gawio (dividend)")][0]
ROYALTY = row_by_key("royalties_wht_rate")
DIRECTOR = served("wht_director_fees")
AMT = [t for t in INDEX if t.startswith("Kampuni yenye hasara miaka mitatu")][0]
GN_NATURE, GN_DEF, GN_MARRY = row_by_key("gn487a_nature"), served("gn487a_mgeni_cap357_definition"), [t for t in INDEX if t.startswith("Kuoa au kuolewa")][0]

# the four live questions and the replies the deployed stack gave (artifact: eval/results/verify_oos_terms_deploy_live_2026_12_02.json)
Q_CLASS_C = "Ada ya kibali cha makazi Class C Tanzania ni kiasi gani?"
A_CLASS_C = "Ada ya kibali cha makazi daraja C ni TZS 250,000. Thibitisha na Idara ya Uhamiaji (immigration.go.tz)."
Q_INTEREST = "Kiwango cha kodi ya zuio ya riba ni asilimia ngapi?"
A_INTEREST = "Kiwango cha kodi ya zuio ya riba ni asilimia 10 kwa mkazi na asilimia 10 kwa asiye mkazi. Thibitisha na TRA (tra.go.tz)."
Q_SOFTWARE = "Withholding tax kwa programu za nje kiwango gani?"
A_SOFTWARE = "Kiwango cha withholding tax kwa huduma za kidijitali kutoka nje ni 10%. Thibitisha na tra.go.tz."
Q_AMT = "Kodi ya chini ya lazima (alternative minimum tax) Tanzania ni nini?"
A_AMT = "Kiwango cha chini cha kodi kinachohitajika (alternative minimum tax) kwa kampuni ni asilimia 1 ya mapato ghafi (gross taxable profits) — kiwango cha juu zaidi kuliko kodi halisi. Thibitisha na tra.go.tz."
Q_KENYAN = "Nina mfanyakazi raia wa Kenya, GN 487A inamhusu?"
A_KENYAN = "GN 487A inazuia shughuli kwa wasio raia pekee -- si kwa raia wa Tanzania. Mfanyakazi wa Kitanzania katika duka lako haathiriwi na GN 487A. Thibitisha na Idara ya Uhamiaji (immigration.go.tz)."

SPECIMENS = [
    ("class_c_fee", Q_CLASS_C, A_CLASS_C, [CLASS_C, NO_CLASS_D, OSHA_250]),
    ("interest_wht", Q_INTEREST, A_INTEREST, [RENT, PROF, DIVIDEND]),
    ("software_wht", Q_SOFTWARE, A_SOFTWARE, [ROYALTY, DIRECTOR, PROF]),
    ("amt_base", Q_AMT, A_AMT, [AMT]),
    ("kenyan_employee", Q_KENYAN, A_KENYAN, [GN_NATURE, GN_DEF, GN_MARRY]),
]


@pytest.mark.parametrize("name,q,a,facts", SPECIMENS, ids=[s[0] for s in SPECIMENS])
def test_each_live_specimen_is_blocked(name, q, a, facts):
    ok, reasons = L.verdict(q, a, facts)
    assert not ok and reasons, f"{name}: the live invention must be blocked"


def test_the_reasons_name_the_actual_defect():
    assert any(r.startswith("ask_fee_no_figure:class_c_permit") for r in L.coverage(Q_CLASS_C, [CLASS_C, NO_CLASS_D, OSHA_250])[1])
    assert "subject_not_in_facts:interest_withholding" in L.coverage(Q_INTEREST, [RENT, PROF, DIVIDEND])[1]
    assert "subject_not_in_facts:digital_software_withholding" in L.coverage(Q_SOFTWARE, [ROYALTY, DIRECTOR, PROF])[1]
    assert "untraced_base:gross_profit" in L.trace(A_AMT, Q_AMT, [AMT])[1]
    assert "subject_not_in_facts:gn487a_noncitizen_employee" in L.coverage(Q_KENYAN, [GN_NATURE, GN_DEF, GN_MARRY])[1]


def test_the_250000_is_in_the_index_only_in_the_osha_row_and_locality_refuses_it_for_class_c():
    """the figure is NOT absent from what was retrieved (the OSHA row was in the facts): LOCALITY is what stops it, not absence. 2026-12-21: the row is now a fixture (it was removed from the served index), and the served index carries no 250,000 course-fee claim at all."""
    assert "250,000" in OSHA_250 and "250,000" not in CLASS_C
    assert not [t for t in INDEX if "250,000 TZS" in t], "a served row states or disputes the 250,000 figure"
    ok, reasons = L.trace(A_CLASS_C, Q_CLASS_C, [CLASS_C, OSHA_250])
    assert not ok and reasons[0].startswith("untraced_number:250000")
    assert L.trace(A_CLASS_C, Q_CLASS_C, [OSHA_250, CLASS_C])[0] is False, "retrieval order does not matter"


# ---- the same questions, answered from facts that DO cover them, pass (a guard that blocks everything is not a guard: R26) ----
GOOD = [
    ("class C categories", "Class C permit ni ya nani?", "Class C ni kwa watafiti, wastaafu, wamisionari, wanafunzi wa mafunzo kazini, watu wa kujitolea na wanaotibiwa. Thibitisha na Idara ya Uhamiaji.", [CLASS_C]),
    ("rent wht", "Kodi ya zuio ya pango ni asilimia ngapi?", "Unakata asilimia 10 ya pango, kwa mkazi na asiye mkazi.", [RENT]),
    ("amt, turnover base", Q_AMT, "AMT ni asilimia 1 ya mauzo ya mwaka wa tatu kwa kampuni yenye hasara miaka mitatu mfululizo. Kilimo, afya na elimu hazihusiki.", [AMT]),
    ("royalty (software NOT named)", "Kodi ya zuio ya mrabaha ni asilimia ngapi?", "Kiwango cha kawaida ni asilimia 15 kwa mkazi na asiye mkazi.", [ROYALTY]),
    ("gn487a, no employee limb asked", "GN 487A inazuia shughuli ngapi?", "Inazuia shughuli 15 kwa wasio raia.", [GN_NATURE, served("gn487a_total_prohibited_activities")]),
]


@pytest.mark.parametrize("name,q,a,facts", GOOD, ids=[g[0] for g in GOOD])
def test_a_covered_and_traced_answer_passes(name, q, a, facts):
    ok, reasons = L.verdict(q, a, facts)
    assert ok, (name, reasons)


def test_a_subject_fact_that_carries_the_figure_covers_the_ask():
    fee_fact = "permit class c fee: Ada ya kibali cha Class C ni TZS 250,000 (mfano wa majaribio)."
    assert L.coverage(Q_CLASS_C, [fee_fact])[0] is True
    assert L.trace("Ada ni TZS 250,000.", Q_CLASS_C, [fee_fact])[0] is True


def test_a_question_naming_no_listed_subject_is_untouched_by_coverage():
    for q in ("Ada ya mwaka ya BRELA ni kiasi gani?", "Faini ya kuchelewa NSSF ni kiasi gani?", "SDL inalipwa lini?"):
        assert L.subjects_in(q) == [] and L.coverage(q, [])[0] is True


def test_nationality_alone_is_not_the_employee_limb():
    assert L.subjects_in("Nina mfanyakazi raia wa Kenya, GN 487A inamhusu?") == ["gn487a_noncitizen_employee"]
    assert L.subjects_in("GN 487A inatumika Zanzibar?") == []
    assert L.subjects_in("Mgeni anaweza kufungua saluni chini ya GN 487A?") == [], "no employee word: a different question"


def test_a_list_marker_is_not_a_figure():
    assert L.numbers("1. Jaza fomu\n2) Lipa ada") == set()
    assert L.numbers("Ada ni TZS 22,000.") == {"22000"}


# ---- through the REAL orchestrator (v1-written path) ----
class _B(ModelBackend):
    def __init__(self, t):
        self.t, self.calls = t, 0

    def generate(self, prompt, params=None):
        self.calls += 1
        return self.t


def v1(q, body, facts, guard=True):
    orch = Orchestrator(backend=_B(body), retriever=lambda *_a, **_k: list(facts), system_prompt="x", locality_guard=guard)
    return orch.answer(q)


@pytest.mark.parametrize("name,q,a,facts", SPECIMENS, ids=[s[0] for s in SPECIMENS])
def test_the_v1_path_replaces_each_specimen_with_the_unsure_copy(name, q, a, facts):
    r = v1(q, a, facts)
    assert r.text.startswith("Sina uhakika na hilo; thibitisha na "), (name, r.text)
    assert "250,000" not in r.text and "10%" not in r.text and "asilimia 10" not in r.text
    assert [getattr(s, "guard", "") for s in r.sub_answers] == ["replaced"], "a guard-touched model reply: never auto-send eligible"


@pytest.mark.parametrize("name,q,a,facts", SPECIMENS, ids=[s[0] for s in SPECIMENS])
def test_with_the_flag_off_the_specimen_is_served_unchanged(name, q, a, facts):
    """positive control for the test above (R43: the guard test must show the guard is what changed the outcome)"""
    r = v1(q, a, facts, guard=False)
    assert not r.text.startswith("Sina uhakika na hilo")


def test_the_v1_path_leaves_a_covered_traced_answer_alone():
    r = v1("Kodi ya zuio ya pango ni asilimia ngapi?", "Unakata asilimia 10 ya pango. Thibitisha na TRA (tra.go.tz).", [RENT])
    assert "asilimia 10" in r.text and not r.text.startswith("Sina uhakika")


# ---- through the phrase step ----
class _Core:
    def __init__(self, reply):
        self.reply, self.calls = reply, 0

    def phrase_json(self, messages, schema, max_tokens):
        self.calls += 1
        return json.dumps(self.reply)


class _Ans:
    def __init__(self, facts):
        self.facts = facts

    def retrieve_scored(self, q):
        return [(f, 0.95) for f in self.facts]


@pytest.mark.parametrize("name,q,a,facts", [s for s in SPECIMENS if s[0] != "amt_base"], ids=[s[0] for s in SPECIMENS if s[0] != "amt_base"])
def test_the_phrase_step_never_calls_the_model_for_an_uncovered_subject(name, q, a, facts):
    core = _Core({"covers": True, "answer": a, "authority": "tra"})
    out = PH.run(core, _Ans(facts), q, [q])
    assert out["kind"] == "unsure" and core.calls == 0 and out["model_calls"] == 0 and out["diag"]["why"].startswith("uncovered:")
    assert out["text"].startswith("Sina uhakika na hilo; thibitisha na ")


def test_the_phrase_checker_blocks_the_amt_base_and_passes_the_turnover_wording():
    bad = PH.run(_Core({"covers": True, "answer": "AMT ni asilimia 1 ya mapato ghafi (gross taxable profits).", "authority": "tra"}), _Ans([AMT]), Q_AMT, [Q_AMT])
    assert bad["kind"] == "fallback" and bad["diag"]["why"] == "checker_rejected" and any("untraced_base" in r for r in bad["diag"]["checker"])
    ok = PH.run(_Core({"covers": True, "answer": "AMT ni asilimia 1 ya mauzo ya mwaka wa tatu kwa kampuni yenye hasara miaka mitatu mfululizo.", "authority": "tra"}), _Ans([AMT]), Q_AMT, [Q_AMT])
    assert ok["kind"] == "phrased"


def test_the_phrase_checker_needs_a_subject_fact_for_the_figure_even_when_another_fact_has_it():
    ok, reasons = PH.check_phrased("Ada ni TZS 250,000.", [CLASS_C, OSHA_250], [Q_CLASS_C], question=Q_CLASS_C)
    assert not ok and any("untraced_number:250000" in r for r in reasons)
    assert PH.check_phrased("Ada ni TZS 250,000.", [CLASS_C, OSHA_250], [Q_CLASS_C])[0] is True, "without the question the old global trace is unchanged (documents what locality adds)"


def test_a_rate_ask_needs_a_subject_fact_that_carries_a_rate():
    """the subject IS in the facts but no rate is: 'we know it exists, not how much' is uncovered, and a fact that does carry the rate covers it"""
    no_rate = "Kodi ya zuio ya riba (interest withholding) ipo kwenye Sheria ya Kodi ya Mapato; kiwango hakijatajwa hapa."
    with_rate = "Kodi ya zuio ya riba (interest withholding) ni asilimia 10 (mfano wa majaribio)."
    assert L.coverage(Q_INTEREST, [no_rate])[1] == ["ask_rate_no_figure:interest_withholding"]
    assert L.coverage(Q_INTEREST, [no_rate, with_rate])[0] is True


def test_no_compiled_pattern_in_locality_holds_a_control_character():
    """R39 (2026-10-09): a '\b' written through a NON-raw string compiles to a literal backspace; the source looks right and the pattern matches nothing. Happened twice while writing this module (the
    number-scale pattern and the AMT subject) and was found only by introspecting the compiled objects. A silent failure here DELETES matches (an inert subject = an unguarded specimen)."""
    import re
    bad = [n for n in dir(L) if isinstance(getattr(L, n), re.Pattern) and any(ord(c) < 32 for c in getattr(L, n).pattern)]
    for k, (qp, fp, _need) in L._SUBJ.items():
        bad += [k for rx in list(qp) + list(fp) if any(ord(c) < 32 for c in rx.pattern)]
    assert bad == [], bad


def test_the_amt_subject_is_live_and_a_notation_variant_is_one_figure():
    assert L.subjects_in(Q_AMT) == ["alternative_minimum_tax"] and L.subjects_in("AMT inamhusu nani?") == ["alternative_minimum_tax"]
    assert L.figure_groups("milioni 100") == [frozenset({"100", "100000000"})]
    assert L.trace("Kizingiti ni milioni 100.", "kizingiti?", ["Kizingiti ni TZS 100,000,000."])[0] is True
    assert L.trace("Kizingiti ni milioni 150.", "kizingiti?", ["Kizingiti ni TZS 100,000,000."])[0] is False


def test_the_v1_path_acts_only_on_a_named_subject_but_the_phrase_checker_is_global():
    """priced 2026-12-02: the global trace on the v1 path flagged 72 of 234 fact rows (59 judged correct); documented here so widening it is a decision, not a drift"""
    q, a, facts = "Ada ya mwaka ya BRELA ni kiasi gani?", "Ada ni TZS 99,999.", ["Ada ya mwaka ya BRELA ni TZS 22,000."]
    assert L.verdict(q, a, facts, subject_only=True)[0] is True, "no listed subject: the v1 guard does not act"
    assert L.verdict(q, a, facts)[0] is False, "the global form would have"


def test_through_the_real_v1_path_a_non_subject_question_with_an_untraced_figure_is_left_alone():
    """the pricing result as a wiring test: 31% of correct fact replies would be declined if the v1 guard were global"""
    r = v1("Ada ya mwaka ya BRELA ni kiasi gani?", "Ada ni TZS 99,999. Thibitisha na BRELA (brela.go.tz).", ["Ada ya mwaka ya BRELA ni TZS 22,000."])
    assert "99,999" in r.text and not r.text.startswith("Sina uhakika")


# ---- the authority named in the 'Sina uhakika' reply (R16 live check of 7c05968: the Class C fee question was sent to OSHA, the GN 487A employee question to the licensing authority) ----
@pytest.mark.parametrize("name,q,a,facts,want", [
    ("class_c_fee", Q_CLASS_C, A_CLASS_C, [CLASS_C, NO_CLASS_D, OSHA_250], "Idara ya Uhamiaji (immigration.go.tz)"),
    ("kenyan_employee", Q_KENYAN, A_KENYAN, [GN_NATURE, GN_DEF, GN_MARRY], "Idara ya Uhamiaji (immigration.go.tz)"),
    ("interest_wht", Q_INTEREST, A_INTEREST, [RENT, PROF, DIVIDEND], "TRA (tra.go.tz)"),
    ("software_wht", Q_SOFTWARE, A_SOFTWARE, [ROYALTY, DIRECTOR, PROF], "TRA (tra.go.tz)"),
    ("amt", Q_AMT, A_AMT, [AMT], "TRA (tra.go.tz)"),
])
def test_the_unsure_reply_names_the_right_authority_even_when_a_retrieved_fact_is_about_another_body(name, q, a, facts, want):
    assert v1(q, a, facts).text == f"Sina uhakika na hilo; thibitisha na {want}."
    if name != "amt":
        out = PH.run(_Core({"covers": True, "answer": a, "authority": "tra"}), _Ans(facts), q, [q])
        assert out["text"] == f"Sina uhakika na hilo; thibitisha na {want}."
