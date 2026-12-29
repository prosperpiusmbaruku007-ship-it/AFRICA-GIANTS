# -*- coding: utf-8 -*-
"""WORKED EQUATIONS (v21 PC8, founder 2026-12-29). PURE, deterministic, no model.

THE RULE: a figure that is in neither the question nor a shown fact is accepted ONLY when it equals the recomputed result of an equation STATED in the reply whose operands ALL appear in the question or the shown facts. Any mismatch fires.
R19: this is not a check of a derived amount by guesswork. The reply itself names the operation, every operand is looked up, and the result is recomputed exactly (no tolerance, no rounding).

NARROW BY CONSTRUCTION:
  - An equation is written with '=' and an operator (x, division, +, minus, or 'asilimia N ya ...'). 'ni TZS 217,000' is not one.
  - A RATE operand must be stated as a rate, a plain operand as a plain number: the 10 of '10 employees' is not 10%.
  - AMENDED 2026-12-29 (founder, before any v21 run): an operand may also be the result of an equation stated EARLIER in the same reply that was verified here. A wrong, unverified or later one does not count.
  - '270,001-520,000 = 8%' is a band, not a subtraction: a minus needs a space on both sides, and an amount never equals a rate.
  - An equation cut by a word after an operator ('99 + mshahara 3.5% x ...') is not read at all, so its figures fire.
An operand the question states in WORDS ('laki tatu na nusu') is in the question: read with chike.swahili_numbers, the reader production already uses for slots, and only inside a verified equation."""
import re
from collections import namedtuple
from decimal import Decimal, DivisionByZero, InvalidOperation

from chike import swahili_numbers as swn

_N = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,]*\d)|\d+(?:\.\d+)?"
_SCALE = {"milioni": 10 ** 6, "bilioni": 10 ** 9, "laki": 10 ** 5, "elfu": 10 ** 3}
_TOKEN = re.compile(
    r"(?P<pct>asilimia\s+(?:%(n)s)|(?:%(n)s)\s*%%|(?:%(n)s)\s+asilimia\b)|(?P<scaled>\b(?:milioni|bilioni|laki|elfu)\s+(?:%(n)s))|(?P<num>(?:%(n)s))|(?P<cur>\b(?:tzs|tsh|tshs|sh|shs|shilingi)\b\.?)"
    r"|(?P<mul>[×✕*·]|(?<=[\s\d)%%])x(?=[\s\d(]))|(?P<div>[÷/])|(?P<add>\+)|(?P<sub>−|(?<=\s)[-–](?=\s))|(?P<lp>\()|(?P<rp>\))|(?P<eq>=)|(?P<word>[^\W\d]+)|(?P<punct>\S|\n)" % {"n": _N}, re.I)
_OPS = {"mul", "div", "add", "sub"}
_MATH = _OPS | {"num", "pct", "scaled", "lp", "rp", "of"}
Tok = namedtuple("Tok", "kind value")

_UNITS = {"mbili": 2, "wawili": 2, "miwili": 2, "tatu": 3, "watatu": 3, "mitatu": 3, "nne": 4, "wanne": 4, "minne": 4, "tano": 5, "watano": 5, "mitano": 5, "sita": 6, "saba": 7, "nane": 8, "wanane": 8, "minane": 8, "tisa": 9}
_TENS = {"kumi": 10, "ishirini": 20, "thelathini": 30, "arobaini": 40, "hamsini": 50, "sitini": 60, "sabini": 70, "themanini": 80, "tisini": 90}
_SMALL = re.compile(r"\b(?:(%s)(?:\s+na\s+(%s|mmoja|moja))?|(%s))\b" % ("|".join(_TENS), "|".join(_UNITS), "|".join(_UNITS)), re.I)
_WORDS = "|".join(list(_UNITS) + list(_TENS) + ["moja", "nusu", "robo", "mia", "elfu", "laki", "milioni"])
_SCALED_SPAN = re.compile(r"\b(?:milioni|bilioni|laki|elfu|mia)\b(?:\s+(?:na\s+)?(?:%s|\d[\d,.]*\d|\d)\b)*|\b\d[\d,.]*\s?[km]\b" % _WORDS, re.I)
_SLANG = re.compile(r"\b(\d[\d,.]*)\s?([km])\b", re.I)


def _dec(s):
    return Decimal(s.replace(",", ""))


def norm(value):
    """the text form chike.core_v2.checker and chike.locality use."""
    f = float(value)
    return str(int(f)) if f == int(f) else str(f)


def _tokens(text):
    t = re.sub(r"(?<=\d)\s*/[=-]", " ", (text or "").replace("**", ""))          # '217,000/=' is a price ending, not a division
    t = re.sub(r"(?m)^\s*[-–•]\s", "\n", t)                                     # a list bullet is not a minus
    out = []
    for m in _TOKEN.finditer(t):
        k, s = m.lastgroup, m.group(0).lower()
        if k == "cur":
            continue
        if k in ("num", "pct"):
            out.append(Tok(k, _dec(re.search(_N, s).group(0))))
        elif k == "scaled":
            out.append(Tok(k, _dec(re.search(_N, s).group(0)) * _SCALE[s.split()[0]]))
        elif k == "word" and s == "ya" and out and out[-1].kind == "pct":
            out.append(Tok("of", s))
        else:
            out.append(Tok(k, s))
    return out


def stated(texts):
    """-> (plain values, rates) that the texts state, in digits or in words. Decimals."""
    plain, pct = set(), set()
    for text in texts:
        for t in _tokens(text):
            if t.kind == "pct":
                pct.add(t.value)
        low = re.sub(r"asilimia\s+\S+|(?:%s)\s*%%|(?:%s)\s+asilimia" % (_N, _N), " ", (text or "").lower())
        # 'kila mmoja laki tatu': mmoja is the person, not a multiplier
        plain |= {Decimal(v) for v in swn.parse_amounts(re.sub(r"\bmmoja\b", ";", low))}
        for n, u in _SLANG.findall(low):
            if re.fullmatch(r"\d+(?:\.\d{1,2})?|\d{1,3}(?:,\d{3})+", n):
                plain.add(_dec(n) * (1000 if u.lower() == "k" else 10 ** 6))
        rest = _SCALED_SPAN.sub(" ; ", low)                                       # the 6 of 'laki 6' is not a 6
        plain |= {t.value for t in _tokens(rest) if t.kind == "num"}
        for tens, unit, alone in _SMALL.findall(rest):
            plain.add(Decimal(_TENS[tens.lower()] + (_UNITS.get(unit.lower(), 1) if unit else 0) if tens else _UNITS[alone.lower()]))
    return plain, pct


class _Bad(Exception):
    pass


def _parse(toks):
    """-> (value, is_rate, operands, n_operators) of a COMPLETE expression, or None."""
    pos, operands, nops = 0, [], 0

    def peek():
        return toks[pos].kind if pos < len(toks) else None

    def atom():
        nonlocal pos
        k = peek()
        if k == "lp":
            pos += 1
            v = add()
            if peek() != "rp":
                raise _Bad
            pos += 1
            return v
        if k not in ("num", "pct", "scaled"):
            raise _Bad
        v = toks[pos].value
        pos += 1
        operands.append((v, k == "pct"))
        return (v / 100, True) if k == "pct" else (v, False)

    def mul():
        nonlocal pos, nops
        v, r = atom()
        while peek() in ("mul", "div", "of"):
            op = toks[pos].kind
            pos, nops = pos + 1, nops + 1
            w, _r = atom()
            v, r = (v / w if op == "div" else v * w), False
        return v, r

    def add():
        nonlocal pos, nops
        v, r = mul()
        while peek() in ("add", "sub"):
            op = toks[pos].kind
            pos, nops = pos + 1, nops + 1
            w, r2 = mul()
            if r != r2:                                                          # an amount and a rate cannot be added
                raise _Bad
            v = v + w if op == "add" else v - w
        return v, r
    try:
        v, r = add()
    except (_Bad, DivisionByZero, InvalidOperation):
        return None
    return (v, r, operands, nops) if pos == len(toks) and v >= 0 else None


def _left(toks, i):
    """the expression that ends just before toks[i]."""
    a = i
    while a and toks[a - 1].kind in _MATH:
        a -= 1
    j = a
    while j and toks[j - 1].kind == "word":
        j -= 1
    if j < a and j and toks[j - 1].kind in _OPS:                                 # 'x + neno 3 x 4 =': the equation as written has another term
        return None
    opened = []
    for j in range(a, i):                                                        # 'TZS 217,000 (6,200,000 x 3.5% =': the equation starts inside the bracket that is still open
        if toks[j].kind == "lp":
            opened.append(j)
        elif toks[j].kind == "rp" and opened:
            opened.pop()
    if opened:
        if opened[-1] > a and toks[opened[-1] - 1].kind in _OPS:
            return None
        a = opened[-1] + 1
    return _parse(toks[a:i])


def _right(toks, i):
    """the expression that starts just after toks[i]."""
    b = i + 1
    while b < len(toks) and toks[b].kind in _MATH:
        b += 1
    run = toks[i + 1:b]
    if b < len(toks) and toks[b].kind == "word" and toks[b].value in _SCALE:     # '= 217,000 milioni'
        return None
    while run and (run[-1].kind in _OPS | {"lp", "of"} or (run[-1].kind == "rp" and sum(t.kind == "rp" for t in run) > sum(t.kind == "lp" for t in run))):
        run = run[:-1]
    return _parse(run)


def read(reply, texts):
    """-> (accepted, wrong). accepted: values of verified equations (the result, and operands the texts state in words). wrong: [(stated result, recomputed)] of equations that do not compute."""
    toks = _tokens(reply)
    eqs = [i for i, t in enumerate(toks) if t.kind == "eq"]
    if not eqs:
        return set(), []
    plain, pct = stated(texts)
    accepted, wrong = set(), []
    for i in eqs:
        left, right = _left(toks, i), _right(toks, i)
        if not left or not right or left[1] != right[1] or not (left[3] or right[3]):
            continue
        work, res = (left, right) if left[3] else (right, left)
        if work[0] != res[0]:
            wrong.append((res[0] * 100 if res[1] else res[0], work[0] * 100 if res[1] else work[0]))
        elif res[3] == 0 and all(v in (pct if rate else plain) for v, rate in work[2]):
            accepted.add(res[2][0][0])
            (pct if res[1] else plain).add(res[2][0][0])                          # proved: a LATER equation may use it
            accepted |= {v for v, _rate in work[2]}
    return accepted, wrong


def settle(reply, texts):
    """the callers' form -> (accepted figures, figures of false equations), both as text in `norm` form."""
    ok, wrong = read(reply, texts)
    bad = {norm(s) for s, _c in wrong}
    return {norm(v) for v in ok} - bad, sorted(bad)
