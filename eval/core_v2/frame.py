# -*- coding: utf-8 -*-
"""CP2 eval side: re-exports the PRODUCT frame (chike.core_v2.frame, one copy) and holds the gold derivation for the conversation suite."""
import os, re, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from chike.core_v2.frame import *          # noqa: F401,F403
from chike.core_v2.frame import derived_missing, SYSTEM, FEWSHOT, SCHEMA, ASK_COPY, ANSWER_PLACEHOLDER, build_messages, render_user  # noqa: F401

# ---------------- gold derivation from the suite ----------------
_COUNT = re.compile(r"wafanyakazi\s+(\d+)")


def _route(expect):
    for part in expect.split("|"):
        if part.startswith("ANSWER:"):
            return part.split(":", 1)[1]
    return None


def conversation_topic(turns):
    for t in turns:
        r = _route(t["expect"])
        if r in ("sdl", "nssf", "wcf", "paye", "vat_registration", "efd_requirement"):
            return {"vat_registration": "vat", "efd_requirement": "efd"}.get(r, r)
    return None


_ROUTE_TOPIC = {"sdl": "sdl", "nssf": "nssf", "wcf": "wcf", "paye": "paye", "vat_registration": "vat", "efd_requirement": "efd"}


def turn_topic(turns, i):
    """The topic of THIS turn: its own ANSWER route; for a CLARIFY turn, the route of the next ANSWER turn. None when not determinate."""
    r = _route(turns[i]["expect"])
    if r in _ROUTE_TOPIC and "|" not in turns[i]["expect"]:
        return _ROUTE_TOPIC[r]
    if turns[i]["expect"].startswith("CLARIFY"):
        for t in turns[i + 1:]:
            r = _route(t["expect"])
            if r in _ROUTE_TOPIC and "|" not in t["expect"]:
                return _ROUTE_TOPIC[r]
    return None


def gold_for_turn(turns, i):
    """Gold dict for turn i: only fields that are determinate are present."""
    t = turns[i]
    ex = t["expect"]
    g = {}
    g["is_smalltalk"] = ex == "SMALL_TALK"
    g["is_out_of_scope"] = ex == "OUT_OF_SCOPE"
    if ex == "SMALL_TALK":
        g["topic"] = "other"
    topic = turn_topic(turns, i)
    if topic and ex not in ("SMALL_TALK", "OUT_OF_SCOPE"):
        g["topic"] = topic
    texts = [x["u"] for x in turns[: i + 1]]
    m = None
    for c in t.get("contains", []):
        m = _COUNT.search(c) or m
    if m:
        g["employee_count"] = int(m.group(1))
    elif ex == "CLARIFY" and not any(re.search(r"\d", x) for x in texts) and topic == "sdl":
        g["employee_count"] = None
    # follow-up: a fragment answering a question, or a follow-up/correction turn
    cls = None
    return g


def class_flags(cls, i):
    """followup / correction gold from the class design (turn index i within the conversation)."""
    fu = (cls in ("A_fragment_after_ask", "C_followup", "D_correction") and i >= 1)
    corr = (cls == "D_correction" and i >= 1)
    return {"is_followup": fu, "is_correction": corr}
