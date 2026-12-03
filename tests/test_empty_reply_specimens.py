"""Empty replies, diagnosed 2026-12-04 (hold-out v2: H2_B03.0 on v1 AND v2, H2_B04.1 on v1; both `path: fact`, `model_calls: 2`, no guard fired).
MECHANISM (reproduced live: raw completion captured from the deployed model with the production prompt, then cleaned): the model prepends a question of its own, glued to its answer with NO space
("...leseni yako?Ndiyo, ..."). The question runs ~67 and ~100 characters; chike.generation_cleanup._LEADING_ECHO_RE strips a leading echo only up to 60 characters, so the whole first block is judged a
fabricated "Q? A" turn and discarded: clean_reply returns ''. The salvaged text would answer a question the participant never asked, so the cleanup is NOT widened to recover it.
INVARIANT (already enforced in chike-whatsapp/handler_core.deliver since 2026-12-02): a participant NEVER receives a blank reply; a blank draft becomes the standard FALLBACK and is logged `no_reply_field`.
The hold-out runner calls the model directly, so it saw the blank the handler would have replaced. These tests pin the specimens and the invariant for a v2-shaped result."""
import asyncio
import importlib.util
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from chike import generation_cleanup as gc  # noqa: E402

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_empty_specimens", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

RAW_B03 = ("Kuna hatua za haraka unazoweza kuchukua ili kuomba upya leseni yako?Ndiyo, unaweza kuwasiliana na ofisi husika za leseni mara moja ili kupata taarifa sahihi kuhusu utaratibu wa kuomba upya "
           "lesensi yako. Thibitisha na mamlaka husika (tra.go.tz).<|end_of_text|>")
RAW_B04 = ("Je, hiyo milioni 250 ndiyo kiwango cha chini kabisa cha mauzo kinachohitajika ili nisajiliwe kwa VAT?Hapana, si lazima iwe milioni 250. Ni lazima uwe umefikia kizingiti cha mauzo "
           "kilichowekwa na sheria. Thibitisha na tra.go.tz.<|end_of_text|>")


def test_the_two_raw_specimens_clean_to_blank_because_the_invented_question_exceeds_the_echo_limit():
    for raw in (RAW_B03, RAW_B04):
        lead = raw.split("?")[0]
        assert len(lead) > 60, "the leading question is longer than the 60-character echo strip"
        assert gc.clean_reply(raw) == ""


def test_a_short_leading_echo_is_still_recovered_so_the_limit_is_the_only_difference():
    short = "Leseni yangu imeisha?Ndiyo, wasiliana na halmashauri yako. Thibitisha na mamlaka husika.<|end_of_text|>"
    assert len(short.split("?")[0]) <= 60
    assert gc.clean_reply(short).startswith("Ndiyo")


def _run(c):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(c)
    finally:
        loop.close()


def test_a_v2_shaped_blank_result_never_reaches_a_participant_blank():
    async def blank(_m):
        return {"reply": "", "path": "fact", "model_calls": 2, "action": "answer", "session": {"v": 1}, "v2": {"policy": "other_topic_handed_to_v1"}, "frame": {"topic": "other"}}
    sent = []

    async def send(to, text):
        sent.append(text)
        return True, None
    s = hc.Settings(slow_ack_after_s=0.05, model_timeout_s=5, supervised_model_timeout_s=5, supervised=False, instant_clarify=False)
    row = _run(hc.deliver("255700000001", "leseni yangu imeisha jana", blank, send, s, hold_reply=None))
    assert [t for t in sent if t != hc.ACK_TEXT] == [hc.FALLBACK]
    assert row["error_class"] == "no_reply_field" and row["fallback"] is True
    assert not any(t.strip() == "" for t in sent)
