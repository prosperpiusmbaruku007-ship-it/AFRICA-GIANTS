# -*- coding: utf-8 -*-
"""THE QWEN WRITER SWITCH (CORE_V2_QWEN_WRITER) and the adapter/prompt hard dependency, enforced at runtime. NOT deployed."""
import ast
import importlib.util
import os
import sys
import types

import pytest

HERE = os.path.dirname(__file__)
REPO = os.path.join(HERE, "..")
sys.path.insert(0, REPO)
_spec = importlib.util.spec_from_file_location("hc_writer", os.path.join(REPO, "chike-whatsapp", "handler_core.py"))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)
MW = open(os.path.join(REPO, "chike-whatsapp", "modal_whatsapp.py"), encoding="utf-8").read()


@pytest.mark.parametrize("raw,want", [("1", True), ("true", True), ("YES", True), (" on ", True), (None, False), ("", False), ("0", False), ("off", False), ("enabled", False), ("tru", False), ("2", False)])
def test_the_writer_flag_is_on_only_when_explicit(raw, want):
    assert hc.qwen_writer_on(raw) is want


def test_the_handler_wiring_sends_every_non_retry_sender_through_v2_with_the_phrase_step():
    seg = MW.split("# THE QWEN WRITER (founder, 2026-12-09)")[1].split("# THE COVERS GATE")[0]
    assert "(not retry_of) and core.qwen_writer_on(os.environ.get(\"CORE_V2_QWEN_WRITER\"))" in seg
    assert "_v2_on, _phrase_on = True, True" in seg and "except Exception" in seg and "_writer = False" in seg      # fails closed to the 8B
    code = MW.split("async def ask(message):")[1].split("return out")[0]
    assert "run_v2.remote.aio(message, _raw_session, _phrase_on" in code and "ChikeModel().run.remote.aio(message)" in code          # the 8B `run` is still the fallback
    assert MW.index("_v2_on, _phrase_on = True, True") < MW.index("_covers_on = bool(_v2_on")                  # the covers gate and the cards see the writer's v2


def test_the_handler_block_really_runs_four_cases():
    """Run the REAL block (extracted by AST text) against a fake `core`: writer on + normal sender => v2 and phrase; retry => neither; flag off => unchanged; a broken core => fail closed."""
    seg = MW.split("    try:\n        _writer = bool(")[1].split("    # THE COVERS GATE")[0]
    src = "def run(core, os, retry_of, _v2_on, _phrase_on, _safety_hint=None):\n    try:\n        _writer = bool(" + seg.rstrip() + "\n    return _v2_on, _phrase_on, _writer\n"
    ns = {}
    exec(compile(ast.parse(src), "block", "exec"), ns)
    fake_os = lambda v: types.SimpleNamespace(environ={"CORE_V2_QWEN_WRITER": v})       # noqa: E731
    assert ns["run"](hc, fake_os("1"), None, False, False) == (True, True, True)
    assert ns["run"](hc, fake_os("1"), "rid", False, False) == (False, False, False)
    assert ns["run"](hc, fake_os("0"), None, False, False) == (False, False, False)
    assert ns["run"](hc, fake_os("1"), None, True, False) == (True, True, True)
    assert ns["run"](types.SimpleNamespace(), fake_os("1"), None, False, False) == (False, False, False)      # core without the function: the 8B writes
    assert ns["run"](hc, fake_os("0"), None, False, False, "self_harm") == (True, False, False)               # a lexical safety hit forces v2 (the frame decides) without switching the writer or the phrase step on


def test_health_reports_the_parsed_writer_flag():
    assert '"qwen_writer"' in MW.split("def _health_core_v2")[1].split("def ")[0] and '"qwen_writer": _writer' in MW


def _core_with(result):
    from chike.core_v2 import client
    c = client.ModalCore()
    c._inst = types.SimpleNamespace(generate=types.SimpleNamespace(spawn=lambda *a: types.SimpleNamespace(get=lambda timeout=None: result)))
    return c


@pytest.mark.parametrize("flag,adapter,ok", [("1", "a" * 40, True), ("1", None, False), (None, "a" * 40, False), (None, None, True)])
def test_adapter_and_short_prompts_ship_together_never_one_without_the_other(monkeypatch, flag, adapter, ok):
    if flag is None:
        monkeypatch.delenv("CORE_V2_ADAPTER_PROMPTS", raising=False)
    else:
        monkeypatch.setenv("CORE_V2_ADAPTER_PROMPTS", flag)
    c = _core_with({"text": "{}", "build": "x", "adapter": adapter})
    if ok:
        assert c.understand([], {}) == "{}" and c.last_adapter == adapter
    else:
        with pytest.raises(RuntimeError, match="adapter/prompt mismatch"):
            c.understand([], {})


def test_a_core_that_predates_the_stamp_is_accepted_only_with_the_prompts_off(monkeypatch):
    monkeypatch.delenv("CORE_V2_ADAPTER_PROMPTS", raising=False)
    assert _core_with({"text": "t", "build": "old"}).phrase([], 10) == "t"
    monkeypatch.setenv("CORE_V2_ADAPTER_PROMPTS", "1")
    with pytest.raises(RuntimeError):
        _core_with({"text": "t", "build": "old"}).phrase([], 10)


def test_a_mismatch_becomes_fallback_v1_so_the_8b_answers_and_nobody_gets_silence(monkeypatch):
    from chike.core_v2 import pipeline
    monkeypatch.setenv("CORE_V2_ADAPTER_PROMPTS", "1")
    core = _core_with({"text": "{}", "build": "x", "adapter": None})
    out = pipeline.handle("SDL ni asilimia ngapi?", None, core=core, answerer=types.SimpleNamespace(), now=1_000_000.0, phrase_enabled=True)
    assert out.get("fallback_v1") is True, out


def test_the_core_and_inference_stamp_the_adapter_on_every_result():
    core = open(os.path.join(REPO, "chike-core", "modal_core.py"), encoding="utf-8").read()
    assert core.count('"adapter": (self.serving["adapter"] or {}).get("revision")') == 2        # _gen and generate_batch (health reports it under its own key, adapter_revision)
    assert '"adapter": (self.serving' in core
    assert "core_adapter" in open(os.path.join(REPO, "chike-inference", "modal_app.py"), encoding="utf-8").read()
