# -*- coding: utf-8 -*-
"""Automatic typo / variant / number-word generator for the conversation suite (2026-12-02). DETERMINISTIC (seeded): the same seed always produces the same variants, so the suite is reproducible.

Why a generator and not a longer list: closing one misspelling closes ONE misspelling (R33: a variant set validated against variants of its own design measures the generator, not the phenomenon). The operations
below are systematic, and every operation is named, so a result can say WHICH kind of variation the system fails on instead of "typos".

Operations (each applied to a KEY TERM found in a user turn):
  drop_vowel        wafanyakazi -> wafanykazi          (the commonest real typo: one vowel lost)
  swap_adjacent     mshahara -> mshaahra               (two neighbouring letters transposed)
  double_letter     kodi -> koddi                      (a repeated key)
  drop_letter       wafanyakazi -> wafanyakai          (one consonant lost)
  substitute        wafanyakazi -> wafanyakayi         (the 2026-11-30 demo typo: z -> y, a neighbour on the row)
  truncate          leseni -> lesen, mshahara -> mshara (the SMS-style cut)
  digraph           dh->z, th->s, gh->g (orthographic variants of Swahili digraphs)
  split / join      wafanyakazi -> wafanya kazi, ada ya mwaka -> adayamwaka
  case_noise        SDL -> Sdl / sdl / S.D.L           (case and punctuation)
  code_mix          wafanyakazi -> staff / employees / watu, mshahara -> salary / payroll (Swahili-English switching)
  number_form       6 <-> sita, 12 <-> kumi na mbili, 8,000,000 <-> 8000000 <-> milioni 8 <-> 8m, 500,000 <-> laki tano <-> 500k
"""
import random
import re

KEY_TERMS = [
    "wafanyakazi", "mshahara", "mishahara", "leseni", "kodi", "michango", "malipo", "kiasi", "ngapi", "natakiwa", "nalipa", "inanihusu", "kizingiti", "usajili", "biashara", "mapato", "mauzo", "mwezi", "wangapi",
]
CODE_MIX = {
    "wafanyakazi": ["staff", "employees", "watu", "wafanyakazi wangu"], "mshahara": ["salary", "payroll", "mshara"], "mishahara": ["salaries", "payroll", "mishara"],
    "leseni": ["license", "lesen"], "kodi": ["tax", "ushuru"], "michango": ["contributions"], "biashara": ["business", "biz"], "mapato": ["income", "revenue"], "mauzo": ["sales"],
    "ngapi": ["how much", "kiasi gani"], "natakiwa": ["inatakiwa", "ni lazima nilipe"], "mwezi": ["month"],
}
NUMBER_WORDS = {1: "moja", 2: "mbili", 3: "tatu", 4: "nne", 5: "tano", 6: "sita", 7: "saba", 8: "nane", 9: "tisa", 10: "kumi", 11: "kumi na moja", 12: "kumi na mbili", 15: "kumi na tano", 20: "ishirini"}
VOWELS = "aeiou"
NEIGHBOUR = {"z": "y", "y": "z", "a": "e", "e": "a", "i": "u", "u": "i", "o": "u", "s": "z", "h": "g", "m": "n", "n": "m", "k": "g", "t": "d", "d": "t"}


def drop_vowel(w, rng):
    idx = [i for i, c in enumerate(w) if c in VOWELS and 0 < i < len(w) - 1]
    if not idx:
        return None
    i = rng.choice(idx)
    return w[:i] + w[i + 1:]


def swap_adjacent(w, rng):
    if len(w) < 4:
        return None
    i = rng.randrange(1, len(w) - 2)
    return w[:i] + w[i + 1] + w[i] + w[i + 2:] if w[i] != w[i + 1] else None


def double_letter(w, rng):
    i = rng.randrange(1, len(w))
    return w[:i] + w[i] + w[i:]


def drop_letter(w, rng):
    if len(w) < 5:
        return None
    i = rng.randrange(1, len(w) - 1)
    return w[:i] + w[i + 1:]


def substitute(w, rng):
    idx = [i for i, c in enumerate(w) if c in NEIGHBOUR and i > 0]
    if not idx:
        return None
    i = rng.choice(idx)
    return w[:i] + NEIGHBOUR[w[i]] + w[i + 1:]


def truncate(w, rng):
    return w[:-1] if len(w) >= 5 and rng.random() < 0.5 else (w[:-2] if len(w) >= 6 else None)


def digraph(w, rng):
    out = w.replace("dh", "z").replace("th", "s").replace("gh", "g")
    return out if out != w else None


def split_word(w, rng):
    if w == "wafanyakazi":
        return "wafanya kazi"
    return None


def case_noise(w, rng):
    return rng.choice([w.upper(), w.capitalize()]) if len(w) <= 4 else None


WORD_OPS = {"drop_vowel": drop_vowel, "swap_adjacent": swap_adjacent, "double_letter": double_letter, "drop_letter": drop_letter, "substitute": substitute,
            "truncate": truncate, "digraph": digraph, "split": split_word}


def apply_word_op(text, op, rng):
    """Apply ONE named operation to ONE key term found in `text`. (new_text, term) or None when nothing could be changed."""
    found = [t for t in KEY_TERMS if re.search(rf"\b{t}\b", text, flags=re.I)]
    rng.shuffle(found)
    for term in found:
        new = WORD_OPS[op](term, rng)
        if new and new != term:
            return re.sub(rf"\b{term}\b", new, text, count=1, flags=re.I), term
    return None


def code_mix(text, rng):
    found = [t for t in CODE_MIX if re.search(rf"\b{t}\b", text, flags=re.I)]
    if not found:
        return None
    t = rng.choice(found)
    return re.sub(rf"\b{t}\b", rng.choice(CODE_MIX[t]), text, count=1, flags=re.I), t


def number_form(text, rng):
    """Swap one number's representation: 6 -> sita, sita -> 6, 8,000,000 -> 8000000 / milioni 8 / 8m, 500,000 -> laki tano / 500k."""
    m = re.search(r"\b(\d{1,3}(?:,\d{3})+|\d+)\b", text)
    if m:
        raw = m.group(1)
        n = int(raw.replace(",", ""))
        choices = []
        if n in NUMBER_WORDS:
            choices.append(NUMBER_WORDS[n])
        if "," in raw:
            choices.append(str(n))
        if n % 1_000_000 == 0 and n >= 1_000_000:
            choices += [f"milioni {n // 1_000_000}", f"{n // 1_000_000}m"]
        if n % 100_000 == 0 and 100_000 <= n < 1_000_000:
            choices += [f"laki {NUMBER_WORDS.get(n // 100_000, str(n // 100_000))}", f"{n // 1000}k"]
        if choices:
            return text[:m.start()] + rng.choice(choices) + text[m.end():], raw
    for n, w in NUMBER_WORDS.items():
        mm = re.search(rf"\b{w}\b", text)
        if mm:
            return text[:mm.start()] + str(n) + text[mm.end():], w
    return None


ALL_OPS = list(WORD_OPS) + ["code_mix", "number_form", "case_noise_levy"]


def make_variant(text, op, rng):
    """(variant_text, detail) or None."""
    if op in WORD_OPS:
        r = apply_word_op(text, op, rng)
        return (r[0], f"{op}:{r[1]}") if r else None
    if op == "code_mix":
        r = code_mix(text, rng)
        return (r[0], f"code_mix:{r[1]}") if r else None
    if op == "number_form":
        r = number_form(text, rng)
        return (r[0], f"number_form:{r[1]}") if r else None
    if op == "case_noise_levy":
        m = re.search(r"\b(SDL|NSSF|PAYE|WCF|VAT|EFD)\b", text)
        if not m:
            return None
        alt = rng.choice([m.group(1).lower(), m.group(1).capitalize(), ".".join(m.group(1))])
        return text[:m.start()] + alt + text[m.end():], f"case_noise:{m.group(1)}"
    return None


def variants_of(text, seed, n=6):
    """Up to n DISTINCT variants of `text`, each from a different operation where possible. Deterministic in (text, seed)."""
    rng = random.Random(f"{seed}:{text}")
    ops = ALL_OPS[:]
    rng.shuffle(ops)
    out, seen = [], {text}
    for op in ops:
        r = make_variant(text, op, rng)
        if r and r[0] not in seen:
            seen.add(r[0])
            out.append(r)
        if len(out) >= n:
            break
    return out
