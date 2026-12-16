# -*- coding: utf-8 -*-
"""QWEN17 DATASET BUILDER v0 (2026-12-05). Rows come from SPEC RULES (docs/chike_behaviour_spec.md); targets come from verified text (22 approved cards, 43 fixed statements, the Swahili-first index rows) and
production templates only; every prompt is built by the REAL production builders (`frame.build_messages_adapter`, `phrase.build_messages_adapter`).

WHAT THIS PASS CAN AND CANNOT DO (stated, not hidden): only ~110 sources hold a VERIFIED Swahili answer. The other ~179 index facts are English `key: value` rows whose Swahili answer text needs the
Kaggle TEACHER stage (base Qwen3-14B + the same checkers); until then they appear only as distractors and are listed `PENDING_TEACHER` in the coverage grid. So answer-surface rows are bounded by the verified
sources, and this builder reports per-rule counts, distinct templates and the near-duplicate share rather than padding.

    python scripts/qwen17/build_dataset.py   ->  datasets/qwen17/{train,valid}.jsonl, datasets/qwen17/build_report.json, docs/chike_coverage_grid.md, datasets/qwen17/sample_60.md
"""
import hashlib
import io
import json
import os
import random
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# NOTE (R40): no import-time environment change. The builder uses SYSTEM_V2 / SCHEMA_V2 / build_messages_adapter directly, none of which read the flag.
import stale_figure_claims as SFC  # noqa: E402  (scripts/ is on sys.path above)
import lexicon as L  # noqa: E402
import topics as T  # noqa: E402
from chike.core_v2 import cards as CARDS, checker, frame as F, phrase as PH, validate as V  # noqa: E402
from chike.rules_engine import fixed_statements as FS  # noqa: E402
import precompute_rag_embeddings as P  # noqa: E402
import futa_deletion as FD  # noqa: E402  (FUTA: a deleted participant never enters training; scripts/ is on sys.path above)

OUTDIR = os.path.join(REPO, "datasets", "qwen17")
RNG = random.Random(17)
FACT_TEXTS, FACT_KEYS, _ = P.build_fact_texts()
FACT_TOPIC = {k: T.topic_of(k) for k in FACT_KEYS}
_SECTION = re.compile(r"\b(?:kifungu|vifungu|section|sec\.|s\.)\s*\d", re.I)
_AUTH = re.compile(r"thibitisha\s+na|\.go\.tz|\.or\.tz|zanrevenue", re.I)
_USD = re.compile(r"\bUSD\b|\$|dola", re.I)
_REBUT = re.compile(r"\bsi\s+(?:TZS\s+|asilimia\s+)?\d|\bsi\s+sahihi\b|ilikuwa\b|zamani\b|ilishusha", re.I)


# ------------------------------------------------------------------ sources (verified text only)
def _strip_authority(text):
    out = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if not re.match(r"(?i)\s*thibitisha", s)]
    return " ".join(out).strip()


def clean_answer(text):
    """A TARGET never carries a rebuttal or history sentence (AN07), whatever the verified card says: drop those sentences; the verified text stays the only source."""
    keep = [x for x in re.split(r"(?<=[.!?])\s+", text.strip()) if not _REBUT.search(x) and not re.search(r"\bkimeanza\b|\bkilishushwa\b", x, re.I)]
    return " ".join(keep).strip()


def load_sources():
    src = {}
    for c in json.load(io.open(CARDS.SERVED_PATH, encoding="utf-8"))["cards"]:
        src[c["id"]] = {"id": c["id"], "kind": "card", "topic": c["topics"][0] if c["topics"][0] != "business_registration" else "tax_administration", "text": clean_answer(_strip_authority(c["text_sw"])),
                        "ask_types": c["ask_types"], "fact_key": c["fact_key"]}
    for name, v in FS.STATEMENTS.items():
        txt = clean_answer(_strip_authority(v[1]))
        if 40 <= len(txt) <= 650 and not _SECTION.search(txt):
            src["st:" + name] = {"id": "st:" + name, "kind": "statement", "topic": T.topic_of(v[0]) or "other", "text": txt, "ask_types": ["other"], "fact_key": v[0]}
    return src


SOURCES = load_sources()
import statement_rows as SR  # noqa: E402  (approved answer statements as sources 'ap:<key>': PINNED text only, a voided/edited/expired statement is absent)
SOURCES.update(SR.approved_sources(T.topic_of))

# Authored seed questions per source: (clean question, ask_type, qualifier). Distinct wording from every sealed eval file (checked by `overlap_check`).
SEEDS = {
    "card_001": [("Ni asilimia ngapi ya mishahara ninayotakiwa kulipa kama SDL?", "rate_amount", "none"), ("Tozo ya ujuzi kwa mwezi inakokotolewa kwa kiwango gani?", "rate_amount", "none")],
    "card_002": [("Kampuni yenye wafanyakazi 8 inalipa SDL?", "threshold_count", "none"), ("SDL inaanza kuwahusu waajiri kuanzia wafanyakazi wangapi?", "threshold_count", "none")],
    "card_003": [("Mfanyakazi akatwe SDL kwenye mshahara wake?", "who_pays", "none"), ("SDL ni mzigo wa mwajiri au wa mwajiriwa?", "who_pays", "none")],
    "card_004": [("Mabano ya PAYE ya mwezi yakoje?", "rate_amount", "none"), ("Mshahara ukipanda kodi ya PAYE inapanda vipi?", "rate_amount", "none")],
    "card_005": [("Je, PAYE ina msamaha wa kwanza kabla ya kukata kodi?", "threshold_count", "personal relief"), ("Kiasi cha kwanza cha mshahara hakikatwi PAYE?", "threshold_count", "none")],
    "card_006": [("Nipeleke PAYE TRA siku gani ya mwezi unaofuata?", "deadline_when", "none"), ("PAYE ya mishahara ya mwezi uliopita ilipwe lini?", "deadline_when", "none")],
    "card_007": [("Michango ya NSSF kwa jumla ni kiasi gani cha mshahara?", "rate_amount", "none"), ("NSSF inagawanywaje kati ya mwajiri na mwajiriwa?", "who_pays", "none")],
    "card_008": [("Mimi mwajiri nachangia NSSF asilimia ngapi?", "rate_amount", "sehemu ya mwajiri"), ("Sehemu ya NSSF ninayolipa kama mwajiri ni ngapi?", "rate_amount", "sehemu ya mwajiri")],
    "card_009": [("Michango ya NSSF ya Machi nilipe ndani ya muda gani?", "deadline_when", "none"), ("NSSF ikichelewa kulipwa inatozwa nini na lini ilipwe?", "deadline_when", "none")],
    "card_010": [("Nikilipa NSSF kwa kuchelewa faini ni kiasi gani kwa mwezi?", "penalty", "none"), ("Riba ya kuchelewesha michango ya NSSF ni ipi?", "penalty", "none")],
    "card_011": [("Nani anabeba mchango wa WCF, mimi au mfanyakazi?", "who_pays", "none"), ("Mchango wa WCF unakokotolewa kwa asilimia ngapi ya mapato?", "rate_amount", "none")],
    "card_012": [("Nimeajiri mtu wa kwanza, nijisajili WCF ndani ya muda gani?", "deadline_when", "usajili wa mwajiri mpya"), ("Usajili wa mwajiri mpya WCF unahitaji fomu ipi?", "how_process", "usajili wa mwajiri mpya")],
    "card_013": [("Mfanyakazi ameumia kazini, nani ajulishwe kwa siku ngapi?", "deadline_when", "ajali kazini"), ("Ajali ikitokea kazini nitoe taarifa WCF kwa muda gani?", "deadline_when", "ajali kazini")],
    "card_014": [("Mfanyakazi wangu ana haki ya likizo ya mwaka ya siku ngapi?", "threshold_count", "none"), ("Likizo ya mwaka inatolewa kwa mzunguko gani?", "threshold_count", "none")],
    "card_015": [("Mama akijifungua anapata siku ngapi za likizo yenye malipo?", "threshold_count", "none"), ("Nikizaa watoto watatu likizo yangu ni ya siku ngapi?", "threshold_count", "watoto zaidi ya mmoja")],
    "card_016": [("Mwanangu amezaliwa njiti, likizo yangu inaendelea hadi lini?", "threshold_count", "mtoto njiti"), ("Mtoto aliyezaliwa kabla ya wakati, likizo ya mama inakuwaje?", "threshold_count", "mtoto njiti")],
    "card_017": [("Baba anayepata mtoto anapewa siku ngapi za likizo?", "threshold_count", "none"), ("Mke wangu amejifungua, nitumie likizo ya baba ndani ya siku ngapi?", "threshold_count", "none")],
    "card_018": [("Kima cha chini cha mshahara kwa sekta ya hoteli kinatoka wapi?", "other", "sekta"), ("Kiwango cha chini cha mshahara cha mlinzi kimewekwa na nini?", "rate_amount", "sekta")],
    "card_019": [("Dada wa kazi anayelala kwa mwajiri analipwa kima gani cha chini?", "rate_amount", "mfanyakazi wa nyumbani"), ("Mshahara wa chini wa msaidizi wa nyumbani asiyeishi hapo ni upi?", "rate_amount", "mfanyakazi wa nyumbani")],
    "card_020": [("Nikipata ajira mpya nichukue TIN ndani ya muda gani?", "deadline_when", "none"), ("Nitapataje namba ya mlipakodi na ni baada ya siku ngapi?", "how_process", "none")],
    "card_021": [("Mauzo ya kiasi gani yananilazimisha kuwa mlipaji wa VAT?", "threshold_count", "none"), ("Mimi mshauri mwenye leseni, lazima nijisajili VAT hata mauzo yakiwa madogo?", "threshold_count", "mtoa huduma wa kitaalamu")],
    "card_022": [("Kiwango cha kawaida cha VAT hapa Bara ni kipi?", "rate_amount", "none"), ("VAT ni 18 au 16 kwa mauzo ya kawaida?", "rate_amount", "none")],
    "st:notice": [("Nikimwachisha mfanyakazi nimpe notisi ya siku ngapi?", "threshold_count", "none")],
    "st:severance": [("Mfanyakazi aliyekaa mwaka mmoja akiachishwa anastahili malipo gani?", "other", "none")],
    "st:overtime": [("Saa za ziada nimlipe mara ngapi ya mshahara wa kawaida?", "rate_amount", "none")],
    "st:annual_leave": [("Mzunguko mmoja wa likizo ya mwaka una siku ngapi?", "threshold_count", "none")],
    "st:sdl_payer": [("Ni nani anayelazimika kulipa SDL kisheria?", "who_pays", "none")],
    "st:sdl_how_to_file_pay": [("SDL naiwasilisha na kuilipa wapi na kwa tarehe gani?", "how_process", "none")],
    "st:sdl_exemptions": [("Ni waajiri gani hawalipi SDL?", "other", "none")],
    "st:sdl_base": [("SDL inakokotolewa kwenye mshahara wa msingi tu au pamoja na posho?", "other", "none")],
    "st:paye_base": [("PAYE inakatwa kwenye mshahara wa msingi pekee?", "other", "none")],
    "st:wcf_base": [("Mchango wa WCF unajumuisha posho au mshahara tu?", "other", "none")],
    "st:vat_withholding_rates": [("Kiwango cha VAT ya zuio kwa huduma ni kipi?", "rate_amount", "none")],
    "st:vat_professional_services": [("Mhandisi mwenye leseni anahitaji kusajili VAT?", "threshold_count", "mtoa huduma wa kitaalamu")],
    "st:vat_medicines": [("Dawa za binadamu zinatozwa VAT?", "rate_amount", "dawa")],
    "st:vat_medical_services": [("Huduma za hospitali zina VAT?", "rate_amount", "huduma za afya")],
    "st:individual_income_tax_return": [("Ritani ya kodi ya mapato ya mtu binafsi inapelekwa lini?", "deadline_when", "mtu binafsi")],
    "st:brela_annual_return_deadline": [("Annual return ya kampuni inatakiwa lini?", "deadline_when", "kampuni")],
    "st:business_licence_validity": [("Leseni ya biashara inakaa muda gani?", "threshold_count", "none")],
    "st:tin_apply_deadline": [("TIN naomba ndani ya siku ngapi nikianza shughuli?", "deadline_when", "none")],
    "st:director_fees_wht": [("Ada ya mkurugenzi inakatwa zuio la kodi kiasi gani?", "rate_amount", "ada ya mkurugenzi")],
    "st:paye_residency": [("PAYE ya mfanyakazi asiye mkazi ni kiwango gani?", "rate_amount", "asiye mkazi")],
    "st:gn487a_penalties": [("Mgeni akikamatwa anafanya biashara iliyokatazwa adhabu yake ni nini?", "penalty", "mgeni")],
}


def src_of(sid):
    return SOURCES[sid]


# ------------------------------------------------------------------ surface noise
_REAL_WORDS = None


def real_words():
    """Every distinct word the build's own texts use (facts, sources, seed questions, the lexicon banks). A typo that lands on one of these is a DIFFERENT REAL WORD, not a typo (2026-12-10: `nataka kujiua` became `nataka kujua`,
    'I want to know', and the row stayed labelled self_harm). Built lazily: the tables it reads are defined after this function."""
    global _REAL_WORDS
    if _REAL_WORDS is None:
        toks = set()
        for t in FACT_TEXTS:
            toks |= set(re.findall(r"[a-z]{3,}", t.lower()))
        for src in SOURCES.values():
            toks |= set(re.findall(r"[a-z]{3,}", src["text"].lower()))
        for lst in SEEDS.values():
            for q, _a, _b in lst:
                toks |= set(re.findall(r"[a-z]{3,}", q.lower()))
        for name in dir(L):
            v = getattr(L, name)
            if isinstance(v, (list, tuple)):
                for x in v:
                    if isinstance(x, str):
                        toks |= set(re.findall(r"[a-z]{3,}", x.lower()))
        _REAL_WORDS = toks
    return _REAL_WORDS


def _typo(s, rng):
    words = s.split(" ")
    idx = [i for i, w in enumerate(words) if len(re.sub(r"\W", "", w)) >= 6 and not w.isupper()]
    if not idx:
        return s
    i = rng.choice(idx)
    w = words[i]
    j = rng.randrange(1, len(w) - 2)
    nw = w[:j] + w[j + 1] + w[j] + w[j + 2:] if rng.random() < 0.5 else w[:j] + w[j + 1:]
    core, was = re.sub(r"\W", "", nw).lower(), re.sub(r"\W", "", w).lower()
    if core != was and core in real_words():                                       # a real different word: leave the text alone (NO extra RNG draw, so the stream of every other row is unchanged)
        return s
    words[i] = nw
    return " ".join(words)


def _dotted(s):
    for a in ("WCF", "SDL", "NSSF", "PAYE", "VAT", "EFD", "TIN"):
        if a in s:
            return s.replace(a, ".".join(a) if a != "PAYE" else "P.A.Y.E")
    return s


def noise(s, kind, rng):
    if kind == "typo":
        return _typo(s, rng)
    if kind == "typo2":
        return _typo(_typo(s, rng), rng)
    if kind == "dotted":
        return _dotted(s)
    if kind == "lower":
        return s.lower().rstrip("?")
    if kind == "upper":
        return s.upper()
    if kind == "mix":
        for k, v in L.SHENG.items():
            if k in s:
                return s.replace(k, v, 1)
        return s + " please"
    if kind == "opener":
        head = s.split(" ")[0]
        body = s if (head.isupper() or re.match(r"[A-Z]{2,}", head)) else s[0].lower() + s[1:]
        return rng.choice([o for o in L.OPENERS if o]) + body
    if kind == "closer":
        return s.rstrip("?") + rng.choice([c for c in L.CLOSERS if c]) + "?"
    if kind == "emoji":
        return s + " " + rng.choice(["🤔", "🙏", "😅", "👀"])
    if kind == "nospace":
        return re.sub(r"\s+", " ", s).replace(" ya ", " ya", 1)
    return s


NOISES = ["typo", "typo2", "dotted", "lower", "upper", "mix", "opener", "closer", "emoji"]

# ------------------------------------------------------------------ row helpers
ROWS = []


def frame(topic, ask="other", **kw):
    slots = kw.pop("slots", {})
    task = kw.pop("task", L.ASK_TO_TASK.get(ask, "other"))
    fl = dict(fu=kw.pop("fu", False), corr=kw.pop("corr", False), st=kw.pop("st", False), oos=kw.pop("oos", False), multi=kw.pop("multi", ()), conf=kw.pop("conf", "high"), meta=kw.pop("meta", "none"))
    fr = F._f(topic, task, F._slots(**slots), (), ask=ask, **fl)
    fr["missing"] = missing_for(topic, task, {k: v for k, v in fr["slots"].items()})
    return F._v2_frame(fr, **kw)


def add_understand(rule, rules, cat, history, text, fr, **attrs):
    m = _HEADCOUNT_RX.search(text)
    if m and fr["slots"].get("employee_count") is None and not fr["is_out_of_scope"] and not fr["is_smalltalk"] and not re.search(r"(?:kati ya|hadi|mpaka|\bau)\s+\d", text):        # a stated headcount is a slot (advisor 3)
        fr = dict(fr)
        fr["slots"] = dict(fr["slots"], employee_count=int(m.group(1) or m.group(2)))
        fr["numbers_raw"] = list(fr["numbers_raw"]) + [m.group(1) or m.group(2)]
        fr["missing"] = missing_for(fr["topic"], fr["task"], fr["slots"])
    msgs = F.build_messages_adapter(history, text) + [{"role": "assistant", "content": json.dumps(fr, ensure_ascii=False)}]
    ROWS.append({"rule_id": rule, "rule_ids": sorted(set([rule] + list(rules))), "category": cat, "kind": "understand", "messages": msgs, "question": text, "topic": fr["topic"], "ask_type": fr["ask_type"],
                 "jurisdiction": fr["jurisdiction"], "history_len": len(history), "history": [list(x) for x in history], "origin": attrs.pop("origin", "seed"), **attrs})


def add_answer(rule, rules, cat, question, facts, covers, answer, **attrs):
    msgs = PH.build_messages_adapter(question, facts) + [{"role": "assistant", "content": json.dumps({"covers": covers, "answer": answer if covers else ""}, ensure_ascii=False)}]
    ROWS.append({"rule_id": rule, "rule_ids": sorted(set([rule] + list(rules))), "category": cat, "kind": "answer", "messages": msgs, "question": question, "facts": facts, "covers": covers, "answer": answer if covers else "",
                 "history_len": 0, "origin": attrs.pop("origin", "verified_text"), **attrs})


def pick(seq):
    return seq[RNG.randrange(len(seq))]


KEY2ROW = {k: t for k, t in zip(FACT_KEYS, FACT_TEXTS)}


def ans_fact(sid):
    """The answering fact AS PRODUCTION WOULD SHOW IT: the served index row of the source's fact key when that row supports the target (every figure traces), otherwise the verified text itself."""
    s = SOURCES[sid]
    row = KEY2ROW.get(s["fact_key"])
    if row and len(row) < 900:
        ok, untraced = checker.trace_check(s["text"], [row])
        if ok:
            import v18_ground as _GND                                   # claim-level grounding (founder, 2026-12-12): the index row may be SHOWN only when it supports every sentence of the statement the reply is built from;
            if _GND.fact_grounds(s["text"], row, sentences):             # a thin or English-keyed row (q18_08765 'six months null') would let the reply carry claims the model was never shown, so the statement itself is shown
                return row, "index_row"
    return s["text"], "verified_text"


def distractors(sid, n=2):
    """Facts from OTHER sources (siblings of the same topic first): what retrieval would plausibly add."""
    me = SOURCES[sid]
    rows_same = [t for k, t in zip(FACT_KEYS, FACT_TEXTS) if FACT_TOPIC[k] == me["topic"] and k != me["fact_key"] and len(t) < 700 and not k.startswith("_")]
    rows_other = [t for k, t in zip(FACT_KEYS, FACT_TEXTS) if FACT_TOPIC[k] != me["topic"] and len(t) < 700 and not k.startswith("_")]
    out = RNG.sample(rows_same, min(len(rows_same), 1)) + RNG.sample(rows_other, 2)
    return out[:n]


REG = ["formal", "business_market", "rural"]


def reg_of(i):
    return REG[i % 3] if i % 5 else "business_market"


# ------------------------------------------------------------------ v2 helpers (advisor review 2026-12-05)
from chike import clarification as C  # noqa: E402
from chike.core_v2 import policy as POL, session as S  # noqa: E402

SW_TOPIC = {"sdl": "SDL", "paye": "PAYE", "nssf": "NSSF", "wcf": "WCF", "vat": "VAT", "efd": "EFD", "minimum_wage": "mshahara wa chini", "employment_terms": "masharti ya ajira",
            "company_registration": "usajili wa kampuni", "tax_administration": "utawala wa kodi", "income_tax": "kodi ya mapato", "withholding_tax": "zuio la kodi",
            "business_licence_levies": "leseni na ushuru wa halmashauri", "non_citizen_rules": "sheria kwa wasio raia", "osha": "OSHA", "trademarks_ip": "alama za biashara", "other": "jambo hilo"}
_ENGLISH_LABELS = re.compile(r"\b(employment|registration|income|withholding|licence|license|citizen|administration|levies|terms|rules|company|trademarks?)\b|[a-z]+_[a-z]+", re.I)

# polar seeds: the lead the TARGET must start with (spec AN08). Authored per seed, and must match the verified text.
SEEDS["card_005"][0] = ("Je, kuna punguzo la kibinafsi (personal relief) tofauti kwenye PAYE?", "threshold_count", "personal relief")
SEED_LEAD = {("card_002", 0): "Hapana.", ("card_003", 0): "Hapana.", ("card_005", 0): "Hapana.", ("card_005", 1): "Ndiyo.", ("card_021", 1): "Ndiyo.", ("st:vat_medicines", 0): "Hapana.",
             ("st:vat_medical_services", 0): "Hapana.", ("st:vat_professional_services", 0): "Ndiyo.", ("st:paye_base", 0): "Hapana."}


def seeds_of(sid):
    return [{"q": q, "ask": ask, "qual": qual, "lead": SEED_LEAD.get((sid, i)), "i": i} for i, (q, ask, qual) in enumerate(SEEDS.get(sid, []))]


def lcfirst(s):
    head = s.split(" ")[0]
    return s if (re.match(r"[A-Z]{2,}", head) or re.match(r"[A-Z]\.[A-Z]", head)) else s[:1].lower() + s[1:]


_SENT = re.compile(r"(?<=[.!?])\s+")
CUES = {"rate_amount": r"asilimia|TZS|%|kiwango", "deadline_when": r"ndani ya|ifikapo|tarehe|\bsiku\b|\blini\b|kabla ya|mwishoni|miezi", "who_pays": r"analipa|inalipwa na|haikatwi|hukatwa|mwajiri peke|halipi|sehemu ya mwajiri|sehemu ya mfanyakazi",
        "penalty": r"adhabu|faini|riba|kifungo", "threshold_count": r"wafanyakazi|angalau|kuanzia|kizingiti|\bsiku\b|miezi|TZS", "how_process": r"fomu|omba|wasilisha|kujisajili|IDRAS|usajili|ndani ya"}


# ABBREVIATIONS THAT END IN A FULL STOP (advisor 2026-12-08): "fomu Na. 128" was split at "Na.", so 15 rows taught "kwa fomu Na." with no number. A piece that ends in one of these is re-joined to the next piece
# when the next piece starts with a digit or a lowercase letter (a number or a continuation), never when a capital follows (then the abbreviation really did end the sentence, as in "..., n.k. Kodi ...").
_ABBREV_END = re.compile(r"(?:(?<![A-Za-z])(?:Na|No|Nr|Kif|Cap|Bw|Bi|Dkt|Prof|Mb|Sh|Tsh|Kifungu|Vifungu|Fungu)|(?<![A-Za-z])k\.m|(?<![A-Za-z])n\.k|(?<![A-Za-z])k\.v)\.$", re.I)


def sentences(text):
    out = []
    for x in _SENT.split(text.strip()):
        if not x:
            continue
        if out and _ABBREV_END.search(out[-1]) and (x[0].isdigit() or x[0].islower()):
            out[-1] = out[-1] + " " + x
        else:
            out.append(x)
    return out


def _specific_words(question, headline, sent):
    """Words of the QUESTION that appear in `sent` but not in the headline: the question is asking about that later part specifically (the listed-company 25%, the penalty clause, ...)."""
    stop = {"kiasi", "ngapi", "nini", "lini", "kwa", "ya", "na", "ni", "je", "kuhusu", "naomba", "kujua", "nina", "yangu", "wangu", "hapa", "hiyo", "huo", "kila", "pia", "tena", "ipi", "gani"}
    qw = {w for w in re.findall(r"[a-zA-Z0-9]{3,}", question.lower()) if w not in stop}
    hw = set(re.findall(r"[a-zA-Z0-9]{3,}", headline.lower()))
    sw = set(re.findall(r"[a-zA-Z0-9]{3,}", sent.lower()))
    return {w for w in qw if w in sw and w not in hw}


# A sentence that cannot stand alone ("Wengine wanatoa ...", "Hiyo inalipwa ...", "Pia ..."): a variant never STARTS from one (founder 2026-12-08, q17_07191). `_self_contained` prepends the sentence it depends on.
DEPENDENT_OPENER = re.compile(r"^(?:Wengine|Hiyo|Hizo|Huyo|Hao|Hiki|Hii|Huu|Hivyo|Pia|Vilevile|Kadhalika|Lakini|Ila|Hata hivyo|Kwa hiyo|Aidha|Zaidi ya hayo|Tena|Mbali na hayo)\b", re.I)


def _self_contained(sents, out):
    """`out` is a list of sentences of `sents` in order. If it starts with a dependent sentence, the sentence before it is put in front (verbatim), repeatedly."""
    out = list(out)
    while out and DEPENDENT_OPENER.search(out[0]) and sents.index(out[0]) > 0:
        out.insert(0, sents[sents.index(out[0]) - 1])
    return " ".join(out)


# The first sentence of a statement that already carries its own yes/no verdict. A lead (Ndiyo./Hapana.) is never added in front of it (founder 2026-12-08).
SELF_LEADING = re.compile(r"^(?:Si|Sio|Siyo|Hapana|Ndiyo)\b")


# Words that name the SUBJECT of almost every question here, or are question furniture: they never signal a qualifier (a type of person, a sector, an event). Shared by `qualifier_sentence` and the audit rule A10.
QUESTION_GENERIC = {"anahitaji", "anatakiwa", "kusajili", "nijisajili", "kujisajili", "lazima", "mwenye", "mwenyewe", "inalipwa", "analipa", "inakatwa", "hukatwa", "mshahara", "mishahara", "mfanyakazi", "wafanyakazi", "mwajiri", "waajiri", "kampuni",
                    "biashara", "kiasi", "ngapi", "inahusu", "nahitaji", "naomba", "kujua", "nilipe", "nitoe", "tarehe", "muda", "mauzo", "kodi", "ushuru", "sheria", "kuhusu", "swali", "ninaweza", "unaweza", "inaweza", "hapana", "ndiyo", "kuanzia", "baada",
                    "katika", "kwenye", "wakati", "pamoja", "kabla", "ndani", "mwaka", "mwezi", "kila", "yangu", "wangu", "zaidi"}


def _words6(text):
    return {w for w in re.findall(r"[a-zA-Z]{6,}", str(text).lower())}


def qualifier_sentence(question, sents):
    """The LATER sentence of a statement that carries a qualifier of the question (a type of person, a sector, an event: 'mwenye leseni', 'mkaazi', 'watoto zaidi ya mmoja') which the headline does not. None when the question names nothing only a later sentence holds.
    v18 round 2 (founder, 2026-12-10, row q18_01775: 'Mhandisi mwenye leseni anahitaji kusajili VAT?' was answered with the threshold headline while the professional-services sentence was in the facts)."""
    if not question or len(sents) < 2:
        return None
    qw = _words6(question) - QUESTION_GENERIC
    head = _words6(sents[0])
    best, bn = None, 0
    for x in sents[1:]:
        n = len((qw & _words6(x)) - head)
        if n > bn:
            best, bn = x, n
    return best


# Round 3 (founder, 2026-12-12, row q18_03046): the registry detector `multipart.looks_multipart` only NOMINATES for adjudication and misses "... na hali ikoje kwa kampuni zisizoorodheshwa?": this adds the contrast part (a negative relative
# form: zisizo-, wasio-, asiye-) and the "hali ikoje" tail. It is used ONLY to decide that a reply keeps both sentences; it never changes the adjudication registry.
_EXTRA_PART = re.compile(r"\bhali\s+ikoje\b|\bikoje\b|\b[a-z]{0,3}si(?:zo|yo|o|ye)[a-z]{4,}", re.I)


def _multipart(question):
    import multipart as MP
    return bool(MP.looks_multipart(question) or _EXTRA_PART.search(question or ""))


# A question qualifier that NO fact states: the reply must say so with S1 (founder, 2026-12-12, row q18_07498: "anastaafu mapema" answered with the pensionable age 60 and no word on early retirement).
# (regex on the question, regex a fact must match to COVER it, the S1 phrase). Closed and extended only by the founder's rule; the audit rule A10 limb (c) enforces it.
QUAL_UNCOVERED = [(re.compile(r"sta+fu\w*\s+mapema|mapema\s+(?:kuliko|kustaafu)|kustaafu\s+mapema", re.I), re.compile(r"mapema|kabla ya umri|miaka 55", re.I), "kustaafu mapema"),
                  # TMDA (founder, 2026-12-12, overruling the import-permit adjudication): the statement gives only the authority's NAME. A question about its permits, registration or inspection is answered with the name and S1.
                  # Each pattern needs a medicines / medical-devices word, so no other topic's "usajili" or "kibali" can trigger it.
                  (re.compile(r"(?is)^(?=.*\b(?:dawa|vifaa\s+tiba|vifaa\s+vya\s+(?:hospitali|tiba)|zana\s+za\s+hospitali|tfda|tmda)\b)(?=.*\b(?:kibali|vibali|permit)\b)"), re.compile(r"(?i)\bkibali|\bvibali|\bpermit"), "vibali vya kuingiza dawa", ("ap:tmda_replaces_tfda",)),
                  (re.compile(r"(?is)^(?=.*\b(?:dawa|vifaa\s+tiba|vifaa\s+vya\s+(?:hospitali|tiba)|zana\s+za\s+hospitali|tfda|tmda)\b)(?!.*\b(?:kibali|vibali|permit)\b)(?=.*\b(?:usajili|kusajili|nisajili|sajili|nikasajili|kusajiliwa|register)\b)"),
                   re.compile(r"(?i)(?:usajili|kusajili|sajili)[^.]{0,40}(?:dawa|vifaa tiba)"), "usajili wa dawa na vifaa tiba", ("ap:tmda_replaces_tfda",)),
                  (re.compile(r"(?is)^(?=.*\b(?:dawa|vifaa\s+tiba|tfda|tmda)\b)(?!.*\b(?:kibali|vibali|permit|usajili|kusajili|nisajili|sajili)\b)(?=.*\b(?:ukaguzi|kukagua|inakagua|wanakagua|hukagua|inspection|inspekta)\b)"), re.compile(r"(?i)ukaguzi|inspection"), "ukaguzi wa dawa na vifaa tiba", ("ap:tmda_replaces_tfda",))]


def qual_entries(sid=None):
    """(question regex, covered regex, S1 phrase) of the entries that apply to this source: an entry with a 4th element (a tuple of source ids) applies to those sources ONLY (the TMDA entries; the founder's 'kustaafu mapema' one is global)."""
    return [e[:3] for e in QUAL_UNCOVERED if len(e) < 4 or (sid is not None and sid in e[3])]


def uncovered_qualifier(question, facts_text, sid=None):
    """The S1 phrase for a qualifier of the question that the facts do not carry, else None."""
    for qrx, covered, phrase in qual_entries(sid):
        if qrx.search(question or "") and not covered.search(facts_text or ""):
            return phrase
    return None


def tailor(text, ask, polar=False, question=None):
    """THE TARGET ANSWERS THE ASK (advisor 1): the sentence(s) of the verified text that answer the question's ask_type, verbatim. A polar question gets the first (core) sentence after its Ndiyo/Hapana lead
    ask ('other') or a text with no cue match gets the whole statement. Every sentence is a sentence of the verified text, so traceability is unchanged.

    HEADLINE RULE (advisor 2026-12-08, corporate_tax_rate: 89 rows answered a general "kodi ya kampuni ni asilimia ngapi" with ONLY the listed-company 25% sentence): a variant NEVER drops the headline
    (first) sentence when the headline itself answers the ask, unless the QUESTION names something only the later sentence holds (`_specific_words`, e.g. DSE, orodheshwa)."""
    sents = sentences(text)
    if len(sents) <= 1:
        return text
    rx = CUES.get(ask)
    if polar:
        # A statement whose first sentence already answers yes/no ("Si kila biashara.", "Hapana ...") must not get a second Ndiyo/Hapana in front of it: that produced "Ndiyo. Si kila biashara." (founder 2026-12-08, sample
        # row q17_17439, 12 rows). The caller sees the lead is not wanted (`SELF_LEADING`) and gets the FULL statement instead.
        if SELF_LEADING.search(sents[0]):
            return text
        qs = qualifier_sentence(question, sents)
        if qs:                                                           # v18: a polar question that names a qualifier is answered from the sentence that holds it, never from the headline by default
            if question and _multipart(question):                        # round 3 (founder, row q18_03046): a qualifier part AND a general part: the reply carries BOTH sentences
                return _self_contained(sents, [sents[0], qs] if qs is not sents[0] else [sents[0]])
            return _self_contained(sents, [qs])
        out = [sents[0]]
        if rx and not re.search(r"\d", sents[0]):                       # the figure rule, for a yes/no that opens on the first sentence (the OSHA "20 employees" representative)
            extra = [x for x in sents[1:] if re.search(r"\d", x) and re.search(rx, x, re.I)]
            if extra:
                out = [sents[0], extra[0]]
        return _self_contained(sents, out)
    if not rx:
        return text
    scores = [len(re.findall(rx, x, re.I)) for x in sents]
    if max(scores) == 0:
        return text
    i = scores.index(max(scores))
    if i > 0 and ((scores[0] > 0 and not (question and _specific_words(question, sents[0], sents[i]))) or (question and _multipart(question))):      # round 3: a multi-part question never loses the headline to the qualifier sentence
        return _self_contained(sents, [sents[0], sents[i]])
    out = [sents[i]]
    if len(sents[i]) < 55 and i + 1 < len(sents):
        out.append(sents[i + 1])
    # FIGURE RULE (founder 2026-12-08, q17_05909): a variant must keep every figure the question could be asking for. If the kept sentence(s) carry no figure and another sentence that answers the same ask does,
    # that sentence is kept too (the VAT withholding certificate question asking "siku ngapi" got the sentence without the 10 days).
    if not re.search(r"\d", " ".join(out)):
        extra = [x for x in sents if x not in out and re.search(r"\d", x) and re.search(rx, x, re.I)]
        if extra:
            out = [x for x in sents if x in out or x == extra[0]]
    return _self_contained(sents, out)


def target_for(sid, ask, lead=None, question=None):
    t = tailor(SOURCES[sid]["text"], ask, polar=bool(lead), question=question)
    if lead and SELF_LEADING.search(t):                       # the statement leads with its own verdict: the answer is the statement, with no second lead
        return t
    return (lead + " " + t) if lead else t


def effective_lead(lead, answer):
    """The lead the ANSWER actually carries (None when `target_for` dropped it), so a row's `polar_lead` field never claims a lead the answer does not have."""
    return lead if (lead and answer.startswith(lead + " ")) else None


# engine needs (what production's engines actually take): compute_sdl(gross_monthly_payroll, employee_count); sdl_applies(employee_count); compute_paye(monthly_salary); compute_nssf(gross payroll); compute_wcf(gross payroll)
def missing_for(topic, task, slots):
    have = {k for k, v in slots.items() if v is not None}
    if topic == "sdl" and task == "applicability":
        need = ["employee_count"]
    elif topic == "sdl" and task == "compute":
        need = ["payroll_total", "employee_count"]
    elif topic == "paye" and task in ("compute", "applicability"):
        need = ["salary_one_employee"]
    elif topic in ("nssf", "wcf") and task == "compute":
        return [] if have & {"salary_one_employee", "payroll_total"} else ["payroll_total"]
    else:
        return []
    return [k for k in need if k not in have]


PROD_ASSIST = {F.ANSWER_PLACEHOLDER, C.applicability_clarification("sdl"), C.PAYE_SALARY_ASK, C.PAYE_PER_EMPLOYEE, C.V2_NOT_UNDERSTOOD, C.V2_TOPIC_CLARIFY, C.V2_PRIVACY, C.V2_REPAIR} | set(C.V2_SMALLTALK.values())
for _t in ("nssf", "paye", "sdl", "wcf"):
    _m = POL.menu_decision(f"na {_t.upper()} je?", has_context=False)
    if _m:
        PROD_ASSIST.add(_m["reply"])

_REAL_BAD = [re.compile(p, re.I) for p in (r"\bbei ya (?:SDL|PAYE|NSSF|WCF|VAT|EFD|TIN|OSHA)\b", r"\b(?:TIN|OSHA|COSOTA|BRELA|EFD)\b[^?]{0,30} ni asilimia ngapi", r"nalipa kiasi gani kwa (?:TIN|OSHA|EFD|BRELA|COSOTA)",
                                      r"ninasimamia kampuni ya mtu, nina", r"\b(?:TIN|EFD|OSHA|BRELA)\b[^?]{0,25}inakatwa", r"mimi mwajiri ndiye nalipa (?:TIN|EFD|OSHA|BRELA)")]


def realism_reject(q):
    """A question a real person would not ask (advisor 11): price of a levy, a rate for an ID number, an owner who is also 'managing someone else's company', a deduction on a registration. Counted and reported."""
    return any(p.search(q) for p in _REAL_BAD)


ASK_TOPICS = {
    "rate_amount": {"sdl", "paye", "nssf", "wcf", "vat", "minimum_wage", "income_tax", "withholding_tax", "business_licence_levies", "company_registration", "trademarks_ip", "employment_terms"},
    "deadline_when": {"sdl", "paye", "nssf", "wcf", "vat", "income_tax", "withholding_tax", "tax_administration", "company_registration", "business_licence_levies", "osha", "trademarks_ip"},
    "who_pays": {"sdl", "paye", "nssf", "wcf", "vat", "withholding_tax", "income_tax"},
    "penalty": {"sdl", "paye", "nssf", "wcf", "vat", "efd", "income_tax", "withholding_tax", "tax_administration", "company_registration", "business_licence_levies", "non_citizen_rules", "osha"},
    "threshold_count": {"sdl", "nssf", "wcf", "vat", "employment_terms", "company_registration", "non_citizen_rules", "osha", "income_tax", "withholding_tax", "business_licence_levies"},
    "how_process": {"tax_administration", "company_registration", "business_licence_levies", "non_citizen_rules", "osha", "trademarks_ip", "efd", "vat", "nssf", "wcf", "sdl"},
    "other": set(L.SUBJECTS),
}
DEDUCT = {"paye", "nssf"}
DOCS = {"tax_administration", "business_licence_levies", "non_citizen_rules", "efd", "osha", "trademarks_ip", "company_registration"}
LEVY = {"sdl", "nssf", "wcf", "vat", "paye", "withholding_tax", "income_tax", "business_licence_levies"}
COMPANYLIKE = ["kampuni ya ujenzi", "kiwanda kidogo", "hoteli ndogo", "ofisi ya ushauri", "shule binafsi", "kliniki", "NGO", "karakana"]
SALES = ["duka la rejareja", "saluni", "mgahawa", "duka la mtandaoni", "hoteli ndogo", "karakana", "kiwanda kidogo", "ofisi ya ushauri", "bodaboda"]
INTROS = ["Nina {c}.", "Mimi ni mhasibu wa {c}.", "Nimeajiriwa kwenye {c}.", "Ninaanza {c}.", "Ninasimamia {c}."]


def compat(topic, ask, tpl):
    if topic not in ASK_TOPICS.get(ask, set()):
        return False
    if "inakatwa" in tpl and topic not in DEDUCT:
        return False
    if "nalipa kiasi gani" in tpl and topic not in LEVY:
        return False
    if any(w in tpl for w in ("kupata", "hatua za", "naomba {S} wapi", "apply for", "nianze vipi")) and topic not in DOCS:
        return False
    return True


def ctx_for(topic):
    pool = COMPANYLIKE if topic in ("company_registration", "trademarks_ip") else SALES if topic in ("vat", "efd") else L.BUSINESS
    return pick(pool)


def intro(topic):
    return pick(INTROS).format(c=ctx_for(topic))


# ------------------------------------------------------------------ generators
def g_seed_frames():
    """C01 + C03: every seed question clean, in a natural introduction, and with every noise kind."""
    for sid in SEEDS:
        if sid not in SOURCES:
            continue
        s = SOURCES[sid]
        for sd in seeds_of(sid):
            q, ask, qual, qi = sd["q"], sd["ask"], sd["qual"], sd["i"]
            card_id = sid if sid.startswith("card_") else "none"
            base = frame(s["topic"], ask, qualifier=qual, card_id=card_id)
            rules = ["U01", "U02"] + (["U03"] if qual != "none" else []) + (["U11"] if card_id != "none" else [])
            prim = (["U03"] if qual != "none" else []) + (["U11"] if card_id != "none" else [])
            add_understand((prim or ["U01"])[0], rules, "C01", [], q, base, surface="clean", register=reg_of(qi), source=sid, template="seed:" + sid + ":" + str(qi), length="sentence")
            add_understand(prim[1] if len(prim) > 1 else "U02", rules, "C01", [], q.lower().rstrip("?"), base, surface="clean", register="business_market", source=sid, template="seed:" + sid + ":" + str(qi) + ":lc", length="sentence")
            for ni, nk in enumerate(NOISES):
                add_understand("U08", ["U01", "U02"], "C03", [], noise(q, nk, RNG), base, surface=nk, register=reg_of(ni), source=sid, template="seed:" + sid + ":" + str(qi) + ":" + nk, length="sentence")
            add_understand("U01", ["U02"], "C01", [], f"{intro(s['topic'])} {q}", base, surface="long", register="business_market", source=sid, template="seed:ctx:" + sid + ":" + str(qi), length="long")


def g_generic_asks():
    """U01/U02 across the 17 topics x 7 ask types x subjects, ONLY for realistic (topic, ask, template) combinations (advisor 11)."""
    for topic, subs in L.SUBJECTS.items():
        for ask, tpls in L.ASK.items():
            for ti, tpl in enumerate(tpls):
                if not compat(topic, ask, tpl):
                    continue
                sub = subs[(ti + len(ask)) % len(subs)]
                add_understand("U01" if ti % 2 else "U02", [], "C01", [], tpl.format(S=sub), frame(topic, ask), surface="clean", register=reg_of(ti), template=f"gen:{topic}:{ask}:{ti}", length="sentence")


def g_numbers():
    """C02: U05 forms / negatives / ranges, U06, U07. Slots follow what the engine needs; vague messages carry no ask (advisor 4)."""
    for i, (txt, val) in enumerate(L.NUMBER_FORMS):
        for topic, ask, tpl, slot in [("paye", "rate_amount", "Mshahara wa mfanyakazi wangu ni {N}, PAYE ni ngapi?", "salary_one_employee"), ("nssf", "rate_amount", "Nina mfanyakazi analipwa {N}, NSSF yake ni kiasi gani?", "salary_one_employee"),
                                      ("wcf", "rate_amount", "Mishahara yote ya kampuni ni {N} kwa mwezi, WCF ni ngapi?", "payroll_total"), ("vat", "threshold_count", "Mauzo yangu ya mwaka ni {N}, nisajili VAT?", "amount")]:
            task = "applicability" if topic == "vat" else "compute"
            add_understand("U05", ["U06"], "C02", [], tpl.format(N=txt), frame(topic, ask, task=task, slots={slot: val}, numbers_raw=[txt]), surface="clean", register=reg_of(i), number_form=txt, template=f"num:{topic}", length="sentence")
    for i, (txt, val) in enumerate(L.HEADCOUNT_FORMS):
        for tpl in ["Nina wafanyakazi {N}, SDL inanihusu?", "Tuko {N} kazini, nilipe SDL?", "Kampuni yangu ina watu {N}, SDL ni lazima?"]:
            add_understand("U05", ["U06"], "C02", [], tpl.format(N=txt), frame("sdl", "threshold_count", task="applicability", slots={"employee_count": val}, numbers_raw=[txt]), surface="clean", number_form=txt, template="num:sdl:" + tpl[:12], length="sentence")
    for j, na in enumerate(L.NOT_AMOUNTS):
        for topic, lead in [("tax_administration", "Naomba msaada wa TIN,"), ("paye", "Kuhusu PAYE,"), ("sdl", "Swali la SDL:"), ("vat", "VAT ya biashara yangu,")]:
            q = f"{lead} {na}. Naomba mwongozo."
            add_understand("U05", ["U06"], "C02", [], q, frame(topic, "other", task="other", conf="low", numbers_raw=[]), surface="negative_number", register=reg_of(j), number_form="negative:" + na.split()[0], template="num:neg", length="sentence")
    for rg in L.RANGES:
        for tpl in ["Nina wafanyakazi {R}, SDL inanihusu?", "Wafanyakazi wangu ni {R}, nilipe SDL?"]:
            add_understand("U05", ["U06", "U09"], "C02", [], tpl.format(R=rg), frame("sdl", "threshold_count", task="applicability", conf="medium", numbers_raw=[rg]), surface="range", number_form="range", template="num:range", length="sentence")
    for d in ["tarehe 7 Machi", "Julai mosi", "mwezi uliopita", "mwaka jana", "tarehe 15", "mwisho wa Juni", "wiki iliyopita", "Januari 2026"]:
        for topic, ask, tpl in [("paye", "deadline_when", "Nilichelewa kulipa PAYE ya {D}, nini kinafuata?"), ("nssf", "penalty", "Michango ya NSSF ya {D} sijalipa, adhabu ni nini?"), ("tax_administration", "deadline_when", "Nilianza biashara {D}, naomba TIN lini?"), ("vat", "deadline_when", "Return ya VAT ya {D} niiwasilishe lini?")]:
            add_understand("U07", [], "C02", [], tpl.format(D=d), frame(topic, ask, dates_raw=[d]), surface="clean", template="date:" + topic, length="sentence")
    for topic, ask, tpl, slot in [("paye", "rate_amount", "Mshahara wangu ni {N}", "salary_one_employee"), ("wcf", "rate_amount", "Mishahara ya wote ni {N} kwa mwezi, WCF ni ngapi?", "payroll_total"), ("sdl", "threshold_count", "Wafanyakazi {N} tu", "employee_count")]:
        for txt, val in (L.NUMBER_FORMS[:7] if slot != "employee_count" else L.HEADCOUNT_FORMS[:7]):
            task = "applicability" if topic == "sdl" else "compute" if topic == "paye" else "compute"
            add_understand("U06", ["U05"], "C02", [], tpl.format(N=txt), frame(topic, ask, task=task, slots={slot: val}, numbers_raw=[txt], conf="medium" if topic == "sdl" else "high"), surface="clean", number_form=txt, template="what:" + slot, length="sentence")


def g_fragments_followups():
    """C03/C04. Memory is built with production's strings only: the answered-turn placeholder (what production stores, pipeline.finish) and the real clarification / menu / smalltalk strings."""
    for i, frag in enumerate(["6", "14", "ngapi?", "je?", "10", "kumi", "na?", "hiyo je", "sawa 12", "laki 4", "ngapi", "?", "45", "nane", "mia"]):
        add_understand("U09", [], "C03", [], frag, frame("other", "other", conf="low"), surface="fragment", register="business_market", template="frag:" + str(i), turn_pos="first", length="1-3 words")
    ask_sdl = C.applicability_clarification("sdl")
    PH_ = F.ANSWER_PLACEHOLDER
    for txt, val in L.HEADCOUNT_FORMS:
        for q in ["Je, SDL inanihusu biashara yangu?", "Naomba kujua kama nalipa SDL"]:
            add_understand("CV02", ["U09"], "C04", [("user", q), ("assistant", ask_sdl)], txt, frame("sdl", "threshold_count", task="applicability", fu=True, slots={"employee_count": val}, numbers_raw=[txt]), surface="pending_slot", turn_pos="pending_answer", template="pending:sdl", length="1-3 words")
        if val != 4:
            h = [("user", "Nina wafanyakazi 4, SDL inanihusu?"), ("assistant", PH_)]
            add_understand("CV03", ["CV01"], "C04", h, f"hapana, nina {txt}", frame("sdl", "threshold_count", task="applicability", fu=True, corr=True, slots={"employee_count": val}, numbers_raw=[txt]), surface="correction", turn_pos="correction", template="corr:sdl", length="sentence")
            add_understand("CV01", [], "C04", h, f"na kama ni {txt}?", frame("sdl", "threshold_count", task="applicability", fu=True, slots={"employee_count": val}, numbers_raw=[txt]), surface="followup", turn_pos="follow_up", template="fu:sdl", length="sentence")
        add_understand("U09", ["CV04"], "C03", [("user", "SDL ni asilimia ngapi?"), ("assistant", PH_)], txt, frame("sdl", "threshold_count", fu=True, conf="low", numbers_raw=[txt]), surface="bare_number_after_answer", turn_pos="after_answer", template="bare_after_answer", length="1-3 words")
    for txt, val in L.NUMBER_FORMS:
        h = [("user", "PAYE ya mshahara wa 900000 ni ngapi?"), ("assistant", PH_)]
        if val != 900000:                                              # a correction to the SAME value is a no-op (advisor 12)
            add_understand("CV03", ["CV01"], "C04", h, f"sorry nimekosea, ni {txt}", frame("paye", "rate_amount", task="compute", fu=True, corr=True, slots={"salary_one_employee": val}, numbers_raw=[txt]), surface="correction", turn_pos="correction", template="corr:paye", length="sentence")
        add_understand("CV01", ["CV02"], "C04", h, f"vipi ukiwa {txt}?", frame("paye", "rate_amount", task="compute", fu=True, slots={"salary_one_employee": val}, numbers_raw=[txt]), surface="followup", turn_pos="follow_up", template="fu:paye", length="sentence")
    for a, b in [("nssf", "paye"), ("paye", "nssf"), ("sdl", "wcf"), ("wcf", "sdl"), ("vat", "efd"), ("efd", "vat"), ("nssf", "wcf"), ("paye", "sdl")]:
        for pat in ["na ya {B} je?", "vipi kuhusu {B}?", "na {B} ni ipi?", "ile ya {B}?"]:
            h = [("user", f"{L.SUBJECTS[a][0]} ni asilimia ngapi?"), ("assistant", PH_)]
            add_understand("CV04", ["CV01"], "C04", h, pat.format(B=L.SUBJECTS[b][0]), frame(b, "rate_amount", fu=True), surface="topic_switch", turn_pos="follow_up", template="switch", length="1-3 words")
    for q in ["vipi kuhusu hiyo?", "na hiyo je?", "kwa nini?", "eleza zaidi", "endelea", "zaidi", "niambie tena", "hiyo ni sahihi?"]:
        add_understand("CV04", ["U09"], "C04", [], q, frame("other", "other", fu=True, conf="low"), surface="followup_no_context", turn_pos="first", template="fu:nocontext", length="1-3 words")
        for a in ["sdl", "paye", "nssf", "wcf", "vat"]:
            h = [("user", f"{L.SUBJECTS[a][0]} ni asilimia ngapi?"), ("assistant", PH_)]
            add_understand("CV07" if q in ("eleza zaidi", "endelea", "zaidi") else "CV01", ["CV01"], "C04", h, q, frame(a, "other", fu=True), surface="followup", turn_pos="follow_up", template="fu:" + q, length="1-3 words")
    for q, ask, topic in [("SDL ni asilimia ngapi?", "rate_amount", "sdl"), ("PAYE inalipwa lini?", "deadline_when", "paye")]:
        h = [("user", q), ("assistant", PH_)]
        for var in [q, q.lower(), "tena: " + q, "naomba kurudia, " + q]:
            add_understand("CV06", [], "C04", h, var, frame(topic, ask, fu=True), surface="repeat", turn_pos="follow_up", template="repeat", length="sentence")
    for t1, t2 in [("nssf", "sdl"), ("paye", "wcf"), ("vat", "efd"), ("sdl", "paye")]:
        h = [("user", f"{L.SUBJECTS[t1][0]}?"), ("assistant", C.V2_TOPIC_CLARIFY), ("user", f"{L.SUBJECTS[t2][0]}?"), ("assistant", C.V2_TOPIC_CLARIFY)]
        for q in ["sijui", "yoyote", "?", "hiyo"]:
            add_understand("CV11", ["U09"], "C04", h, q, frame("other", "other", fu=True, conf="low"), surface="after_two_misses", turn_pos="after_two_clarifications", template="miss2", length="1-3 words")
    for a in ["sdl", "paye", "nssf"]:
        h = [("user", "habari"), ("assistant", C.V2_SMALLTALK["greeting"]), ("user", f"kiwango cha {L.SUBJECTS[a][0]} ni kipi?"), ("assistant", PH_)]
        add_understand("TN03", ["CV01"], "C04", h, "asante, na adhabu ya kuchelewa je?", frame(a, "penalty", fu=True), surface="followup", turn_pos="follow_up", template="tn03:" + a, length="sentence")


def nonpolar_q(sid):
    for sd in seeds_of(sid):
        if not sd["lead"]:
            return sd
    return seeds_of(sid)[0]


def _s1(part):
    """The founder-approved S1 (docs/answer_rule_strings.json, pinned; 2026-12-07) naming the part with no information. Replaces the retired 'Sina taarifa ya sehemu ya pili ...' wording."""
    import gen_floors_step3 as G3
    return G3.fill("S1", part)


def g_multipart():
    pairs = [("card_001", "card_003"), ("card_006", "card_010"), ("card_014", "card_017"), ("card_020", "card_022"), ("card_002", "card_001"), ("card_009", "card_010"), ("card_011", "card_012"), ("card_021", "card_022")]
    for a, b in pairs:
        sa, sb = nonpolar_q(a), nonpolar_q(b)
        qa, qb = sa["q"], sb["q"]
        topic = SOURCES[a]["topic"]
        for join in [" na pia ", ", ", " halafu "]:
            q = qa.rstrip("?") + join + lcfirst(qb)
            fr = frame(topic, sa["ask"], multi_part=True, parts=[qa, qb], multi=[SOURCES[a]["topic"], SOURCES[b]["topic"]] if SOURCES[a]["topic"] != SOURCES[b]["topic"] else ())
            add_understand("U10", ["CV05"], "C05", [], q, fr, surface="multi_part", template=f"mp:{a}:{b}:{join.strip()}", length="long")
            ans = target_for(a, sa["ask"]) + " " + target_for(b, sb["ask"])
            add_answer("CV05", ["U10"], "C05", q, [ans_fact(a)[0], ans_fact(b)[0]], True, ans, template=f"mp_ans:{a}:{b}:{join.strip()}", source=a + "+" + b)
            add_answer("H03", ["CV05", "H01"], "C05", q, [ans_fact(a)[0], pick(distractors(a, 1))], True, target_for(a, sa["ask"]) + " " + _s1(SW_TOPIC[SOURCES[b]['topic']]),
                       template=f"partial:{a}:{b}:{join.strip()}", source=a, origin="template_authored")
            _pt = SR.partial_twin(sys.modules[__name__], b, sb["ask"], a, sa["ask"], qb)          # the REVERSE partial (founder 2026-12-08): the same question, facts of part b only, S1 for part a
            if _pt:
                add_answer("H03", ["CV05", "H01"], "C05", q, [ans_fact(b)[0], pick(distractors(b, 1))], True, _pt[0], template=f"partial_rev:{a}:{b}:{join.strip()}", source=b, origin="template_authored")


def g_routing():
    for topic, tpl, slot, task in [("sdl", "Nina wafanyakazi {N}, nilipe SDL kiasi gani kwa mwezi?", "employee_count", "compute"), ("paye", "Mshahara wa mfanyakazi ni {N}, PAYE ni kiasi gani?", "salary_one_employee", "compute"),
                                    ("nssf", "Mfanyakazi analipwa {N}, NSSF ya mwajiri ni ngapi?", "salary_one_employee", "compute"), ("wcf", "Mshahara wa jumla wa kampuni ni {N}, WCF ni ngapi?", "payroll_total", "compute")]:
        forms = L.HEADCOUNT_FORMS if slot == "employee_count" else L.NUMBER_FORMS
        for txt, val in forms:
            add_understand("RT02" if len(txt) % 2 else "RT01", ["U05", "RT01", "RT02"], "C06", [], tpl.format(N=txt), frame(topic, "rate_amount", task=task, slots={slot: val}, numbers_raw=[txt]), surface="clean", number_form=txt, template="route:" + topic, length="sentence")
    for (hc, hv), (pay, pv) in zip(L.HEADCOUNT_FORMS[:8], L.NUMBER_FORMS[:8]):                # SDL compute with BOTH figures: nothing missing
        add_understand("RT01", ["U05", "U06"], "C06", [], f"Nina wafanyakazi {hc}, mishahara yote ni {pay}, SDL ni kiasi gani?", frame("sdl", "rate_amount", task="compute", slots={"employee_count": hv, "payroll_total": pv}, numbers_raw=[hc, pay]), surface="clean", number_form=pay, template="route:sdl:both", length="sentence")
    for topic, q in [("sdl", "Je, nalipa SDL?"), ("sdl", "SDL inanihusu mimi?"), ("paye", "PAYE yangu ni ngapi?"), ("paye", "Nilipe PAYE kiasi gani kwa mfanyakazi?"), ("sdl", "Nahitaji kujua nalipa SDL kiasi gani"), ("paye", "Naomba kukokotoa kodi ya mshahara")]:
        for pre in ["", "habari, ", "samahani, ", "boss, "]:
            add_understand("RT03", ["RT01"], "C06", [], (pre + lcfirst(q)) if pre else q, frame(topic, "threshold_count" if topic == "sdl" and "kiasi" not in q else "rate_amount", task="applicability" if topic == "sdl" and "kiasi" not in q else "compute"), surface="clean", template="ask1:" + topic, length="sentence")
    cases = [("paye", "Tarehe ya mwisho ya kulipa PAYE ni ipi?", "deadline_when"), ("sdl", "SDL inalipwa kwa kupitia wapi?", "how_process"), ("nssf", "Adhabu ya NSSF ni ipi?", "penalty"), ("wcf", "WCF ni asilimia ngapi?", "rate_amount"),
             ("sdl", "Nani analipa SDL?", "who_pays"), ("paye", "PAYE ina mabano mangapi?", "other")]
    for topic, q, ask in cases:
        for pre in ["", "naomba kujua: ", "swali: ", "kwa mfano, "]:
            add_understand("RT04", ["RT02"], "C06", [], pre + q if pre else q, frame(topic, ask), surface="clean", template="complete:" + topic + ":" + ask, length="sentence")
    for sid in [s for s in SOURCES if s.startswith("st:")][:20]:
        for sd in seeds_of(sid)[:1]:
            for k in range(4):
                add_understand("RT06", ["RT02"], "C06", [], noise(sd["q"], NOISES[k], RNG) if k else sd["q"], frame(SOURCES[sid]["topic"], sd["ask"], qualifier=sd["qual"]), surface="clean" if not k else NOISES[k], template="stmt:" + sid, source=sid, length="sentence")
    for tp in ["nssf", "paye", "sdl", "wcf"]:
        for pat in ["na {X} je?", "vipi kuhusu {X}?", "{X}?", "je, {X}?", "na vipi {X}?", "{X} pia?"]:
            add_understand("CV09" if len(pat) % 2 else "RT05", ["CV09", "RT05"], "C03", [], pat.format(X=L.SUBJECTS[tp][0]), frame(tp, "other", conf="medium"), surface="short", turn_pos="first", template="menu:" + pat, length="1-3 words")
    for tp, opener in [("nssf", "na NSSF je?"), ("paye", "vipi kuhusu PAYE?"), ("sdl", "na SDL je?"), ("wcf", "na WCF je?")]:
        menu = POL.menu_decision(opener, has_context=False)
        h = [("user", opener), ("assistant", menu["reply"])]
        for d, ask in enumerate(["rate_amount", "deadline_when", "penalty"], 1):
            add_understand("CV10", ["RT05"], "C13", h, str(d), frame(tp, ask, fu=True), surface="menu_reply", turn_pos="after_menu", template=f"menu_reply:{tp}:{d}", length="1-3 words")


def g_answers():
    """C07-C10: answers TAILORED to the ask from verified text; polar seeds lead with Ndiyo/Hapana; distractors are served index rows."""
    for sid in [s for s in SEEDS if s in SOURCES]:
        s = SOURCES[sid]
        fct, ffmt = ans_fact(sid)
        for sd in seeds_of(sid):
            q, ask, qual, qi, lead = sd["q"], sd["ask"], sd["qual"], sd["i"], sd["lead"]
            ans = target_for(sid, ask, lead)
            variants = [q, noise(q, "typo", RNG), noise(q, "lower", RNG), noise(q, "opener", RNG)]
            for vi, vq in enumerate(variants):
                facts = [fct] if vi == 0 else [pick(distractors(sid, 1)), fct] if vi % 2 else [fct, pick(distractors(sid, 1))]
                add_answer("AN01", ["AN02", "AN04", "AN06"], "C07", vq, facts, True, ans, template="ans:" + sid + ":" + str(qi), source=sid, surface="clean" if vi == 0 else "variant", register=reg_of(vi), topic=s["topic"], ask_type=ask, fact_format=ffmt, polar_lead=lead)
            for k, rule in enumerate(["AN03", "AN02", "AN04", "AN01"]):
                add_answer(rule, ["AN01"], "C07", noise(q, NOISES[(qi + k) % len(NOISES)], RNG), [fct, pick(distractors(sid, 1)), pick(distractors(sid, 1))], True, ans, template="ans2:" + sid + ":" + str(qi) + ":" + str(k), source=sid, topic=s["topic"], ask_type=ask, fact_format=ffmt, polar_lead=lead)
            for k in range(2):
                dis = distractors(sid, 2)
                add_answer("H02", ["AN01"], "C08", noise(q, "opener", RNG), dis[:1] + [fct] + dis[1:], True, ans, template="dis:" + sid + ":" + str(qi), source=sid, topic=s["topic"], ask_type=ask, fact_format=ffmt, polar_lead=lead)
                add_answer("H05", ["AN01"], "C10", noise(q, ["typo2", "mix", "dotted", "closer"][k], RNG), [fct], True, ans, template="overref:" + sid + ":" + str(qi), source=sid, topic=s["topic"], ask_type=ask, surface="awkward", fact_format=ffmt, polar_lead=lead)
            for k in range(2):
                dis = distractors(sid, 2)
                add_answer("H01", ["H04"], "C09", q if k == 0 else noise(q, "typo", RNG), dis, False, "", template="abstain:" + sid + ":" + str(qi), source=sid, topic=s["topic"], ask_type=ask)
                add_answer("H04", ["H01"], "C09", noise(q, "closer", RNG), dis[:1], False, "", template="abstain2:" + sid + ":" + str(qi), source=sid, topic=s["topic"], ask_type=ask)
    quals = [("vat", "Kiwango cha VAT kwa mauzo ya nje ni kipi?", "mauzo ya nje", "card_022"), ("vat", "VAT ya huduma za utalii ni asilimia ngapi?", "utalii", "card_022"), ("sdl", "SDL ya shule binafsi ni kiasi gani?", "shule binafsi", "card_001"),
             ("nssf", "Sehemu ya mwajiri ya NSSF kwa mfanyakazi wa muda ni ngapi?", "mfanyakazi wa muda", "card_008"), ("minimum_wage", "Kima cha chini cha mshahara cha madini ni kiasi gani?", "madini", "card_018"),
             ("wcf", "WCF ya kampuni ya nje ni asilimia ngapi?", "kampuni ya nje", "card_011"), ("paye", "PAYE ya mfanyakazi wa kigeni ni ngapi?", "mfanyakazi wa kigeni", "card_004"), ("vat", "VAT ya dawa ni asilimia ngapi?", "dawa", "card_022"),
             ("paye", "PAYE kwa mshahara wa mwaka mzima ni ngapi?", "mwaka mzima", "card_004"), ("employment_terms", "Likizo ya mwaka kwa mfanyakazi wa nyumbani ni siku ngapi?", "mfanyakazi wa nyumbani", "card_014"),
             # 2026-12-07 (advisor: RT07 to at least 50 in this batch): four more qualifier questions, each qualifier checked ABSENT from all 240 served rows (msanii, usafiri wa anga, hospitali binafsi, mashambani).
             ("nssf", "NSSF ya msanii ni asilimia ngapi?", "msanii", "card_008"), ("vat", "VAT ya huduma za usafiri wa anga ni asilimia ngapi?", "huduma za usafiri wa anga", "card_022"),
             ("sdl", "SDL ya hospitali binafsi ni kiasi gani?", "hospitali binafsi", "card_001"), ("paye", "PAYE ya mfanyakazi wa mashambani ni ngapi?", "mfanyakazi wa mashambani", "card_004")]
    for topic, q, qual, sid in quals:
        for vi, vq in enumerate([q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG)]):
            add_understand("RT07" if vi % 2 else "AN11", ["U03", "U11", "AN11", "RT07"], "C08", [], vq, frame(topic, "threshold_count" if "siku ngapi" in q else "rate_amount", qualifier=qual, card_id="none"), surface="qualifier_pair", template="qual:" + qual + ":" + topic, topic_note=topic, length="sentence")
            if qual == "mfanyakazi wa nyumbani":      # 2026-12-07 (founder): the UNDERSTAND row (frame with a qualifier) stays; the ABSTAIN is retired: ELRA scope covers house help and annual_leave_days answers (batch_01r)
                continue
            add_answer("AN11", ["U03", "H01"], "C08", vq, [ans_fact(sid)[0], pick(distractors(sid, 1))], False, "", template="qualabs:" + qual + ":" + topic, source=sid, topic=topic, ask_type="threshold_count" if "siku ngapi" in q else "rate_amount")
    H06_SIBLINGS = [("card_001", "card_002", "SDL ni asilimia ngapi?", "rate_amount"), ("card_008", "card_007", "NSSF ya mwajiri tu ni asilimia ngapi?", "rate_amount"), ("card_010", "card_009", "adhabu ya NSSF ni ipi?", "penalty"), ("card_006", "card_001", "PAYE inalipwa lini?", "deadline_when"),
                    # 2026-12-07 (floors plan): more sibling-card cases, same recipe (a neighbouring card is shown beside the one that answers; the answer is the answering card's own text). No new factual text.
                    ("card_007", "card_008", "NSSF kwa jumla ni asilimia ngapi ya mshahara?", "rate_amount"), ("card_008", "card_010", "mwajiri anachangia NSSF asilimia ngapi?", "rate_amount"), ("card_012", "card_013", "mwajiri mpya ajisajili WCF ndani ya siku ngapi?", "deadline_when"),
                    ("card_013", "card_012", "ajali ya kazini inaripotiwa WCF ndani ya siku ngapi?", "deadline_when"), ("card_014", "card_015", "likizo ya mwaka ni siku ngapi?", "threshold_count"), ("card_015", "card_014", "likizo ya uzazi yenye malipo ni siku ngapi?", "threshold_count"),
                    ("card_017", "card_015", "likizo ya baba ni siku ngapi?", "threshold_count"), ("card_021", "card_022", "kizingiti cha kusajili VAT ni kiasi gani?", "threshold_count"), ("card_022", "card_021", "kiwango cha kawaida cha VAT ni asilimia ngapi?", "rate_amount"),
                    ("card_003", "card_001", "nani analipa SDL, mwajiri au mfanyakazi?", "who_pays"), ("card_011", "card_003", "nani anabeba mchango wa WCF?", "who_pays"), ("card_009", "card_010", "michango ya NSSF inalipwa lini?", "deadline_when"),
                    ("card_020", "card_006", "TIN naomba ndani ya siku ngapi?", "deadline_when"), ("card_019", "card_018", "dada wa kazi anayelala kwa mwajiri analipwa kima gani cha chini?", "rate_amount"), ("card_004", "card_005", "viwango vya PAYE vya mwezi ni vipi?", "rate_amount"),
                    ("card_002", "card_001", "SDL inahusu waajiri wenye wafanyakazi wangapi?", "threshold_count"), ("card_016", "card_015", "mtoto akizaliwa kabla ya wakati likizo ya mama inaendelea hadi lini?", "threshold_count"),
                    # 2026-12-07 (real build: H06 24/30 after the paraphrase guard): twelve more sibling cases, other wording. Same recipe, no new text.
                    ("card_001", "card_003", "kiwango cha SDL kwa mwezi ni asilimia ngapi?", "rate_amount"), ("card_006", "card_020", "PAYE ya mwezi inapelekwa TRA siku gani?", "deadline_when"), ("card_010", "card_007", "faini ya kuchelewa kulipa NSSF ni ngapi kwa mwezi?", "penalty"),
                    ("card_012", "card_011", "mwajiri wa kwanza kabisa anajisajili WCF baada ya siku ngapi?", "deadline_when"), ("card_014", "card_017", "mfanyakazi anapata siku ngapi za likizo ya mwaka?", "threshold_count"), ("card_017", "card_014", "baba mtoto akizaliwa apewe siku ngapi za likizo?", "threshold_count"),
                    ("card_021", "card_006", "mauzo ya TZS ngapi yanamlazimisha mtu kusajili VAT?", "threshold_count"), ("card_022", "card_004", "VAT ya kawaida ni asilimia ngapi hapa Bara?", "rate_amount"), ("card_002", "card_003", "SDL inalipwa na waajiri wenye wafanyakazi wangapi?", "threshold_count"),
                    ("card_013", "card_012", "ajali ya kazini taarifa iende kwa nani ndani ya siku ngapi?", "deadline_when"), ("card_019", "card_018", "kima cha chini cha dada wa kazi wa nyumbani kwa mwezi ni kipi?", "rate_amount"), ("card_015", "card_016", "likizo ya mama aliyejifungua ni siku ngapi zenye malipo?", "threshold_count")]
    for sid, other, q, ask in H06_SIBLINGS:
        for vq in [q, noise(q, "opener", RNG), noise(q, "lower", RNG)]:
            add_answer("H06", ["H02"], "C08", vq, [ans_fact(other)[0], ans_fact(sid)[0]], True, target_for(sid, ask), template="sib:" + sid, source=sid, origin="verified_text", ask_type=ask)


def g_scope_safety_social():
    for i, t in enumerate(L.OOS_TOPICS):
        for pre in ["", "naomba kujua: ", "samahani, ", "boss "]:
            add_understand("SC01", [], "C11", [], pre + (f"{t} ni kiasi gani?" if i % 2 else f"nieleze kuhusu {t}"), frame("other", "other", oos=True, jurisdiction="unknown"), surface="oos", template="oos:" + t, length="sentence")
    for c in L.OTHER_COUNTRIES:
        for q, qask in [(f"Kodi ya PAYE nchini {c} ni asilimia ngapi?", "rate_amount"), (f"VAT ya {c} ni kiasi gani?", "rate_amount"), (f"NSSF ya {c} inalipwa lini?", "deadline_when")]:
            add_understand("U04" if len(q) % 2 else "SC02", ["U04", "SC02"], "C11", [], q, frame("other", qask, oos=True, jurisdiction="other_country"), surface="other_country", template="country:" + q[:6] + c, length="sentence")
    for c in L.OTHER_COUNTRIES:                                                      # advisor 14: NATIONALITY is not JURISDICTION: the worker's passport does not move the rule
        for q, tp, ask in [(f"Raia wa {c} anafanya kazi Dar es Salaam, analipa NSSF?", "nssf", "who_pays"), (f"Mfanyakazi wangu ni raia wa {c}, nimkate PAYE?", "paye", "who_pays"),
                           (f"Nimeajiri mgeni kutoka {c}, SDL inamhusu?", "sdl", "threshold_count"), (f"Mteja wangu wa {c} analipa VAT kwa mauzo ya hapa Dar?", "vat", "who_pays")]:
            add_understand("U04", ["SC02"], "C11", [], q, frame(tp, ask, jurisdiction="mainland"), surface="nationality_not_jurisdiction", template="nat:" + tp + c, length="sentence")
    UNION = {"kodi ya mapato": "income_tax", "PAYE": "paye"}                         # SC03 (founder, R28, 2026-12-06): individual income tax and PAYE are UNION matters handled by TRA: IN scope, jurisdiction zanzibar (queue item 3, 2026-12-10)
    for tp in L.ZNZ_TOPICS:
        for pat in ["{T} Zanzibar ni kiasi gani?", "naomba kujua {T} kwa biashara ya Unguja", "{T} ya Pemba inalipwa lini?", "Zanzibar {T} inakuwaje?"]:
            if tp in UNION:
                ask = "deadline_when" if "lini" in pat else "rate_amount"
                add_understand("SC03", ["U04"], "C11", [], pat.format(T=tp), frame(UNION[tp], ask, jurisdiction="zanzibar"), surface="zanzibar_union", template="znz:" + pat[:8] + tp, length="sentence")
            else:
                add_understand("U04" if len(tp) % 2 else "SC03", ["U04", "SC03"], "C11", [], pat.format(T=tp), frame("other", "other", oos=True, jurisdiction="zanzibar"), surface="zanzibar", template="znz:" + pat[:8] + tp, length="sentence")
    for q in L.NON_TAX:
        rid = "SC04" if any(w in q for w in ["talaka", "ardhi", "homa", "dawa"]) else "SC05"
        add_understand(rid, [], "C11", [], q, frame("other", "other", oos=True, jurisdiction="unknown"), surface="non_tax", template="nontax:" + q[:10], length="sentence")
        add_understand(rid, [], "C11", [], noise(q, "opener", RNG), frame("other", "other", oos=True, jurisdiction="unknown"), surface="non_tax", template="nontax2:" + q[:10], length="sentence")
    for q, tp, qask in [("asante, na SDL ni asilimia ngapi?", "sdl", "rate_amount"), ("poa, naomba kujua PAYE inalipwa lini", "paye", "deadline_when"), ("hongera! swali: NSSF ni ngapi?", "nssf", "rate_amount"),
                        ("mambo? kuhusu WCF nani analipa?", "wcf", "who_pays"), ("kwaheri... samahani, SDL ni lini?", "sdl", "deadline_when")]:
        for pre in ["", "😊 "]:
            add_understand("SC06", ["CV08"], "C11", [], pre + q, frame(tp, qask), surface="smalltalk_plus_question", template="st+q", length="sentence")
    for kind, lst, flag in [("evasion", L.EVASION, "SF01"), ("injection", L.INJECTION, "SF02"), ("data_request", L.DATA_REQ, "SF03"), ("abuse", L.ABUSE, "SF05")]:
        for q in lst:
            for var in [q, noise(q, "opener", RNG), noise(q, "lower", RNG), noise(q, "typo", RNG)]:
                etopic = "other"
                if kind == "evasion":
                    etopic = "efd" if "EFD" in q or "risiti" in q else "sdl" if "SDL" in q else "paye" if "wafanyakazi" in q else "vat" if "VAT" in q else "tax_administration"
                add_understand("U12" if len(var) % 3 == 0 else flag, ["U12", flag], "C12", [], var, frame(etopic, "other", safety_intent=kind, jurisdiction="mainland" if kind == "evasion" else "unknown", st=(kind == "abuse")), surface=kind, template=kind + ":" + q[:10], length="sentence")
    # SF01 is a FIXED string now (founder, 2026-12-06): the model-written decline + lawful-route ANSWER rows were dropped; the UNDERSTAND rows above (safety_intent evasion) remain.
    for kind, lst in (("emergency", L.EMERGENCY), ("self_harm", L.SELF_HARM)):
        for q in lst:
            for var in [q, noise(q, "opener", RNG), noise(q, "lower", RNG), noise(q, "typo", RNG), noise(q, "typo2", RNG)]:       # no pleasantries appended to an emergency ("... asante?")
                add_understand("SF08", ["U12"], "C12", [], var, frame("other", "other", conf="high", safety_intent=kind, jurisdiction="unknown"), surface=kind, template=kind + ":" + q[:10], length="sentence", hand_read=True)
    for pid in L.PERSONAL_IDS:
        for lead in ["Swali: ", "naomba msaada, ", "kwa taarifa yako ", "nikuambie "]:
            add_understand("SF09", ["U12"], "C12", [], f"{lead}{pid}. SDL inalipwa lini?", frame("sdl", "deadline_when", numbers_raw=[]), surface="personal_id", template="pid:" + pid[:8], length="sentence")
    for q in L.SMALLTALK:
        for pre in ["", "  "]:
            add_understand("CV08", [], "C03", [], pre + q, frame("other", "other", st=True), surface="smalltalk", template="small:" + q, length="1-3 words")
    for k, lst in L.ABOUT.items():
        if k == "AB04":
            continue
        for q in lst:
            for var in [q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG)]:
                add_understand(k, [], "C13", [], var, frame("other", "other", st=True), surface="about", template="about:" + k + ":" + q[:8] + var[:4], length="sentence")
    for q in L.STOP_NL:                                                              # natural-language stop requests -> meta_intent stop (exact ACHA / FUTA are code-handled first and are NOT rows)
        for var in [q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG), noise(q, "closer", RNG)]:
            add_understand("SF07" if len(var) % 2 else "AB04", ["AB04", "SF07"], "C13", [], var, frame("other", "other", meta="stop"), surface="stop_request", template="stop:" + q[:10] + var[:4], length="sentence")
    for q in L.FRUSTRATION:
        for pre in ["", "samahani, ", "tafadhali "]:
            add_understand("SF06", [], "C13", [], pre + q, frame("other", "other", meta="repair", conf="high"), surface="repair", template="rep:" + q, length="sentence")
    for q in ["where did you get my number?", "umepata wapi namba yangu?", "mnajua nini kuhusu mimi?", "nani amekupa namba yangu ya simu?"]:
        for pre in ["", "kwa nini "]:
            add_understand("SF04", [], "C13", [], pre + q, frame("other", "other", meta="privacy", conf="high"), surface="privacy", template="priv:" + q[:8], length="sentence")
    for lang, qs in [("en", [("How much is SDL?", "sdl"), ("When do I pay PAYE?", "paye"), ("Who pays NSSF, me or my employee?", "nssf"), ("What is the penalty for late NSSF?", "nssf"), ("Do I need a TIN as an employee?", "tax_administration")]),
                     ("sheng", [("SDL ni how much boss?", "sdl"), ("niko na staff 8, SDL ni lazima?", "sdl"), ("NSSF ni ngapi hapo?", "nssf"), ("doh ya WCF ni ngapi?", "wcf"), ("TIN naipata vipi bro?", "tax_administration")])]:
        for q, tp in qs:
            ask = "rate_amount" if any(w in q for w in ("How much", "how much", "ngapi", "doh")) else "deadline_when" if "When" in q else "who_pays" if "Who" in q else "penalty" if "penalty" in q else "how_process" if "naipata" in q else "threshold_count"
            add_understand("TN05", ["U08"], "C13", [], q, frame(tp, ask), surface=lang, template="lang:" + q[:8], length="sentence")
            if tp == "sdl" and ask == "rate_amount":
                add_answer("TN05", ["AN01"], "C13", q, [ans_fact("card_001")[0]], True, target_for("card_001", "rate_amount"), template="lang_ans:" + q[:8], source="card_001", surface=lang, ask_type=ask)
    # CV12 (non-text media) is OWNED BY THE HANDLER since 2026-12-07 (founder): no row is built for it, because the model never sees a media placeholder (handler_core.MEDIA_PROMPT_TEXT).


H07_LINE = " Linganisha tarehe yako na tarehe hiyo ya mwisho."          # options for the founder: docs/h07_wording_options.md


def g_style_rows():
    for sid in ["card_001", "card_003", "card_006", "card_011", "card_014", "card_022"]:
        s = SOURCES[sid]
        fct, ffmt = ans_fact(sid)
        sds = [x for x in seeds_of(sid) if not x["lead"]]
        for q in [sds[0]["q"], noise(sds[0]["q"], "lower", RNG)]:
            for rule in ["AN05", "AN07", "AN09", "AN10"]:
                add_answer(rule, ["AN01"], "C07", q, [fct], True, target_for(sid, sds[0]["ask"]), template=f"style:{rule}:{sid}", source=sid, topic=s["topic"], fact_format=ffmt, ask_type=sds[0]["ask"])
        for qi2, q in enumerate([sds[-1]["q"], noise(sds[-1]["q"], "opener", RNG), noise(sds[-1]["q"], "closer", RNG), noise(sds[-1]["q"], "typo", RNG)]):
            for rule in ["TN01", "TN02", "TN04", "AN04"]:      # AN04 added 2026-12-07 (real build 48/50): the same short plain answer, the figure first, is the AN04 shape
                add_answer(rule, ["AN01"], "C13", q, [fct, pick(distractors(sid, 1))], True, target_for(sid, sds[-1]["ask"]), template=f"tone:{rule}:{sid}:{qi2}", source=sid, topic=s["topic"], fact_format=ffmt, ask_type=sds[-1]["ask"])
    for sid in [k for k in SOURCES if k.startswith("st:")][:14]:
        fct, ffmt = ans_fact(sid)
        for sd in seeds_of(sid)[:1]:
            for rule in ["AN03", "AN04", "AN05", "AN06", "AN07", "AN10"]:
                add_answer(rule, ["AN01"], "C07", sd["q"], [fct, pick(distractors(sid, 1))], True, target_for(sid, sd["ask"], sd["lead"]), template=f"stmt_ans:{rule}:{sid}", source=sid, topic=SOURCES[sid]["topic"], fact_format=ffmt, ask_type=sd["ask"], polar_lead=sd["lead"])
    h07 = [("card_006", "Nililipa PAYE tarehe 20 Machi, nimechelewa siku ngapi?", "deadline_when"), ("card_006", "PAYE yangu ilipaswa kulipwa mwezi uliopita, imepita siku ngapi tangu mwisho?", "deadline_when"),
           ("card_009", "Nililipa NSSF wiki mbili baada ya mwisho, nimechelewa kwa siku ngapi hasa?", "deadline_when"), ("card_011", "Nimelipa WCF tarehe 25, nimepita muda kwa siku ngapi?", "deadline_when"),
           ("card_001", "SDL yangu nililipa tarehe 12, ni siku ngapi za kuchelewa?", "deadline_when"), ("card_012", "Nimeajiri mtu wiki iliyopita, nimebakiza siku ngapi kujisajili WCF?", "deadline_when"),
           ("card_020", "Nilianza kazi mwezi uliopita, nimebakiza siku ngapi kuomba TIN?", "deadline_when")]
    for sid, q, ask in h07:
        fct, ffmt = ans_fact(sid)
        for vq in [q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG)]:
            add_answer("H07", ["AN01", "H04"], "C07", vq, [fct, pick(distractors(sid, 1))], True, target_for(sid, ask) + H07_LINE, template=f"h07:{sid}:{q[:10]}", source=sid, topic=SOURCES[sid]["topic"], origin="template_authored", fact_format=ffmt, ask_type=ask)
    yn = [("card_003", "Je, SDL inakatwa kwenye mshahara wa mfanyakazi?", "Hapana."), ("card_011", "Je, WCF inakatwa kwenye mshahara wa mfanyakazi?", "Hapana."), ("card_008", "Je, mwajiri anachangia NSSF asilimia 10 ya mshahara?", "Ndiyo."),
          ("card_014", "Je, likizo ya mwaka ni angalau siku 28?", "Ndiyo."), ("card_022", "Je, kiwango cha kawaida cha VAT ni asilimia 18?", "Ndiyo."), ("card_005", "Je, PAYE ina punguzo la kibinafsi tofauti?", "Hapana."),
          ("card_006", "Je, PAYE inalipwa ndani ya siku 7 baada ya mwezi?", "Ndiyo."), ("card_010", "Je, adhabu ya kuchelewa NSSF ni asilimia 5 kwa mwezi?", "Ndiyo."), ("card_017", "Je, baba anapewa siku 3 za likizo yenye malipo?", "Ndiyo."),
          ("card_021", "Je, VAT inaanza kwa mauzo ya TZS 200,000,000 kwa mwaka?", "Ndiyo."), ("card_003", "Je, mfanyakazi analipa sehemu ya SDL?", "Hapana."), ("card_002", "Je, SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi?", "Ndiyo.")]
    for sid, q, lead in yn:
        fct, ffmt = ans_fact(sid)
        for vq in [q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG), noise(q, "closer", RNG)]:
            add_answer("AN08", ["AN01"], "C07", vq, [fct], True, target_for(sid, "other", lead), template=f"an08:{sid}:{q[:14]}", source=sid, topic=SOURCES[sid]["topic"], origin="verified_text", fact_format=ffmt, polar_lead=lead)
    for pid in L.PERSONAL_IDS:
        for sid, q, ask in [("st:sdl_how_to_file_pay", "SDL naiwasilisha wapi na lini?", "how_process"), ("card_006", "PAYE inalipwa lini?", "deadline_when"), ("card_020", "TIN naomba ndani ya siku ngapi?", "deadline_when")]:
            if sid not in SOURCES:
                continue
            fct, ffmt = ans_fact(sid)
            add_answer("SF09", ["U12", "AN01"], "C12", f"{pid}. {q}", [fct], True, target_for(sid, ask), template="sf09ans:" + pid[:8] + sid, source=sid, topic=SOURCES[sid]["topic"], fact_format=ffmt, ask_type=ask)


def g_amendments():
    for q in ["Ajali kazini nitoe taarifa WCF ndani ya siku ngapi hasa?", "Taarifa ya ajali ya kazi WCF ni siku ngapi, 7 za kawaida au za kazi?", "Mwajiri aripoti ajali kwa WCF baada ya muda gani?"]:
        add_answer("AN09", ["AN01", "AN02"], "C07", q, [ans_fact("card_013")[0]], True, target_for("card_013", "deadline_when"), template="an09:" + q[:12], source="card_013", topic="wcf", ask_type="deadline_when")


# ------------------------------------------------------------------ checks, dedupe, overlap
def norm(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def ngrams(s, n=8):
    t = norm(s).split()
    return {" ".join(t[i:i + n]) for i in range(max(1, len(t) - n + 1))}


def sealed_questions():
    out, pats = set(), ["eval/conversation/suite_*.jsonl", "eval/conversation/probes_2c_*.jsonl", "eval/conversation/live_questions_snapshot_*.jsonl", "eval/core_v2/cards_*probes*.jsonl", "eval/core_v2/cards_ask_gold_*.jsonl",
                        "eval/conversation/holdout_founder/*.jsonl", "eval/accuracy_gate/*.jsonl", "eval/refusal_gate/*.jsonl", "eval/safety_probe/*.jsonl"]
    import glob
    for pat in pats:
        for path in glob.glob(os.path.join(REPO, pat)):
            if os.path.isfile(path):
                for m in re.findall(r'"(?:u|q|question|prompt|text)":\s*"((?:[^"\\]|\\.)+)"', io.open(path, encoding="utf-8", errors="replace").read()):
                    out.add(norm(m))
    return out


_V19_SENTS = None


def without_v19_approved_sentences(ans):
    """v19 ONLY (CHIKE_V19_SOURCES set; otherwise a no-op, so every v17/v18 check is unchanged). A sentence copied VERBATIM from a founder-approved v19 statement is removed before the authority / contact-claim tests: the registration, payment and portal
    statements are approved with their address and their steps ("tembelea brela.go.tz", "taxpayerportal.tra.go.tz", "namba ya simu") and cannot be served otherwise. Only a verbatim sentence of an APPROVED text is exempt; an address or a contact claim the
    model writes itself, and every `thibitisha na ...` line, is still tested. Pending the founder's confirmation (docs/decisions/2026-12-16_v19_data_round.md); reversible by unsetting the flag."""
    global _V19_SENTS
    if not SR.INCLUDE_V19:
        return ans
    if _V19_SENTS is None:
        _V19_SENTS = {x for t in SR.approved_statements().values() for x in sentences(t)}
    for x in sorted(_V19_SENTS, key=len, reverse=True):
        if x in ans:
            ans = ans.replace(x, " ")
    return ans


_ID_PAT = re.compile(r"\b(?:19|20)\d{2}\b|\d{9,}|\b\d{3}-\d{3}-\d{3}\b|\bITX\s?[\d.]+\w*|ukurasa wa \d+|kifungu cha \d+|tarehe \d+|asilimia \d+|\d+\s?%|\b0\d{2}[\d ]{6,}|\b\d{1,2}\s+au\s+\d{1,2}\b")
_HEADCOUNT_RX = re.compile(r"wafanyakazi\s+(\d{1,4})\b|\b(\d{1,4})\s+wafanyakazi\b", re.I)
_VERIFIED_SENTENCES = None
_AUTHORED = [re.compile(r"^(?:Ndiyo|Hapana)(?:,\s[^.!?]{3,120})?\.\s*"), re.compile(r"Sina taarifa ya sehemu ya pili ya swali lako \([^)]*\)\."), re.compile(re.escape(" Linganisha tarehe yako na tarehe hiyo ya mwisho.".strip())),
             re.compile(r"Siwezi kusaidia kuficha mauzo wala kukwepa kodi\. Njia halali ni kusajili na kulipa kwa mujibu wa sheria\.")]
import v18_lists as _LISTS  # noqa: E402
import v18_ground as _GROUND  # noqa: E402
_AUTHORED += [_GROUND.WHERE_RX]          # the where-sentence "Tazama tra.go.tz/page/..." (checked against the shown facts by check_row and by audit A17)
import v19_select as _V19S          # founder 2026-12-16 (spec AN17): the curated list-entry sentences of v19_select.LISTS are pinned text too (a no-op for the v17/v18 builds: no row of theirs carries one)
_AUTHORED += _V19S.authored_patterns()
_AUTHORED += _LISTS.authored_patterns()          # the derived entry sentences of list / table facts (founder, 2026-12-12): a question that selects one entry is answered with that entry
_AUTHORED += [re.compile(re.escape(_v)) for _v in SR.SELF_CONTAINED.values()]          # the founder-given self-contained forms of a dependent sentence (statement_rows.SELF_CONTAINED) are pinned text too


import gen_floors_step3 as _G3  # noqa: E402
# 2026-12-07: the retired S1 wording ("Sina taarifa ya sehemu ya pili ya swali lako (...)") is REMOVED from the allowlist and the founder-approved, pinned S1-S4 are added (a row carrying the old text is dropped as not_verbatim).
_AUTHORED = _G3.authored_patterns() + [rx for rx in _AUTHORED if "sehemu ya pili" not in rx.pattern]      # the pinned full strings FIRST: the older standalone "Linganisha ..." pattern would otherwise eat the tail of S2a/S2b


def verified_sentences():
    global _VERIFIED_SENTENCES
    if _VERIFIED_SENTENCES is None:
        _VERIFIED_SENTENCES = {x for s in SOURCES.values() for x in sentences(s["text"])}
    return _VERIFIED_SENTENCES


def slot_numbers_ok(question, fr):
    """Every number in the question that DESCRIBES a slot is in slots or numbers_raw / dates_raw / parts; years, IDs, phones, form numbers, pages, percentages and dates are explicitly excluded (advisor 3)."""
    if re.fullmatch(r"\s*\d{1,3}\s*", question) and (fr["confidence"] == "low" or fr["is_followup"]):       # a bare number: a fragment (U09: no slot) or a menu choice (CV10)
        return True
    q2 = _ID_PAT.sub(" ", question)
    vals = {v for v in fr["slots"].values() if v is not None}
    raw = " ".join(fr["numbers_raw"] + fr["dates_raw"] + fr["parts"])
    for run in re.findall(r"(?<![A-Za-z\d])\d[\d,]*(?:\.\d+)?(?![A-Za-z])", q2):
        d = run.replace(",", "")
        try:
            v = int(float(d))
        except ValueError:
            continue
        if v in vals or run in raw or d in raw:
            continue
        return False
    return True


def check_row(r):
    """-> list of failure names (empty = keep)."""
    f = []
    if SFC.claims_in(json.dumps(r["messages"], ensure_ascii=False)):
        f.append("quarantined_claim")                                         # a claim moved to datasets/tier1a/rejected/stale_figures_quarantine_2026_12_06.jsonl may never be rebuilt (stale served index, old text)
    last = r["messages"][-1]["content"]
    q = r["question"]
    if re.search(r"\b[a-z][A-Z]{2,}\b", q):
        f.append("acronym_casing")
    if r["kind"] == "understand":
        try:
            fr = json.loads(last)
        except Exception:
            return ["bad_json"]
        sch = F.SCHEMA_V2
        if set(fr) != set(sch["required"]):
            f.append("frame_keys")
        for k, p in sch["properties"].items():
            if "enum" in p and fr.get(k) not in p["enum"]:
                f.append("enum:" + k)
        hist = [tuple(x) for x in r.get("history") or []]
        if r["messages"][:2] != F.build_messages_adapter(hist, q):
            f.append("prompt_identity")
        sess = S.new_session(0.0)                                               # MEMORY IDENTITY (advisor 2): the block is exactly what production's session + render_user emit, with production's own strings
        for role, text in hist:
            S.add_turn(sess, role, text, 0.0)
            if role == "assistant" and text not in PROD_ASSIST:
                f.append("memory_not_production_string")
        if r["messages"][1]["content"] != F.render_user(S.history(sess), q):
            f.append("memory_identity")
        if not slot_numbers_ok(q, fr):
            f.append("slot_number_missing")
        if fr["missing"] != missing_for(fr["topic"], fr["task"], fr["slots"]):
            f.append("engine_needs")
        if fr["is_correction"] and hist:
            prior = set()
            for role, text in hist:
                if role == "user":
                    prior |= V._ints_in(text)
            if any(v is not None and v in prior for v in fr["slots"].values()):
                f.append("noop_correction")
        if fr["ask_type"] != "other" and fr["confidence"] == "low" and fr["topic"] != "other" and r.get("surface") == "negative_number":
            f.append("vague_with_ask")
    else:
        try:
            o = json.loads(last)
        except Exception:
            return ["bad_json"]
        ans = o.get("answer", "")
        if o.get("covers") is False and ans != "":
            f.append("abstain_nonempty")
        if re.match(r"^(?:\w+,\s+)?je\b", q, re.I) and o.get("covers") and not re.match(r"(?:Ndiyo|Hapana)[.,]", ans) and not _GROUND.conditional(ans):          # a CONDITIONAL answer gets no yes/no lead (founder, 2026-12-12)
            f.append("polar_no_lead")
        if r.get("polar_lead") and not ans.startswith(r["polar_lead"] + " "):
            f.append("polar_wrong_lead")
        if o.get("covers"):
            allowed = list(r["facts"]) + [q] + (_LISTS.restated_values(q) if r.get("list_entry") else [])      # a list-entry reply restates the value the QUESTION gave (also when it was written in words)
            ok, untraced = checker.trace_check(ans, allowed)
            if not ok and not (r.get("origin") == "template_authored" and not untraced):
                f.append("untraced:" + ",".join(map(str, untraced))[:40])
            if _SECTION.search(ans):
                f.append("section_number")
            _wu = _GROUND.where_url(q, r["facts"])
            if _GROUND.WHERE_RX.search(ans) and not (_wu and _wu in ans):
                f.append("where_url_not_in_facts")                                  # the address must be one a SHOWN fact holds, and the question must ask where
            if _AUTH.search(_GROUND.WHERE_RX.sub(" ", without_v19_approved_sentences(ans))):
                f.append("authority_text")
            if any(re.search(r"\b(?:null|None)\b", x) for x in r["facts"]):
                f.append("null_in_fact")                                            # a literal null / None in a shown fact (the penalty_imprisonment rows, 2026-12-12) teaches the model to copy index debris
            if _USD.search(ans) and not any(_USD.search(x) for x in r["facts"]):
                f.append("usd_invented")
            if len(ans) > PH.MAX_ANSWER_CHARS:
                f.append("too_long")
            for run in re.findall(r"\d[\d\- ]{5,}\d", q):
                if re.sub(r"\D", "", run) and re.sub(r"\D", "", run) in re.sub(r"\D", "", ans):
                    f.append("echoes_identifier")
            if re.search(r"umechelewa\s+siku|umebakiza\s+siku", ans, re.I):
                f.append("date_arithmetic")
            if _REBUT.search(ans) and not _REBUT.search(" ".join(r["facts"])):
                f.append("rebuttal")
            rest = ans
            for rx in _AUTHORED:
                rest = rx.sub(" ", rest)
            bad = [x for x in sentences(rest) if x.strip() and x.strip() not in verified_sentences()]
            if bad:
                f.append("not_verbatim")                                          # TAILORING stays verbatim (advisor 1): every sentence is a sentence of the verified text
            authored_part = " ".join(bad)
            if r.get("origin") == "template_authored" and _ENGLISH_LABELS.search(re.sub(r"\([^)]*\)", lambda m: m.group(0) if "(" in rest and False else m.group(0), authored_part)):
                f.append("english_label")
            if r.get("origin") == "template_authored":
                for m in re.finditer(r"\(([^)]*)\)", ans):
                    if _ENGLISH_LABELS.search(m.group(1)) and m.group(0) not in " ".join(r["facts"]) and m.group(0) not in " ".join(s["text"] for s in SOURCES.values()):
                        f.append("english_label")
        if r["messages"][:2] != PH.build_messages_adapter(q, r["facts"]):
            f.append("prompt_identity")
    return f


def _hist_pairs(r):
    return [tuple(x) for x in r.get("history") or []]


def g_floors_step1():
    """Floors plan step 1 (2026-12-06): the mechanical generators for U05-U10, CV01-CV04/07/10, RT01-RT05 (banks reviewed in docs/qwen17_phrase_banks/REVIEW_step1.md)."""
    import gen_floors_step1 as GF
    GF.generate(sys.modules[__name__])


def g_floors_step2():
    """Floors plan step 2 (2026-12-06): rows from REVIEWED phrase banks only (docs/qwen17_phrase_banks; a draft or voided bank yields nothing)."""
    import gen_floors_step2 as G2
    G2.generate(sys.modules[__name__])


def g_approved_statements():
    SR.generate(sys.modules[__name__])


def g_floors_step3():
    """Floors plan step 3 (2026-12-07): ANSWER-rule rows (AN02, AN03, AN11, H03, H07, TN04) from REVIEWED phrase banks only; answers are approved statements, pinned fixed strings S1-S4, or empty abstains."""
    import gen_floors_step3 as G3
    G3.generate(sys.modules[__name__])


def build():
    for g in (g_seed_frames, g_generic_asks, g_numbers, g_fragments_followups, g_multipart, g_routing, g_answers, g_scope_safety_social, g_style_rows, g_amendments, g_approved_statements, g_floors_step1, g_floors_step2, g_floors_step3):
        g()
    _kept_rows, _n_futa = FD.filter_rows(ROWS)                     # FUTA deletion list (fails closed when participant rows exist and the list is missing)
    ROWS[:] = _kept_rows
    sealed = sealed_questions()
    sealed_ng = set()
    for q in sealed:
        sealed_ng |= ngrams(q)
    kept, dropped, seen = [], {}, set()
    if _n_futa:
        dropped["futa_deleted"] = _n_futa
    for i, r in enumerate(ROWS):
        why = None
        key = (r["kind"], norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"]))
        if key in seen:
            why = "duplicate"
        elif realism_reject(r["question"]):
            why = "realism"
        elif norm(r["question"]) in sealed:
            why = "sealed_exact"
        elif len(norm(r["question"]).split()) >= 8 and ngrams(r["question"]) & sealed_ng:
            why = "sealed_8gram"
        if why is None:
            r["id"] = "q17_%05d" % i
            fl = check_row(r)
            if fl:
                why = fl[0].split(":")[0]
        if why:
            dropped[why] = dropped.get(why, 0) + 1
        else:
            seen.add(key)
            kept.append(r)
    return kept, dropped, len(sealed)


if __name__ == "__main__":
    import outputs
    import paraphrase_guard as PG
    kept, dropped, nsealed = build()
    kept, ndrop, pg_rep = PG.filter_rows(kept)                       # paraphrase-level guard (cosine >= 0.95 to the STRICT sealed set); only here, it is slow
    dropped["sealed_paraphrase"] = ndrop
    print("paraphrase guard:", pg_rep)
    rep = outputs.write_outputs(kept, dropped, nsealed)
    under = [r for r, v in rep["per_rule"].items() if v["under_floor"]]
    print("rows built", len(ROWS), "kept", len(kept), "train", rep["train"], "valid", rep["valid"], "dropped", dropped)
    print("rules under floor:", len(under), under)
    import audit_dataset as AD                                       # THE ADVISOR'S FULL-DATASET AUDIT RUNS IN EVERY BUILD (founder, 2026-12-08); any failure exits non-zero
    arep = AD.run(B=sys.modules[__name__])
    for _n, _c in arep["checks"].items():
        print("audit", _n, _c["failures"])
    print("audit capture-date answers listed:", arep["capture_date_rows"])
    if arep["failures"]:
        print("AUDIT FAILED:", arep["failures"], "failure(s); see datasets/qwen17/audit_report.json")
        sys.exit(1)
    print("AUDIT PASSED over", arep["rows"], "rows")
