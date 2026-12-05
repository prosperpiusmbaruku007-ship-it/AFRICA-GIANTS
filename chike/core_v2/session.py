# -*- coding: utf-8 -*-
"""CHIKE v2 SESSION MEMORY (pure, no I/O): last 6 turns + stated facts + the question Chike is waiting on, per sender, 30 minutes of silence ends it.

Stored by the handler in a modal.Dict keyed by the SENDER HASH (never a phone number) and DELETED by FUTA. The stored turns are the participant's own words, which the first-contact
disclosure covers (messages are kept to improve Chike) -- but they are personal data, so they expire and FUTA removes them.
WITH THE FRAME-V2 FLAG ON an answered turn also stores a compact (<= 300 chars) copy of CHIKE's own answer (`frame.memory_answer`); it is the same kind of record, expires with the session and is removed by FUTA.
"""
import copy

SESSION_TTL_S = 30 * 60          # 30 minutes of silence ends the conversation
MAX_TURNS = 6                    # user + assistant turns kept
SLOT_KEYS = ("employee_count", "salary_one_employee", "payroll_total", "amount")


def new_session(now):
    return {"v": 1, "started": float(now), "updated": float(now), "turns": [], "slots": {k: None for k in SLOT_KEYS}, "topic": None, "pending": None}


def load(raw, now):
    """A usable session for `now`: the stored one if it is well-formed and fresh, else a new one. Malformed or expired -> NEW (never a crash, never stale memory)."""
    try:
        if not isinstance(raw, dict) or raw.get("v") != 1:
            return new_session(now)
        if not (0 <= now - float(raw["updated"]) < SESSION_TTL_S):
            return new_session(now)
        s = copy.deepcopy(raw)
        s["slots"] = {k: (s.get("slots") or {}).get(k) for k in SLOT_KEYS}
        s["turns"] = [(str(r), str(t)) for r, t in s.get("turns", [])][-MAX_TURNS:]
        return s
    except Exception:                                            # noqa: BLE001
        return new_session(now)


def history(session):
    return [(r, t) for r, t in session["turns"]]


def user_texts(session):
    return [t for r, t in session["turns"] if r == "user"]


def add_turn(session, role, text, now):
    session["turns"] = (session["turns"] + [(role, str(text))])[-MAX_TURNS:]
    session["updated"] = float(now)
    return session


def set_slot(session, key, value):
    """A newer stated value REPLACES the old one (corrections 'si hivyo, ni 8' land here)."""
    if key in SLOT_KEYS:
        session["slots"][key] = value
    return session


def set_pending(session, kind, topic):
    session["pending"] = {"kind": kind, "topic": topic}
    return session


def clear_pending(session):
    session["pending"] = None
    return session


def to_storable(session):
    s = copy.deepcopy(session)
    s["turns"] = [[r, t] for r, t in s["turns"]]
    return s
