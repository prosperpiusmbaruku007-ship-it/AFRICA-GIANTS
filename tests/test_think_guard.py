# -*- coding: utf-8 -*-
"""The <think> leak (stage-1 smoke 2026-12-10): root cause = chike.prompting called apply_chat_template WITHOUT enable_thinking=False, and Qwen3's template defaults to thinking ON. Two layers are pinned here, each BOTH ways:
(1) every template call sets enable_thinking=False and a template that does not use the variable renders byte-identically; (2) a reply carrying a think tag is refused wherever it can arrive (v1 orchestrator, core client, chike-core)."""
import os
import re

import jinja2
import pytest

from chike import prompting, think_guard

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# The relevant clause of Qwen3's chat template (reproduced, not downloaded): with enable_thinking false the generation prompt carries an empty think block; otherwise nothing, and the model opens its own.
QWEN3_LIKE = ("{% for m in messages %}<|im_start|>{{ m.role }}\n{{ m.content }}<|im_end|>\n{% endfor %}"
              "{% if add_generation_prompt %}<|im_start|>assistant\n{% if enable_thinking is defined and enable_thinking is false %}<think>\n\n</think>\n\n{% endif %}{% endif %}")
LLAMA_LIKE = "{% for m in messages %}<|start_header_id|>{{ m.role }}<|end_header_id|>\n\n{{ m.content }}<|eot_id|>{% endfor %}{% if add_generation_prompt %}<|start_header_id|>assistant<|end_header_id|>\n\n{% endif %}"


class _Tok:
    def __init__(self, template):
        self.t, self.kwargs = jinja2.Template(template), None

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=False, **kw):
        self.kwargs = kw
        return self.t.render(messages=messages, add_generation_prompt=add_generation_prompt, **kw)


def test_the_prompt_builder_turns_thinking_off_and_the_qwen3_prompt_carries_the_empty_think_block():
    tok = _Tok(QWEN3_LIKE)
    out = prompting.build_chat_prompt("Nina biashara ndogo nilipe kodi gani?", ["fact one"], "SYS", tokenizer=tok)
    assert tok.kwargs == {"enable_thinking": False}
    assert out.rstrip().endswith("<think>\n\n</think>"), "thinking OFF = the empty think block the adapter was trained with"
    # the control the other way: WITHOUT the kwarg the same template leaves the model free to open <think> (the stage-1 defect)
    assert not jinja2.Template(QWEN3_LIKE).render(messages=[{"role": "user", "content": "x"}], add_generation_prompt=True).rstrip().endswith("</think>")


def test_a_template_that_ignores_the_variable_renders_byte_identically_so_production_llama_prompts_do_not_move():
    msgs = [{"role": "system", "content": "S"}, {"role": "user", "content": "Q?"}]
    plain = jinja2.Template(LLAMA_LIKE).render(messages=msgs, add_generation_prompt=True)
    assert plain == jinja2.Template(LLAMA_LIKE).render(messages=msgs, add_generation_prompt=True, enable_thinking=False)
    assert prompting.build_chat_prompt("Q?", [], "S", tokenizer=_Tok(LLAMA_LIKE)).endswith("<|start_header_id|>assistant<|end_header_id|>\n\n")


def test_every_apply_chat_template_call_in_the_serving_code_passes_enable_thinking_false():
    """A source-level census (R26: the call sites, not the intentions). A new call site without the kwarg fails here."""
    files = ["chike/prompting.py", "chike/pipeline_v15.py", "chike-inference/main.py", "scripts/qwen17/eval_worker.py", "scripts/qwen17/train_worker.py"]
    import ast
    for rel in files:
        tree = ast.parse(open(os.path.join(REPO, rel), encoding="utf-8").read())
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "apply_chat_template"]
        assert calls, rel + ": expected at least one apply_chat_template call (the census would otherwise pass on a moved file)"
        for c in calls:
            kw = {k.arg: k.value for k in c.keywords}
            assert "enable_thinking" in kw and isinstance(kw["enable_thinking"], ast.Constant) and kw["enable_thinking"].value is False, "%s line %d: an apply_chat_template call without enable_thinking=False" % (rel, c.lineno)
    core = open(os.path.join(REPO, "chike-core", "modal_core.py"), encoding="utf-8").read()
    assert core.count('chat_template_kwargs={"enable_thinking": False}') == 2 and core.count(".llm.chat(") == 2, "chike-core: every llm.chat call turns thinking off"


@pytest.mark.parametrize("text,expected", [("<think>Okay, the user", True), ("a </think> b", True), ("<THINK >", True), ("< think>", True), ("Kodi ya mapato ni 8%", False),
                                           ("tafakari: think about it", False), ("", False), (None, False)])
def test_has_think_both_ways(text, expected):
    assert think_guard.has_think(text) is expected


def test_the_v1_orchestrator_replaces_a_leaked_reply_and_counts_it_and_leaves_a_clean_one_alone():
    from chike.model_abstraction import FakeBackend
    from chike.orchestrator import Orchestrator, SubAnswer, SubQuestion
    orch = Orchestrator(backend=FakeBackend(scripted_reply="x"), retriever=lambda q: [])
    sq = SubQuestion(text="Nina biashara ndogo nilipe kodi gani?", kind="fact")
    before = think_guard.LEAKS
    leaked = orch._validate_and_clean(SubAnswer(sub_question=sq, text="<think>\nOkay, the user is asking about presumptive tax in 2022.\n</think> TZS 100,000"))
    assert leaked.text == think_guard.WITHHELD_TEXT and "<think" not in leaked.text.lower() and leaked.needs_clarification and leaked.guard == "replaced"
    assert "<think>" in leaked.raw_text, "the original stays in raw_text for the person who reads the stored rows"
    assert think_guard.LEAKS == before + 1
    clean = orch._validate_and_clean(SubAnswer(sub_question=sq, text="Kodi ya makadirio hulipwa kila mwaka."))
    assert "think" not in clean.text.lower() and think_guard.LEAKS == before + 1


def test_the_core_client_fails_the_call_on_a_leaked_reply_and_passes_a_clean_one(monkeypatch):
    from chike.core_v2 import client

    class _FC:
        def __init__(self, text): self.text = text
        def get(self, timeout=None): return {"text": self.text, "adapter": None, "build": "t"}

    class _Gen:
        def __init__(self, text): self.text = text
        def spawn(self, *a, **k): return _FC(self.text)

    class _Inst:
        def __init__(self, text): self.generate = _Gen(text)

    mc = client.ModalCore(app_name="x")
    monkeypatch.setattr(client, "check_adapter_dependency", lambda a: None)
    before = think_guard.LEAKS
    monkeypatch.setattr(mc, "_instance", lambda: _Inst("<think>reasoning</think> {}"))
    with pytest.raises(RuntimeError, match="think_leak"):
        mc._call([{"role": "user", "content": "x"}], None, 10)
    assert think_guard.LEAKS == before + 1
    monkeypatch.setattr(mc, "_instance", lambda: _Inst('{"covers": true}'))
    assert mc._call([{"role": "user", "content": "x"}], None, 10) == '{"covers": true}'


def test_chike_core_gen_raises_on_a_leaked_reply_by_source():
    """modal_core cannot be imported here (modal, vllm); the guard is pinned at source level, in the one place `_gen` builds its return value."""
    src = open(os.path.join(REPO, "chike-core", "modal_core.py"), encoding="utf-8").read()
    gen = src[src.index("def _gen("):src.index("def generate_batch(")]
    assert '"<think" in (o.text or "").lower()' in gen and 'raise ValueError("think_leak' in gen
    assert gen.index("think_leak") < gen.index('return {"text": o.text')


def test_the_eval_worker_counts_any_think_tag_in_stored_replies(tmp_path):
    import sys
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    import eval_worker as EW
    (tmp_path / "a.json").write_text('{"reply": "<think>hmm"}', encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.json").write_text('{"x": "<think>1 <think>2"}', encoding="utf-8")
    (tmp_path / "c.json").write_text('{"reply": "hakuna mawazo"}', encoding="utf-8")
    n, where = EW.count_think_in_files(str(tmp_path))
    assert n == 3 and set(where) == {"a.json", os.path.join("sub", "b.json")}
    assert EW.count_think_in_files(str(tmp_path / "sub"))[0] == 2
