# -*- coding: utf-8 -*-
"""v21 REAL-USER REGISTER DETECTOR (plan section A "real-user-register floors", B3; T3 step 1). Pure text rules over a QUESTION; no model, no network, no import-time work (R40).
A question is REAL-USER register when a person typing fast on a phone would write it: colloquial amounts ("laki mbili na nusu", "elfu 50", "300k"), slang, typos, elongation, chat abbreviations (STRONG signals: one is enough); or two WEAK signals together (English loan word, fragment, lowercase with no punctuation, casual opener) with no formal marker. FORMAL markers ("Je,", "kwa mujibu", "kifungu") hold weak signals back and never a strong one.
THE TYPO SIGNAL NEEDS A LEXICON ({word: count} of every word seen >= 3 times in the corpus (answers, facts AND questions, so a rare legitimate word that recurs is KNOWN and never a typo); `eval/controls/v21_phase1/register_lexicon.json`, built by v21_register_measure.py). Without one it makes NO typo claim. A token is a typo when it is not in the lexicon (so seen at most twice), is 5+ letters, and is one edit (insert / delete / substitute / adjacent swap) from a lexicon word of count >= NEIGHBOUR_MIN (8)."""
import re

_WORD = r"(?:moja|mbili|tatu|nne|tano|sita|saba|nane|tisa|kumi|\d+)"
COLLOQUIAL_AMOUNT = re.compile(
    r"\blaki\s+(?:" + _WORD + r"|nusu)\b|\bnusu\s+(?:laki|milioni)\b|\bmilioni\s+" + _WORD + r"\b|\belfu\s+" + _WORD + r"\b|\bmia\s+" + _WORD + r"\b"
    r"|\b\d+\s?k\b|\bbuku\b|\bndoo\b|\bmil\s?\d+\b|\bmilioni?\s+\d", re.I)
SLANG = ("mambo", "poa", "boss", "bro", "aisee", "dah", "niaje", "mzee", "kaka", "bana", "wakubwa", "braza", "oya", "mdau", "jamani", "mchongo", "mwanangu", "nisadie", "nisaidie bro", "dada")
_SLANG_RE = re.compile(r"\b(?:" + "|".join(re.escape(s) for s in SLANG) + r")\b", re.I)
CHAT_ABBREV = re.compile(r"\b(?:pls|plz|thx|tnx|cz|coz|btw|okey)\b", re.I)
ELONGATION = re.compile(r"([a-z])\1{2,}", re.I)
LOANWORDS = ("invoice", "receipt", "business", "salary", "payroll", "staff", "supplier", "customer", "stock", "profit", "loan", "account", "online", "license", "licence", "return", "manager", "cash", "deposit", "withdraw", "bill", "tax", "shop", "employee", "employer", "company", "overtime", "contract", "register", "registration", "deadline", "penalty", "fine", "income", "sales", "order", "delivery", "payment", "number")
_LOAN_RE = re.compile(r"\b(?:" + "|".join(LOANWORDS) + r")s?\b", re.I)
CASUAL_OPENER = re.compile(r"^\s*(?:naomba\s+(?:kuuliza|msaada|kujua)|samahani|habari|hello|hi\b|hey|salamu|nisaidie|nisadie)", re.I)
FORMAL_MARKERS = (r"^\s*je,", r"\bkwa mujibu\b", r"\bkifungu\b", r"\bvifungu\b", r"\bkulingana na sheria\b", r"\bkisheria\b", r"\bsheria ya\b", r"\bkanuni\b", r"\bmlipakodi\b", r"\bkamishna\b", r"\bnini maana\b")
_FORMAL_RE = [re.compile(p, re.I) for p in FORMAL_MARKERS]
NEIGHBOUR_MIN = 15                                                                     # a lexicon word must be this common to count as the word a slip was aimed at
_TOKEN = re.compile(r"[a-zA-Z']+")


def _edit_pos(a, b):
    """(first, last) index in the LONGER-or-equal word `a`'s frame where a and b differ by exactly one insert / delete / substitute / adjacent swap; None otherwise."""
    if a == b or abs(len(a) - len(b)) > 1:
        return None
    if len(a) < len(b):
        a, b = b, a
    i = 0
    while i < len(b) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        if a[i + 1:] == b[i + 1:]:
            return i, i
        if i + 1 < len(a) and a[i] == b[i + 1] and a[i + 1] == b[i] and a[i + 2:] == b[i + 2:]:
            return i, i + 1
        return None
    return (i, i) if a[i + 1:] == b[i:] else None


def _is_slip(token, word):
    """a one-edit difference counts as a TYPING SLIP only inside the stem: an edit within the first two letters or on the final letter is Swahili morphology (ni-/na-/ki-, a/e/i endings) and is not a slip."""
    pos = _edit_pos(token, word)
    if pos is None:
        return False
    longest = max(len(token), len(word))
    return pos[0] >= 2 and pos[1] < longest - 1


_INDEX = {}                                                                           # id(lexicon) -> (lexicon, {deletion variant: [words]}); a cache, filled on first use, never at import


def _variants(w):
    return {w} | {w[:i] + w[i + 1:] for i in range(len(w))}


def _index(lexicon):
    hit = _INDEX.get(id(lexicon))
    if hit is not None and hit[0] is lexicon:
        return hit[1]
    idx = {}
    for w, c in lexicon.items():
        if c >= NEIGHBOUR_MIN and len(w) >= 5:
            for v in _variants(w):
                idx.setdefault(v, []).append(w)
    _INDEX[id(lexicon)] = (lexicon, idx)
    return idx


def typos(tokens, lexicon):
    """tokens that look like a one-edit slip of a lexicon word. Empty (no claim) when there is no lexicon. A token IN the lexicon still counts when a neighbour is at least 10x commoner (a typo that recurs in the corpus is rare next to the word it was aimed at)."""
    if not lexicon:
        return []
    idx = _index(lexicon)
    out = []
    for t in tokens:
        tl = t.lower()
        if len(tl) < 5 or not tl.isalpha():
            continue
        own = lexicon.get(tl, 0)
        if own >= NEIGHBOUR_MIN:
            continue
        cands = set()
        for v in _variants(tl):
            cands.update(idx.get(v, ()))
        if any(lexicon[w] >= max(NEIGHBOUR_MIN, 10 * own) and _is_slip(tl, w) for w in cands):
            out.append(t)
    return out


def detect(question, lexicon=None):
    """-> {'verdict': 'real_user' | 'formal', 'strong': [...], 'weak': [...], 'formal': [...]}. Deterministic and total (any string)."""
    q = question or ""
    toks = _TOKEN.findall(q)
    strong, weak, formal = [], [], []
    if COLLOQUIAL_AMOUNT.search(q):
        strong.append("colloquial_amount")
    if _SLANG_RE.search(q):
        strong.append("slang")
    if typos(toks, lexicon):
        strong.append("typo")
    if ELONGATION.search(q):
        strong.append("elongation")
    if CHAT_ABBREV.search(q):
        strong.append("chat_abbrev")
    loans = {m.group(0).lower().rstrip("s") for m in _LOAN_RE.finditer(q)}
    if len(loans) >= 2:
        strong.append("code_mix")
    elif loans:
        weak.append("loanword")
    if 0 < len(toks) <= 4:
        weak.append("fragment")
    st = q.strip()
    if st and st[0].islower() and "?" not in st and "." not in st:
        weak.append("lowercase_nopunct")
    if CASUAL_OPENER.search(q):
        weak.append("casual_opener")
    formal = [p.pattern.replace(r"\b", "").replace(r"^\s*", "") for p in _FORMAL_RE if p.search(q)]
    real = bool(strong) or (len(weak) >= 2 and not formal)
    return {"verdict": "real_user" if real else "formal", "strong": strong, "weak": weak, "formal": formal}
