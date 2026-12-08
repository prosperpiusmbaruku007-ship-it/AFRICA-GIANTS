# -*- coding: utf-8 -*-
"""MULTI-PART AUTHORED QUESTIONS (founder, 2026-12-08, sample row q17_05206).

A question with two or more parts, where the approved statement covers only some, must answer the covered part and add the founder-approved S1 string for the rest ("Sina taarifa kuhusu <part>.").
Row 5 of the 2026-12-08 sample answered the NSSF penalty and silently ignored "naweza kulipa polepole?".

`looks_multipart(q)` is a deliberately LOOSE detector (recall over precision): it only nominates. Every nominated authored question is ADJUDICATED once, by a person reading the statement, in
docs/multipart_adjudication.json as `covered` (every part is answered by the statement) or `uncovered` (with the noun phrase of the part with no information). A nominated
question that is in neither list FAILS tests/test_multipart_adjudication.py, so a new authored question cannot slip past; the builder appends S1 to every `uncovered` answer; audit A7 checks the rows.
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
REGISTRY = os.path.join(REPO, "docs", "multipart_adjudication.json")

_Q = (r"(?:vipi|je\b|lini|ngapi|nini|naweza|nifanye|ipi|gani|nani|wapi|nitaadhibiwa|inakuwaje|ilikuwa|inatakiwa|nahitaji|nawezaje|kwa nini|nitapata|nipate|ni jela|ni kiasi|inahusu|kuna|ipo|zipo|"
      r"unaweza|anaweza|inaweza|nitalipa|ataendelea|nilipe|nitoe|nifanyeje|lazima|inalipwa|inatozwa|inahitaji)")
_RX = re.compile(r"(?:\?\s+\S|[,;]\s*(?:na\s+(?:pia\s+)?|halafu\s+|pia\s+)?" + _Q + r"|\s(?:na pia|halafu|na)\s+" + _Q + r")", re.I)


# WIDENED 2026-12-08 (founder, sample row q17_16125 "ofisi ya WCF iko wapi, na ninajisajili ndani ya muda gani?": a second part with no question mark and a verb between the conjunction and the question word slipped past).
# A question is split at commas / "na" / "pia" / "halafu"; it is nominated when two or more pieces carry a question word, or when any piece after the first carries wapi / ipi / nani (a "where / which / who" part).
_WH = re.compile(r"\b(?:wapi|ipi|nani|lini|ngapi|gani|nini|vipi)\b", re.I)
_WH_STRONG = re.compile(r"\b(?:wapi|ipi|nani)\b", re.I)
_SPLIT = re.compile(r"\s*[,;]\s*(?:na\s+(?:pia\s+)?|halafu\s+|pia\s+)?|\s+(?:na pia|halafu|na)\s+", re.I)


def _pieces(q):
    return [p for p in _SPLIT.split(q) if p and p.strip()]


def looks_multipart(q):
    """True if the question may carry a second part (the first 12 characters are skipped for the original rule: a leading 'Je,' or a greeting is not a second part). Deliberately loose: it only nominates."""
    if _RX.search(q[12:]):
        return True
    pcs = _pieces(q)
    return sum(1 for p in pcs if _WH.search(p)) >= 2 or (len(pcs) >= 2 and any(_WH_STRONG.search(p) for p in pcs[1:]))


def registry():
    return json.load(io.open(REGISTRY, encoding="utf-8")) if os.path.exists(REGISTRY) else {"uncovered": {}, "covered": {}}


def uncovered_part(fact_key, question):
    """The noun phrase of the part the statement does not cover, or None."""
    return registry().get("uncovered", {}).get(fact_key, {}).get(question)


def _norm(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").lower())


def uncovered_part_in_text(fact_key, text):
    """The uncovered part for a question that CONTAINS a registered `uncovered` question of this fact (a phrase-bank variant adds a greeting or a prefix to the bank item's own text), or None."""
    nt = _norm(text)
    for q, part in registry().get("uncovered", {}).get(fact_key, {}).items():
        if _norm(q) and _norm(q) in nt:
            return part
    return None


def adjudicated(fact_key, question):
    r = registry()
    return question in r.get("uncovered", {}).get(fact_key, {}) or question in r.get("covered", {}).get(fact_key, [])
