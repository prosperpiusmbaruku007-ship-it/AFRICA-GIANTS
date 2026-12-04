# -*- coding: utf-8 -*-
"""THE LIVE ENTRY POINT A HARNESS MUST USE (founder, 2026-12-04, after the 10:42 phone failure). The WhatsApp handler calls
`ChikeModel().run_v2.remote.aio(message, session, phrase_on, None, False, covers_on)`. A harness that called `run_v2.remote(msg, session)` took the DEFAULTS (covers gate OFF) and so measured a system
participants never get: it answered "nna wafanyakazi 9 sdl" correctly while the phone, with the gate on, did not. This module makes the SAME call, with the flags a v2 sender gets
(phrase off, select off, covers ON unless CORE_V2_COVERS is explicitly off), and tests/test_live_entry_matches_handler.py pins the call shape to the handler's by AST."""
import os


def covers_on():
    return os.environ.get("CORE_V2_COVERS", "1").strip().lower() not in ("0", "false", "no", "off")


def run_like_handler(model, message, session=None, cards=False):
    """One v2 turn exactly as the handler issues it for a v2 sender (phrase_on False: CORE_V2_PHRASE_SENDERS is empty for everyone)."""
    return model.run_v2.remote(message, session, False, None, False, covers_on(), bool(cards))
