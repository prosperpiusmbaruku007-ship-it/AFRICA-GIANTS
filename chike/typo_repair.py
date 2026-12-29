# -*- coding: utf-8 -*-
"""A SECOND LOOK at a levy message the router could not use (v21 PC3): "natakwia kulipa sdl nina wafanyakazi 8" reached no engine because one letter pair was swapped.

`repair(text)` rewrites a word ONLY when all of these hold: the message names SDL, PAYE, NSSF or WCF; the word is within a small edit distance of one of seven words the levy engines read; and it is not itself a real word on the
list below. The caller (chike.orchestrator) uses the result only when the message as written reached no engine, or was asked a question, AND the repaired text gets an engine answer. A message that already works is never repaired.

Closed lists on purpose. A general spell-checker would move real words ("msafara", "inaruhusu") and nothing downstream could see it."""
import re

_LEVY = re.compile(r"\b(?:s\.?d\.?l|p\.?a\.?y\.?e|n\.?s\.?s\.?f|w\.?c\.?f)\b", re.IGNORECASE)
# target -> the largest distance accepted. Distance 2 also needs the same first and last letter.
_TARGETS = {"wafanyakazi": 2, "mfanyakazi": 2, "mshahara": 2, "mishahara": 2, "natakiwa": 1, "tunatakiwa": 1, "inanihusu": 1}
# Real words inside those distances, read off every token of the index, the gate files, the conversation suites and the training export (2026-12-28).
_REAL = frozenset("""inatakiwa anatakiwa unatakiwa ninatakiwa nitatakiwa yanatakiwa wanatakiwa zinatakiwa mnatakiwa kinatakiwa nataka tunataka nitakuwa nadaiwa tunadaiwa
inahusu inawahusu inayohusu inamhusu inaruhusu inakuhusu unanihusu kinanihusu zinanihusu yananihusu wananihusu lananihusu inatuhusu itanihusu inaniruhusu inapohusu inanidhuru
msafara misafara wafanyikazi wafanyabiashara mfanyabiashara""".split())


def _distance(a, b):
    """Edit distance where swapping two neighbouring letters counts as one."""
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]


def _nearest(word):
    if len(word) < 6 or word in _TARGETS or word in _REAL:
        return None
    for i in range(1, len(word)):                            # ONE doubled letter ("msshahara") is the plainest slip: undo it before measuring distance, where it can tie with another target
        if word[i] == word[i - 1] and word[:i] + word[i + 1:] in _TARGETS:
            return word[:i] + word[i + 1:]
    best = []
    for target, limit in _TARGETS.items():
        if abs(len(word) - len(target)) > limit:
            continue
        dist = _distance(word, target)
        same_ends = word[0] == target[0] and word[-1] == target[-1]
        if dist <= limit and (dist == 1 or same_ends):
            best.append((dist, not same_ends, target))
    best.sort()
    if not best or (len(best) > 1 and best[0][:2] == best[1][:2]):          # two equally good readings: leave the word alone
        return None
    return best[0][2]


def repair(text):
    """`text` with near-miss levy words corrected, or `text` itself when nothing qualifies."""
    if not text or not _LEVY.search(text):
        return text
    return re.sub(r"[A-Za-z]+", lambda m: _nearest(m.group(0).lower()) or m.group(0), text)


def says_no_employees(text):
    """'sina wafanakazi' as the ANSWER to the headcount question: the negation, then one word near the people noun, and nothing else. The question itself supplies the levy, so none need be named here."""
    toks = re.findall(r"[a-z0-9]+", (text or "").lower())
    return len(toks) == 2 and toks[0] in ("sina", "hatuna", "hakuna") and (toks[1] in ("wafanyakazi", "mfanyakazi") or _nearest(toks[1]) in ("wafanyakazi", "mfanyakazi"))
