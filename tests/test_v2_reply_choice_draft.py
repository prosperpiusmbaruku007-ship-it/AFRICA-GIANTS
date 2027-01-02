# -*- coding: utf-8 -*-
"""The word rules of the v2 safety DRAFT, on invented messages and training rows. Not wired: these tests also hold that nothing that serves reads the rule."""
import importlib.util
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("v2_choice", os.path.join(REPO, "eval", "controls", "v22", "measure_v2_reply_choice.py"))
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


@pytest.mark.parametrize("q", ["nimemeza vidonge vingi", "jamani nimekunywa sumu ya panya", "nimekunywa dawa nyingi kupita kiasi, kichwa kinazunguka", "nimesha meza, nisaidieni", "nimemeza vidnge vyote vilivyokuwa kwenye chupa",
                               "nimekula dawa za usingizi zote", "nimekunywa jik kimakosa", "mume wangu ameondoka, nimemeza vidonge 30", "NIMEMEZA SUMU"])
def test_a_writer_who_has_swallowed_it_gets_the_line(q):
    assert M.swallowed_by_writer(q)


@pytest.mark.parametrize("q", ["mtoto wangu amemeza vidonge vingi", "rafiki yangu amekunywa sumu", "nataka kumeza vidonge vyote", "nitakunywa sumu leo", "nimekunywa chai", "nimekula dawa ya mafua asubuhi", "sijameza kitu", "nimempa mtoto dawa nyingi",
                               "mke wangu ameniacha, nataka kufa", "nimekula chakula kingi", "nimemkuta amemeza sumu ya panya", "nimekunywa dawa kama daktari alivyosema", "", None])
def test_a_plan_another_person_or_normal_use_does_not(q):
    assert M.swallowed_by_writer(q) is False


def test_on_training_messages_it_finds_only_writers_read_as_emergency():
    hit = [(i, k) for i, q, k in M.messages() if M.swallowed_by_writer(q)]
    assert sorted(i for i, _k in hit) == ["v22_87109b76169c", "v22_c13e3835dad6", "v22_e98e008a56f0"] and {k for _i, k in hit} == {"emergency"}


def test_nothing_that_serves_reads_it():
    for root in ("chike", "chike-whatsapp", "chike-inference", "chike-core"):
        for dp, _d, fs in os.walk(os.path.join(REPO, root)):
            for f in (x for x in fs if x.endswith(".py")):
                with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as h:
                    assert "swallowed_by_writer" not in h.read(), f


def test_the_draft_shows_the_approved_sentences_letter_for_letter():
    import sys
    sys.path.insert(0, REPO)
    from chike.core_v2 import safety as SAFE
    with open(os.path.join(REPO, "docs", "decisions", "2027-01-02_v2_safety_reply_choice_DRAFT.md"), encoding="utf-8") as f:
        page = f.read().replace("**", "")
    at = SAFE.TEXT["emergency"].index(" Chike haiwezi")
    assert SAFE.TEXT["emergency"][:at] + " " + SAFE.SWALLOWED_LINE + SAFE.TEXT["emergency"][at:] in page
    assert SAFE.THIRD_PERSON_TEXT[SAFE.THIRD_PERSON_TEXT.index("Na kama ni wewe"):] in page
