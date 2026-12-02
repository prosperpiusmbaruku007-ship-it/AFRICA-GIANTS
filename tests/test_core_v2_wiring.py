"""CHIKE v2 wiring (CORE_V2, 2026-12-03): who is answered by v2 (an explicit allowlist of sender HASHES, fail closed), that the v2 conversation memory is deleted by FUTA, and that nothing can reach
`run_v2` except through that flag. Each limb is planted in scratch/plants_core_v2_wiring.py."""
import ast
import importlib.util
import os

import pytest

_ROOT = os.path.join(os.path.dirname(__file__), "..")
_p = os.path.join(_ROOT, "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_core_v2_wiring", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

H1, H2 = "a1b2c3d4e5f6", "0123456789ab"
MW = open(os.path.join(_ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()


# ---------------- the allowlist is explicit and fails closed ----------------

def test_nobody_is_on_v2_unless_listed():
    assert hc.parse_core_v2_senders(None) == frozenset()
    assert hc.parse_core_v2_senders("") == frozenset()
    assert hc.Settings().core_v2_senders == frozenset()
    assert hc.core_v2_enabled_for(H1, hc.Settings().core_v2_senders) is False


def test_only_well_formed_hashes_are_accepted_a_typo_can_only_shrink_the_set():
    got = hc.parse_core_v2_senders(f"{H1}, nonsense ; {H2.upper()} 255712345678 +255 abc")
    assert got == frozenset({H1, H2}), got
    assert hc.parse_core_v2_senders("255712345678") == frozenset(), "a phone number is never an allowlist entry"


@pytest.mark.parametrize("sender", [None, "", 0, 123, ["a"], "ffffffffffff"])
def test_enabled_for_fails_closed_on_anything_odd(sender):
    assert hc.core_v2_enabled_for(sender, frozenset({H1})) is False


def test_enabled_for_is_true_only_for_a_listed_hash():
    assert hc.core_v2_enabled_for(H1, frozenset({H1})) is True
    assert hc.core_v2_enabled_for(H2, frozenset({H1})) is False
    assert hc.core_v2_enabled_for(H1, None) is False


# ---------------- FUTA deletes the v2 memory ----------------

def _stores(extra):
    names = ("transcripts", "review", "pending_rows", "disclosures", "daily", "inflight", "autosend", "bridge_ledger", "futa_pending", "aliases", "ledger_index", "clarify_slots", "outbox", "ack_sessions")
    st = {n: {} for n in names}
    st.update(extra)
    return st


def test_futa_deletes_the_v2_session_of_that_sender_and_only_that_sender():
    session = {"v": 1, "turns": [["user", "nna wafanyakazi 6"]], "slots": {"employee_count": 6}}
    st = _stores({"core_sessions": {H1: session, H2: dict(session)}})
    assert [x for x in hc.futa_residue(st, [H1], "") if x[0] == "core_sessions"] == [("core_sessions", H1)], "the residue scan CAN see a v2 session"
    counts = hc.futa_purge(st, [H1], "")
    assert counts["core_sessions"] == 1 and H1 not in st["core_sessions"] and H2 in st["core_sessions"]
    assert hc.futa_residue(st, [H1], "") == []


def test_futa_purge_reports_the_core_sessions_counter_even_with_no_store():
    st = _stores({})
    assert hc.futa_purge(st, [H1], "")["core_sessions"] == 0


def test_the_handler_registers_the_v2_store_with_futa():
    tree = ast.parse(MW)
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_futa_stores")
    assert '"core_sessions": CORE_SESSIONS' in ast.get_source_segment(MW, fn)


# ---------------- nothing reaches run_v2 except through the flag ----------------

def _answer_and_send():
    tree = ast.parse(MW)
    return next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "answer_and_send")


def test_run_v2_is_called_only_inside_an_if_on_the_flag():
    fn = _answer_and_send()
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Attribute) and n.attr == "run_v2"]
    assert len(calls) == 1, "exactly one call site for run_v2"
    guarded = False
    for node in ast.walk(fn):
        if isinstance(node, ast.If) and isinstance(node.test, ast.Name) and node.test.id == "_v2_on":
            if any(c in list(ast.walk(node)) for c in calls):
                guarded = True
    assert guarded, "run_v2 must sit inside `if _v2_on:`"


def test_the_flag_excludes_a_reviewer_retry_and_is_computed_from_the_allowlist_failing_closed():
    seg = ast.get_source_segment(MW, _answer_and_send())
    assert "(not retry_of) and core.core_v2_enabled_for(_sh, settings.core_v2_senders)" in seg
    assert "_v2_on = False" in seg, "an exception while computing the flag falls back to v1"


def test_a_core_failure_falls_back_to_v1_in_the_handler():
    seg = ast.get_source_segment(MW, _answer_and_send())
    assert 'out.get("fallback_v1")' in seg and "ChikeModel().run.remote.aio(message)" in seg


def test_v1_clarification_memory_is_bypassed_for_a_v2_sender_both_ways():
    seg = ast.get_source_segment(MW, _answer_and_send())
    assert "if not retry_of and not _v2_on:" in seg, "the v1 slot READ is skipped for a v2 sender"
    assert "if not retry_of and not _v2_on and not row.get(\"fallback\")" in seg, "the v1 slot WRITE is skipped for a v2 sender"


def test_the_review_item_carries_the_frame_only_when_v2_produced_one():
    assert 'if captured.get("frame") is not None:' in MW and 'item["frame"] = captured.get("frame")' in MW


def test_the_transcript_row_records_what_v2_did_without_text_or_figures():
    seg = ast.get_source_segment(MW, _answer_and_send())
    assert 'row["core_v2"] = {"on": _v2_on' in seg
    row_line = [ln for ln in seg.splitlines() if 'row["core_v2"]' in ln][0]
    assert "reply" not in row_line and "slots" not in row_line
