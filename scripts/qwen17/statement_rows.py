# -*- coding: utf-8 -*-
"""Rows from APPROVED answer statements (2026-12-05; the loader the builder lacked).

WHAT IT USES: (a) the statements the founder approved (docs/answer_statements/approvals.json), PINNED: a statement counts only while its approval record's sha256 equals the CURRENT text and, for HIGH-churn fee
statements, while the approval has not expired (`answer_statements.approval_state`). A voided, edited, expired or never-approved statement produces NO rows. (b) the AUTHORED questions in
docs/qwen17_authored_questions/*.json: {fact_key: [{"q": ..., "reg": ..., "ask": ...}]}, written by the project in natural Tanzanian Swahili (no model wrote them; no answer figure is copied into a question).

WHAT IT BUILDS, per approved fact: one ANSWER row per authored question (the approved statement, tailored verbatim), one DISTRACTOR row (the right fact among two others), and one MISSING-FACT ABSTAIN row (the
question with only other facts in context, covers=false): the three row types the training gate asks for. A question that copies a figure/date/3-word run from the statement is rejected here too (sw_quality.copies_answer).

`approved_sources()` is read by build_dataset at import (sources `ap:<fact key>`); `generate(B)` is called by `build()` and uses the builder's own row helpers so the rows pass the same check_row as every other.
"""
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import answer_statements as AS  # noqa: E402
import sw_quality as SQ  # noqa: E402
import multipart as MP  # noqa: E402

ASK_CODE = {"R": "rate_amount", "D": "deadline_when", "W": "who_pays", "P": "penalty", "T": "threshold_count", "H": "how_process", "O": "other"}
DATASET_REGISTER = {"formal": "formal", "rural": "rural_conversational"}     # everything else (everyday, business, sheng, mix, typo, fragment) is the business_market register
REGISTERS = {"formal", "everyday", "business", "rural", "mtaani", "mix", "typo", "fragment"}
AUTHORED_DIR = os.path.join(REPO, "docs", "qwen17_authored_questions")


INCLUDE_V19 = AS.INCLUDE_V19      # CHIKE_V19_SOURCES, read once at import: build_v19.main sets it BEFORE build_dataset is imported


def approved_statements():
    """{fact_key: statement text} for every statement whose approval is CURRENT (pinned text, not expired)."""
    out = {}
    batches = {"01": AS.BATCH_01, "02": AS.BATCH_02, "03": AS.BATCH_03, "04": AS.BATCH_04, "05": AS.BATCH_05, "06": AS.BATCH_06, "07": AS.BATCH_07, "08": AS.BATCH_08, "09": AS.BATCH_09, "10": AS.BATCH_10, "11": AS.BATCH_11, "12": AS.BATCH_12}
    if INCLUDE_V19:      # v19 (2026-12-16): the 119 founder-approved v19 statements are writer sources ONLY for the v19 build (build_v19 sets CHIKE_V19_SOURCES before importing build_dataset); every v17/v18 reader, the relabel script and their pinned outputs keep the v18 source set
        batches["13"] = AS.BATCH_13
    for b, items in batches.items():
        for k, it in items.items():
            text = AS.parts(it)[0]
            if AS.approval_state(b, k, text) == "APPROVED":
                out[k] = text
    return out


def approved_sources(topic_of):
    return {"ap:" + k: {"id": "ap:" + k, "kind": "approved_statement", "topic": topic_of(k) or "other", "text": t, "ask_types": ["other"], "fact_key": k}
            for k, t in approved_statements().items()}


def authored():
    """{fact_key: [question dicts]} from every authored file, in file order."""
    out = {}
    for p in sorted(glob.glob(os.path.join(AUTHORED_DIR, "*.json"))):
        for k, qs in json.load(io.open(p, encoding="utf-8")).items():
            if k.startswith("_"):
                continue
            out.setdefault(k, []).extend(qs)
    return out


# SELF-CONTAINED FORMS (founder, 2026-12-08, q17_07191): a polar answer that must use a sentence which cannot stand alone ("Wengine wanatoa risiti ya mkono ...") uses this founder-given form instead. Keyed by the exact
# original sentence, so an edit to the approved statement voids the entry (it simply stops matching and the builder fails on the dependent opener instead of shipping it).
SELF_CONTAINED = {
    "Wengine wanatoa risiti ya mkono yenye nakala.":
        "Asiyesajiliwa VAT, asiye kwenye orodha ya TRA na mwenye mauzo chini ya TZS 11,000,000 anatoa risiti ya mkono yenye nakala.",
}


def target(B, sid, ask, lead, pick, question=None):
    """The answer. With a lead (Ndiyo./Hapana.) the lead is followed by ONE sentence of the approved statement: the first by default, or sentence `pick` when the first does not answer the yes/no
    (the agricultural-company AMT question: 'Hapana.' + the exemption sentence, never 'Hapana.' + the sentence saying the tax applies)."""
    if lead and pick is not None:
        sents = B.sentences(B.SOURCES[sid]["text"])
        sent = SELF_CONTAINED.get(sents[pick], sents[pick])
        if B.DEPENDENT_OPENER.search(sent):
            raise ValueError("polar answer would start from a sentence that cannot stand alone: " + sent[:60])
        if B.SELF_LEADING.search(sent):                              # that sentence already leads with its own verdict: the answer is the full statement, never "Ndiyo. Si ..." (founder 2026-12-08)
            return B.SOURCES[sid]["text"]
        return lead + " " + sent
    return B.target_for(sid, ask, lead, question)


def usable(key, q, statement):
    """'' if the authored question may be used with this statement, else the reason."""
    why = SQ.copies_answer(q["q"], statement)
    if why:
        return "copies_answer: " + why
    if q.get("ask", "O") not in ASK_CODE:
        return "unknown ask code"
    if q.get("reg") not in REGISTERS:
        return "unknown register tag " + repr(q.get("reg"))
    if q.get("reg") == "mtaani" and SQ.kenyan_markers(q["q"]):
        return "Kenyan Sheng marker: " + ",".join(SQ.kenyan_markers(q["q"]))
    if q.get("lead") and q.get("pick") is not None:
        import re
        n = len([x for x in re.split(r"(?<=[.!?])\s+", statement.strip()) if x])
        if not (0 <= q["pick"] < n):
            return "pick outside the statement"
    return ""


def coverage():
    """{'approved': n, 'with_questions': n, 'questions': n, 'rejected': [(key, q, why)]}: what the loader will actually use. Used by the report and the tests."""
    appr, auth = approved_statements(), authored()
    rej, used, with_q = [], 0, 0
    for k, st in appr.items():
        ok = [q for q in auth.get(k, []) if not usable(k, q, st)]
        rej += [(k, q["q"], usable(k, q, st)) for q in auth.get(k, []) if usable(k, q, st)]
        used += len(ok)
        with_q += bool(ok)
    return {"approved": len(appr), "with_questions": with_q, "questions": used, "rejected": rej,
            "authored_for_unapproved": sorted(k for k in auth if k not in appr)}


def with_s1(B, key, question, ans):
    """A multi-part authored question whose statement covers only some parts (docs/multipart_adjudication.json, `uncovered`): the covered part is answered, then the
    founder-approved S1 names the part with no information (founder, 2026-12-08; scripts/qwen17/multipart.py). Every other question is returned unchanged."""
    part = MP.uncovered_part(key, question)
    return (ans + " " + B._s1(part)) if part else ans


_PART_NOUN = {"rate_amount": "kiwango cha {t}", "deadline_when": "muda wa mwisho wa {t}", "penalty": "adhabu ya {t}", "threshold_count": "kizingiti cha {t}", "who_pays": "nani analipa {t}", "how_process": "utaratibu wa {t}"}
_PART_TOPICS = {"sdl", "paye", "nssf", "wcf", "vat", "efd", "osha"}


def partial_twin(B, sid_present, ask_present, sid_missing, ask_missing, q_present=None):
    """PARTIAL TWIN (founder, 2026-12-08): the SAME two-part question with the facts of ONE part only. Returns (answer, s1_phrase) or None.
    Answer = the covered part (verbatim, tailored) + S1 naming the other part. None when the missing part has no clean noun phrase (ask 'other', or a topic outside the short list) or when the shown
    statement already carries the missing ask's cue words (then the part is not clearly uncovered and the twin would teach 'Sina taarifa' over a fact that is there: R28's mirror)."""
    import re
    topic = B.SOURCES[sid_missing]["topic"]
    tpl = _PART_NOUN.get(ask_missing)
    rx = B.CUES.get(ask_missing)
    if not tpl or topic not in _PART_TOPICS or not rx or re.search(rx, B.SOURCES[sid_present]["text"], re.I):
        return None
    phrase = tpl.format(t=B.SW_TOPIC[topic])
    return B.target_for(sid_present, ask_present, None, q_present) + " " + B._s1(phrase), phrase


def generate(B):
    """Add the rows. B is the build_dataset module (its helpers keep these rows identical in shape to every other row)."""
    auth = authored()
    for key, st in approved_statements().items():
        sid = "ap:" + key
        if sid not in B.SOURCES:
            continue
        s = B.SOURCES[sid]
        fct, ffmt = B.ans_fact(sid)
        for i, q in enumerate(auth.get(key, [])):
            if usable(key, q, st):
                continue
            ask = ASK_CODE[q.get("ask", "O")]
            lead = q.get("lead")
            ans = with_s1(B, key, q["q"], target(B, sid, ask, lead, q.get("pick"), q["q"]))
            reg = DATASET_REGISTER.get(q.get("reg", "everyday"), "business_market")
            facts = [fct] if i % 3 == 0 else [fct, B.pick(B.distractors(sid, 1))] if i % 3 == 1 else [B.pick(B.distractors(sid, 1)), fct]
            B.add_answer("AN01", ["AN02", "AN04", "AN06"], "C07", q["q"], facts, True, ans, template="apst:%s:%d" % (key, i), source=sid, surface="authored_" + q.get("reg", "everyday"), register=reg,
                         topic=s["topic"], ask_type=ask, fact_format=ffmt, polar_lead=B.effective_lead(lead, ans), origin="approved_statement")
        qs = [q for q in auth.get(key, []) if not usable(key, q, st)]
        if qs:
            dis = B.distractors(sid, 2)
            q0 = qs[0]
            ask0 = ASK_CODE[q0.get("ask", "O")]
            ans0 = with_s1(B, key, q0["q"], target(B, sid, ask0, q0.get("lead"), q0.get("pick"), q0["q"]))
            B.add_answer("H02", ["AN01"], "C08", q0["q"], dis[:1] + [fct] + dis[1:], True, ans0, template="apdis:" + key, source=sid, topic=s["topic"], ask_type=ask0,
                         fact_format=ffmt, polar_lead=B.effective_lead(q0.get("lead"), ans0), origin="approved_statement", register=DATASET_REGISTER.get(q0.get("reg", "everyday"), "business_market"))
            q1 = qs[-1]
            ask1 = ASK_CODE[q1.get("ask", "O")]
            B.add_answer("H01", ["H04"], "C09", q1["q"], B.distractors(sid, 2), False, "", template="apabs:" + key, source=sid, topic=s["topic"], ask_type=ask1, origin="approved_statement",
                         register=DATASET_REGISTER.get(q1.get("reg", "everyday"), "business_market"))
            # GROWTH PASS (2026-12-07): contrastive twins. The SAME authored question that has an ANSWER row above also gets an ABSTAIN row whose context holds only other facts (covers=false), for up to two
            # more questions per fact, so the model sees the identical question answered when the right fact is present and declined when it is not.
            for tq in {id(x): x for x in (qs[len(qs) // 2], qs[min(2, len(qs) - 1)]) if x is not q1}.values():
                B.add_answer("H01", ["H04"], "C09", tq["q"], B.distractors(sid, 2), False, "", template="apabs_twin:%s:%d" % (key, qs.index(tq)), source=sid, topic=s["topic"],
                             ask_type=ASK_CODE[tq.get("ask", "O")], origin="approved_statement", surface="contrastive_twin", register=DATASET_REGISTER.get(tq.get("reg", "everyday"), "business_market"))
    generate_growth(B)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# GROWTH PASS (founder, 2026-12-07): more multi-turn rows from the APPROVED facts, no new answer text and no invented figure.
#   (1) FOLLOW-UP WITH CARRIED CONTEXT (an UNDERSTAND row, rule CV01): the history is an authored question about the fact plus the production answered-turn placeholder; the follow-up ("na adhabu yake je?")
#       asks a DIFFERENT thing about the same topic, and the frame the model must write carries that topic, that ask and `fu=True`. The model learns to resolve "yake" from the conversation; no answer is written.
#   (2) TWO-PART QUESTION (an ANSWER row, rule CV05): two authored questions about two approved facts of the SAME topic and DIFFERENT asks, joined in one message; the answer is the two approved statements,
#       each part answered from its own fact (CV05: never merged into one number). Pairs are fixed by sorted key order, so a rebuild reproduces them.
FOLLOWUPS = {
    "penalty": ["na adhabu yake je?", "ukichelewa adhabu ni nini?", "na penalti yake?", "adhabu ya kuchelewa je"],
    "deadline_when": ["na inalipwa lini?", "mwisho wa kulipa ni lini?", "na tarehe yake?", "deadline yake ni lini boss?"],
    "who_pays": ["na nani analipa?", "hiyo inamhusu nani?", "mwajiri au mfanyakazi?", "nani anabeba huo mzigo"],
    "rate_amount": ["na kiwango chake?", "ni kiasi gani hasa?", "na rate yake ni ngapi?", "kiwango cha hiyo je"],
    "threshold_count": ["na mimi inanihusu?", "inaanza kunihusu lini?", "na biashara ndogo je?", "hiyo ni kwa wote?"],
    "how_process": ["na nafanyaje kuipata?", "hatua zake ni zipi?", "naanzia wapi?", "how do I do it kwa simu?"],
}
_FU_REGS = {"formal", "everyday", "business", "rural", "mtaani", "mix"}


def _grow_topic(B, sid):
    t = B.SOURCES[sid]["topic"]
    return t if t and t != "other" else None


def generate_growth(B):
    """The two growth generators. Called by `generate`; split out so tests can run it on its own."""
    import re
    auth = authored()
    appr = approved_statements()
    PH_ = B.F.ANSWER_PLACEHOLDER
    usable_q = {}
    for key, st in appr.items():
        sid = "ap:" + key
        if sid not in B.SOURCES:
            continue
        usable_q[key] = [q for q in auth.get(key, []) if not usable(key, q, st) and q.get("reg") in _FU_REGS and not q.get("lead") and len(q["q"].split()) >= 4]
    # (1) follow-ups: up to three per fact, each with a different asked-thing than the history question
    for key in sorted(usable_q):
        sid = "ap:" + key
        topic = _grow_topic(B, sid)
        qs = usable_q[key]
        if not topic or not qs:
            continue
        asks = [a for a in FOLLOWUPS]
        for j in range(3):
            aq = qs[(j * 3 + 1) % len(qs)]
            cand = [a for a in asks if a != ASK_CODE.get(aq.get("ask", "O"))]
            ask = cand[(sum(map(ord, key)) + j) % len(cand)]
            text = FOLLOWUPS[ask][(sum(map(ord, key)) // 7 + j) % len(FOLLOWUPS[ask])]
            B.add_understand("CV01", ["CV02"], "C04", [("user", aq["q"]), ("assistant", PH_)], text, B.frame(topic, ask, fu=True), surface="followup_ctx", turn_pos="follow_up",
                             template="fuctx:%s:%d" % (ask, j), length="sentence", origin="approved_statement_ctx", register="business_market")
    # (2) two-part questions
    by_topic = {}
    for key in sorted(usable_q):
        sid = "ap:" + key
        topic = _grow_topic(B, sid)
        if topic and usable_q[key] and len(appr[key]) <= 200:
            by_topic.setdefault(topic, []).append(key)
    for topic, keys in sorted(by_topic.items()):
        for n, ka in enumerate(keys):
            kb = keys[(n + 1) % len(keys)]
            if ka == kb:
                continue
            qa = usable_q[ka][n % len(usable_q[ka])]
            qb = usable_q[kb][(n + 2) % len(usable_q[kb])]
            if ASK_CODE.get(qa.get("ask", "O")) == ASK_CODE.get(qb.get("ask", "O")) or qa["reg"] in ("fragment", "typo") or qb["reg"] in ("fragment", "typo"):
                continue
            if qa["q"] == qb["q"]:
                continue
            sa, sb = "ap:" + ka, "ap:" + kb
            joined = qa["q"].rstrip("?. ") + (", na pia " if n % 2 else " na ") + B.lcfirst(qb["q"])
            fa, _ = B.ans_fact(sa)
            fb, _ = B.ans_fact(sb)
            ans = B.target_for(sa, ASK_CODE[qa.get("ask", "O")], None, qa["q"]) + " " + B.target_for(sb, ASK_CODE[qb.get("ask", "O")], None, qb["q"])
            B.add_answer("CV05", ["U10"], "C05", joined, [fa, fb], True, ans, template="apmp:%s:%s" % (ka, kb), source=sa + "+" + sb, topic=topic, origin="approved_statement",
                         surface="authored_pair", register="business_market")
            for (xs, xa, xq, ys, ya, xf, side) in ((sa, ASK_CODE[qa.get("ask", "O")], qa["q"], sb, ASK_CODE[qb.get("ask", "O")], fa, "a"), (sb, ASK_CODE[qb.get("ask", "O")], qb["q"], sa, ASK_CODE[qa.get("ask", "O")], fb, "b")):
                pt = partial_twin(B, xs, xa, ys, ya, xq)
                if pt:
                    B.add_answer("H03", ["CV05", "H01"], "C05", joined, [xf, B.pick(B.distractors(xs, 1))], True, pt[0], template="apmp_partial:%s:%s:%s" % (ka, kb, side), source=xs, topic=topic,
                                 origin="approved_statement", surface="authored_pair_partial", register="business_market")
