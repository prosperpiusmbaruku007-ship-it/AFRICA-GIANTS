"""THE INBOUND INVARIANT (founder, 2026-12-02): every inbound message from a participant ends in EXACTLY ONE outcome -- a reply (a spawned handler), a held item, or a deliberate no-reply that is LOGGED
and stored as a ROW with its reason. Never silence.

Found live: "ndiyo" at 17:33 EAT got nothing. Cause: the BRIDGE (one fetch, no retry; tests/test_bridge_forward.py). The audit that followed found this side's own silent exits and a confirmation-word
question the founder asked outright: is a confirmation word with NO pending flow swallowed by the FUTA logic? These tests answer it by RUNNING the real `webhook` body (compiled from modal_whatsapp.py;
the module itself imports modal and is not imported) with fake I/O, over every shape of message, with and without a live deletion request.
Planted on a throwaway copy by scratch/plants_inbound_invariant.py."""
import ast
import asyncio
import importlib.util
import os

import pytest

_here = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("hc_inbound_inv", os.path.join(_here, "..", "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)
MW = os.path.join(_here, "..", "chike-whatsapp", "modal_whatsapp.py")
_TREE = ast.parse(open(MW, encoding="utf-8").read())

SENDER = "255700000001@s.whatsapp.net"
ROSTER = (("255700000002", "Reviewer"),)


def payload(text, mid="MSG1", sender=SENDER, quoted=None):
    m = {"key": {"remoteJid": sender, "fromMe": False, "id": mid}, "conversation": text}
    if quoted:
        m["quotedId"] = quoted
    return {"event": "messages.received", "data": {"messages": m}}


# ---------------------------------------------------------------- the pure dispatch function ----------------------------------------------------------------

CONFIRM_WORDS = ["ndio", "NDIO", "ndiyo", "Ndiyo", "NDIYO", "ndio.", "Ndiyo!", " ndiyo "]
OTHER_WORDS = ["hapana", "Hapana", "sawa", "SAWA", "ok", "poa", "asante", "6", "800000", "kwa nini?", "na NSSF je?"]


@pytest.mark.parametrize("word", CONFIRM_WORDS)
def test_a_confirmation_word_confirms_ONLY_with_a_live_deletion_request(word):
    parsed = hc.parse_webhook(payload(word))
    assert hc.futa_confirm_word(word)
    assert hc.inbound_branch(parsed, "none", True) == "futa_confirm"
    assert hc.inbound_branch(parsed, "none", False) == "answer", "a confirmation word with NO pending flow must fall through to normal handling"


@pytest.mark.parametrize("word", OTHER_WORDS)
@pytest.mark.parametrize("pending", [True, False])
def test_no_other_word_ever_reaches_the_deletion_confirmation(word, pending):
    parsed = hc.parse_webhook(payload(word))
    assert not hc.futa_confirm_word(word)
    assert hc.inbound_branch(parsed, "none", pending) == ("greeting" if word.lower() in hc.GREETINGS else "answer")


@pytest.mark.parametrize("word,kind", [("FUTA", "futa"), ("futa", "futa"), ("ACHA", "opt_out"), ("STOP", "opt_out"), ("habari", "greeting"), ("Habari", "greeting")])
def test_the_command_words_keep_their_branches_regardless_of_a_pending_request(word, kind):
    parsed = hc.parse_webhook(payload(word))
    assert parsed["kind"] == kind
    for pending in (True, False):
        assert hc.inbound_branch(parsed, "none", pending) == kind


def test_a_reviewer_class_wins_over_everything_else():
    parsed = hc.parse_webhook(payload("ndiyo"))
    assert hc.inbound_branch(parsed, "review", True) == "review_reply"
    assert hc.inbound_branch(parsed, "drop", True) == "dropped_not_roster"


def test_EVERY_message_shape_maps_to_a_branch_with_a_declared_outcome_class_never_to_nothing():
    classes = {"reply", "reply_or_held", "consumed_by_review", "logged_no_reply"}
    assert set(hc.INBOUND_OUTCOME.values()) <= classes and all(hc.INBOUND_OUTCOME.values())
    seen = set()
    for text in CONFIRM_WORDS + OTHER_WORDS + ["FUTA", "ACHA", "STOP", "habari", "TUMA"]:
        for rc in ("none", "review", "drop"):
            for pending in (True, False):
                b = hc.inbound_branch(hc.parse_webhook(payload(text)), rc, pending)
                assert b in hc.INBOUND_OUTCOME, (text, rc, pending, b)
                seen.add(b)
    for kind in ("voice", "sticker", "image", "document", "video"):          # an UNCAPTIONED media message (2026-12-07)
        for rc in ("none", "review", "drop"):
            m = {"key": {"remoteJid": SENDER, "fromMe": False, "id": "M"}, "conversation": "", "mediaKind": kind}
            b = hc.inbound_branch(hc.parse_webhook({"event": "messages.received", "data": {"messages": m}}), rc, False)
            assert b in hc.INBOUND_OUTCOME, (kind, rc, b)
            seen.add(b)
    assert seen == set(hc.INBOUND_OUTCOME), "every declared branch is reachable, and no branch is reachable that is not declared"


def test_the_delivery_carries_the_whatsapp_message_id_and_the_seen_key_uses_it():
    p = hc.parse_webhook(payload("habari", mid="3EB0ABC123"))
    assert p["message_id"] == "3EB0ABC123" and hc.inbound_seen_key(p) == "in:3EB0ABC123"
    no_id = {"event": "messages.received", "data": {"messages": {"key": {"remoteJid": SENDER, "fromMe": False}, "conversation": "habari"}}}
    assert "message_id" not in hc.parse_webhook(no_id) and hc.inbound_seen_key(hc.parse_webhook(no_id)) is None
    assert hc.inbound_seen_key(None) is None and hc.inbound_seen_key({"message_id": "  "}) is None


# ------------------------------------------------------------ the REAL webhook body, run over every message shape ------------------------------------------------------------

class _Spawner:
    def __init__(self, name, log, boom=False):
        self.name, self.log, self.boom = name, log, boom

    def spawn(self, *a, **k):
        if self.boom:
            raise RuntimeError("spawn failed")
        self.log.append((self.name, a, k))


class _SeenDict:
    def __init__(self, broken=False):
        self.d, self.broken = {}, broken

    def put(self, k, v, skip_if_exists=False):
        if self.broken:
            raise RuntimeError("dict down")
        if skip_if_exists and k in self.d:
            return False
        self.d[k] = v
        return True

    def pop(self, k, default=None):
        return self.d.pop(k, default)


def make_webhook(*, pending=False, env=None, boom_answer=False, seen=None, known_cards=(), roster=ROSTER):
    fn = next(n for n in _TREE.body if isinstance(n, ast.FunctionDef) and n.name == "webhook")
    fn.decorator_list = []
    spawns, rows = [], []
    ns = {
        "os": type("O", (), {"environ": dict(env or {})}),
        "_core": lambda: hc,
        "_settings": lambda: type("S", (), {"roster": roster})(),
        "BUILD": "test", "_fp": lambda t: "fp",
        "_write_row": lambda r: rows.append(r),
        "REVIEW_PUSHES": type("D", (), {"get": staticmethod(lambda k: ({"x": 1} if k in known_cards else None))})(),
        "_record_alias": lambda *a, **k: None,
        "_futa_is_pending": lambda sender: pending,
        "INBOUND_SEEN": seen if seen is not None else _SeenDict(),
        "greet_and_send": _Spawner("greet", spawns), "futa_request": _Spawner("futa_request", spawns), "opt_out_request": _Spawner("opt_out", spawns),
        "futa_confirm": _Spawner("futa_confirm", spawns), "review_reply_and_act": _Spawner("review", spawns), "answer_and_send": _Spawner("answer", spawns, boom=boom_answer),
    }
    exec(compile(ast.Module([fn], []), MW, "exec"), ns)
    return ns["webhook"], spawns, rows, ns


def outcomes(spawns, rows):
    return len(spawns) + len(rows)


@pytest.mark.parametrize("pending", [True, False])
@pytest.mark.parametrize("text", CONFIRM_WORDS + OTHER_WORDS + ["FUTA", "ACHA", "STOP", "habari", "Habari"])
def test_the_real_webhook_gives_every_message_EXACTLY_ONE_outcome(text, pending):
    wh, spawns, rows, _ = make_webhook(pending=pending)
    out = wh(payload(text, mid="U1"))
    assert out == {"status": "ok"}
    assert outcomes(spawns, rows) == 1, f"{text!r} pending={pending}: spawns={[s[0] for s in spawns]} rows={len(rows)}"


@pytest.mark.parametrize("word", ["ndio", "NDIO", "ndiyo", "Ndiyo"])
def test_ndiyo_with_nothing_pending_goes_to_normal_handling_not_to_the_deletion(word):
    """the founder's question, answered by running the real dispatch"""
    wh, spawns, rows, _ = make_webhook(pending=False)
    wh(payload(word, mid="N1"))
    assert [s[0] for s in spawns] == ["answer"] and spawns[0][1][1] == word and not rows


@pytest.mark.parametrize("word", ["ndio", "NDIO", "ndiyo"])
def test_the_same_word_with_a_live_request_still_deletes_FUTA_is_not_broken(word):
    wh, spawns, rows, _ = make_webhook(pending=True)
    wh(payload(word, mid="N2"))
    assert [s[0] for s in spawns] == ["futa_confirm"] and spawns[0][2]["text"] == word and not rows


@pytest.mark.parametrize("word", ["hapana", "sawa", "ok", "poa"])
def test_hapana_and_sawa_with_a_live_request_do_not_delete_and_are_answered(word):
    wh, spawns, rows, _ = make_webhook(pending=True)
    wh(payload(word, mid="N3"))
    assert [s[0] for s in spawns] == ["answer"] and not rows


def test_a_duplicate_delivery_is_a_deliberate_no_op_with_a_row_and_a_status():
    seen = _SeenDict()
    wh, spawns, rows, _ = make_webhook(seen=seen)
    assert wh(payload("PAYE ya 800000?", mid="D1")) == {"status": "ok"}
    assert wh(payload("PAYE ya 800000?", mid="D1")) == {"status": "duplicate"}
    assert [s[0] for s in spawns] == ["answer"], "ONE answer, not two"
    assert len(rows) == 1 and rows[0]["reject_reason"] == "duplicate"


def test_a_different_message_id_is_not_a_duplicate():
    wh, spawns, rows, _ = make_webhook()
    wh(payload("habari", mid="A")), wh(payload("habari", mid="B"))
    assert len(spawns) == 2 and not rows


def test_a_delivery_with_no_id_is_processed_once_as_before():
    wh, spawns, rows, _ = make_webhook()
    body = payload("PAYE?")
    del body["data"]["messages"]["key"]["id"]
    assert wh(body) == {"status": "ok"} and [s[0] for s in spawns] == ["answer"]


def test_an_unreadable_dedupe_store_does_not_lose_the_message():
    wh, spawns, rows, _ = make_webhook(seen=_SeenDict(broken=True))
    assert wh(payload("PAYE?", mid="X1")) == {"status": "ok"} and [s[0] for s in spawns] == ["answer"]


def test_a_failure_after_the_claim_RELEASES_it_so_the_bridges_retry_is_processed_and_leaves_a_row():
    seen = _SeenDict()
    wh, spawns, rows, ns = make_webhook(seen=seen, boom_answer=True)
    assert wh(payload("PAYE?", mid="E1")) == {"status": "error"}
    assert "in:E1" not in seen.d, "the claim must be released, or the retry would be dismissed as a duplicate and the message lost"
    assert len(rows) == 1 and rows[0]["reject_reason"] == "error", "an exception was print-only before: it must leave a row"
    ns["answer_and_send"].boom = False                                  # the retry, after the transient fault is gone
    assert wh(payload("PAYE?", mid="E1")) == {"status": "ok"} and [s[0] for s in spawns] == ["answer"]


def test_an_unparseable_delivery_is_ignored_WITH_a_row():
    wh, spawns, rows, _ = make_webhook()
    assert wh({"event": "something.else"}) == {"status": "ignored"}
    assert not spawns and len(rows) == 1 and rows[0]["reject_reason"] == "ignored"


def test_a_wrong_token_is_rejected_WITH_a_row():
    wh, spawns, rows, _ = make_webhook(env={"WEBHOOK_TOKEN": "secret-token"})
    assert wh(payload("habari"), token="nope") == {"status": "unauthorized"}
    assert not spawns and len(rows) == 1 and rows[0]["reject_reason"] == "unauthorized"
    assert wh(payload("habari", mid="OK1"), token="secret-token") == {"status": "ok"}


def test_a_non_roster_sender_quoting_a_card_is_dropped_WITH_a_row_not_only_a_log_line():
    wh, spawns, rows, _ = make_webhook(known_cards={"CARD1"})
    assert wh(payload("TUMA", mid="Q1", quoted="CARD1")) == {"status": "ignored"}
    assert not spawns and len(rows) == 1 and rows[0]["reject_reason"] == "dropped_not_roster"


def test_a_roster_reviewers_reply_is_consumed_by_the_review_path_not_answered_as_a_question():
    wh, spawns, rows, _ = make_webhook(known_cards={"CARD1"})
    assert wh(payload("TUMA", mid="R1", sender="255700000002@s.whatsapp.net", quoted="CARD1")) == {"status": "ok"}
    assert [s[0] for s in spawns] == ["review"] and not rows


# ---------------------------------------------------------------- futa_confirm's own exits: no silent return ----------------------------------------------------------------

def _futa_confirm_fn(*, pending_live, running):
    fn = next(n for n in _TREE.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "futa_confirm")
    fn.decorator_list = []
    spawns = []

    class Arch(dict):
        def put(self, k, v, skip_if_exists=False):
            return not running

        def get(self, k, default=None):
            return {"ts": __import__("time").time()} if running else default

    class AsyncSpawner:                                                  # futa_confirm is ASYNC: it must use `.spawn.aio` (Modal warns on the blocking form), so the fake offers ONLY that
        class spawn:
            @staticmethod
            async def aio(*a, **k):
                spawns.append(("answer", a, k))

    ns = {"_core": lambda: hc, "_settings": lambda: object(), "_futa_hashes": lambda s, l, st: ["h" * 12],
          "FUTA_PENDING": type("D", (), {"get": staticmethod(lambda k: ({"ts": __import__("time").time()} if pending_live else None))})(),
          "ARCHIVE_STATE": Arch(), "answer_and_send": AsyncSpawner()}
    exec(compile(ast.Module([fn], []), MW, "exec"), ns)
    return ns["futa_confirm"], spawns


def test_a_confirmation_that_expired_in_a_race_is_handled_as_an_ordinary_message_and_logged(capsys):
    f, spawns = _futa_confirm_fn(pending_live=False, running=False)
    out = asyncio.run(f("255700000001@s.whatsapp.net", None, "ndiyo"))
    assert out["status"] == "expired_handled_as_message"
    assert [s[0] for s in spawns] == ["answer"] and spawns[0][1][1] == "ndiyo", "the word must reach normal handling, not vanish"
    assert "expired" in capsys.readouterr().out


def test_a_second_confirmation_while_a_deletion_runs_is_a_deliberate_no_reply_WITH_a_logged_reason(capsys):
    f, spawns = _futa_confirm_fn(pending_live=True, running=True)
    out = asyncio.run(f("255700000001@s.whatsapp.net", None, "ndiyo"))
    assert out["status"] == "already_running" and not spawns
    log = capsys.readouterr().out
    assert "second confirmation" in log and "deliberately" in log, "the swallow is deliberate, so it must say why"


# ---------------------------------------------------------------- structure: no exit of the webhook is silent ----------------------------------------------------------------

def _webhook_fn():
    return next(n for n in _TREE.body if isinstance(n, ast.FunctionDef) and n.name == "webhook")


def test_every_non_dispatch_return_of_the_webhook_is_preceded_by_a_row_write():
    fn = _webhook_fn()
    silent = []

    def walk(stmts):
        wrote = False
        for s in stmts:
            if any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_write_row" for n in ast.walk(s)):
                wrote = True
            if isinstance(s, ast.Return) and isinstance(s.value, ast.Dict):
                status = next((v.value for k, v in zip(s.value.keys, s.value.values) if isinstance(k, ast.Constant) and k.value == "status" and isinstance(v, ast.Constant)), None)
                if status in ("unauthorized", "ignored", "duplicate", "error") and not wrote:
                    silent.append((status, s.lineno))
            for fld in ("body", "orelse", "finalbody"):
                sub = getattr(s, fld, None)
                if isinstance(sub, list) and sub and isinstance(sub[0], ast.stmt):
                    walk(sub)
            for h in getattr(s, "handlers", []) or []:
                walk(h.body)
    walk(fn.body)
    assert not silent, f"webhook exits with no row written: {silent}"


def test_the_webhook_dispatches_through_the_pure_function_not_a_private_if_chain():
    calls = [n for n in ast.walk(_webhook_fn()) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "inbound_branch"]
    assert calls, "the webhook must use core.inbound_branch (the function the tests enumerate)"
    chains = [n for n in ast.walk(_webhook_fn()) if isinstance(n, ast.Compare) and isinstance(n.left, ast.Subscript) and getattr(getattr(n.left, "slice", None), "value", None) == "kind"]
    assert not chains, "the webhook still branches on parsed['kind'] itself: that chain is not covered by the enumeration"
