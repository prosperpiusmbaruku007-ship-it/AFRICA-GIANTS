# -*- coding: utf-8 -*-
"""Training prompt == production prompt (founder 2026-12-08). The dataset's system prompts must be exactly what the ADAPTER builders produce (frame.build_messages_adapter, phrase.build_messages_adapter), there must be ONE
definition of each prompt, and when CORE_V2_ADAPTER_PROMPTS is on the production builders (`build_messages`, which the pipeline AND the eval harness call) return those same messages. The flag is OFF by default and must not be
set in any deploy file: production switches to the short prompts TOGETHER with the v17 adapter (docs/deploy_plan_post_training.md, 'Hard dependency')."""
import glob
import io
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))


def _rows(n_each=400):
    seen = {"understand": 0, "answer": 0}
    out = []
    for line in io.open(os.path.join(REPO, "datasets", "qwen17", "train.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        if r["kind"] in seen and seen[r["kind"]] < n_each:
            seen[r["kind"]] += 1
            out.append(r)
        if all(v >= n_each for v in seen.values()):
            break
    return out


def test_every_training_system_prompt_is_the_adapter_builders_output():
    from chike.core_v2 import frame as F, phrase as P
    frame_sys = F.build_messages_adapter([], "x")[0]["content"]
    phrase_sys = P.build_messages_adapter("x", ["y"])[0]["content"]
    assert frame_sys == F.ADAPTER_SYSTEM and phrase_sys == P.PHRASE_SYSTEM_ADAPTER
    rows = _rows()
    assert any(r["kind"] == "understand" for r in rows) and any(r["kind"] == "answer" for r in rows)
    for r in rows:
        want = frame_sys if r["kind"] == "understand" else phrase_sys
        assert r["messages"][0]["content"] == want, r["id"]


def test_each_prompt_has_one_definition_in_the_repo():
    """No copy of a system prompt's opening sentence outside its defining module."""
    allowed = {"chike/core_v2/frame.py", "chike/core_v2/phrase.py"}
    marks = ("Kazi yako NI KUELEWA TU", "Wewe ni mwandishi wa majibu ya Chike", "Wewe ni sehemu ya kuelewa ujumbe ya Chike")
    hits = []
    for root in ("chike", "chike-core", "chike-inference", "chike-whatsapp", "scripts", "eval", "kaggle"):
        for p in glob.glob(os.path.join(REPO, root, "**", "*.py"), recursive=True):
            rel = os.path.relpath(p, REPO).replace(os.sep, "/")
            if rel in allowed or "/__pycache__/" in rel:
                continue
            text = io.open(p, encoding="utf-8", errors="ignore").read()
            if any(m in text for m in marks):
                hits.append(rel)
    assert not hits, hits


def test_the_adapter_prompt_is_generated_from_the_production_schema():
    from chike.core_v2 import frame as F
    s = F.ADAPTER_SYSTEM
    p = F.SCHEMA_V2["properties"]
    for k in ("topic", "task", "ask_type", "confidence", "meta_intent", "jurisdiction", "safety_intent"):
        for v in p[k]["enum"]:
            assert v in s, (k, v)
    for k in p:                                                         # every frame field is named, so the format is the whole schema
        assert k in s, k


def test_with_the_flag_on_the_production_builders_return_the_adapter_messages_and_off_they_do_not(monkeypatch):
    from chike.core_v2 import frame as F, phrase as P
    hist, new, facts = [("user", "SDL ni nini?"), ("assistant", "[Chike alijibu swali lililopita.]")], "na adhabu yake je?", ["SDL ni asilimia 3.5."]
    monkeypatch.delenv(F.ADAPTER_PROMPTS_ENV, raising=False)
    assert not F.adapter_prompts_enabled()
    assert F.build_messages(hist, new)[0]["content"] == F.SYSTEM and P.build_messages("q", facts)[0]["content"] == P.PHRASE_SYSTEM      # production today: unchanged
    for bad in ("", "0", "no", "tru", "enabled"):
        monkeypatch.setenv(F.ADAPTER_PROMPTS_ENV, bad)
        assert not F.adapter_prompts_enabled(), bad
    monkeypatch.setenv(F.ADAPTER_PROMPTS_ENV, "1")
    assert F.adapter_prompts_enabled()
    assert F.build_messages(hist, new) == F.build_messages_adapter(hist, new) and P.build_messages("q", facts) == P.build_messages_adapter("q", facts)
    assert F.schema() is F.SCHEMA_V2                                      # the adapter names the v2 fields: it implies the v2 schema


def test_no_deploy_file_sets_the_adapter_prompt_flag_unless_it_is_read_from_the_deploying_shell_and_off_by_default():
    """HARD DEPENDENCY: short prompts go live only together with the v17 adapter. A deploy file may carry the flag ONLY as `os.environ.get(<name>, '')` normalised to '1'/'0' (default OFF, set by the deploying shell in the
    post-training window); any other mention, in any file, still fails. The runtime half is chike.core_v2.client.check_adapter_dependency (tests/test_qwen_writer.py)."""
    from chike.core_v2 import frame as F
    hits = []
    for root in ("chike-core", "chike-inference", "chike-whatsapp", "chike"):
        for p in glob.glob(os.path.join(REPO, root, "**", "*.py"), recursive=True):
            rel = os.path.relpath(p, REPO).replace(os.sep, "/")
            if rel in ("chike/core_v2/frame.py", "chike/core_v2/phrase.py"):
                continue
            if F.ADAPTER_PROMPTS_ENV in io.open(p, encoding="utf-8", errors="ignore").read() and rel != "chike-inference/modal_app.py":
                hits.append(rel)
    assert not hits, hits
    src = io.open(os.path.join(REPO, "chike-inference", "modal_app.py"), encoding="utf-8").read()
    line = [l for l in src.splitlines() if "'CORE_V2_ADAPTER_PROMPTS':" in l]
    assert len(line) == 1 and "os.environ.get('CORE_V2_ADAPTER_PROMPTS', '')" in line[0] and "else '0'" in line[0], line
    assert "'CORE_V2_ADAPTER_PROMPTS': '1'" not in src.replace(" ", "") .replace("'CORE_V2_ADAPTER_PROMPTS':'1'if", "")           # never a literal on
