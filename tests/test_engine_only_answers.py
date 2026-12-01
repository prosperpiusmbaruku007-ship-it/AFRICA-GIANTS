"""2026-12-02 (founder, C/D/E). Found by the live checks of 2026-12-01 12:30-12:38 EAT:
  C  an approved SDL answer was "a model-written sentence + the engine statement" (a DUPLICATE);
  D  "tuko 12, mshahara jumla 8,000,000" got the verdict but NO amount (should be TZS 280,000);
  E  the PAYE ask said "mshahara au jumla ya mishahara", and PAYE was computed on a TOTAL payroll (2,228,000 on 8,000,000 as one salary).
Each limb has its own plant (scratch/plants3.py): reverting the fix must turn a test here red."""
import importlib.util
import os

import pytest

from chike import answer_trace, clarification as clar, routing
from chike.model_abstraction import FakeBackend
from chike.orchestrator import Orchestrator

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_engine_only", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

MODEL = "MODEL-WRITTEN SENTENCE THAT MUST NEVER APPEAR"


def _ask(q):
    fake = FakeBackend(scripted_reply=MODEL)
    r = Orchestrator(backend=fake, retriever=lambda _q: []).answer(q)
    return r, answer_trace.trace(r), fake


# --- C: engine answers are the engine's text only, the verify line last ------------------------------------------------------------------------------

@pytest.mark.parametrize("q,authority", [
    ("Je, SDL inanihusu? Nina wafanyakazi 12", "TRA (tra.go.tz)"),
    ("nna wafanyakayi 6 natakiwa kulipa sdl", "TRA (tra.go.tz)"),
    ("PAYE ya mshahara wa TZS 8,000,000 ni ngapi?", "TRA (tra.go.tz)"),
    ("NSSF ya mshahara wa TZS 1,000,000?", "NSSF (nssf.go.tz)"),
    ("WCF ya mishahara ya TZS 4,000,000 ni ngapi?", "WCF (wcf.go.tz)"),
    ("Nina wafanyakazi 12 mshahara wa jumla TZS 5,000,000 SDL ni ngapi?", "TRA (tra.go.tz)"),
    ("Nina wafanyakazi 8 na mishahara TZS 3,600,000 SDL ni ngapi?", "TRA (tra.go.tz)"),
])
def test_engine_answers_contain_no_model_sentence_and_end_with_the_verify_line(q, authority):
    r, t, _ = _ask(q)
    assert t["path"].startswith("engine:") and MODEL not in r.text, f"{q!r}: {r.text!r}"
    lines = r.text.strip().split("\n")
    assert lines[-1] == f"Thibitisha na {authority}.", f"the verify line must be LAST: {lines!r}"
    assert sum("Thibitisha" in ln for ln in lines) == 1, "exactly one verify line, no duplicate statement"
    assert len(lines) >= 2, "answer first, verify line last"


def test_the_verify_line_table_names_only_whitelisted_authorities_and_unknown_types_get_none():
    assert clar.verify_line("sdl") == "Thibitisha na TRA (tra.go.tz)."
    assert clar.verify_line("nssf") == "Thibitisha na NSSF (nssf.go.tz)."
    assert clar.verify_line("wcf") == "Thibitisha na WCF (wcf.go.tz)."
    assert clar.verify_line("fixed_statement") is None and clar.verify_line("nonsense") is None and clar.verify_line(None) is None
    import json
    wl = open(os.path.join(os.path.dirname(__file__), "..", "sources", "whitelist.json"), encoding="utf-8").read()
    for host in ("tra.go.tz", "nssf.go.tz", "wcf.go.tz"):
        assert host in wl, f"{host} must be a whitelisted source"
    # kazi.go.tz is a Tier 1A authority in CLAUDE.md section 4 and is already cited in served copy (clarification.MIN_WAGE_*); sources/whitelist.json governs TRAINING sources and does not list it.
    assert "kazi.go.tz" in open(os.path.join(os.path.dirname(__file__), "..", "CLAUDE.md"), encoding="utf-8").read()
    for name, auth in clar._VERIFY_AUTHORITY.items():
        assert any(h in auth for h in ("tra.go.tz", "nssf.go.tz", "wcf.go.tz", "kazi.go.tz")), f"{name}: {auth}"


def test_no_model_text_before_or_after_even_when_the_model_would_have_spoken():
    r, t, fake = _ask("Je, SDL inanihusu? Nina wafanyakazi 6")
    assert t["model_calls"] == 0 and fake.call_count == 0 and MODEL not in r.text


# --- D: SDL amount ------------------------------------------------------------------------------------------------------------------------------------

def test_sdl_with_a_payroll_and_ten_or_more_employees_states_the_amount():
    r, t, _ = _ask("Je, SDL inanihusu? tuko 12, mshahara jumla 8,000,000")
    assert "SDL = 3.5% × TZS 8,000,000 = TZS 280,000" in r.text and r.text.startswith("Ndiyo.")
    assert t["model_calls"] == 0, "the amount comes from the engine with the deterministic extractor only"


def test_the_sdl_amount_follows_the_locked_rate(monkeypatch):
    from decimal import Decimal
    from chike.rules_engine import rates, sdl
    monkeypatch.setattr(sdl, "SDL_RATE", Decimal("0.04"))
    r, _, _ = _ask("Je, SDL inanihusu? tuko 12, mshahara jumla 8,000,000")
    assert "TZS 320,000" in r.text, "the amount is computed from the rate constant, not typed in the orchestrator"


@pytest.mark.parametrize("q", [
    "Nina wafanyakazi 12, SDL inanihusu na mauzo yangu ni milioni 40?",            # a sales figure is not a payroll base
    "Nina wafanyakazi 6 na mishahara TZS 3,600,000, je SDL inanihusu?",              # below the threshold: no amount
    "Nina wafanyakazi 12, SDL inanihusu?",                                           # no figure at all
])
def test_no_sdl_amount_unless_a_payroll_is_stated_and_the_threshold_is_met(q):
    r, _, _ = _ask(q)
    assert "= TZS" not in r.text.replace("TZS 0", ""), r.text


# --- E: PAYE is per employee --------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("q", [
    "PAYE ya jumla ya mishahara ya wafanyakazi wote TZS 8,000,000 ni ngapi?",
    "Nina wafanyakazi 5 PAYE yao jumla ni ngapi mshahara jumla milioni 4",
    "Wafanyakazi 4 wanalipwa TZS 2,000,000 PAYE ni ngapi?",
    "PAYE ya payroll yote TZS 12,000,000?",
])
def test_paye_is_never_computed_on_a_total(q):
    assert routing.paye_offered_a_total(q) is True
    r, t, _ = _ask(q)
    assert r.text.strip() == clar.PAYE_PER_EMPLOYEE and t["model_calls"] == 0
    assert "= TZS" not in r.text and "30%" not in r.text


@pytest.mark.parametrize("q,want", [
    ("PAYE ya mshahara wa TZS 8,000,000 ni ngapi?", "TZS 2,228,000"),
    ("Mshahara wangu ni TZS 900,000, PAYE ni ngapi?", "TZS 103,000"),
    ("Wafanyakazi 4 wanalipwa TZS 500,000 kila mmoja, PAYE ni ngapi?", "TZS 18,400"),            # "kila mmoja" = one person's figure
])
def test_one_employees_salary_still_computes(q, want):
    r, _, _ = _ask(q)
    assert want in r.text


def test_the_no_figure_paye_ask_is_per_employee_and_instant_eligible():
    r, t, _ = _ask("Nilipe PAYE kiasi gani?")
    assert r.text.strip() == clar.PAYE_SALARY_ASK and "jumla ya mishahara kwa mwezi" not in r.text.replace("si kwa jumla ya mishahara", "")
    assert "MMOJA" in r.text
    assert hc.instant_clarification_verdict(r.text, t["path"], t["model_calls"], t["guards"], True)[0] is True


def test_paye_strings_are_dual_file_identical_and_in_the_pair_table():
    assert hc.PAYE_SALARY_ASK == clar.PAYE_SALARY_ASK and hc.PAYE_PER_EMPLOYEE == clar.PAYE_PER_EMPLOYEE
    assert hc.INSTANT_CLARIFICATION_PAIRS == clar.INSTANT_CLARIFICATION_PAIRS


@pytest.mark.parametrize("reply,path,ok", [
    (clar.PAYE_SALARY_ASK, "clarification", True), (clar.PAYE_PER_EMPLOYEE, "clarification", True), (clar.PAYE_PER_EMPLOYEE, "engine:paye:ask", True),
    (clar.PAYE_SALARY_ASK, "engine:paye:ask", False),         # a pair, not a bag: this string on this route was never reviewed as instant
    (clar.PAYE_SALARY_ASK, "engine:sdl:ask", False), (clar.PAYE_SALARY_ASK, "fact", False),
    (clar.PAYROLL_AMOUNT, "clarification", False),            # the generic ask stays held
])
def test_pairs_are_exact(reply, path, ok):
    assert hc.instant_clarification_verdict(reply, path, 0, [], True)[0] is ok


def test_paye_slot_completes_to_one_employees_salary_and_computes_end_to_end():
    q = "Nilipe PAYE kiasi gani?"
    r, t, _ = _ask(q)
    slot = hc.make_slot(q, r.text, 1000.0, delivered=True)
    assert slot["kind"] == "amount" and slot["subject"] == "paye"
    done = hc.complete_slot(slot, "800000")
    assert done == f"{q} Mshahara wa kila mmoja kwa mwezi ni TZS 800,000."
    r2, t2, _ = _ask(done)
    assert t2["path"] == "engine:paye" and "TZS 78,000" in r2.text      # 68,000 + 25% x (800,000 - 760,000)


def test_a_total_payroll_slot_reply_for_paye_asks_again_per_employee_never_computes():
    q = "PAYE ya jumla ya mishahara ya wafanyakazi wote ni ngapi?"
    r, _, _ = _ask(q)
    assert r.text.strip() == clar.PAYE_PER_EMPLOYEE


# --- one closing verify line for a multi-part reply ----------------------------------------------------------------------------------------------------

def test_a_multi_part_reply_gets_ONE_closing_verify_line_naming_each_authority_once():
    r, t, _ = _ask("nina wafanyakazi 12 mishahara jumla milioni 5.5 nitalipa ngapi kwenye ile ya mafunzo na ile ya uzeeni")
    lines = r.text.strip().split("\n")
    assert lines[-1] in ("Thibitisha na NSSF (nssf.go.tz), TRA (tra.go.tz).", "Thibitisha na TRA (tra.go.tz), NSSF (nssf.go.tz)."), lines
    assert sum("Thibitisha" in ln for ln in lines) == 1, "never one per part"


def test_combined_line_dedupes_keeps_order_and_ignores_unknowns():
    assert clar.combined_verify_line(["sdl", "paye", "nssf", "sdl"]) == "Thibitisha na TRA (tra.go.tz), NSSF (nssf.go.tz)."
    assert clar.combined_verify_line(["fixed_statement", None]) is None and clar.combined_verify_line([]) is None


def test_no_verify_line_on_a_clarification_or_a_pure_fact_reply():
    r, _, _ = _ask("Nilipe PAYE kiasi gani?")
    assert "Thibitisha" not in r.text
    r, t, _ = _ask("BRELA ada ya mwaka ni ngapi")
    assert t["path"] == "fact" and r.text.strip() == MODEL


# --- the PAYE total guard is narrow (2026-12-02 sweep) -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("q", [
    "nina wafanyakazi wawili mmoja anapata 400000 mwingine 1100000 kodi ya mishahara yao kwa mwezi ni ngapi jumla",     # individual salaries: computed employee by employee
    "Mfanyakazi analipwa 900,000 kwa mwezi na nina wafanyakazi 12 — SDL na PAYE yake ni ngapi?",                          # ONE employee's salary; the headcount is incidental
])
def test_the_total_guard_does_not_block_a_correct_per_employee_computation(q):
    assert routing.paye_offered_a_total(q) is False
    r, t, _ = _ask(q)
    assert "PAYE =" in r.text or "Mfanyakazi 1: PAYE" in r.text
