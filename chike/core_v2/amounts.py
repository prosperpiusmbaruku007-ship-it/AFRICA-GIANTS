# -*- coding: utf-8 -*-
"""CHIKE v2 AMOUNTS (deterministic, additive): a conservative reader for Swahili NUMBER-WORD forms of money and headcounts. NEVER GUESSES: a span is read only when the whole span matches the grammar below; anything else that looks like a number word next to a scale word is
reported as AMBIGUOUS (no value). It reads WORD forms only; digit and 'k'/'m' slang forms stay with chike.core_v2.validate (`_ints_in`), which this module does not re-implement.

GRAMMAR (scale-first, as Swahili writes it; `na` = and):
  amount   := scale_term ( "na" scale_term )* ( "na" fraction )?        scale terms in strictly DECREASING scale (milioni > laki > elfu)
  scale_term := SCALE multiplier                                           SCALE in {milioni 1,000,000; laki 100,000; elfu 1,000}
  multiplier := digits ( "." | "," digits )?  |  number-word-phrase       "laki 4", "milioni 1.5", "elfu hamsini", "milioni sabini na mbili", "elfu mia mbili na hamsini"
  number-word-phrase := ("mia" unit ("na" tens ("na" unit)?)? ) | tens ("na" unit)? | unit        1..999
  fraction := "nusu" (0.5) | "robo" (0.25)  applied to the LAST scale term ("laki 4 na nusu" = 450,000; "milioni 2 na robo" = 2,250,000)
  also    := "nusu" SCALE ("nusu milioni" = 500,000)  |  SCALE "na nusu" with no multiplier ("laki na nusu" = 150,000; "milioni na nusu" = 1,500,000)
AMBIGUOUS (value None): a number word BEFORE a scale word ("tano elfu", "mia tano elfu"), a number word or digit directly AFTER a finished scale chain with no `na` ("laki tano elfu"), "elfu mia tano" (1,500 or 500,000), a bare scale word with no multiplier and no fraction ("laki", "milioni"), a multiplier above 999.
HEADCOUNT: `read_headcount(text)` = a whole number (digits up to 3 characters, or words 0-99) ADJACENT to a people noun (only filler words such as `wangu`, `ni`, `tu` between them; the noun is matched with the same typo tolerance as chike.core_v2.validate), `sina wafanyakazi` = 0.
  No value (None) when: an approximation word precedes it ("kama", "karibu", "takriban", "zaidi ya", "chini ya"); two different counts, or a second people-class number word ("wanne wanaofuata"), or "wengine" + a number, appear; the number sits inside a money phrase (after a scale word, or before k / m / elfu / TZS / dola);
  it is a decimal or a grouped number; the count changes over time (two months named, "kufikia", "nikaongeza"); or `sina` + people noun + a number contradicts itself.
SEMANTICS (W4, 2026-12-20): a SUPPLEMENT. It never overrides a value chike.swahili_numbers / chike.core_v2.validate already read (measured: 0 disagreements on every non-sealed suite text); it supplies a value only where they read nothing, and returns no value for anything ambiguous.
NOT WIRED into the pipeline: nothing calls this module yet; wiring it into frame slots / engines is a separate change with its own re-measurement (R16: nothing is live until deployed and checked).
Every returned value is exactly the value of its span, which `Reading.span` holds: nothing is added, rounded or inferred."""
import difflib
import re
from collections import namedtuple
from decimal import Decimal

Reading = namedtuple("Reading", "value span kind")      # value: int | None (None = ambiguous, never a guess); kind: "amount" | "ambiguous"

UNITS = {"moja": 1, "mmoja": 1, "mbili": 2, "wawili": 2, "tatu": 3, "watatu": 3, "nne": 4, "wanne": 4, "tano": 5, "watano": 5, "sita": 6, "wasita": 6, "saba": 7, "wasaba": 7, "nane": 8, "wanane": 8, "tisa": 9, "watisa": 9}
TENS = {"kumi": 10, "ishirini": 20, "thelathini": 30, "arobaini": 40, "hamsini": 50, "sitini": 60, "sabini": 70, "themanini": 80, "tisini": 90}
SCALES = {"milioni": 1000000, "laki": 100000, "elfu": 1000}
FRACTIONS = {"nusu": Decimal("0.5"), "robo": Decimal("0.25")}
PEOPLE = ("wafanyakazi", "wafanyikazi", "waajiriwa", "watu", "vibarua", "wafanyabiashara", "employees", "staff", "workers")
APPROX = {"kama", "karibu", "takriban", "zaidi", "chini", "approx", "around", "about"}
_TOK = re.compile(r"[a-z]+|\d+(?:[.,]\d+)*", re.I)
_DIGITS = re.compile(r"^\d+(?:[.,]\d{1,2})?$")


def _is_people(w):
    """A people noun, tolerant of the typos v1's own validator tolerates (difflib cutoff 0.74, length >= 4; 'matawi' = branches must NOT match)."""
    return w in PEOPLE or (len(w) >= 4 and not w.isdigit() and bool(difflib.get_close_matches(w, list(PEOPLE), n=1, cutoff=0.74)))


def _toks(text):
    return [(m.group(0).lower(), m.start(), m.end()) for m in _TOK.finditer(text or "")]


def _small(tokens, i):
    """Number-word phrase 1..999 (or a digit multiplier) starting at tokens[i] -> (value: Decimal, next_index) or None."""
    if i >= len(tokens):
        return None
    w = tokens[i][0]
    if _DIGITS.match(w):
        return Decimal(w.replace(",", ".")), i + 1
    total, j = Decimal(0), i
    if w == "mia":
        if j + 1 < len(tokens) and tokens[j + 1][0] in UNITS:
            total, j = Decimal(100 * UNITS[tokens[j + 1][0]]), j + 2
        else:
            return None
        rest = True
    else:
        rest = False
    # tens / units, optionally joined by 'na'
    def take(j, total):
        if j < len(tokens) and tokens[j][0] in TENS:
            total += TENS[tokens[j][0]]; j += 1
            if j + 1 < len(tokens) and tokens[j][0] == "na" and tokens[j + 1][0] in UNITS:
                total += UNITS[tokens[j + 1][0]]; j += 2
            return j, total, True
        if j < len(tokens) and tokens[j][0] in UNITS:
            return j + 1, total + UNITS[tokens[j][0]], True
        return j, total, False
    if rest:                                         # "mia mbili na hamsini (na tatu)"
        if j + 1 < len(tokens) and tokens[j][0] == "na":
            j2, t2, ok = take(j + 1, total)
            if ok:
                return Decimal(t2), j2
        return Decimal(total), j
    j2, t2, ok = take(j, Decimal(0))
    return (Decimal(t2), j2) if ok else None


def _fraction(tokens, i):
    if i + 1 < len(tokens) and tokens[i][0] == "na" and tokens[i + 1][0] in FRACTIONS:
        return FRACTIONS[tokens[i + 1][0]], i + 2
    return None


def read_amounts(text):
    """-> list of Reading, in text order. PURE. Only number-WORD scale forms; see the module docstring."""
    t = _toks(text)
    out, i, n = [], 0, len(t)
    while i < n:
        w = t[i][0]
        # "nusu milioni" / "nusu laki"
        if w == "nusu" and i + 1 < n and t[i + 1][0] in SCALES:
            out.append(Reading(int(FRACTIONS["nusu"] * SCALES[t[i + 1][0]]), text[t[i][1]:t[i + 1][2]], "amount")); i += 2; continue
        if w in SCALES:
            start, scale, j = t[i][1], SCALES[w], i + 1
            # a number word / digit directly BEFORE the scale word (English order) is ambiguous
            if i > 0 and (t[i - 1][0] in UNITS or t[i - 1][0] in TENS or t[i - 1][0] == "mia") and not (i > 1 and t[i - 2][0] in SCALES):
                out.append(Reading(None, text[t[i - 1][1]:t[i][2]], "ambiguous")); i += 1; continue
            if i > 0 and _DIGITS.match(t[i - 1][0]) and not (i > 1 and (t[i - 2][0] in SCALES or t[i - 2][0] == "na")):
                nxt_is_num = i + 1 < n and (t[i + 1][0] in UNITS or t[i + 1][0] in TENS or t[i + 1][0] == "mia" or _DIGITS.match(t[i + 1][0]) or t[i + 1][0] in SCALES)
                people_before = any(_is_people(t[k][0]) for k in range(max(0, i - 3), i - 1))
                if not nxt_is_num and not people_before:        # "120 milioni", "50 elfu", "2.5 milioni": digits THEN scale; "wafanyakazi 5 laki 6" is NOT 5 x laki
                    d = Decimal(t[i - 1][0].replace(",", "."))
                    out.append(Reading(int(d * scale), text[t[i - 1][1]:t[i][2]], "amount")); i += 1; continue
            if j < n and t[j][0] in SCALES:                                   # "laki laki", "milioni elfu 50": two scale words in a row
                k = j
                while k < n and (t[k][0] in SCALES or _DIGITS.match(t[k][0]) or t[k][0] in UNITS or t[k][0] in TENS or t[k][0] in ("mia", "na")):
                    k += 1
                out.append(Reading(None, text[start:t[k - 1][2]], "ambiguous")); i = k; continue
            # bare scale with fraction: "laki na nusu"
            fr = _fraction(t, j)
            if fr and not _small(t, j):
                out.append(Reading(int((Decimal(1) + fr[0]) * scale), text[start:t[fr[1] - 1][2]], "amount")); i = fr[1]; continue
            m = _small(t, j)
            if m is None:
                out.append(Reading(None, text[start:t[i][2]], "ambiguous")); i += 1; continue
            if w == "elfu" and m[0] >= 100 and t[j][0] == "mia":
                out.append(Reading(None, text[start:t[m[1] - 1][2]], "ambiguous")); i = m[1]; continue      # "elfu mia tano": 1,500 or 500,000
            if m[0] > 999:
                out.append(Reading(None, text[start:t[m[1] - 1][2]], "ambiguous")); i = m[1]; continue
            total, j, last = m[0] * scale, m[1], scale
            while True:                               # "na" + smaller scale term
                if j + 1 < n and t[j][0] == "na" and t[j + 1][0] in SCALES and SCALES[t[j + 1][0]] < last:
                    s2 = SCALES[t[j + 1][0]]
                    m2 = _small(t, j + 2)
                    if m2 is None or m2[0] > 999:
                        break
                    if t[j + 1][0] == "elfu" and t[j + 2][0] == "mia":             # "milioni tatu na elfu mia mbili": 3,001,200 or 3,200,000
                        out.append(Reading(None, text[start:t[m2[1] - 1][2]], "ambiguous")); i = m2[1]; total = None; break
                    total += m2[0] * s2; last, j = s2, m2[1]
                    continue
                break
            if total is None:
                continue
            fr = _fraction(t, j)
            if fr:
                total += fr[0] * last; j = fr[1]
            # a number word / digit glued on after a finished chain (no 'na'): ambiguous
            if j < n and (t[j][0] in UNITS or t[j][0] in TENS or t[j][0] in SCALES or t[j][0] == "mia" or _DIGITS.match(t[j][0])) and j > 0 and t[j - 1][0] != "na":
                out.append(Reading(None, text[start:t[j][2]], "ambiguous")); i = j + 1; continue
            out.append(Reading(int(total), text[start:t[j - 1][2]], "amount")); i = j; continue
        i += 1
    return out


FILLER = frozenset("wangu wetu wako wake ni tu sasa hivi jumla wote wapo tuko nina tuna are is kwa ya na kuna".split())
WA_NUMBERS = frozenset(w for w in UNITS if w.startswith("wa"))        # wawili, watatu, wanne, watano, wasita, wasaba, wanane, watisa: a people-class number


def read_headcount(text):
    """-> int | None. A count ADJACENT to a people noun (only filler words between), never a guess. None when: approximation words precede it, a second people-count appears (digits or a wa- number word elsewhere), the number belongs to a money phrase,
    it is a decimal, or `sina` + a number contradicts itself. `sina wafanyakazi` alone is 0."""
    t = _toks(text)
    low = (text or "").lower()
    months = set(re.findall(r"\b(januari|februari|machi|aprili|mei|juni|julai|agosti|septemba|oktoba|novemba|desemba)\b", low))
    if len(months) >= 2 or re.search(r"\b(kufikia|nikaongeza|nikapunguza|nilipunguza|tulipunguza|tukaongeza)\b", low):
        return None                                           # a headcount that CHANGES over time is not one count
    names = [k for k, (w, _s, _e) in enumerate(t) if _is_people(w)]
    for k in names:
        if t[k - 1][0] == "sina" if k > 0 else False:
            has_num = any(_DIGITS.match(x[0]) or x[0] in UNITS or x[0] in TENS for x in t[k + 1:k + 4])
            return None if has_num else 0
    if re.search(r"\bsina\s+(?:wafanyakazi|wafanyikazi|waajiriwa|mfanyakazi)", low):
        return 0
    found = {}
    for k in names:
        for direction in (1, -1):
            a, skipped = k + direction, 0
            while 0 <= a < len(t) and skipped <= 2 and t[a][0] in FILLER:
                a += direction; skipped += 1
            if not (0 <= a < len(t)):
                continue
            if direction == -1:                               # number BEFORE the noun ("5 wafanyakazi"): the phrase must END at a, so t[a] itself has to be a number token (never skip to an earlier one)
                if not (_DIGITS.match(t[a][0]) or t[a][0] in UNITS or t[a][0] in TENS):
                    continue
                st = a
                while st - 1 >= 0 and (t[st - 1][0] in TENS or t[st - 1][0] in UNITS or t[st - 1][0] == "na"):
                    st -= 1
                a = st
            v, nxt = None, a + 1
            if _DIGITS.match(t[a][0]):
                if "." in t[a][0] or "," in t[a][0] or len(t[a][0]) > 3:
                    continue
                v = int(t[a][0])
            else:
                m = _small(t, a)
                if m and m[0] <= 99 and t[a][0] != "mia" and m[0] == int(m[0]):
                    v, nxt = int(m[0]), m[1]
            if v is None:
                continue
            if a > 0 and (t[a - 1][0] in SCALES or (a > 1 and t[a - 1][0] == "na" and t[a - 2][0] in SCALES)):
                continue                                      # inside a money phrase
            if nxt < len(t) and (t[nxt][0] in SCALES or t[nxt][0] in ("k", "m", "ml", "mil", "tzs", "tsh", "dola", "usd")):
                continue
            if (a > 0 and t[a - 1][0] in APPROX) or (a > 1 and t[a - 1][0] == "ya" and t[a - 2][0] in APPROX):
                return None                                   # "kama watano", "zaidi ya 10"
            found[a] = (v, nxt)
    vals = set(v for v, _n in found.values())
    if len(vals) != 1:
        return None
    used = set(i for a0, (_v, n0) in found.items() for i in range(a0, n0))
    if any(w in ("wengine", "wengineo", "wengineyo") for w, _s, _e in t) and any(_DIGITS.match(w) or w in UNITS or w in TENS for w, _s, _e in t[[k for k in found][0] + 1:]):
        return None                                           # "3 na wengine 4": a second group
    extra_people_numbers = [k for k, (w, _s, _e) in enumerate(t) if w in WA_NUMBERS and k not in used]
    if extra_people_numbers:
        return None                                           # a second people-count ("wanne wanaofuata", "watano wa mwisho"): the headcount is not this number
    return vals.pop()
