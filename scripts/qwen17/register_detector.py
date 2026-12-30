# -*- coding: utf-8 -*-
"""v21 REAL-USER REGISTER DETECTOR (plan section A "real-user-register floors", B3; T3 step 1). Pure text rules over a QUESTION; no model, no network, no import-time work (R40).
A question is REAL-USER register when a person typing fast on a phone would write it: colloquial amounts ("laki mbili na nusu", "elfu 50", "300k"), slang, typos, elongation, chat abbreviations (STRONG signals: one is enough); or two WEAK signals together (English loan word, fragment, lowercase with no punctuation, casual opener) with no formal marker. FORMAL markers ("Je,", "kwa mujibu", "kifungu") hold weak signals back and never a strong one.
THE TYPO SIGNAL NEEDS A LEXICON ({word: count} of every word seen >= 3 times in the corpus (answers, facts AND questions, so a rare legitimate word that recurs is KNOWN and never a typo); `eval/controls/v21_phase1/register_lexicon.json`, built by v21_register_measure.py). Without one it makes NO typo claim. A token is a typo when it is not in the lexicon (so seen at most twice), is 5+ letters, and is one edit (insert / delete / substitute / adjacent swap) from a lexicon word of count >= NEIGHBOUR_MIN (15).
TWO THINGS CLEAR A CORRECT WORD (founder / advisor validation 2026-12-28: the signal fired on `inaongeza` and `inatoza`, one edit from the commoner passives `inaongezwa` and `inatozwa`): (1) VERB MORPHOLOGY: subject + tense + relative + object prefixes on a verb stem the lexicon holds as an infinitive (`ku...` seen >= NEIGHBOUR_MIN times), with an ordinary ending; (2) the KNOWN-WORD list `register_known_words.json`: real words, each read by a person among the tokens the signal fired on. Both err towards FORMAL, the safe direction for a floor.
An ADJACENT SWAP is a slip wherever it falls in the word (`masidizi` for `msaidizi`): Swahili morphology never swaps two letters."""
import json
import os
import re

_WORD = r"(?:moja|mbili|tatu|nne|tano|sita|saba|nane|tisa|kumi|\d+)"
COLLOQUIAL_AMOUNT = re.compile(
    r"\blaki\s+(?:" + _WORD + r"|nusu)\b|\bnusu\s+(?:laki|milioni)\b|\bmilioni\s+" + _WORD + r"\b|\belfu\s+" + _WORD + r"\b|\bmia\s+" + _WORD + r"\b"
    r"|\b\d+\s?k\b|\bbuku\b|\bndoo\b|\bmil\s?\d+\b|\bmilioni?\s+\d", re.I)
SLANG = ("mambo", "poa", "boss", "bro", "aisee", "dah", "niaje", "mzee", "kaka", "bana", "wakubwa", "braza", "oya", "mdau", "jamani", "mchongo", "mwanangu", "nisadie", "nisaidie bro", "dada",
         "bosi", "aise", "asee", "jaman", "jmn", "brazza", "brada")                          # founder verdicts 2026-12-29: "bosi", and spelling variants of the words above; `bos` and `mkuu` need the address position below
_SLANG_RE = re.compile(r"\b(?:" + "|".join(re.escape(s) for s in SLANG) + r")\b", re.I)
# `mkuu` ("chief") is also a title word (mkurugenzi mkuu) and BOS is BRELA's old system, so both count only where they ADDRESS someone: opening the message (after a greeting or not), or closing a clause and not behind a title noun
_ADDRESS = re.compile(r"^\W*(?:(?:oya|habari|samahani|mambo|poa|sasa|eti|hi|hello|hey)\W+)*(?:mkuu\b|bos\b(?=\s*,|\s+(?!brela)[a-z]))|(?<!mkurugenzi )(?<!kamishna )(?<!mhasibu )(?<!mwalimu )(?<!katibu )(?<!hakimu )(?<!waziri )(?<!meneja )(?<!afisa )(?<!mkaguzi )(?<!msajili )(?<!mtendaji )(?<!wakala )\bmkuu\b(?=\s*(?:[,.?!]|$))", re.I)
CHAT_ABBREV = re.compile(r"\b(?:pls|plz|thx|tnx|cz|coz|btw|okey)\b", re.I)
ELONGATION = re.compile(r"([a-z])\1{2,}", re.I)
LOANWORDS = ("invoice", "receipt", "business", "salary", "payroll", "staff", "supplier", "customer", "stock", "profit", "loan", "account", "online", "license", "licence", "return", "manager", "cash", "deposit", "withdraw", "bill", "tax", "shop", "employee", "employer", "company", "overtime", "contract", "register", "registration", "deadline", "penalty", "fine", "income", "sales", "order", "delivery", "payment", "number")
_LOAN_RE = re.compile(r"\b(?:" + "|".join(LOANWORDS) + r")s?\b", re.I)
CASUAL_OPENER = re.compile(r"^\s*(?:naomba\s+(?:kuuliza|msaada|kujua)|samahani|habari|hello|hi\b|hey|salamu|nisaidie|nisadie)", re.I)
FORMAL_MARKERS = (r"^\s*je,", r"\bkwa mujibu\b", r"\bkifungu\b", r"\bvifungu\b", r"\bkulingana na sheria\b", r"\bkisheria\b", r"\bsheria ya\b", r"\bkanuni\b", r"\bmlipakodi\b", r"\bkamishna\b", r"\bnini maana\b")
_FORMAL_RE = [re.compile(p, re.I) for p in FORMAL_MARKERS]
NEIGHBOUR_MIN = 15                                                                     # a lexicon word must be this common to count as the word a slip was aimed at
_SWAHILI = frozenset("na ya wa kwa ni la za cha vya je nini gani ngapi mangapi wangapi lini vipi wapi yupi ipi upi zipi yangu wangu zangu langu changu yetu yake wake kama au hii hizi huu hiyo si mimi sisi nani kwenye bila ili naomba kuna sasa hapa tu kila pia bado lazima kodi biashara "
                     "kampuni mfanyakazi wafanyakazi mwajiri mwezi mwaka siku mshahara duka mwenye mmoja moja mbili hapana ndiyo ndio kaka dada jamani mzee mkuu bosi asilimia tarehe".split())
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
    """an adjacent swap is always a slip. Any other one-edit difference counts as a TYPING SLIP only inside the stem: an edit within the first two letters or on the final letter is Swahili morphology (ni-/na-/ki-, a/e/i endings) and is not a slip."""
    pos = _edit_pos(token, word)
    if pos is None:
        return False
    if pos[1] > pos[0]:
        return True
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


_SUBJECT = ("si", "ni", "u", "ha", "hu", "a", "tu", "hatu", "m", "ham", "wa", "hawa", "i", "hai", "li", "hali", "ya", "haya", "ki", "haki", "vi", "havi", "zi", "hazi", "ku", "haku", "pa", "kuto")
_TENSE = ("", "na", "li", "me", "ta", "ki", "ka", "ja", "nge", "ngali", "sipo", "nao", "naye", "nayo", "nacho", "navyo", "nazo", "nalo", "napo", "liyo", "lio", "liye", "lizo", "po", "vyo", "yo", "ye", "zo", "o")
_OBJECT = ("", "ku", "ni", "m", "mw", "wa", "i", "u", "li", "ya", "ki", "vi", "zi", "ji", "tu")
_ENDINGS = ("a", "e", "wa", "we", "ia", "iwa", "iwe", "ie", "ea", "ewa", "ika", "ana", "isha", "ishwa")
_NEGATIVE = {"si", "ha", "hatu", "ham", "hawa", "hai", "hali", "haya", "haki", "havi", "hazi", "haku"}
_STEMS = {}                                                                           # id(lexicon) -> (lexicon, verb bases); a cache, filled on first use


def _bases(lexicon):
    hit = _STEMS.get(id(lexicon))
    if hit is not None and hit[0] is lexicon:
        return hit[1]
    b = {w[2:-1] for w, c in lexicon.items() if c >= NEIGHBOUR_MIN and len(w) >= 5 and w.startswith("ku") and w.endswith("a")}
    _STEMS[id(lexicon)] = (lexicon, b)
    return b


def _habitual(token, lexicon):
    """hu + a stem the lexicon holds as ku-... (`hufika`, `hukusanya`). The infinitive must not itself be a recurring slip of a far commoner word (`kuilpa` for kuilipa). Founder with the advisor, 2026-12-30."""
    inf = "ku" + token[2:]
    return token.startswith("hu") and len(token) >= 5 and inf in lexicon and not typos([inf], lexicon)


def is_verb_form(token, lexicon):
    """True when `token` parses as Swahili verb morphology over a stem the lexicon holds. A base of 1-2 letters (`to-a`, `ju-a`) takes only the plain endings, and the -i ending needs a negative subject, so `imetoeka` and `kunaitaji` stay slips."""
    if _habitual(token, lexicon):
        return True
    bases = _bases(lexicon)
    for s in _SUBJECT:
        if not token.startswith(s):
            continue
        ends = _ENDINGS + (("i", "wi") if s in _NEGATIVE else ())
        for t in _TENSE:
            for o in _OBJECT:
                p = s + t + o
                if not token.startswith(p):
                    continue
                rest = token[len(p):]
                for e in ends:
                    base = rest[:-len(e)]
                    if rest.endswith(e) and base in bases and (len(base) >= 3 or len(e) == 1):
                        return True
    return False


_KNOWN = []


def known_words():
    """the committed list of real words the typo signal must never fire on (read once, on first use)."""
    if not _KNOWN:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "register_known_words.json"), encoding="utf-8") as f:
            _KNOWN.append(frozenset(json.load(f)["words"]))
    return _KNOWN[0]


def typos(tokens, lexicon, known=None):
    """tokens that look like a one-edit slip of a lexicon word. Empty (no claim) when there is no lexicon. A token IN the lexicon still counts when a neighbour is at least 10x commoner (a typo that recurs in the corpus is rare next to the word it was aimed at)."""
    if not lexicon:
        return []
    idx = _index(lexicon)
    known = known_words() if known is None else known
    out = []
    for t in tokens:
        tl = t.lower()
        if len(tl) < 5 or not tl.isalpha() or tl in known:
            continue
        own = lexicon.get(tl, 0)
        if own >= NEIGHBOUR_MIN:
            continue
        cands = set()
        for v in _variants(tl):
            cands.update(idx.get(v, ()))
        if any(lexicon[w] >= max(NEIGHBOUR_MIN, 10 * own) and _is_slip(tl, w) for w in cands) and not is_verb_form(tl, lexicon):
            out.append(t)
    return out


def has_swahili(tokens, lexicon=None):
    """a message holds Swahili when one token is a common Swahili word or, with a lexicon, a Swahili verb form."""
    low = [t.lower() for t in tokens]
    return any(t in _SWAHILI for t in low) or (bool(lexicon) and any(len(t) >= 5 and is_verb_form(t, lexicon) for t in low)) or any(re.fullmatch(r"(?:ina|ana|wana|tuna|nina|zina)[a-z]{3,}(?:je)?", t) for t in low)


def detect(question, lexicon=None):
    """-> {'verdict': 'real_user' | 'formal', 'strong': [...], 'weak': [...], 'formal': [...]}. Deterministic and total (any string)."""
    q = question or ""
    toks = _TOKEN.findall(q)
    strong, weak, formal = [], [], []
    if COLLOQUIAL_AMOUNT.search(q):
        strong.append("colloquial_amount")
    if _SLANG_RE.search(q) or _ADDRESS.search(q):
        strong.append("slang")
    if typos(toks, lexicon):
        strong.append("typo")
    if ELONGATION.search(q):
        strong.append("elongation")
    if CHAT_ABBREV.search(q):
        strong.append("chat_abbrev")
    loans = {m.group(0).lower().rstrip("s") for m in _LOAN_RE.finditer(q)}
    if len(loans) >= 2 and has_swahili(toks, lexicon):                                 # pure English is not mixed language (founder verdict on row 58)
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
