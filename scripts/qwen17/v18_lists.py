# -*- coding: utf-8 -*-
"""LIST / TABLE / BRACKET facts: when the question SELECTS an entry, the reply leads with THAT entry only (founder verdict 2026-12-12 on the v18 sample, rows q18_10257 and q18_04341: a question about ONE share-capital bracket or ONE sector
got the whole 10-bracket / 8-sector table). When the question does not select an entry the full list stays the right answer (e.g. a domestic worker's category that depends on the employer).
This module is PURE (no build, no audit imports): `select(sid, question)` finds the entries a question selects, COMPUTED for brackets (value <= the bracket's upper bound and > the previous one), `render` writes the entry sentence(s), `dump_count`
counts how many entries a reply states verbatim from the statement, `authored_patterns` lets the builder's verbatim check accept the derived sentences. The audit rule A16 recomputes `render` from the question and fails a reply that leads with
anything else or dumps the list. Importing this module does nothing (R40)."""
import re
import sys
import os

_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

TZS = "TZS {:,}"


def _fmt(n):
    return TZS.format(int(n))


def _amounts(question):
    from chike.swahili_numbers import parse_amounts
    q = re.sub(r"\bmamilioni\b", "milioni", question or "", flags=re.I)
    try:
        return [int(a) for a in parse_amounts(q) if a is not None]
    except Exception:
        return []


def _value(question, anchor=None, lo=1000):
    """The ONE figure the question is about, or None. With an anchor regex, the figure the anchor's neighbourhood holds when several figures are present; otherwise exactly one figure >= lo is required."""
    vals = [a for a in _amounts(question) if a >= lo]
    if len(vals) == 1:
        return vals[0]
    if len(vals) > 1 and anchor:
        m = re.search(anchor, question or "", re.I)
        if m:
            near = [a for a in _amounts((question or "")[m.start():m.start() + 60]) if a >= lo]
            if len(near) == 1:
                return near[0]
    return None


_ABOVE = re.compile(r"(?:zaidi\s+ya|juu\s+ya|kubwa\s+kuliko|kuzidi|above|over|more\s+than)\s*(?:tzs\s*|shilingi\s*|tsh\s*|/=\s*)?\d|(?:zaidi\s+ya|juu\s+ya|kubwa\s+kuliko|kuzidi|above|over|more\s+than)\s+(?:shilingi\s+)?(?:milioni|mamilioni|laki|elfu|bilioni)", re.I)


# ----------------------------------------------------------------------------------------------- the registry
class Entry:
    def __init__(self, label, clause, sentence, marker):
        self.label, self.clause, self.sentence, self.marker = label, clause, sentence, marker


def _ladder_entries(text):
    """[(upper|None, fee, clause)] for the share-capital brackets, and the no-capital entry, from the statement text."""
    out = []
    for m in re.finditer(r"hadi (?:TZS )?([\d,]+): ([\d,]+)", text):
        out.append((int(m.group(1).replace(",", "")), int(m.group(2).replace(",", "")), m.group(0)))
    m = re.search(r"zaidi: ([\d,]+)", text)
    if m:
        out.append((None, int(m.group(1).replace(",", "")), m.group(0)))
    return out


_LADDER_NOCAP = re.compile(r"\bbila\s+mtaji|hana\s+mtaji|isiyo\s+na\s+mtaji|\bwithout\s+share\s+capital|\bno\s+share\s+capital|\bnon[- ]share", re.I)


def _select_ladder(question):
    from_text = _LADDER_TEXT
    if _LADDER_NOCAP.search(question):
        return [("nocap", None)]
    v = _value(question, anchor=r"mtaji|capital")
    if v is None:
        return []
    prev = 0
    for upper, fee, clause in _ladder_entries(from_text):
        if upper is None or v <= upper:
            assert v > prev, "bracket lookup: value %d is not above the previous bound %d" % (v, prev)
            assert upper is None or v <= upper
            return [("bracket", (v, fee, clause))]
        prev = upper
    return []


_LADDER_TEXT = ("Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 20,000,000: 260,000; hadi 50,000,000: 290,000; hadi 100,000,000: 400,000; hadi 500,000,000: 450,000; "
                "hadi 1,000,000,000: 500,000; hadi 10,000,000,000: 600,000; zaidi: 1,000,000; bila mtaji wa hisa: 500,000.")


def _render_ladder(question):
    sel = _select_ladder(question)
    out = []
    for kind, data in sel:
        if kind == "nocap":
            out.append("Kampuni isiyo na mtaji wa hisa, ada ni TZS 500,000.")
        else:
            v, fee, _c = data
            out.append("Kwa mtaji wa %s, ada ni %s." % (_fmt(v), _fmt(fee)))
    return out


def _dump_ladder(answer):
    return sum(1 for _u, _f, c in _ladder_entries(_LADDER_TEXT) if c in answer) + (1 if "bila mtaji wa hisa: 500,000" in answer else 0)


# GN 605A key sector rates ------------------------------------------------------------------------------------
_GN = [("kilimo", r"\b(?:kilimo|shamba|mashamba|mkulima|wakulima|agricultur\w*|mazao)\b", "kilimo", 175000, "kilimo TZS 175,000"),
       ("hoteli za nyota 5 na 4", r"nyota\s*(?:5|tano|4|nne)\b|\b(?:5|4|five|four)[- ]?star", "hoteli za nyota 5 na 4", 375000, "hoteli za nyota 5 na 4 TZS 375,000"),
       ("baa, migahawa na hoteli za nyota moja na mbili", r"\bbaa\b|\bmgahawa\b|\bmigahawa\b|restaurant|nyota\s*(?:1|moja|2|mbili)\b|\b(?:1|2|one|two)[- ]?star", "baa, migahawa na hoteli za nyota moja na mbili", 195000, "baa, migahawa na hoteli za nyota moja na mbili TZS 195,000"),
       ("uchimbaji na utafutaji wa madini", r"madini|mgodi|migodi|uchimbaji|\bmining\b", "uchimbaji na utafutaji wa madini", 695000, "uchimbaji na utafutaji wa madini TZS 695,000"),
       ("benki za biashara", r"\bbenki\b|\bbank\b|\bbanks\b", "benki za biashara", 733000, "benki za biashara TZS 733,000"),
       ("ujenzi Daraja la I", r"\bujenzi\b|\bconstruction\b|\bmjenzi\b|\bwajenzi\b|\bdaraja\s+la\b", "ujenzi Daraja la I", 515000, "ujenzi Daraja la I TZS 515,000"),
       ("mawasiliano ya simu", r"mawasiliano|telecom|mtandao\s+wa\s+simu|kampuni\s+ya\s+simu", "mawasiliano ya simu", 644000, "mawasiliano ya simu TZS 644,000"),
       ("nishati ya kimataifa", r"nishati|\benergy\b|umeme|\bgesi\b|mafuta", "nishati ya kimataifa", 765900, "nishati ya kimataifa TZS 765,900")]


def _select_gn(question):
    q = question or ""
    hit = [e for e in _GN if re.search(e[1], q, re.I)]
    return hit if 1 <= len(hit) <= 3 else []


def _render_gn(question, facts=None):
    """The effective date is added only when a fact SHOWN WITH THE ROW states it (the approved gn605a_effective_date fact), so every figure of the reply traces to what the reader was given."""
    dated = any(re.search(r"1 Januari 2026|1 January 2026", f or "") for f in (facts or []))
    return ["Kima cha chini kwa %s ni %s kwa mwezi (GN 605A%s)." % (e[2], _fmt(e[3]), ", tangu 1 Januari 2026" if dated else "") for e in _select_gn(question)]


def _dump_gn(answer):
    return sum(1 for e in _GN if e[4] in answer)


# BRELA filing fees -------------------------------------------------------------------------------------------
_BF = [("hati", r"hati\s+ya\s+kisheria|kupokea\s+hati|kusajili\s+hati|kuwasilisha\s+hati(?!.*kigeni)|filing\s+a\s+document", "Kupokea au kusajili hati ya kisheria ni TZS 22,000.", "Kupokea au kusajili hati ya kisheria ni TZS 22,000"),
       ("uthibitisho", r"uthibitisho\s+wa\s+waraka|kuthibitisha\s+waraka|waraka\s+kwa\s+ukurasa|certif\w+\s+of\s+(?:a\s+)?document", "Kuthibitisha waraka (uthibitisho wa waraka) ni TZS 3,000 kwa ukurasa.", "uthibitisho wa waraka TZS 3,000 kwa ukurasa"),
       ("jalada", r"kutafuta\s+jalada|jalada\s+la\s+kampuni|file\s+search|kutafuta\s+taarifa", "Kutafuta jalada la kampuni ni TZS 5,000.", "kutafuta jalada la kampuni TZS 5,000"),
       ("ripoti", r"ripoti\s+maalum|special\s+report", "Ripoti maalum ya taarifa za kampuni ni TZS 30,000.", "ripoti maalum ya taarifa za kampuni TZS 30,000"),
       ("nakala", r"nakala\s+ya\s+cheti|certified\s+copy|nakala\s+ya\s+usajili", "Nakala ya cheti cha usajili ni TZS 10,000.", "nakala ya cheti cha usajili TZS 10,000"),
       ("kigeni", r"kampuni\s+ya\s+kigeni|foreign\s+company|mizania|balance\s+sheet", "Kampuni ya kigeni: kuwasilisha hati ni TZS 600,000 na mizania ni TZS 600,000.", "kampuni ya kigeni: kuwasilisha hati TZS 600,000 na mizania TZS 600,000")]


def _select_bf(question):
    q = question or ""
    hit = [e for e in _BF if re.search(e[1], q, re.I)]
    if len(hit) > 1 and any(e[0] == "kigeni" for e in hit):
        hit = [e for e in hit if e[0] == "kigeni"]                  # the foreign-company clause also mentions a document and a balance sheet
    return hit if 1 <= len(hit) <= 3 else []


def _render_bf(question):
    return [e[2] for e in _select_bf(question)]


def _dump_bf(answer):
    return sum(1 for e in _BF if e[3] in answer)


# PAYE monthly bands ------------------------------------------------------------------------------------------
_PAYE_TEXT_MARK = ("hadi TZS 270,000", "TZS 270,001 hadi 520,000", "TZS 520,001 hadi 760,000", "TZS 760,001 hadi 1,000,000", "zaidi ya TZS 1,000,000")
_PAYE_ALT_MARK = ("kiwango cha 1:", "kiwango cha 2:", "kiwango cha 3:", "kiwango cha 4:", "kiwango cha 5:")
_PAYE_BANDS = [(270000, "hayatozwi PAYE (kiwango ni sifuri, hadi TZS 270,000)"),
               (520000, "PAYE ni asilimia 8 ya kiasi kinachozidi TZS 270,000"),
               (760000, "PAYE ni TZS 20,000 na asilimia 20 ya kiasi kinachozidi TZS 520,000"),
               (1000000, "PAYE ni TZS 68,000 na asilimia 25 ya kiasi kinachozidi TZS 760,000"),
               (None, "PAYE ni TZS 128,000 na asilimia 30 ya kiasi kinachozidi TZS 1,000,000")]
_PAYE_MARK_RX = (r"hadi TZS 270,000", r"asilimia 8\b|= 8%|\b8% ya", r"TZS 20,000 na asilimia 20|TZS 20,000 \+ 20%", r"TZS 68,000 na asilimia 25|TZS 68,000 \+ 25%", r"TZS 128,000 na asilimia 30|TZS 128,000 \+ 30%")


def _paye_band(question):
    """(value, index) for the ONE monthly income the question gives, the band COMPUTED (value > previous bound, value <= upper bound); None when it gives no single figure."""
    q = question or ""
    if re.search(r"\b(?:ya|wa|kwa)\s+(?:mwaka|mwaka\b)|annual|kwa\s+mwaka", q, re.I):
        return None
    v = _value(q, lo=10000)
    if v is None:
        return None
    probe = v + 1 if _ABOVE.search(q) else v
    prev = 0
    for i, (upper, _t) in enumerate(_PAYE_BANDS):
        if upper is None or probe <= upper:
            assert probe > prev and (upper is None or probe <= upper)
            return v, i
        prev = upper
    return None


def _render_paye(question, prefix=""):
    b = _paye_band(question)
    if not b:
        return []
    v, i = b
    text = _PAYE_BANDS[i][1]
    if i == 0:
        return ["%sMapato ya %s kwa mwezi %s." % (prefix, _fmt(v), text)]
    return ["%sKwa mapato ya %s kwa mwezi, %s." % (prefix, _fmt(v), text)]


def _dump_paye(answer):
    return max(sum(1 for rx in _PAYE_MARK_RX if re.search(rx, answer)), sum(1 for m in _PAYE_ALT_MARK if m in answer))


# presumptive tax bands ---------------------------------------------------------------------------------------
_PRES = [(4000000, "kodi ya makadirio ni sifuri"),
         (7000000, "kodi ya makadirio ni TZS 100,000 (asiyetunza kumbukumbu) au asilimia 3 ya mauzo yanayozidi TZS 4,000,000 (anayetunza)"),
         (11000000, "kodi ya makadirio ni TZS 250,000 (asiyetunza kumbukumbu) au TZS 90,000 pamoja na asilimia 3 ya yanayozidi TZS 7,000,000 (anayetunza)"),
         (200000000, "kodi ya makadirio ni asilimia 4 ya mauzo yote (Sheria ya Fedha 2026)")]
_PRES_MARK_RX = (r"hadi TZS 4,000,000 ni sifuri", r"zaidi ya TZS 4,000,000 hadi 7,000,000", r"zaidi ya TZS 7,000,000 hadi 11,000,000", r"zaidi ya TZS 11,000,000 hadi 200,000,000")


def _pres_band(question):
    q = question or ""
    v = _value(q, anchor=r"mauzo|turnover", lo=100000)
    if v is None:
        return None
    probe = v + 1 if _ABOVE.search(q) else v
    prev = 0
    for i, (upper, _t) in enumerate(_PRES):
        if probe <= upper:
            assert probe > prev and probe <= upper
            return v, i
        prev = upper
    return None


def _render_pres(question):
    b = _pres_band(question)
    if not b:
        return []
    v, i = b
    return ["Kwa mauzo ya mwaka ya %s, %s." % (_fmt(v), _PRES[i][1])]


def _dump_pres(answer):
    return sum(1 for rx in _PRES_MARK_RX if re.search(rx, answer))


# domestic workers (card_019) ---------------------------------------------------------------------------------
_DW = [(r"mwanadiplomasia|diplomat|mfanyabiashara\s+mkubwa", "anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa", 328000, "anayeajiriwa na mwanadiplomasia au mfanyabiashara mkubwa TZS 328,000"),
       (r"\bmaafisa\b|\bafisa\b", "wa maafisa wenye stahili", 265000, "maafisa wenye stahili TZS 265,000"),
       (r"asiyeishi\s+nyumbani|haishi\s+nyumbani|hairudi\s+kulala|haishi\s+kwa\s+mwajiri|asiyeishi\s+kwa\s+mwajiri|non[- ]resident\s+house", "asiyeishi nyumbani kwa mwajiri", 160000, "asiyeishi nyumbani kwa mwajiri TZS 160,000")]


def _select_dw(question):
    hit = [e for e in _DW if re.search(e[0], question or "", re.I)]
    return hit if len(hit) == 1 else []


def _render_dw(question):
    return ["Kima cha chini kwa dada wa kazi au mfanyakazi wa nyumbani %s ni %s kwa mwezi (GN 605A)." % (e[1], _fmt(e[2])) for e in _select_dw(question)]


def _dump_dw(answer):
    return sum(1 for e in _DW if e[3] in answer)


REGISTRY = {
    "ap:company_registration_ladder": (_select_ladder, _render_ladder, _dump_ladder),
    "ap:GN605A_key_sector_rates": (_select_gn, _render_gn, _dump_gn),
    "ap:brela_filing_fees": (_select_bf, _render_bf, _dump_bf),
    "ap:presumptive_tax_bands": (_pres_band, _render_pres, _dump_pres),
    "card_019": (_select_dw, _render_dw, _dump_dw),
}
for _sid in ("card_004", "st:paye_band_table", "ap:paye_all_bands_sequence", "ap:paye_bands_monthly_2025_26"):
    REGISTRY[_sid] = (_paye_band, _render_paye, _dump_paye)
REGISTRY["ap:zanzibar_individual_income_tax_same_bands"] = (_paye_band, lambda q: _render_paye(q, "Tanzania Bara na Zanzibar: "), _dump_paye)
LIST_SIDS = set(REGISTRY)


def render(sid, question, facts=None):
    """The entry sentence(s) a question that SELECTS entries must be answered with, or [] when it selects none (the full list stays right). `facts` = the facts shown with the row (only the GN 605A date depends on them)."""
    if sid not in REGISTRY:
        return []
    if sid == "ap:GN605A_key_sector_rates":
        return _render_gn(question, facts)
    return REGISTRY[sid][1](question)


def select(sid, question):
    if sid not in REGISTRY:
        return []
    return REGISTRY[sid][0](question) or []


def dump_count(sid, answer):
    """How many entries of the list the reply states verbatim from the statement (a rendered entry sentence is not a dump)."""
    if sid not in REGISTRY:
        return 0
    return REGISTRY[sid][2](answer or "")


def is_selecting(sid, question):
    return bool(render(sid, question))


def rewrite(sid, question, answer, facts=None):
    """The answer to store for this row: the rendered entry sentence(s) when the question selects, else the answer unchanged. A polar lead (Ndiyo./Hapana.) is kept in front."""
    r = render(sid, question, facts)
    if not r:
        return answer
    lead = re.match(r"^((?:Ndiyo|Hapana)(?:,\s[^.!?]{3,120})?\.)\s+", answer or "")
    tail = re.search(r"\s+(Sina taarifa kuhusu [^.]+\.)\s*$", answer or "")
    out = " ".join(r)
    if tail:
        out += " " + tail.group(1)
    return (lead.group(1) + " " + out) if lead else out


def restated_values(question):
    """The figures the question GAVE (digits, 'milioni kumi', 'mamilioni mia mbili', 'laki nane'), written the way a list-entry reply restates them ('TZS 200,000,000'), so the builder's figure-tracing accepts the user's own value."""
    return [_fmt(a) for a in _amounts(question) if a >= 1000]


def authored_patterns():
    """Regexes the builder's verbatim check may treat as pinned text: the derived entry sentences (their figures come from the statement's own entries and the question's own value)."""
    f = r"TZS [\d,]+"
    return [re.compile(r"Kwa mtaji wa %s, ada ni %s\." % (f, f)), re.compile(r"Kampuni isiyo na mtaji wa hisa, ada ni TZS 500,000\."),
            re.compile(r"Kima cha chini kwa [^.]{3,80} ni %s kwa mwezi \(GN 605A(?:, tangu 1 Januari 2026)?\)\." % f),
            re.compile(r"(?:Tanzania Bara na Zanzibar: )?(?:Kwa mapato ya %s kwa mwezi, PAYE ni [^.]{5,120}|Mapato ya %s kwa mwezi hayatozwi PAYE [^.]{5,80})\." % (f, f)),
            re.compile(r"Kwa mauzo ya mwaka ya %s, kodi ya makadirio ni [^.]{3,200}\." % f)] + [re.compile(re.escape(e[2])) for e in _BF] + [
        re.compile(r"Kima cha chini kwa dada wa kazi au mfanyakazi wa nyumbani [^.]{5,80} ni %s kwa mwezi \(GN 605A\)\." % f)]
