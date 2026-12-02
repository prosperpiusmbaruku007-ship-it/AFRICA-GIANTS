# -*- coding: utf-8 -*-
"""CHIKE v2 POLICY (deterministic): given a validated frame, decide WHAT TO DO. The model never decides this.

Actions: answer | clarify | not_understood | topic_clarify | oos | smalltalk. Every reply string here is FIXED copy from chike.clarification (closed table).
OOS SAFETY (founder, 2026-12-02): a frame that says out-of-scope is honoured ONLY when confidence is "high" AND the message mentions no supported topic or term; otherwise the policy ASKS
(`topic_clarify`) instead of refusing -- a wrongly refused real question looks exactly like a question nobody asked (R21), so the cheap direction is a question.
"""
import re

from chike import clarification as C

COMPUTE_TOPICS = ("sdl", "paye", "nssf", "wcf")
OOS_CONFIDENCE_FLOOR = "high"          # only a HIGH-confidence out-of-scope frame may refuse

# Words that mean the message is about something Chike supports. Substring-safe forms only (word-bounded); extend by adding a probe, never by guessing.
_SUPPORTED = re.compile(
    r"\b(?:paye|nssf|sdl|wcf|vat|efd|tin|tra|brela|osha|nhif|kodi|ushuru|leseni|lesen|licence|license|usajili|sajili|kampuni|jina\s+la\s+biashara|mgeni|wageni|raia|"
    r"mshahara|mishahara|mshahra|mfanyakazi|wafanyakazi|wafanyakayi|wafanyikazi|mwajiri|ajira|mkataba|likizo|notisi|fidia|faini|ada|risiti|mauzo|faida|return|"
    r"employees?|payroll|salary|wages?|tax|levy|registration|invoice|turnover|gn\s*487a|gn\s*605a|kima\s+cha\s+chini)\b",
    re.IGNORECASE)


def mentions_supported_term(text):
    return bool(_SUPPORTED.search(text or ""))


_SMALL = [
    ("thanks", re.compile(r"\b(?:asante|shukran|ahsante|thanks?|thank\s+you|barikiwa|hongera)\b", re.I)),
    ("who", re.compile(r"\b(?:wewe\s+ni\s+nani|ni\s+nani\s+wewe|jina\s+lako|who\s+are\s+you|unaitwa\s+nani)\b", re.I)),
    ("can", re.compile(r"\b(?:unaweza\s+nini|unafanya\s+nini|unasaidia\s+nini|what\s+can\s+you|msaada\s+gani)\b", re.I)),
    ("greeting", re.compile(r"\b(?:hujambo|hamjambo|habari|mambo|vipi|salaam|shikamoo|hello|hi|hey|mambo\s+vipi|za\s+asubuhi|za\s+mchana|za\s+jioni)\b", re.I)),
    ("ack", re.compile(r"\b(?:sawa|sawa\s+sawa|ok|okay|poa|vizuri|nimeelewa|nimeona|safi|ndiyo|ndio|haya)\b", re.I)),
]


def smalltalk_kind(text):
    for kind, rx in _SMALL:
        if rx.search(text or ""):
            return kind
    return "generic"


def decide(frame, merged_slots, text, violations, session):
    """-> dict {action, reply, route, pending (kind, topic)|None, why}. PURE.

    `frame` is the parsed model frame; `merged_slots` the validated slots after memory; `violations` the slot keys dropped as ungrounded."""
    topic = frame.get("topic") or "other"
    conf = frame.get("confidence") or "low"
    supported = mentions_supported_term(text)

    # 1. small talk (only when the message names no supported topic: "asante, na SDL je?" is a question)
    if frame.get("is_smalltalk") and not supported:
        return {"action": "smalltalk", "reply": C.V2_SMALLTALK[smalltalk_kind(text)], "route": C.V2_ROUTE_SMALLTALK, "pending": None, "why": "smalltalk"}

    # 2. out of scope: refuse ONLY when high confidence AND nothing supported is mentioned; otherwise ask
    if frame.get("is_out_of_scope"):
        if conf == OOS_CONFIDENCE_FLOOR and not supported and topic == "other":
            return {"action": "oos", "reply": C.V2_OOS, "route": C.V2_ROUTE_OOS, "pending": None, "why": "oos_high_confidence_no_supported_term"}
        return {"action": "topic_clarify", "reply": C.V2_TOPIC_CLARIFY, "route": C.V2_ROUTE_TOPIC_CLARIFY, "pending": None,
                "why": "oos_overridden:" + ("supported_term" if supported else "low_confidence")}

    # 3. compute topics: a PAYE total is never one salary; a missing required slot is ONE fixed question
    if topic == "paye" and frame.get("task") in ("compute", "applicability", "other") and merged_slots.get("payroll_total") is not None and merged_slots.get("salary_one_employee") is None:
        return {"action": "clarify", "reply": C.PAYE_PER_EMPLOYEE, "route": "clarification", "pending": ("salary_one_employee", "paye"), "why": "paye_total_offered"}
    if topic in ("sdl", "paye") and frame.get("task") != "rate":
        missing = [k for k in ({"sdl": ["employee_count"], "paye": ["salary_one_employee"]}[topic]) if merged_slots.get(k) is None]
        if missing:
            if topic == "sdl":
                return {"action": "clarify", "reply": C.applicability_clarification("sdl"), "route": "engine:sdl:ask", "pending": ("employee_count", "sdl"), "why": "sdl_missing_count"}
            return {"action": "clarify", "reply": C.PAYE_SALARY_ASK, "route": "clarification", "pending": ("salary_one_employee", "paye"), "why": "paye_missing_salary"}

    # 4. not understood: never an unrelated answer to a fragment
    if topic == "other":
        if supported:
            return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "other_topic_with_supported_term"}   # the existing engines/facts decide; they refuse by themselves
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "topic_other"}
    if conf == "low" and topic not in COMPUTE_TOPICS and not supported:
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "low_confidence"}

    return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "complete"}
