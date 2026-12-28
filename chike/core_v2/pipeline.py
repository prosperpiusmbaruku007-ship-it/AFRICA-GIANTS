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

from chike import clarification as clar, swahili_numbers as swn, typo_repair
from chike.core_v2 import cards as CARDS, checker, frame as F, phrase as PH, policy, relative as R, safety as SAFE, selection as SEL, session as S, validate as V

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


_ANCHOR = {"sdl": "SDL", "paye": "PAYE", "nssf": "NSSF", "wcf": "WCF", "vat": "VAT", "efd": "EFD"}


def _one(topic, task, slots, text, solo):
    if task not in ("compute", "applicability", "rate") and solo:
        # a deadline / penalty / procedure / registration follow-up is NOT a computation: keep the user's own words and only ANCHOR the remembered subject ("na inalipwa lini?" -> "SDL: na inalipwa lini?")
        label = _ANCHOR.get(topic)
        return f"{label}: {text}" if label and label.lower() not in text.lower() else text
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
        if solo and task == "applicability":
            return f"Je, {label} inanihusu?"                # "na NSSF je?" after another levy: the applicability verdict needs no figure
        if solo and task == "rate":
            return f"Kiwango cha {label} ni asilimia ngapi?"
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
    if (swn.states_no_employees(t) and len(toks) <= 4) or typo_repair.says_no_employees(t):
        return 0
    toks = swn.join_mixed_tens(t).split()                       # "kumi na 2" -> 12 (v21 PC3)
    rest = [x for x in toks if x not in _FILLER]
    if len(rest) == 1 and re.fullmatch(r"\d{1,4}", rest[0]):
        return int(rest[0])
    try:
        v = swn._value(rest)            # spelled numbers: "sita", "kumi na mbili"
    except Exception:                    # noqa: BLE001
        v = None
    return int(v) if v and rest and all(re.fullmatch(r"[a-z]+", x) for x in rest) else None


def stated_payroll_total(text):
    """The payroll TOTAL this text states ("mshahara jumla 8,000,000", "mishahara yote ni milioni 8"), else None: one shilling figure, a wage word (typos allowed) and a word for the whole. "mshahara 8,000,000" alone is not
    a total (it may be one person's), and a figure for sales, capital, a year or in another currency never is (v21 PC5)."""
    low = typo_repair.repair("sdl " + (text or "").lower())
    if not re.search(r"\b(?:mshahara|mishahara|payroll)\b", low) or not re.search(r"\b(?:jumla|yote|wote|zote)\b", low):
        return None
    if re.search(r"\b(?:mauzo|mapato|mtaji|faida|mkopo|mwaka|miezi|usd|dola|euro|kila|takriban|karibu|kama|hivi)\b|\$", low):
        return None
    vals = {int(v) for v in swn.parse_amounts(low) if int(v) >= 10000}
    return vals.pop() if len(vals) == 1 else None


_TOTAL_CLAUSE = {"mshahara", "mishahara", "payroll", "jumla", "yote", "wote", "zote", "ya", "wa", "ni", "kwa", "mwezi", "tzs", "tsh", "sh", "shilingi", "na", "yao", "yetu", "laki", "milioni", "elfu"}


def pending_count_and_payroll(text):
    """(headcount, payroll total) when the message is a headcount followed by nothing but the payroll total ("tuko 12, mshahara jumla 8,000,000"), else None (v21 PC5)."""
    t = typo_repair.repair("sdl " + (text or "").lower())[4:]
    m = re.match(r"\s*(.{1,40}?)\s*(?:,(?!\d)|;|\bna\b(?=\s+(?:mshahara|mishahara|payroll|jumla)))\s*(.+)$", t)
    count, total = (pending_count(m.group(1)), stated_payroll_total(m.group(2))) if m else (None, None)
    if count is None or total is None:
        return None
    rest = [w for w in re.findall(r"[a-z]+", m.group(2)) if w not in _TOTAL_CLAUSE and w not in swn.NUMBER_TOKENS]
    return None if rest or "?" in t else (count, total)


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


def handle(text, session_raw, *, core, answerer, now, phrase_enabled=False, phrase_min_score=None, select_enabled=False, covers_enabled=False, cards_enabled=False):
    """One message -> result dict (the v1 `run` contract plus session/frame/v2 diagnostics)."""
    sess = S.load(session_raw, now)
    diag = {"pending_used": False, "violations": [], "understood_by_model": False, "phrase": None}
    user_texts_before = S.user_texts(sess)
    hist = S.history(sess)
    asked = {"q": None}                                     # the question handed to the answer path this turn

    def finish(res, assistant_text=None):
        """Record the turn. A clarification / fixed reply is remembered VERBATIM (the next message may answer it); an answer is remembered as a placeholder (FLAG OFF) or as a compact copy of the real answer (CORE_V2_FRAME_V2 on: `frame.memory_answer`)."""
        path = res.get("path") or ""                        # what a bare "kwa nini?" next turn refers to: the question behind this ANSWER, or nothing (v21 PC4)
        answered = bool(asked["q"]) and not res.get("clarify") and not path.endswith((":ask", ":unsure")) and path.startswith(("engine:", "fact"))
        sess["last"] = {"q": asked["q"], "path": path} if answered else None
        S.add_turn(sess, "user", text, now)
        S.add_turn(sess, "assistant", assistant_text if assistant_text is not None else (res.get("reply") if res.get("clarify") else F.memory_answer(res.get("reply"))), now)
        res["session"] = S.to_storable(sess)
        res["v2"] = diag
        return res

    # 2. PENDING QUESTION FIRST: the new message may simply be the answer to what Chike just asked (no model call)
    pend = sess.get("pending")
    # 2 (first). A BARE "kwa nini?" (v21 PC4), before the model. It means the previous turn, so it is answered from the previous turn: the same question again for a pending slot; the same engine question (its working is the
    # reason) or the same fact question plus the why; and with no conversation at all, the fixed clarification. After any other reply (small talk, a refusal, "sina uhakika") it goes the normal way below.
    if policy.is_bare_why(text):
        last = sess.get("last") if isinstance(sess.get("last"), dict) and isinstance(sess["last"].get("q"), str) else None
        fr = {"topic": sess.get("topic") or "other", "task": "other", "multi_topics": [], "is_followup": True, "source": "why_followup"}
        if pend and pend["kind"] in S.SLOT_KEYS and hist and hist[-1][0] == "assistant":
            diag["policy"] = "why_pending_asked_again"
            return finish({"reply": hist[-1][1], "path": "engine:sdl:ask" if pend["topic"] == "sdl" else "clarification", "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": fr, "clarify": True, "action": "clarify"})
        if last and not pend:
            engine = str(last.get("path") or "").startswith("engine:")
            q = last["q"] if engine else last["q"].rstrip(" ?!.") + ", kwa nini?"
            asked["q"] = last["q"]
            out = _run_answer(answerer, q)
            out.update({"frame": fr, "clarify": bool(out.get("path", "").endswith(":ask")), "action": "answer"})
            diag.update({"policy": "why_followup", "canonical": q})
            return finish(out)
        if not hist:
            diag["policy"] = "bare_fragment_no_context"
            return finish({"reply": clar.V2_NOT_UNDERSTOOD, "path": clar.V2_ROUTE_NOT_UNDERSTOOD, "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": None, "clarify": False, "action": "not_understood"}, assistant_text=clar.V2_NOT_UNDERSTOOD)
    if pend and pend["kind"] == "menu":                              # the reply to a numbered topic menu: '1' / '2' / '3' (no model call); anything else just clears it and is understood normally
        q = clar.topic_menu_question(pend["topic"], text)
        S.clear_pending(sess)
        if q:
            asked["q"] = q
            out = _run_answer(answerer, q)
            out["frame"] = {"topic": pend["topic"], "task": "other", "multi_topics": [], "source": "menu_choice"}
            out["clarify"] = bool(out.get("path", "").endswith(":ask"))
            diag.update({"pending_used": True, "canonical": q, "policy": "menu_choice"})
            return finish(out)
        pend = None
    if pend:
        filled = pending_count(text) if pend["kind"] == "employee_count" else pending_amount(text) if pend["kind"] == "salary_one_employee" else None
        both = pending_count_and_payroll(text) if filled is None and pend["kind"] == "employee_count" and pend["topic"] == "sdl" else None
        if both:
            filled = both[0]
            S.set_slot(sess, "payroll_total", both[1])
        S.clear_pending(sess)
        if filled is not None:
            S.set_slot(sess, pend["kind"], filled)
            diag["pending_used"] = True
            topic = pend["topic"]
            sess["topic"] = topic
            fr = {"topic": topic, "task": "applicability" if topic == "sdl" else "compute", "multi_topics": []}
            q = canonical_question(fr, sess["slots"], text, context=True)       # the pending answer is context by definition
            asked["q"] = q
            out = _run_answer(answerer, q)
            out["frame"] = {**fr, "slots": dict(sess["slots"]), "source": "pending_question"}
            out["clarify"] = bool(out.get("path", "").endswith(":ask"))
            diag["canonical"] = q
            return finish(out)

    # 2a'. A RELATIVE FOLLOW-UP on a stored slot ("nikiajiri wawili zaidi", "nusu yake"): apply the stated change to the stored value, deterministically, then answer through the existing engines (no model call).
    # Only when no question is pending and the whole message is the relative phrase (chike/core_v2/relative.py); anything else goes the normal way.
    rel = None if pend else R.update(text, sess.get("slots") or {}, sess.get("topic"))
    if rel:
        S.set_slot(sess, rel["slot"], rel["new"])
        topic = sess["topic"]
        fr = {"topic": topic, "task": "applicability" if topic == "sdl" else "compute", "multi_topics": []}
        q = canonical_question(fr, sess["slots"], text, context=True)
        asked["q"] = q
        out = _run_answer(answerer, q)
        out["frame"] = {**fr, "slots": dict(sess["slots"]), "source": "relative_update"}
        out["clarify"] = bool(out.get("path", "").endswith(":ask"))
        out["action"] = "answer"
        diag.update({"relative_update": {k: rel[k] for k in ("slot", "old", "new", "op")}, "canonical": q, "policy": "relative_update"})
        ask = _is_slot_ask(out)
        if ask:
            S.set_pending(sess, *ask)
        return finish(out)

    # 2b. BARE FRAGMENT WITH NO PENDING QUESTION AND NO SESSION CONTEXT: one fixed clarification, BEFORE the model (independent of it); never the fact path or an engine
    bf = policy.bare_fragment_decision(text, has_context=bool(pend) or bool(hist))
    if bf and F.adapter_prompts_enabled() and policy.bare_fragment_kind(text) == "words":
        bf = None            # SAFETY (founder, 2026-12-09): a short message of words ("Nimeumizwa sana", "Moto!", "Msaada") is NOT dropped as a fragment before the model, so the frame can say safety_intent; a bare number or yes/no is still
                             # meaningless alone and stays deterministic. Only with the adapter prompts on (the adapter names the field); off, today's behaviour is unchanged.
    if bf:
        diag["policy"] = bf["why"]
        res = {"reply": bf["reply"], "path": bf["route"], "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": None, "clarify": False, "action": bf["action"]}
        return finish(res, assistant_text=bf["reply"])

    # 2c. A CONTINUATION OPENER WITH NO CONTEXT ("na NSSF je?"): one numbered menu from the topic's locked facts, before the model (independent of it); the reply '1'/'2'/'3' fills it
    mn = policy.menu_decision(text, has_context=bool(pend) or bool(hist))
    if mn:
        diag["policy"] = mn["why"]
        S.set_pending(sess, *mn["pending"])
        res = {"reply": mn["reply"], "path": mn["route"], "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": None, "clarify": True, "action": mn["action"]}
        return finish(res, assistant_text=mn["reply"])

    # 3. UNDERSTAND
    msgs = F.build_messages(hist, text)
    try:
        raw = core.understand(msgs, F.schema())
        frame = json.loads(raw)
        diag["understood_by_model"] = True
        if F.v2_enabled():                                           # frame v2 (flag, 2026-12-05): normalise the new fields and RECORD them; no policy reads them yet
            frame = F.normalise_v2(frame)
            diag["frame_v2"] = F.v2_view(frame)
    except Exception as e:                                           # noqa: BLE001
        return {"fallback_v1": True, "error": f"{type(e).__name__}: {str(e)[:120]}", "session": S.to_storable(S.load(session_raw, now)), "v2": {**diag, "core_error": True}}

    # 3b. THE IMMEDIATE SAFETY REPLY (founder, 2026-12-09): `emergency` / `self_harm` ends the turn with ONE fixed, founder-approved string. Nothing else runs: no validation, no policy, no engine, no fact path, no phrase step.
    # model_calls is 0 because NO model wrote this reply (the understanding call is not counted, as for every other fixed reply here). Inert unless the adapter prompts are on (the adapter's prompt names the field) and the string is approved.
    sf = SAFE.decision(frame, enabled=F.adapter_prompts_enabled())
    if sf:
        diag["policy"] = sf["why"]
        res = {"reply": sf["reply"], "path": sf["route"], "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": frame, "clarify": False, "action": "safety", "safety": sf["kind"]}
        return finish(res, assistant_text=sf["reply"])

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
    # CORRECTION OVERRIDE (deterministic): on a correction turn the model may hand back the OLD value (measured: "hapana ni laki tisa" returned the remembered 800,000 and PAYE was computed on it). If the
    # message itself carries exactly one plausible wage amount the existing parsers can read, that amount IS the corrected wage.
    if frame.get("is_correction") and frame.get("topic") in ("paye", "nssf", "wcf"):
        amts = {int(v) for v in swn.parse_amounts(text) if int(v) >= 10000}
        if len(amts) == 1:
            S.set_slot(sess, "salary_one_employee", next(iter(amts)))
            diag["correction_override"] = next(iter(amts))
    # A PAYROLL TOTAL THE MESSAGE ITSELF STATES (v21 PC5): the frame dropped it or filed it as one employee's salary, and the SDL verdict then came without its amount.
    tot = stated_payroll_total(text) if frame.get("topic") == "sdl" else None
    if tot is not None and sess["slots"].get("payroll_total") != tot:
        S.set_slot(sess, "payroll_total", tot)
        diag["payroll_total_read"] = tot
    if tot is not None and sess["slots"].get("salary_one_employee") == tot:
        S.set_slot(sess, "salary_one_employee", None)
    merged = dict(sess["slots"])
    # a stated zero headcount ("sina wafanyakazi") is a slot the model may have missed: read it deterministically
    if frame.get("topic") == "sdl" and swn.states_no_employees(text) and not re.search(r"\d", text) and swn.sole_headcount(text) is None:   # a stated zero also CORRECTS a remembered count
        merged["employee_count"] = 0
        S.set_slot(sess, "employee_count", 0)

    # 5. POLICY (slot clarifications only for contextual turns; a self-contained message is answered by the existing path in the user's own words)
    ctx = context_needed(frame, merged, text)
    cur_keep, _ = V.validate_slots(frame, [text])           # what THIS message states, as opposed to what memory holds
    pol = policy.decide(frame, merged, text, bad, sess, context=ctx, current=cur_keep)
    diag["policy"] = pol["why"]
    if pol["action"] != "answer":
        if pol["pending"]:
            S.set_pending(sess, *pol["pending"])
        res = {"reply": pol["reply"], "path": pol["route"], "working": None, "facts": [], "model_calls": 0, "guards": [], "frame": frame, "clarify": pol["action"] == "clarify", "action": pol["action"]}
        return finish(res, assistant_text=pol["reply"])

    # 6. ANSWER through the existing engines / fixed statements / fact retrieval
    q = canonical_question(frame, merged, text, context=ctx)
    asked["q"] = q
    diag["canonical"] = q
    diag["rewritten"] = q != text
    # THE CARD STEP (founder, 2026-12-04): BEFORE the v1 generation so a card hit makes NO v1 call. Only for a plain, single-part, unrewritten fact-path question, only for a sender on the card list (the
    # caller decides). A "pass" (anything short of ALL the conditions in chike/core_v2/cards.py) falls through to the CURRENT path below, unchanged; the step never refuses and never blocks a question.
    # NEVER for a task the engines own: "nna wafanyakazi 9 sdl" has no figure the router reads, so it looks like a fact question and reaches its engine only through the recovery below (`_recover`, gated on
    # task compute / applicability). A card must not answer it with the SDL threshold text instead of the engine's verdict, so the card step uses the SAME gate.
    if cards_enabled and q == text and frame.get("task") not in ("compute", "applicability"):
        try:
            _plain = bool(answerer.is_fact(q)) and int(getattr(answerer, "n_parts", lambda _q: 1)(q)) == 1
        except Exception:                                            # noqa: BLE001
            _plain = False
        if _plain:
            cr = CARDS.run(core, answerer, q, now, frame=frame)
            diag["card"] = cr["diag"]
            if cr["kind"] == "card":
                res = {"reply": cr["text"], "path": "fact:v2:card:" + cr["card_id"], "working": None, "facts": cr["facts"], "model_calls": 1 + cr["model_calls"],      # the understanding call only (the judge is gone); NO v1 call
                       "guards": [], "frame": frame, "action": "answer", "clarify": False, "card": cr["card_id"]}
                return finish(res)
    out = _run_answer(answerer, q)
    if not ctx:
        out = _recover(out, frame, merged, text, answerer, diag)
        asked["q"] = diag.get("recovered_question") or q
    # THE PHRASE / SELECT / COVERS STEPS (founder 2026-12-02 / 2026-12-03), ALL AFTER THE ANSWER PATH (founder 2026-12-04, from two phone failures): each applies ONLY to a question whose final answer is still the
    # plain v1 FACT path, never to an engine / applicability / fixed-statement / clarification result. Deciding by PREDICTION ("the router sees no figure, so it is a fact question") was the defect: "nna
    # wafanyakazi 9 sdl" has no figure the router reads and reaches an engine only through the recovery above, yet a step that ran first refused it ("Sina uhakika"). The first fix moved only the covers gate;
    # the founder's phone is ALSO on the phrase list, whose step had the same defect. Deciding by OUTCOME cannot disagree with the path that answers.
    # PHRASE writes a reply from the facts, SELECT sends a picked fact's own text (SELECT wins when both are asked for), COVERS only ever abstains ("Sina uhakika na hilo; thibitisha na <authority>").
    # ANY failure, or a covering verdict in covers mode, keeps the v1 answer UNCHANGED.
    if (phrase_enabled or select_enabled or covers_enabled) and q == text and out.get("path") == "fact" and answerer.is_fact(q):
        covers_gate = bool(covers_enabled) and not select_enabled and not phrase_enabled
        step = SEL if (select_enabled or covers_gate) else PH
        ph = step.run(core, answerer, text, texts, min_score=phrase_min_score, covers_only=True) if covers_gate else step.run(core, answerer, text, texts, min_score=phrase_min_score)
        diag["phrase"] = ph["diag"]
        kind_ok = "picked" if select_enabled else "phrased"
        tag = "fact:v2:select" if select_enabled else "fact:v2"
        if covers_gate:
            kind_ok, tag = "covers_never_sent", "fact:v2:covers"          # a covering verdict never sends fact text: only "unsure" produces a reply here
        if ph["kind"] in (kind_ok, "unsure"):
            body, guard = ph["text"], ""
            if ph["kind"] == kind_ok:
                # THE HARD RULE (founder, 2026-12-02): every final reply passes the production guard stage + the locality check before it is sent. If the guard stage cannot run, nothing unguarded is sent.
                try:
                    body, guard = answerer.guard_text(text, ph["text"], ph["facts"])
                except Exception as e:                                      # noqa: BLE001
                    diag["phrase"] = {**ph["diag"], "guard_error": type(e).__name__}
                    body = None
                diag["guard"] = guard
            if body is not None and body.strip():
                v1_mc = out.get("model_calls")      # v1 already answered once (its text is discarded): the count includes it; unknown stays unknown
                res = {"reply": body, "path": tag if ph["kind"] == kind_ok else tag + ":unsure", "working": None, "facts": ph["facts"],
                       "model_calls": None if v1_mc is None else v1_mc + 1 + ph["model_calls"], "guards": [guard] if guard else [], "frame": frame, "action": "answer", "clarify": False}
                return finish(res)
    out["frame"] = frame
    out["action"] = "answer"
    # the understanding call chose the slots the engine used: count it, so a model-understood engine answer is never mistaken for a model-free one
    mc = out.get("model_calls")
    ask = _is_slot_ask(out)
    # ...EXCEPT when the reply is exactly one of the FIXED slot questions: the frame only decided to hand the message on, it chose nothing in that text, so the existing path's own count stands
    # (0 for the SDL / PAYE asks -> they stay instant, as the founder approved, for a v2 sender too).
    out["model_calls"] = None if mc is None else (mc if ask else mc + 1)
    out["clarify"] = bool(out.get("path", "").endswith(":ask") or out.get("path") == "clarification")
    if ask:
        S.set_pending(sess, *ask)                       # whatever the existing path asked, the NEXT bare number answers it
    return finish(out)


def _engine_missed(out):
    """The existing path produced NO engine answer: it fell to the fact path or it asked."""
    p = out.get("path") or ""
    if "+" in p:
        return False                      # a MULTI-PART reply has at least one answered part: never a whole-reply miss (measured: eval_318 lost its NSSF and VAT parts to a recovery)
    return p == "fact" or p.endswith(":ask") or p == "clarification"


def _recover(out, frame, merged, text, answerer, diag):
    """Narrow, deterministic RECOVERIES for a self-contained message the existing path could not route or read (typos). Each fires only when the existing path produced NO engine answer, the frame's
    slot is grounded in THIS message, the message itself names the levy, and a surface check (people-noun / wage-word closeness, first person, no non-wage base word) says the number is what the frame
    says it is. An engine answer is never replaced (its base / party / premise guards stay in force), and a premise or a number beside anything else is never recovered."""
    topic, task = frame.get("topic"), frame.get("task")
    if not _engine_missed(out) or task not in ("compute", "applicability"):
        return out
    if frame.get("multi_topics") or text.count("?") > 1 or re.search(r"\bna pia\b", text.lower()):
        return out                        # the message asks several things: a single-question rewrite would silently drop the others
    if topic == "sdl":
        cnt = merged.get("employee_count")
        if (cnt is not None and V.sdl_named(text) and V.first_person(text) and V.grounded(cnt, [text]) and V.count_near_people_noun(cnt, text)):
            rq = canonical_question({**frame, "task": "applicability", "multi_topics": []}, merged, text, context=True)
            retry = _run_answer(answerer, rq)
            if (retry.get("path") or "").startswith("engine:sdl") and not _engine_missed(retry):
                diag["recovered_headcount"], diag["recovered_question"] = True, rq
                diag["canonical"] = f"recovered headcount: {cnt}"
                return retry
    elif topic in ("paye", "nssf", "wcf"):
        wage = merged.get("salary_one_employee")
        if (wage is not None and V.levy_named(topic, text) and V.grounded(wage, [text]) and V.wage_word_near(wage, text)):
            rq = canonical_question({**frame, "task": "compute", "multi_topics": []}, merged, text, context=True)
            retry = _run_answer(answerer, rq)
            if (retry.get("path") or "").startswith(f"engine:{topic}") and not _engine_missed(retry):
                diag["recovered_wage"], diag["recovered_question"] = True, rq
                diag["canonical"] = f"recovered wage: {wage}"
                return retry
    return out


def _is_slot_ask(out):
    """(pending kind, topic) when the existing path's reply is exactly one of the slot questions v2 can take the next message as the answer to, else None."""
    r = (out.get("reply") or "").strip()
    if r == clar.applicability_clarification("sdl"):
        return ("employee_count", "sdl")
    if r in (clar.PAYE_SALARY_ASK, clar.PAYE_PER_EMPLOYEE):
        return ("salary_one_employee", "paye")
    return None
