"""The end-to-end webhook check (founder, 2026-12-04; R45). Pure verdict + payload + no-number rule, the CHECK-ONLY contract (is_check_only, discarded drafts, nothing sent), the phrase switch, and the wiring in
modal_whatsapp.py. Planted by scratch/plants_webhook_check.py."""
import ast
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "chike-whatsapp"))
import post_deploy_webhook_check as S  # noqa: E402
import webhook_check_core as W  # noqa: E402
import handler_core  # noqa: E402

HEAD = "abc1234"
WA = open(os.path.join(ROOT, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()


def good(q, reply="Hapana. SDL haihusiki: una wafanyakazi 9 (chini ya 10).", core=HEAD):
    sb = {"whatsapp": HEAD, "inference": HEAD}
    if core:
        sb["core"] = core
    return {"question": q, "answer_path": "engine:sdl", "reply": reply, "check_only": True, "supervision": "check_only_discarded", "rid": None,
            "core_v2": {"on": True, "phrase_on": False, "covers_gate": True, "served_by": sb}}


def pair():
    return good(W.Q1), good(W.Q2, reply="Ndiyo. Una wafanyakazi 11 (10 au zaidi), hivyo SDL inatozwa.", core=None)


# ---- verdict ----
def test_a_correct_pair_passes():
    assert W.verdict(*pair(), HEAD) == []


def test_the_two_phone_failures_fail():
    a, b = pair()
    a.update(answer_path="fact:v2:unsure", reply="Sina uhakika na hilo; thibitisha na TRA (tra.go.tz).")
    f = W.verdict(a, b, HEAD)
    assert any("answer_path" in x for x in f) and any("refusal" in x for x in f)


def test_a_stale_app_build_fails_naming_the_app():
    for app in ("whatsapp", "inference", "core"):
        a, b = pair()
        a["core_v2"]["served_by"][app] = "old0000"
        assert any(f"served_by.{app}" in x for x in W.verdict(a, b, HEAD)), app


def test_a_missing_stamp_or_flag_or_row_fails():
    a, b = pair()
    del a["core_v2"]["served_by"]["inference"]
    assert W.verdict(a, b, HEAD)
    a, b = pair()
    del a["core_v2"]["phrase_on"]
    assert any("flags not recorded" in x for x in W.verdict(a, b, HEAD))
    a, b = pair()
    assert any("no stored row" in x for x in W.verdict(None, b, HEAD))
    a, b = pair()
    a["core_v2"]["on"] = False
    assert any("not on v2" in x for x in W.verdict(a, b, HEAD))


def test_the_sender_must_run_the_first_cohort_config_phrase_off_covers_on():
    a, b = pair()
    a["core_v2"]["phrase_on"] = True
    assert any("phrase OFF" in x for x in W.verdict(a, b, HEAD))
    a, b = pair()
    b["core_v2"]["covers_gate"] = False
    assert any("covers ON" in x for x in W.verdict(a, b, HEAD))


def test_a_row_that_could_have_been_queued_or_sent_fails():
    a, b = pair()
    a["supervision"] = "held"
    assert any("check-only" in x for x in W.verdict(a, b, HEAD))
    a, b = pair()
    b["rid"] = "2026-12-04-abc"
    assert any("check-only" in x for x in W.verdict(a, b, HEAD))
    a, b = pair()
    a["check_only"] = False
    assert any("check-only" in x for x in W.verdict(a, b, HEAD))


def test_the_follow_up_must_apply_eleven():
    a, b = pair()
    b["reply"] = "Hapana. SDL haihusiki: una wafanyakazi 9."
    assert any("wafanyakazi 11" in x for x in W.verdict(a, b, HEAD))


def test_the_payload_is_what_the_handler_parses_and_carries_the_message_id():
    p = handler_core.parse_webhook(W.payload("255700000000@s.whatsapp.net", W.Q1, "CHECKONLY-1"))
    assert p and p["kind"] == "question" and p["text"] == W.Q1 and p["message_id"] == "CHECKONLY-1"


def test_there_is_exactly_one_number_normalizer_and_the_check_and_test_senders_agree_on_every_format():
    assert not hasattr(W, "sender_jid"), "the check has no normalizer of its own"
    salt = "s"
    for written in ("255700000001", "+255 700 000 001", "0700000001", "255700000001@s.whatsapp.net", "255700000001@lid", "0700 000 001:Prosper"):
        hashes, rejected = handler_core.parse_test_senders(written, salt)
        jid = handler_core.normalize_reviewer_number(written.partition(":")[0])
        assert rejected == 0 and jid == "255700000001@s.whatsapp.net", written
        assert handler_core.sender_ids(jid, salt)[0] in hashes, "the check's hash is the TEST_SENDERS hash for the same number written any way"
    assert handler_core.normalize_reviewer_number("") is None and handler_core.normalize_reviewer_number("12") is None and handler_core.normalize_reviewer_number(None) is None


def test_the_diagnostic_never_contains_the_number():
    d = W.number_diag("255700000001@s.whatsapp.net", {"0001", "5913"})
    assert d == {"digits": 12, "starts_255": True, "last4_matches_a_test_sender_row": True}
    assert W.number_diag("255700000001@s.whatsapp.net", {"5913"})["last4_matches_a_test_sender_row"] is False
    assert W.number_diag("0700", set()) == {"digits": 4, "starts_255": False, "last4_matches_a_test_sender_row": False}
    assert "255700000001" not in repr(d) and "00000001" not in repr(d)
    assert W.number_diag(None, None)["digits"] == 0


def test_the_check_function_uses_the_shared_normalizer_not_its_own():
    src = WA
    assert "core.normalize_reviewer_number(os.environ.get(\"CHECK_TEST_SENDER\", \"\"))" in src and "W.sender_jid" not in src


def test_no_number_in_the_code_and_the_artifact_rows_carry_no_sender_field():
    for f in (os.path.join(ROOT, "scripts", "post_deploy_webhook_check.py"), os.path.join(ROOT, "chike-whatsapp", "webhook_check_core.py")):
        assert not re.search(r"\d{9,}", open(f, encoding="utf-8").read().replace("255700000000", "")), f
    s = W.scrub({"question": "q", "sender_tail": "1", "sender_hash": "x", "sender_domain": "y", "sender": "z", "reply": "r", "core_v2": {}})
    assert not {"sender_tail", "sender_hash", "sender_domain", "sender"} & set(s)


def test_the_client_never_reads_the_token_or_the_sender_locally():
    src = open(os.path.join(ROOT, "scripts", "post_deploy_webhook_check.py"), encoding="utf-8").read()
    assert "WEBHOOK_TOKEN" not in src.replace("WEBHOOK_TOKEN and", "") or "environ" not in src
    assert "os.environ" not in src and "CHECK_TEST_SENDER" in src
    assert S.exit_code({"verdict": "PASS"}) == 0 and S.exit_code({"verdict": "FAIL"}) == 1 and S.exit_code({"verdict": "NOT RUN"}) == 2 and S.exit_code(None) == 2


# ---- is_check_only: honoured ONLY for a declared test sender with the prefix ----
def test_check_only_needs_both_the_prefix_and_a_test_sender():
    p = {"message_id": "CHECKONLY-1"}
    assert handler_core.is_check_only(p, "h1", {"h1"}) is True
    assert handler_core.is_check_only(p, "h2", {"h1"}) is False, "a participant can never be check-only"
    assert handler_core.is_check_only({"message_id": "3EB0ABC"}, "h1", {"h1"}) is False
    assert handler_core.is_check_only({"message_id": "checkonly-1"}, "h1", {"h1"}) is False, "exact prefix"
    for bad in (None, {}, {"message_id": None}, {"message_id": 5}):
        assert handler_core.is_check_only(bad, "h1", {"h1"}) is False
    assert handler_core.is_check_only(p, "", {""}) is False and handler_core.is_check_only(p, "h1", None) is False and handler_core.is_check_only(p, "h1", ()) is False


# ---- the phrase switch ----
def test_the_phrase_switch_is_off_unless_explicitly_on():
    assert [handler_core.phrase_switch_on(v) for v in (None, "", " ", "0", "off", "garbage", "2")] == [False] * 7
    assert [handler_core.phrase_switch_on(v) for v in ("1", "true", " ON ", "Yes")] == [True] * 4


def test_the_handler_gates_the_phrase_step_on_the_switch():
    ms = [m for m in re.findall(r"^\s*_phrase_on = (.+?)\s+#", WA, re.M) if m != "False"]      # (the fail-closed `_phrase_on = False` in the except is not a gate)
    assert len(ms) == 2 and ms[0].startswith("bool(_v2_on and ") and ms[1] == 'bool(_phrase_on and core.phrase_switch_on(os.environ.get("CORE_V2_PHRASE_ENABLED")))', ms


# ---- wiring of the check-only mode: nothing sent, queued, pushed ----
def _fn(name):
    return next(n for n in ast.walk(ast.parse(WA)) if isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef)) and n.name == name)


def test_in_answer_and_send_the_real_transport_is_only_reachable_when_not_check_only():
    fn = _fn("answer_and_send")
    uses = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == "_send_once"]
    assert len(uses) == 1, "one reference to the real transport"
    ifexp = next(n for n in ast.walk(fn) if isinstance(n, ast.IfExp) and any(isinstance(x, ast.Name) and x.id == "_send_once" for x in ast.walk(n)))
    assert ast.unparse(ifexp.test) == "check_only" and ast.unparse(ifexp.body) == "_check_sink" and ast.unparse(ifexp.orelse) == "_send_once"


def test_in_answer_and_send_a_check_only_draft_is_discarded_never_held():
    src = ast.unparse(_fn("answer_and_send"))
    assert "hold_reply=_discard_check_draft if check_only else" in src or "hold_reply=(_discard_check_draft if check_only else" in src
    assert "_hold_for_review if settings.supervised else None" in src
    assert "not check_only" in src and "_sess_key = _sh + ('|check' if check_only else '')" in src
    assert "row['supervision'] = 'check_only_discarded'" in src and "row['check_only'] = True" in src


def test_the_discard_and_the_sink_cannot_send_or_store():
    fn = _fn("answer_and_send")
    for name in ("_check_sink", "_discard_check_draft"):
        inner = next(n for n in ast.walk(fn) if isinstance(n, ast.AsyncFunctionDef) and n.name == name)
        calls = {ast.unparse(c.func) for c in ast.walk(inner) if isinstance(c, ast.Call)}
        assert not calls, (name, calls)
        assert not any(isinstance(n, (ast.Subscript, ast.Attribute)) and "REVIEW_QUEUE" in ast.unparse(n) for n in ast.walk(inner))


def test_the_webhook_derives_check_only_from_the_message_id_and_the_test_list_and_fails_closed():
    fn = _fn("webhook")
    src = ast.unparse(fn)
    assert "core.is_check_only(parsed, core.sender_ids(parsed['sender'], _st.sender_salt)[0], _st.test_sender_hashes)" in src
    assert "check_only=_chk" in src
    assert src.count("_chk = False") == 2 and "_chk = True" not in src, "default False AND False again when the derivation raises"


def test_the_check_function_runs_in_modal_with_the_secrets_and_returns_no_sender():  # noqa: E501
    fn = _fn("post_deploy_check")
    src = ast.unparse(fn)
    assert "os.environ.get('WEBHOOK_TOKEN'" in src and "os.environ.get('CHECK_TEST_SENDER'" in src
    assert "print(" not in src, "nothing is printed from inside Modal: verdicts are returned"
    deco = [ast.unparse(d) for d in fn.decorator_list]
    assert any("secrets=SECRETS" in d for d in deco), deco
    assert "'verdict': 'NOT RUN'" in src


def test_a_check_only_run_never_writes_a_clarification_slot_for_the_sender():
    src = ast.unparse(_fn("answer_and_send"))
    assert "if _new_slot is not None and (not check_only):" in src or "if _new_slot is not None and not check_only:" in src
    puts = [n for n in ast.walk(_fn("answer_and_send")) if isinstance(n, ast.Call) and ast.unparse(n.func) == "CLARIFY_SLOTS.put"]
    assert len(puts) == 1


# ---- the sender fallback (founder, 2026-12-04) ----
H = {"secret": "h-secret", "drafted": "h-drafted", "other": "h-other"}
JIDS = {"secret@s.whatsapp.net": "h-secret", "drafted@s.whatsapp.net": "h-drafted", "other@s.whatsapp.net": "h-other", "lid-x@lid": "h-drafted"}
_hash = lambda j: JIDS.get(j, "h-none")    # noqa: E731


def test_the_secret_number_is_used_when_it_hashes_to_a_declared_test_sender():
    j, src = W.pick_check_sender("secret@s.whatsapp.net", {"h-secret"}, [{"sender": "drafted@s.whatsapp.net"}], _hash)
    assert (j, src) == ("secret@s.whatsapp.net", "secret")


def test_a_wrong_secret_number_falls_back_to_the_newest_draft_from_a_declared_test_sender():
    items = [{"sender": "other@s.whatsapp.net"}, {"sender": "drafted@s.whatsapp.net"}, {"sender": "secret@s.whatsapp.net"}]
    j, src = W.pick_check_sender("wrong@s.whatsapp.net", {"h-drafted"}, items, _hash)
    assert (j, src) == ("drafted@s.whatsapp.net", "latest_test_draft"), "newest first, and only a DECLARED test sender qualifies (other@ is skipped)"
    assert W.pick_check_sender(None, {"h-drafted"}, items, _hash)[1] == "latest_test_draft", "no secret number at all also falls back"


def test_a_participant_draft_is_never_picked():
    j, src = W.pick_check_sender(None, {"h-secret"}, [{"sender": "other@s.whatsapp.net"}], _hash)
    assert j is None and "no declared test sender" in src


def test_no_test_senders_declared_means_nothing_is_picked_even_with_drafts():
    j, src = W.pick_check_sender("secret@s.whatsapp.net", set(), [{"sender": "drafted@s.whatsapp.net"}], _hash)
    assert j is None and src == "no test sender is declared"
    assert W.pick_check_sender("secret@s.whatsapp.net", None, None, _hash)[0] is None


def test_malformed_items_are_skipped_not_fatal():
    items = [None, {}, {"sender": None}, {"sender": 5}, {"sender": ""}, {"sender": "drafted@s.whatsapp.net"}]
    assert W.pick_check_sender(None, {"h-drafted"}, items, _hash) == ("drafted@s.whatsapp.net", "latest_test_draft")


def test_the_function_returns_only_the_source_never_the_jid_and_only_the_token_is_required():
    fn = _fn("post_deploy_check")
    src = ast.unparse(fn)
    assert "if not token:" in src and "if not token or not jid" not in src, "CHECK_TEST_SENDER is optional now"
    assert "'sender_source': sender_source" in src
    ret = [n for n in ast.walk(fn) if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict)]
    for r in ret:
        keys = {k.value for k in r.value.keys if isinstance(k, ast.Constant)}
        assert "jid" not in keys and "sender" not in keys and "number" not in keys, keys
    assert "print(" not in src


def test_with_two_qualifying_drafts_the_NEWEST_one_wins():
    newest_first = [{"sender": "drafted@s.whatsapp.net"}, {"sender": "secret@s.whatsapp.net"}]
    assert W.pick_check_sender(None, {"h-drafted", "h-secret"}, newest_first, _hash)[0] == "drafted@s.whatsapp.net"
    assert W.pick_check_sender(None, {"h-drafted", "h-secret"}, list(reversed(newest_first)), _hash)[0] == "secret@s.whatsapp.net", "the order is the caller's: first qualifying item wins"
