# -*- coding: utf-8 -*-
"""W6 GOLD-vs-SERVED CHECKS (founder, 2026-12-22, after reading the 8eb145e samples). Four defect CLASSES, each found by reading one row and each now a pure function of (question, SHOWN facts, reply):

  A25 superseded_term_in_gold   (the 'ORS' class, row q20_01227): a shown fact says "BOS (zamani ORS)" / "(awali ilikuwa asilimia 0.5)" and the reply uses the OLD name or figure. The old terms are READ from the shown fact itself.
  A26 dropped_answer            (the 'where is dropped' class, q20_00465, and the 'wrong top sentence' class, q20_00706): the SHOWN facts hold a sentence that answers the question (its idf score is the top one, or it carries the place cue
                                of a 'wapi' ask) and the reply does not cover it (< 50% of its content stems).
  A27 lead_is_the_asked_entry   (the 'application fee' class, q20_00686): a fact states 2+ amounts; the amount whose own sentence holds the question's DISTINGUISHING words (words in that sentence and in no other amount sentence) is the asked entry
                                and the reply names it FIRST.
  KEY AUDIT (situation level)   (the 'declared key' class): in an H10 / H11 / H12 situation the fact declared as answering must outrank the handed non-answering fact for the question (`key_flags`); a flagged situation is dropped, its ids reported.

The rarity weights come from the COMMITTED served index (kaggle/rag_facts_text.json), never from build state (the 2026-12-22 A10 lesson). Applies to NEW rows only (ids q20_*); base replay and valid rows are exempt (reported separately).
Importing this module does nothing (R40)."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

_PLACE = re.compile(r"kupitia|benki|wakala|ofisi|tovuti|portal|mtandao|taasisi|\.go\.tz|posta|simu|\bkwa\s+njia\b", re.I)
_WAPI = re.compile(r"\bwapi\b|\bkwa\s+nani\b|\bmahali\b", re.I)
_S1 = re.compile(r"Sina taarifa kuhusu [^.]+\.")
_AMT = re.compile(r"(?:(?:TZS|Sh\.?)\s*(\d[\d,]*(?:\.\d+)?))|(?:(\d[\d,]*(?:\.\d+)?)\s*(?:%|asilimia))|(?:asilimia\s+(\d[\d.]*))|(?:(\d[\d,]*)\s+(?:shilingi))|(?:(?<![\d,])(\d{1,3}(?:,\d{3})+)(?![\d,]))", re.I)

def money(text):
    """The money / percentage amounts of a text in order of appearance: 'TZS 95,000', '15%', 'asilimia 0.5', '5000 shilingi'. A GN number, a year or a count of days is NOT an amount."""
    out = []
    for m in _AMT.finditer(text or ""):
        g = next((x for x in m.groups() if x), None)
        if g and len(g.replace(",", "").replace(".", "")) >= 1:
            out.append(g.rstrip(".,"))
    return out
_OLD = [re.compile(r"\(zamani\s+([^)]+)\)", re.I), re.compile(r"\(awali\s+ilikuwa\s+([^)]+)\)", re.I)]
_DF = None


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+", (text or "").strip()) if x]


def answer_sentences(text):
    """The sentences of a served fact that can ANSWER: a served fact opens with its own question ("Leseni ya biashara inagharimu kiasi gani?"), a heading that scores high on the asker's words and answers nothing."""
    return [x for x in sentences(text) if not x.rstrip().endswith("?")]


def served_df():
    """(df, n) over the distinct sentences of the COMMITTED served index."""
    global _DF
    if _DF is None:
        import v19_select as VS
        texts = sorted(set(json.load(io.open(os.path.join(REPO, "kaggle", "rag_facts_text.json"), encoding="utf-8"))))
        sents = [s for t in texts for s in sentences(t)]
        _DF = (VS.make_df(sents), len(sents))
    return _DF


def coverage(sentence, reply):
    """Share of `sentence`'s content words (4+ letters, stem-matched) that the reply holds."""
    import v19_select as VS
    sw, rw = VS._words(sentence), VS._words(reply)
    if not sw:
        return 1.0
    return sum(1 for w in sw if any(VS._match(w, x) for x in rw)) / len(sw)


def source_fact(facts, answer):
    """The shown fact the reply was written from: the one that holds the largest number of the reply's content words."""
    import v19_select as VS
    aw = VS._words(answer)
    return max(facts, key=lambda f: sum(1 for w in aw if any(VS._match(w, x) for x in VS._words(f))), default=None)


_NGAPI = re.compile(r"\b(?:ngapi|mingapi|kiasi\s+gani|asilimia\s+ngapi|muda\s+gani)\b", re.I)
_UNITS = [(re.compile(r"\bsiku\b", re.I), r"siku"), (re.compile(r"\b(?:mwezi|miezi)\b", re.I), r"\bmi?ezi?\b|\bmwezi\b"), (re.compile(r"\b(?:mwaka|miaka)\b", re.I), r"mwaka|miaka"), (re.compile(r"\basilimia\b|%", re.I), r"asilimia|%"), (re.compile(r"\b(?:shilingi|tzs)\b", re.I), r"tzs|shilingi"), (re.compile(r"\bmuda\s+gani\b", re.I), r"\b(?:siku|mwezi|miezi|mwaka|miaka)\b")]


def ask_score(question, sentence, qw):
    """VS.score plus the ASK TYPE: a 'how many / how much' question is answered by a sentence with a NUMBER (and, when the question names a unit, that unit): a sentence with no digit is halved, one with the digit and the unit gains 5."""
    import v19_select as VS
    sc = VS.score(qw, sentence, question)
    if _NGAPI.search(question):
        has_digit = bool(re.search(r"\d", sentence))
        if not has_digit:
            return sc * 0.5
        for qrx, srx in _UNITS:
            if qrx.search(question) and re.search(srx, sentence, re.I):
                return sc + 5.0
    return sc


def matched_coverage(question, sentence, reply, qw):
    """Share of the QUESTION-MATCHED words of `sentence` (words that carry weight for this question) that the reply holds: a one-entry selection of a list fact is complete when it holds the words the question asked about."""
    import v19_select as VS
    sw = VS._words(sentence)
    key = [w for w in sw if any(VS._match(q, w) for q in qw)]
    if not key:
        return 1.0
    rw = VS._words(reply)
    return sum(1 for w in key if any(VS._match(w, x) for x in rw)) / len(key)


# ------------------------------------------------------------------------------------------------ A25
def superseded_terms(facts):
    """Old names / figures a shown fact itself marks as superseded: '(zamani ORS)' -> ORS, '(awali ilikuwa asilimia 0.5)' -> asilimia 0.5."""
    out = set()
    for f in facts:
        for rx in _OLD:
            for m in rx.finditer(f):
                t = m.group(1).strip()
                if t:
                    out.add(t)
    return out


def a25(question, facts, answer):
    """[reason] when the reply names a superseded term OUTSIDE a '(zamani X)' construct of its own."""
    bad = []
    stripped = re.sub(r"\(zamani[^)]*\)|\(awali\s+ilikuwa[^)]*\)", " ", answer or "", flags=re.I)
    for t in sorted(superseded_terms(facts)):
        if t.lower() in (question or "").lower():
            continue                                                                   # the user's own word: the reply may repeat it to correct it
        rx = re.compile(r"(?<![\w.])" + re.escape(t) + r"(?![\w])")
        if rx.search(stripped):
            others = " ".join(re.sub(r"\(zamani[^)]*\)|\(awali\s+ilikuwa[^)]*\)", " ", f, flags=re.I) for f in facts)
            if rx.search(others):
                continue                                                               # another shown fact still states it as current
            bad.append("the reply uses '%s', which a shown fact marks as superseded" % t)
    return bad


# ------------------------------------------------------------------------------------------------ A26
def a26(question, facts, answer, df=None, n=None):
    """The reply must keep the sentence of ITS OWN source fact that answers the question best (and the place sentence of a 'wapi' ask). A better answer in ANOTHER shown fact is a different defect (a28)."""
    import v19_select as VS
    if df is None:
        df, n = served_df()
    if not facts or not answer:
        return []
    src = source_fact(facts, answer)
    allS = answer_sentences(src or "")
    qw = VS.qwords(question, df, n)
    if not allS or not qw:
        return []
    sc = [ask_score(question, s, qw) for s in allS]
    i = max(range(len(sc)), key=lambda k: (sc[k], -k))
    reply_wo = _S1.sub("", answer)
    if sc[i] >= 1.2 and matched_coverage(question, allS[i], reply_wo, qw) < 0.5:
        return ["the sentence of the source fact that answers the question best is not in the reply: " + allS[i][:70]]
    if _WAPI.search(question):
        for s in allS:
            if _PLACE.search(s) and VS.score(qw, s, question) >= 3.0 and coverage(s, reply_wo) < 0.5:
                return ["a 'wapi' question: the source fact's place sentence is dropped: " + s[:70]]
    return []


def a28(question, facts, answer, df=None, n=None):
    """The reply came from one shown fact while ANOTHER shown fact answers the question clearly better (the bereavement question answered from the paternity fact): the declared answering fact is the wrong one."""
    import v19_select as VS
    if df is None:
        df, n = served_df()
    if len(facts or []) < 2:
        return []
    src = source_fact(facts, answer)
    qw = VS.qwords(question, df, n)
    if not qw:
        return []
    best = lambda f: max([ask_score(question, s, qw) for s in answer_sentences(f)] or [0.0])        # noqa: E731
    mine = best(src)
    other = max(best(f) for f in facts if f is not src)
    return ["another shown fact answers the question better (%.1f against %.1f for the fact the reply came from)" % (other, mine)] if other >= 4.0 and other >= 1.3 * mine else []


# ------------------------------------------------------------------------------------------------ A27
def asked_entry(question, fact, df=None, n=None):
    """The amount of `fact` the question asks for, or None. Entries = the amounts of the fact; an entry's DISTINGUISHING words are the words of its segment that no other entry's segment holds; the entry with clearly the most
    question weight on those wins."""
    import v19_select as VS
    if df is None:
        df, n = served_df()
    ents = {}
    for s in sentences(fact):
        for seg in re.split(r"[;:]", s):
            for a in set(money(seg)):
                if True:
                    ents.setdefault(a, set()).update(VS._words(seg))
    if len(ents) < 2:
        return None
    qw = VS.qwords(question, df, n)
    hits = {}
    for a, ws in ents.items():
        other = set().union(*(w for b, w in ents.items() if b != a))
        dist = ws - other
        hits[a] = sum(wt for w, wt in qw.items() if wt >= 3.5 and any(VS._match(w, x) for x in dist))        # only the question's RARE words discriminate an entry (topic words like "jina", "biashara" are in every entry)
    ranked = sorted(hits.items(), key=lambda kv: -kv[1])
    if ranked[0][1] > 0 and ranked[0][1] > ranked[1][1] * 1.25:
        return ranked[0][0]
    return None


# W6 (founder 2026-12-22): the lead reorder and the A27 check apply ONLY when the question asks an amount / fee / rate / figure. The cue list, stated:
_AMOUNT_ASK = re.compile(r"\b(?:kiasi|ada|faini|gharama|bei|asilimia|kiwango|shilingi|tzs|ngapi|adhabu|riba)\b", re.I)
REORDERED = []                                                                          # every reply fix_lead changed (question, old, new); the build reports it and the rows are re-read by hand


def asks_amount(question):
    return bool(_AMOUNT_ASK.search(question or ""))


def a27(question, facts, answer, df=None, n=None):
    if not asks_amount(question):
        return []
    src = source_fact(facts, answer)
    if not src:
        return []
    want = asked_entry(question, src, df, n)
    if not want:
        return []
    amounts = money(_S1.sub("", answer))
    if not amounts or len(amounts) > 3:
        return []                                                                      # a list / ladder reply has no single lead entry
    if want not in amounts:
        return ["the entry the question asks for (%s) is not in the reply" % want]
    if amounts[0] != want:
        return ["the reply leads with %s but the question asks for %s" % (amounts[0], want)]
    return []


# ------------------------------------------------------------------------------------------------ the three as audit checks (NEW rows only)
def _applies(r):
    return r.get("kind") == "answer" and r.get("covers") and str(r.get("id", "")).startswith("q20_") and r.get("facts")


def check_a25(r, B=None):
    return a25(r["question"], r["facts"], r["answer"]) if _applies(r) else []


def check_a26(r, B=None):
    return a26(r["question"], r["facts"], r["answer"]) if _applies(r) else []


def check_a28(r, B=None):
    return a28(r["question"], r["facts"], r["answer"]) if _applies(r) else []


def check_a27(r, B=None):
    return a27(r["question"], r["facts"], r["answer"]) if _applies(r) else []


GOLD_CHECKS = [("A25_no_superseded_term_in_gold", check_a25), ("A26_served_answering_sentence_kept", check_a26), ("A27_lead_is_the_asked_entry", check_a27)]
# A28 (another shown fact scores better than the reply's own source fact) is a SCREEN, not a gate: measured on the 8eb145e build it flags ~90 rows of which the hand read found only a handful real (a lexical score cannot tell
# "the distractor answers" from "the distractor shares the topic words"). It is used to shortlist situations for the hand read recorded in w6_key_decisions.json.
SCREENS = [("A28_declared_fact_answers_best", check_a28)]


# ------------------------------------------------------------------------------------------------ KEY AUDIT
def key_flags(situation_rows, df=None, n=None):
    """[(abstain row id, reason)] for one H10 / H11 / H12 situation. For each abstain row (answer, covers False) the best sentence score of the facts it HANDS against its question must stay clearly BELOW the best score of the fact the situation
    declares as answering that same question (an answer row with the same question), and the declared fact must touch the question at all."""
    import v19_select as VS
    if df is None:
        df, n = served_df()
    out = []
    ans = [r for r in situation_rows if r["kind"] == "answer" and r["covers"] and r.get("facts")]
    for ab in [r for r in situation_rows if r["kind"] == "answer" and not r["covers"]]:
        qw = VS.qwords(ab["question"], df, n)
        mates = [r for r in ans if r["question"] == ab["question"]]
        if not qw or not mates:
            continue

        def best(facts):
            return max([ask_score(ab["question"], s, qw) for f in facts for s in answer_sentences(f)] or [0.0])
        handed = best(ab["facts"])
        declared = max(best([source_fact(m["facts"], m["answer"])]) for m in mates)
        if declared < 2.0:
            out.append((ab["id"], "the declared answering fact barely touches the question (%.1f)" % declared))
        elif handed >= declared:
            out.append((ab["id"], "the handed non-answering fact scores %.1f against the declared fact's %.1f" % (handed, declared)))
    return out


# ------------------------------------------------------------------------------------------------ A29 (the two-part ask)
_TIME = re.compile(r"ndani\s+ya|tarehe|\bsiku\b|\bmwezi\b|\bmiezi\b|\bmwaka\b|kabla|baada|ifikapo|\d", re.I)
_KINDS = [("wapi", re.compile(r"\bwapi\b", re.I), _PLACE), ("lini", re.compile(r"\blini\b", re.I), _TIME), ("nani", re.compile(r"\bnani\b|\bkwa\s+nani\b", re.I), re.compile(r"\bmwajiri\b|\bmfanyakazi\b|\bkamishna\b|\bmkurugenzi\b|\bmsajili\b|\bTRA\b|\bBRELA\b|\bNSSF\b|\bWCF\b|\bOSHA\b|\bhalmashauri\b|\bbenki\b|\bofisi\b", re.I))]


def a29(question, facts, answer):
    """A TWO-PART ask (two different ask words, e.g. 'kwa nani' and 'wapi') whose reply holds the cue of only ONE part and does not name the other with an S1 line: the reply dropped a part silently."""
    kinds = [(n, rx, cue) for n, rx, cue in _KINDS if rx.search(question or "")]
    if len(kinds) < 2:
        return []
    have_s1 = " ".join(_S1.findall(answer or "")).lower()
    miss = [n for n, rx, cue in kinds if not cue.search(_S1.sub("", answer or "")) and n not in have_s1]
    return ["a two-part question: the reply has no answer or S1 line for the '%s' part" % miss[0]] if miss else []


def check_a29(r, B=None):
    return a29(r["question"], r["facts"], r["answer"]) if _applies(r) else []


GOLD_CHECKS = GOLD_CHECKS + [("A29_two_part_ask_both_parts_present", check_a29)]


# ------------------------------------------------------------------------------------------------ FIXES (applied by the build BEFORE the checks)
_NEWOLD = re.compile(r"([A-Z][A-Za-z]{1,10})\s*\(zamani\s+([^)]+)\)")


def fix_superseded(answer, facts):
    """'BOS (zamani ORS)' in a shown fact: a reply that names the OLD term alone gets the NEW one (word for word; nothing else is touched)."""
    out = answer
    for f in facts:
        for m in _NEWOLD.finditer(f):
            new, old = m.group(1), m.group(2).strip()
            if old in out and new not in out:
                out = re.sub(r"(?<![\w.])" + re.escape(old) + r"(?![\w])", new, out)
    return out


def fix_lead(question, facts, answer, df=None, n=None):
    """Put the clause (split at '; ') that holds the ASKED entry's amount first. Only when the reply has 2+ clauses, the asked entry is identified (`asked_entry`) and it sits in a later clause."""
    if not asks_amount(question):
        return answer
    src = source_fact(facts, answer)
    want = asked_entry(question, src, df, n) if src else None
    if not want:
        return answer
    body = _S1.sub("", answer)
    s1 = "".join(" " + x for x in _S1.findall(answer))
    sents = sentences(body)
    if len(sents) == 1:
        parts = [x.strip() for x in re.split(r";\s+", sents[0].rstrip(".")) if x.strip()]
        if len(parts) >= 2 and want not in money(parts[0]):
            k = next((i for i, x in enumerate(parts) if want in money(x)), None)
            if k:
                lead = parts.pop(k)
                lead = lead[0].upper() + lead[1:]
                parts[0] = parts[0][0].lower() + parts[0][1:] if not re.match(r"[A-Z]{2,}", parts[0]) else parts[0]
                new = (lead + "; " + "; ".join(parts) + ".").strip() + s1
                REORDERED.append({"question": question, "old": answer, "new": new})
                return new
    return answer


def fix_dropped(question, facts, answer, df=None, n=None):
    """REPAIR FROM THE SERVED TEXT (founder 2026-12-22, no new wording): when the sentence of the reply's own source fact that clearly answers the question best (its score at least twice the runner-up's) is missing from the reply, put that served sentence FIRST,
    verbatim. A tie or a weak best sentence is left to the A26 check (the row is dropped, not guessed at)."""
    import v19_select as VS
    if df is None:
        df, n = served_df()
    src = source_fact(facts, answer)
    allS = answer_sentences(src or "")
    qw = VS.qwords(question, df, n)
    if len(allS) < 2 or not qw:
        return answer
    sc = [ask_score(question, x, qw) for x in allS]
    order = sorted(range(len(sc)), key=lambda k: -sc[k])
    top, second = order[0], order[1]
    reply_wo = _S1.sub("", answer)
    if sc[top] >= 3.0 and sc[top] >= 2.0 * max(sc[second], 0.1) and matched_coverage(question, allS[top], reply_wo, qw) < 0.5:
        s1 = "".join(" " + x for x in _S1.findall(answer))
        return (allS[top].strip() + " " + reply_wo.strip()).strip() + s1
    return answer


def fix_row(r):
    """Apply both fixes to a NEW covering answer row in place (the build calls it on new rows only, before ids exist); -> True when the reply changed."""
    if not (r.get("kind") == "answer" and r.get("covers") and r.get("facts")):
        return False
    new = fix_lead(r["question"], r["facts"], fix_superseded(r["answer"], r["facts"]))
    if new != r["answer"]:
        r["answer"] = new
        r["messages"][-1] = {"role": "assistant", "content": json.dumps({"covers": True, "answer": new}, ensure_ascii=False)}
        return True
    return False
