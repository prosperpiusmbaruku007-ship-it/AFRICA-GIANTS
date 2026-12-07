# -*- coding: utf-8 -*-
"""WHO CAN BE SENT A MESSAGE, AND WHEN (founder, 2026-12-06: "confirm no reminder, digest or follow-up can reach a blocklisted sender"). READ FROM THE CODE, THEN PINNED.

Every function in chike-whatsapp/modal_whatsapp.py that sends (`_send_once` / `core.send_with_retry`) is listed below in exactly ONE class. A new sending function fails this test until a person classifies it (R35: a statement
about what the system can do needs an enforcement point; here the enforcement is "nobody adds a sender without deciding which class it belongs to").

  REVIEWER_ONLY      reminders, digests, review cards and push notices go to the REVIEWER ROSTER's numbers, never to a participant: so no reminder or digest can reach a participant, blocklisted or not.
  REPLY_TO_INBOUND   an answer, an ack, a greeting, a notice or a FUTA / ACHA confirmation sent in response to a message the participant sent.
  IN_FLIGHT_REPLY    a reply to a question the person ASKED that is delivered later: the reviewer-approved answer, the 15-minute engine auto-send, the holding notice, the outbox retry. None starts a conversation.
  PROBE              the operator's own send probe (a check sender).
There is NO class for "follow-up", "reminder to a participant" or "proactive message": no such function exists. The blocklist is outbound-only for the INVITE process; the in-flight replies are the one place an ACHA
written while a reply is pending NOW cancels that reply (founder, 2026-12-06; tests/test_acha_cancel.py). NOT covered: a question still being answered by the model at the instant ACHA arrives, whose draft is stored afterwards."""
import ast
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REVIEWER_ONLY = {"_push_card", "tell", "_send_digest", "_outbox_notify"}
REPLY_TO_INBOUND = {"answer_and_send", "greet_and_send", "media_prompt_and_send", "_ensure_disclosure", "_daily_limit_gate", "futa_request", "opt_out_request", "futa_confirm", "_decide_and_send"}
IN_FLIGHT_REPLY = {"_do_auto_send", "_do_holding_notice", "_outbox_sweep"}
PROBE = {"send_probe"}
ALL = REVIEWER_ONLY | REPLY_TO_INBOUND | IN_FLIGHT_REPLY | PROBE
SENDERS = {"_send_once", "send_with_retry", "deliver_pending_notice", "deliver_greeting", "deliver_daily_limit_notice"}


def sending_functions(source):
    """{enclosing function name} for every call to a sender, at any depth. PURE. The wrapper functions themselves (`_send_once`, `_send_once_bridge`, ...) are excluded."""
    tree = ast.parse(source)
    spans = [(n.lineno, n.end_lineno, n.name) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
            passed = [m.id for arg in list(n.args) + [k.value for k in n.keywords] for m in ast.walk(arg) if isinstance(m, ast.Name)]      # also a sender hidden inside `(a if c else _send_once)`
            if name in SENDERS or any(p in ("_send_once",) for p in passed):
                enc = [s for s in spans if s[0] <= n.lineno <= s[1]]
                if enc:
                    out.add(min(enc, key=lambda s: s[1] - s[0])[2])
    return out - {"_send_once", "_send_once_bridge", "_send_once_wappfly", "_check_sink"}


def test_every_sending_function_is_classified():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    found = sending_functions(src)
    assert found == ALL, ("unclassified sender(s): %s; classified but gone: %s" % (sorted(found - ALL), sorted(ALL - found)))


def test_the_classes_do_not_overlap():
    classes = [REVIEWER_ONLY, REPLY_TO_INBOUND, IN_FLIGHT_REPLY, PROBE]
    assert sum(len(c) for c in classes) == len(ALL)


def test_the_reviewer_only_senders_address_the_roster_not_a_participant():
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in {"_push_card", "_send_digest", "_outbox_notify"}:
            body = ast.get_source_segment(src, n) or ""
            assert "review" in body.lower() or "roster" in body.lower() or "numbers" in body.lower(), n.name
            assert 'cur["sender"]' not in body and 'existing["sender"]' not in body and "item[\"sender\"]" not in body, f"{n.name} must not address the participant"


def test_no_function_reads_the_blocklist_to_decide_an_inbound_reply():
    """The blocklist is outbound-only (tests/test_restart_truth.py pins that); the senders above never consult it."""
    src = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in ALL - {"opt_out_request"}:
            seg = ast.get_source_segment(src, n) or ""
            assert "INVITE_BLOCKLIST" not in seg, n.name


def test_the_scanner_is_not_inert():
    bad = "async def remind_participants(h):\n    await _send_once(h, 'reminder')\n"
    assert sending_functions(bad) == {"remind_participants"} and "remind_participants" not in ALL
    assert sending_functions("def helper():\n    return 1\n") == set()
