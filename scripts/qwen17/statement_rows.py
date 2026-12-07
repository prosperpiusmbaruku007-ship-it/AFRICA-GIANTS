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

ASK_CODE = {"R": "rate_amount", "D": "deadline_when", "W": "who_pays", "P": "penalty", "T": "threshold_count", "H": "how_process", "O": "other"}
DATASET_REGISTER = {"formal": "formal", "rural": "rural_conversational"}     # everything else (everyday, business, sheng, mix, typo, fragment) is the business_market register
REGISTERS = {"formal", "everyday", "business", "rural", "mtaani", "mix", "typo", "fragment"}
AUTHORED_DIR = os.path.join(REPO, "docs", "qwen17_authored_questions")


def approved_statements():
    """{fact_key: statement text} for every statement whose approval is CURRENT (pinned text, not expired)."""
    out = {}
    for b, items in {"01": AS.BATCH_01, "02": AS.BATCH_02, "03": AS.BATCH_03, "04": AS.BATCH_04, "05": AS.BATCH_05, "06": AS.BATCH_06, "07": AS.BATCH_07, "08": AS.BATCH_08, "09": AS.BATCH_09, "10": AS.BATCH_10}.items():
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


def target(B, sid, ask, lead, pick):
    """The answer. With a lead (Ndiyo./Hapana.) the lead is followed by ONE sentence of the approved statement: the first by default, or sentence `pick` when the first does not answer the yes/no
    (the agricultural-company AMT question: 'Hapana.' + the exemption sentence, never 'Hapana.' + the sentence saying the tax applies)."""
    if lead and pick is not None:
        sents = B.sentences(B.SOURCES[sid]["text"])
        return lead + " " + sents[pick]
    return B.target_for(sid, ask, lead)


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
            ans = target(B, sid, ask, lead, q.get("pick"))
            reg = DATASET_REGISTER.get(q.get("reg", "everyday"), "business_market")
            facts = [fct] if i % 3 == 0 else [fct, B.pick(B.distractors(sid, 1))] if i % 3 == 1 else [B.pick(B.distractors(sid, 1)), fct]
            B.add_answer("AN01", ["AN02", "AN04", "AN06"], "C07", q["q"], facts, True, ans, template="apst:%s:%d" % (key, i), source=sid, surface="authored_" + q.get("reg", "everyday"), register=reg,
                         topic=s["topic"], ask_type=ask, fact_format=ffmt, polar_lead=lead, origin="approved_statement")
        qs = [q for q in auth.get(key, []) if not usable(key, q, st)]
        if qs:
            dis = B.distractors(sid, 2)
            q0 = qs[0]
            ask0 = ASK_CODE[q0.get("ask", "O")]
            B.add_answer("H02", ["AN01"], "C08", q0["q"], dis[:1] + [fct] + dis[1:], True, target(B, sid, ask0, q0.get("lead"), q0.get("pick")), template="apdis:" + key, source=sid, topic=s["topic"], ask_type=ask0,
                         fact_format=ffmt, polar_lead=q0.get("lead"), origin="approved_statement", register=DATASET_REGISTER.get(q0.get("reg", "everyday"), "business_market"))
            q1 = qs[-1]
            ask1 = ASK_CODE[q1.get("ask", "O")]
            B.add_answer("H01", ["H04"], "C09", q1["q"], B.distractors(sid, 2), False, "", template="apabs:" + key, source=sid, topic=s["topic"], ask_type=ask1, origin="approved_statement",
                         register=DATASET_REGISTER.get(q1.get("reg", "everyday"), "business_market"))
