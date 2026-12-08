# -*- coding: utf-8 -*-
"""Training prompt == production prompt (founder 2026-12-08, Part 2 item 6). The dataset's system prompts must be exactly what the production builders produce, and there must be ONE definition of each (no second copy in
chike-core or anywhere else). When the founder approves the short prompts, the constants move into frame.py / phrase.py and this test keeps holding unchanged: it compares against the builders, not against literals."""
import glob
import io
import json
import os
import sys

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


def test_every_training_system_prompt_is_the_production_builders_output():
    from chike.core_v2 import frame as F, phrase as P
    frame_sys = F.build_messages_adapter([], "x")[0]["content"]
    phrase_sys = P.build_messages("x", ["y"])[0]["content"]
    rows = _rows()
    assert any(r["kind"] == "understand" for r in rows) and any(r["kind"] == "answer" for r in rows)
    for r in rows:
        want = frame_sys if r["kind"] == "understand" else phrase_sys
        assert r["messages"][0]["content"] == want, r["id"]


def test_each_prompt_has_one_definition_in_the_repo():
    """No copy of a system prompt's opening sentence outside its defining module (and the proposal/measurement scripts and tests that name it)."""
    allowed = {"chike/core_v2/frame.py", "chike/core_v2/phrase.py", "scripts/qwen17/short_prompts.py"}
    marks = ("Kazi yako NI KUELEWA TU", "Wewe ni mwandishi wa majibu ya Chike", "Wewe ni sehemu ya kuelewa ujumbe ya Chike")
    hits = []
    for root in ("chike", "chike-core", "chike-inference", "chike-whatsapp", "scripts"):
        for p in glob.glob(os.path.join(REPO, root, "**", "*.py"), recursive=True):
            rel = os.path.relpath(p, REPO).replace(os.sep, "/")
            if rel in allowed or "/__pycache__/" in rel:
                continue
            text = io.open(p, encoding="utf-8", errors="ignore").read()
            if any(m in text for m in marks):
                hits.append(rel)
    assert not hits, hits


def test_the_short_prompt_proposal_is_generated_from_the_production_schema():
    import short_prompts as SP
    from chike.core_v2 import frame as F
    s = SP.frame_short_system()
    p = F.SCHEMA_V2["properties"]
    for k in ("topic", "task", "ask_type", "confidence", "meta_intent", "jurisdiction", "safety_intent"):
        for v in p[k]["enum"]:
            assert v in s, (k, v)
    for k in p:                                                         # every frame field is named, so the format is the whole schema
        assert k in s, k
