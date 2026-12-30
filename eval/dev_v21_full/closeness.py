# -*- coding: utf-8 -*-
"""Two checks the founder ordered on 2026-12-28, after 22 of the 30 highest pairs were ruled TOO CLOSE. NO model. Pure functions; called by build_dev_v21_full.py.

1. CONTAINMENT (blocking). The founder's rule: a DEV item is TOO CLOSE if it contains a whole earlier question (3+ words, normalised), or equals one plus only a name, a filler or a tag.
   `contained()` finds every earlier user message of 3+ words inside a DEV user message (history turns included). Three classes, all reported:
     QUESTION  the earlier message asks something in so many words: always blocking.
     KEYWORDS  it has no asking word but has a verb or more than 4 words ("NSSF mwisho wa kulipa"): always blocking.
     TOPIC     a bare topic name: no verb, no question word, up to 4 words ("kima cha chini", "NSSF jumla"). The founder's ruling of 2026-12-29: it is NOT an earlier question. Reported, not blocking.
     EQUAL     the DEV item equals an earlier one after names, fillers and tags are removed: always blocking. A conversation is compared as a whole (all its user messages).
2. SAME-FACT NEIGHBOURS (for a person). For each ANSWER, PARTIAL and TWIN item, the 3 nearest train/valid questions (v17-v20) answered by the same fact. A bare topic name is not a neighbour. An item whose top score is >= 0.45 goes on the review sheet;
   from 0.35 to 0.45 the founder's closeness rule was applied by the author, and every decision is on the sheet too (self_applied.json).
   A two-part question is also scored part by part: scored whole, its second part hides a copied first part."""
import collections
import importlib.util
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def _sibling(name):
    """a module of this folder, loaded without touching sys.path or sys.modules (importing this file leaves no global state)."""
    spec = importlib.util.spec_from_file_location("dev_v21_full_" + name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


I = _sibling("independence")
MIN_WORDS = 3
TOPIC_MAX_WORDS = 4
SAME_FACT_MIN = 0.45
SELF_APPLIED_MIN = 0.35
N_NEIGHBOURS = 3
VERSIONS = ("qwen17_v20", "qwen17_v19", "qwen17_v18", "qwen17")
FILLERS = frozenset("chike bro braza boss bosi mzee pls plz please kaka dada jamani oya hivi eti aisee bana bwana mkuu mdau ndugu rafiki tafadhali naomba samahani sasa basi tu kweli je ok okay sawa haya dah jaman mwanangu mshikaji "
                    "ngoja kwani hebu".split())
ASKING = frozenset("ngapi nini lini nani wapi vipi gani ipi kipi yupi zipi yapi lipi upi je kiasi naweza ninaweza tunaweza anaweza inaweza lazima nifanye nafanyaje tufanye kwanini mbona what when how who which where is are can do "
                   "does".split())
ASK_ENDINGS = re.compile(r"(ngapi|aje|eje|ikoje|yakoje|zikoje)$")
# statement ids that are not index keys -> the index key(s) that hold the same fact today
ALIASES = {"vat_registration_threshold": ("vat_registration_threshold_annual", "vat_registration_threshold_six_months"), "paye_all_bands_sequence": ("paye_bands_monthly_2025_26", "paye_band_2_rate"),
           "paye_base": ("paye_base_employment_income",), "gn487a_salon_exception": ("gn487a_shareholder_vs_operator_distinction",), "vat_professional_services": ("vat_registration_who_must",), "overtime": ("overtime_pay_rate",),
           "vat_withholding_rates": ("vat_withholding_goods", "vat_withholding_services"), "brela_annual_return_deadline": ("company_annual_return_deadline",), "director_fees_wht": ("wht_director_fees",),
           "notice": ("termination_notice_period",), "severance": ("severance_pay",), "annual_leave": ("annual_leave_days",), "sdl_how_to_file_pay": ("tra_paye_sdl_monthly_return",),
           "business_licence_validity": ("business_licence_expiry_30_june",), "paye_personal_relief": ("paye_bands_monthly_2025_26",), "minimum_directors": ("company_minimum_directors_and_members",),
           "company_minimum_directors_and_members": ("minimum_directors", "minimum_shareholders"), "BRELA_fees_hedge": (), "gn487a_transitional_provision": (), "brela_partnership_registration": ()}


def strip_fillers(s):
    """the normalised words without names, fillers and tags; the text itself when nothing else is left ("sawa boss")."""
    w = I.norm(s).split()
    return " ".join([x for x in w if x not in FILLERS] or w)


def asks(s):
    return any(w in ASKING or ASK_ENDINGS.search(w) for w in I.norm(s).split())


# a rough Swahili verb test: subject prefix + tense, a subjunctive, an infinitive, or a copula. It over-reports on purpose: a noun taken for a verb only makes a message count as an earlier question, the strict side.
VERB = re.compile(r"^(?:(?:ni|u|a|tu|m|wa|i|li|ya|ki|vi|zi|ku|pa)?(?:si|ha\w{0,2})?(?:na|li|ta|me|ki|nge|ka|sha)\w{3,}|(?:ni|tu|wa|u|m|a|ku)(?:si)?\w{2,}(?:e|eni)|ku(?!mi|bwa|toka|husu|anzia|na$)\w{3,}"
                  r"|niko|yuko|tuko|una|nina|nna|tuna|ana|wana|ina|ni|si|nataka)$")
NOUNS = frozenset("kampuni kizingiti likizo asilimia mshahara mishahara kiwanda kikomo kituo kazini mfanyakazi wafanyakazi asante namba kiinua kigeni kimataifa wake yake chake lake zake pake kiwango kipindi kitabu kibali kijiji kifungo tanzania".split())


def bare_topic(s):
    """a topic name typed alone: no verb, no question word, up to 4 words."""
    w = strip_fillers(s).split()
    return len(w) <= TOPIC_MAX_WORDS and not asks(s) and not any(x not in NOUNS and VERB.match(x) for x in w)


class Earlier:
    """every earlier user message of 3+ words, and every earlier item as a whole, from independence.reference_rows()."""

    def __init__(self, rows):
        self.parts, self.whole = {}, {}
        for r in rows:
            who = {"family": r["family"], "file": r["file"], "row_id": r["row_id"]}
            self.whole.setdefault(tuple(strip_fillers(m) for m in r["messages"]), who)
            for m in r["messages"]:
                for t in {I.norm(m), strip_fillers(m)}:
                    if len(t.split()) >= MIN_WORDS:
                        self.parts.setdefault(t, who)

    def contained(self, item):
        """[{cls, share, text, dev_text, row}], the longest hit of each DEV message only. `text` is burned text: it goes in no report file."""
        out, msgs = [], [t for role, t in item.get("history") or [] if role == "user"] + [item["question"]]
        eq = self.whole.get(tuple(strip_fillers(m) for m in msgs))
        if eq:
            out.append({"cls": "EQUAL", "share": 1.0, "text": " / ".join(msgs), "dev_text": " / ".join(msgs), "row": eq})
        for m in msgs:
            found, n = {}, len(strip_fillers(m).split())
            for w in (I.norm(m).split(), strip_fillers(m).split()):
                for a in range(len(w)):
                    for b in range(a + MIN_WORDS, len(w) + 1):
                        t = " ".join(w[a:b])
                        if t in self.parts:
                            share = min(1.0, (b - a) / n)
                            found[t] = ("QUESTION" if asks(t) else "TOPIC" if bare_topic(t) else "KEYWORDS", share)
            if found:
                t = max(found, key=lambda x: (found[x][0] != "TOPIC", len(x)))
                out.append({"cls": found[t][0], "share": round(found[t][1], 2), "text": t, "dev_text": m, "row": self.parts[t]})
        return out


BLOCKING = ("EQUAL", "QUESTION", "KEYWORDS")


def card_keys(repo):
    with io.open(os.path.join(repo, "docs", "answer_cards", "batch_01.json"), encoding="utf-8") as f:
        return {c["id"]: c["fact_key"] for c in json.load(f)["cards"]}


def fact_questions(repo, texts):
    """({index key: [{file, row_id, question}]}, {source id with no index key: rows}). `source` names the statement or card a train/valid row was written from; abstain rows count too, their question is about that fact."""
    cards, out, seen, unmapped = card_keys(repo), collections.defaultdict(list), set(), collections.Counter()
    for v in VERSIONS:
        for split in ("train", "valid"):
            rel = "datasets/%s/%s.jsonl" % (v, split)
            with io.open(os.path.join(repo, rel), encoding="utf-8") as f:
                for l in f:
                    r = json.loads(l)
                    if r["kind"] == "understand" or bare_topic(r["question"]):
                        continue
                    for src in re.split(r"\+", str(r.get("source"))):
                        src = src.split(":")[-1]
                        src = cards.get(src, src)
                        keys = set(ALIASES.get(src, ())) | ({src} if src in texts else set())
                        if not keys:
                            unmapped[src] += 1
                        for k in keys:
                            if (k, I.norm(r["question"])) not in seen:
                                seen.add((k, I.norm(r["question"])))
                                out[k].append({"file": rel, "row_id": r["id"], "question": r["question"]})
    return out, dict(unmapped)


def parts_of(item):
    """the question, and for a PARTIAL or TWIN item each of its parts of 3+ words as well."""
    q = item["question"]
    if item["block"] not in ("PARTIAL", "TWIN"):
        return [q]
    return [q] + [p for p in re.split(r"[,;:.?]\s+|\s+na\s+(?=je\b)", q) if len(I.norm(p).split()) >= MIN_WORDS and I.norm(p) != I.norm(q)]


def same_fact(items, questions, index_docs):
    """[{item_id, score, neighbours: [{score, file, row_id, question}]}] for every ANSWER, PARTIAL and TWIN item, highest first; score is None when no train/valid question was written from its fact."""
    out, ix = [], I.Index([])
    for d in index_docs:
        ix.df.update(I.grams(d).keys())
    ix.n = len(index_docs)
    vec = {}

    def w(t):
        if t not in vec:
            vec[t] = ix._weights(I.grams(t))
        return vec[t]
    for it in items:
        if it.get("label") not in ("ANSWER", "PARTIAL"):
            continue
        mine = [w(p) for p in parts_of(it)]
        got = []
        for r in questions.get(it["key"], ()):
            b = w(r["question"])
            got.append(dict(r, score=round(max(sum(x * b[g] for g, x in a.items() if g in b) for a in mine), 4)))
        got.sort(key=lambda x: (-x["score"], x["file"], x["row_id"]))
        out.append({"item_id": it["item_id"], "score": got[0]["score"] if got else None, "neighbours": got[:N_NEIGHBOURS]})
    return sorted(out, key=lambda x: (-(x["score"] or -1), x["item_id"]))


def containment_report(items, rows, pair_verdicts):
    """(hits, problems). A blocking hit is excused only when the founder ruled the item INDEPENDENT while looking at a row that shows the same earlier words; a hit in a row he was not shown is not excused."""
    e, by = Earlier(rows), {(r["file"], r["row_id"]): r for r in rows}
    hits, problems = [], []
    for it in items:
        for h in e.contained(it):
            v = pair_verdicts.get(it["item_id"], {})
            shown = by.get((v.get("file"), v.get("row_id")))
            ruled = h["cls"] in BLOCKING and v.get("verdict") == "INDEPENDENT" and bool(shown) and h["text"] in " ".join(strip_fillers(m) for m in shown["messages"])
            hits.append({"item_id": it["item_id"], "class": h["cls"], "share": h["share"], "family": h["row"]["family"], "file": h["row"]["file"], "row_id": h["row"]["row_id"], "ruled_independent": ruled})
            if h["cls"] in BLOCKING and not ruled:
                problems.append("containment %s (%s): %s" % (it["item_id"], h["cls"], h["dev_text"]))
    return hits, problems
