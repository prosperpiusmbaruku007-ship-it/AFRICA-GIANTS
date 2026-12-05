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


def _slang_amount(n, scale):
    """"450k" -> 450,000; "1.5m" / "2,5m" -> 1,500,000 / 2,500,000 (a ONE-or-TWO-digit tail after a separator is a DECIMAL); "1,500k" -> 1,500,000 (a 3-digit tail is thousands grouping). Before 2026-12-05 the
    separator was simply deleted, so "TZS 1.5m" grounded 15,000,000 (founder-approved U05 fix). None when it is not a number."""
    n = n.strip()
    if re.fullmatch(r"\d+", n):
        return int(n) * scale
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", n):
        return int(re.sub(r"[.,]", "", n)) * scale
    if re.fullmatch(r"\d+[.,]\d{1,2}", n):
        whole, frac = re.split(r"[.,]", n)
        return int(whole) * scale + int(frac) * scale // (10 ** len(frac))
    return None


def _ints_in(text):
    low = text.lower()
    out = set()
    for run in _DIGIT_RUNS.findall(low):
        d = re.sub(r"[,. ]", "", run)
        if d.isdigit():
            out.add(int(d))
    for n, u in _K_SLANG.findall(low):
        v = _slang_amount(n, _SCALE[u])
        if v is not None:
            out.add(v)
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


_WAGE_FUZZY = ["mshahara", "mishahara", "salary", "salaries", "wage", "wages", "payroll"]
_NON_WAGE = ["mtaji", "faida", "mauzo", "mapato", "invoice", "bei", "thamani", "deni", "akiba", "risiti", "gharama", "profit", "sales", "revenue", "capital", "loan", "savings", "hisa", "mzunguko", "kodi"]
_FIRST_PERSON = re.compile(r"\b(?:nina|nna|tuna|tuko|tupo|nipo|wangu|wetu|yangu|yetu|langu|letu|mimi|my|our|we|i)\b", re.IGNORECASE)
_SDL_NAMED = re.compile(r"\bs\.?\s?d\.?\s?l\b", re.IGNORECASE)


def _window(value, text, before, after):
    low = (text or "").lower()
    flat = re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", low)          # "800,000" / "1,200,000" are ONE number
    flat = re.sub(r"\b(\d+)\s?k\b", lambda m: str(int(m.group(1)) * 1000), flat)             # "500k"
    flat = re.sub(r"\b(\d+)\s?m\b", lambda m: str(int(m.group(1)) * 1000000), flat)          # "8m"
    toks = re.findall(r"[a-z0-9]+", flat)
    for i, t in enumerate(toks):
        if t.isdigit() and int(t) == value:
            return toks[max(0, i - before): i + after + 1]
    return []


def wage_word_near(value, text):
    """True when `value` sits within four tokens of a word CLOSE to a wage word ('mshahhara', 'mshagara', 'salary') and within five tokens of NO non-wage base word (mtaji, faida, mauzo, bei...).
    Used ONLY to recover a wage v1's wage-evidence check missed because of a typo; the non-wage list is the guard against laundering a profit / capital / price into a wage."""
    win = _window(value, text, 4, 4)
    if not win:
        return False
    wide = _window(value, text, 5, 5)
    if any(difflib.get_close_matches(w, _NON_WAGE, n=1, cutoff=0.8) for w in wide if not w.isdigit() and len(w) >= 3):
        return False
    return any(difflib.get_close_matches(w, _WAGE_FUZZY, n=1, cutoff=0.74) for w in win if not w.isdigit() and len(w) >= 4)


def first_person(text):
    return bool(_FIRST_PERSON.search(text or ""))


def sdl_named(text):
    return bool(_SDL_NAMED.search(text or ""))


def levy_named(topic, text):
    return bool(re.search(r"\b" + r"\.?\s?".join(topic) + r"\b", (text or "").lower()))
