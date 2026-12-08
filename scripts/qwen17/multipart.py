# -*- coding: utf-8 -*-
"""MULTI-PART AUTHORED QUESTIONS (founder, 2026-12-08, sample row q17_05206).

A question with two or more parts, where the approved statement covers only some, must answer the covered part and add the founder-approved S1 string for the rest ("Sina taarifa kuhusu <part>.").
Row 5 of the 2026-12-08 sample answered the NSSF penalty and silently ignored "naweza kulipa polepole?".

`looks_multipart(q)` is a deliberately LOOSE detector (recall over precision): it only nominates. Every nominated authored question is ADJUDICATED once, by a person reading the statement, in
docs/qwen17_authored_questions/multipart_adjudication.json as `covered` (every part is answered by the statement) or `uncovered` (with the noun phrase of the part with no information). A nominated
question that is in neither list FAILS tests/test_multipart_adjudication.py, so a new authored question cannot slip past; the builder appends S1 to every `uncovered` answer; audit A7 checks the rows.
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
REGISTRY = os.path.join(REPO, "docs", "qwen17_authored_questions", "multipart_adjudication.json")

_Q = (r"(?:vipi|je\b|lini|ngapi|nini|naweza|nifanye|ipi|gani|nani|wapi|nitaadhibiwa|inakuwaje|ilikuwa|inatakiwa|nahitaji|nawezaje|kwa nini|nitapata|nipate|ni jela|ni kiasi|inahusu|kuna|ipo|zipo|"
      r"unaweza|anaweza|inaweza|nitalipa|ataendelea|nilipe|nitoe|nifanyeje|lazima|inalipwa|inatozwa|inahitaji)")
_RX = re.compile(r"(?:\?\s+\S|[,;]\s*(?:na\s+(?:pia\s+)?|halafu\s+|pia\s+)?" + _Q + r"|\s(?:na pia|halafu|na)\s+" + _Q + r")", re.I)


def looks_multipart(q):
    """True if the question may carry a second part (the first 12 characters are skipped: a leading 'Je,' or a greeting is not a second part)."""
    return bool(_RX.search(q[12:]))


def registry():
    return json.load(io.open(REGISTRY, encoding="utf-8")) if os.path.exists(REGISTRY) else {"uncovered": {}, "covered": {}}


def uncovered_part(fact_key, question):
    """The noun phrase of the part the statement does not cover, or None."""
    return registry().get("uncovered", {}).get(fact_key, {}).get(question)


def adjudicated(fact_key, question):
    r = registry()
    return question in r.get("uncovered", {}).get(fact_key, {}) or question in r.get("covered", {}).get(fact_key, [])
