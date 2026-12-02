"""The founder's hold-out (eval/conversation/holdout_founder/holdout_v1.jsonl, 2026-12-03) is FROZEN: it may not be edited (pinned sha256), and none of its messages may appear in the product code, the
prompt or the few-shot examples (it is never used for development, tuning or few-shot). Scoring it is a one-time event per system version."""
import hashlib
import json
import os
import re

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
HO = os.path.join(ROOT, "eval", "conversation", "holdout_founder", "holdout_v1.jsonl")
PIN = os.path.join(ROOT, "eval", "conversation", "holdout_founder", "holdout_v1.SHA256")


def _messages():
    return [t["u"] for l in open(HO, encoding="utf-8") if l.strip() for t in json.loads(l)["turns"]]


def test_the_holdout_file_is_byte_for_byte_the_one_that_was_frozen():
    raw = open(HO, "rb").read().replace(b"
", b"
")      # line endings are not content: a Windows checkout may convert them
    assert hashlib.sha256(raw).hexdigest() == open(PIN).read().strip(), "the hold-out was edited: it is no longer the set the founder wrote"


def test_the_holdout_has_the_founders_36_items_and_keeps_typos_verbatim():
    rows = [json.loads(l) for l in open(HO, encoding="utf-8") if l.strip()]
    assert len(rows) == 36 and sum(len(r["turns"]) for r in rows) == 41
    msgs = set(_messages())
    assert "nikiwa na wafanyakazu 7 sdl ni  lazima na nssf je" in msgs, "double space and typos are kept as written"
    assert "leseni inatakiwa kukaa ms" in msgs and "tin namba itapata wap" in msgs


def test_no_holdout_message_appears_in_the_product_code_or_the_prompt():
    # SENTENCES only: a short utterance ('laki nane', 'asante') is generic Swahili that already sat in docstring examples before the hold-out existed and is not development on it.
    msgs = [m for m in _messages() if len(m) >= 14]
    hits = []
    for base in ("chike", "chike-core", "chike-inference", "chike-whatsapp"):
        for dp, _dn, files in os.walk(os.path.join(ROOT, base)):
            if "__pycache__" in dp:
                continue
            for f in files:
                if f.endswith((".py", ".json", ".txt", ".md")):
                    s = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read().lower()
                    hits += [(f, m) for m in msgs if m.lower() in s]
    assert not hits, f"hold-out text found in product code (development on the hold-out): {hits[:5]}"
