# -*- coding: utf-8 -*-
"""v19 ANSWER-SELECTION RULES (founder verdict 2026-12-16 on the v19 sample, seed 1349314792; spec rules AN14-AN17 written first, R47).
Four defects the founder found by reading, each now a pure function used by the BUILD (repair) and by the AUDIT (fail), so the two cannot disagree:
  (a) DANGLING BACK-REFERENCE START: a reply must not open with a sentence whose subject points back ("pensheni hiyo", "Kampuni nyingine ...") at a sentence the reply dropped. `anaphoric_start`; repair = start from the antecedent sentence.
  (b) QUALIFIER -> LIMB: a qualifier of the question ("kiwango kidogo", "ndogo") selects the matching limb of a multi-limb fact (the "30% au chini" limb), not the 100% case. A small synonym table feeds the sentence score (`qualifier_bonus`).
  (c) QUESTION-FACT MATCH: the reply's sentences must be the sentence(s) of the statement that answer THIS question; a question about challenging a CMA award must not be answered with the 14-day set-aside sentence. `better_sentence`
      scores every sentence of the source statement by the (idf-weighted) question words it holds; a reply whose best sentence scores clearly below another sentence is wrong. Repair = lead + the top sentence (+ its antecedent).
  (d) LIST-ENTRY LEAD: a question that selects ONE entry of a list fact is answered with the heading and THAT entry only (`LISTS`, curated, validated against the statement text by tests/test_v19_select.py). A question that selects nothing keeps the full list.
PURE: no build or audit import (the caller passes the sentence splitter results and the document frequencies). Importing this module does nothing (R40)."""
import io
import json
import math
import os
import re

# ---------------------------------------------------------------------------------------------- (a) a back-reference at the START of a reply
_ANAPH = re.compile(r"\b(?:hiyo|hizo|huo|hayo|hilo|huyo|hao)\b", re.I)          # the 'that' demonstratives only: a possessive ("wake") points at the sentence's own subject, a 'this' ("hii") at what follows
# "X nyingine <verb>" ("Kampuni nyingine ikibaki ...") refers back; "X nyingine za/ya/wa ..." ("Ada nyingine za BRELA: ...") is a genitive HEADING of a list and stands alone (the founder-approved relabel row q17_15230 opens so)
_DEP_FIRST = re.compile(r"^\W*\w+\s+(?:nyingine|wengine|mwingine|vingine|zingine|jingine|nyingineyo)\b(?!\s+(?:za|ya|wa|la|vya|cha|pa|kwa|zote)\b)|^\W*(?:pia|vilevile|hata|wala|lakini|hivyo|basi|kisha)\b", re.I)


def _stem5(w):
    return w[-5:] if len(w) >= 5 else w


def _stem4(w):
    return w[-4:] if len(w) >= 5 else w


def anaphoric_start(sentence):
    """True when `sentence` (the FIRST sentence of a reply, lead removed) refers back to something it does not itself contain: a 'that' demonstrative ("pensheni hiyo") in the SUBJECT region (the first 8 words) whose noun does not occur earlier
    in the same sentence, or an opener such as "Kampuni nyingine ...", "Pia ...". A noun that DOES occur earlier in the sentence ("mkopo ... mikopo hiyo") is its own antecedent; a demonstrative late in the sentence ("... ziada hiyo haikatwi") points
    inside it and is not a back-reference to a dropped sentence."""
    s = sentence or ""
    if _DEP_FIRST.search(s):
        return True
    words = re.findall(r"[\w']+", s.lower())
    for i, w in enumerate(words[:8]):
        if not _ANAPH.fullmatch(w):
            continue
        if i == 0:
            return True
        noun = words[i - 1]
        if len(noun) < 3 or _ANAPH.fullmatch(noun):
            continue
        if not any(len(x) >= 3 and (_stem4(noun) in x or _stem4(x) in noun) for x in words[:i - 1]):
            return True
    return False


def with_antecedent(stmt_sents, idx):
    """The sentence indexes to give a reply that starts at stmt_sents[idx]: walk BACK while the first sentence is anaphoric. Returns a list of indexes (ascending)."""
    out = [idx]
    while out[0] > 0 and anaphoric_start(stmt_sents[out[0]]):
        out.insert(0, out[0] - 1)
    return out


# ---------------------------------------------------------------------------------------------- (b)+(c) which sentence answers this question
GENERIC = {"nini", "gani", "ngapi", "wapi", "lini", "vipi", "nani", "kiasi", "kwanini", "naweza", "inatakiwa", "inatozwa", "anapata", "kuhusu", "ambayo", "nimekuwa", "nikiwa", "nimepata", "nataka", "naomba", "ninataka", "nilikuwa", "nimefanya",
           "kila", "mwaka", "mwezi", "kuwa", "huu", "hiyo", "hapo", "sasa", "kwenye", "kwamba", "pamoja", "baada", "kabla", "wakati", "ndani", "kutoka", "hadi", "mara", "yangu", "wangu", "zangu", "langu", "chako", "yako", "wako", "wetu", "yetu",
           "anahitaji", "anatakiwa", "inahitaji", "lazima", "kisheria", "sheria", "hakuna", "ndiyo", "hapana", "niliyo", "ninaweza", "unaweza", "tunaweza", "anaweza", "inaweza", "ikiwa", "akiwa", "nikipata", "wanapata", "analipwa", "unalipwa", "inalipwa"}
# a qualifier of the question -> a pattern the sentence that carries the matching LIMB holds (bonus added to that sentence's score)
QUAL_SYN = [(re.compile(r"\b(?:kidogo|mdogo|ndogo|chache|kiwango\s+kidogo|asilimia\s+ndogo|si\s+kubwa)\b", re.I), re.compile(r"\bchini\b|au\s+chini\b|haizidi|isiyozidi", re.I)),
            (re.compile(r"\b(?:kikubwa|mkubwa|kubwa|kamili|asilimia\s+100|kabisa)\b", re.I), re.compile(r"asilimia\s+100|zaidi\s+ya|\bjuu\b", re.I)),
            # a WHERE question (wapi / tovuti gani / ofisi gani) is answered by the sentence that names the place: a portal, an address, an office, a court, a bank
            (re.compile(r"\bwapi\b|\bpapi\b|tovuti\s+gani|ofisi\s+gani|nipeleke\s+wapi", re.I), re.compile(r"\.go\.tz|\bportal\b|\bmtandao|\bofisi\b|\btovuti\b|\bbenki\b|\bwakala\b|Mahakama|\bhalmashauri\b|\bBRELA\b|\bTRA\b", re.I))]


# 3-letter acronyms are the DISCRIMINATING words of a tax question ("VAT return" vs "ritani za SDL, PAYE"): the 4-letter floor dropped them, so a question about the VAT return scored the VAT sentence like any other sentence about a return
# (founder verdict 2026-12-17, q19_00419; root cause 1 of the wrong-limb defect). Kept by listing, not by lowering the floor (a floor of 3 would keep "ndi", "kwa", "hii").
ACRONYMS = frozenset({"vat", "sdl", "tra", "tin", "wcf", "cma", "efd", "bos", "nssf", "paye", "osha", "brela"})
# English or code-switched question words -> the Swahili word the statement uses (root cause 2: "password" never matched "nywila", so a question about a forgotten password scored the sentence that says "nywila (password)" no better than its neighbours)
SYN = {"password": ("nywila",), "return": ("ritani",), "returns": ("ritani",), "online": ("mtandao", "mtandaoni"), "mediation": ("usuluhishi",), "deadline": ("ifikapo", "tarehe"), "form": ("fomu",)}


def _words(text, min_len=4):
    return {w for w in re.findall(r"[^\W\d_]+", (text or "").lower()) if len(w) >= min_len or w in ACRONYMS}


def _match(w, x):
    if w == x or x in SYN.get(w, ()):
        return True
    if len(w) >= 5 and len(x) >= 5:
        return _stem5(w) in x or _stem5(x) in w
    return False


def make_df(texts_sentences):
    """{word: number of distinct sentences holding it} over an iterable of sentences (cached by the caller)."""
    df = {}
    for s in texts_sentences:
        for w in _words(s):
            df[w] = df.get(w, 0) + 1
    return df


def qwords(question, df=None, n=1):
    out = {}
    for w in _words(question):
        if w in GENERIC:
            continue
        d = (df or {}).get(w, 1)
        out[w] = max(0.15, math.log((n + 1) / (d + 1))) if df else 1.0
    return out


def score(qw, sentence, question=""):
    sw = _words(sentence)
    sc = sum(wt for w, wt in qw.items() if any(_match(w, x) for x in sw))
    for qrx, srx in QUAL_SYN:
        if qrx.search(question) and srx.search(sentence):
            sc += 4.0          # a qualifier that names a LIMB outweighs shared topic words (the "kiwango kidogo" -> "30% au chini" limb)
    return sc


def better_sentence(question, reply_sents, stmt_sents, df=None, n=1, margin=0.2):
    """None, or the index (into stmt_sents) of a sentence that answers the question clearly better than every sentence of the reply. The reply's sentences are matched to the statement's by exact text; a reply with a sentence that is not
    a statement sentence (a rewrite, S1) is not judged here. `margin` is a fraction of the top score."""
    if len(stmt_sents) < 2 or not reply_sents:
        return None
    pos = []
    for rs in reply_sents:
        if rs not in stmt_sents:
            return None
        pos.append(stmt_sents.index(rs))
    qw = qwords(question, df, n)
    if not qw:
        return None
    sc = [score(qw, s, question) for s in stmt_sents]
    best_reply = max(sc[i] for i in pos)
    top = max(range(len(sc)), key=lambda i: (sc[i], -i))
    if top in pos:
        return top if (pos[0] != top and sc[pos[0]] < 0.35 * sc[top] and sc[top] >= 1.2) else None          # the answering sentence is in the reply but NOT first, and the first sentence holds almost none of the question
    floor = 1.0 if df is None else 1.2
    if sc[top] >= floor and sc[top] - best_reply >= max(floor * 0.8, margin * sc[top]):
        return top
    return None


# ---------------------------------------------------------------------------------------------- (d) list facts: ONE entry, or the full list
# sid -> {"head": the sentence stem, "tail": text added after the entry (the statement's own closing sentence, optional), "entries": [(reply_clause, question_regex)]}; the FIRST entry whose regex matches the question is selected, and a
# question that matches no entry (or asks for the list) keeps the full statement. Every clause is validated against the statement's words by tests/test_v19_select.py.
_LIST_ASK = re.compile(r"orodha|zipi\s+zote|ni\s+zipi|zote\b|gani\s+gani|mambo\s+gani|vipi\s+zimeorodheshwa|kila\s+kitu", re.I)
LISTS = {
    "ap:deduction_not_allowed_list": {"head": "Gharama hizi hazikatwi hata zikilipwa na biashara:", "tail": "", "entries": [
        ("kodi ya zuio iliyolipwa na mwenye wajibu wa kuzuia", r"kodi\s+ya\s+zuio|withholding"),
        ("kodi inayolipwa chini ya Sheria ya Kodi ya Mapato", r"kodi\s+ya\s+mapato|income\s*tax|kodi\s+niliyolipa"),
        ("rushwa", r"rushwa|hongo"),
        ("faini na adhabu zinazolipwa kwa serikali kwa kuvunja sheria", r"faini|adhabu"),
        ("gharama za kupata mapato yasiyotozwa kodi au yanayolipiwa kodi ya mwisho (final withholding)", r"yasiyotozwa|kodi\s+ya\s+mwisho|final"),
        ("mgao wa faida wa kampuni (distribution)", r"mgao|gawio|dividend|distribution")]},
    "ap:sdl_exemption_categories": {"head": "SDL haitozwi kwa:", "tail": "", "entries": [
        ("taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu", r"kanisa|msikiti|dini|ibada|hekalu|parokia"),
        ("mashamba kwa wafanyakazi wa kilimo tu, bila mameneja wala usindikaji wa mazao", r"shamba|mashamba|mkulima|wakulima"),
        ("shule na vyuo vilivyosajiliwa", r"shule|chuo|vyuo|chekechea"),
        ("mashirika ya hisani", r"hisani|charity|\bngo\b|yasiyo\s+ya\s+kiserikali"),
        ("balozi", r"balozi|ubalozi|embassy"),
        ("halmashauri", r"halmashauri"),
        ("wanafunzi wa mafunzo wa TaESA", r"taesa|mafunzo\s+kwa\s+vitendo|intern"),
        ("vibarua wa mamlaka ya maji katika miradi ya maji", r"mamlaka\s+ya\s+maji|miradi\s+ya\s+maji")]},
    "ap:wcf_who_is_a_dependant": {"head": "Mtegemezi wa mfanyakazi aliyekufa kazini ni mtu aliyemtegemea kikamilifu au kwa sehemu wakati wa kifo chake:", "tail": "", "entries": [
        ("mtu aliyeishi naye kama mume na mke ikiwa hakuna mke au mume wa ndoa. Anayeishi bila ndoa anahitaji uthibitisho wa serikali kwamba waliishi pamoja angalau miaka miwili",
         r"bila\s+ndoa|kama\s+mke|kama\s+mume|kuishi\s+pamoja|mchumba|hawajaoana|ndoa\s+rasmi|mke\s+wa\s+nje"),
        ("mtoto chini ya miaka 18", r"chini\s+ya\s+miaka\s+18|mtoto\s+mdogo"),
        ("mtoto wa zaidi ya miaka 18, mzazi, kaka, dada, babu, bibi au mjukuu", r"mzazi|kaka|dada|babu|bibi|mjukuu|zaidi\s+ya\s+miaka\s+18"),
        ("mke au mume aliyeoana naye kisheria", r"mke\s+wa\s+ndoa|mume\s+wa\s+ndoa|aliyeoana|mke\s+halali|mume\s+halali")]},
    "ap:paye_benefits_not_taxed": {"head": "Kwenye mapato ya ajira hayahesabiwi:", "tail": "", "entries": [
        ("huduma za matibabu au bima ya matibabu ya mfanyakazi, mwenzi wake na hadi watoto wanne, zinazotolewa bila ubaguzi", r"matibabu|bima|hospitali|afya"),
        ("chakula kwenye kantini ya mwajiri inayopatikana kwa wote bila ubaguzi", r"kantini|chakula"),
        ("posho inayorudisha tu gharama alizotumia kikamilifu kuzalisha mapato ya ajira", r"\bposho\b|reimburs"),
        ("faida ya matumizi ya gari ikiwa mwajiri hadai makato yoyote kuhusu gari hilo", r"\bgari\b|magari"),
        ("nauli ya mfanyakazi, mwenzi na hadi watoto wanne kwenda au kutoka kazini inayolingana na gharama halisi, kwa aliyeajiriwa mahali pasipo kwao zaidi ya maili ishirini", r"nauli|usafiri|maili")]},
    "ap:company_registration_who_needs_what": {"head": "Kusajili kampuni BRELA,", "tail": "", "entries": [
        ("kila mwanahisa anahitaji namba yake ya NIDA", r"mwanahisa|wanahisa"),
        ("kila mkurugenzi anahitaji NIDA (au pasi ya kusafiria kwa raia wa kigeni) pamoja na namba ya mlipakodi (TIN)", r"mkurugenzi|wakurugenzi"),
        ("mwombaji anahitaji namba ya kitambulisho cha Taifa (NIDA)", r"mwombaji")]},
    "ap:unfair_termination_reasons_not_fair": {"head": "Si sababu ya haki kumwachisha mfanyakazi kwa sababu ya", "tail": "", "entries": [
        ("kushiriki shughuli halali za chama (ikiwemo mgomo halali)", r"mgomo|shughuli\s+za\s+chama|kugoma"),
        ("kuwa au kuwahi kuwa mwanachama wa chama cha wafanyakazi", r"chama\s+cha\s+wafanyakazi|\bunion\b"),
        ("ujauzito", r"ujauzito|mimba|mjamzito"),
        ("ulemavu", r"ulemavu|mlemavu"),
        ("ubaguzi", r"ubaguzi|kabila|jinsia"),
        ("kutumia haki aliyopewa na makubaliano, Sheria hii au sheria nyingine", r"kutumia\s+haki|haki\s+zangu"),
        ("kukataa kufanya jambo ambalo mwajiri haruhusiwi kisheria kulitaka", r"kukataa|nikikataa|ameshindwa\s+kutii"),
        ("kutoa taarifa ambayo ana haki au wajibu wa kuitoa", r"kutoa\s+taarifa|whistle")]},
    "ap:depreciation_classes_rates": {"head": "Mali ya biashara huwekwa kwenye makundi na kushuka thamani kwa viwango vya kila mwaka:", "tail": "Makundi 1 hadi 3 hutumia njia ya salio linalopungua.", "entries": [
        ("kundi la 2 (mabasi ya abiria 30 au zaidi, malori mazito, treni, meli, ndege, mitambo ya kilimo na viwandani) asilimia 25", r"treni|meli|ndege|lori\s+zito|malori\s+mazito|trekta|mitambo\s+ya\s+(?:kilimo|viwandani)|mashine\s+ya\s+kiwanda"),
        ("kundi la 3 (samani na vifaa vya ofisi, mali nyingine isiyo kwenye kundi jingine) asilimia 12.5", r"samani|\bmeza\b|\bkiti\b|vifaa\s+vya\s+ofisi|kabati"),
        ("kundi la 1 (kompyuta, magari na mabasi madogo ya chini ya abiria 30, malori ya chini ya tani 7, mitambo ya ujenzi) asilimia 37.5", r"kompyuta|\bgari\b|magari|mabasi\s+madogo|mitambo\s+ya\s+ujenzi|lori")]},
    "ap:depreciation_buildings_intangibles": {"head": "", "tail": "Makundi haya hutumia njia ya mstari ulionyooka.", "entries": [
        ("Mali zisizoonekana (kundi la 7) hushuka thamani kwa 1 gawanya maisha yake ya matumizi.", r"programu|software|hataza|patent|leseni|nembo|hakimiliki|zisizoonekana|intangible|\bapp\b"),
        ("Majengo ya kudumu ya kilimo, ufugaji au uvuvi (kundi la 5) hushuka thamani kwa asilimia 20 kwa mwaka.", r"banda|ufugaji|kuku|ng.ombe|mifugo|uvuvi|zizi|kilimo|shamba|samaki"),
        ("Majengo mengine ya kudumu (kundi la 6) hushuka thamani kwa asilimia 5 kwa mwaka.", r"\bduka\b|ofisi|ghala|nyumba|jengo|majengo|kiwanda\s+cha\s+jengo")]},
}


def list_selection(sid, question):
    """(head, entry_clause, tail) when the question SELECTS one entry of list fact `sid`; None when it selects nothing or asks for the list."""
    spec = LISTS.get(sid)
    if not spec or _LIST_ASK.search(question or ""):
        return None
    for clause, rx in spec["entries"]:
        if re.search(rx, question or "", re.I):
            return spec["head"], clause, spec["tail"]
    return None


def list_reply(sid, question):
    """The reply sentence(s) for a selecting question, or None. Heading + entry; the statement's own closing sentence is appended when the registry has one."""
    sel = list_selection(sid, question)
    if not sel:
        return None
    head, clause, tail = sel
    body = (head + " " + clause).strip() if head else clause
    if not body.endswith("."):
        body += "."
    return (body + " " + tail).strip()


def entry_count(sid, answer):
    """How many of the list's entries (clause stems) the answer states."""
    spec = LISTS.get(sid) or {"entries": []}
    return sum(1 for clause, _rx in spec["entries"] if clause.split(" (")[0].split(",")[0].strip().lower()[:30] in (answer or "").lower())


# ---------------------------------------------------------------------------------------------- (e) THE ASKED LIMBS: sentences the advisor read and pinned (founder verdict 2026-12-17, spec AN19)
_ASKED = None
_ASKED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "v19_asked_limbs.json")


def _norm_q(q):
    return re.sub(r"[^\w\s]", "", (q or "").lower()).split()


def asked_entries():
    """The entries of docs/v19_asked_limbs.json (loaded once). Missing file = no pins: the audit's own test asserts the file loads."""
    global _ASKED
    if _ASKED is None:
        with io.open(_ASKED_PATH, encoding="utf-8") as f:
            _ASKED = json.load(f)["entries"]
    return _ASKED


def asked_limbs(sid, question, stmt_sents):
    """The sentence indexes (ascending) the question asks for, when an entry of the registry pins this (statement, question); else None. A prefix that does not identify exactly one sentence of the statement raises: a pin that silently
    matched nothing would look exactly like an unpinned question (R20)."""
    key = (sid or "")[3:] if (sid or "").startswith("ap:") else sid
    qn = " ".join(_norm_q(question))
    for e in asked_entries():
        if e["source"] != key:
            continue
        if ("q_eq" in e and " ".join(_norm_q(e["q_eq"])) == qn) or ("q_has" in e and " ".join(_norm_q(e["q_has"])) in qn):
            idx = []
            for pre in e["reply"]:
                hit = [i for i, st in enumerate(stmt_sents) if st.strip().startswith(pre)]
                if len(hit) != 1:
                    raise ValueError("asked-limb prefix %r identifies %d sentences of %s" % (pre, len(hit), key))
                idx.append(hit[0])
            return sorted(set(idx))
    return None


def limb_problem(sid, question, reply_sents, stmt_sents, df=None, n=1):
    """None, or why the reply is not the limb(s) the question asks for. A pinned question: the reply is EXACTLY the pinned sentences (verbatim). Any other question: the single clearly best-scoring sentence of the statement (the improved scorer:
    acronyms and synonyms kept) must be in the reply; 'clearly' = at least the floor and 25% above every other sentence, so a tie or a near-tie is never a verdict. A reply that is not made of statement sentences is not judged."""
    if len(stmt_sents) < 2 or not reply_sents or any(x not in stmt_sents for x in reply_sents):
        return None
    pin = asked_limbs(sid, question, stmt_sents)
    have = sorted({stmt_sents.index(x) for x in reply_sents})
    if pin is not None:
        return None if have == pin else "the question asks for sentence(s) %s of its statement, the reply has %s: %s" % ([i + 1 for i in pin], [i + 1 for i in have], " | ".join(stmt_sents[i][:50] for i in pin))
    qw = qwords(question, df, n)
    if not qw:
        return None
    sc = [score(qw, st, question) for st in stmt_sents]
    order = sorted(range(len(sc)), key=lambda i: (-sc[i], i))
    top, second = order[0], order[1]
    floor = 1.0 if df is None else 1.2
    if sc[top] >= floor and sc[top] >= 1.25 * sc[second] and top not in have:
        return "the sentence that answers the question best is missing from the reply: " + stmt_sents[top][:70]
    return None


# ---------------------------------------------------------------------------------------------- the REPAIR the build applies (and the audit re-derives)
def fix_reply(question, sid, rest_sents, stmt_sents, df=None, n=1):
    """(new_reply_sentences, reason) or (None, None). `rest_sents` are the sentences of the reply with its yes/no lead removed; `stmt_sents` the sentences of the source statement. Order of the rules: a list entry (d), the sentence that answers this
    question (b/c), a back-reference start (a). Never called for a reply carrying S1 ('Sina taarifa kuhusu ...') or built from several sources: the caller skips those."""
    pin = asked_limbs(sid, question, stmt_sents)
    if pin is not None:                                                        # (e) the advisor read this question against this statement: the reply is exactly the pinned sentences
        new = [stmt_sents[i] for i in pin]
        return (new, "e") if new != list(rest_sents) else (None, None)
    lr = list_reply(sid, question)
    if lr is not None:
        new = re.split(r"(?<=[.!?])\s+", lr.strip())
        return (new, "d") if new != list(rest_sents) else (None, None)
    t = better_sentence(question, rest_sents, stmt_sents, df, n)
    if t is not None:
        new = [stmt_sents[i] for i in with_antecedent(stmt_sents, t)]
        return (new, "c") if new != list(rest_sents) else (None, None)
    g = amount_gap(question, rest_sents, stmt_sents)
    if g is not None and all(x in stmt_sents for x in rest_sents):
        return (list(rest_sents) + [stmt_sents[g]], "c")
    if rest_sents and all(x in stmt_sents for x in rest_sents) and anaphoric_start(rest_sents[0]):
        i = stmt_sents.index(rest_sents[0])
        idxs = with_antecedent(stmt_sents, i)
        if len(idxs) > 1:
            return ([stmt_sents[j] for j in idxs] + list(rest_sents[1:]), "a")
    return (None, None)


def authored_patterns():
    """Regexes the builder's verbatim check treats as PINNED text: the heading + entry sentences of the curated list registry (each clause is a part of the statement; tests/test_v19_select.py checks every clause's words against the statement)."""
    out = []
    for spec in LISTS.values():
        for clause, _rx in spec["entries"]:
            body = (spec["head"] + " " + clause).strip() if spec["head"] else clause
            out.append(re.compile(re.escape(body if body.endswith(".") else body + ".")))
    return out


_AMOUNT_ASK = re.compile(r"kiasi\s+gani|ni\s+shilingi\s+ngapi|asilimia\s+ngapi|kiwango\s+gani|kikomo|kiasi\s+cha\s+juu|kiwango\s+cha\s+juu|cha\s+juu\s+kiasi", re.I)
_NOT_STATED = re.compile(r"hakijatajwa|haijatajwa|hazijatajwa|hakitajwi|hakijawekwa|hakijabainishwa", re.I)


def amount_gap(question, reply_sents, stmt_sents):
    """The index of the statement sentence that says the amount is NOT stated ('kiasi hakijatajwa hapa'), when the question asks for an amount, the reply states no figure, and the reply does not already carry that sentence; else None. A reply to an
    amount question that is silent about the amount being unknown reads as an answer."""
    if not _AMOUNT_ASK.search(question or "") or any(re.search(r"\d", x) for x in reply_sents):
        return None
    for i, st in enumerate(stmt_sents):
        if _NOT_STATED.search(st) and st not in reply_sents:
            return i
    return None
