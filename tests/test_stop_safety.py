# -*- coding: utf-8 -*-
"""STOP SAFETY (founder, 2026-12-06). The MODEL'S stop label must NEVER trigger an opt-out or a deletion; only the exact words ACHA / STOP / FUTA act, and they are matched by code.
Three limbs, each planted (R26):
  1. behaviour: a frame with meta_intent = "stop" gets the fixed INFO reply, `pending` None, action `stop_info`, and nothing else;
  2. structure: no function anywhere in the production code reads the model's meta label AND touches the opt-out / deletion machinery (an AST scan over every .py under chike/ and chike-whatsapp/);
  3. the scanner is not inert: a synthetic function that does exactly the forbidden thing IS flagged, and a clean one is not."""
import ast
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from chike import clarification as C  # noqa: E402
from chike.core_v2 import policy  # noqa: E402

ACTION_NAMES = {"opt_out_request", "INVITE_BLOCKLIST", "OPT_OUT_TEXT", "opt_out_word", "futa_word", "_futa_stores", "FUTA_PROMPT_TEXT", "FUTA_DONE_TEXT", "FUTA_ACK_TEXT", "futa_request", "futa_confirm"}
LABEL_NAMES = {"meta_intent", "meta"}


def functions_acting_on_the_label(source):
    """[function name] for every function that mentions the model's meta label (a name, an attribute, or a string key) AND any opt-out / deletion identifier. PURE."""
    out = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names, strings = set(), set()
            for n in ast.walk(node):
                if isinstance(n, ast.Name):
                    names.add(n.id)
                elif isinstance(n, ast.Attribute):
                    names.add(n.attr)
                elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                    strings.add(n.value)
            if ((names | strings) & LABEL_NAMES) and ((names | strings) & ACTION_NAMES):
                out.append(node.name)
    return out


def _py_files():
    for top in ("chike", "chike-whatsapp"):
        for root, _d, files in os.walk(os.path.join(REPO, top)):
            for f in files:
                if f.endswith(".py"):
                    yield os.path.join(root, f)


def test_a_model_stop_label_gets_the_fixed_info_reply_and_nothing_else():
    d = policy.decide({"topic": "other", "meta_intent": "stop", "confidence": "high"}, {}, "acha kunitumia ujumbe", [], None)
    assert d["action"] == "stop_info" and d["reply"] == C.V2_STOP_INFO and d["route"] == C.V2_ROUTE_STOP_INFO and d["pending"] is None
    assert C.V2_STOP_INFO == "Ukitaka tusikutumie tena, andika ACHA. Kufuta taarifa zako, andika FUTA."
    assert C.V2_STOP_INFO not in [t for t, _ in C.INSTANT_CLARIFICATION_PAIRS], "held for review until the founder amends the instant table"


def test_no_production_function_reads_the_model_label_and_acts_on_opt_out_or_deletion():
    offenders = {}
    for path in _py_files():
        bad = functions_acting_on_the_label(open(path, encoding="utf-8").read())
        if bad:
            offenders[os.path.relpath(path, REPO)] = bad
    assert offenders == {}, offenders


def test_the_scanner_flags_the_forbidden_shape_and_passes_a_clean_one():
    forbidden = "def handle(frame, sender):\n    if frame['meta_intent'] == 'stop':\n        INVITE_BLOCKLIST.put(sender, {'opt_out': True})\n"
    forbidden2 = "async def on_msg(frame, text):\n    if frame.get('meta') == 'stop':\n        await futa_request(text)\n"
    clean = "def decide(frame):\n    if frame['meta_intent'] == 'stop':\n        return {'reply': 'info'}\n"
    clean2 = "def webhook(text):\n    if opt_out_word(text):\n        return 'opt_out'\n"
    assert functions_acting_on_the_label(forbidden) == ["handle"]
    assert functions_acting_on_the_label(forbidden2) == ["on_msg"]
    assert functions_acting_on_the_label(clean) == []
    assert functions_acting_on_the_label(clean2) == []


def test_the_exact_words_are_matched_by_code_not_by_the_model():
    hc = os.path.join(REPO, "chike-whatsapp", "handler_core.py")
    src = open(hc, encoding="utf-8").read()
    assert 'return _plain_word(text) in ("acha", "stop")' in src          # opt_out_word: the exact word, in code
    assert "def futa_word" in src
