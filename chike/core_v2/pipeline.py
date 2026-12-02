# -*- coding: utf-8 -*-
"""CHIKE v2 PIPELINE (flag CORE_V2; test senders only until the founder switches it on).

  1 session memory (30 min, 6 turns)        5 policy (deterministic; fixed strings)
  2 PENDING QUESTION FIRST (no model)       6 answer: existing engines / fixed statements / fact retrieval via the injected `answerer`
  3 UNDERSTAND (Qwen, guided JSON frame)    7 PHRASE a fact-path reply from retrieved facts only (optional) + 8 CHECK every figure traces
  4 VALIDATE every number is the user's own

The model understands and phrases; it is never a source of facts or numbers. If the core is unreachable the caller gets `fallback_v1=True` and answers with v1 (never silence).
`core` : object with `.understand(messages, schema) -> str` and `.phrase(messages, max_tokens) -> str` (may raise).
`answerer`: object with `.answer(question) -> dict` (the v1 `run` contract: reply/path/working/facts/model_calls/guards), `.is_fact(question) -> bool`, `.retrieve(question) -> list[str]`.
"""
import json
import re

from chike import swahili_numbers as swn
from chike.core_v2 import checker, frame as F, policy, session as S, validate as V

PHRASE_SYSTEM = (
    "Andika jibu fupi la Kiswahili (sentensi 4 au chache) kwa kutumia TU ukweli uliotolewa hapa chini. "
    "Usiongeze nambari, asilimia, tarehe, kiasi wala chanzo ambacho hakipo kwenye ukweli. "
    "Anza na jibu lenyewe. Kama ukweli hautoshi kujibu, sema hivyo kwa ufupi. "
    "Mstari wa mwisho uwe: Thibitisha na <mamlaka husika>."
)


def _fmt(n):
    return f"{int(n):,}"


def context_needed(frame, slots, text, pending_used=False):
    """True when the message is NOT self-contained: it answers a pending question, follows up, or relies on a slot value that is not in THIS message. A self-contained message is passed to the engines
    UNCHANGED: they read the user's own words (their base / party / premise guards depend on it), and a rewrite launders meaning (measured 2026-12-03: 'bei ya soko TZS 25,000,000, WCF?' became
    'WCF ya mshahara wa TZS 25,000,000' and computed a figure)."""
    if pending_used or frame.get("is_followup"):
        return True
    need = {"sdl": ("employee_count",), "paye": ("salary_one_employee",)}.get(frame.get("topic"), ())
    for k in need:
        v = slots.get(k)
        if v is not None and not V.grounded(v, [text]):
            return True
    return False


def canonical_question(frame, slots, text, context=True):
    """The question the EXISTING engines understand. Self-contained message -> the user's own text, unchanged. Contextual turn -> built from validated WAGE-labelled slots only."""
    if not context:
        return text
    topic, task = frame.get("topic"), frame.get("task")
    topics = [topic] + [t for t in (frame.get("multi_topics") or []) if t != topic]
    parts = [_one(t, task, slots, text, solo=(len(topics) == 1)) for t in topics]
    if any(p is None for p in parts):
        return text
    return " na pia ".join(parts)


def _one(topic, task, slots, text, solo):
    emp, sal, tot = (slots.get(k) for k in ("employee_count", "salary_one_employee", "payroll_total"))   # NOT `amount`: a generic figure is never relabelled as a wage
    if topic == "sdl":
        if task == "rate":
            return "SDL ni asilimia ngapi?"
        if emp is None:
            return None
        if emp == 0:
            return "Sina wafanyakazi, SDL inanihusu?"      # a stated zero: the engine reads it deterministically (orchestrator, 2026-12-03)
        base = f"Nina wafanyakazi {emp}"
        if tot is not None and emp >= 10:
            base += f", mshahara jumla ni TZS {_fmt(tot)}"
        return base + ", SDL inanihusu?"
    if topic == "paye":
        if task == "rate":
            return "Kiwango cha PAYE ni asilimia ngapi?"
        return f"PAYE ya mshahara wa TZS {_fmt(sal)} kwa mwezi ni kiasi gani?" if sal is not None else None
    if topic in ("nssf", "wcf"):
        label = topic.upper()
        base = sal if sal is not None else tot
        if task in ("compute", "applicability") and base is not None and solo:
            return f"{label} ya mshahara wa TZS {_fmt(base)}?"
        return None if solo else f"Kiwango cha {label} ni asilimia ngapi?"
    return None if solo else text


# ---------------- pending question first (no model) ----------------
_FILLER = {"ni", "tuko", "tupo", "nipo", "nina", "tuna", "kabisa", "wafanyakazi", "wafanyakayi", "wafanyikazi", "waajiriwa", "watu", "tu", "sasa", "hivi"}


def pending_count(text):
    """A headcount if the message is nothing but one ('6', 'ni 6', 'tuko 12', 'sina wafanyakazi', 'kumi na mbili'), else None. 0 = an explicit none."""
    t = re.sub(r"[.!,;:]+", " ", (text or "").lower()).strip()
    toks = t.split()
    if not toks or len(toks) > 6 or "?" in (text or ""):
        return None
    if swn.states_no_employees(t) and len(toks) <= 4:
        return 0
    rest = [x for x in toks if x not in _FILLER]
    if len(rest) == 1 and re.fullmatch(r"\d{1,4}", rest[0]):
        return int(rest[0])
    try:
        v = swn._value(rest)            # spelled numbers: "sita", "kumi na mbili"
    except Exception:                    # noqa: BLE001
        v = None
    return int(v) if v and rest and all(re.fullmatch(r"[a-z]+", x) for x in rest) else None


def pending_amount(text):
    """A money figure if the message is only an amount ('800000', 'TZS 800,000', 'laki nane', '800k'), else None. Below 10,000 is not a plausible monthly wage -> None."""
    low = (text or "").lower().strip()
    if "?" in low or len(low.split()) > 8:
        return None
    vals = {int(v) for v in swn.parse_amounts(text or "")} | {i for i in V._ints_in(text or "") if i >= 10000}
    vals = {v for v in vals if v >= 10000}
    leftover = re.sub(r"(tzs|tsh|sh|shilingi|elfu|laki|milioni|ni|kwa|mwezi|mshahara|wangu|kila\s+mmoja|\d[\d,.]*\s?(k|m)?|[a-z]{1,2}\b)", " ", low)
    if len(vals) == 1 and not re.search(r"[a-z]{3,}", leftover):
        return vals.pop()
    return None


def _run_answer(answerer, question):
    out = answerer.answer(question)
    out = dict(out)
    out.setdefault("working", None)
    out.setdefault("facts", [])
    return out


def handle(text, session_raw, *, core, answerer, now, phrase_enabled=False):
    """One message -> result dict (the v1 `run` contract plus session/frame/v2 diagnostics)."""
    sess = S.load(session_raw, now)
    diag = {"pending_used": False, "violations": [], "understood_by_model": False, "phrase": None}
    user_texts_before = S.user_texts(sess)
    hist = S.history(sess)

    def finish(res, assistant_text=None):
        """Record the turn. A clarification / fixed reply is remembered VERBATIM (the next message may answer it); an answer is remembered as a placeholder (its text is not needed as context)."""
        S.add_turn(sess, "user", text, now)
        S.add_turn(sess, "assistant", assistant_text if assistant_text is not None else (res.get("reply") if res.get("clarify") else F.ANSWER_PLACEHOLDER), now)
        res["session"] = S.to_storable(sess)
        res["v2"] = diag
        return res

    # 2. PENDING QUESTION FIRST: the new message may simply be the answer to what Chike just asked (no model call)
    pend = sess.get("pending")
    if pend:
        filled = pending_count(text) if pend["kind"] == "employee_count" else pending_amount(text) if pend["kind"] == "salary_one_employee" else None
        S.clear_pending(sess)
        if filled is not None:
            S.set_slot(sess, pend["kind"], filled)
            diag["pending_used"] = True
            topic = pend["topic"]
            sess["topic"] = topic
            fr = {"topic": topic, "task": "applicability" if topic == "sdl" else "compute", "multi_topics": []}
            q = canonical_question(fr, sess["slots"], text, context=True)       # the pending answer is context by definition
            out = _run_answer(answerer, q)
            out["frame"] = {**fr, "slots": dict(sess["slots"]), "source": "pending_question"}
            out["clarify"] = bool(out.get("path", "").endswith(":ask"))
            diag["canonical"] = q
            return finish(out)

    # 3. UNDERSTAND
    msgs = F.build_messages(hist, text)
    try:
        raw = core.understand(msgs, F.SCHEMA)
        frame = json.loads(raw)
        diag["understood_by_model"] = True
    except Exception as e:                                           # noqa: BLE001
        return {"fallback_v1": True, "error": f"{type(e).__name__}: {str(e)[:120]}", "session": S.to_storable(S.load(session_raw, now)), "v2": {**diag, "core_error": True}}

    # 4. VALIDATE: only the participant's own numbers survive; memory merges (newest grounded value wins)
    texts = user_texts_before + [text]
    keep, bad = V.validate_slots(frame, texts)
    diag["violations"] = bad
    for k, v in keep.items():
        S.set_slot(sess, k, v)
    if frame.get("topic") and frame["topic"] != "other":
        sess["topic"] = frame["topic"]
    elif sess.get("topic") and frame.get("is_followup") and frame.get("topic") == "other":
        frame["topic"] = sess["topic"]
    merged = dict(sess["slots"])
    # a stated zero headcount ("sina wafanyakazi") is a slot the model may have missed: read it deterministically
    if frame.get("topic") == "sdl" and merged.get("employee_count") is None and swn.states_no_employees(text):
        merged["employee_count"] = 0
        S.set_slot(sess, "employee_count", 0)

    # 5. POLICY
    pol = policy.decide(frame, merged, text, bad, sess)
    diag["policy"] = pol["why"]
    if pol["action"] != "answer":
        if pol["pending"]:
            S.set_pending(sess, *pol["pending"])
        res = {"reply": pol["reply"], "path": pol["route"], "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": frame, "clarify": pol["action"] == "clarify", "action": pol["action"]}
        return finish(res, assistant_text=pol["reply"])

    # 6. ANSWER through the existing engines / fixed statements / fact retrieval
    ctx = context_needed(frame, merged, text)
    q = canonical_question(frame, merged, text, context=ctx)
    diag["canonical"] = q
    diag["rewritten"] = q != text
    if phrase_enabled and q == text and answerer.is_fact(q):
        facts = list(answerer.retrieve(q))
        if facts:
            ph = _phrase(core, text, facts, texts)
            diag["phrase"] = ph["diag"]
            if ph["ok"]:
                res = {"reply": ph["text"], "path": "fact:v2", "working": None, "facts": facts, "model_calls": 2, "guards": [], "frame": frame, "action": "answer"}
                return finish(res)
    out = _run_answer(answerer, q)
    out["frame"] = frame
    out["action"] = "answer"
    # the understanding call chose the slots the engine used: count it, so a model-understood engine answer is never mistaken for a model-free one
    mc = out.get("model_calls")
    out["model_calls"] = None if mc is None else mc + 1
    out["clarify"] = bool(out.get("path", "").endswith(":ask"))
    return finish(out)


def _phrase(core, user_text, facts, user_texts):
    block = "\n".join(f"- {f}" for f in facts[:6])
    msgs = [{"role": "system", "content": PHRASE_SYSTEM},
            {"role": "user", "content": f"Swali: {user_text}\n\nUkweli uliothibitishwa:\n{block}\n\nToa jibu."}]
    try:
        text = core.phrase(msgs, 400).strip()
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "text": "", "diag": {"error": type(e).__name__}}
    ok, untraced = checker.trace_check(text, list(facts) + list(user_texts))
    return {"ok": ok, "text": text, "diag": {"traced": ok, "untraced": untraced}}
