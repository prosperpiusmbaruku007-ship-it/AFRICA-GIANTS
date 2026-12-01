"""2026-12-01 (founder-approved): clarification memory (A) and robust headcount parsing (B). Founding specimen: live 2026-11-30, the bare "6" after the SDL question was answered as a new,
context-free question ("Thibitisha na TRA"), and "nna wafanyakayi 6" (one-letter typo of the noun) hid a stated headcount."""
import importlib.util
import os

import pytest

from chike import clarification as clar
from chike import swahili_numbers as swn

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_slot", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

SDL_ASK = clar.applicability_clarification("sdl")
NOW = 1_000_000.0


def _count_slot(q="natakiwa kulipa sdl"):
    return hc.make_slot(q, SDL_ASK, NOW)


# --- B: parse_count ---------------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text,want", [
    ("nna wafanyakayi 6 natakiwa kulipa sdl", 6),            # THE live specimen (typo)
    ("nna wafanyakazi 6 natakiwa kulipa sdl", 6),
    ("nina wafanyakaz 8", 8),
    ("nina wafanyikazi 8", 8),
    ("nna wafanya kazi 6", 6),                               # the split form
    ("nina wafanya kazi sita", 6),
    ("nina staff 6", 6),
    ("tuna employees 12", 12),
    ("nina waajiriwa 9", 9),
    ("nina wafanyakazi sita", 6),
    ("nina wafanyakazi kumi na mbili", 12),
    ("nina watu ishirini", 20),
])
def test_headcount_forms_are_read(text, want):
    assert swn.parse_count(text) == want


@pytest.mark.parametrize("text", [
    "staff ya benki ni TZS 8,000,000",           # `staff` as a possessive subject, not a count
    "nina staff wazuri sana",
    "employees wangu hawalipwi vizuri",
])
def test_headcount_noun_variants_do_not_manufacture_a_count(text):
    assert swn.parse_count(text) is None


# --- A: the slot is created only from the exact copy of a question we sent -----------------------------------------------------------------------

def test_slot_kinds():
    assert hc.make_slot("q", SDL_ASK, NOW)["kind"] == "count"
    assert hc.make_slot("q", "Ili nihesabu SDL, niambie idadi ya wafanyakazi walio kwenye orodha ya mishahara.", NOW)["kind"] == "count"
    assert hc.make_slot("q", clar.PAYROLL_AMOUNT, NOW)["kind"] == "amount"
    assert hc.make_slot("q", clar.payroll_amount_for("PAYE ya mgeni mshahara") , NOW)["kind"] == "amount"


@pytest.mark.parametrize("reply", [
    clar.PAYE_RESIDENCY_UNCLEAR,
    clar.AMBIGUOUS_LEVY,
    clar.MIN_WAGE_NO_SECTOR,
    "Ili nihesabu PAYE, niambie mshahara wa MWEZI ni kiasi gani — kiasi ulichotaja ni cha kipindi au kazi moja, si cha mwezi mzima. Kisha nitahesabu.",
    "Hapana. SDL haihusiki: una wafanyakazi 6 (chini ya 10).",
    "Jibu la kawaida.",
    None,
])
def test_no_slot_for_asks_that_a_bare_number_does_not_answer(reply):
    assert hc.make_slot("q", reply, NOW) is None


def test_slot_clock_starts_at_delivery_not_at_drafting():
    held = hc.make_slot("q", SDL_ASK, NOW)                                  # a HELD clarification: drafted, not yet seen by the participant
    assert held["delivered_at"] is None and not hc.slot_fresh(held, NOW), "an undelivered slot cannot be filled: the question has not been seen"
    assert not hc.slot_fresh(held, NOW + 3600), "and drafting time alone never makes it fresh, however recent"
    delivered = hc.deliver_slot(held, SDL_ASK, NOW + 40 * 60)               # the reviewer approves 40 minutes after drafting
    assert delivered["delivered_at"] == NOW + 40 * 60
    assert hc.slot_fresh(delivered, NOW + 40 * 60 + 29 * 60), "30 minutes run from DELIVERY: 69 minutes after drafting is still fresh"
    assert not hc.slot_fresh(delivered, NOW + 40 * 60 + 31 * 60)
    instant = hc.make_slot("q", SDL_ASK, NOW, delivered=True)               # an instant send: delivered when drafted
    assert hc.slot_fresh(instant, NOW + 29 * 60) and not hc.slot_fresh(instant, NOW + 31 * 60)


def test_malformed_and_future_slots_are_not_fresh():
    assert not hc.slot_fresh({"kind": "count", "question": "q"}, NOW)
    assert not hc.slot_fresh({"kind": "count", "question": "q", "delivered_at": "soon"}, NOW)
    assert not hc.slot_fresh(hc.make_slot("q", SDL_ASK, NOW + 100, delivered=True), NOW), "a slot delivered in the future is not fresh"
    assert not hc.slot_fresh(None, NOW)


def test_a_reviewer_edit_that_changes_the_question_drops_the_slot():
    held = hc.make_slot("q", clar.PAYROLL_AMOUNT, NOW)
    assert hc.deliver_slot(held, clar.PAYROLL_AMOUNT, NOW + 5)["delivered_at"] == NOW + 5
    assert hc.deliver_slot(held, "Kwa sekta gani?", NOW + 5) is None, "the edited text no longer asks for an amount: no slot"
    assert hc.deliver_slot(held, SDL_ASK, NOW + 5) is None, "a different KIND of question: no slot"
    done = hc.deliver_slot(held, clar.PAYROLL_AMOUNT, NOW + 5)
    assert hc.deliver_slot(done, "chochote", NOW + 99) == done, "an already-delivered slot is never restarted"


def test_an_undelivered_slot_lapses_after_a_day_and_a_delivered_one_does_not_count_as_undelivered():
    held = hc.make_slot("q", SDL_ASK, NOW)
    assert hc.slot_undelivered(held) and not hc.slot_hygiene_expired(held, NOW + 23 * 3600) and hc.slot_hygiene_expired(held, NOW + 25 * 3600)
    assert not hc.slot_undelivered(hc.make_slot("q", SDL_ASK, NOW, delivered=True))
    assert hc.slot_hygiene_expired({"kind": "count"}, NOW), "malformed is dropped"


# --- A: filling it -----------------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("reply,want_tail", [
    ("6", "Nina wafanyakazi 6."), ("ni 6", "Nina wafanyakazi 6."), ("sita", "Nina wafanyakazi 6."), ("Sita.", "Nina wafanyakazi 6."),
    ("tuko 6", "Nina wafanyakazi 6."), ("wafanyakazi 6", "Nina wafanyakazi 6."), ("kumi na mbili", "Nina wafanyakazi 12."),
    ("nina wafanyakazi sita", "Nina wafanyakazi 6."), ("sina wafanyakazi", "Sina wafanyakazi."), ("12 tu", "Nina wafanyakazi 12."),
])
def test_count_replies_complete_the_original_question(reply, want_tail):
    out = hc.complete_slot(_count_slot("natakiwa kulipa sdl"), reply)
    assert out == f"natakiwa kulipa sdl {want_tail}", "ORIGINAL wording + the filled value"


def test_count_inside_a_longer_message_appends_the_users_own_words():
    out = hc.complete_slot(_count_slot("natakiwa kulipa sdl"), "tuko 12, mshahara jumla 8,000,000")
    assert out == "natakiwa kulipa sdl tuko 12, mshahara jumla 8,000,000"


@pytest.mark.parametrize("reply", [
    "Habari, kodi ya pango ni nini?", "sijui", "800000", "tuko 6?", "6 na 7", "nina maswali", "asante", "TRA wako wapi?", "",
    "tuko 6 na 8 hapa",                       # two counts
])
def test_unrelated_or_ambiguous_replies_do_not_fill_a_count_slot(reply):
    assert hc.complete_slot(_count_slot(), reply) is None


def _amount_slot(q="PAYE ya mshahara wangu ni ngapi?"):
    return hc.make_slot(q, clar.PAYROLL_AMOUNT, NOW)


@pytest.mark.parametrize("reply,want", [("800000", 800_000), ("800,000", 800_000), ("TZS 800,000", 800_000), ("laki nane", 800_000), ("milioni 2", 2_000_000),
                                        ("mshahara ni 800000", 800_000), ("elfu 500", 500_000)])
def test_amount_replies_complete(reply, want):
    assert hc.complete_slot(_amount_slot(), reply) == f"PAYE ya mshahara wangu ni ngapi? Mshahara kwa mwezi ni TZS {want:,}."


@pytest.mark.parametrize("reply", ["6", "1,500", "1.500.000", "800k", "800000 na 900000", "Nina watoto 3", "mshahara gani?", "elfu 5", "", "TRA ni nini"])
def test_ambiguous_amounts_never_fill(reply):
    assert hc.complete_slot(_amount_slot(), reply) is None


def test_a_bare_number_with_no_slot_completes_nothing():
    assert hc.complete_slot(None, "6") is None and hc.complete_slot({}, "6") is None


def test_a_slot_of_the_wrong_kind_does_not_take_the_other_kinds_value():
    assert hc.complete_slot(_amount_slot(), "6") is None            # a count into an amount slot
    assert hc.complete_slot(_count_slot(), "800000") is None        # an amount into a count slot


# --- the completed question really reaches the engine (the whole point) ------------------------------------------------------------------------------

def test_completed_count_question_gets_the_engine_answer_with_the_rate_line():
    from chike.model_abstraction import FakeBackend
    from chike.orchestrator import Orchestrator
    completed = hc.complete_slot(_count_slot("natakiwa kulipa sdl"), "6")
    r = Orchestrator(backend=FakeBackend(scripted_reply="x"), retriever=lambda q: []).answer(completed)
    assert "SDL haihusiki" in r.text and "asilimia 3.5 ya jumla ya mishahara" in r.text


# --- FUTA reaches the slot store ---------------------------------------------------------------------------------------------------------------------

class _D(dict):
    def pop(self, k, d=None):
        return super().pop(k, d)


def test_futa_deletes_the_slot_and_the_residue_scan_can_find_one():
    h = "a1b2c3d4e5f6"
    names = ("transcripts", "review", "pending_rows", "disclosures", "daily", "inflight", "autosend", "bridge_ledger", "futa_pending", "aliases", "ledger_index")
    stores = {n: _D() for n in names}
    stores["clarify_slots"] = _D({h: {"kind": "count", "question": "swali la mtu huyu", "drafted_at": NOW, "delivered_at": NOW}, "ffffffffffff": {"kind": "count", "question": "mwingine", "drafted_at": NOW, "delivered_at": NOW}})
    assert any(n == "clarify_slots" for n, _ in hc.futa_residue(stores, [h], "")), "positive control: the scan CAN find a slot"
    counts = hc.futa_purge(stores, [h], "255700000001")
    assert counts["clarify_slots"] == 1 and h not in stores["clarify_slots"] and "ffffffffffff" in stores["clarify_slots"]
    assert not [x for x in hc.futa_residue(stores, [h], "") if x[0] == "clarify_slots"]


# --- founder item 3 (2026-12-01): the variant spelling and the number words are confirmed, end to end and as slot replies ------------------------------------------------------

@pytest.mark.parametrize("q,verdict_start", [
    ("Nina wafanyikazi 8, je SDL inanihusu?", "Hapana"), ("Nina wafanyikazi sita, je SDL inanihusu?", "Hapana"), ("Nina wafanyakazi sita, SDL inanihusu?", "Hapana"),
    ("Nina wafanyakazi kumi na mbili, SDL inanihusu?", "Ndiyo"), ("Nina wafanyikazi kumi na mbili, SDL inanihusu?", "Ndiyo"), ("tuko kumi na mbili, SDL inanihusu?", "Ndiyo"),
    ("Nina wafanyikazi kumi, SDL inanihusu?", "Ndiyo"), ("Nina wafanyikazi tisa, SDL inanihusu?", "Hapana"),
])
def test_variant_spelling_and_number_words_reach_the_engine_verdict(q, verdict_start):
    from chike.model_abstraction import FakeBackend
    from chike.orchestrator import Orchestrator
    r = Orchestrator(backend=FakeBackend(scripted_reply="x"), retriever=lambda _q: []).answer(q)
    assert verdict_start in r.text, "the stated count was read, not re-asked"
    assert "niambie una wafanyakazi wangapi" not in r.text


@pytest.mark.parametrize("reply,n", [("wafanyikazi 6", 6), ("wafanyikazi sita", 6), ("sita", 6), ("kumi na mbili", 12), ("kumi", 10), ("ishirini", 20), ("tuko kumi na mbili", 12), ("Wafanyikazi kumi na mbili.", 12)])
def test_variant_spelling_and_number_words_fill_the_slot(reply, n):
    assert hc.complete_slot(_count_slot("natakiwa kulipa sdl"), reply) == f"natakiwa kulipa sdl Nina wafanyakazi {n}."
