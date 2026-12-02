# -*- coding: utf-8 -*-
"""LOCALITY + COVERAGE (founder, 2026-12-02, after the R16 live check of 936d6b7). PURE, deterministic, no model.

TWO RULES, ONE MODULE, used by BOTH the v1-written fact path (orchestrator._validate_and_clean) and the v2 Qwen phrase step (core_v2.phrase):

1. LOCALITY. A number / rate / date in a fact-path reply passes only if it traces to the facts RETRIEVED FOR THIS ANSWER, and -- when the question names a subject below -- only to a retrieved fact
   about THAT subject (not to a fact about something else that happens to contain the figure). The 2026-12-02 specimens: "TZS 250,000" for a Class C permit fee (the only 250,000 in the index is an
   unrelated OSHA course-fee row); a generic "10%" for interest / digital-services withholding (10% is the RENT rate); "mapato ghafi (gross taxable profits)" as the AMT base (the fact says turnover).
2. COVERAGE. "A supported term only avoids refusal" (founder). Whether we ANSWER is decided by the retrieved facts: if the question names a subject from the closed list below, a retrieved fact must be
   ABOUT that subject, and when the question asks for a FEE / RATE the subject fact must carry such a figure. Uncovered -> the approved "Sina uhakika na hilo; thibitisha na <authority>".

NARROW BY CONSTRUCTION (R17, R21): both rules act ONLY on a question that names a subject in SUBJECTS (a closed, founder-named list, each backed by a live specimen). A question about anything else is
untouched by the coverage rule, and the locality rule then accepts a figure from ANY retrieved fact (the pre-existing behaviour of the phrase checker). Extending the list is adding a specimen, not guessing.
A mechanism that can decline to answer a real user is priced on a held-out population before it is believed (R21); see eval/results/locality_*.json for what was measured and on which population.
"""
import re

_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_ENUM = re.compile(r"(?m)^\s*\d{1,2}[.)]\s")          # a list marker ("1. ", "2) ") is not a figure the reply asserts
_MONEY = re.compile(r"(?:TZS|Tsh|TSh|shilingi)\s*[\d,]{3,}|\b\d{1,3}(?:,\d{3})+\b|\bmilioni\s+\d|\b\d+\s+milioni\b", re.I)
_PERCENT = re.compile(r"\d\s*%|asilimia\s+\d|\d+\s+asilimia", re.I)
_WITHHOLD = r"(?:zuio|with-?holding|wht)"

# subject name -> (question must match ALL, a retrieved fact must match ALL to be "about" it, the figure the ask needs when asked: "fee"|"rate"|None)
SUBJECTS = {
    "class_c_permit": ([r"\bclass\s*c\b|\bdaraja\s+(?:la\s+)?c\b"], [r"\bclass\s*c\b|\bdaraja\s+(?:la\s+)?c\b"], "fee"),
    "interest_withholding": ([r"\briba\b|\binterest\b", _WITHHOLD], [r"\briba\b|\binterest\b", _WITHHOLD], "rate"),
    "digital_software_withholding": ([r"software|programu|kidijitali|digital|\bwingu\b|\bcloud\b|streaming", _WITHHOLD + r"|\btax\b|\bkodi\b"],
                                     [r"software|programu|kidijitali|digital|\bwingu\b|\bcloud\b|streaming", _WITHHOLD + r"|\btax\b|\bkodi\b|\brate\b|\bkiwango\b"], "rate"),
    "gn487a_noncitizen_employee": ([r"gn\s*487a", r"mfanyakazi|wafanyakazi|\bemployee|ajiri|ajira", r"\bkenya\b|\buganda\b|raia\s+wa\s+(?!tanzania)|mgeni|wageni|non-?citizen|asiye\s+raia|wasio\s+raia"],
                                   [r"gn\s*487a", r"mfanyakazi|wafanyakazi|\bemployee|ajiri|ajira"], None),
}
_SUBJ = {k: ([re.compile(p, re.I) for p in q], [re.compile(p, re.I) for p in f], need) for k, (q, f, need) in SUBJECTS.items()}

_ASK_FEE = re.compile(r"\bada\b|gharama|\bfee\b|\bcost\b|\bbei\b|kiasi\s+gani|shilingapi|kiasi\s+cha", re.I)
_ASK_RATE = re.compile(r"\bkiwango\b|asilimia|\brate\b|\bpercent|%", re.I)

# a tax BASE the reply names must be a base the retrieved facts name (AMT's base is TURNOVER; "mapato ghafi / gross taxable profits" is a different base). Closed list, asserted only next to a rate.
_BASES = {
    "turnover": re.compile(r"\bmauzo\b|\bturnover\b", re.I),
    "gross_profit": re.compile(r"mapato\s+ghafi|\bgross\b|taxable\s+profit|faida\s+(?:ya\s+)?(?:kabla|inayotozwa|ghafi)|\bprofits?\b", re.I),
}


def subjects_in(question):
    """The SUBJECTS names the question is about. PURE."""
    q = question or ""
    return [k for k, (qp, _fp, _n) in _SUBJ.items() if all(p.search(q) for p in qp)]


def _about(fact, name):
    return all(p.search(fact or "") for p in _SUBJ[name][1])


def numbers(text):
    t = _ENUM.sub(" ", text or "")
    out = set()
    for m in _NUM.findall(t):
        s = m.replace(",", "").rstrip(".")
        try:
            f = float(s)
        except ValueError:
            out.add(s)
            continue
        out.add(str(int(f)) if f == int(f) else str(f))
    return out


def coverage(question, facts):
    """-> (covered, reasons). PURE. `facts`: the texts retrieved for this answer. Uncovered only for a question that names a SUBJECTS subject."""
    reasons = []
    for name in subjects_in(question):
        about = [f for f in (facts or ()) if _about(f, name)]
        if not about:
            reasons.append(f"subject_not_in_facts:{name}")
            continue
        need = _SUBJ[name][2]
        if need == "fee" and _ASK_FEE.search(question or "") and not any(_MONEY.search(f) for f in about):
            reasons.append(f"ask_fee_no_figure:{name}")
        elif need == "rate" and _ASK_RATE.search(question or "") and not any(_PERCENT.search(f) for f in about):
            reasons.append(f"ask_rate_no_figure:{name}")
    return (not reasons), reasons


def trace(reply, question, facts, user_texts=()):
    """-> (ok, reasons). PURE. Every figure in `reply` traces to the user's own words or to a retrieved fact (about the question's subject, when it names one). A named tax base must be in the facts."""
    reasons = []
    subj = subjects_in(question)
    pool = [f for f in (facts or ()) if any(_about(f, s) for s in subj)] if subj else list(facts or ())
    allowed = set()
    for t in list(pool) + list(user_texts or ()) + [question or ""]:
        allowed |= numbers(t)
    untraced = sorted(n for n in numbers(reply) if n not in allowed)
    if untraced:
        reasons.append("untraced_number:" + ",".join(untraced)[:60])
    if _PERCENT.search(reply or ""):
        blob = " ".join(list(pool) + list(user_texts or ()) + [question or ""])
        for name, rx in _BASES.items():
            if rx.search(reply or "") and not rx.search(blob):
                reasons.append("untraced_base:" + name)
    return (not reasons), reasons


def verdict(question, reply, facts, user_texts=()):
    """-> (ok, reasons) for a WRITTEN reply: covered AND traced. PURE."""
    c_ok, c_r = coverage(question, facts)
    t_ok, t_r = trace(reply, question, facts, user_texts)
    return (c_ok and t_ok), c_r + t_r
