# -*- coding: utf-8 -*-
"""THE EQUATION RULE (founder, 2026-12-29): a figure that is in neither the question nor a shown fact may stand in a reply ONLY when it is the result of an equation STATED in that reply, and the equation is recomputed here.
    every operand is in the question, in a shown fact, or is the result of an earlier equation of the same reply;  one wrong result, one operand from nowhere, or one other figure refuses the whole reply.
`check(question, facts, reply)` -> (proven results, problem or None). A reply with no equation proves nothing, so every older rule applies to it unchanged. Used by audit_dataset (A1, A17, A25) and by v21_new_writer. Pure; importing it does nothing (R40)."""
import os
import re
import sys
from decimal import Decimal

_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
_UNIT = r"(?:(?:asilimia|TZS|shilingi|siku|miezi|mwezi|miaka|mwaka|wafanyakazi|watu|michango|saa|sarafu|alama|wiki|vipindi)\s+)*"
_NUM = r"\d[\d,]*(?:\.\d+)?"
_TERM = _UNIT + _NUM + "%?"
_OP = r"[×x*+\-−–÷/]"
EQ = re.compile(r"(%s(?:\s*%s\s*%s)+)\s*=\s*(%s)" % (_TERM, _OP, _TERM, _TERM))
_SIGN = {"x": "×", "*": "×", "-": "−", "–": "−", "/": "÷"}
# words that only join a worked sum to its conclusion; adding one is a change to the rule
CONCLUSION = frozenset("hivyo jumla zimebaki umebaki imebaki limebaki yamebaki wamebaki bado sawa kiasi anapata unapata unalipa analipa inakuja inafikia unabaki inabaki yaani kufikia utavuka hutavuka umevuka hujavuka hujafika umefika hujafikia umefikia zinabaki kulipa".split())


def figures(text):
    out = set()
    for m in re.findall(_NUM, text or ""):
        x = m.replace(",", "")
        out.add(x.rstrip("0").rstrip(".") if "." in x else x)
    return out


def value(term):
    v = Decimal(re.search(_NUM, term).group(0).replace(",", ""))
    return v / 100 if "%" in term or re.search(r"asilimia\s+\d", term) else v


def equations(reply):
    """[(operand figures, result figure, right?)] in order; × and ÷ before + and −."""
    out = []
    for m in EQ.finditer(reply or ""):
        parts = re.split(r"\s*(%s)\s*" % _OP, m.group(1))
        vals, ops, bad = [value(parts[0])], [], False
        for op, t in zip(parts[1::2], parts[2::2]):
            op, v = _SIGN.get(op, op), value(t)
            if op == "×":
                vals[-1] *= v
            elif op == "÷":
                bad = bad or v == 0
                vals[-1] = vals[-1] / v if v else vals[-1]
            else:
                ops.append(op)
                vals.append(v)
        got = vals[0]
        for op, v in zip(ops, vals[1:]):
            got = got + v if op == "+" else got - v
        out.append((set().union(*(figures(t) for t in parts[::2])), next(iter(figures(m.group(2)))), not bad and got == value(m.group(2))))
    return out


def question_figures(question):
    """the figures the user typed, spelled amounts included ("laki tatu" = 300000)."""
    if _REPO not in sys.path:
        sys.path.insert(0, _REPO)
    from chike import swahili_numbers as SN
    from chike.core_v2 import validate as CV
    return figures(question) | {str(int(x)) for x in CV._ints_in(question or "")} | {str(int(x)) for x in SN.parse_amounts(question or "")}


def without_quoted_bands(facts, reply):
    """a band row quoted word for word from a shown fact ("270,001-520,000 = 8% ya ...") is a range and its rate, not a subtraction: a hyphen with no space around it, in text the fact holds as it stands."""
    return EQ.sub(lambda m: " " if re.search(r"\d[\-–]\d", m.group(1)) and any(m.group(0) in f for f in facts or []) else m.group(0), reply or "")


def check(question, facts, reply):
    eqs = equations(without_quoted_bands(facts, reply))
    if not eqs:
        return set(), None
    have, proven = figures(" ".join(facts or [])) | question_figures(question), set()
    for ops, res, right in eqs:
        if not right:
            return set(), "a wrong equation: = " + res
        if ops - have:
            return set(), "an operand from nowhere: " + ",".join(sorted(ops - have))
        have.add(res)
        proven.add(res)
    loose = figures(reply) - have
    return (set(), "a figure with no equation: " + ",".join(sorted(loose))) if loose else (proven, None)


def without_equations(reply):
    """the reply's words, for the grounding check of a reply whose equations are proven: the sums, the figures and the joining words are gone, every claim word stays."""
    t = re.sub(r"(?:%s)?%s%%?" % (_UNIT, _NUM), " ", EQ.sub(" ", reply or ""))
    return re.sub(r"\s+", " ", re.sub(r"\b(?:%s)\b" % "|".join(sorted(CONCLUSION)), " ", t, flags=re.I))
