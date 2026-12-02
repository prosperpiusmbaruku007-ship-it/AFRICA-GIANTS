"""OPT-OUT (founder, 2026-12-03): the exact word ACHA or STOP, from ANY sender, is never a question. It records the sender on the invite blocklist (a salted hash and a timestamp), confirms in one fixed
model-free message and offers FUTA. The blocklist entry SURVIVES a FUTA deletion (deleting it would re-allow contact). Planted in scratch/plants_opt_out.py."""
import ast
import importlib.util
import os

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
_p = os.path.join(ROOT, "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_opt_out", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)
MW = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()


def _body(text, sender="255700000099@s.whatsapp.net"):
    return {"event": "messages.received", "data": {"messages": {"conversation": text, "remoteJid": sender, "key": {"remoteJid": sender}}}}


@pytest.mark.parametrize("text", ["ACHA", "acha", " Acha ", "STOP", "stop", "Stop!", "acha."])
def test_the_exact_opt_out_words_are_recognised(text):
    assert hc.opt_out_word(text) is True
    assert hc.parse_webhook(_body(text))["kind"] == "opt_out"


@pytest.mark.parametrize("text", ["acha kunitumia", "stop sending me", "naomba usiache", "acha niulize swali", "stopping", "sitaki kupata ujumbe", "SDL ni nini", "futa", "habari"])
def test_a_sentence_or_another_word_is_not_an_opt_out(text):
    assert hc.opt_out_word(text) is False
    assert hc.parse_webhook(_body(text))["kind"] != "opt_out"


def test_futa_and_greeting_keep_their_own_kinds():
    assert hc.parse_webhook(_body("FUTA"))["kind"] == "futa"
    assert hc.parse_webhook(_body("habari"))["kind"] == "greeting"
    assert hc.parse_webhook(_body("SDL inanihusu?"))["kind"] == "question"


def test_the_confirmation_is_fixed_offers_futa_and_promises_no_more_first_contact():
    t = hc.OPT_OUT_TEXT
    assert "FUTA" in t and "hatutakutumia tena" in t and "Ukiuliza swali mwenyewe, tutajibu" in t
    assert not any(ch.isdigit() for ch in t), "no figure, no number"


def test_invite_blocked_matches_only_a_recorded_hash():
    assert hc.invite_blocked("a1b2c3d4e5f6", ["a1b2c3d4e5f6", "0123456789ab"]) is True
    assert hc.invite_blocked("ffffffffffff", ["a1b2c3d4e5f6"]) is False
    for bad in (None, "", 0):
        assert hc.invite_blocked(bad, ["a1b2c3d4e5f6"]) is False
    assert hc.invite_blocked("a1b2c3d4e5f6", None) is False


def _fn(name, kind=ast.AsyncFunctionDef):
    return next(n for n in ast.walk(ast.parse(MW)) if isinstance(n, kind) and n.name == name)


def test_the_webhook_routes_an_opt_out_before_any_question_logic():
    seg = ast.get_source_segment(MW, _fn("webhook", ast.FunctionDef))
    i_opt, i_answer = seg.index('parsed["kind"] == "opt_out"'), seg.index("answer_and_send.spawn")
    assert i_opt < i_answer and "opt_out_request.spawn(parsed[\"sender\"]" in seg


def test_opt_out_request_records_confirms_and_never_calls_the_model():
    seg = ast.get_source_segment(MW, _fn("opt_out_request"))
    assert "INVITE_BLOCKLIST.put(h, {\"ts\": _t.time()}, skip_if_exists=True)" in seg
    assert "core.OPT_OUT_TEXT" in seg and "ChikeModel" not in seg and "REVIEW_QUEUE" not in seg and "_write_row" not in seg
    assert "sender_lid" in seg, "a linked-ID the person also writes from is recorded too"


def test_the_blocklist_survives_a_futa_deletion():
    stores = ast.get_source_segment(MW, _fn("_futa_stores", ast.FunctionDef))
    assert "INVITE_BLOCKLIST" not in stores, "FUTA must not re-allow contact"
    assert "futa_purge" in MW and "invite" not in hc.futa_purge.__code__.co_consts.__repr__().lower()


def test_the_invite_check_fails_closed_and_checks_every_string_form_of_the_number():
    seg = ast.get_source_segment(MW, _fn("invite_check_remote", ast.FunctionDef))
    assert "return [True for _ in numbers]" in seg, "an unreadable blocklist means: do not contact anyone"
    assert "core.futa_identity_forms(str(n))" in seg and "core.invite_blocked(" in seg
    assert "print(" not in seg and "logging" not in seg, "numbers are never logged"
