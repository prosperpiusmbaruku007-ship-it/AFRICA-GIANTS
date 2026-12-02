# -*- coding: utf-8 -*-
"""CHIKE v2 VALIDATE (deterministic): the model's frame is a CLAIM about the user's message, and every number in it must be the user's own.

A slot value is GROUNDED only if it can be read from the participant's OWN words (this message or an earlier user turn of the session) by the same parsers v1 trusts: digits (commas removed),
'500k' / '8m' slang, scale words (laki / elfu / milioni), spelled counts, and an explicit 'sina wafanyakazi' for a headcount of 0. An ungrounded value is DROPPED (never repaired), so a model
that invents or computes a figure cannot get it into an engine; the policy then asks. PAYE is per employee: a payroll TOTAL is never accepted as one salary.
"""
import difflib
import re

from chike import swahili_numbers as swn

_DIGIT_RUNS = re.compile(r"\d[\d,. ]*\d|\d")
_K_SLANG = re.compile(r"(\d[\d,.]*)\s?(k|m)\b", re.IGNORECASE)
_SCALE = {"k": 1000, "m": 1000000}


def _ints_in(text):
    low = text.lower()
    out = set()
    for run in _DIGIT_RUNS.findall(low):
        d = re.sub(r"[,. ]", "", run)
        if d.isdigit():
            out.add(int(d))
    for n, u in _K_SLANG.findall(low):
        d = re.sub(r"[,.]", "", n)
        if d.isdigit():
            out.add(int(d) * _SCALE[u])
    try:
        for v in swn.parse_amounts(text):
            out.add(int(v))
    except Exception:                                            # noqa: BLE001
        pass
    for fn in (swn.parse_count, swn.sole_headcount):
        try:
            c = fn(text)
            if c is not None:
                out.add(int(c))
        except Exception:                                        # noqa: BLE001
            pass
    if swn.states_no_employees(text):
        out.add(0)
    return out


def grounded(value, texts):
    """True when `value` can be read from any of the user's own `texts`."""
    if value is None:
        return True
    try:
        v = int(value)
    except (TypeError, ValueError):
        return False
    return any(v in _ints_in(t) for t in texts)


def validate_slots(frame, texts):
    """-> (grounded_slots: dict of key -> int for the slots that survive, violations: [keys dropped as ungrounded])."""
    keep, bad = {}, []
    for k, v in (frame.get("slots") or {}).items():
        if v is None:
            continue
        if grounded(v, texts):
            keep[k] = int(v)
        else:
            bad.append(k)
    return keep, bad


def paye_offered_a_total(frame_slots, text):
    """PAYE is per employee. True when the participant gave a payroll TOTAL and no single salary."""
    return frame_slots.get("payroll_total") is not None and frame_slots.get("salary_one_employee") is None


_PEOPLE_FUZZY = ["wafanyakazi", "wafanyikazi", "waajiriwa", "watu", "vibarua", "wafanyabiashara", "employees", "employee", "staff", "workers", "worker"]


def count_near_people_noun(value, text):
    """True when the number `value` appears in `text` within three tokens of a word that is CLOSE to a people noun ('wafanyakayi', 'wafanyikazi', 'employees'...). The cutoff is deliberate: 'matawi'
    (branches) must NOT count, because a number is only a headcount when it counts people. Fuzzy on the noun, exact on the number; used ONLY to recover a headcount v1's own parser missed."""
    toks = re.findall(r"[a-z0-9]+", (text or "").lower())
    for i, t in enumerate(toks):
        if t.isdigit() and int(t) == value:
            for w in toks[max(0, i - 3): i + 4]:
                if not w.isdigit() and len(w) >= 4 and difflib.get_close_matches(w, _PEOPLE_FUZZY, n=1, cutoff=0.74):
                    return True
    return False
