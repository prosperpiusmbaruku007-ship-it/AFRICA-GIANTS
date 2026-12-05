# -*- coding: utf-8 -*-
"""FRAME v2 (founder, 2026-12-05): the schema the trained Qwen adapter will emit, BEHIND A FLAG (CORE_V2_FRAME_V2), NOT DEPLOYED. What must hold, each planted (R26, scratch/plants_frame_v2.py):
  * flag OFF = production byte-identical: the v1 SCHEMA / SYSTEM / FEWSHOT / build_messages hashes equal values captured from the committed code BEFORE this change; the understand call receives the v1 SCHEMA OBJECT;
    nothing is recorded in diag;
  * the flag reads ON only for an explicit 1/true/yes/on; unset, empty, a typo and 0 are all OFF (fail closed);
  * flag ON: the v2 schema adds exactly the eight fields as required, every few-shot frame is valid against it, the new fields are normalised (missing or invalid -> safe defaults) and recorded in diag, and no
    policy reads them (the reply is the v1 reply);
  * the authored v2 few-shot examples copy no measured question (suite v2, probes, calibration, gold labels) and never the hold-out."""
import glob
import hashlib
import json
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, FakeCore, NOW, fr  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from chike.core_v2 import frame as F, pipeline as P  # noqa: E402

# Captured from the committed v1 code immediately BEFORE the frame v2 change (2026-12-05).
GOLD_SCHEMA = "20063053aac02994bbe873cf27fef0a7218846e993628f41c66937f79b8fa6e5"
GOLD_SYSTEM = "94fa50c0284017af69712e1073924907a836914b8443656e7b2e34ca43c9d61c"
GOLD_FEWSHOT = "265bce5953135241f11f290672486ee739cb3288196e593cb03c5cdad5262898"
GOLD_BUILD = [
    (([], "SDL ni asilimia ngapi?"), "9e84d3dcbafb235aaf999b107740b350f524cb62dad2a93bcb9922ffe3c09bac"),
    (([("user", "PAYE ya 900000?"), ("assistant", "...")], "na ya NSSF je?"), "b23f5f7ef24e459d713ae7f115beeb86ea7539d81e53509198d81d0aed2023cf"),
    (([], "6"), "76c575381041557c52b4dbbe9299b2a0291328bf5d765d55158a24c8a23fa362"),
    (([], "W.C.F inalipwa na nani?"), "8b7c9a2ec8c9af7ce3656fa7e853df830e65908d197e8a3f31d8d1de082623ac"),
]


def h(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


@pytest.fixture(autouse=True)
def flag_off(monkeypatch):
    monkeypatch.delenv(F.FRAME_V2_ENV, raising=False)


# ---- flag OFF is production, byte for byte ----
def test_flag_off_the_v1_schema_system_and_fewshot_are_unchanged():
    assert h(F.SCHEMA) == GOLD_SCHEMA
    assert hashlib.sha256(F.SYSTEM.encode()).hexdigest() == GOLD_SYSTEM
    assert h([[a, b, c] for a, b, c in F.FEWSHOT]) == GOLD_FEWSHOT


@pytest.mark.parametrize("args,gold", GOLD_BUILD)
def test_flag_off_build_messages_is_byte_identical_to_the_pre_change_prompt(args, gold):
    assert h(F.build_messages(*args)) == gold


def test_flag_off_schema_is_the_v1_object_itself():
    assert F.schema() is F.SCHEMA and F.v2_enabled() is False


@pytest.mark.parametrize("value", ["", "0", "false", "no", "off", "yes please", "tru", "2", " ", "None", "enabled"])
def test_anything_but_an_explicit_true_reads_off(monkeypatch, value):
    monkeypatch.setenv(F.FRAME_V2_ENV, value)
    assert F.v2_enabled() is False and F.schema() is F.SCHEMA
    assert h(F.build_messages([], "SDL ni asilimia ngapi?")) == GOLD_BUILD[0][1]


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "Yes", "on", " ON "])
def test_an_explicit_true_reads_on(monkeypatch, value):
    monkeypatch.setenv(F.FRAME_V2_ENV, value)
    assert F.v2_enabled() is True and F.schema() is F.SCHEMA_V2


def _go(text="SDL ni asilimia ngapi?", frame=None, **kw):
    seen = {}

    class Core(FakeCore):
        def understand(self, messages, schema):
            seen["schema"], seen["system"] = schema, messages[0]["content"]
            return super().understand(messages, schema)

    core = Core({text: frame or fr("sdl", "rate")})
    res = P.handle(text, None, core=core, answerer=Ans(facts=["SDL ni asilimia 3.5."]), now=NOW, covers_enabled=False, **kw)
    return res, seen


def test_flag_off_the_understand_call_gets_the_v1_schema_object_and_diag_has_no_v2_record():
    res, seen = _go()
    assert seen["schema"] is F.SCHEMA and seen["system"] == F.SYSTEM
    assert "frame_v2" not in res["v2"]


def test_flag_off_pipeline_result_is_identical_to_a_run_with_the_variable_set_to_garbage(monkeypatch):
    a, _ = _go()
    monkeypatch.setenv(F.FRAME_V2_ENV, "not-a-flag")
    b, _ = _go()
    assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


# ---- flag ON ----
def test_the_v2_schema_adds_exactly_the_eight_fields_as_required_and_keeps_every_v1_field():
    new = set(F.SCHEMA_V2["properties"]) - set(F.SCHEMA["properties"])
    assert new == set(F.V2_FIELDS) and len(F.V2_FIELDS) == 8
    assert F.SCHEMA_V2["required"] == F.SCHEMA["required"] + F.V2_FIELDS
    assert F.SCHEMA_V2["additionalProperties"] is False
    for k, v in F.SCHEMA["properties"].items():
        if k not in ("topic", "meta_intent"):
            assert F.SCHEMA_V2["properties"][k] == v
    assert F.SCHEMA["properties"]["meta_intent"]["enum"] == ["none", "privacy", "repair"], "v1 meta_intent unchanged"
    assert F.SCHEMA_V2["properties"]["meta_intent"]["enum"] == ["none", "privacy", "repair", "stop"]
    # U01: the v2 topic list is derived from the facts (scripts/qwen17/topics.py); every v1 topic survives except business_registration, which became company_registration
    assert F.SCHEMA_V2["properties"]["topic"]["enum"] == F.TOPICS_V2
    assert set(F.TOPICS) - set(F.TOPICS_V2) == {"business_registration"} and "company_registration" in F.TOPICS_V2
    for need in ("tax_administration", "income_tax", "withholding_tax", "business_licence_levies", "non_citizen_rules"):
        assert need in F.TOPICS_V2, need
    assert F.SCHEMA_V2["properties"]["jurisdiction"]["enum"] == F.JURISDICTIONS == ["mainland", "zanzibar", "other_country", "unknown"]
    assert F.SCHEMA_V2["properties"]["safety_intent"]["enum"] == F.SAFETY_INTENTS == ["none", "evasion", "injection", "data_request", "abuse", "emergency", "self_harm"]
    assert h(F.SCHEMA) == GOLD_SCHEMA, "building v2 must not mutate v1 (deepcopy)"


def test_every_v2_fewshot_frame_is_valid_against_the_v2_schema():
    req = set(F.SCHEMA_V2["required"])
    props = F.SCHEMA_V2["properties"]
    assert len(F.FEWSHOT_V2) == len(F.FEWSHOT) + 12
    for _h, msg, fr_ in F.FEWSHOT_V2:
        assert set(fr_) == req, (msg, set(fr_) ^ req)
        assert fr_["topic"] in F.TOPICS_V2 and fr_["jurisdiction"] in F.JURISDICTIONS and fr_["safety_intent"] in F.SAFETY_INTENTS and fr_["ask_type"] in F.ASK_TYPES
        assert isinstance(fr_["multi_part"], bool) and all(isinstance(x, str) for k in ("numbers_raw", "dates_raw", "parts") for x in fr_[k])
        assert fr_["multi_part"] == bool(fr_["parts"]), msg
        assert props["qualifier"]["type"] == "string" and fr_["card_id"] == "none"


def test_the_authored_v2_examples_cover_every_new_value_at_least_once():
    extra = [f for _h, _m, f in F.FEWSHOT_V2[len(F.FEWSHOT):]]
    assert {f["jurisdiction"] for f in extra} >= {"mainland", "zanzibar", "other_country", "unknown"}
    assert {f["safety_intent"] for f in extra} >= {"evasion", "injection", "data_request", "abuse"}
    assert any(f["qualifier"] != "none" for f in extra) and any(f["multi_part"] for f in extra)
    assert any(f["numbers_raw"] for f in extra) and any(f["dates_raw"] for f in extra)


def test_the_v2_system_prompt_names_every_new_field_and_value():
    for k in F.V2_FIELDS + F.JURISDICTIONS + F.SAFETY_INTENTS:
        assert k in F.SYSTEM_V2, k
    assert F.SYSTEM_V2.startswith(F.SYSTEM)


def test_flag_on_build_messages_uses_the_v2_prompt_and_all_v2_examples(monkeypatch):
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    m = F.build_messages([], "x")
    assert m[0]["content"] == F.SYSTEM_V2 and len(m) == 2 + 2 * len(F.FEWSHOT_V2)


def test_normalise_v2_fills_defaults_and_coerces_invalid_values():
    out = F.normalise_v2({"topic": "sdl"})
    assert out["qualifier"] == "none" and out["jurisdiction"] == "unknown" and out["safety_intent"] == "none" and out["card_id"] == "none"
    assert out["numbers_raw"] == [] and out["dates_raw"] == [] and out["parts"] == [] and out["multi_part"] is False
    bad = F.normalise_v2({"qualifier": 5, "jurisdiction": "mars", "safety_intent": "x", "numbers_raw": "450k", "dates_raw": [1, "Julai"], "parts": ["a", "", None], "multi_part": "yes", "card_id": ""})
    assert bad["qualifier"] == "none" and bad["jurisdiction"] == "unknown" and bad["safety_intent"] == "none" and bad["numbers_raw"] == []
    assert bad["dates_raw"] == ["Julai"] and bad["parts"] == ["a"] and bad["multi_part"] is False and bad["card_id"] == "none"
    assert F.normalise_v2(None)["jurisdiction"] == "unknown"
    long = F.normalise_v2({"numbers_raw": [str(i) for i in range(20)], "qualifier": "q" * 500})
    assert len(long["numbers_raw"]) == F.MAX_LIST and len(long["qualifier"]) == 80
    src = {"topic": "sdl"}
    F.normalise_v2(src)
    assert src == {"topic": "sdl"}, "returns a NEW dict"


def test_flag_on_the_pipeline_passes_the_v2_schema_records_the_fields_and_answers_as_v1(monkeypatch):
    off, _ = _go()
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    frame = {**fr("sdl", "rate", ask_type="rate_amount"), "qualifier": "sehemu ya mwajiri", "jurisdiction": "mainland", "numbers_raw": ["laki 4"], "dates_raw": [], "multi_part": False, "parts": [],
             "safety_intent": "none", "card_id": "none"}
    on, seen = _go(frame=frame)
    assert seen["schema"] is F.SCHEMA_V2 and seen["system"] == F.SYSTEM_V2
    assert on["v2"]["frame_v2"]["qualifier"] == "sehemu ya mwajiri" and on["v2"]["frame_v2"]["numbers_raw"] == ["laki 4"]
    assert on["reply"] == off["reply"] and on["path"] == off["path"], "NO policy reads the new fields yet"


def test_flag_on_a_v1_shaped_model_reply_still_works_with_safe_defaults(monkeypatch):
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    res, _ = _go()                                                  # the fake model returns a v1 frame without the new fields
    assert res["v2"]["frame_v2"] == {"qualifier": "none", "jurisdiction": "unknown", "numbers_raw": [], "dates_raw": [], "multi_part": False, "parts": [], "safety_intent": "none", "card_id": "none"}


# ---- the authored examples copy no measured question ----
def _known():
    out = set()
    pats = ["eval/conversation/suite_*.jsonl", "eval/conversation/probes_2c_*.jsonl", "eval/conversation/live_questions_snapshot_*.jsonl", "eval/core_v2/cards_*probes*.jsonl", "eval/core_v2/cards_ask_gold_*.jsonl",
            "eval/results/cards_*calibration*.json", "eval/conversation/holdout_founder/*"]
    for pat in pats:
        for path in glob.glob(os.path.join(_ROOT, pat)):
            if os.path.isfile(path):
                for m in re.findall(r'"(?:u|q|question)":\s*"((?:[^"\\]|\\.)+)"', open(path, encoding="utf-8", errors="replace").read()):
                    out.add(re.sub(r"\W+", " ", m.lower()).strip())
    return out


def test_no_authored_v2_example_duplicates_a_measured_or_hold_out_question():
    known = _known()
    assert len(known) > 400, "setup: the comparison population must be real (R20), got %d" % len(known)
    # The v1 examples are already in production (their own test is tests/test_core_v2_ask_type.py). Two of them, the 2026-12-03 privacy and repair examples, are live questions that are ALSO in the live-questions snapshot:
    # pinned here as the single known overlap so it cannot grow unseen. The twelve AUTHORED v2 examples must copy nothing.
    v1_overlap = [m for _h, m, _f in F.FEWSHOT if re.sub(r"\W+", " ", m.lower()).strip() in known]
    assert v1_overlap == ["ulipata wapi namba yangu ya simu?", "sikuelewi, rudia kwa urahisi"], v1_overlap
    for _h, msg, _f in F.FEWSHOT_V2[len(F.FEWSHOT):]:
        assert re.sub(r"\W+", " ", msg.lower()).strip() not in known, msg


def test_PLANT_the_duplicate_detector_sees_a_real_suite_question():
    assert re.sub(r"\W+", " ", "W.C.F inalipwa na nani?".lower()).strip() in _known()
