# -*- coding: utf-8 -*-
"""FLOORS PLAN STEP 3 (2026-12-07): ANSWER-RULE banks (AN, H, TN) from REVIEWED phrase banks.

Principle (docs/decisions/2026-12-06_answer_rule_banks_proposal.md): NO NEW FACTUAL SENTENCE IS WRITTEN. Every answer in a row is one of
  (1) an approved statement (docs/answer_statements/approvals.json, pinned: an edited, voided or expired statement is absent), tailored by the builder's own `target_for`;
  (2) one of the founder-approved fixed strings S1-S4 (docs/answer_rule_strings.json, pinned by sha256; a changed string REFUSES, it is never used);
  (3) an empty abstain (covers=false), the code supplies the abstain line.
Only the QUESTION side is authored (bank items), gated exactly like the step-2 banks (phrase_banks.answer_bank_files / approved_answer_banks; the advisor's recorded review admits a bank to the build,
the founder's reads are AWAITED and training refuses while a row from a bank awaiting them is in the dataset).

Bank modes (one per bank):
  answer     AN02 / AN05 / AN06 / AN07 / AN10  an approved statement answers; the question carries a decoy figure, a stale one, or bait for the forbidden content.
  usd        AN03  a dollar question about a fact stated in shillings; the answer stays in shillings (no USD is ever invented).
  abstain    AN03 / AN11  the question asks for a figure, or names a qualifier, that the facts shown do not hold; covers=false. Every fact shown is checked mechanically to LACK the asked thing (`lack`) or the qualifier (`qual`).
  partial    H03 (and AN07 past-figure asks)  GENUINELY SEPARATE parts: the statement answers the covered part, then S1 names the part with no information. NEVER used for a qualifier of the same subject (advisor, 2026-12-07:
             "general statement + S1" implies the general rule applies to the narrow case, which is sometimes wrong: AN11 uses the qualifier-specific fact or abstains).
  s2a, s2b   H07   no date arithmetic: S2a / S2b state the period from the statement (a verbatim substring of it, asserted); S2b only where the facts hold no penalty (asserted).
  s4         TN04  S4 (no guarantee), then the approved statement for the rule just explained. Answer stage.
  understand CV06-CV12 / TN03 / RT06 / RT07 / U11 (bank d)  an UNDERSTAND row (the model writes the frame, no answer text): the message, an optional conversation `hist` built ONLY from production strings (tokens @PH answered-turn
             placeholder, @CLARIFY, @GREET, @SDLASK, @MENU with `menu_for` = the opener that produced it), and the gold frame fields (`topic`, `ask`, `fr` extras such as fu / conf / st / card_id / qualifier). RT06 items name the fixed
             statement `source` (st:...). No answer text is trained in this mode.
  multi      CV05  a two-part question answered from TWO approved statements, in order (`facts`: [a, b], `asks`: [ask a, ask b]); each part is answered, none is merged into one number.
  route      TN04  an UNDERSTAND row (like the AB banks): "are you human / did you ask TRA" routes EARLY to the fixed reply S3, and "did a PERSON check this" routes to the approved who_reads reply. The reply text is sent by code,
             never written by the model, so no answer text is trained here.

CONTRASTIVE TWINS (advisor, 2026-12-07, item 4): every abstain, partial and S2b item carries a `twin`: the SAME question (`same: true`) or an analogous one (`t`) with the missing fact PRESENT in the prompt, and the answer covers it
fully from that fact. Without twins a row that says "Sina taarifa" is taught with no counter-example and the model learns to say it by habit (H05, over-refusal). The twin rows carry the item's own primary rule and H05 as secondary.
`twin.has` must match the statements shown (a positive control: the twin really holds what the item lacks).

    python scripts/qwen17/gen_floors_step3.py --validate     -> problems in every step-3 bank (exit 1 if any)
    python scripts/qwen17/gen_floors_step3.py --review       -> REVIEW_<bank>.md (every phrase) for the advisor
"""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import phrase_banks as PB  # noqa: E402

STRINGS_PATH = os.path.join(PB.REPO, "docs", "answer_rule_strings.json")
VARIANTS = ["", "opener", "lower", "typo"]                  # the builder's own noise: a variant adds no content
REGS = {"formal", "everyday", "business", "rural", "mix", "mtaani"}
MODES = {"answer", "usd", "abstain", "partial", "s2a", "s2b", "s4", "route", "understand", "multi"}
HIST_TOKENS = {"@PH", "@CLARIFY", "@GREET", "@MENU", "@SDLASK"}      # production strings only, resolved at build time (never typed here)
REPLIES = {"s3", "who_reads"}
_WH = re.compile(r"\b(?:nini|lini|gani|\w*ngapi|vipi|wapi|nani|kiasi|ipi|zipi|yapi|upi|lipi|kipi|when|what|how|which|who|where|much|many|why|kwanini|mangapi|\w+je|\bau\b|orodha|ngazi|tofauti)\b", re.I)
_POLAR_EN = re.compile(r"^(can|do|does|is|are|will|should|must)\b", re.I)
_PLACEHOLDER = re.compile(r"<[^>]+>")
# Advisor, 2026-12-07 (item 1): an EXEMPT statement ("zimesamehewa", "hazitozwi") can never carry a "Ndiyo." lead on a "do I charge / pay" question: the lead must match what the fact says.
_EXEMPT_STATEMENT = re.compile(r"zimesamehewa|imesamehewa|kimesamehewa|zimesamehewa|hazitozwi|haitozwi|hautozwi|hawatozwi|hazitozwa|haitozwa", re.I)
_CHARGE_QUESTION = re.compile(r"\b(?:natoza|nitoze|nitozwe|ninatoza|toza|kutoza|inatozwa|zinatozwa|hutozwa|tozwa|nalipa|nilipe|ninalipa|nitalipa|inalipiwa|zinalipiwa|ananitoza|wanatoza)\b", re.I)
_ACRONYM_CASING = re.compile(r"\b[a-z][A-Z]{2,}\b")      # "sDL", "wCF": the builder drops such a row (check_row); catch it at authoring (2026-12-07: 40 rows came from a bad authoring helper, not from a noise variant)
# A fact whose approved statement was REWRITTEN and awaits the founder's re-approval. An item that depends on it (as its fact or its twin's) is DORMANT: it builds no rows (a base row without its twin would teach "Sina taarifa" with no
# counter-example) and is not a validation error; it revives by itself when the approval is recorded. R35: a hold without an expiry lapses, so each entry carries one and tests/test_step3_banks.py FAILS once it has passed.
REAPPROVAL_PENDING = {"efd_receipt_per_transaction_no_minimum": "2026-12-15"}      # 2026-12-08: its redrafted statement awaits the founder (batch 10, #6; R35 expiry). WAS EMPTY EXCEPT THIS: 2026-12-08: EMPTY. efd_threshold_tzs_11m and efd_not_every_business were APPROVED by the founder (batch 10, hash-pinned; the not-every statement with "Wengine wanatoa risiti ya mkono yenye nakala." added); their dormant bank items are live again. Add {key: iso expiry} only while a statement awaits (re-)approval (R35).
FRAME_ROUTE = {"topic": "other", "ask": "other", "st": True}      # the same frame the AB banks use (docs/qwen17_phrase_banks/step2a_scope_about.json)


def fixed_string(sid):
    """The approved wording of S1 / S2a / S2b / S3 / S4, or a REFUSAL: the text must equal its pinned sha256 (an edit voids the approval)."""
    pins = json.load(io.open(STRINGS_PATH, encoding="utf-8"))
    rec = pins[sid]
    if hashlib.sha256(rec["text"].encode("utf-8")).hexdigest() != rec["sha256"]:
        raise RuntimeError("fixed string %s does not match its pinned sha256: refusing to use it" % sid)
    return rec["text"]


def fill(sid, value):
    """The fixed string with its single placeholder replaced by `value` (a phrase taken from the question or from the approved statement, never invented)."""
    text = fixed_string(sid)
    assert len(_PLACEHOLDER.findall(text)) == 1, sid
    return _PLACEHOLDER.sub(lambda m: value, text, count=1)


def authored_patterns():
    """Compiled patterns for the verbatim check in build_dataset (`_AUTHORED`): the pinned S1-S4 wording with each placeholder matching a phrase. Built FROM the pinned file, so an edited string stops matching (and the row is dropped)."""
    out = []
    for sid in ("S1", "S2a", "S2b", "S3", "S4"):
        parts = _PLACEHOLDER.split(fixed_string(sid))
        out.append(re.compile(".+?".join(re.escape(x) for x in parts)))
    return out


def _norm(s):
    return re.sub(r"\s+", " ", s.lower())


def _yesno_without_lead(t, lead):
    q = t.rstrip()
    return q.endswith("?") and (not _WH.search(q) or bool(_POLAR_EN.match(q))) and not lead


def _twin_problems(tag, bank, it, statements, copies):
    bad = []
    tw = it.get("twin")
    mode = bank["mode"]
    if mode not in ("abstain", "partial", "s2b"):
        return bad
    if not tw:
        return [tag + ("no `twin`: a row that says 'Sina taarifa' needs a paired row with the missing fact present (advisor, 2026-12-07)",)]
    keys = tw.get("facts") or []
    for k in keys:
        if k not in statements:
            bad.append(tag + ("twin fact %r has no current approved statement" % k,))
    if bad:
        return bad
    if not tw.get("same") and not tw.get("t"):
        bad.append(tag + ("a twin is `same` or has its own question `t`",))
    tq = it["t"] if tw.get("same") else tw.get("t", "")
    if tw.get("t") and tw.get("reg") not in REGS:
        bad.append(tag + ("twin register %r" % tw.get("reg"),))
    if _yesno_without_lead(tq, tw.get("lead")) and mode != "s2b":
        bad.append(tag + ("twin: yes/no question without a lead",))
    ans_keys = tw.get("answer_from") or ([keys[0]] if mode == "abstain" else keys)
    joined = " ".join(statements[k] for k in ans_keys)
    if not tw.get("has") or not re.search(tw["has"], joined, re.I):
        bad.append(tag + ("twin.has %r does not match the statements the answer is built from" % tw.get("has"),))
    if copies:
        for k in ans_keys:
            why = copies(tq, statements[k])
            if why:
                bad.append(tag + ("twin question copies the answer (%s): %s" % (k, why),))
    if mode == "s2b":
        per = tw.get("period", "")
        if len(keys) != 2 or not per or _norm(per) not in _norm(statements[keys[0]]):
            bad.append(tag + ("an S2b twin needs facts [deadline fact, penalty fact] and a `period` that is verbatim in the first",))
    if mode == "partial" and len(keys) < 2 and not tw.get("one_fact"):
        bad.append(tag + ("an H03 twin answers BOTH parts: it needs both facts (or `one_fact: true` when ONE fact holds both parts)",))
    return bad


# 2026-12-07 (founder, batch 09): the approved ELRA scope fact (elra_application_scope) says the Act covers ALL workers of Tanzania Bara except the listed uniformed services, so an abstain on 'annual leave for a restaurant worker /
# a teacher' is no longer true: the leave fact answers it. Such an item builds NO rows (a retirement, not a new unreviewed row: the bank file and its pinned advisor review are unchanged); the converted questions are authored
# under the answering facts (docs/qwen17_authored_questions/batch_01r.json). Keyed by the item's own `qual`, with the reason.
RETIRED_QUALIFIERS = {
    "mfanyakazi wa mgahawa": "ELRA scope (all workers): restaurant workers are covered; annual_leave_days answers (batch_01r)",
    "walimu": "ELRA scope (all workers): private-school teachers are covered; annual_leave_days answers (batch_01r)",
}


# 2026-12-08 (founder approved the EFD statements, batch 10): two bank items were authored against the PREVIOUS wording of an EFD statement and are no longer sound with the approved one: the AN03 "price of an EFD machine"
# abstain (the shown statement now carries TZS 11,000,000, so the lack-of-a-figure premise is false) and the AN11 VICOBA/TIN abstain whose twin asks "Sina namba ya VAT" (the statement says "Asiyesajiliwa VAT"). Each builds NO rows
# (a retirement; the bank files and their pinned advisor reviews are unchanged) until the next bank review re-authors them. Keyed by the item's own question text, with the reason.
RETIRED_ITEMS = {
    "Mashine ya EFD inauzwa shilingi ngapi?": "the shown EFD statement now carries a TZS figure: the missing-figure premise is false; re-author at the next bank review",
    "TIN kwa kikundi cha VICOBA naomba ndani ya siku ngapi?": "its twin asks about a VAT number; the approved EFD statement words the group 'Asiyesajiliwa VAT'; re-author at the next bank review",
}


def dormant(item, statements):
    """True when the item depends on a fact in REAPPROVAL_PENDING that has no CURRENT approved statement (as its fact, or in its twin), or is an abstain whose qualifier is in RETIRED_QUALIFIERS."""
    if item.get("qual") in RETIRED_QUALIFIERS or item.get("t") in RETIRED_ITEMS:
        return True
    keys = [item.get("fact"), item.get("ctx")] + list((item.get("twin") or {}).get("facts") or [])
    return any(k in REAPPROVAL_PENDING and k not in statements for k in keys if k)


def validate(data, statements, texts, kenyan=None, copies=None, allrows=None):
    """Problems in one bank file (an empty list = sound). statements: {fact key: approved statement}; texts: {fact key: [every text of that fact the model may be shown]}; allrows: every served index row (to prove an
    abstain qualifier is genuinely absent from the corpus). kenyan(q) and copies(q, statement) are the quality checks (sw_quality), injected so the tests can run them without importing the builder."""
    bad = []
    for bname, bank in data["banks"].items():
        mode = bank.get("mode")
        if mode not in MODES:
            bad.append((bname, 0, "unknown mode " + repr(mode)))
            continue
        for i, it in enumerate(bank["items"], 1):
            t = it.get("t", "")
            tag = (bname, i, t[:60])
            if dormant(it, statements):
                continue
            if it.get("reg") not in REGS:
                bad.append(tag + ("register " + repr(it.get("reg")),))
            if kenyan and it.get("reg") == "mtaani" and kenyan(t):
                bad.append(tag + ("Kenyan Sheng marker",))
            if mode not in ("s4", "route", "understand") and _yesno_without_lead(t, it.get("lead")):
                bad.append(tag + ("yes/no question without a lead",))
            if _PLACEHOLDER.search(t):
                bad.append(tag + ("a placeholder in a question",))
            if _ACRONYM_CASING.search(t):
                bad.append(tag + ("an acronym with a lower-case first letter (the builder would drop the row)",))
            if mode == "understand":
                if not it.get("topic") or not it.get("ask"):
                    bad.append(tag + ("an understand item needs `topic` and `ask`",))
                for turn in it.get("hist") or []:
                    if turn[0] not in ("user", "assistant") or (turn[0] == "assistant" and turn[1] not in HIST_TOKENS):
                        bad.append(tag + ("history turn %r: an assistant turn must be a production token %s" % (turn, sorted(HIST_TOKENS)),))
                    if turn[0] == "assistant" and turn[1] == "@MENU" and not it.get("menu_for"):
                        bad.append(tag + ("an @MENU turn needs `menu_for` (the opener that produced the menu)",))
                if it.get("source") and not str(it["source"]).startswith("st:"):
                    bad.append(tag + ("`source` is a fixed-statement source (st:...)",))
                if it.get("fact"):
                    bad.append(tag + ("an understand item names no fact",))
                continue
            if mode == "multi":
                fk = it.get("facts") or []
                ak = it.get("asks") or []
                if len(fk) != 2 or len(ak) != 2:
                    bad.append(tag + ("a multi item needs exactly two `facts` and two `asks`",))
                    continue
                for k in fk:
                    if k not in statements:
                        bad.append(tag + ("fact %r has no current approved statement" % k,))
                    elif copies and copies(t, statements[k]):
                        bad.append(tag + ("the question copies the answer (%s): %s" % (k, copies(t, statements[k])),))
                if fk[0] == fk[1]:
                    bad.append(tag + ("the two parts name the same fact",))
                continue
            if mode == "route":
                if it.get("reply") not in REPLIES:
                    bad.append(tag + ("reply %r is not one of %s" % (it.get("reply"), sorted(REPLIES)),))
                if it.get("fact"):
                    bad.append(tag + ("a route item names no fact",))
                continue
            key = it.get("fact")
            if key not in statements:
                bad.append(tag + ("fact %r has no current approved statement" % key,))
                continue
            if str(it.get("lead") or "").startswith("Ndiyo") and _CHARGE_QUESTION.search(t) and _EXEMPT_STATEMENT.search(statements[key]):
                bad.append(tag + ("an exempt statement cannot carry a 'Ndiyo.' lead on a charge/pay question (the statement says it is NOT charged)",))
            if mode in ("answer", "usd", "partial", "s4") and copies and copies(t, statements[key]):
                bad.append(tag + ("the question copies the answer: " + copies(t, statements[key]),))
            needs_lack = mode in ("abstain", "s2b") or mode == "partial"
            if needs_lack and not it.get("lack") and not it.get("qual"):
                bad.append(tag + ("no `lack` pattern",))
            if it.get("lack"):
                for tx in texts.get(key, []):
                    if re.search(it["lack"], tx, re.I):
                        bad.append(tag + ("a fact shown contains %r: %s" % (it["lack"], tx[:60]),))
                        break
            if it.get("qual"):
                if mode not in ("abstain",):
                    bad.append(tag + ("`qual` is for an abstain item (advisor 2026-12-07: a qualifier gets the qualifier-specific fact or an abstain, never a partial)",))
                if it["qual"].lower() not in t.lower():
                    bad.append(tag + ("`qual` is not a substring of the question",))
                absent = it.get("absent") or it["qual"].split()[-1]
                for tx in texts.get(key, []):
                    if _norm(absent) in _norm(tx) or _norm(it["qual"]) in _norm(tx):
                        bad.append(tag + ("the fact already mentions the qualifier %r" % absent,))
                        break
                if allrows is not None:
                    twin_keys = set((it.get("twin") or {}).get("facts") or [])
                    for rk, rtx in allrows.items():
                        if rk != key and rk not in twin_keys and _norm(it["qual"]) in _norm(rtx):
                            bad.append(tag + ("a served row (%s) already mentions the qualifier %r: a qualifier-specific fact exists, so this is an answer, not an abstain" % (rk, it["qual"]),))
                            break
            if mode == "partial":
                miss = it.get("miss", "")
                if not miss or _PLACEHOLDER.search(miss):
                    bad.append(tag + ("no `miss` phrase",))
            if mode in ("s2a", "s2b"):
                per = it.get("period", "")
                if not per or _norm(per) not in _norm(statements[key]):
                    bad.append(tag + ("`period` is not a verbatim part of the approved statement",))
            if mode in ("answer", "usd") and not it.get("ask"):
                bad.append(tag + ("no ask code",))
            if mode == "usd" and not re.search(r"dola|dollar|usd|\$", t, re.I):
                bad.append(tag + ("a usd item must ask in dollars",))
            if mode == "s4" and not key:
                bad.append(tag + ("an S4 item needs the fact it follows",))
            bad.extend(_twin_problems(tag, bank, it, statements, copies))
    return bad


def _reg(item):
    return {"formal": "formal", "rural": "rural_conversational"}.get(item.get("reg", "everyday"), "business_market")


def _lacking_distractors(B, sid, lack, n):
    out = []
    for _ in range(40):
        for d in B.distractors(sid, 2):
            if (not lack or not re.search(lack, d, re.I)) and d not in out:
                out.append(d)
            if len(out) >= n:
                return out
    return out


def _variant_texts(B, text, kind="about"):
    import gen_floors_step2 as G2
    return G2._variants(B, text, kind)


def _hist(B, it):
    """The conversation history of an understand item, from production strings only."""
    out = []
    for role, val in it.get("hist") or []:
        if role == "user":
            out.append(("user", val))
            continue
        if val == "@PH":
            out.append(("assistant", B.F.ANSWER_PLACEHOLDER))
        elif val == "@CLARIFY":
            out.append(("assistant", B.C.V2_TOPIC_CLARIFY))
        elif val == "@GREET":
            out.append(("assistant", B.C.V2_SMALLTALK["greeting"]))
        elif val == "@SDLASK":
            out.append(("assistant", B.C.applicability_clarification("sdl")))
        elif val == "@MENU":
            out.append(("assistant", B.POL.menu_decision(it["menu_for"], has_context=False)["reply"]))
        else:
            raise ValueError("unknown history token %r" % val)
    return out


def _twin_rows(B, fname, bname, bank, i, it, flag):
    """The contrastive row(s): the missing fact IS in the prompt and the answer covers it fully."""
    import statement_rows as SR
    tw = it.get("twin")
    if not tw:
        return
    mode, rule = bank["mode"], bank["rule"]
    keys = tw["facts"]
    sids = ["ap:" + k for k in keys]
    if any(s not in B.SOURCES for s in sids):
        return
    tq = it["t"] if tw.get("same") else tw["t"]
    reg = it["reg"] if tw.get("same") else tw["reg"]
    ask0 = SR.ASK_CODE[tw.get("ask") or it.get("ask", "O")]
    if mode == "s2b":
        ans = fill("S2a", tw["period"]) + " " + B.target_for(sids[1], SR.ASK_CODE["P"])
    else:
        ans_keys = tw.get("answer_from") or ([keys[0]] if mode == "abstain" else keys)
        extra = tw.get("asks") or []
        parts = []
        for n, k in enumerate(ans_keys):
            ask = ask0 if n == 0 else (SR.ASK_CODE[extra[n - 1]] if len(extra) >= n else SR.ASK_CODE["O"])
            parts.append(B.target_for("ap:" + k, ask, tw.get("lead") if n == 0 else None))
        ans = " ".join(parts)
    seen = set()
    for vi, text in enumerate(_variant_texts(B, tq)):
        if text in seen:
            continue
        seen.add(text)
        rows = [B.ans_fact(s)[0] for s in sids]
        if vi % 2:
            rows = rows[::-1]
        B.add_answer(rule, ["AN01", "H05"], "C07", text, rows, True, ans, template="bank3twin:%s:%d:%d" % (bname, i, vi), source=sids[0], topic=B.SOURCES[sids[0]]["topic"], ask_type=ask0,
                     surface="twin_" + mode, register=_reg({"reg": reg}), polar_lead=tw.get("lead"), origin="phrase_bank", **flag)


def _gen(B, fname, data, awaiting, only_rules=None):
    import statement_rows as SR
    flag = {"awaiting_founder": True, "bank_file": fname} if awaiting else {"bank_file": fname}
    asks = SR.ASK_CODE
    for bname, bank in data["banks"].items():
        mode, rule = bank["mode"], bank["rule"]
        if only_rules and rule not in only_rules:
            continue
        for i, it in enumerate(bank["items"]):
            if mode == "understand":
                hist = _hist(B, it)
                seen = set()
                for vi, text in enumerate([it["t"]] if it.get("novar") else _variant_texts(B, it["t"])):
                    if text in seen:
                        continue
                    seen.add(text)
                    extra = {"source": it["source"]} if it.get("source") else {}
                    if it.get("turn_pos"):
                        extra["turn_pos"] = it["turn_pos"]
                    B.add_understand(rule, bank.get("also", []), it.get("cat", "C04"), hist, text, B.frame(it["topic"], it["ask"], **dict(it.get("fr") or {})), surface=it.get("surface", "bank3_understand"),
                                     register=_reg(it), template="bank3u:%s:%d:%d" % (bname, i, vi), length=it.get("length", "sentence"), origin="phrase_bank", **dict(extra, **flag))
                continue
            if mode == "multi":
                ka, kb = it["facts"]
                sa, sb = "ap:" + ka, "ap:" + kb
                if sa not in B.SOURCES or sb not in B.SOURCES or dormant(it, SR.approved_statements()):
                    continue
                aa, ab_ = asks[it["asks"][0]], asks[it["asks"][1]]
                ans = B.target_for(sa, aa) + " " + B.target_for(sb, ab_)
                seen = set()
                for vi, text in enumerate(_variant_texts(B, it["t"])):
                    if text in seen:
                        continue
                    seen.add(text)
                    fa, ffa = B.ans_fact(sa)
                    fb, _ffb = B.ans_fact(sb)
                    B.add_answer(rule, bank.get("also", ["U10"]), "C05", text, [fa, fb] if vi % 2 == 0 else [fb, fa], True, ans, source=sa + "+" + sb, topic=B.SOURCES[sa]["topic"], ask_type=aa, fact_format=ffa,
                                 template="bank3m:%s:%d:%d" % (bname, i, vi), surface="multi_part", register=_reg(it), origin="phrase_bank", **flag)
                    if vi < 2:                                                                          # PARTIAL TWINS (founder 2026-12-08): the same two-part question, facts of ONE part only, S1 for the other
                        for (xs, xa, xf, ys, ya, side) in ((sa, aa, fa, sb, ab_, "a"), (sb, ab_, fb, sa, aa, "b")):
                            pt = SR.partial_twin(B, xs, xa, ys, ya)
                            if pt:
                                B.add_answer("H03", ["CV05", "H01"], "C05", text, [xf, B.pick(B.distractors(xs, 1))], True, pt[0], source=xs, topic=B.SOURCES[xs]["topic"], ask_type=xa,
                                             template="bank3m_partial:%s:%d:%d:%s" % (bname, i, vi, side), surface="multi_part_partial", register=_reg(it), origin="phrase_bank", **flag)
                continue
            if mode == "route":
                fr = B.frame(FRAME_ROUTE["topic"], FRAME_ROUTE["ask"], st=FRAME_ROUTE["st"])
                for vi, text in enumerate(_variant_texts(B, it["t"])):
                    B.add_understand(rule, bank.get("also", []), "C13", [], text, dict(fr), surface="route_" + it["reply"], register=_reg(it), template="bank3route:%s:%d:%d" % (bname, i, vi),
                                     length="sentence", origin="phrase_bank", **flag)
                continue
            key = it.get("fact")
            sid = ("ap:" + key) if key else None
            if sid and sid not in B.SOURCES:
                continue
            if dormant(it, SR.approved_statements()):
                continue
            seen = set()
            for vi, text in enumerate(_variant_texts(B, it["t"])):
                if text in seen:
                    continue
                seen.add(text)
                common = dict(template="bank3:%s:%d:%d" % (bname, i, vi), surface=mode, register=_reg(it), **flag)
                if mode in ("answer", "usd", "partial", "s4"):
                    fct, ffmt = B.ans_fact(sid)
                    ask = asks[it.get("ask", "O")]
                    lead = it.get("lead")
                    ans = B.target_for(sid, ask, lead)
                    if mode == "answer":                              # a multi-part bank question whose statement covers only some parts gets S1 for the rest (docs/multipart_adjudication.json, keyed by the bank's own question text)
                        ans = SR.with_s1(B, key, it["t"], ans)
                    if mode == "partial":
                        ans = ans + " " + fill("S1", it["miss"])
                    if mode == "s4":
                        ans = fixed_string("S4") + " " + ans
                    facts = [fct, B.pick(B.distractors(sid, 1))] if vi % 2 else [B.pick(B.distractors(sid, 1)), fct]
                    B.add_answer(rule, bank.get("also", ["AN01"]), "C07", text, facts, True, ans, source=sid, topic=B.SOURCES[sid]["topic"], ask_type=ask, fact_format=ffmt,
                                 polar_lead=B.effective_lead(lead, ans), origin="phrase_bank", **common)
                elif mode == "abstain":
                    fct, ffmt = B.ans_fact(sid)
                    lack = it.get("lack") or (re.escape(it["qual"]) if it.get("qual") else None)
                    facts = [fct] + _lacking_distractors(B, sid, lack, 1)
                    B.add_answer(rule, bank.get("also", ["H01", "H04"]), "C09", text, facts, False, "", source=sid, topic=B.SOURCES[sid]["topic"], ask_type=asks[it.get("ask", "O")], origin="phrase_bank", **common)
                elif mode in ("s2a", "s2b"):
                    fct, ffmt = B.ans_fact(sid)
                    ans = fill("S2a" if mode == "s2a" else "S2b", it["period"])
                    facts = [fct] + _lacking_distractors(B, sid, it.get("lack"), 1)
                    B.add_answer(rule, bank.get("also", ["AN01", "H04"]), "C07", text, facts, True, ans, source=sid, topic=B.SOURCES[sid]["topic"], ask_type="deadline_when", fact_format=ffmt,
                                 origin="phrase_bank", **common)
            _twin_rows(B, fname, bname, bank, i, it, flag)


def generate(B):
    for fname, data, awaiting in PB.approved_answer_banks():
        _gen(B, fname, data, awaiting)


def preview(B, only_rules=None):
    """MEASUREMENT ONLY (never called by the build): the rows every step-3 bank WOULD add, drafts included, so the advisor and the founder see projected rule counts before a review is recorded."""
    for fname in PB.answer_bank_files():
        data = json.load(io.open(os.path.join(PB.BANK_DIR, fname), encoding="utf-8"))
        _gen(B, fname, data, True, only_rules)


def review_text(fname):
    import statement_rows as SR
    data = json.load(io.open(os.path.join(PB.BANK_DIR, fname), encoding="utf-8"))
    bst, tst, awaiting = PB.state(fname)
    build, training = PB._roles(data)
    st = SR.approved_statements()
    L = [f"# Review: {fname}", "", f"**Status: build gate {bst} (needs: {', '.join(build)}); training gate {tst} (needs: {', '.join(training)}); awaiting before TRAINING: {', '.join(awaiting) or 'nothing'}.** {data.get('_what', '')}", "",
         "How to review: read every line. A line is WRONG if the question does not belong to its rule, if the shown answer is not what the rule demands, if its Swahili is not something a Tanzanian would write, or if the fact "
         "it uses does not say what the answer claims. **No answer here is new text:** it is an approved statement (shown), a pinned fixed string S1-S4 (shown), or empty (abstain). Each phrase becomes up to 4 rows by "
         "MECHANICAL variants (an opener, lower case, a typo). **Every abstain / partial / S2b line is followed by its TWIN: the same or an analogous question with the missing fact present and a full answer** "
         "(advisor, 2026-12-07). To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json`; any edit voids it.", ""]
    for bname, bank in data["banks"].items():
        mode = bank["mode"]
        L += [f"## {bname}  (rule {bank['rule']}, mode `{mode}`, {len(bank['items'])} phrases)", "", f"_{bank.get('note', '')}_", "",
              "| # | reg | question | fact | detail | the answer the row teaches |", "|---|---|---|---|---|---|"]
        for n, it in enumerate(bank["items"], 1):
            key = it.get("fact")
            stmt = st.get(key, "(no approved statement)") if key else "-"
            if mode == "understand":
                hist = " / ".join("%s: %s" % (r, v) for r, v in (it.get("hist") or []))
                stmt = "-"
                ans = "UNDERSTAND row (no answer text). History: %s. Frame: topic=%s, ask=%s%s%s" % (hist or "none", it["topic"], it["ask"], (", " + json.dumps(it.get("fr"), ensure_ascii=False)) if it.get("fr") else "", (", source=" + it["source"]) if it.get("source") else "")
            elif mode == "multi":
                key = " + ".join(it["facts"])
                stmt = " || ".join(st.get(k, "(no approved statement)")[:60] for k in it["facts"])
                ans = "<statement a> <statement b>"
            elif mode == "abstain":
                ans = "(abstain: the facts shown lack " + (it.get("lack") or it.get("qual", "?")) + ")"
            elif mode in ("s2a", "s2b"):
                ans = fill("S2a" if mode == "s2a" else "S2b", it["period"])
            elif mode == "route":
                ans = "UNDERSTAND row, routes early to the fixed reply `%s` (sent by code, not written by the model)" % it["reply"]
            elif mode == "partial":
                ans = "<statement> " + fill("S1", it["miss"])
            elif mode == "s4":
                ans = fixed_string("S4") + " <statement>"
            else:
                ans = ("<statement, lead " + it["lead"] + ">") if it.get("lead") else "<statement>"
            detail = ", ".join(f"{k}={it[k]}" for k in ("ask", "asks", "qual", "miss", "period", "reply") if k in it) or "-"
            L.append(f"| {n} | {it.get('reg', '')} | {it['t']} | {key or '-'}: {stmt[:110].replace('|', '/')} | {detail} | {ans.replace('|', '/')} |")
            tw = it.get("twin")
            if tw:
                tq = it["t"] if tw.get("same") else tw["t"]
                what = " + ".join(tw["facts"])
                tans = ("S2a(period) + <penalty statement>" if mode == "s2b" else ("<statement of " + (", ".join(tw.get("answer_from") or ([tw["facts"][0]] if mode == "abstain" else tw["facts"]))) + ">"))
                L.append(f"| {n}b | {tw.get('reg', it['reg'])} | **TWIN:** {tq}{' (same question)' if tw.get('same') else ''} | facts shown: {what} | has={tw.get('has')} | {tans} |")
        L.append("")
    return "\n".join(L) + "\n"


def _load_context():
    import statement_rows as SR
    import sw_quality as SQ
    import answer_statements as AS
    statements = SR.approved_statements()
    texts = {k: [statements[k], AS.ROW.get(k, "")] for k in statements}
    return statements, texts, SQ.kenyan_markers, SQ.copies_answer, AS.ROW


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    st, tx, ken, cp, rows = _load_context()
    problems = 0
    for f in PB.answer_bank_files():
        data = json.load(io.open(os.path.join(PB.BANK_DIR, f), encoding="utf-8"))
        bad = validate(data, st, tx, ken, cp, rows)
        problems += len(bad)
        print(f, "status:", PB.state(f)[0], "| phrases:", sum(len(b["items"]) for b in data["banks"].values()), "| problems:", len(bad))
        for b in bad:
            print("   ", b)
        if "--review" in sys.argv:
            name = "REVIEW_" + f[:-5] + ".md"
            with open(os.path.join(PB.BANK_DIR, name), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(review_text(f))
            print("wrote", name)
    sys.exit(1 if problems else 0)
