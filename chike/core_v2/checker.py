# -*- coding: utf-8 -*-
"""CHIKE v2 CHECKER (deterministic, final authority over any model-PHRASED reply): every number, rate and date in the reply must trace to a tool output, a retrieved verified fact, or the
participant's own words. A figure that traces to none of them is blocked (the caller falls back to the v1 reply, which has its own D-FIDELITY guards). Deterministic answers (engine
results, fixed statements) are model-free text and need no phrasing; they are not passed through here.
PC8 (founder, 2026-12-29): the result of a worked equation stated in the reply is accepted when it recomputes exactly from operands the allowed texts state (chike.worked_equation); an equation that does not compute is blocked.
"""
import re

from chike import worked_equation as WE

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
    allowed, allowed_texts = set(), list(allowed_texts)
    for t in allowed_texts:
        allowed |= numbers(t)
    worked, false = WE.settle(reply, allowed_texts)
    untraced = sorted({n for n in numbers(reply) if n not in allowed and n not in worked} | set(false))
    return (not untraced), untraced
