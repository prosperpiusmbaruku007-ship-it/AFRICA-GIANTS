"""2026-12-02 (founder, B): the OUTBOX. Founding specimen: live 2026-12-01 12:38 EAT, a reviewer-approved answer hit the per-recipient send ceiling (20 an hour; the test phone had been sent 20 messages in 8 minutes),
was recorded as a failed send, and NEVER reached the participant. (The founder believed the bridge had flapped; the stored send error was 'send ceiling reached (recipient): refused' and the bridge showed
disconnects_24h 0.) A transient failure is now queued and retried through the SAME ceilings, bounded, with an idempotency key, and the reviewer is told 'sent after retry' or a final failure.
The sweep is exercised for real (module loaded, stores replaced by fakes), not asserted by grepping its source."""
import asyncio
import importlib.util
import os

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_hs = importlib.util.spec_from_file_location("hc_outbox", os.path.join(_ROOT, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_hs)
_hs.loader.exec_module(hc)
_ms = importlib.util.spec_from_file_location("mw_outbox", os.path.join(_ROOT, "chike-whatsapp", "modal_whatsapp.py"))
mw = importlib.util.module_from_spec(_ms)
_ms.loader.exec_module(mw)

T0 = 1_000_000.0
CEIL = "send ceiling reached (recipient): refused"


# --- classification --------------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("detail,cls", [
    (CEIL, "ceiling"), ("send ceiling reached (global): refused", "ceiling"), ("send ceiling ledger unavailable: refused (fail-closed)", "ceiling"),
    ("bridge not connected (close)", "unreachable"), ("bridge unreachable: ConnectError", "unreachable"), ("bridge HTTP 503: x", "unreachable"), ("bridge HTTP 502: x", "unreachable"),
    ("PENDING_RECEIPT: id=ABC status=sent", "ambiguous"), ("PENDING_RECEIPT: no response from the bridge (ReadTimeout)", "ambiguous"),
    ("bridge rejected the send token", "permanent"), ("bridge HTTP 400: bad_json", "permanent"), ("something odd", "permanent"), (None, None), ("", None),
])
def test_failure_classes(detail, cls):
    assert hc.classify_send_failure(detail) == cls
    assert hc.send_failure_retryable(detail) is (cls in ("ceiling", "unreachable"))


def test_an_ambiguous_send_is_never_retryable_because_a_resend_could_duplicate():
    e = hc.outbox_entry("k", "review", "255700000001", "jibu", T0, "x")
    assert hc.outbox_after_failure(e, T0, "PENDING_RECEIPT: id=1 status=sent") is None
    assert hc.outbox_after_failure(e, T0, "bridge rejected the send token") is None


# --- the state machine -------------------------------------------------------------------------------------------------------------------------------

def test_state_transitions():
    e = hc.outbox_entry("k", "review", "n", "t", T0, CEIL)
    assert hc.outbox_state(e, T0) == "wait" and hc.outbox_state(e, T0 + 61) == "due"
    e2 = hc.outbox_after_failure(e, T0 + 61, CEIL)
    assert e2["attempts"] == 1 and e2["next_try"] > T0 + 61 + 100, "backed off"
    # the budget
    cur = e
    for i in range(hc.OUTBOX_MAX_ATTEMPTS):
        cur = hc.outbox_after_failure(cur, T0 + i, CEIL)
    assert hc.outbox_state(cur, T0 + 10 ** 6 // 100) in ("exhausted", "expired")
    assert hc.outbox_state(e, T0 + hc.OUTBOX_MAX_AGE_S + 10) == "expired"
    # an attempt that started and never reported
    inflight = {**e, "inflight_ts": T0}
    assert hc.outbox_state(inflight, T0 + 10) == "wait"
    assert hc.outbox_state(inflight, T0 + hc.OUTBOX_INFLIGHT_STALE_S + 1) == "ambiguous", "never resend an attempt whose outcome is unknown"
    assert hc.outbox_state(None, T0) == "expired" and hc.outbox_state("junk", T0) == "expired"


def test_backoff_is_bounded_and_increasing():
    gaps = list(hc.OUTBOX_BACKOFF_S)
    assert gaps == sorted(gaps) and gaps[0] >= 60 and gaps[-1] <= 3600
    assert hc.OUTBOX_MAX_AGE_S <= 2 * 3600


# --- the real sweep against fake stores ---------------------------------------------------------------------------------------------------------------

class FakeDict(dict):
    def put(self, k, v, skip_if_exists=False):
        if skip_if_exists and k in self:
            return False
        self[k] = v
        return True


def _run(c):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(c)
    finally:
        loop.close()


class Env:
    def __init__(self, monkeypatch, results):
        self.sent, self.alerts = [], []
        self.results = list(results)
        mw.OUTBOX, mw.REVIEW_QUEUE = FakeDict(), FakeDict()
        monkeypatch.setattr(mw, "_core", lambda: hc)                  # the container imports it as chike_whatsapp.handler_core; here it is the same real module
        monkeypatch.setattr(mw, "_send_once", self.send_once)
        monkeypatch.setattr(mw, "_ceiling_alert", self.alert)
        monkeypatch.setattr(mw, "_settings", lambda: type("S", (), {"roster": []})())

    async def send_once(self, to, text):
        self.sent.append((to, text))
        return self.results.pop(0) if self.results else (True, None)

    async def alert(self, kind, detail, label="X"):
        self.alerts.append((kind, label))

    def queue(self, rid="rid1", detail=CEIL, now=T0):
        mw.REVIEW_QUEUE[rid] = {"review_id": rid, "status": "sent", "send_ok": False, "send_error": detail}
        e = hc.outbox_entry(rid, "review", "255700000001", "JIBU LILILOIDHINISHWA", now, detail, review_id=rid, sender_hash="h1", notify="255700000010")
        assert mw._outbox_put(e) is True
        return e


def _sweep(now, monkeypatch):
    import time
    monkeypatch.setattr(time, "time", lambda: now)
    return _run(mw._outbox_sweep())


def test_a_ceiling_failure_is_retried_later_and_delivered_then_the_reviewer_is_told(monkeypatch):
    env = Env(monkeypatch, [(True, None)])
    env.queue()
    assert _sweep(T0 + 10, monkeypatch)["sent"] == 0 and env.sent == [], "not due yet"
    out = _sweep(T0 + 70, monkeypatch)
    assert out["sent"] == 1
    assert env.sent[0] == ("255700000001", "JIBU LILILOIDHINISHWA"), "the SAME text, to the participant"
    assert env.sent[1] == ("255700000010", hc.OUTBOX_SENT_TEXT), "the deciding reviewer is told it went after a retry"
    assert "rid1" not in mw.OUTBOX
    it = mw.REVIEW_QUEUE["rid1"]
    assert it["send_ok"] is True and it["send_state"] == "delivered" and it["sent_after_retry"] is True


def test_a_still_refused_send_stays_queued_with_a_longer_wait_and_nothing_is_lost(monkeypatch):
    env = Env(monkeypatch, [(False, CEIL)])
    env.queue()
    out = _sweep(T0 + 70, monkeypatch)
    assert out["retried"] == 1 and "rid1" in mw.OUTBOX
    e = mw.OUTBOX["rid1"]
    assert e["attempts"] == 1 and e["next_try"] > T0 + 70 + 100 and e["inflight_ts"] is None
    assert len(env.sent) == 1, "one attempt, no reviewer notice yet"


def test_the_retry_budget_ends_in_a_final_failure_alert_and_the_entry_is_removed(monkeypatch):
    env = Env(monkeypatch, [(False, CEIL)] * 20)
    env.queue()
    now = T0
    for _ in range(30):
        now += 4000
        _sweep(now, monkeypatch)
        if "rid1" not in mw.OUTBOX:
            break
    assert "rid1" not in mw.OUTBOX
    assert ("outbox_final", "OUTBOX") in env.alerts, "a final failure fail-pings"
    assert env.sent[-1] == ("255700000010", hc.OUTBOX_FINAL_FAILURE_TEXT)
    assert mw.REVIEW_QUEUE["rid1"]["send_final_failure"] in ("exhausted", "expired")
    attempts = [s for s in env.sent if s[1] == "JIBU LILILOIDHINISHWA"]
    assert 1 <= len(attempts) <= hc.OUTBOX_MAX_ATTEMPTS, "bounded"


def test_a_permanent_failure_is_not_retried(monkeypatch):
    env = Env(monkeypatch, [(False, "bridge rejected the send token")])
    env.queue()
    out = _sweep(T0 + 70, monkeypatch)
    assert out["final"] == 1 and "rid1" not in mw.OUTBOX
    assert len([s for s in env.sent if s[1] == "JIBU LILILOIDHINISHWA"]) == 1


def test_an_ambiguous_result_is_never_resent(monkeypatch):
    env = Env(monkeypatch, [(False, "PENDING_RECEIPT: id=A status=sent")])
    env.queue()
    out = _sweep(T0 + 70, monkeypatch)
    assert out["final"] == 1 and "rid1" not in mw.OUTBOX
    assert env.sent[-1] == ("255700000010", hc.OUTBOX_AMBIGUOUS_TEXT)
    _sweep(T0 + 200, monkeypatch)
    assert len([s for s in env.sent if s[1] == "JIBU LILILOIDHINISHWA"]) == 1, "exactly one send of the answer, ever"


def test_a_crash_mid_send_leaves_an_inflight_entry_that_is_reported_not_resent(monkeypatch):
    env = Env(monkeypatch, [])
    e = env.queue()
    mw.OUTBOX["rid1"] = {**e, "inflight_ts": T0 + 70}               # the sweep died after marking inflight, before recording an outcome
    _sweep(T0 + 100, monkeypatch)
    assert env.sent == [] and "rid1" in mw.OUTBOX, "within the stale window it waits"
    _sweep(T0 + 70 + hc.OUTBOX_INFLIGHT_STALE_S + 5, monkeypatch)
    assert [s for s in env.sent if s[1] == "JIBU LILILOIDHINISHWA"] == [], "never resent: its outcome is unknown"
    assert env.sent[-1] == ("255700000010", hc.OUTBOX_AMBIGUOUS_TEXT) and "rid1" not in mw.OUTBOX


def test_idempotency_the_same_key_queues_once_and_a_claimed_attempt_proceeds_once(monkeypatch):
    env = Env(monkeypatch, [(True, None)])
    e = env.queue()
    assert mw._outbox_put(hc.outbox_entry("rid1", "review", "255700000001", "ANOTHER TEXT", T0, CEIL)) is True
    assert mw.OUTBOX["rid1"]["text"] == "JIBU LILILOIDHINISHWA", "a second enqueue of the same key is a no-op"
    mw.OUTBOX["claim:rid1:0"] = T0 + 69                              # another container already claimed this attempt
    _sweep(T0 + 70, monkeypatch)
    assert env.sent == [], "a claimed attempt is not taken twice"


def test_instant_entries_have_no_reviewer_to_notify_and_still_deliver(monkeypatch):
    env = Env(monkeypatch, [(True, None)])
    e = hc.outbox_entry("instant:abc", "instant", "255700000001", "SWALI", T0, CEIL, sender_hash="h1")
    mw._outbox_put(e)
    assert _sweep(T0 + 70, monkeypatch)["sent"] == 1
    assert env.sent == [("255700000001", "SWALI")], "no reviewer notice for an instant question"


# --- the wiring: a failed send IS queued, and FUTA reaches the store ---------------------------------------------------------------------------------

def test_decide_and_send_queues_a_retryable_failure_and_reports_it():
    import ast
    src = open(os.path.join(_ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    fn = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_decide_and_send")
    body = ast.get_source_segment(src, fn)
    assert "send_failure_retryable(send_error)" in body and "_outbox_put(" in body and '"queued"' in body


def test_the_sweep_runs_inside_the_existing_scheduled_function():
    import ast
    src = open(os.path.join(_ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    fn = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.AsyncFunctionDef) and n.name == "review_timeout_sweep")
    assert "_outbox_sweep()" in ast.get_source_segment(src, fn), "no new scheduled function: the workspace is at its limit"


def test_futa_deletes_queued_answers_and_ack_sessions():
    names = ("transcripts", "review", "pending_rows", "disclosures", "daily", "inflight", "autosend", "bridge_ledger", "futa_pending", "aliases", "ledger_index", "clarify_slots")
    stores = {n: FakeDict() for n in names}
    stores["outbox"] = FakeDict({"rid9": {"sender_hash": "a1b2c3d4e5f6", "to": "255700000001", "text": "jibu"}, "rid8": {"sender_hash": "ffffffffffff", "to": "255700000011", "text": "mwingine"}})
    stores["ack_sessions"] = FakeDict({"a1b2c3d4e5f6": T0, "ffffffffffff": T0})
    assert any(n == "outbox" for n, _ in hc.futa_residue(stores, ["a1b2c3d4e5f6"], "255700000001")), "positive control: the scan CAN find a queued answer"
    counts = hc.futa_purge(stores, ["a1b2c3d4e5f6"], "255700000001")
    assert counts["outbox"] == 1 and counts["ack_sessions"] == 1
    assert list(stores["outbox"]) == ["rid8"] and list(stores["ack_sessions"]) == ["ffffffffffff"]


def test_the_attempt_cap_ends_a_young_entry_independently_of_the_age_cap():
    """Found by the 2026-12-02 plants: removing the attempt cap went unnoticed because the age cap ended every test entry first. Here the entry is YOUNG and due: only the attempt count can stop it."""
    e = hc.outbox_entry("k", "review", "255700000001", "t", T0, CEIL)
    young_due = {**e, "attempts": hc.OUTBOX_MAX_ATTEMPTS, "next_try": T0}
    assert hc.outbox_state(young_due, T0 + 120) == "exhausted"
    assert hc.outbox_state({**e, "attempts": hc.OUTBOX_MAX_ATTEMPTS - 1, "next_try": T0}, T0 + 120) == "due", "one attempt left is still due"
