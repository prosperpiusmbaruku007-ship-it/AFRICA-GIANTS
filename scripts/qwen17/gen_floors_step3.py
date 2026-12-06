# -*- coding: utf-8 -*-
"""FLOORS PLAN STEP 3 (2026-12-07): ANSWER-RULE banks (AN02, AN03, AN11, H03, H07, TN04) from REVIEWED phrase banks.

Principle (docs/decisions/2026-12-06_answer_rule_banks_proposal.md): NO NEW FACTUAL SENTENCE IS WRITTEN. Every answer in a row is one of
  (1) an approved statement (docs/answer_statements/approvals.json, pinned: an edited, voided or expired statement is absent), tailored by the builder's own `target_for`;
  (2) one of the founder-approved fixed strings S1-S4 (docs/answer_rule_strings.json, pinned by sha256; a changed string REFUSES, it is never used);
  (3) an empty abstain (covers=false), the code supplies the abstain line.
Only the QUESTION side is authored (bank items), gated exactly like the step-2 banks (phrase_banks.answer_bank_files / approved_answer_banks; the advisor's recorded review admits a bank to the build,
the founder's reads are AWAITED and training refuses while a row from a bank awaiting them is in the dataset).

Bank modes (one per bank):
  answer     AN02  an approved statement answers; the question carries a decoy figure or invites a rounded / derived one; the answer states only the fact's own figures.
  usd        AN03  a dollar question about a fact stated in shillings; the answer stays in shillings (no USD is ever invented).
  abstain    AN03  the question asks for a figure the facts block does not hold; covers=false. Every fact shown is checked mechanically to LACK the asked thing (`lack`).
  partial    AN11 / H03  the covered part is answered by the statement, then S1 names the part with no information.
  s2a, s2b   H07   no date arithmetic: S2a / S2b state the period from the statement (a verbatim substring of it, asserted); S2b only where the facts hold no penalty (asserted).
  s3, s4     TN04  S3 (what Chike is; has not contacted TRA) / S4 (no guarantee, then the statement when a fact applies).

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
MODES = {"answer", "usd", "abstain", "partial", "s2a", "s2b", "s3", "s4"}
_WH = re.compile(r"\b(?:nini|lini|gani|\w*ngapi|vipi|wapi|nani|kiasi|ipi|zipi|yapi|upi|lipi|kipi|when|what|how|which|who|where|much|many|why|kwanini|mangapi|\w+je|\bau\b|orodha|ngazi|tofauti)\b", re.I)
_POLAR_EN = re.compile(r"^(can|do|does|is|are|will|should|must)\b", re.I)
_PLACEHOLDER = re.compile(r"<[^>]+>")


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


def validate(data, statements, texts, kenyan=None, copies=None):
    """Problems in one bank file (an empty list = sound). statements: {fact key: approved statement}; texts: {fact key: [every text of that fact the model may be shown]}.
    kenyan(q) and copies(q, statement) are the quality checks (sw_quality), injected so the tests can run them without importing the builder."""
    bad = []
    for bname, bank in data["banks"].items():
        mode = bank.get("mode")
        if mode not in MODES:
            bad.append((bname, 0, "unknown mode " + repr(mode)))
            continue
        for i, it in enumerate(bank["items"], 1):
            t = it.get("t", "")
            tag = (bname, i, t[:60])
            if it.get("reg") not in REGS:
                bad.append(tag + ("register " + repr(it.get("reg")),))
            if kenyan and it.get("reg") == "mtaani" and kenyan(t):
                bad.append(tag + ("Kenyan Sheng marker",))
            q = t.rstrip()
            if mode not in ("s3", "s4") and q.endswith("?") and (not _WH.search(q) or _POLAR_EN.match(q)) and not it.get("lead"):      # S3/S4 questions are about Chike, not polar compliance questions (AN08 does not apply)
                bad.append(tag + ("yes/no question without a lead",))
            if _PLACEHOLDER.search(t):
                bad.append(tag + ("a placeholder in a question",))
            key = it.get("fact")
            if mode != "s3" or key:
                if key not in statements:
                    bad.append(tag + ("fact %r has no current approved statement" % key,))
                    continue
            if mode in ("answer", "usd", "partial", "s4") and key and copies and copies(t, statements[key]):
                bad.append(tag + ("the question copies the answer: " + copies(t, statements[key]),))
            if mode == "s3" and it.get("ctx") and it["ctx"] not in statements:
                bad.append(tag + ("ctx %r has no current approved statement" % it["ctx"],))
            if mode in ("abstain", "s2b") or (mode == "partial" and not it.get("qual")):
                lack = it.get("lack")
                if not lack:
                    bad.append(tag + ("no `lack` pattern",))
                else:
                    for tx in texts.get(key, []):
                        if re.search(lack, tx, re.I):
                            bad.append(tag + ("a fact shown contains %r: %s" % (lack, tx[:60]),))
                            break
            if mode == "partial":
                miss = it.get("miss", "")
                if not miss or _PLACEHOLDER.search(miss):
                    bad.append(tag + ("no `miss` phrase",))
                if it.get("qual"):
                    if it["qual"].lower() not in t.lower():
                        bad.append(tag + ("`qual` is not a substring of the question",))
                    absent = it.get("absent") or it["qual"].split()[-1]
                    for tx in texts.get(key, []):
                        if _norm(absent) in _norm(tx) or _norm(it["qual"]) in _norm(tx):
                            bad.append(tag + ("the fact already mentions the qualifier %r" % absent,))
                            break
            if mode in ("s2a", "s2b"):
                per = it.get("period", "")
                if not per or _norm(per) not in _norm(statements[key]):
                    bad.append(tag + ("`period` is not a verbatim part of the approved statement",))
            if mode == "s4" and key is None:
                pass
            if mode in ("answer", "usd") and not it.get("ask"):
                bad.append(tag + ("no ask code",))
            if mode == "usd" and not re.search(r"dola|dollar|usd|\$", t, re.I):
                bad.append(tag + ("a usd item must ask in dollars",))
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


def _gen(B, fname, data, awaiting, only_rules=None):
    import statement_rows as SR
    statements = SR.approved_statements()
    flag = {"awaiting_founder": True, "bank_file": fname} if awaiting else {"bank_file": fname}
    asks = SR.ASK_CODE
    for bname, bank in data["banks"].items():
        mode, rule = bank["mode"], bank["rule"]
        if only_rules and rule not in only_rules:
            continue
        for i, it in enumerate(bank["items"]):
            key = it.get("fact")
            sid = ("ap:" + key) if key else None
            if sid and sid not in B.SOURCES:
                continue
            texts = [it["t"]] + [B.noise(it["t"], v, B.RNG) for v in VARIANTS[1:]]
            seen = set()
            for vi, text in enumerate(texts):
                if text in seen:
                    continue
                seen.add(text)
                tpl = "bank3:%s:%d:%d" % (bname, i, vi)
                common = dict(template=tpl, surface=mode, register=_reg(it), **flag)
                if mode in ("answer", "usd", "partial", "s4"):
                    fct, ffmt = B.ans_fact(sid)
                    ask = asks[it.get("ask", "O")]
                    lead = it.get("lead")
                    ans = B.target_for(sid, ask, lead)
                    if mode == "partial":
                        ans = ans + " " + fill("S1", it["miss"])
                    if mode == "s4":
                        ans = fixed_string("S4") + " " + ans
                    facts = [fct, B.pick(B.distractors(sid, 1))] if vi % 2 else [B.pick(B.distractors(sid, 1)), fct]
                    B.add_answer(rule, bank.get("also", ["AN01"]), "C07", text, facts, True, ans, source=sid, topic=B.SOURCES[sid]["topic"], ask_type=ask, fact_format=ffmt,
                                 polar_lead=lead, origin="phrase_bank", **common)
                elif mode == "abstain":
                    fct, ffmt = B.ans_fact(sid)
                    facts = [fct] + _lacking_distractors(B, sid, it.get("lack"), 1)
                    B.add_answer(rule, bank.get("also", ["H01", "H04"]), "C09", text, facts, False, "", source=sid, topic=B.SOURCES[sid]["topic"], ask_type=asks[it.get("ask", "O")], origin="phrase_bank", **common)
                elif mode in ("s2a", "s2b"):
                    fct, ffmt = B.ans_fact(sid)
                    ans = fill("S2a" if mode == "s2a" else "S2b", it["period"])
                    facts = [fct] + _lacking_distractors(B, sid, it.get("lack"), 1)
                    B.add_answer(rule, bank.get("also", ["AN01", "H04"]), "C07", text, facts, True, ans, source=sid, topic=B.SOURCES[sid]["topic"], ask_type="deadline_when", fact_format=ffmt,
                                 origin="phrase_bank", **common)
                elif mode == "s3":
                    ctx = ("ap:" + it["ctx"]) if it.get("ctx") else sid
                    fct, ffmt = B.ans_fact(ctx)
                    B.add_answer(rule, bank.get("also", ["AN01", "TN01"]), "C13", text, [fct], True, fixed_string("S3"), source=ctx, topic=B.SOURCES[ctx]["topic"], ask_type="other", fact_format=ffmt,
                                 origin="phrase_bank", **common)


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
         "MECHANICAL variants (an opener, lower case, a typo). To approve, a reviewer records a sha256-pinned entry in `docs/qwen17_phrase_banks/approvals.json`; any edit voids it.", ""]
    for bname, bank in data["banks"].items():
        mode = bank["mode"]
        L += [f"## {bname}  (rule {bank['rule']}, mode `{mode}`, {len(bank['items'])} phrases)", "", f"_{bank.get('note', '')}_", "",
              "| # | reg | question | fact | detail | the answer the row teaches |", "|---|---|---|---|---|---|"]
        for n, it in enumerate(bank["items"], 1):
            key = it.get("fact")
            stmt = st.get(key, "(no approved statement)") if key else "-"
            if mode == "abstain":
                ans = "(abstain: the facts shown lack " + it.get("lack", "?") + ")"
            elif mode in ("s2a", "s2b"):
                ans = fill("S2a" if mode == "s2a" else "S2b", it["period"])
            elif mode == "s3":
                ans = fixed_string("S3")
            elif mode == "partial":
                ans = "<statement> " + fill("S1", it["miss"])
            elif mode == "s4":
                ans = fixed_string("S4") + " <statement>"
            else:
                ans = ("<statement, lead " + it["lead"] + ">") if it.get("lead") else "<statement>"
            detail = ", ".join(f"{k}={it[k]}" for k in ("ask", "qual", "miss", "period", "ctx") if k in it) or "-"
            L.append(f"| {n} | {it.get('reg', '')} | {it['t']} | {key or '-'}: {stmt[:110].replace('|', '/')} | {detail} | {ans.replace('|', '/')} |")
        L.append("")
    return "\n".join(L) + "\n"


def _load_context():
    import statement_rows as SR
    import sw_quality as SQ
    import answer_statements as AS
    statements = SR.approved_statements()
    texts = {k: [statements[k], AS.ROW.get(k, "")] for k in statements}
    return statements, texts, SQ.kenyan_markers, SQ.copies_answer


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    st, tx, ken, cp = _load_context()
    problems = 0
    for f in PB.answer_bank_files():
        data = json.load(io.open(os.path.join(PB.BANK_DIR, f), encoding="utf-8"))
        bad = validate(data, st, tx, ken, cp)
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
