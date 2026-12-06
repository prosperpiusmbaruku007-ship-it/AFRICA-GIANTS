# -*- coding: utf-8 -*-
"""WHAT HAPPENS WHEN A SENDER WHO WROTE ACHA WRITES AGAIN (founder, 2026-12-06): READ FROM THE CODE, THEN PINNED so the restart reply stays true.

Today the ACHA blocklist (`INVITE_BLOCKLIST`) is OUTBOUND-ONLY: it is read by `invite_check_remote` (the invite process decides whom NOT to invite) and written by `opt_out_request`. The inbound webhook never reads it,
so a sender on the blocklist who writes again is answered exactly like anyone else. The drafted restart reply ("ukituandikia, tutakujibu kama kawaida; hatutakutumia ujumbe wa kwanza bila wewe kuanza") is true ONLY while that
holds. If a later change makes the inbound path read the blocklist, this test fails and the reply must be re-decided by the founder (R35: a statement of fact about the system needs an enforcement point).
Planted (R26): the scanner flags a synthetic function that does the forbidden thing and passes a clean one."""
import ast
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED_READERS = {"invite_check_remote"}          # reads the list to say whom NOT to invite (outbound)
ALLOWED_WRITERS = {"opt_out_request"}              # writes the list on the exact word ACHA / STOP


def functions_referencing(source, name):
    """{function name} for every function (at any depth) whose body mentions `name`. PURE."""
    out = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(node):
                if (isinstance(n, ast.Name) and n.id == name) or (isinstance(n, ast.Attribute) and n.attr == name):
                    out.add(node.name)
                    break
    return out


def test_the_acha_blocklist_is_outbound_only():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    users = functions_referencing(src, "INVITE_BLOCKLIST")
    assert users == ALLOWED_READERS | ALLOWED_WRITERS, users
    assert "webhook" not in users and "answer_and_send" not in users and "greet_and_send" not in users


def test_the_inbound_handler_core_never_reads_the_blocklist():
    src = open(os.path.join(REPO, "chike-whatsapp", "handler_core.py"), encoding="utf-8").read()
    assert functions_referencing(src, "INVITE_BLOCKLIST") == set()
    assert functions_referencing(src, "invite_blocked") == set(), "invite_blocked is the outbound predicate; no inbound function may call it"


def test_the_scanner_is_not_inert():
    bad = "def webhook(sender):\n    if sender in INVITE_BLOCKLIST:\n        return 'drop'\n"
    ok = "def webhook(sender):\n    return 'answer'\n"
    assert functions_referencing(bad, "INVITE_BLOCKLIST") == {"webhook"}
    assert functions_referencing(ok, "INVITE_BLOCKLIST") == set()


def test_the_opt_out_text_and_the_drafted_restart_reply_agree():
    import sys
    sys.path.insert(0, os.path.join(REPO, "chike-whatsapp"))
    import handler_core as core
    assert "hatutakutumia ujumbe tena bila wewe kuanza" in core.OPT_OUT_TEXT
    draft = open(os.path.join(REPO, "docs", "about_strings.md"), encoding="utf-8").read()
    assert "ukituandikia, tutakujibu kama kawaida" in draft and "bila wewe kuanza" in draft
