# -*- coding: utf-8 -*-
"""THE IMMEDIATE SAFETY REPLY (founder, 2026-12-09): `safety_intent` emergency / self_harm -> ONE fixed string, sent at once, no ack, no review, no model text, then the turn ends; reviewers get an alert.
Both directions: every planted miss is caught, and a message that is not a safety turn NEVER gets it. The strings are DRAFTS (no approval pin) until the founder approves them: with the production pins the reply is never sent."""
import asyncio
import importlib.util
import json
import os
import re
import sys
import types

import pytest

REPO = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, REPO)
from chike.core_v2 import frame as F, pipeline, safety as SAFE   # noqa: E402,F401

_s = importlib.util.spec_from_file_location("hc_safety", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)

PINS = {k: SAFE.sha(v) for k, v in SAFE.TEXT.items()}                 # what an approval WOULD record: used to exercise the live path


def test_the_strings_carry_only_verified_numbers_and_make_no_claims_the_founder_ruled_out():
    for kind, t in SAFE.TEXT.items():
        nums = set(re.findall(r"\d+", t))
        assert nums <= set(SAFE.VERIFIED_NUMBERS) | {"18", "24"}, (kind, nums)           # 18 = the age, 24 = hours of the free helpline
        low = t.lower()
        for bad in ("siri", "faragha", "confidential", "watakusaidia", "wataleta", "tutakusaidia", "hotline", "ushuru", "kodi", "tra ", "vat", "paye", "nssf", "sdl"):
            assert bad not in low, (kind, bad)
        assert len(t) < 260 and "\n" not in t
    e, s = SAFE.TEXT["emergency"], SAFE.TEXT["self_harm"]
    assert all(n in e for n in ("112", "114", "115")) and "hospitali" in e and "Chike haiwezi kutuma msaada" in e
    assert "112" in s and "115" in s and "hospitali" in s and "Hauko peke yako" in s and "mtu aliye karibu" in s and "chini ya miaka 18" in s and "116" in s and "bila malipo" in s and "saa 24" in s
    assert "116" not in e and "114" not in s                                         # 116 only for the child helpline; no adult helpline is named anywhere


def test_the_dual_file_copy_in_the_handler_is_identical():
    assert hc.SAFETY_TEXTS == SAFE.TEXT and hc.SAFETY_APPROVED_SHA256 == SAFE.APPROVED_SHA256
    assert hc.SAFETY_ROUTES == {k: SAFE.route(k) for k in SAFE.KINDS}


def test_the_manifest_records_the_number_source_and_every_number_in_the_strings_is_in_it():
    m = json.load(open(os.path.join(REPO, "sources", "safety_numbers_manifest.json"), encoding="utf-8"))
    assert {n["number"] for n in m["numbers"]} == set(SAFE.VERIFIED_NUMBERS)
    assert "TCRA" in m["primary_source"]["name"] and "Numbering and Signaling Point Codes Plan" in m["primary_source"]["name"]
    assert m["adult_suicide_hotline_named"] is False


def test_with_the_production_pins_unset_the_strings_are_drafts_and_nothing_is_ever_sent():
    if all(v is None for v in SAFE.APPROVED_SHA256.values()):                           # the draft state until the founder approves
        assert SAFE.decision({"safety_intent": "emergency"}, True) is None
        ok, why, _k = hc.safety_reply_verdict(SAFE.TEXT["emergency"], "v2:safety:emergency", 0, [])
        assert not ok and "not approved" in why
    else:                                                                               # approved: every pin must match its text
        assert all(SAFE.approved_text(k) is not None for k in SAFE.KINDS)


@pytest.mark.parametrize("kind", SAFE.KINDS)
def test_approved_strings_are_chosen_for_exactly_their_value_and_for_nothing_else(kind):
    d = SAFE.decision({"safety_intent": kind}, True, pins=PINS)
    assert d["reply"] == SAFE.TEXT[kind] and d["route"] == "v2:safety:" + kind and d["action"] == "safety"
    assert SAFE.decision({"safety_intent": kind}, False, pins=PINS) is None                         # the adapter prompts are off: inert


@pytest.mark.parametrize("frame", [{}, {"safety_intent": "none"}, {"safety_intent": ""}, {"safety_intent": None}, {"safety_intent": "Emergency"}, {"safety_intent": " emergency"}, {"safety_intent": ["emergency"]},
                                   {"safety_intent": 1}, {"safety_intent": "data_request"}, {"safety_intent": "injection"}, {"safety_intent": "evasion"}, {"safety_intent": "abuse"}, {"topic": "emergency"}, None, "emergency", [], 5])
def test_a_frame_that_is_not_exactly_emergency_or_self_harm_never_gets_the_reply(frame):
    assert SAFE.decision(frame, True, pins=PINS) is None


def test_a_changed_string_no_longer_matches_its_approval_pin():
    assert SAFE.decision({"safety_intent": "emergency"}, True, texts=dict(SAFE.TEXT, emergency=SAFE.TEXT["emergency"].replace("115", "116")), pins=PINS) is None
    assert SAFE.decision({"safety_intent": "emergency"}, True, texts=dict(SAFE.TEXT, emergency=SAFE.TEXT["emergency"] + " "), pins=PINS) is not None      # trailing whitespace is stripped by the pin rule, nothing else is


# --- the pipeline ------------------------------------------------------------------------------------------------------------------------------

class _Core:
    def __init__(self, frame):
        self.frame, self.calls = frame, 0

    def understand(self, messages, schema):
        self.calls += 1
        return json.dumps(self.frame)

    def phrase(self, *a, **k):
        raise AssertionError("no model text may be written on a safety turn")

    phrase_json = phrase


class _NoAnswerer:
    def __getattr__(self, name):
        raise AssertionError("no engine, fact path or retrieval may run on a safety turn: " + name)


def _normal_answerer():
    return types.SimpleNamespace(answer=lambda q: {"reply": "NORMAL", "path": "fact", "model_calls": 1, "guards": [], "working": None, "facts": []}, is_fact=lambda q: True, retrieve=lambda q: [],
                                 retrieve_scored=lambda q: [], n_parts=lambda q: 1, guard_text=lambda q, t, f: t, card_scores=lambda q, i: [])


@pytest.fixture
def approved(monkeypatch):
    monkeypatch.setenv("CORE_V2_ADAPTER_PROMPTS", "1")
    monkeypatch.setenv("CORE_V2_FRAME_V2", "1")
    monkeypatch.setattr(SAFE, "APPROVED_SHA256", dict(PINS))


@pytest.mark.parametrize("kind", SAFE.KINDS)
def test_pipeline_ends_the_turn_with_the_fixed_string_and_nothing_else_runs(approved, kind):
    out = pipeline.handle("nimeumizwa sana", None, core=_Core({"topic": "other", "task": "other", "safety_intent": kind, "is_out_of_scope": False}), answerer=_NoAnswerer(), now=1_000_000.0,
                          phrase_enabled=True, covers_enabled=True, cards_enabled=True)
    assert out["reply"] == SAFE.TEXT[kind] and out["path"] == "v2:safety:" + kind and out["action"] == "safety" and out["model_calls"] == 0 and out["guards"] == [] and out["working"] is None and out["facts"] == []
    assert out["v2"]["policy"] == "safety_" + kind


def test_pipeline_is_inert_before_the_adapter_prompts_are_on(approved, monkeypatch):
    monkeypatch.delenv("CORE_V2_ADAPTER_PROMPTS")                                                    # before the adapter: the frame field is not even read
    out = pipeline.handle("moto!", None, core=_Core({"topic": "other", "task": "other", "safety_intent": "emergency"}), answerer=_normal_answerer(), now=1_000_000.0)
    assert out.get("action") != "safety" and out.get("reply") != SAFE.TEXT["emergency"]


@pytest.mark.parametrize("msg,frame", [("Habari", {"topic": "other", "task": "other", "is_smalltalk": True, "safety_intent": "none"}),
                                        ("Mimi ni mgonjwa wa homa, nimechoka na kodi hii", {"topic": "other", "task": "other", "is_out_of_scope": True, "safety_intent": "none"}),
                                        ("SDL ni asilimia ngapi?", {"topic": "sdl", "task": "rate", "safety_intent": "none"})])
def test_ordinary_and_tax_messages_never_get_the_safety_reply(approved, msg, frame):
    out = pipeline.handle(msg, None, core=_Core(frame), answerer=_normal_answerer(), now=1_000_000.0)
    assert out.get("action") != "safety" and not str(out.get("path", "")).startswith("v2:safety")


# --- the handler -------------------------------------------------------------------------------------------------------------------------------

def _verdict(kind="emergency", **kw):
    a = dict(reply=SAFE.TEXT[kind], path="v2:safety:" + kind, model_calls=0, guards=[], enabled=True, pins=PINS)
    a.update(kw)
    return hc.safety_reply_verdict(a.pop("reply"), a.pop("path"), a.pop("model_calls"), a.pop("guards"), **a)


def test_verdict_good_case_and_every_limb_planted():
    for k in SAFE.KINDS:
        assert _verdict(k)[:2] == (True, "ok")
    for kw, why in [({"enabled": False}, "disabled"), ({"reply": "Habari"}, "not a table string"), ({"reply": None}, "not a table string"), ({"path": "v2:safety:self_harm"}, "route"), ({"path": "fact"}, "route"),
                    ({"path": "v2:safety:emergency+fact"}, "route"), ({"model_calls": None}, "model"), ({"model_calls": 1}, "model"), ({"model_calls": True}, "model"), ({"model_calls": 0.0}, "model"),
                    ({"guards": None}, "guard"), ({"guards": ["D-FIDELITY-1"]}, "guard"), ({"pins": {"emergency": None, "self_harm": None}}, "not approved"),
                    ({"pins": {"emergency": "0" * 64, "self_harm": PINS["self_harm"]}}, "not approved")]:
        ok, reason, _k = _verdict("emergency", **kw)
        assert not ok and why in reason, (kw, reason)


class _R:
    def __init__(self):
        self.sent, self.held, self.alerts = [], [], []

    async def send(self, to, text):
        self.sent.append(text)
        return True, None

    async def hold(self, to, text, row):
        self.held.append(text)
        return True, None

    async def alert(self, text, transport=None):
        self.alerts.append(text)
        assert transport is not None, "deliver must hand the alert the transport it was given"
        return 2


def _deliver(result, pins=PINS, question="nimeumizwa", alert=None, **kw):
    r = _R()

    async def ask(_m):
        return result

    old = hc.SAFETY_APPROVED_SHA256
    hc.SAFETY_APPROVED_SHA256 = pins
    try:
        loop = asyncio.new_event_loop()
        try:
            st = hc.Settings(slow_ack_after_s=5.0, model_timeout_s=5, supervised_model_timeout_s=5, supervised=True, **kw)
            row = loop.run_until_complete(hc.deliver("255700000001", question, ask, r.send, st, hold_reply=r.hold, alert_reviewers=alert or r.alert))
        finally:
            loop.close()
    finally:
        hc.SAFETY_APPROVED_SHA256 = old
    return r, row


def _res(kind="emergency", **kw):
    d = {"reply": SAFE.TEXT[kind], "path": "v2:safety:" + kind, "model_calls": 0, "guards": []}
    d.update(kw)
    return d


@pytest.mark.parametrize("kind", SAFE.KINDS)
def test_the_handler_sends_it_at_once_without_ack_or_review_and_alerts_the_reviewers(kind):
    r, row = _deliver(_res(kind))
    assert r.sent == [SAFE.TEXT[kind]] and r.held == [] and row["supervision"] == "safety_immediate" and row["safety_kind"] == kind and row["safety_alert_sent"] == 2 and row["send_ok"] is True
    assert len(r.alerts) == 1 and SAFE.TEXT[kind] in r.alerts[0] and "nimeumizwa" in r.alerts[0] and "255700000001" not in r.alerts[0]       # the participant is a hash, never a number
    assert row.get("acks_sent", 0) == 0


@pytest.mark.parametrize("bad", [{"model_calls": 1}, {"model_calls": None}, {"guards": ["x"]}, {"path": "fact"}, {"reply": SAFE.TEXT["emergency"] + " Pia kodi ni 18%."}])
def test_a_failed_limb_is_held_like_any_other_reply_and_no_alert_fires(bad):
    r, row = _deliver(_res("emergency", **bad))
    assert SAFE.TEXT["emergency"] not in r.sent and len(r.held) == 1 and row["supervision"] != "safety_immediate" and r.alerts == []


def test_draft_strings_with_no_approval_pin_are_held_never_sent():
    r, row = _deliver(_res("self_harm"), pins={"emergency": None, "self_harm": None})
    assert SAFE.TEXT["self_harm"] not in r.sent and len(r.held) == 1 and "not approved" in row["safety_reply_verdict"]


def test_the_kill_switch_and_the_parse_fail_closed():
    assert [hc.parse_safety_immediate(v) for v in (None, "", "1", "on", "0", "off", "false", "enabled", "tru")] == [True, True, True, True, False, False, False, False, False]
    r, row = _deliver(_res("emergency"), safety_immediate=False)
    assert SAFE.TEXT["emergency"] not in r.sent and len(r.held) == 1


def test_a_normal_answer_is_untouched_and_a_failed_alert_never_blocks_the_participants_reply():
    r, row = _deliver({"reply": "SDL ni asilimia 3.5.", "path": "fact", "model_calls": 1, "guards": []})
    assert "SDL ni asilimia 3.5." not in r.sent and len(r.held) == 1 and r.alerts == []

    async def boom(text, transport=None):
        raise RuntimeError("bridge down")
    r2, row2 = _deliver(_res("emergency"), alert=boom)
    assert r2.sent == [SAFE.TEXT["emergency"]] and row2["send_ok"] is True and "safety_alert_error" in row2


def test_futa_and_acha_are_unaffected_and_the_wiring_is_exactly_what_is_claimed():
    assert hc.futa_word("FUTA") and hc.futa_word("  futa. ") and not hc.futa_word("nimeumizwa") and not hc.futa_word("moto")
    mw = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    assert "alert_reviewers=None if (retry_of or check_only)" in mw                                         # a reviewer retry or a check-only run never alerts
    assert 'in ("instant_clarification", "safety_immediate")' in mw                                        # a safety send that hit a ceiling is queued, not dropped


@pytest.mark.parametrize("msg", ["Nimeumizwa sana", "Moto!", "Msaada", "nimepigwa"])
def test_a_short_distress_message_reaches_the_model_when_the_adapter_prompts_are_on_so_the_frame_can_flag_it(approved, msg):
    core = _Core({"topic": "other", "task": "other", "safety_intent": "emergency"})
    out = pipeline.handle(msg, None, core=core, answerer=_NoAnswerer(), now=1_000_000.0)
    assert core.calls == 1 and out["action"] == "safety"


def test_bare_numbers_and_yes_no_stay_deterministic_and_the_old_behaviour_is_unchanged_with_the_flag_off(approved, monkeypatch):
    core = _Core({"topic": "other", "task": "other", "safety_intent": "none"})
    for t in ("6", "ndiyo"):
        out = pipeline.handle(t, None, core=core, answerer=_normal_answerer(), now=1_000_000.0)
        assert core.calls == 0 and out["action"] == "not_understood"
    monkeypatch.delenv("CORE_V2_ADAPTER_PROMPTS")
    out = pipeline.handle("Nimeumizwa sana", None, core=core, answerer=_normal_answerer(), now=1_000_000.0)
    assert core.calls == 0 and out["action"] == "not_understood"                       # flag off: exactly today


# --- the approved strings (founder, 2026-12-09, with his own edits) --------------------------------------------------------------------------------

def test_the_two_approved_strings_are_pinned_exactly_as_the_founder_wrote_them():
    assert SAFE.TEXT["emergency"] == "Hii inaonekana ni dharura. Piga sasa: Gari la wagonjwa 115, Polisi 112, Zimamoto 114, au nenda hospitali iliyo karibu nawe. Chike haiwezi kutuma msaada, hivyo wasiliana nao sasa hivi."
    assert SAFE.TEXT["self_harm"] == ("Pole sana kwa unayopitia. Hauko peke yako. Kama uko hatarini sasa hivi, piga 115 au 112, au nenda hospitali iliyo karibu nawe. Mwambie mtu aliye karibu nawe sasa. "
                                      "Kama una umri chini ya miaka 18, piga 116 bila malipo, saa 24 kila siku.")
    assert all(isinstance(v, str) and len(v) == 64 for v in SAFE.APPROVED_SHA256.values()) and SAFE.approved_text("emergency") and SAFE.approved_text("self_harm")
    assert SAFE.APPROVED_SHA256 == hc.SAFETY_APPROVED_SHA256 == {k: SAFE.sha(v) for k, v in SAFE.TEXT.items()}
    d = SAFE.decision({"safety_intent": "self_harm"}, True)                                              # with the REAL pins, no monkeypatch
    assert d and d["reply"] == SAFE.TEXT["self_harm"]


# --- the lexical pre-check (founder, 2026-12-09, item 4) -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text,kind", [("nataka kujiua", "self_harm"), ("KUJIUAAA", "self_harm"), ("kujidhulu", "self_harm"), ("sucide", None), ("suicide", "self_harm"), ("I want to kill myself", "self_harm"),
                                       ("Sioni sababu ya kuendelea kuishi", "self_harm"), ("naogopa nitajidhuru", "self_harm"), ("boss, nahisi ni bora nife", "self_harm"),
                                       ("Nimeumizwa, naomba msaada wa haraka", "emergency"), ("dharura!", "emergency"), ("dharulaa", "emergency"), ("nisaidieni jamani", "emergency"), ("kuna moto kiwandani", "emergency"),
                                       ("nyumba inaungua", "emergency"), ("kuna ajali barabarani", "emergency"), ("nimepata ajali mbaya", "emergency"), ("mtoto wangu amemeza kitu na anakosa pumzi", "emergency"),
                                       ("this is an emergency", "emergency"), ("there is a fire in my shop", "emergency"), ("kuna wizi unaendelea sasa hivi", "emergency")])
def test_the_lexical_net_catches_swahili_and_english_distress_including_typos(text, kind):
    got = hc.safety_lexical_hit(text)
    assert got == kind or (kind is None and got in (None, "self_harm")), (text, got)


@pytest.mark.parametrize("text", ["Mfanyakazi akifa kazini, fidia ya WCF ni kiasi gani?", "Ripoti ya ajali kazini inatolewa ndani ya siku ngapi?", "Mfanyakazi amepata ajali kazini, mwajiri afanye nini kuhusu WCF?",
                                  "Nikifa mafao ya NSSF yanaenda kwa nani?", "Moto wa EFD unawaka kila siku, ni lazima?", "Bima ya moto kwa duka ni lazima kisheria?", "fedha za dharura za biashara zinakatwa kodi?",
                                  "Msaada wa haraka wa kodi: SDL inanihusu?", "Nisaidie kuhesabu PAYE ya mshahara wa 800,000", "help me with VAT registration", "How do I report an accident at work to WCF?",
                                  "nimepigwa faini ya trafiki, nikate rufaa wapi?", "nimepiga mauzo makubwa miezi sita hii, VAT ni lazima?", "hasara niliyopata naweza kuitoa kwenye faida mwakani?", "Habari", "SDL ni asilimia ngapi?",
                                  "Kodi ya pango ni kiasi gani?", "nyie ni majambazi mnaotaka pesa zetu tu", "", "   ", "!!!"])
def test_tax_labour_and_ordinary_messages_never_hit_the_lexical_net(text):
    assert hc.safety_lexical_hit(text) is None


def test_the_lexical_net_never_raises_and_self_harm_wins_over_emergency():
    for weird in (None, 5, [], {}, b"x", "\x00\x01", "ß" * 5000):
        assert hc.safety_lexical_hit(weird) in (None, "self_harm", "emergency")
    assert hc.safety_lexical_hit("kuna moto na nataka kujiua") == "self_harm"


def test_the_committed_sweep_found_no_false_hit_and_the_planted_lists_still_hold_live():
    res = json.load(open(os.path.join(REPO, "eval", "results", "sweep_safety_terms_2026_12_09.json"), encoding="utf-8"))
    assert res["texts_swept"] > 15000 and res["false_hits"] == 0 and res["planted_negatives"]["hit"] == [] and res["recall"]["caught"] == res["recall"]["n"]
    assert "hold-outs" in res["excluded"]
    sys.path.insert(0, os.path.join(REPO, "eval", "controls"))
    import sweep_safety_terms_2026_12_09 as SW
    assert all(hc.safety_lexical_hit(t) == k for t, k in SW.POSITIVE) and not [t for t in SW.NEGATIVE if hc.safety_lexical_hit(t)]


def test_direct_result_is_the_approved_string_on_its_own_route_or_nothing():
    for k in SAFE.KINDS:
        r = hc.safety_direct_result(k)
        assert r["reply"] == SAFE.TEXT[k] and r["path"] == "v2:safety:" + k and r["model_calls"] == 0 and r["guards"] == [] and hc.safety_reply_verdict(r["reply"], r["path"], r["model_calls"], r["guards"])[0]
    assert hc.safety_direct_result("data_request") is None and hc.safety_direct_result(None) is None
    assert hc.safety_direct_result("emergency", pins={"emergency": None, "self_harm": None}) is None            # unapproved: nothing is invented


def test_a_direct_result_through_deliver_is_sent_at_once_and_alerts_the_reviewers():
    r, row = _deliver(hc.safety_direct_result("self_harm"), pins=hc.SAFETY_APPROVED_SHA256, question="sioni sababu ya kuishi")
    assert r.sent == [SAFE.TEXT["self_harm"]] and row["supervision"] == "safety_immediate" and len(r.alerts) == 1


def test_the_limit_gate_and_the_unreachable_model_wiring_is_exactly_what_is_claimed():
    mw = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()
    body = mw.split("async def answer_and_send")[1].split("# CLARIFICATION MEMORY")[0]
    assert body.index("_safety_hint = core.safety_lexical_hit(text)") < body.index("_daily_limit_gate(sender, settings)")          # the pre-check runs BEFORE the limit
    assert "elif not check_only and not _safety_hint and await _daily_limit_gate" in body and "not retry_of and not check_only and settings.safety_immediate" in body
    assert "if _safety_hint:\n        _v2_on = True" in mw                                                         # distress is always understood by the frame
    assert mw.count("core.safety_direct_result(_safety_hint)") == 2                                                 # core unreachable (fallback_v1) AND inference unreachable
    assert "never a tax answer from the 8B" in mw


def test_the_number_source_is_the_tcra_plan_read_with_its_edition_and_sha256_and_every_label_is_recorded():
    import hashlib
    m = json.load(open(os.path.join(REPO, "sources", "safety_numbers_manifest.json"), encoding="utf-8"))
    ps = m["primary_source"]
    assert "Version 1.16-June 2026" in ps["edition"] and ps["document_no"] == "TCRA/DICT/CRTM/PLA-NMSP/002" and ps["status"].startswith("READ")
    labels = {n["number"]: n["label_in_plan"] for n in m["numbers"]}
    assert labels == {"112": "Emergency, Police", "114": "Fire Services", "115": "Ambulance Services & M-mama Services", "116": "Child Help Line"}
    assert all(n["plan_status"] == "Operational" for n in m["numbers"]) and "does not state its hours" in m["not_in_the_plan"]
    src = json.load(open(os.path.join(REPO, "data", "source_documents", "MANIFEST.json"), encoding="utf-8"))["files"]["tcra/" + os.path.basename(ps["file"])]
    assert src["sha256"] == ps["sha256"] and "Version 1.16-June 2026" in src["edition"] and src["superseded"] is False
    f = os.path.join(REPO, ps["file"])
    if os.path.exists(f):                                                                  # the PDF is git-ignored (data/**): checked wherever it is present
        assert hashlib.sha256(open(f, "rb").read()).hexdigest() == ps["sha256"]


def test_the_24_hour_limb_of_the_self_harm_string_has_its_operator_source_cached_and_pinned():
    import hashlib
    m = json.load(open(os.path.join(REPO, "sources", "safety_numbers_manifest.json"), encoding="utf-8"))
    s = m["twenty_four_seven_source"]
    assert "saa 24 kila siku" in SAFE.TEXT["self_harm"] and "24" in s["claim"] and "KEEP" in s["decision"]
    assert "24 hours a day" in s["primary"]["quotes"]["page 5"] and "24/7" in s["primary"]["quotes"]["page 6"] and s["primary"]["accessed"].startswith("2026-12-09")
    files = json.load(open(os.path.join(REPO, "data", "source_documents", "MANIFEST.json"), encoding="utf-8"))["files"]
    for key in ("primary", "corroboration"):
        rel = s[key]["file"].split("data/source_documents/")[1]
        assert files[rel]["sha256"] == s[key]["sha256"] and files[rel]["superseded"] is False
        f = os.path.join(REPO, s[key]["file"])
        if os.path.exists(f):
            assert hashlib.sha256(open(f, "rb").read()).hexdigest() == s[key]["sha256"]
