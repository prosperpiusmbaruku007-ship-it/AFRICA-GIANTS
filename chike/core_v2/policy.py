# -*- coding: utf-8 -*-
"""CHIKE v2 POLICY (deterministic): given a validated frame, decide WHAT TO DO. The model never decides this.

Actions: answer | clarify | not_understood | topic_clarify | oos | smalltalk. Every reply string here is FIXED copy from chike.clarification (closed table).
OOS SAFETY (founder, 2026-12-02): a frame that says out-of-scope is honoured ONLY when confidence is "high" AND the message mentions no supported topic or term; otherwise the policy ASKS
(`topic_clarify`) instead of refusing -- a wrongly refused real question looks exactly like a question nobody asked (R21), so the cheap direction is a question.
"""
import re

from chike import clarification as C

COMPUTE_TOPICS = ("sdl", "paye", "nssf", "wcf")
SLOT_TASKS = ("compute", "applicability")   # a required slot is asked for ONLY when the task needs it: a deadline, penalty, procedure or rate question needs no headcount/salary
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


# BARE FRAGMENT, NO CONTEXT (founder, 2026-12-02; measured: with the meta_intent prompt a bare "ndiyo" / "hapana" / "TZS 500,000" came back with a confident frame and was answered through the fact path).
# DETERMINISTIC and independent of the model: it runs before the model is called, so a model error or a re-worded prompt cannot let a fragment reach the fact path or an engine.
_CURRENCY = {"tzs", "tsh", "tshs", "sh", "shs", "shilingi", "usd"}
_MAGNITUDE = {"laki", "elfu", "milioni", "mia", "bilioni", "k", "m"}
_YES_NO = {"ndiyo", "ndio", "hapana", "la", "ndiyo ndiyo"}
_PASS_THROUGH = re.compile(r"\b(?:kwaheri|baadaye|tutaonana|usiku\s+mwema)\b", re.I)    # small talk the model/small-talk path already handles
_TOKEN = re.compile(r"[^\W_]+(?:[.,][^\W_]+)*", re.UNICODE)


def is_bare_fragment(text):
    """True for a message that carries no question by itself: ONLY a number/amount, ndiyo/hapana, or at most two words naming no supported topic. Greetings, thanks, pure acknowledgements
    (sawa/ok/poa) and farewells are NOT fragments (they are small talk); a message with no letters or digits at all (an emoji) is left to the model. PURE."""
    t = (text or "").lower().replace("/=", " ")
    toks = _TOKEN.findall(t)
    if not toks or mentions_supported_term(text):
        return False
    if all(k.replace(",", "").replace(".", "").isdigit() or k in _CURRENCY or k in _MAGNITUDE for k in toks) and any(ch.isdigit() for ch in t):
        return True                                                   # only a number / amount
    if all(k in _YES_NO for k in toks):
        return True
    if len(toks) <= 2:
        if any(rx.search(text) for kind, rx in _SMALL if kind != "ack") or _PASS_THROUGH.search(text):
            return False
        if all(k in {"sawa", "ok", "okay", "poa", "vizuri", "nimeelewa", "nimeona", "safi", "haya"} for k in toks):
            return False                                              # a pure acknowledgement is small talk
        return True
    return False


def bare_fragment_decision(text, has_context):
    """-> a `not_understood` decision (the fixed 'sijakuelewa vizuri' clarification + examples) when the message is a bare fragment and there is NO pending question and NO session context; else None.
    With context the same fragments are answers to what Chike just asked and continue normally."""
    if has_context or not is_bare_fragment(text):
        return None
    return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "bare_fragment_no_context"}


# CONTINUATION OPENER, NO CONTEXT (founder, 2026-12-02): "na NSSF je?" / "vipi kuhusu PAYE?" with nothing before it names a supported topic but asks NOTHING by itself. It is not a NOT_UNDERSTOOD
# (the topic is known) and not guessed at: ONE model-free numbered menu built from that topic's locked facts (clarification.TOPIC_MENUS). With session context the same opener stays a follow-up.
_OPENER = re.compile(r"^\s*(?:je[,]?\s+)?(?:na\s+vipi\s+kuhusu|vipi\s+kuhusu|na|vipi)\s+(?P<x>[^?!.\n]{1,40}?)\s*[?!.]*\s*$", re.I)
_MENU_TOPIC_TERMS = {t: re.compile(r"\b" + t + r"\b", re.I) for t in ("nssf", "paye", "sdl", "wcf")}
_OPENER_FILLER = {"je", "yake", "zake", "pia", "hiyo", "ile", "ya", "yao"}


def continuation_opener_topic(text):
    """The menu topic of a SHORT continuation opener naming exactly one menu topic and nothing else (no number, no other supported term), else None. PURE."""
    m = _OPENER.match(text or "")
    if not m:
        return None
    toks = [t for t in _TOKEN.findall(m.group("x").lower()) if t not in _OPENER_FILLER]
    if not 1 <= len(toks) <= 2:
        return None
    hit = [t for t, rx in _MENU_TOPIC_TERMS.items() if rx.search(m.group("x"))]
    rest = [t for t in toks if t not in hit]
    if len(hit) != 1 or rest:
        return None
    return hit[0]


def menu_decision(text, has_context):
    """-> a `clarify` decision carrying the topic menu (pending = the menu choice) for a continuation opener with NO pending question and NO session context; else None."""
    if has_context:
        return None
    topic = continuation_opener_topic(text)
    if topic is None:
        return None
    return {"action": "clarify", "reply": C.topic_menu_text(topic), "route": C.V2_ROUTE_TOPIC_MENU, "pending": ("menu", topic), "why": "continuation_opener_menu"}


def decide(frame, merged_slots, text, violations, session, context=True, current=None):
    """-> dict {action, reply, route, pending (kind, topic)|None, why}. PURE.

    `frame` is the parsed model frame; `merged_slots` the validated slots after memory; `violations` the slot keys dropped as ungrounded."""
    topic = frame.get("topic") or "other"
    conf = frame.get("confidence") or "low"
    supported = mentions_supported_term(text)

    # 0. META intents (founder, 2026-12-03): "where did you get my number?" and "I don't understand you" are NOT tax questions. Each is ONE fixed model-free reply; a message that also names a supported
    #    topic ("mbona PAYE ni 20%?") is a question and is never captured here.
    meta = frame.get("meta_intent") or "none"
    if meta == "privacy" and not supported:
        return {"action": "privacy", "reply": C.V2_PRIVACY, "route": C.V2_ROUTE_PRIVACY, "pending": None, "why": "meta_privacy"}
    if meta == "repair" and not supported:
        return {"action": "repair", "reply": C.V2_REPAIR, "route": C.V2_ROUTE_REPAIR, "pending": None, "why": "meta_repair"}

    # 1. small talk (only when the message names no supported topic: "asante, na SDL je?" is a question)
    if frame.get("is_smalltalk") and not supported:
        return {"action": "smalltalk", "reply": C.V2_SMALLTALK[smalltalk_kind(text)], "route": C.V2_ROUTE_SMALLTALK, "pending": None, "why": "smalltalk"}

    # 1b. A FOLLOW-UP WITH NOTHING TO FOLLOW (CP4 run 9: "vipi kuhusu hiyo?" with no history came back as a high-confidence follow-up of topic 'other' and was answered through the fact path). The flag is
    #     self-contradictory when the session has no earlier turn, so the policy asks; a named topic or a stated number is not this case (topic is not 'other' then).
    if frame.get("is_followup") and topic == "other" and not supported and not (session or {}).get("turns"):
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "followup_without_context"}

    # 2. out of scope: the model's flag is ADVISORY ONLY (measured 2026-12-03: it flagged 84 of 400 IN-SCOPE gate questions; v1's deterministic classifier and refusal behaviour stay the authority).
    #    It never refuses. Low confidence with no supported term: ONE question. Anything else is handed to the existing path with the user's own words, which answers or refuses by its own rules.
    if frame.get("is_out_of_scope"):
        if conf != OOS_CONFIDENCE_FLOOR and not supported:
            return {"action": "topic_clarify", "reply": C.V2_TOPIC_CLARIFY, "route": C.V2_ROUTE_TOPIC_CLARIFY, "pending": None, "why": "oos_flag_low_confidence_asks"}
        return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "oos_flag_advisory:" + ("supported_term" if supported else "high_confidence_handed_to_v1")}

    # 3. compute topics, CONTEXTUAL turns only: a PAYE total is never one salary; a missing required slot is ONE fixed question. A SELF-CONTAINED message is handed to the existing path untouched --
    #    it asks for what it needs itself (measured 2026-12-03: asking first interrupted 30 of 400 gate questions the engines answer, because the frame mislabels topics such as OSHA as SDL).
    # the PAYE-total rule looks at what THIS message states (`current`), not at the merged memory: a remembered one-employee salary must not silently override a payroll total the person just gave
    cur = merged_slots if current is None else current
    if context and topic == "paye" and frame.get("task") in ("compute", "applicability", "other") and cur.get("payroll_total") is not None and cur.get("salary_one_employee") is None:
        return {"action": "clarify", "reply": C.PAYE_PER_EMPLOYEE, "route": "clarification", "pending": ("salary_one_employee", "paye"), "why": "paye_total_offered"}
    if context and topic in ("sdl", "paye") and frame.get("task") in SLOT_TASKS:
        missing = [k for k in ({"sdl": ["employee_count"], "paye": ["salary_one_employee"]}[topic]) if merged_slots.get(k) is None]
        if missing:
            if topic == "sdl":
                return {"action": "clarify", "reply": C.applicability_clarification("sdl"), "route": "engine:sdl:ask", "pending": ("employee_count", "sdl"), "why": "sdl_missing_count"}
            return {"action": "clarify", "reply": C.PAYE_SALARY_ASK, "route": "clarification", "pending": ("salary_one_employee", "paye"), "why": "paye_missing_salary"}

    # 4. not understood: a LOW-confidence fragment is never answered (never an unrelated answer to "6"); a complete question the frame could not classify is handed to the existing path
    if topic == "other":
        if supported or conf != "low":
            return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "other_topic_handed_to_v1"}
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "topic_other_low_confidence"}
    if conf == "low" and topic not in COMPUTE_TOPICS and not supported:
        return {"action": "not_understood", "reply": C.V2_NOT_UNDERSTOOD, "route": C.V2_ROUTE_NOT_UNDERSTOOD, "pending": None, "why": "low_confidence"}

    return {"action": "answer", "reply": None, "route": None, "pending": None, "why": "complete"}
