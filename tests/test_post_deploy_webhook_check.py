"""The end-to-end webhook check (founder, 2026-12-04; R45): its verdict function, payload shape, and the no-number rule. Planted by scratch/plants_webhook_check.py."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "chike-whatsapp"))
import post_deploy_webhook_check as W  # noqa: E402
import handler_core  # noqa: E402

HEAD = "abc1234"


def good(q, reply="Hapana. SDL haihusiki: una wafanyakazi 9 (chini ya 10).", core=HEAD):
    sb = {"whatsapp": HEAD, "inference": HEAD}
    if core:
        sb["core"] = core
    return {"question": q, "answer_path": "engine:sdl", "reply": reply, "core_v2": {"on": True, "phrase_on": True, "covers_gate": True, "served_by": sb}}


def pair():
    return good(W.Q1), good(W.Q2, reply="Ndiyo. Una wafanyakazi 10 (10 au zaidi), hivyo SDL inatozwa.", core=None)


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


def test_the_follow_up_must_apply_ten():
    a, b = pair()
    b["reply"] = "Hapana. SDL haihusiki: una wafanyakazi 9."
    assert any("wafanyakazi 10" in x for x in W.verdict(a, b, HEAD))


def test_the_payload_is_what_the_handler_parses_and_carries_the_message_id():
    p = handler_core.parse_webhook(W.payload("255700000000@s.whatsapp.net", W.Q1, "CHK1"))
    assert p and p["kind"] == "question" and p["text"] == W.Q1 and p["message_id"] == "CHK1" and p["sender"].endswith("@s.whatsapp.net")


def test_sender_normalisation_rejects_garbage_and_accepts_a_jid():
    assert W.sender_jid("") is None and W.sender_jid("12") is None and W.sender_jid(None) is None
    assert W.sender_jid("+255 700 000 000") == "255700000000@s.whatsapp.net"
    assert W.sender_jid("255700000000@lid") == "255700000000@s.whatsapp.net"


def test_the_script_holds_no_phone_number_or_token_and_artifact_rows_hold_no_sender():
    src = open(os.path.join(ROOT, "scripts", "post_deploy_webhook_check.py"), encoding="utf-8").read()
    assert not re.search(r"\d{9,}", src), "no number in the script"
    row = {"question": "q", "sender_tail": "5913", "sender_hash": "x", "sender_domain": "y", "reply": "r", "core_v2": {}}
    s = W.scrub(row)
    assert not {"sender_tail", "sender_hash", "sender_domain"} & set(s)


def test_without_the_env_it_is_NOT_RUN_exit_2_never_a_pass(monkeypatch):
    monkeypatch.delenv("CHIKE_WEBHOOK_TOKEN", raising=False)
    monkeypatch.delenv("CHIKE_TEST_SENDER", raising=False)
    assert W.main() == 2
