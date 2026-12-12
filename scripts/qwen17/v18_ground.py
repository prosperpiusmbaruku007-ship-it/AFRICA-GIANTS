# -*- coding: utf-8 -*-
"""CLAIM-LEVEL GROUNDING and LEAD SUPPORT for answer rows (founder verdict 2026-12-12 on the v18 sample, rows q18_08765, q18_08877, q18_04759).
 * A reply may contain ONLY what the facts shown with it say. Row q18_08765 showed the fragment "penalty imprisonment non citizen: six months null" and the reply added "kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi", which came
   from the approved statement the model never saw. `ungrounded(row)` finds the clauses of a reply that no shown fact supports (verbatim, or at least 80% of the clause's content words present in the facts); `repair(row)` shows the statement's own text as the
   answering fact instead of the thin index row (the founder's option 1), and `fact_grounds` is what `build_dataset.ans_fact` uses to decide whether an index row may be shown at all.
 * A Ndiyo./Hapana. lead is allowed only when the reply's own content supports it: a reply that states a CONDITION (ikiwa / endapo / isipokuwa / akiridhika / mradi / kwa sharti) gets NO plain yes/no lead, and when the statement holds a
   stand-alone sentence that answers the asked thing (the question's final clause, synonym-aware: 'kurudishiwa pesa' = 'marejesho ya pesa') and the reply lacks it, that sentence is included first (`fix_lead`).
 * WHERE questions: when the question asks where ('wapi', 'where') and a shown fact holds an official address (tra.go.tz/..., brela.go.tz ...), the reply includes it (`where_sentence`).
Pure and import-light (no build or audit imports); the callers pass the sentence splitter. Importing this module does nothing (R40)."""
import re

# THE REVIEWED ALLOW-LIST of connective / function words that never need support in the facts (a clause made only of these and of words the facts hold is grounded). Reviewed 2026-12-12; adding a content word here is a change to the rule.
CONNECTIVES = frozenset("""kama pamoja hadi hapo huko hiyo hilo hizo huyo hawa hapa wakati lakini bali wala vilevile pia kwamba ambayo ambao ambaye ambazo ambapo yenye zenye wenye mwenye kwenye katika kuhusu tangu baada kabla hata sana tena bila
vyote wote yote zote kila yake wake zake chake vyake yangu wangu yako wako sisi nyinyi wao hivyo kutoka ndani nje juu chini kisha halafu basi ndiyo hapana sina taarifa pekee tu""".split())
# Words that are not claims: lead words and the fixed S1 opener are removed before the check (see `claim_clauses`).
_NUM = r"\d[\d,\.]*\d|\d"
_TOK = re.compile(r"(?:%s)|[a-z]{4,}" % _NUM)
_S1 = re.compile(r"\s*Sina taarifa kuhusu [^.]+\.")
_LEAD = re.compile(r"^((?:Ndiyo|Hapana)(?:,\s[^.!?]{3,120})?\.)\s*")
CONDITIONAL = re.compile(r"\bikiwa\b|\bendapo\b|\bisipokuwa\b|\bakiridhika\b|\bmradi\b|\bkwa\s+sharti\b", re.I)


def norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^\w%,.\- ]", " ", (t or "").lower())).strip()


def tokens(t):
    out = []
    for w in _TOK.findall((t or "").lower()):
        w = w.strip(".,")
        if w and w not in CONNECTIVES:
            out.append(w)
    return out


def claim_clauses(answer, sentences, authored=()):
    """The clauses of a reply that make claims: the Ndiyo./Hapana. lead, the S1 'Sina taarifa kuhusu ...' sentences and every authored / pinned fixed string (S2-S4, derived list-entry sentences, the where-sentence) are removed first; the rest is split into
    sentences and ';' clauses."""
    a = answer or ""
    m = _LEAD.match(a)
    if m:
        a = a[m.end():]
    a = _S1.sub(" ", a)
    for rx in authored:
        a = rx.sub(" ", a)
    out = []
    for s in sentences(a.strip()):
        out += [c.strip() for c in s.split(";") if c.strip()]
    return out


def clause_grounded(clause, facts_norm, facts_tok):
    if norm(clause).strip(".") in facts_norm:
        return True
    t = tokens(clause)
    if not t:
        return True
    return sum(1 for w in t if w in facts_tok) / float(len(t)) >= 0.8


def ungrounded(answer, facts, sentences, authored=()):
    """The clauses of `answer` that no fact of `facts` supports."""
    fn, ft = norm(" ".join(facts)), set(tokens(" ".join(facts)))
    return [c for c in claim_clauses(answer, sentences, authored) if not clause_grounded(c, fn, ft)]


def fact_grounds(statement_text, fact, sentences):
    """True when `fact` supports EVERY sentence of the statement (so it may be shown as the answering fact for any tailoring of that statement)."""
    fn, ft = norm(fact), set(tokens(fact))
    return all(clause_grounded(c, fn, ft) for s in sentences(statement_text) for c in [x.strip() for x in s.split(";") if x.strip()])


# ------------------------------------------------------------------------------------------------ the lead
GENERIC = frozenset("""biashara yetu wangu yangu nimeanza nataka kujua naomba sasa mwezi mwaka serikali tanzania kampuni mfanyakazi mwajiri wafanyakazi kuhusu ambayo inaweza anaweza yoyote lazima vipi ngapi hiyo hilo hizo hivi huu huyu hapana ndiyo""".split())
# synonym groups: a question word containing one stem of a group is supported by a reply word containing any stem of the same group
GROUPS = (("rudish", "rejesh", "refund", "marejesho"), ("adhabu", "faini", "penalt"), ("sajili", "usajili", "registr"), ("kuwasilish", "ritani", "return"), ("lipa", "malipo", "kulipwa"))


def _final_clause(q):
    parts = [p for p in re.split(r"[,;:?]|\bna\b", q or "") if p.strip()]
    return parts[-1] if parts else (q or "")


def asked_words(q):
    return [w for w in re.findall(r"[a-z]{5,}", _final_clause(q).lower()) if w not in GENERIC]


def supports(q, body):
    """True when the reply body carries the asked thing: some content word of the question's final clause (or a synonym-group stem of it) is in the body. A question with no such word is supported by default."""
    a = asked_words(q)
    if not a:
        return True
    b = (body or "").lower()
    for w in a:
        for g in GROUPS:
            if any(k in w for k in g) and any(k in b for k in g):
                return True
        if w in b or w[:6] in b:
            return True
    return False


def conditional(body):
    return bool(CONDITIONAL.search(body or ""))


def better_sentence(q, body, statement_sentences, dependent_opener=None):
    """A stand-alone statement sentence that answers the asked thing and is not in the reply, else None."""
    for s in statement_sentences:
        if s in (body or "") or (dependent_opener and dependent_opener.search(s)):
            continue
        if supports(q, s) and not supports(q, body):
            return s
    return None


def fix_lead(question, answer, statement_sentences, dependent_opener=None):
    """The answer after the lead rules: (answer, changed). A plain Ndiyo./Hapana. lead stays only when the reply's own content supports it and states no condition; a missing answering sentence is added first; a conditional reply loses its lead
    (founder 2026-12-12: state the condition, then the default)."""
    m = _LEAD.match(answer or "")
    if not m or "," in m.group(1):
        return answer, False                                         # no lead, or a restated claim lead (audit A11 holds those)
    lead, body = m.group(1), (answer[m.end():]).strip()
    s1 = _S1.search(body)
    tail = s1.group(0).strip() if s1 else ""
    core = _S1.sub("", body).strip()
    better = better_sentence(question, core, statement_sentences, dependent_opener)
    new_core = (better + " " + core) if better else core
    keep = not conditional(new_core) and (supports(question, new_core) or not better)          # a lead is dropped for a CONDITIONAL reply, or when a better sentence was needed and the combined reply still does not carry the asked thing
    new = ((lead + " ") if keep else "") + new_core + ((" " + tail) if tail else "")
    return new, new != answer


# ------------------------------------------------------------------------------------------------ WHERE questions
WHERE = re.compile(r"\bwapi\b|\bwhere\b|\bnitapata\s+wapi\b|\bnaipata\s+wapi\b|\bnaweza\s+kupata\s+wapi\b|\binapatikana\s+wapi\b|\bnipate\s+wapi\b", re.I)
URL = re.compile(r"\b((?:www\.)?(?:tra|brela|nssf|osha|wcf|kazi|ppra|labour|tcra|moh|mof)\.go\.tz(?:/[A-Za-z0-9_\-./?=&%]*[A-Za-z0-9_\-/])?)", re.I)


def where_url(question, facts):
    """The official address a shown fact holds, when the question asks WHERE (the longest, i.e. the most specific page), else None."""
    if not WHERE.search(question or ""):
        return None
    urls = [u for f in facts for u in URL.findall(f or "")]
    return max(urls, key=len) if urls else None


def where_sentence(url):
    return "Tazama %s." % url


_NULL = re.compile(r"\s+\b(?:null|None)\b(?=\s*(?:$|[.;,)]|\|\|))")


def clean_null(text):
    """A literal null / None left at the end of an index fragment ('...: six months null') removed (founder, 2026-12-12). The built index is cleaned at its source (locked_facts.json); this cleans v17 replay rows that carry the old text."""
    return _NULL.sub("", text or "")


WHERE_RX = re.compile(r"Tazama (?:www\.)?[a-z]+\.go\.tz(?:/[A-Za-z0-9_\-./?=&%]*[A-Za-z0-9_\-/])?\.", re.I)
