# -*- coding: utf-8 -*-
"""CHIKE v2 CHECKER (deterministic, final authority over any model-PHRASED reply): every number, rate and date in the reply must trace to a tool output, a retrieved verified fact, or the
participant's own words. A figure that traces to none of them is blocked (the caller falls back to the v1 reply, which has its own D-FIDELITY guards). Deterministic answers (engine
results, fixed statements) are model-free text and need no phrasing; they are not passed through here.
"""
import re

_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def _norm(tok):
    t = tok.replace(",", "").rstrip(".")
    try:
        f = float(t)
    except ValueError:
        return t
    return str(int(f)) if f == int(f) else str(f)


def numbers(text):
    return {_norm(m) for m in _NUM.findall(text or "")}


def trace_check(reply, allowed_texts):
    """-> (ok, untraced_numbers). `allowed_texts`: facts + engine working + the user's own messages. Blank reply is not ok."""
    if not reply or not reply.strip():
        return False, ["<blank>"]
    allowed = set()
    for t in allowed_texts:
        allowed |= numbers(t)
    untraced = sorted(n for n in numbers(reply) if n not in allowed)
    return (not untraced), untraced
