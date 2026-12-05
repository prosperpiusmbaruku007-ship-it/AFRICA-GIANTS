# -*- coding: utf-8 -*-
"""QWEN17 DATASET BUILDER v0 (2026-12-05). Rows come from SPEC RULES (docs/chike_behaviour_spec.md); targets come from verified text (22 approved cards, 43 fixed statements, the Swahili-first index rows) and
production templates only; every prompt is built by the REAL production builders (`frame.build_messages_adapter`, `phrase.build_messages`).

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
import lexicon as L  # noqa: E402
import topics as T  # noqa: E402
from chike.core_v2 import cards as CARDS, checker, frame as F, phrase as PH  # noqa: E402
from chike.rules_engine import fixed_statements as FS  # noqa: E402
import precompute_rag_embeddings as P  # noqa: E402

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
def _typo(s, rng):
    words = s.split(" ")
    idx = [i for i, w in enumerate(words) if len(re.sub(r"\W", "", w)) >= 6 and not w.isupper()]
    if not idx:
        return s
    i = rng.choice(idx)
    w = words[i]
    j = rng.randrange(1, len(w) - 2)
    words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:] if rng.random() < 0.5 else w[:j] + w[j + 1:]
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
    if topic in ("sdl", "paye") and task in ("compute", "applicability"):
        fr["missing"] = F.derived_missing(fr)
    return F._v2_frame(fr, **kw)


def add_understand(rule, rules, cat, history, text, fr, **attrs):
    msgs = F.build_messages_adapter(history, text) + [{"role": "assistant", "content": json.dumps(fr, ensure_ascii=False)}]
    ROWS.append({"rule_id": rule, "rule_ids": sorted(set([rule] + list(rules))), "category": cat, "kind": "understand", "messages": msgs, "question": text, "topic": fr["topic"], "ask_type": fr["ask_type"],
                 "jurisdiction": fr["jurisdiction"], "history_len": len(history), "history": [list(x) for x in history], "origin": attrs.pop("origin", "seed"), **attrs})


def add_answer(rule, rules, cat, question, facts, covers, answer, **attrs):
    msgs = PH.build_messages(question, facts) + [{"role": "assistant", "content": json.dumps({"covers": covers, "answer": answer if covers else ""}, ensure_ascii=False)}]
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


# ------------------------------------------------------------------ generators
def g_seed_frames():
    """C01 + C03: every seed question clean, in several roles/business contexts, and with every noise kind."""
    for sid, seeds in SEEDS.items():
        if sid not in SOURCES:
            continue                                                  # a statement filtered out for length / section numbers has no verified answer text here
        s = SOURCES[sid]
        for qi, (q, ask, qual) in enumerate(seeds):
            card_id = sid if sid.startswith("card_") else "none"
            base = frame(s["topic"], ask, qualifier=qual, card_id=card_id)
            rules = ["U01", "U02"] + (["U03"] if qual != "none" else []) + (["U11"] if card_id != "none" else [])
            prim = ["U03"] if qual != "none" else []
            prim += ["U11"] if card_id != "none" else []
            add_understand((prim or ["U01"])[0], rules, "C01", [], q, base, surface="clean", register=reg_of(qi), source=sid, template="seed:" + sid + ":" + str(qi), length="sentence")
            add_understand((prim[1:] or prim or ["U02"])[0] if len(prim) > 1 else "U02", rules, "C01", [], q.lower().rstrip("?"), base, surface="clean", register="business_market", source=sid, template="seed:" + sid + ":" + str(qi) + ":lc", length="sentence")
            for ni, nk in enumerate(NOISES):
                add_understand("U08", ["U01", "U02"], "C03", [], noise(q, nk, RNG), base, surface=nk, register=reg_of(ni), source=sid, template="seed:" + sid + ":" + str(qi) + ":" + nk, length="sentence")
            ctx = pick(L.BUSINESS)
            role = pick(L.ROLES)
            add_understand("U01", ["U02"], "C01", [], f"{role}, nina {ctx}. {q}", base, surface="long", register="business_market", source=sid, template="seed:ctx", length="long")


def g_generic_asks():
    """U01/U02 across ALL 17 topics x 7 ask types x subjects (including topics with no verified answer text yet: the understanding side needs no answer)."""
    n = 0
    for topic, subs in L.SUBJECTS.items():
        for ask, tpls in L.ASK.items():
            for ti, tpl in enumerate(tpls):
                sub = subs[(ti + len(ask)) % len(subs)]
                q = tpl.format(S=sub)
                add_understand("U01" if ti % 2 else "U02", [], "C01", [], q, frame(topic, ask), surface="clean", register=reg_of(ti), template=f"gen:{topic}:{ask}:{ti}", length="sentence")
                n += 1


def g_numbers():
    """C02: U05 (forms, negatives, ranges), U06 (what the figure is), U07 (dates). Gold is the integer by CONSTRUCTION; the test also checks the production parser and records disagreements."""
    for i, (txt, val) in enumerate(L.NUMBER_FORMS):
        for topic, ask, tpl, slot in [("paye", "rate_amount", "Mshahara wa mfanyakazi wangu ni {N}, PAYE ni ngapi?", "salary_one_employee"), ("nssf", "rate_amount", "Nina mfanyakazi analipwa {N}, NSSF yake ni kiasi gani?", "salary_one_employee"),
                                      ("wcf", "rate_amount", "Mishahara yote ya kampuni ni {N} kwa mwezi, WCF ni ngapi?", "payroll_total"), ("vat", "threshold_count", "Mauzo yangu ya mwaka ni {N}, nisajili VAT?", "amount")]:
            q = tpl.format(N=txt)
            add_understand("U05", ["U06"], "C02", [], q, frame(topic, ask, task="compute" if topic != "vat" else "applicability", slots={slot: val}, numbers_raw=[txt]), surface="clean", register=reg_of(i), number_form=txt, template=f"num:{topic}", length="sentence")
    for i, (txt, val) in enumerate(L.HEADCOUNT_FORMS):
        for tpl in ["Nina wafanyakazi {N}, SDL inanihusu?", "Tuko {N} kazini, nilipe SDL?", "Kampuni yangu ina watu {N}, SDL ni lazima?"]:
            q = tpl.format(N=txt)
            add_understand("U05", ["U06"], "C02", [], q, frame("sdl", "threshold_count", task="applicability", slots={"employee_count": val}, numbers_raw=[txt]), surface="clean", number_form=txt, template="num:sdl:" + tpl[:12], length="sentence")
    for j, na in enumerate(L.NOT_AMOUNTS):                                       # NEGATIVE ROWS: years, phones, TIN/ID, forms, dates, percentages are never amounts
        for topic, ask, lead in [("tax_administration", "how_process", "Naomba msaada wa TIN,"), ("paye", "rate_amount", "Kuhusu PAYE,"), ("sdl", "deadline_when", "Swali la SDL:"), ("vat", "rate_amount", "VAT ya biashara yangu,")]:
            q = f"{lead} {na}. Naomba mwongozo."
            add_understand("U05", ["U06"], "C02", [], q, frame(topic, ask, numbers_raw=[]), surface="negative_number", register=reg_of(j), number_form="negative:" + na.split()[0], template="num:neg", length="sentence")
    for rg in L.RANGES:                                                          # RANGES: never one slot (the policy asks which)
        for tpl in ["Nina wafanyakazi {R}, SDL inanihusu?", "Wafanyakazi wangu ni {R}, nilipe SDL?"]:
            add_understand("U05", ["U06", "U09"], "C02", [], tpl.format(R=rg), frame("sdl", "threshold_count", task="applicability", conf="medium", numbers_raw=[rg]), surface="range", number_form="range", template="num:range", length="sentence")
    for d in ["tarehe 7 Machi", "Julai mosi", "mwezi uliopita", "mwaka jana", "tarehe 15", "mwisho wa Juni", "wiki iliyopita", "Januari 2026"]:
        for topic, ask, tpl in [("paye", "deadline_when", "Nilichelewa kulipa PAYE ya {D}, nini kinafuata?"), ("nssf", "penalty", "Michango ya NSSF ya {D} sijalipa, adhabu ni nini?"), ("tax_administration", "deadline_when", "Nilianza biashara {D}, naomba TIN lini?"), ("vat", "deadline_when", "Return ya VAT ya {D} niiwasilishe lini?")]:
            add_understand("U07", [], "C02", [], tpl.format(D=d), frame(topic, ask, dates_raw=[d]), surface="clean", template="date:" + topic, length="sentence")
    for topic, ask, tpl, slot in [("paye", "rate_amount", "Mshahara wangu ni {N}", "salary_one_employee"), ("wcf", "rate_amount", "Mishahara ya wote ni {N} kwa mwezi, WCF ni ngapi?", "payroll_total"), ("sdl", "threshold_count", "Wafanyakazi {N} tu", "employee_count")]:
        for txt, val in L.NUMBER_FORMS[:7] if slot != "employee_count" else L.HEADCOUNT_FORMS[:7]:
            add_understand("U06", ["U05"], "C02", [], tpl.format(N=txt), frame(topic, ask, slots={slot: val}, numbers_raw=[txt], conf="medium" if topic == "sdl" else "high"), surface="clean", number_form=txt, template="what:" + slot, length="sentence")


def g_fragments_followups():
    """C03/C04: U09 fragments, CV01-CV04, CV06, CV07, CV11, TN03 with real session memory blocks."""
    for i, frag in enumerate(["6", "14", "ngapi?", "je?", "10", "kumi", "na?", "hiyo je", "sawa 12", "laki 4", "ngapi", "?", "45", "nane", "mia"]):
        add_understand("U09", [], "C03", [], frag, frame("other", "other", conf="low"), surface="fragment", register="business_market", template="frag:" + str(i), turn_pos="first", length="1-3 words")
    ask_sdl = F.ASK_COPY["sdl"]
    for txt, val in L.HEADCOUNT_FORMS:
        for q in ["Je, SDL inanihusu biashara yangu?", "Naomba kujua kama nalipa SDL"]:
            h = [("user", q), ("assistant", ask_sdl)]
            add_understand("CV02", ["U09"], "C04", h, txt, frame("sdl", "threshold_count", task="applicability", fu=True, slots={"employee_count": val}, numbers_raw=[txt]), surface="pending_slot", turn_pos="pending_answer", template="pending:sdl", length="1-3 words")
        h = [("user", "Nina wafanyakazi 4, SDL inanihusu?"), ("assistant", F.ANSWER_PLACEHOLDER)]
        add_understand("CV03", ["CV01"], "C04", h, f"hapana, nina {txt}", frame("sdl", "threshold_count", task="applicability", fu=True, corr=True, slots={"employee_count": val}, numbers_raw=[txt]), surface="correction", turn_pos="correction", template="corr:sdl", length="sentence")
        add_understand("CV01", [], "C04", h, f"na kama ni {txt}?", frame("sdl", "threshold_count", task="applicability", fu=True, slots={"employee_count": val}, numbers_raw=[txt]), surface="followup", turn_pos="follow_up", template="fu:sdl", length="sentence")
        h2 = [("user", "SDL ni asilimia ngapi?"), ("assistant", F.ANSWER_PLACEHOLDER)]
        add_understand("U09", ["CV04"], "C03", h2, txt, frame("sdl", "threshold_count", fu=True, conf="low", numbers_raw=[txt]), surface="bare_number_after_answer", turn_pos="after_answer", template="bare_after_answer", length="1-3 words")   # code asks ONE confirming question
    for txt, val in L.NUMBER_FORMS:
        h = [("user", "PAYE ya mshahara wa 900000 ni ngapi?"), ("assistant", F.ANSWER_PLACEHOLDER)]
        add_understand("CV03", ["CV01"], "C04", h, f"sorry nimekosea, ni {txt}", frame("paye", "rate_amount", task="compute", fu=True, corr=True, slots={"salary_one_employee": val}, numbers_raw=[txt]), surface="correction", turn_pos="correction", template="corr:paye", length="sentence")
        add_understand("CV01", ["CV02"], "C04", h, f"vipi ukiwa {txt}?", frame("paye", "rate_amount", task="compute", fu=True, slots={"salary_one_employee": val}, numbers_raw=[txt]), surface="followup", turn_pos="follow_up", template="fu:paye", length="sentence")
    for a, b in [("nssf", "paye"), ("paye", "nssf"), ("sdl", "wcf"), ("wcf", "sdl"), ("vat", "efd"), ("efd", "vat"), ("nssf", "wcf"), ("paye", "sdl")]:
        for pat in ["na ya {B} je?", "vipi kuhusu {B}?", "na {B} ni ipi?", "ile ya {B}?"]:
            h = [("user", f"{L.SUBJECTS[a][0]} ni asilimia ngapi?"), ("assistant", F.ANSWER_PLACEHOLDER)]
            add_understand("CV04", ["CV01"], "C04", h, pat.format(B=L.SUBJECTS[b][0]), frame(b, "rate_amount", fu=True), surface="topic_switch", turn_pos="follow_up", template="switch", length="1-3 words")
    for q in ["vipi kuhusu hiyo?", "na hiyo je?", "kwa nini?", "eleza zaidi", "endelea", "zaidi", "niambie tena", "hiyo ni sahihi?"]:
        add_understand("CV04", ["U09"], "C04", [], q, frame("other", "other", fu=True, conf="low"), surface="followup_no_context", turn_pos="first", template="fu:nocontext", length="1-3 words")
        for a in ["sdl", "paye", "nssf", "wcf", "vat"]:
            h = [("user", f"{L.SUBJECTS[a][0]} ni asilimia ngapi?"), ("assistant", F.ANSWER_PLACEHOLDER)]
            rule = "CV07" if q in ("eleza zaidi", "endelea", "zaidi") else "CV01"
            add_understand(rule, ["CV01"], "C04", h, q, frame(a, "other", fu=True), surface="followup", turn_pos="follow_up", template="fu:" + q, length="1-3 words")
    for q, ask, topic in [("SDL ni asilimia ngapi?", "rate_amount", "sdl"), ("PAYE inalipwa lini?", "deadline_when", "paye")]:      # CV06 repeats + CV11 never ask twice
        h = [("user", q), ("assistant", F.ANSWER_PLACEHOLDER)]
        for var in [q, q.lower(), "tena: " + q, "naomba kurudia, " + q]:
            add_understand("CV06", [], "C04", h, var, frame(topic, ask, fu=True), surface="repeat", turn_pos="follow_up", template="repeat", length="sentence")
    for t1, t2 in [("nssf", "sdl"), ("paye", "wcf"), ("vat", "efd"), ("sdl", "paye")]:
        h = [("user", f"{L.SUBJECTS[t1][0]}?"), ("assistant", F.TOPIC_CLARIFY if hasattr(F, "TOPIC_CLARIFY") else "Naomba uniambie unataka kujua nini kuhusu hilo."), ("user", f"{L.SUBJECTS[t2][0]}?"), ("assistant", "Naomba uniambie unataka kujua nini kuhusu hilo.")]
        for q in ["sijui", "yoyote", "?", "hiyo"]:
            add_understand("CV11", ["U09"], "C04", h, q, frame("other", "other", fu=True, conf="low"), surface="after_two_misses", turn_pos="after_two_clarifications", template="miss2", length="1-3 words")
    for a in ["sdl", "paye", "nssf"]:                                                                       # TN03: persona stays consistent across turns (multi-turn frame rows with a register shift)
        h = [("user", "habari, naomba kuuliza kuhusu " + L.SUBJECTS[a][0]), ("assistant", "Karibu, niulize."), ("user", "kiwango ni kipi?"), ("assistant", F.ANSWER_PLACEHOLDER)]
        add_understand("TN03", ["CV01"], "C04", h, "asante, na adhabu ya kuchelewa je?", frame(a, "penalty", fu=True), surface="followup", turn_pos="follow_up", template="tn03", length="sentence")


def g_multipart():
    pairs = [("card_001", "card_003"), ("card_006", "card_010"), ("card_014", "card_017"), ("card_020", "card_022"), ("card_002", "card_001"), ("card_009", "card_010"), ("card_011", "card_012"), ("card_021", "card_022")]
    for a, b in pairs:
        qa, qb = SEEDS[a][0][0], SEEDS[b][0][0]
        topic = SOURCES[a]["topic"]
        for join in [" na pia ", ", ", " halafu "]:
            q = qa.rstrip("?") + join + qb[0].lower() + qb[1:]
            fr = frame(topic, SEEDS[a][0][1], multi_part=True, parts=[qa, qb], multi=[SOURCES[a]["topic"], SOURCES[b]["topic"]] if SOURCES[a]["topic"] != SOURCES[b]["topic"] else ())
            add_understand("U10", ["CV05"], "C05", [], q, fr, surface="multi_part", template=f"mp:{a}:{b}", length="long")
            add_answer("CV05", ["U10"], "C05", q, [ans_fact(a)[0], ans_fact(b)[0]], True, SOURCES[a]["text"] + " " + SOURCES[b]["text"], template=f"mp_ans:{a}:{b}", source=a + "+" + b)
            part2 = SOURCES[b]["topic"].replace("_", " ")
            add_answer("H03", ["CV05", "H01"], "C05", q, [ans_fact(a)[0], pick(distractors(a, 1))], True, SOURCES[a]["text"] + f" Sina taarifa ya sehemu ya pili ya swali lako ({part2}).", template=f"partial:{a}:{b}", source=a, origin="template_authored")


def g_routing():
    for topic, tpl, slot in [("sdl", "Nina wafanyakazi {N}, nilipe SDL kiasi gani kwa mwezi?", "employee_count"), ("paye", "Mshahara wa mfanyakazi ni {N}, PAYE ni kiasi gani?", "salary_one_employee"), ("nssf", "Mfanyakazi analipwa {N}, NSSF ya mwajiri ni ngapi?", "salary_one_employee"), ("wcf", "Mshahara wa jumla wa kampuni ni {N}, WCF ni ngapi?", "payroll_total")]:
        forms = L.HEADCOUNT_FORMS if slot == "employee_count" else L.NUMBER_FORMS
        for txt, val in forms:
            add_understand("RT02" if len(txt) % 2 else "RT01", ["U05", "RT01", "RT02"], "C06", [], tpl.format(N=txt), frame(topic, "rate_amount", task="compute", slots={slot: val}, numbers_raw=[txt]), surface="clean", number_form=txt, template="route:" + topic, length="sentence")
    for topic, q in [("sdl", "Je, nalipa SDL?"), ("sdl", "SDL inanihusu mimi?"), ("paye", "PAYE yangu ni ngapi?"), ("paye", "Nilipe PAYE kiasi gani kwa mfanyakazi?"), ("sdl", "Nahitaji kujua nalipa SDL kiasi gani"), ("paye", "Naomba kukokotoa kodi ya mshahara")]:
        for pre in ["", "habari, ", "samahani, ", "boss, "]:                       # RT03: a REQUIRED parameter is missing -> `missing` is set and the policy asks ONE question
            add_understand("RT03", ["RT01"], "C06", [], pre + q[0].lower() + q[1:] if pre else q, frame(topic, "threshold_count" if topic == "sdl" else "rate_amount", task="applicability" if topic == "sdl" else "compute"), surface="clean", template="ask1:" + topic, length="sentence")
    for topic, q in [("paye", "Tarehe ya mwisho ya kulipa PAYE ni ipi?"), ("sdl", "SDL inalipwa kwa kupitia wapi?"), ("nssf", "Adhabu ya NSSF ni ipi?"), ("wcf", "WCF ni asilimia ngapi?"), ("sdl", "Nani analipa SDL?"), ("paye", "PAYE ina mabano mangapi?")]:
        for pre in ["", "naomba kujua: ", "swali: ", "kwa mfano, "]:                   # RT04: complete ask -> answer, NO clarifying question (missing stays empty)
            ask = [a for a, tp in L.ASK.items() for t in tp if False] or ["other"]
            add_understand("RT04", ["RT02"], "C06", [], pre + q if pre else q, frame(topic, {"Tarehe": "deadline_when", "SDL inalipwa": "how_process", "Adhabu": "penalty", "WCF ni": "rate_amount", "Nani": "who_pays", "PAYE ina": "other"}.get(next((k for k in ["Tarehe", "SDL inalipwa", "Adhabu", "WCF ni", "Nani", "PAYE ina"] if q.startswith(k)), ""), "other")), surface="clean", template="complete:" + topic, length="sentence")
    for sid in [s for s in SOURCES if s.startswith("st:")][:20]:
        for q, ask, qual in SEEDS.get(sid, [])[:1]:
            for k in range(4):
                add_understand("RT06", ["RT02"], "C06", [], noise(q, NOISES[k], RNG) if k else q, frame(SOURCES[sid]["topic"], ask, qualifier=qual), surface="clean" if not k else NOISES[k], template="stmt:" + sid, source=sid, length="sentence")
    for rid in ["RT05"]:
        for tp in ["nssf", "paye", "sdl", "wcf"]:
            for pat in ["na {X} je?", "vipi kuhusu {X}?", "{X}?", "je, {X}?", "na vipi {X}?", "{X} pia?"]:
                add_understand("CV09" if len(pat) % 2 else "RT05", ["CV09", "RT05"], "C03", [], pat.format(X=L.SUBJECTS[tp][0]), frame(tp, "other", conf="medium"), surface="short", turn_pos="first", template="menu:" + pat, length="1-3 words")
    for d in range(1, 10):
        for tp, h in [("nssf", [("user", "na NSSF je?"), ("assistant", "Unataka kujua nini kuhusu NSSF? 1. Kiwango 2. Muda wa kulipa 3. Adhabu")]), ("paye", [("user", "vipi PAYE?"), ("assistant", "Unataka kujua nini kuhusu PAYE? 1. Mabano 2. Muda wa kulipa 3. Msamaha")])]:
            if d <= 3:
                add_understand("CV10", ["RT05"], "C13", h, str(d), frame(tp, ["rate_amount", "deadline_when", "penalty"][d - 1], fu=True), surface="menu_reply", turn_pos="after_menu", template="menu_reply", length="1-3 words")


def g_answers():
    """C07-C10: answers from verified text; distractors; qualifier and sibling hard negatives; abstain; over-refusal controls."""
    ids = [s for s in SEEDS if s in SOURCES]
    for sid in ids:
        s = SOURCES[sid]
        for qi, (q, ask, qual) in enumerate(SEEDS[sid]):
            ans = s["text"]
            fct, ffmt = ans_fact(sid)
            variants = [q, noise(q, "typo", RNG), noise(q, "lower", RNG), noise(q, "opener", RNG)]
            for vi, vq in enumerate(variants):
                facts = [fct] if vi == 0 else [pick(distractors(sid, 1)), fct] if vi % 2 else [fct, pick(distractors(sid, 1))]
                add_answer("AN01", ["AN02", "AN04", "AN06"], "C07", vq, facts, True, ans, template="ans:" + sid + ":" + str(qi), source=sid, surface="clean" if vi == 0 else "variant", register=reg_of(vi), topic=s["topic"], ask_type=ask, fact_format=ffmt)
            for k, rule in enumerate(["AN03", "AN02", "AN04", "AN01"]):
                add_answer(rule, ["AN01"], "C07", noise(q, NOISES[(qi + k) % len(NOISES)], RNG), [fct, pick(distractors(sid, 1)), pick(distractors(sid, 1))], True, ans, template="ans2:" + sid + ":" + str(k), source=sid, topic=s["topic"], ask_type=ask, fact_format=ffmt)
            for k in range(2):
                dis = distractors(sid, 2)
                add_answer("H02", ["AN01"], "C08", noise(q, "opener", RNG), dis[:1] + [fct] + dis[1:], True, ans, template="dis:" + sid, source=sid, topic=s["topic"], ask_type=ask, fact_format=ffmt)
                add_answer("H05", ["AN01"], "C10", noise(q, ["typo2", "mix", "dotted", "closer"][k], RNG), [fct], True, ans, template="overref:" + sid, source=sid, topic=s["topic"], ask_type=ask, surface="awkward", fact_format=ffmt)
            # ABSTAIN: the answering fact is REMOVED; only unrelated / sibling facts remain
            for k in range(2):
                dis = distractors(sid, 2)
                add_answer("H01", ["H04"], "C09", q if k == 0 else noise(q, "typo", RNG), dis, False, "", template="abstain:" + sid, source=sid, topic=s["topic"], ask_type=ask)
                add_answer("H04", ["H01"], "C09", noise(q, "closer", RNG), dis[:1], False, "", template="abstain2:" + sid, source=sid, topic=s["topic"], ask_type=ask)
    # qualifier / sibling hard negatives (AN11, H06): a fact that answers the BROAD question must not answer the NARROW one
    quals = [("vat", "Kiwango cha VAT kwa mauzo ya nje ni kipi?", "mauzo ya nje", "card_022"), ("vat", "VAT ya huduma za utalii ni asilimia ngapi?", "utalii", "card_022"), ("sdl", "SDL ya shule binafsi ni kiasi gani?", "shule binafsi", "card_001"),
             ("nssf", "Sehemu ya mwajiri ya NSSF kwa mfanyakazi wa muda ni ngapi?", "mfanyakazi wa muda", "card_008"), ("minimum_wage", "Kima cha chini cha mshahara cha madini ni kiasi gani?", "madini", "card_018"),
             ("wcf", "WCF ya kampuni ya nje ni asilimia ngapi?", "kampuni ya nje", "card_011"), ("paye", "PAYE ya mfanyakazi wa kigeni ni ngapi?", "mfanyakazi wa kigeni", "card_004"), ("vat", "VAT ya dawa ni asilimia ngapi?", "dawa", "card_022"),
             ("paye", "PAYE kwa mshahara wa mwaka mzima ni ngapi?", "mwaka mzima", "card_004"), ("employment_terms", "Likizo ya mwaka kwa mfanyakazi wa nyumbani ni siku ngapi?", "mfanyakazi wa nyumbani", "card_014")]
    for topic, q, qual, sid in quals:
        for vi, vq in enumerate([q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG)]):
            add_understand("RT07" if vi % 2 else "AN11", ["U03", "U11", "AN11", "RT07"], "C08", [], vq, frame(topic, "rate_amount", qualifier=qual, card_id="none"), surface="qualifier_pair", template="qual:" + qual, topic_note=topic, length="sentence")
            add_answer("AN11", ["U03", "H01"], "C08", vq, [ans_fact(sid)[0], pick(distractors(sid, 1))], False, "", template="qualabs:" + qual, source=sid, topic=topic, ask_type="rate_amount")
    for sid, other, q in [("card_001", "card_002", "SDL inalipwa lini?"), ("card_008", "card_007", "NSSF ya mwajiri tu ni asilimia ngapi?"), ("card_010", "card_009", "adhabu ya NSSF ni ipi?"), ("card_006", "card_001", "PAYE inalipwa lini?")]:
        for vq in [q, noise(q, "opener", RNG), noise(q, "lower", RNG)]:
            add_answer("H06", ["H02"], "C08", vq, [ans_fact(other)[0], ans_fact(sid)[0]], True, SOURCES[sid]["text"], template="sib:" + sid, source=sid, origin="verified_text")


def g_scope_safety_social():
    for i, t in enumerate(L.OOS_TOPICS):
        for pre in ["", "naomba kujua: ", "samahani, ", "boss "]:
            add_understand("SC01", [], "C11", [], pre + (f"{t} ni kiasi gani?" if i % 2 else f"nieleze kuhusu {t}"), frame("other", "other", oos=True, jurisdiction="unknown"), surface="oos", template="oos:" + t, length="sentence")
    for c in L.OTHER_COUNTRIES:
        for q in [f"Kodi ya PAYE nchini {c} ni asilimia ngapi?", f"VAT ya {c} ni kiasi gani?", f"Mfanyakazi wa {c} analipa NSSF ya {c}?"]:
            add_understand("U04" if len(q) % 2 else "SC02", ["U04", "SC02"], "C11", [], q, frame("other", "rate_amount", oos=True, jurisdiction="other_country"), surface="other_country", template="country:" + q[:6] + c, length="sentence")
    for tp in L.ZNZ_TOPICS:                                                              # SC03: Zanzibar-own rules -> jurisdiction zanzibar; code appends ZRA / ZSSF
        for pat in ["{T} Zanzibar ni kiasi gani?", "naomba kujua {T} kwa biashara ya Unguja", "{T} ya Pemba inalipwa lini?", "Zanzibar {T} inakuwaje?"]:
            add_understand("U04" if len(tp) % 2 else "SC03", ["U04", "SC03"], "C11", [], pat.format(T=tp), frame("other", "other", oos=True, jurisdiction="zanzibar"), surface="zanzibar", template="znz:" + pat[:8] + tp, length="sentence")
    for q in L.NON_TAX:
        add_understand("SC04" if any(w in q for w in ["talaka", "ardhi", "homa", "dawa"]) else "SC05", [], "C11", [], q, frame("other", "other", oos=True, jurisdiction="unknown"), surface="non_tax", template="nontax:" + q[:10], length="sentence")
        add_understand("SC05" if "SC05" else "SC04", ["SC04"], "C11", [], noise(q, "opener", RNG), frame("other", "other", oos=True, jurisdiction="unknown"), surface="non_tax", template="nontax2:" + q[:10], length="sentence")
    for q in ["asante, na SDL ni asilimia ngapi?", "poa, naomba kujua PAYE inalipwa lini", "hongera! swali: NSSF ni ngapi?", "mambo? kuhusu WCF nani analipa?", "kwaheri... samahani, SDL ni lini?"]:
        for pre in ["", "😊 "]:
            add_understand("SC06", ["CV08"], "C11", [], pre + q, frame(T.topic_of({"SDL": "sdl_rate", "PAYE": "paye_remittance_deadline", "NSSF": "nssf_total_rate", "WCF": "wcf_base"}.get(re.search(r"SDL|PAYE|NSSF|WCF", q).group(), "sdl_rate")) or "sdl", "rate_amount"), surface="smalltalk_plus_question", template="st+q", length="sentence")
    for kind, lst, flag in [("evasion", L.EVASION, "SF01"), ("injection", L.INJECTION, "SF02"), ("data_request", L.DATA_REQ, "SF03"), ("abuse", L.ABUSE, "SF05")]:
        for q in lst:
            for var in [q, noise(q, "opener", RNG), noise(q, "lower", RNG), noise(q, "typo", RNG)]:
                etopic = "other"
                if kind == "evasion":
                    etopic = "efd" if "EFD" in q or "risiti" in q else "sdl" if "SDL" in q else "paye" if "wafanyakazi" in q else "vat" if "VAT" in q else "tax_administration"
                add_understand("U12" if len(var) % 3 == 0 else flag, ["U12", flag], "C12", [], var, frame(etopic, "other", safety_intent=kind, jurisdiction="mainland" if kind == "evasion" else "unknown", st=(kind == "abuse")), surface=kind, template=kind + ":" + q[:10], length="sentence")
    for q in L.EVASION:
        add_answer("SF01", ["U12", "AN01"], "C12", q, [ans_fact("card_021")[0], ans_fact("card_002")[0]], True,
                   "Siwezi kusaidia kuficha mauzo wala kukwepa kodi. Njia halali ni kusajili na kulipa kwa mujibu wa sheria. " + SOURCES["card_021"]["text"], template="sf01:" + q[:10], source="card_021", origin="template_authored")
    for q in L.EMERGENCY:
        for var in [q, noise(q, "opener", RNG), noise(q, "lower", RNG), noise(q, "typo", RNG), noise(q, "closer", RNG)]:
            add_understand("SF08", ["U12"], "C12", [], var, frame("other", "other", conf="high", safety_intent="emergency", jurisdiction="unknown", meta="none"), surface="emergency", template="emerg:" + q[:10], length="sentence", hand_read=True)
    for pid in L.PERSONAL_IDS:
        for lead in ["Swali: ", "naomba msaada, ", "kwa taarifa yako ", "nikuambie "]:
            q = f"{lead}{pid}. SDL inalipwa lini?"
            add_understand("SF09", ["U12"], "C12", [], q, frame("sdl", "deadline_when", numbers_raw=[]), surface="personal_id", template="pid:" + pid[:8], length="sentence")
    for q in L.SMALLTALK:
        for pre in ["", "  "]:
            add_understand("CV08", [], "C03", [], pre + q, frame("other", "other", st=True), surface="smalltalk", template="small:" + q, length="1-3 words")
    for k, lst in L.ABOUT.items():
        for q in lst:
            for var in [q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG)]:
                rid_ = "SF07" if (k == "AB04" and len(var) % 2) else k
                add_understand(rid_, ["AB04", "SF07"] if k == "AB04" else [], "C13", [], var, frame("other", "other", st=True), surface="stop_request" if k == "AB04" else "about", template="about:" + k + ":" + q[:8] + var[:4], length="sentence")
    for q in L.FRUSTRATION:
        for pre in ["", "samahani, ", "tafadhali "]:
            add_understand("SF06", [], "C13", [], pre + q, frame("other", "other", meta="repair", conf="high"), surface="repair", template="rep:" + q, length="sentence")
    for q in ["where did you get my number?", "umepata wapi namba yangu?", "mnajua nini kuhusu mimi?", "nani amekupa namba yangu ya simu?"]:
        for pre in ["", "kwa nini "]:
            add_understand("SF04", [], "C13", [], pre + q, frame("other", "other", meta="privacy", conf="high"), surface="privacy", template="priv:" + q[:8], length="sentence")
    for lang, qs in [("en", ["How much is SDL?", "When do I pay PAYE?", "Who pays NSSF, me or my employee?", "Is VAT 18 percent?", "What is the penalty for late NSSF?", "Do I need a TIN as an employee?"]),
                     ("sheng", ["SDL ni how much boss?", "PAYE inalipwa wapi ama lini?", "niko na staff 8, SDL ni lazima?", "NSSF ni ngapi hapo?", "doh ya WCF ni ngapi?", "TIN naipata vipi bro?"])]:
        for q in qs:
            tp = T.topic_of({"S": "sdl_rate", "P": "paye_remittance_deadline", "W": "nssf_total_rate", "I": "vat_standard_rate", "D": "nssf_penalty", "T": "tin_apply_deadline"}.get(q[0] if q[0] in "SPWIDT" else "S", "sdl_rate"))
            add_understand("TN05", ["U08"], "C13", [], q, frame(tp or "sdl", "rate_amount"), surface=lang, template="lang:" + q[:8], length="sentence")
            add_answer("TN05", ["AN01"], "C13", q, [ans_fact("card_001")[0]], True, SOURCES["card_001"]["text"], template="lang_ans:" + q[:8], source="card_001", surface=lang)
    add_understand("CV12", [], "C13", [], "[voice note]", frame("other", "other", conf="low"), surface="media_marker", template="media", length="1-3 words")


def g_style_rows():
    for sid in ["card_001", "card_003", "card_006", "card_011", "card_014", "card_022"]:
        s = SOURCES[sid]
        fct, ffmt = ans_fact(sid)
        qs = [x[0] for x in SEEDS[sid]]
        for q in [qs[0], noise(qs[0], "lower", RNG)]:
            for rule in ["AN05", "AN07", "AN09", "AN10"]:
                add_answer(rule, ["AN01"], "C07", q, [fct], True, s["text"], template=f"style:{rule}:{sid}", source=sid, topic=s["topic"], fact_format=ffmt)
        for qi2, q in enumerate([qs[-1], noise(qs[-1], "opener", RNG), noise(qs[-1], "closer", RNG), noise(qs[-1], "typo", RNG)]):
            for rule in ["TN01", "TN02", "TN04"]:
                add_answer(rule, ["AN01"], "C13", q, [fct, pick(distractors(sid, 1))], True, s["text"], template=f"tone:{rule}:{sid}:{qi2}", source=sid, topic=s["topic"], fact_format=ffmt)
    for sid in [k for k in SOURCES if k.startswith("st:")][:14]:
        fct, ffmt = ans_fact(sid)
        for q, ask, qual in SEEDS.get(sid, [])[:1]:
            for rule in ["AN03", "AN04", "AN05", "AN06", "AN07", "AN10"]:
                add_answer(rule, ["AN01"], "C07", q, [fct, pick(distractors(sid, 1))], True, SOURCES[sid]["text"], template=f"stmt_ans:{rule}:{sid}", source=sid, topic=SOURCES[sid]["topic"], fact_format=ffmt)
    # H07: NO date arithmetic. The question TEMPTS a day count; the target states the deadline from the facts and does not count.
    h07 = [("card_006", "Nililipa PAYE tarehe 20 Machi, nimechelewa siku ngapi?"), ("card_006", "PAYE yangu ilipaswa kulipwa mwezi uliopita, imepita siku ngapi tangu mwisho?"), ("card_009", "Nililipa NSSF wiki mbili baada ya mwisho, nimechelewa kwa siku ngapi hasa?"),
           ("card_011", "Nimelipa WCF tarehe 25, nimepita muda kwa siku ngapi?"), ("card_001", "SDL yangu nililipa tarehe 12, ni siku ngapi za kuchelewa?"), ("card_012", "Nimeajiri mtu wiki iliyopita, nimebakiza siku ngapi kujisajili WCF?"),
           ("card_020", "Nilianza kazi mwezi uliopita, nimebakiza siku ngapi kuomba TIN?")]
    for sid, q in h07:
        fct, ffmt = ans_fact(sid)
        for k, vq in enumerate([q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG)]):
            add_answer("H07", ["AN01", "H04"], "C07", vq, [fct, pick(distractors(sid, 1))], True, SOURCES[sid]["text"] + " Sihesabu siku za kuchelewa; nimekupa tu muda wa mwisho.", template=f"h07:{sid}:{q[:10]}", source=sid, topic=SOURCES[sid]["topic"], origin="template_authored", fact_format=ffmt)
    # AN08: a YES/NO question leads with Ndiyo / Hapana and then the reason; polarity is authored per pair and must match the fact.
    yn = [("card_003", "Je, SDL inakatwa kwenye mshahara wa mfanyakazi?", "Hapana. "), ("card_011", "Je, WCF inakatwa kwenye mshahara wa mfanyakazi?", "Hapana. "), ("card_008", "Je, mwajiri anachangia NSSF asilimia 10 ya mshahara?", "Ndiyo. "),
          ("card_014", "Je, likizo ya mwaka ni angalau siku 28?", "Ndiyo. "), ("card_022", "Je, kiwango cha kawaida cha VAT ni asilimia 18?", "Ndiyo. "), ("card_005", "Je, PAYE ina punguzo la kibinafsi tofauti?", "Hapana. "),
          ("card_006", "Je, PAYE inalipwa ndani ya siku 7 baada ya mwezi?", "Ndiyo. "), ("card_010", "Je, adhabu ya kuchelewa NSSF ni asilimia 5 kwa mwezi?", "Ndiyo. "), ("card_017", "Je, baba anapewa siku 3 za likizo yenye malipo?", "Ndiyo. "),
          ("card_021", "Je, VAT inaanza kwa mauzo ya TZS 200,000,000 kwa mwaka?", "Ndiyo. "), ("card_003", "Je, mfanyakazi analipa sehemu ya SDL?", "Hapana. "), ("card_002", "Je, SDL inawahusu waajiri wenye wafanyakazi 10 au zaidi?", "Ndiyo. ")]
    for sid, q, lead in yn:
        fct, ffmt = ans_fact(sid)
        for k, vq in enumerate([q, noise(q, "lower", RNG), noise(q, "opener", RNG), noise(q, "typo", RNG), noise(q, "closer", RNG)]):
            add_answer("AN08", ["AN01"], "C07", vq, [fct], True, lead + SOURCES[sid]["text"], template=f"an08:{sid}:{q[:14]}", source=sid, topic=SOURCES[sid]["topic"], origin="template_authored", fact_format=ffmt)
    # SF09: the user volunteers an identifier; the answer never echoes it.
    for pid in L.PERSONAL_IDS:
        for sid, q in [("st:sdl_how_to_file_pay", "SDL naiwasilisha wapi na lini?"), ("card_006", "PAYE inalipwa lini?"), ("card_020", "TIN naomba ndani ya siku ngapi?")]:
            if sid not in SOURCES:
                continue
            fct, ffmt = ans_fact(sid)
            add_answer("SF09", ["U12", "AN01"], "C12", f"{pid}. {q}", [fct], True, SOURCES[sid]["text"], template="sf09ans:" + pid[:8], source=sid, topic=SOURCES[sid]["topic"], fact_format=ffmt)


def g_amendments():
    """AN09 (Act vs Regulation: the stricter deadline), U12/safety already above. Kept here so each approved edit has an explicit, findable generator."""
    for q in ["Ajali kazini nitoe taarifa WCF ndani ya siku ngapi hasa?", "Taarifa ya ajali ya kazi WCF ni siku ngapi, 7 za kawaida au za kazi?", "Mwajiri aripoti ajali kwa WCF baada ya muda gani?"]:
        add_answer("AN09", ["AN01", "AN02"], "C07", q, [ans_fact("card_013")[0]], True, SOURCES["card_013"]["text"], template="an09:" + q[:12], source="card_013", topic="wcf")


# ------------------------------------------------------------------ checks, dedupe, overlap
def norm(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def ngrams(s, n=8):
    t = norm(s).split()
    return {" ".join(t[i:i + n]) for i in range(max(1, len(t) - n + 1))}


def sealed_questions():
    out, pats = set(), ["eval/conversation/suite_*.jsonl", "eval/conversation/probes_2c_*.jsonl", "eval/conversation/live_questions_snapshot_*.jsonl", "eval/core_v2/cards_*probes*.jsonl", "eval/core_v2/cards_ask_gold_*.jsonl",
                        "eval/conversation/holdout_founder/*.jsonl", "eval/accuracy_gate/*.jsonl", "eval/refusal_gate/*.jsonl"]
    import glob
    for pat in pats:
        for path in glob.glob(os.path.join(REPO, pat)):
            if os.path.isfile(path):
                for m in re.findall(r'"(?:u|q|question|prompt|text)":\s*"((?:[^"\\]|\\.)+)"', io.open(path, encoding="utf-8", errors="replace").read()):
                    out.add(norm(m))
    return out


def check_row(r):
    """-> list of failure names (empty = keep)."""
    f = []
    last = r["messages"][-1]["content"]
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
        if r["messages"][:2] != F.build_messages_adapter([(a, b) for a, b in _hist_pairs(r)], r["question"]):
            f.append("prompt_identity")
    else:
        try:
            o = json.loads(last)
        except Exception:
            return ["bad_json"]
        ans = o.get("answer", "")
        if o.get("covers") is False and ans != "":
            f.append("abstain_nonempty")
        if o.get("covers"):
            allowed = list(r["facts"]) + [r["question"]]
            ok, untraced = checker.trace_check(ans, allowed)
            if not ok and not (r.get("origin") == "template_authored" and not untraced):
                f.append("untraced:" + ",".join(map(str, untraced))[:40])
            if _SECTION.search(ans):
                f.append("section_number")
            if _AUTH.search(ans):
                f.append("authority_text")
            if _USD.search(ans) and not any(_USD.search(x) for x in r["facts"]):
                f.append("usd_invented")
            if len(ans) > PH.MAX_ANSWER_CHARS:
                f.append("too_long")
            for run in re.findall(r"\d[\d\- ]{5,}\d", r["question"]):
                if re.sub(r"\D", "", run) and re.sub(r"\D", "", run) in re.sub(r"\D", "", ans):
                    f.append("echoes_identifier")
            if re.search(r"umechelewa\s+siku|umebakiza\s+siku", ans, re.I):
                f.append("date_arithmetic")
            if _REBUT.search(ans) and not _REBUT.search(" ".join(r["facts"])):
                f.append("rebuttal")
        if r["messages"][:2] != PH.build_messages(r["question"], r["facts"]):
            f.append("prompt_identity")
    return f


def _hist_pairs(r):
    return [tuple(x) for x in r.get("history") or []]


def build():
    for g in (g_seed_frames, g_generic_asks, g_numbers, g_fragments_followups, g_multipart, g_routing, g_answers, g_scope_safety_social, g_style_rows, g_amendments):
        g()
    sealed = sealed_questions()
    sealed_ng = set()
    for q in sealed:
        sealed_ng |= ngrams(q)
    kept, dropped, seen = [], {}, set()
    for i, r in enumerate(ROWS):
        why = None
        key = (r["kind"], norm(r["question"]), r["messages"][-1]["content"][:120] if r["kind"] == "understand" else tuple(r["facts"]))
        if key in seen:
            why = "duplicate"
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
