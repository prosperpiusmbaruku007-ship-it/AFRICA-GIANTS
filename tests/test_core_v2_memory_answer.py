# -*- coding: utf-8 -*-
"""Session memory for an ANSWERED turn (founder, 2026-12-06): flag OFF = the placeholder, byte-identical to before; CORE_V2_FRAME_V2 on = a compact (<= 300 chars) copy of the real answer, cut at a sentence boundary, authority
sentence dropped, figures never split. A clarification is remembered verbatim either way. Planted by scratch/plants_memory_answer.py."""
import json
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from test_core_v2 import Ans, FakeCore, NOW, fr  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from chike.core_v2 import frame as F, pipeline as P, session as S  # noqa: E402


@pytest.fixture(autouse=True)
def flag_off(monkeypatch):
    monkeypatch.delenv(F.FRAME_V2_ENV, raising=False)


def _two_turns(second="na kama ni 11?"):
    """Turn 1 is answered; turn 2 follows up. Returns (session after turn 1, the user block the model saw on turn 2)."""
    seen = {}

    class Core(FakeCore):
        def understand(self, messages, schema):
            seen["user"] = messages[-1]["content"]
            return super().understand(messages, schema)

    q1 = "SDL ni asilimia ngapi?"
    core = Core({q1: fr("sdl", "rate"), second: fr("sdl", "rate", is_followup=True)})
    ans = Ans(facts=["SDL ni asilimia 3.5."])
    r1 = P.handle(q1, None, core=core, answerer=ans, now=NOW, covers_enabled=False)
    P.handle(second, r1["session"], core=core, answerer=ans, now=NOW + 60, covers_enabled=False)
    return r1, seen["user"]


def test_flag_off_an_answered_turn_is_remembered_as_the_placeholder():
    r1, user2 = _two_turns()
    assert r1["session"]["turns"][-1][1] == F.ANSWER_PLACEHOLDER
    assert F.ANSWER_PLACEHOLDER in user2


def test_flag_on_an_answered_turn_is_remembered_as_a_compact_copy_of_the_real_answer(monkeypatch):
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    r1, user2 = _two_turns()
    stored = r1["session"]["turns"][-1][1]
    assert stored != F.ANSWER_PLACEHOLDER and stored == F.memory_answer(r1["reply"]) and len(stored) <= 300
    assert stored in user2, "the follow-up's understanding call sees the real prior answer"


def test_flag_on_a_clarification_is_still_remembered_verbatim(monkeypatch):
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    core = FakeCore({"Je, nalipa SDL?": fr("sdl", "applicability")})
    r = P.handle("Je, nalipa SDL?", None, core=core, answerer=Ans(), now=NOW, covers_enabled=False)
    assert r["clarify"] is True and r["session"]["turns"][-1][1] == r["reply"]


def test_the_compact_copy_rules(monkeypatch):
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    short = "SDL ni asilimia 3.5 ya mishahara. Inalipwa na mwajiri."
    assert F.memory_answer(short) == short
    assert F.memory_answer(short + " Thibitisha na TRA (tra.go.tz).") == short, "the authority sentence is dropped"
    assert F.memory_answer("Thibitisha na TRA.") == F.ANSWER_PLACEHOLDER and F.memory_answer("") == F.ANSWER_PLACEHOLDER and F.memory_answer(None) == F.ANSWER_PLACEHOLDER
    long = " ".join(f"Sentensi ya {i} ina kiasi TZS {i}00,000 na asilimia {i}.5." for i in range(1, 20))
    m = F.memory_answer(long)
    assert len(m) <= F.MEMORY_ANSWER_MAX and m.endswith(".") and long.startswith(m), "cut at a sentence boundary"
    for fig in re.findall(r"\d[\d,.]*\d|\d", m):
        assert fig in long
    one = "Neno " * 120 + "TZS 1,234,567."
    m2 = F.memory_answer(one)
    assert len(m2) <= F.MEMORY_ANSWER_MAX and not m2.endswith(" ") and one.startswith(m2)
    assert "  " not in F.memory_answer("A   b\n\nc.")


def test_flag_off_the_pipeline_result_is_identical_to_a_run_with_the_variable_garbage(monkeypatch):
    a, _ = _two_turns()
    monkeypatch.setenv(F.FRAME_V2_ENV, "not-a-flag")
    b, _ = _two_turns()
    assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


def test_the_memory_block_the_frame_builder_renders_carries_the_real_answer(monkeypatch):
    monkeypatch.setenv(F.FRAME_V2_ENV, "1")
    sess = S.new_session(0.0)
    S.add_turn(sess, "user", "SDL ni asilimia ngapi?", 0.0)
    S.add_turn(sess, "assistant", F.memory_answer("SDL ni asilimia 3.5 ya mishahara. Thibitisha na TRA."), 0.0)
    assert "Chike: SDL ni asilimia 3.5 ya mishahara." in F.render_user(S.history(sess), "kwa nini?")
