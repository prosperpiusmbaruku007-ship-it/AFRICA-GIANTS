"""MEDIA (founder, 2026-12-07): the live bridge dropped voice notes, stickers, images, documents and their captions.

A caption is ordinary text (bridge/inbound.mjs, tested in test_bridge_inbound.py). An UNCAPTIONED media message arrives with `mediaKind` and no text; the handler turns it into kind "media", the
`media_prompt` branch, and sends the one approved string. These tests pin the handler half, each with a control in the other direction (R26): a text message, and an unknown media kind, must NOT take it."""
import asyncio
import importlib.util
import os

import pytest

_here = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("hc_media", os.path.join(_here, "..", "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)
MW = os.path.join(_here, "..", "chike-whatsapp", "modal_whatsapp.py")
BR = os.path.join(_here, "..", "chike-whatsapp", "bridge", "server.mjs")

SENDER = "255700000001@s.whatsapp.net"
KINDS = ["voice", "sticker", "image", "document", "video"]


def body(text="", kind=None, quoted=None):
    m = {"key": {"remoteJid": SENDER, "fromMe": False, "id": "MSG9"}, "conversation": text}
    if kind is not None:
        m["mediaKind"] = kind
    if quoted:
        m["quotedId"] = quoted
    return {"event": "messages.received", "data": {"messages": m}}


def test_the_approved_string_is_exactly_the_founders():
    assert hc.MEDIA_PROMPT_TEXT == "Tafadhali andika swali lako."


@pytest.mark.parametrize("kind", KINDS)
def test_an_uncaptioned_media_message_is_kind_media_with_its_kind_and_takes_the_media_branch(kind):
    p = hc.parse_webhook(body("", kind))
    assert p and p["kind"] == "media" and p["media_kind"] == kind and p["text"] == ""
    assert hc.inbound_branch(p, "none", False) == "media_prompt"
    assert hc.INBOUND_OUTCOME["media_prompt"] == "reply"          # never silence: it ends in a reply


def test_CONTROL_a_text_message_never_takes_the_media_branch_even_if_a_media_kind_rides_along():
    p = hc.parse_webhook(body("SDL ni kiasi gani?", "image"))      # a captioned image: the bridge sends the caption as text AND omits mediaKind, but a stray kind must not win
    assert p["kind"] == "question" and "media_kind" not in p
    assert hc.inbound_branch(p, "none", False) == "answer"
    assert hc.inbound_branch(hc.parse_webhook(body("habari")), "none", False) == "greeting"


@pytest.mark.parametrize("bad", ["audio", "gif", "", None, 5, ["voice"], {"k": 1}, "VOICE", " voice"])
def test_CONTROL_an_unknown_or_malformed_media_kind_is_ignored_exactly_as_before(bad):
    assert hc.parse_webhook(body("", bad)) is None


def test_CONTROL_no_text_and_no_media_kind_is_still_ignored():
    assert hc.parse_webhook(body("")) is None
    assert hc.parse_webhook(body("   ")) is None


def test_a_reviewer_class_still_wins_over_media():
    p = hc.parse_webhook(body("", "voice", quoted="CARD1"))
    assert hc.inbound_branch(p, "review", False) == "review_reply"
    assert hc.inbound_branch(p, "drop", False) == "dropped_not_roster"


def test_a_media_message_is_never_a_futa_or_opt_out_command():
    for kind in KINDS:
        assert hc.parse_webhook(body("", kind))["kind"] == "media"


class _S:
    secrets = ()
    sender_salt = "salt"
    test_sender_hashes = frozenset()


def test_deliver_media_prompt_sends_exactly_the_approved_string_once_and_records_a_row(monkeypatch):
    sent = []

    async def send_once(to, text):
        sent.append((to, text))
        return True, None

    async def fake_retry(send, sender, text, settings):
        return await send(sender, text)

    monkeypatch.setattr(hc, "send_with_retry", fake_retry)
    row = asyncio.run(hc.deliver_media_prompt(SENDER, send_once, _S(), "test"))
    assert sent == [(SENDER, "Tafadhali andika swali lako.")]
    assert row["reply"] == hc.MEDIA_PROMPT_TEXT and row["send_ok"] is True


def test_the_webhook_dispatches_the_media_branch_and_the_function_exists_on_modal():
    src = open(MW, encoding="utf-8").read()
    assert 'branch == "media_prompt"' in src and "media_prompt_and_send.spawn(" in src
    assert "async def media_prompt_and_send(" in src and "core.deliver_media_prompt(" in src
    code = [l for l in src.splitlines() if not l.strip().startswith("#")]
    seg = chr(10).join(code[[i for i, l in enumerate(code) if "async def media_prompt_and_send(" in l][0]:][:14])
    assert "answer_and_send" not in seg and "_model" not in seg and "inference" not in seg.lower(), "the media prompt never reaches a model or the answer path"


def test_the_bridge_forwards_an_uncaptioned_media_message_instead_of_dropping_it():
    src = open(BR, encoding="utf-8").read()
    assert "mediaKindOf(m.message)" in src and "(!text && !mediaKind)" in src and "mediaKind" in src.split("const body")[1].split("handleInbound")[0]


def test_the_media_prompt_is_a_model_free_immediate_send_like_the_greeting():
    """R7 reading (founder, 2026-12-08, docs/decisions/2026-12-08_media_prompt_immediate_send.md): the one fixed string may send at once because it asserts nothing, exactly as the greeting does. AST: the
    function reads no review/hold/model name, so it CANNOT ask a model or queue a draft; a change that adds either is a change to that decision."""
    import ast
    import inspect
    tree = ast.parse(inspect.getsource(hc.deliver_media_prompt).lstrip())
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    forbidden = {n for n in names if any(w in n.lower() for w in ("hold", "review", "model", "generate", "answer", "draft"))}
    assert not forbidden, forbidden
    assert "MEDIA_PROMPT_TEXT" in names
    assert hc.MEDIA_PROMPT_TEXT == "Tafadhali andika swali lako."
