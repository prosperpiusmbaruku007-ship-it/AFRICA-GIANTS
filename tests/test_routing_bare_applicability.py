"""2026-12-01 (founder, live demo): a bare first-person SDL applicability ask with NO count must reach the instant SDL headcount clarification (engine:sdl:ask), not the fact path.

R17 step 2: the DIVERT cases and, more importantly, the cases that must NOT divert, authored with the risky vocabulary in contexts the corpus never exercises. The first draft of this change (adding the forms to the shared
_OWN_OBLIGATION list) diverted three of the NOT rows below; the corpus sweep found only 2 diversions and none of those three."""
import importlib.util
import os

import pytest

from chike import answer_trace, routing
from chike.model_abstraction import FakeBackend
from chike.orchestrator import Orchestrator

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_routing_bare", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

DIVERT = ["Natakiwa kulipa SDL?", "natakiwa kulipa SDL", "nalipa SDL?", "Nalipa SDL?", "tunalipa SDL?", "Nina wajibu wa kulipa SDL?", "Tuna wajibu wa kulipa SDL?", "tunatakiwa kulipa SDL?",
          "SDL inanihusu?", "Je, SDL inanihusu?"]

NOT_DIVERT = [
    "anatakiwa kulipa SDL?",                                   # third person (the substring 'natakiwa kulipa' sits inside it)
    "Mwajiri anatakiwa kulipa SDL lini?",
    "nalipa SDL lini?", "nalipa SDL kwa tarehe ngapi?",        # deadline asks
    "Nalipa SDL kila mwezi",                                   # a statement
    "Nalipa SDL kwa TRA au kwa VETA?",
    "natakiwa kulipa SDL kiasi gani?", "Natakiwa kulipa SDL ngapi?",     # how-much asks: the amount path, not a headcount question
    "Nina wajibu wa kulipa kodi ya mapato?",                   # no levy named
    "Natakiwa kulipa SDL kwa wafanyakazi wa nyumbani?",        # an unsettled nuance the fact path carries
    "Nimelipa SDL, natakiwa kulipa tena?",
    "Natakiwa kulipa SDL, na nikichelewa nitatozwa nini?",     # a second question whose half would be dropped
    "Natakiwa kulipa SDL na NSSF?",                            # two levies
    "Natakiwa kulipa VAT?", "natakiwa kulipa OSHA?",
]


@pytest.mark.parametrize("q", DIVERT)
def test_bare_sdl_applicability_reaches_the_sdl_route(q):
    assert routing.detect_intent(q) == "sdl"


@pytest.mark.parametrize("q", NOT_DIVERT)
def test_these_stay_off_the_sdl_applicability_route(q):
    assert routing.detect_intent(q) != "sdl", f"{q!r} must not be diverted"


@pytest.mark.parametrize("q", ["Natakiwa kulipa SDL?", "nalipa SDL?", "Nina wajibu wa kulipa SDL?", "tunalipa SDL?"])
def test_the_clarification_is_the_instant_one_end_to_end(q):
    fake = FakeBackend(scripted_reply="[MODEL]")
    reply = Orchestrator(backend=fake, retriever=lambda _q: []).answer(q)
    t = answer_trace.trace(reply)
    assert fake.call_count == 0 and t["path"] == "engine:sdl:ask" and t["model_calls"] == 0 and t["guards"] == []
    assert hc.instant_clarification_verdict(reply.text, t["path"], t["model_calls"], t["guards"], True)[0] is True


def test_the_founders_flow_natakiwa_kulipa_sdl_then_8():
    """'Natakiwa kulipa SDL?' -> instant ask -> '8' -> the ORIGINAL wording + the value -> the engine's answer."""
    q = "Natakiwa kulipa SDL?"
    reply = Orchestrator(backend=FakeBackend(scripted_reply="[MODEL]"), retriever=lambda _q: []).answer(q)
    slot = hc.make_slot(q, reply.text, 1000.0)
    assert slot is not None and slot["kind"] == "count"
    completed = hc.complete_slot(slot, "8")
    assert completed == "Natakiwa kulipa SDL? Nina wafanyakazi 8."
    r2 = Orchestrator(backend=FakeBackend(scripted_reply="[MODEL]"), retriever=lambda _q: []).answer(completed)
    assert "SDL haihusiki" in r2.text and "wafanyakazi 8" in r2.text and "asilimia 3.5 ya jumla ya mishahara" in r2.text
    r3 = Orchestrator(backend=FakeBackend(scripted_reply="[MODEL]"), retriever=lambda _q: []).answer(hc.complete_slot(slot, "12"))
    assert r3.text.startswith("Ndiyo") or "SDL inatozwa" in r3.text
