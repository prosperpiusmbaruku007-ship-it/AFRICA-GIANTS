# -*- coding: utf-8 -*-
"""v19 MULTI-PART COVERAGE (founder verdict 2026-12-16 on the v19 sample, seed 2501883509, rows q17_16052 and q18_09663; spec rule AN18, written first, R47).
A part or item the question asks about that no shown fact covers is NEVER silently dropped: the reply carries the founder-approved S1 line "Sina taarifa kuhusu <part>." (H03). Two shapes, both pure functions used by the build (repair) and the audit (fail):
  (1) a SECTION ask: "..., na kifungu chake ni kipi?" -> S1 "kifungu cha sheria" unless a shown fact states a section;
  (2) an ITEM pair: "<item A> na <item B> <ask>" -> S1 for an item none of whose content words occurs in any shown fact.
`unanswered(question, facts, answer)` returns the S1 phrases the reply still owes. Importing this module does nothing (R40)."""
import re

SECTION_ASK = re.compile(r"\bkifungu\b[^?.]{0,40}\b(?:kipi|gani|ipi|namba)\b|\bkifungu\s+chake\b|\bnamba\s+ya\s+kifungu\b|\bkifungu\s+cha\s+sheria\b", re.I)
SECTION_STATED = re.compile(r"(?i)\bkifungu\s+(?:cha\s+)?\d|\bvifungu\s+\d|\bsection\s+\d|\bs\.\s?\d")
SECTION_PHRASE = "kifungu cha sheria"
_TAIL = re.compile(r"\b(?:vat|kodi|paye|sdl|nssf|wcf|ada|faini|adhabu|ushuru|zinatozwa|inatozwa|inalipwa|zinalipwa|inakatwa|zinakatwa|ikoje|zikoje|zinahusika|inahusika|inatumika|zinatumika)\b", re.I)
_NOT_ITEM = {"naweza", "nauza", "nalipa", "tukitoa", "tunalipa", "tunauza", "tunaweza", "nitapata", "nipate", "ninauza", "nimeuza", "nina", "nimeajiri", "nataka", "naomba", "nilifanya", "nimefanya", "ninataka", "je", "nikiwa", "kama", "ukiwa", "akiwa", "mwajiri", "mfanyakazi", "mwenye", "wenye", "ambaye", "ambao"}
_STOP = {"yake", "zake", "wake", "yangu", "yetu", "hizo", "huo", "hiyo", "hayo", "hilo", "ikoje", "zikoje", "vipi", "gani", "ngapi", "kiasi", "kodi", "ushuru", "ada", "faini", "adhabu", "mwaka", "mwezi", "biashara", "kampuni", "sheria", "hapa", "pamoja", "ndani", "kuhusu"}


_VERBISH = re.compile(r"^(?:vina|zina|ina|una|ana|wana|tuna|nina|hu|ha|si|ni)[a-z]{4,}$|[a-z]{4,}(?:wa|zwa|ika|ana|isha)$", re.I)          # inatozwa, zinahusu, analipa, inahusika: a verb is not an item
_ASKW = re.compile(r"\b(?:ngapi|gani|lini|nini|vipi|wapi|nani|ipi|kipi|zipi|je)\b", re.I)
_ALIAS = {"books": "vitabu", "newspapers": "magazeti", "dictionary": "kamusi", "exam": "mtihani", "papers": "karatasi", "treatment": "ikoje", "website": "tovuti"}


def _stem5(w):
    return w[-5:] if len(w) >= 5 else w


def _words(text, n=5):
    return [w for w in re.findall(r"[^\W\d_]+", (text or "").lower()) if len(w) >= n]


def _present(item_words, facts_words):
    return any(w == x or _stem5(w) in x or _stem5(x) in w for w in item_words for x in facts_words)


def items(question):
    """[(item phrase, content words)] of an 'A na B <ask-tail>' question, [] when the question is not that shape: one ' na ' only, no comma, items of 1-4 words with no verb and no ask word, and a tail that names a tax or an ask word."""
    q = (question or "").strip().rstrip("?.! ")
    if "," in q and len(q.split(",", 1)[0].split()) <= 2:
        q = q.split(",", 1)[1].strip()                                            # a vocative ("mkuu,") is not part of the question
    if len(re.findall(r"\bna\b", q, re.I)) != 1 or "," in q:
        return []
    parts_ = re.split(r"\s+na\s+", q, maxsplit=1, flags=re.I)
    if len(parts_) != 2:
        return []                                                                  # the lone "na" opens or closes the question: not an item pair
    left, right = parts_
    lw, rw = left.split(), right.split()
    if not (1 <= len(lw) <= 4) or not rw or lw[0].lower() in _NOT_ITEM or _ASKW.search(left) or any(_VERBISH.match(w) for w in lw):
        return []
    k = next((j for j, w in enumerate(rw) if _TAIL.fullmatch(w.strip(",.?!")) or w.lower() in ("yake", "zake")), None)
    if k is None or not (1 <= k <= 4):
        return []
    b = " ".join(rw[:k])
    if b.split()[0].lower() in _NOT_ITEM or _ASKW.search(b) or any(_VERBISH.match(w) for w in rw[:k]):
        return []
    out = []
    for phrase in (left, b):
        cw = [w for w in _words(phrase) if w not in _STOP]
        cw = cw + [_ALIAS[w] for w in cw if w in _ALIAS]                            # an English item word also counts as its Swahili word
        if cw:
            out.append((phrase.strip(), cw))
    return out


def unanswered(question, facts, answer):
    """The S1 phrases the reply still owes: the section ask and the absent items. [] when every part is answered or already named in an S1 line of the reply."""
    ftext = " ".join(facts or [])
    owed = []
    have = " ".join(re.findall(r"Sina taarifa kuhusu ([^.]+)\.", answer or "")).lower()
    if SECTION_ASK.search(question or "") and not SECTION_STATED.search(ftext) and SECTION_PHRASE not in have:
        owed.append(SECTION_PHRASE)
    fw = _words(ftext)
    for phrase, cw in items(question):
        if not _present(cw, fw) and not _present(cw, _words(have)):
            owed.append(phrase)
    return owed


_SECOND_ASK = re.compile(r"(?:,\s*)?\b(?:na|pia)\s+(?:na\s+|pia\s+)?(?P<x>(?:[^\W\d_']+\s+){0,3}[^\W\d_']+?)\s+(?:ni|ndiyo|ndio)\s+(?:kipi|ipi|zipi|gani|nani|ngapi|lini|wapi)\b", re.I)          # a REAL second ask needs its own 'na' / 'pia': '..., hatua inayofuata ni ipi?' is one question


_FIRST_ASK = re.compile(r"^(?:[^\W\d_']+,\s+)?(?P<x>(?:[^\W\d_']+\s+){0,3}[^\W\d_']+?)\s+(?:ni|ndiyo|ndio)\s+(?:kipi|ipi|zipi|gani|nani)\b[^?]*\b(?:na|pia)\b", re.I)          # "website ya NSSF ni ipi na mwajiri anachangia ...": the FIRST ask of a two-ask question


_POLITE = {"naomba", "nataka", "ninataka", "nilitaka", "tafadhali", "samahani", "nadhani", "nafikiri", "kufahamu", "kujua", "nijue", "nielewe", "nifahamu", "habari", "poa", "mambo"}


def second_ask_parts(question):
    """The noun phrases X of ', na <X> ni kipi/ipi/gani' second asks, minus the section ask (handled by SECTION_ASK) and minus words that are not nouns of the question (a possessive 'chake')."""
    out = []
    for m in list(_SECOND_ASK.finditer(question or "")) + list(_FIRST_ASK.finditer(question or "")):
        x = m.group("x").strip()
        if any(w.lower() in _POLITE or w.lower() in _NOT_ITEM or _VERBISH.match(w) for w in x.split()):
            continue                                                                  # "Naomba kufahamu ni nani ...": a polite preamble or a verb is not a noun the question asks about
        if SECTION_ASK.search(m.group(0)) or re.match(r"(?i)kifungu\b", x):
            continue
        cw = [w for w in _words(x) if w not in _STOP and not _VERBISH.match(w) and w not in ("chake", "yake", "zake", "wake")]
        if cw:
            out.append((x, cw))
    return out


_HEAD = {"taratibu", "gharama", "kiwango", "viwango", "kiasi", "adhabu", "adahbu", "ada", "faini", "muda", "tarehe", "namba", "nambari", "kamili", "hicho", "chake", "yake", "zake", "wake", "hiyo", "huo", "hilo"}
_CONNECTOR = re.compile(r"^(?:ya|wa|cha|za|la|vya|pa|kwa)\b", re.I)


def all_owed(question, facts, answer):
    """[(phrase, repairable)]: every S1 phrase the reply owes (`unanswered` + the second-ask nouns absent from the facts AND the reply). A phrase that begins with a genitive connector ('ya wageni ...') cannot be written as 'Sina taarifa kuhusu <phrase>.' and
    is returned with repairable False: the build DROPS such a row (founder: repair or drop)."""
    out = [(p, True) for p in unanswered(question, facts, answer)]
    fw = _words(" ".join(facts or []))
    aw = _words(answer or "")
    for x, cw in second_ask_parts(question):
        cw2 = [w for w in cw if w not in _HEAD]
        cw2 = cw2 + [_ALIAS[w] for w in cw2 if w in _ALIAS]
        if cw2 and not _present(cw2, fw) and not _present(cw2, aw):
            out.append((x, False))                                                   # the ask-part shape is noisy ("tukitoa mzigo na hudma ..."): a wrong S1 line is worse than a dropped row, so the build DROPS, never repairs, on this shape
    return out
