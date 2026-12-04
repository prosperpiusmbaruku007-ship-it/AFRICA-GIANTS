# -*- coding: utf-8 -*-
"""RELATIVE FOLLOW-UPS ON STORED SLOTS (founder 2026-12-04; specimen: hold-out v2 H2_B01 turn 2).

"nna wafanyakazi 9, SDL inanihusu?" -> "Hapana ... 9". Then a relative follow-up ("... mmoja zaidi"): the answer must use 9 + 1 = 10 (SDL applies). v2 answered on 9 again, confidently, because the follow-up states a CHANGE
to a stored value and nothing applied it. This module reads that change deterministically (no model): "mmoja zaidi", "wawili zaidi", "nikiongeza 3", "nikipunguza mmoja", "nusu yake".

Pure and conservative. It returns an update only when ALL hold, and None otherwise (the message then goes through the normal v2 path, unchanged):
- the whole message is the relative phrase (a short message; no other content);
- exactly one direction is stated (possibly twice: 'nikiajiri mmoja zaidi') (an add word, a subtract word, "zaidi", "pungufu"), or it is a "nusu" (half);
- the number is a pure number phrase the existing Swahili number parser reads;
- the slot it applies to is unambiguous AND already stored: a plain small count is a headcount only on the SDL topic; a money figure ("laki", "elfu", "milioni", "mshahara") is the salary on
  PAYE / NSSF / WCF and the payroll total on SDL; "nusu yake" halves the slot the topic uses;
- the result is a whole number >= 0 (a count) or > 0 (money). Half of an odd headcount is NOT rounded: None.
It never invents a value: with no stored slot, nothing happens.
"""
import re
from decimal import Decimal

from chike import swahili_numbers as swn

_ADD_VERBS = {"nikiajiri", "nikiongeza", "nikiwaongeza", "nikiwaajiri", "nikiongezea", "nikiongezewa"}
_SUB_VERBS = {"nikipunguza", "nikiondoa", "nikiwapunguza", "nikimpunguza", "nikimwondoa", "nikiwaondoa"}
_AFTER = {"zaidi": 1, "pungufu": -1}
_PEOPLE = {"wafanyakazi", "wafanyakayi", "wafanyikazi", "waajiriwa", "watu", "mtu", "mfanyakazi", "wengine"}
_NOISE = {"kwa", "mshahara", "je", "sasa", "basi"}
_HALF_OK = {"nikipunguza", "nusu", "yake", "ya", "hiyo", "hivyo", "hao", "je", "sasa"}
_DIGITS = re.compile(r"\d[\d,.]*")
_MONEY_WORDS = set(swn.BIG_SCALE)
_MAX_TOKENS = 7
_SALARY_TOPICS = ("paye", "nssf", "wcf")


def _tokens(text):
    t = re.sub(r"[?!.,;:]+", " ", (text or "").lower()).strip()
    return t.split()


def _number(rest):
    """(value, is_money_word) for a pure number phrase, else (None, False)."""
    if not rest:
        return None, False
    money_word = any(x in _MONEY_WORDS for x in rest)
    if len(rest) == 1 and _DIGITS.fullmatch(rest[0]):
        raw = rest[0].replace(",", "")
        return (int(raw), False) if raw.isdigit() else (None, False)
    if not all(x in swn.NUMBER_TOKENS or _DIGITS.fullmatch(x) for x in rest):
        return None, False
    if any(_DIGITS.fullmatch(x) for x in rest) and not money_word:
        return None, False                      # digits mixed with spelled words and no scale word: ambiguous, read nothing
    if money_word:
        vals = swn.parse_amounts(" ".join(rest))
        return (int(vals[0]), True) if len(vals) == 1 else (None, False)
    v = swn._value(rest)
    return (int(v), False) if v and v == int(v) else (None, False)


def update(text, slots, topic):
    """The relative update this message states, or None. Returns {"slot", "old", "new", "op"} and never mutates `slots`."""
    toks = _tokens(text)
    if not toks or len(toks) > _MAX_TOKENS or not topic:
        return None
    # --- HALF: "nusu yake" ---
    if "nusu" in toks and set(toks) <= _HALF_OK:
        slot = "employee_count" if topic == "sdl" else "salary_one_employee" if topic in _SALARY_TOPICS else None
        old = (slots or {}).get(slot) if slot else None
        if old is None or old <= 0:
            return None
        new = Decimal(old) / 2
        if new != new.to_integral_value() or (slot != "employee_count" and new < 1):
            return None
        return {"slot": slot, "old": old, "new": int(new), "op": "half"}
    # --- ADD / SUBTRACT ---
    dirs = [1 for x in toks if x in _ADD_VERBS] + [-1 for x in toks if x in _SUB_VERBS] + [_AFTER[x] for x in toks if x in _AFTER]
    if len(set(dirs)) != 1:                      # "nikiajiri ... zaidi" states one direction twice; an add AND a subtract word is ambiguous
        return None
    sign = dirs[0]
    people = any(x in _PEOPLE for x in toks)
    rest = [x for x in toks if x not in _ADD_VERBS and x not in _SUB_VERBS and x not in _AFTER and x not in _PEOPLE and x not in _NOISE]
    n, money_word = _number(rest)
    if n is None or n <= 0:
        return None
    money = money_word or "mshahara" in toks or n >= 10000
    if money and people:
        return None
    if money:
        slot = "salary_one_employee" if topic in _SALARY_TOPICS else "payroll_total" if topic == "sdl" else None
    else:
        slot = "employee_count" if topic == "sdl" else None     # a headcount only changes the SDL answer; on PAYE / NSSF / WCF a bare small number is not a wage change
    old = (slots or {}).get(slot) if slot else None
    if old is None:
        return None
    new = old + sign * n
    if new < (0 if slot == "employee_count" else 1):
        return None
    return {"slot": slot, "old": old, "new": new, "op": "add" if sign > 0 else "subtract"}
