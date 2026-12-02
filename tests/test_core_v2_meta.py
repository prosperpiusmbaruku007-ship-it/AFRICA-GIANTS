"""CHIKE v2 meta intents (founder, 2026-12-03): "where did you get my number?" and "I don't understand" are NOT tax questions. Each is ONE fixed model-free reply on its own v2 route; a message that also names
a supported topic is a question. The founder's hold-out wording is NOT used here (it is never used for development): these are authored variants. Planted in scratch/plants_core_v2.py."""
import importlib.util
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import FakeCore, NOW, fr, run  # noqa: E402

from chike import clarification as clar  # noqa: E402
from chike.core_v2 import frame as F, policy  # noqa: E402

_p = os.path.join(os.path.dirname(__file__), "..", "chike-whatsapp", "handler_core.py")
_s = importlib.util.spec_from_file_location("hc_core_v2_meta", _p)
hc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hc)


@pytest.mark.parametrize("text", ["mmenipataje mimi, nani amewapa namba yangu?", "mlipata wapi simu yangu"])
def test_a_privacy_question_gets_the_fixed_reply_and_no_engine(text):
    core = FakeCore({text: fr("other", "other", meta_intent="privacy")})
    r, ans = run(core, text)
    assert r["reply"] == clar.V2_PRIVACY and r["path"] == clar.V2_ROUTE_PRIVACY and ans.questions == [] and r["model_calls"] == 0
    assert "ACHA" in r["reply"], "the privacy reply carries the opt-out"


@pytest.mark.parametrize("text", ["sikuelewi kabisa tafadhali eleza upya", "nimechanganyikiwa na majibu yako"])
def test_a_repair_gets_the_fixed_apology_and_is_never_a_tax_answer(text):
    core = FakeCore({text: fr("other", "other", meta_intent="repair", is_followup=True)})
    r, ans = run(core, text)
    assert r["reply"] == clar.V2_REPAIR and r["path"] == clar.V2_ROUTE_REPAIR and ans.questions == [] and r["model_calls"] == 0
    assert "TZS 78" not in r["reply"] and "asilimia" not in r["reply"], "no tax figure in a repair"


@pytest.mark.parametrize("meta,text", [("privacy", "namba yangu ya TIN ulipata wapi?"), ("repair", "mbona PAYE ni asilimia 20, sielewi")])
def test_a_meta_intent_that_names_a_supported_topic_is_a_question_not_a_meta_reply(meta, text):
    assert policy.mentions_supported_term(text)
    d = policy.decide(fr("other", "other", meta_intent=meta, conf="high"), {}, text, [], None)
    assert d["action"] != meta and d["reply"] not in (clar.V2_PRIVACY, clar.V2_REPAIR)


def test_no_meta_intent_leaves_the_normal_flow_alone():
    core = FakeCore({"asante": fr("other", "other", is_smalltalk=True, meta_intent="none")})
    r, _ = run(core, "asante")
    assert r["reply"] == clar.V2_SMALLTALK["thanks"]


def test_the_frame_schema_and_prompt_carry_the_meta_intent_with_authored_examples():
    assert F.SCHEMA["properties"]["meta_intent"]["enum"] == ["none", "privacy", "repair"] and "meta_intent" in F.SCHEMA["required"]
    assert "meta_intent = privacy" in F.SYSTEM
    metas = {fr_["meta_intent"] for _h, _n, fr_ in F.FEWSHOT}
    assert metas == {"none", "privacy", "repair"}
    assert all("meta_intent" in fr_ for _h, _n, fr_ in F.FEWSHOT), "every example states it (a guided schema requires the field)"


def test_the_new_strings_are_in_the_instant_table_only_on_their_own_v2_routes_and_in_both_files():
    assert hc.V2_PRIVACY == clar.V2_PRIVACY and hc.V2_REPAIR == clar.V2_REPAIR and hc.INSTANT_CLARIFICATION_PAIRS == clar.INSTANT_CLARIFICATION_PAIRS
    for text, route in ((clar.V2_PRIVACY, clar.V2_ROUTE_PRIVACY), (clar.V2_REPAIR, clar.V2_ROUTE_REPAIR)):
        assert hc.instant_clarification_verdict(text, route, 0, [])[0] is True
        assert hc.instant_clarification_verdict(text, "refusal", 0, [])[0] is False
        assert hc.instant_clarification_verdict(text, route, 1, [])[0] is False
        assert hc.instant_clarification_verdict(text + " SDL ni 3.5%.", route, 0, [])[0] is False
