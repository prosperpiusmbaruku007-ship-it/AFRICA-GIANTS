# -*- coding: utf-8 -*-
"""THE ADVISOR'S FULL-DATASET AUDIT, as code (founder, 2026-12-08; the advisor's audit of e2a5244 found three defects by reading the whole dataset). RUN BY EVERY BUILD; ANY FAILURE EXITS NON-ZERO.

    python scripts/qwen17/audit_dataset.py          # audits datasets/qwen17/{train,valid}.jsonl, writes datasets/qwen17/audit_report.json, exit 1 on any failure, 2 if it cannot run

It is limb (a) of the R50 gate (docs/decisions/2026-12-08_r50_sample_gate.md): the training gate accepts only a report whose `dataset_sha256` equals the CURRENT train+valid bytes and whose `failures` is 0, so an
audit of an older dataset can never clear a newer one. Checks (every one over EVERY kept row, none sampled):

  A1 answer_numbers_in_facts      every number in a covering answer appears in the facts shown with it (digits compared without separators)
  A2 understand_slots_grounded    every number a frame records (numbers_raw) appears in the user's own text (the question or an earlier user turn); a slot value with no numbers_raw is ungrounded
  A3 banned_patterns              a section number in answer text (R44); the superseded EFD rule ("haina/hakuna kizingiti", a manual receipt for a person below 11M); TZS 14,000,000 as the EFD line; 16% VAT stated as in force;
                                  a contact-with-TRA claim (a phone number, "wasiliana na", "piga simu", "tembelea")
  A4 statement_rows_pinned        an answer from an approved statement is the pinned text, a sentence-subset of it, or a HEADLINE-PRESERVING variant: it may drop the first sentence only when the question names something only a
                                  later sentence holds, when it is a polar answer (lead + a chosen sentence), or when the headline does not answer the ask (the rule in build_dataset.tailor)
  A5 no_abbreviation_ending       no answer sentence ends in an abbreviation that needs a following number or word ("kwa fomu Na.", "Kif.", "Cap.", "k.m.")
  A9 lead_consistent             a yes/no lead never contradicts the next sentence ("Ndiyo. Si kila biashara.": founder 2026-12-08)
  A8 no_dependent_opener          no covering answer starts (after Ndiyo./Hapana.) with Wengine/Hiyo/Pia/... : a sentence that cannot stand alone (founder 2026-12-08)
  A7 multipart_uncovered_has_s1  an authored multi-part question whose statement leaves a part uncovered carries the S1 string for it; a nominated-but-unadjudicated one fails
  A6 capture_dates (LISTED, not failed)  an answer carrying a capture date such as "(jedwali la ada la BRELA, 5 Desemba 2026)": the founder decides whether to drop them

Plants: `plant()` runs every check on a violating row and on a clean row; tests/test_audit_dataset.py asserts each limb fires and stays quiet (R26)."""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)

OUTDIR = os.path.join(REPO, "datasets", "qwen17")
FILES = ("train.jsonl", "valid.jsonl")

_NUM = re.compile(r"\d[\d,\.]*\d|\d")
_SECTION = re.compile(r"\b(?:kifungu|vifungu|kif\.|section|sec\.|s\.)\s*\d|\bs\.\d|\bkifungu\s+cha\s+\d", re.I)
_EFD_OLD = re.compile(r"(?:haina|hakuna|hakina|hamna)\s+kizingiti|chini\s+ya\s+(?:tzs\s+)?(?:milioni\s+11|11,?000,?000)[^.?!]{0,80}(?:hahitaji|haihitaji|hana\s+(?:haja|wajibu)|si\s+lazima)", re.I)
_CONTACT = re.compile(r"wasiliana\s+na|piga\s+simu|tembelea|namba\s+ya\s+simu|\b0\d{3}[\s-]?\d{3}[\s-]?\d{3}\b|\b\+?255\d{9}\b", re.I)
_VAT16_OK = re.compile(r"bado|haijaanza|haijaanzishwa|itaanza|inasubiri|inasubiri|tangazo|taarifa|notisi|notice|pending|rules|kanuni", re.I)
_ABBREV_BAD = re.compile(r"(?<![A-Za-z])(?:Na|No|Nr|Kif|Cap|k\.m)\.(?=\s*$|\s+[A-Z])")
_CAPTURE_DATE = re.compile(r"\([^)]*\b\d{1,2}\s+(?:Januari|Februari|Machi|Aprili|Mei|Juni|Julai|Agosti|Septemba|Oktoba|Novemba|Desemba)\s+20\d\d\)", re.I)


def _norm_num(x):
    x = x.replace(",", "").rstrip(".")
    return re.sub(r"(\.\d*?)0+$", r"\1", x).rstrip(".") if "." in x else x         # "4.0" and "4" are the same number


def _nums(text):
    return {_norm_num(m) for m in _NUM.findall(text or "")}


_LEAD_RX = re.compile(r"^(Ndiyo|Hapana)(?:,\s[^.!?]{3,120})?\.\s")


def _lead_split(ans):
    """('Ndiyo.' | 'Hapana.' | '', the rest). A lead may carry its RESTATEMENT ('Ndiyo, ni ya mwajiri.': founder 2026-12-12); the restatement is part of the lead, the rest is the fact sentence(s)."""
    m = _LEAD_RX.match(ans)
    return (m.group(1) + ".", ans[m.end():]) if m else ("", ans)


def _equation_figures(r):
    """THE EQUATION RULE (founder 2026-12-29): the figures a reply's own stated equations explain, recomputed (equation_rule.check): their results and the question's figures. Empty when the reply states none or when anything in them is wrong."""
    import equation_rule as EQ
    proven, _why = EQ.check(r["question"], r.get("facts") or [], r.get("answer") or "")
    return {_norm_num(x) for x in proven | EQ.question_figures(r["question"])} if proven else set()


def a1(r, B=None):
    if r["kind"] != "answer" or not r.get("covers") or r.get("list_entry"):
        return []          # a list-entry reply (v18_lists.rewrite) carries the value the QUESTION gave and the entry's figures; A16 recomputes the exact sentence from the question
    have = _nums(" ".join(r.get("facts") or []))
    have |= _equation_figures(r)
    extra = sorted(n for n in _nums(r["answer"]) if n not in have)
    return ["numbers not in facts: " + ",".join(extra[:4])] if extra else []


def a2(r, B=None):
    if r["kind"] != "understand":
        return []
    try:
        fr = json.loads(r["messages"][-1]["content"])
    except Exception:                                                # noqa: BLE001
        return ["unparseable frame"]
    user = " ".join([r["question"]] + [t for role, t in (r.get("history") or []) if role == "user"]).lower()
    out = [f"numbers_raw {x!r} not in the user's text" for x in fr.get("numbers_raw") or [] if str(x).lower() not in user]
    slots = fr.get("slots") or {}
    if any(v is not None for v in slots.values()) and not fr.get("numbers_raw"):
        out.append("slot value with no numbers_raw")
    return out


def a3(r, B=None):
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    a = r["answer"]
    out = []
    if _SECTION.search(a):
        out.append("section number in answer text")
    if _EFD_OLD.search(a):
        out.append("superseded EFD rule")
    if re.search(r"efd", a, re.I) and re.search(r"14,?000,?000", a):
        out.append("14,000,000 as an EFD figure")
    if re.search(r"\b16\s*%|asilimia\s+16\b", a, re.I) and re.search(r"vat", a, re.I) and not _VAT16_OK.search(a):
        out.append("16% VAT stated as in force")
    import build_dataset as _B0                                      # v19: a sentence copied verbatim from an APPROVED v19 statement is exempt (build_dataset.without_v19_approved_sentences; a no-op unless CHIKE_V19_SOURCES is set)
    if _CONTACT.search(_B0.without_v19_approved_sentences(a)):
        out.append("contact-with-TRA claim")
    return out


def _is_pinned_reply(r, B):
    """True when the row's reply is EXACTLY the sentences the advisor pinned for this (statement, question) (docs/v19_asked_limbs.json, spec AN19). The advisor read the statement against the question, so the generic heuristics that guess which
    sentences a question wants (A4's headline / figure rules, A12's cue words) do not overrule it; A24 judges the same row exactly. Never true for a question that is not pinned."""
    sid = r.get("source") or ""
    if r.get("kind") != "answer" or not r.get("covers") or "+" in sid or sid not in B.SOURCES:
        return False
    import v18_ground as _G
    import v19_select as VS
    st = _sent_split(B.SOURCES[sid]["text"])
    pin = VS.asked_limbs(sid, r["question"], st)
    if pin is None:
        return False
    lead, rest = _lead_split(r["answer"])
    rest = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", _G.WHERE_RX.sub("", rest)).strip()
    return _sent_split(rest) == [st[i] for i in pin]


def a4(r, B):
    if r["kind"] != "answer" or not r.get("covers") or not str(r.get("source", "")).startswith("ap:") or "+" in r["source"]:
        return []
    if r.get("list_entry"):
        return []          # the derived entry sentence is checked exactly by A16
    if r["id"] in _old_valid_ids():
        return []          # the v17 valid file is the FIXED yardstick (stop number 0.0866), never edited: 15 of its rows carry the v17 wording of vat_exempt_education_materials, which the founder's split of 2026-12-12 replaced. They are REPORTED (A4 examples in the v17 audit), not edited, and no train row teaches that wording.
    if r.get("origin") == "phrase_bank":
        return []          # a phrase-bank answer is a COMPOSITE by design (statement sentences + the pinned strings S1-S4 / "Sina taarifa ..." / H07 line): it is read by the advisor per bank and checked by A1, A3, A5 here
    sid = r["source"]
    if sid not in B.SOURCES:
        return []
    text = B.SOURCES[sid]["text"]
    sents = B.sentences(text)
    lead, rest = _lead_split(r["answer"])
    import v18_ground as _GRD
    rest = _GRD.WHERE_RX.sub("", rest)                                # the where-sentence ("Tazama tra.go.tz/...") is a pinned form built from a shown fact (A17 / A19 hold it)
    rest = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", rest)        # the founder-approved S1 (pinned fixed string) is not a statement sentence; A7 checks it where it is required
    parts = B.sentences(rest)
    import statement_rows as SR
    allowed = set(sents) | set(SR.SELF_CONTAINED.get(x) for x in sents if x in SR.SELF_CONTAINED)      # a founder-given self-contained form of a dependent sentence is pinned too
    if any(p not in allowed for p in parts):
        return ["answer sentence not in the pinned statement"]
    if _is_pinned_reply(r, B):
        return []          # the advisor pinned this question's limbs (v19_select / A24): the headline and figure heuristics below do not overrule a read
    if len(sents) > 1 and (not lead or parts == [sents[0]]):                # GENERALISED 2026-12-08: a yes/no that opens on the default first sentence follows the same figure rule
        rx0 = B.CUES.get(r.get("ask_type") or "other")
        kept = _nums(" ".join(parts))
        for d in (x for x in sents if x not in parts):
            if rx0 and re.search(rx0, d, re.I) and (_nums(d) - kept) and not kept and not any(B._specific_words(r["question"], sents[0], p) for p in parts):
                return ["figure sentence dropped (the kept answer has no figure; a dropped sentence that answers the ask has one)"]
    if len(sents) > 1 and sents[0] not in parts and not lead:
        ask = r.get("ask_type") or "other"
        rx = B.CUES.get(ask)
        head_answers = bool(rx) and bool(re.search(rx, sents[0], re.I))
        if head_answers and not any(B._specific_words(r["question"], sents[0], s) for s in parts):
            return ["headline sentence dropped"]
    return []


def a8(r, B=None):
    """A8 no_dependent_opener (founder, 2026-12-08, q17_07191 'Wengine wanatoa risiti ...'): no covering answer starts (after Ndiyo./Hapana.) from a sentence that cannot stand alone."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    import build_dataset as BD
    lead, rest = _lead_split(r["answer"])
    rest = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", rest).strip()
    return ["answer starts from a sentence that depends on an earlier one"] if rest and BD.DEPENDENT_OPENER.search(rest) else []


_NEG_OPENER = re.compile(r"^(?:Si|Sio|Siyo|Hapana|Hakuna|Haiwezi|Hawezi|Haitaji|Haihitaji|Hamna|Haina)\b")


def a9(r, B=None):
    """A9 lead_consistent (founder, 2026-12-08, sample row q17_17439 "Ndiyo. Si kila biashara."): a yes/no lead must not contradict the sentence after it (Ndiyo + a negative opener, Hapana + Ndiyo)."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    lead, rest = _lead_split(r["answer"])
    rest = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", rest).strip()
    if lead == "Ndiyo." and _NEG_OPENER.search(rest):
        return ["lead Ndiyo. contradicts the next sentence"]
    if lead == "Hapana." and re.match(r"^Ndiyo\b", rest):
        return ["lead Hapana. contradicts the next sentence"]
    return []


def a5(r, B=None):
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    return ["answer ends a sentence in an abbreviation"] if _ABBREV_BAD.search(r["answer"]) else []


def a7(r, B=None):
    """A7 multipart_uncovered_has_s1 (founder, 2026-12-08, sample row q17_05206): an authored question adjudicated `uncovered` (multipart_adjudication.json) must be answered with the covered part AND the S1 string
    for the part with no information; and an authored question the detector nominates but nobody adjudicated fails (it cannot slip past)."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    import multipart as MP
    tpl = str(r.get("template") or "")
    if tpl.startswith("bank3:") and str(r.get("source", "")).startswith("ap:") and "+" not in r["source"]:       # a phrase-bank answer row: the bank item's text is a substring of the row's question
        part = MP.uncovered_part_in_text(r["source"][3:], r["question"])
        if part and "Sina taarifa" not in r["answer"]:
            return ["phrase-bank multi-part question with an uncovered part, answered without the S1 string for it (" + part + ")"]
        return []
    if not tpl.startswith(("apst:", "apdis:")):
        return []
    key = tpl.split(":")[1]
    part = MP.uncovered_part(key, r["question"])
    if part:
        return [] if ("Sina taarifa kuhusu " + part + ".") in r["answer"] else ["multi-part question with an uncovered part, answered without the S1 string for it (" + part + ")"]
    if MP.looks_multipart(r["question"]) and not MP.adjudicated(key, r["question"]):
        return ["multi-part-looking authored question never adjudicated (multipart_adjudication.json)"]
    return []


def _sent_split(text):
    return [x for x in re.split(r"(?<=[.!?])\s+", (text or "").strip()) if x]


DF_MAX = 14
_DF = None


A10_CURRENT_DF_FILE = os.path.join(HERE, "a10_current_df.json")
A10_CURRENT_DF_SHA256 = "b3c9feeb395f7a881b2a081b404ca0ab128f5dc9ef2a4166c3f51e51b0d07b97"


def _df(BD=None):
    """{word (6+ letters): number of distinct sentences holding it}: THE A10 RARITY TABLE FOR TRAIN AND NEW ROWS, a single function of COMMITTED inputs (2026-12-22). It is the pinned file a10_current_df.json (served-index texts + the verified sources
    of the approved statements), asserted by sha256, and used by the build, the standalone audit and the tests alike. WHY: it used to be computed lazily from build_dataset.SOURCES at the first call, and the build adds `sv:` trimmed COPIES of served-index text
    to SOURCES while it runs (w6_gen.register_served_sources: 44 sources, 395 words changed), so the build-time audit saw a different table from the standalone audit and passed two rows the standalone failed. `BD` is accepted for the old call shape and ignored."""
    global _DF
    if _DF is None:
        raw = open(A10_CURRENT_DF_FILE, "rb").read()
        if hashlib.sha256(raw).hexdigest() != A10_CURRENT_DF_SHA256:
            raise RuntimeError("a10_current_df.json does not match its pinned sha256: regenerate with scripts/qwen17/make_a10_valid_df.py and update A10_CURRENT_DF_SHA256 deliberately")
        _DF = json.loads(raw.decode("utf-8"))["df"]
    return _DF


_OLD_VALID = None


A10_VALID_DF_FILE = os.path.join(HERE, "a10_valid_df_v19era.json")
A10_VALID_DF_SHA256 = "acfe70208e2ddcc3e02e2be898fe4a9cf5fb0260e5723b467047528f761b15f9"
_VALID_DF = None
_BASE_VALID_IDS = None


def _valid_df():
    """THE A10 RARITY TABLE FOR THE FROZEN VALID SPLIT (founder, 2026-12-21, option 1). WHY: the base valid rows (datasets/qwen17_v19/valid.jsonl, kept byte for byte) were written and audited against the 373-row served index; the v20.1 Swahili rewrites
    changed word frequencies, so three of them (q18_11158/59/60) crossed the rarity cut DF_MAX = 14 without a word of those rows changing. The RULE IS UNCHANGED AND STAYS STRICT: it is the same check with the same DF_MAX; only the table of the index the row was written against is used for a valid row.
    Train and new rows use the CURRENT table (`_df`). The file is data pinned by sha256 and ASSERTED here (a changed file raises); derive it with scripts/qwen17/make_a10_valid_df.py from git 8a6f345, never from eval/."""
    global _VALID_DF
    if _VALID_DF is None:
        raw = open(A10_VALID_DF_FILE, "rb").read()
        if hashlib.sha256(raw).hexdigest() != A10_VALID_DF_SHA256:
            raise RuntimeError("a10_valid_df_v19era.json does not match its pinned sha256: the valid-split rarity table must not drift")
        _VALID_DF = json.loads(raw.decode("utf-8"))["df"]
    return _VALID_DF


def _base_valid_ids():
    global _BASE_VALID_IDS
    if _BASE_VALID_IDS is None:
        with io.open(os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl"), encoding="utf-8") as f:
            _BASE_VALID_IDS = {json.loads(l)["id"] for l in f if l.strip()}
    return _BASE_VALID_IDS


def _is_frozen_valid(r):
    return r.get("_file") == "valid.jsonl" or r.get("id") in _base_valid_ids()


def _old_valid_ids():
    global _OLD_VALID
    if _OLD_VALID is None:
        import io
        with io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "datasets", "qwen17", "valid.jsonl"), encoding="utf-8") as f:
            _OLD_VALID = {json.loads(l)["id"] for l in f if l.strip()}
    return _OLD_VALID


def a10(r, B=None):
    """A10 qualifier_honoured (founder, 2026-12-10, v18 sample row q18_01775: the facts held 'Mtoa huduma za kitaalamu mwenye leseni ... anajisajili VAT bila kujali kiasi cha mauzo', the question asked about a licensed engineer, the reply gave the threshold headline).
    A reply must not IGNORE a qualifier of the question while a sentence of its own fact carries it. Two limbs, both over covering answers only:
      (a) the row carries `qual` (the authored qualifier of its seed): if a sentence of the facts holds a content word (6+ letters) of the qualifier, the reply must hold one too;
      (b) generic: take the fact the reply was copied from; words (6+ letters, not generic) of the question that a LATER sentence of that fact holds and the reply does not; if the reply's own sentences hold fewer of the question's words than that later
          sentence does, the reply took the wrong sentence."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    import build_dataset as BD0
    if _is_pinned_reply(r, BD0):
        return []          # the advisor pinned this question's limbs (spec AN19): A24 judges the row exactly
    if r["id"] not in _old_valid_ids():
        facts_all = " ".join(r.get("facts") or [])
        for qrx, covered, phrase in BD0.qual_entries(r.get("source")):          # limb (c) (founder, 2026-12-12, row q18_07498): a qualifier of the question that NO fact carries ('kustaafu mapema') must be named with S1, never silently ignored
            if qrx.search(r["question"]) and not covered.search(facts_all) and ("Sina taarifa kuhusu " + phrase + ".") not in r["answer"]:
                return ["the question's qualifier (" + phrase + ") is carried by no fact and the reply does not say so with S1"]
            s1 = "Sina taarifa kuhusu " + phrase + "."
            if s1 in r["answer"] and covered.search(r["answer"].replace(s1, "")):
                return ["the reply says it has no information on (" + phrase + ") and states it in the same answer"]
    if r["id"] in _old_valid_ids():          # the v17 valid file is the FIXED yardstick for the stop number (old-valid eval_loss 0.0866): its 35 A10 hits are reported, never edited (hand-read: mostly generic words like "annual", "before", "kuendesha")
        return []
    import build_dataset as BD
    lead, reply = _lead_split(r["answer"])
    reply = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", reply).strip()
    if not reply:
        return []
    rw = BD._words6(reply)
    facts = r.get("facts") or []
    qual = r.get("qual")
    if qual and qual != "none":
        qw = BD._words6(qual) - BD.QUESTION_GENERIC
        if qw and any(qw & BD._words6(s) for f in facts for s in _sent_split(f)) and not (qw & rw):
            return ["the question's qualifier (%s) is carried by a sentence of the facts and the reply ignores it" % qual]
    if not facts:
        return []
    src = max(facts, key=lambda f: len(BD._words6(f) & rw))
    sents = _sent_split(src)
    if len(sents) < 2:
        return []
    qw = {w for w in BD._words6(r["question"]) - BD.QUESTION_GENERIC if (_valid_df() if _is_frozen_valid(r) else _df(BD)).get(w, 0) <= DF_MAX}      # a qualifier is a RARE word: 'leseni', 'kitaalamu', 'mapacha'; 'tanzania', 'withholding', 'annual' are in dozens of sentences and qualify nothing
    if not qw:
        return []
    used = [s for s in sents if BD._words6(s) and len(BD._words6(s) & rw) / len(BD._words6(s)) >= 0.6]
    used_hits = max([len(qw & BD._words6(s)) for s in used] or [0])
    head = BD._words6(sents[0])
    for s in sents:
        if s in used:
            continue
        extra = {w for w in (qw & BD._words6(s)) - rw - (head if s is not sents[0] else set()) if not any(w[-5:] in x for x in rw)}      # a question word whose last 5 letters sit inside a reply word is PRESENT (usajili / kutosajili)
        if extra and len(qw & BD._words6(s)) > used_hits:
            return ["the reply took a sentence that does not carry the question's qualifier (%s) while another sentence of its fact does" % ",".join(sorted(extra)[:3])]
    return []


_NEGQ = re.compile(r"\b(?:si|siyo|sio)\b|\b(?:hak|hah|hai|haw|haz|hau|ham|hat)(?!ika\b|imu\b|ua\b|ari\b)[a-z]{2,}\b", re.I)
_JE = re.compile(r"(?i)^\s*(?:[a-z]+,\s*)?je\b")


def _source_text(r):
    """The verified text of the row's source statement ('' when unknown): a restatement may rest on a sentence of the statement the reply did not need to quote."""
    import build_dataset as BD
    return BD.SOURCES.get(r.get("source"), {}).get("text", "")


def a11(r, B=None):
    """A11 yes_no_polarity (founder ruling, 2026-12-12, native speaker, row q18_01970: 'Je, SDL si ya mwajiri?' asks to CONFIRM that SDL is the employer's; the generator read 'si' as a negation and led 'Hapana'). A 'si X?' / 'si ni X?' / 'siyo X?'
    question, and a negative-verb question ('haikatwi'), asks to confirm X: the lead is Ndiyo when the facts make X true and Hapana when they make it false, and is followed at once by a restatement ('Ndiyo, ni ya mwajiri.').
    Every such row must carry the `claim` that declared it (scripts/qwen17/v18_questions.CLAIMS); the lead is RE-DERIVED here from the claim table (never from the question's wording), the restatement must open the answer, and the
    claim's `supports` pattern must match a fact (a restatement the facts do not carry is a contradiction). A negatively phrased Je-question with a lead and no declared claim fails."""
    if r["kind"] != "answer" or not r.get("covers") or r["id"] in _old_valid_ids():
        return []
    q, a = r["question"], r["answer"]
    cid = r.get("claim")
    if not cid:
        if _JE.match(q) and _NEGQ.search(q) and re.match(r"(?:Ndiyo|Hapana)\b", a):
            return ["a negatively phrased yes/no question with a lead and no declared claim (v18_questions.CLAIMS)"]
        return []
    import v18_questions as V2
    c = V2.CLAIMS.get(cid)
    if not c:
        return ["unknown claim " + str(cid)]
    exp = V2.claim_lead(cid)
    if not a.startswith(exp + " "):
        word = "Ndiyo" if c[2] else "Hapana"
        if not a.startswith(word):
            return ["lead polarity contradicts the fact: the claim is " + ("true" if c[2] else "false") + ", the answer opens '" + a[:30] + "'"]
        return ["the lead has no restatement or a wrong one (expected '" + exp + "')"]
    if not any(re.search(c[4], f) for f in list(r.get("facts") or []) + [_lead_split(a)[1], _source_text(r)]):          # the fact sentence the reply carries is a verified sentence; the served index row may state the same thing in English
        return ["the claim's restatement is not grounded in the facts (" + c[4] + ")"]
    return []


def a12(r, B=None):
    """A12 multipart_keeps_answering_sentences (founder, 2026-12-12, row q18_03046: a two-part question, DSE discount AND unlisted companies, answered with the DSE sentence only). A multi-part question (the nominator `multipart.looks_multipart`)
    must be answered with EVERY sentence of its fact that answers the question's ask: a reply may not drop a fact sentence that matches the ask's cue words. Rows answered with S1 (an uncovered part) are governed by A7."""
    if r["kind"] != "answer" or not r.get("covers") or r["id"] in _old_valid_ids() or "Sina taarifa" in r["answer"]:
        return []
    import build_dataset as BD
    import multipart as MP
    rx = BD.CUES.get(r.get("ask_type"))
    if not rx or not r.get("facts") or not BD._multipart(r["question"]) or _is_pinned_reply(r, BD):
        return []
    lead, reply = _lead_split(r["answer"])
    rw = BD._words6(reply)
    src = max(r["facts"], key=lambda f: len(BD._words6(f) & rw))
    for sent in _sent_split(src):
        w = BD._words6(sent)
        if w and re.search(rx, sent, re.I) and len(w & rw) / len(w) < 0.6:
            return ["a multi-part question answered without a fact sentence that answers its ask: " + sent[:70]]
    return []


_ZNZ_Q = re.compile(r"zanzibar|unguja|pemba|\bznz\b|\bzra\b|\bzssf\b", re.I)
_MAINLAND_TEXTS = None


def _mainland_texts():
    global _MAINLAND_TEXTS
    if _MAINLAND_TEXTS is None:
        import answer_statements as AS
        _MAINLAND_TEXTS = [AS.parts(it)[0] for it in AS.BATCH_11.values()]
    return _MAINLAND_TEXTS


def a13(r, B=None):
    """A13 mainland_fact_never_served_to_zanzibar (founder, 2026-12-12): the business-licence and council-levy facts are Cap.101 / Cap.290, TANZANIA BARA ONLY (Zanzibar has its own laws, including its own hotel levy law). A question that names Zanzibar, Unguja or Pemba must never be ANSWERED (covers = true) from one of them."""
    if r["kind"] != "answer" or not r.get("covers") or not _ZNZ_Q.search(r["question"]):
        return []
    import v18_authored as VA
    if VA.mainland_only(r.get("source") or ""):
        return ["a Zanzibar question is answered from a MAINLAND-ONLY fact (%s)" % r.get("source")]
    if any(t[:80] in r["answer"] for t in _mainland_texts()):
        return ["a Zanzibar question is answered with the text of a MAINLAND-ONLY statement"]
    return []


_V17_TRAIN_QS = None


def _normq(q):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", q.lower())).strip()


def a14(r, B=None):
    """A14 valid_never_from_v17_train (founder, 2026-12-12): checkpoint-1400 trained on every v17 train row, so a NEW valid row whose normalised question equals a v17 train question measures memory, not generalisation. (The v17 valid rows are the fixed yardstick: they carry no `split` field and are exempt; their count is reported.)"""
    if r.get("split") != "valid":
        return []
    global _V17_TRAIN_QS
    if _V17_TRAIN_QS is None:
        _V17_TRAIN_QS = set()
        with io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "datasets", "qwen17", "train.jsonl"), encoding="utf-8") as f:
            for l in f:
                if l.strip():
                    _V17_TRAIN_QS.add(_normq(json.loads(l)["question"]))
    return ["a NEW valid row whose question equals a v17 TRAIN question"] if _normq(r["question"]) in _V17_TRAIN_QS else []


_CLOSURE = re.compile(r"kufunga (?:biashara|duka|eneo|mahali)|kufungwa kwa (?:biashara|duka)|biashara (?:kufungwa|inaweza kufungwa)|kufungia (?:biashara|duka)|funga (?:biashara|duka)|close (?:the )?(?:business )?premises|power to close", re.I)
_CLOSURE_EXEMPT = re.compile(r"EFD|risiti|mashine|TRA\b|OSHA|WCF|NSSF", re.I)


def a15(r, B=None):
    """A15 no_licence_closure_claim (founder, 2026-12-12): Finance Act 2025 s.22 DELETED the Business Licensing Act s.4(4) power of a licensing authority to close the premises of a trader found trading without a licence. No answer or shown fact may claim it. (TRA's separate EFD enforcement power is a different instrument and is exempt.)"""
    if r["kind"] != "answer":
        return []
    for text in [r.get("answer") or ""] + list(r.get("facts") or []):
        for sent in re.split(r"(?<=[.!?])\s+", text):
            if _CLOSURE.search(sent) and not _CLOSURE_EXEMPT.search(sent):
                return ["a council/licensing authority is said to be able to close premises for trading without a licence (deleted by Finance Act 2025): " + sent[:80]]
    return []


def a16(r, B=None):
    """LIST / TABLE / BRACKET FACTS (founder verdict 2026-12-12, rows q18_10257 and q18_04341): when the question SELECTS an entry of a list fact (a share-capital bracket, a sector, a fee item, a PAYE band computed from an income), the reply leads with
    THAT entry (v18_lists.render, recomputed here from the question) and does not dump the list. A question that selects nothing may keep the full list. The old v17 valid rows are the frozen yardstick: reported, never edited."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    sid = r.get("source") or ""
    import v18_lists as LST
    if sid not in LST.LIST_SIDS or "+" in sid or r["id"] in _old_valid_ids():
        return []
    exp = LST.render(sid, r["question"], r.get("facts"))
    if not exp:
        return []
    lead, rest = _lead_split(r["answer"])
    if not rest.startswith(exp[0]):
        return ["the question selects an entry of the list fact but the reply does not lead with it (expected: %s)" % exp[0][:80]]
    if any(e not in r["answer"] for e in exp):
        return ["the reply is missing a selected entry: %s" % [e for e in exp if e not in r["answer"]][0][:80]]
    if LST.dump_count(sid, r["answer"]) >= 2:
        return ["the reply dumps the list although the question selects an entry"]
    return []


def a17(r, B=None):
    """CLAIM-LEVEL GROUNDING (founder verdict 2026-12-12, row q18_08765: the reply added 'kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi' that the shown fact never said). Every claim clause of the reply (the lead, S1 and the
    pinned fixed strings removed) must be supported by the shown facts: verbatim, or at least 80% of its content words present (the connective allow-list is reviewed in v18_ground). The old v17 valid rows are the frozen yardstick: reported, never edited."""
    if r["kind"] != "answer" or not r.get("covers") or r["id"] in _old_valid_ids():
        return []
    import build_dataset as BD
    import v18_ground as GRD
    ans, facts = r["answer"], list(r.get("facts") or [])
    if _equation_figures(r):                                          # a proven sum: its words, without the sums and figures, must still be the facts' or the question's
        import equation_rule as EQ
        ans, facts = "\n".join(x for x in (EQ.without_equations(c).strip(" .,:;") + "." for c in BD.sentences(ans)) if x != "."), facts + [r["question"]]
    bad = [c for x in ans.split("\n") for c in GRD.ungrounded(x, facts, BD.sentences, BD._AUTHORED)]
    return ["a clause of the reply is supported by no shown fact: " + bad[0][:90]] if bad else []


def a18(r, B=None):
    """A Ndiyo./Hapana. LEAD must be supported by the reply's own content (founder verdict 2026-12-12, row q18_08877: 'tunarudishiwa pesa?' answered 'Ndiyo.' + the carry-forward sentence, which does not answer it and contradicts it). (i) a conditional reply
    (ikiwa / endapo / isipokuwa / akiridhika / mradi / kwa sharti) carries NO plain lead; (ii) when the statement holds a stand-alone sentence that answers the asked thing (the question's final clause, synonym-aware) and the reply lacks it, the reply is wrong.
    Restated claim leads ('Ndiyo, ni ya mwajiri.') belong to A11; the old v17 valid rows are frozen."""
    if r["kind"] != "answer" or not r.get("covers") or r["id"] in _old_valid_ids():
        return []
    lead, rest = _lead_split(r["answer"])
    if not lead or re.match(r"(?:Ndiyo|Hapana),", r["answer"]):
        return []                                                    # no lead, or a restated claim lead (A11)
    import build_dataset as BD
    import v18_ground as GRD
    core = re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", rest).strip()
    if GRD.conditional(core):
        return ["a conditional reply must not carry a plain %s lead (state the condition, then the default)" % lead]
    sid = r.get("source") or ""
    if sid in BD.SOURCES and "+" not in sid:
        better = GRD.better_sentence(r["question"], core, BD.sentences(BD.SOURCES[sid]["text"]), BD.DEPENDENT_OPENER)
        if better:
            return ["the sentence that answers the asked thing is missing from the reply: " + better[:70]]
    return []


def a19(r, B=None):
    """WHERE questions (founder, 2026-12-12; queue item 4): when the question asks where and a shown fact holds an official address, the reply includes it."""
    if r["kind"] != "answer" or not r.get("covers") or r["id"] in _old_valid_ids():
        return []
    import v18_ground as GRD
    u = GRD.where_url(r["question"], r.get("facts") or [])
    return ["the question asks where and a shown fact holds %s, but the reply does not give it" % u] if u and u not in r["answer"] else []


_SEL_DF = None


def _sel_df(BD):
    """(document frequencies over every sentence of the served index rows and the verified sources, their count): the weights of the v19 sentence-selection score."""
    global _SEL_DF
    if _SEL_DF is None:
        import v19_select as VS
        sents = [x for t in list(BD.FACT_TEXTS) + [v["text"] for v in BD.SOURCES.values()] for x in _sent_split(t)]
        _SEL_DF = (VS.make_df(sents), len(sents))
    return _SEL_DF


def _stmt_text(r, B):
    """The verified statement a row was answered from ('' when unknown). A planted row may carry `_stmt` (the plants must not depend on which statement set the build loaded)."""
    if r.get("_stmt"):
        return r["_stmt"]
    import build_dataset as BD
    return BD.SOURCES.get(r.get("source") or "", {}).get("text", "")


def _reply_sentences(r):
    lead, rest = _lead_split(r["answer"])
    return _sent_split(re.sub(r"\s*Sina taarifa kuhusu [^.]+\.", "", rest).strip())


def _v19_scope(r):
    """The rows the v19 selection rules judge: a covering answer from ONE statement, never a row of the frozen v17 valid yardstick, never a reply that names an uncovered part (S1)."""
    sid = r.get("source") or ""
    return r["kind"] == "answer" and r.get("covers") and "+" not in sid and r["id"] not in _old_valid_ids() and "Sina taarifa kuhusu" not in r["answer"]


def a20(r, B=None):
    """A20 no_dangling_back_reference_start (founder verdict 2026-12-16, row q19_01992: 'Mkupuo wa awali ni pensheni hiyo ...' after the sentence that defines the pension was dropped). A reply never starts with a sentence whose subject refers back
    ('pensheni hiyo', 'Kampuni nyingine ...') without its antecedent sentence: the antecedent comes first. v19_select.anaphoric_start."""
    if not _v19_scope(r):
        return []
    import v19_select as VS
    rs = _reply_sentences(r)
    return ["the reply starts with a sentence that refers back to a sentence it does not contain: " + rs[0][:70]] if rs and VS.anaphoric_start(rs[0]) else []


def a21(r, B=None):
    """A21 reply_answers_this_question (founder verdict 2026-12-16, rows q19_04037 and q19_01644; spec AN15/AN16). The reply's sentences must be the sentence(s) of its statement that answer THIS question: a statement sentence that holds clearly more of the
    question's (idf-weighted) words, or the limb a qualifier names ('kiwango kidogo' -> the 30%-or-less limb), outranks the reply's sentences = a wrong-fact echo. v19_select.better_sentence."""
    if not _v19_scope(r) or r.get("list_entry") or r.get("_stmt") is None and not _stmt_text(r, B):
        return []
    import build_dataset as BD
    import v19_select as VS
    df, n = _sel_df(BD)
    st = _sent_split(_stmt_text(r, B))
    if VS.asked_limbs(r.get("source"), r["question"], st) is not None:       # the advisor pinned this question's limbs: A24 judges it exactly, the scorer never overrules a pin
        return []
    t = VS.better_sentence(r["question"], _reply_sentences(r), st, df, n)
    if t is not None:
        return ["a sentence of the statement answers the question better than the reply's: " + st[t][:70]]
    g = VS.amount_gap(r["question"], _reply_sentences(r), st)
    return ["the question asks for an amount, the reply states none and omits the sentence that says it is not stated: " + st[g][:70]] if g is not None else []


def a22(r, B=None):
    """A22 list_entry_lead (founder verdict 2026-12-16, rows q18_07843 and q19_04410, A16 extended from tables to lists; spec AN17): a question that selects ONE entry of a list fact is answered with the heading and THAT entry, the rest omitted
    (v19_select.LISTS); a question that selects nothing keeps the list."""
    if r["kind"] != "answer" or not r.get("covers") or r["id"] in _old_valid_ids() or "+" in (r.get("source") or ""):
        return []
    import v19_select as VS
    sid = r.get("source") or ""
    exp = VS.list_reply(sid, r["question"])
    if not exp:
        return []
    lead, rest = _lead_split(r["answer"])
    if not rest.strip().startswith(exp):
        return ["the question selects one entry of the list fact but the reply does not lead with it (expected: %s)" % exp[:80]]
    if VS.entry_count(sid, rest.strip()[len(exp):]) >= 1:
        return ["the reply states more list entries after the selected one"]
    return []


def a25(r, B=None):
    """A25 stated_equations_recomputed (founder 2026-12-29): every equation a reply states is recomputed, and each operand is in the question, a shown fact or an earlier result; one mismatch refuses the row, even when every figure happens to be in the facts."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    import equation_rule as EQ
    why = EQ.check(r["question"], r.get("facts") or [], r.get("answer") or "")[1]
    return ["the stated equation does not hold: " + why] if why else []


CHECKS = [("A1_answer_numbers_in_facts", a1), ("A2_understand_slots_grounded", a2), ("A3_banned_patterns", a3), ("A4_statement_rows_pinned", a4), ("A5_no_abbreviation_ending", a5), ("A8_no_dependent_opener", a8), ("A9_lead_consistent", a9), ("A7_multipart_uncovered_has_s1", a7), ("A10_qualifier_honoured", a10), ("A11_yes_no_polarity", a11), ("A12_multipart_keeps_sentences", a12), ("A13_mainland_fact_never_served_to_zanzibar", a13), ("A14_valid_never_from_v17_train", a14), ("A15_no_licence_closure_claim", a15), ("A16_list_fact_selected_entry_not_dump", a16), ("A17_reply_claims_grounded_in_shown_facts", a17), ("A18_yes_no_lead_supported_by_reply", a18), ("A19_where_question_gives_the_address", a19), ("A25_stated_equations_recomputed", a25)]
def a23(r, B=None):
    """A23 every_part_answered_or_s1 (founder verdict 2026-12-16, rows q17_16052 and q18_09663; spec AN18): every part or item of a multi-part question is answered from a shown fact or the reply carries its S1 line ('Sina taarifa kuhusu kifungu cha sheria.',
    'Sina taarifa kuhusu karatasi za mtihani.'); a section ask is covered only when a shown fact states a section. Not exempted for the frozen v17 valid rows: a failing one is DROPPED by the v19 build, never edited. v19_parts.all_owed."""
    if r["kind"] != "answer" or not r.get("covers"):
        return []
    import v19_parts as VP
    owed = VP.all_owed(r["question"], r.get("facts") or [], r.get("answer") or "")
    return ["a part of the question is neither answered from a shown fact nor named in an S1 line: " + owed[0][0]] if owed else []


def a24(r, B=None):
    """A24 asked_limb_present (founder verdict 2026-12-17, row q19_03160 and the advisor's read of every distinct partial v19 reply; spec AN19). A reply that quotes only PART of its statement must carry the sentence(s) the question asks for: for a question the
    advisor pinned (docs/v19_asked_limbs.json) exactly those sentences, for any other question the one clearly best-scoring sentence (acronyms and synonyms kept). The complement case (the reply is the OTHER limb and omits the asked one) fails both ways.
    v19_select.limb_problem; the build repairs with the same registry (v19_select.fix_reply rule e)."""
    if not _v19_scope(r):
        return []
    import build_dataset as BD
    import v19_select as VS
    df, n = _sel_df(BD)
    st = _sent_split(_stmt_text(r, B))
    reply = [x for x in _reply_sentences(r) if not x.startswith("Tazama ")]       # the where-address sentence is added by the build after the selection, it is not a limb
    why = VS.limb_problem(r.get("source"), r["question"], reply, st, df, n)
    return [why] if why else []


# A1-A19 above are FROZEN: approved records re-derive from `CHECKS` (relabel_old_conflicts.py, topup_stop_conflicts.py, the v17 / v18 audits), so a new rule must never be added to it. The v19 rules live in ALL_CHECKS, used by the v19 build and the v19 audit.
ALL_CHECKS = CHECKS + [("A20_no_dangling_back_reference_start", a20), ("A21_reply_answers_this_question", a21), ("A22_list_entry_lead", a22), ("A23_every_part_answered_or_s1", a23), ("A24_asked_limb_present", a24)]


def _w6_checks():
    """ALL_CHECKS + the W6 gold-vs-served checks (A25-A29, scripts/qwen17/w6_gold_checks.py): they apply to NEW rows only (ids q20_*), so every older audit of an older dataset is unchanged."""
    import w6_gold_checks as GC
    return ALL_CHECKS + GC.GOLD_CHECKS


W6_CHECKS = _w6_checks()


ABSTAIN_CEILING = 0.20           # H14 (founder, 2026-12-20): the share of the TRAIN split's ANSWER rows whose target is covers = false


def abstain_ceiling(rows, ceiling=ABSTAIN_CEILING):
    """H14, a DATASET-level check (the row checks above are per row). -> {"answer_rows", "abstain_rows", "share", "ceiling", "ok"}. PURE.
    Denominator = TRAIN rows with kind `answer` (v19: 654 of 3,896 = 16.8%; over ALL train rows it is 10.2%, which is not the figure the founder's 16.8% reproduces). A row loaded from valid.jsonl is excluded (`load_rows` tags each row with its file in memory: a valid row's own `split` field is NOT reliable, measured 2026-12-20: filtering on it counted 780 valid rows as train); a row with no tag counts as train.
    A dataset with NO answer rows (a synthetic unit-test list) is `ok` with share None: there is nothing to bound."""
    ans = [r for r in rows if r.get("kind") == "answer" and r.get("_file", "train.jsonl") != "valid.jsonl"]
    ab = [r for r in ans if r.get("covers") is False]
    share = (len(ab) / len(ans)) if ans else None
    return {"answer_rows": len(ans), "abstain_rows": len(ab), "share": None if share is None else round(share, 4), "ceiling": ceiling, "ok": share is None or share <= ceiling}


def audit(rows, B, checks=None):
    rep = {"rows": len(rows), "checks": {}, "failures": 0, "capture_dates": []}
    for name, fn in (checks or CHECKS):
        bad = []
        for r in rows:
            for why in fn(r, B):
                bad.append({"id": r.get("id"), "rule": r.get("rule_id"), "why": why, "question": r["question"][:90], "answer": (r.get("answer") or "")[:140]})
        rep["checks"][name] = {"failures": len(bad), "examples": bad[:6]}
        rep["failures"] += len(bad)
    for r in rows:
        if r["kind"] == "answer" and r.get("covers") and _CAPTURE_DATE.search(r["answer"]):
            rep["capture_dates"].append({"id": r["id"], "answer": r["answer"][:200]})
    ceil = abstain_ceiling(rows)                                      # H14: a dataset-level assert; a build above the ceiling FAILS (the audit's failure count is what build_dataset exits non-zero on)
    rep["dataset_checks"] = {"H14_abstain_ceiling": ceil}
    if not ceil["ok"]:
        rep["failures"] += 1
    return rep


def dataset_sha256(outdir=None):
    h = hashlib.sha256()
    for fn in FILES:
        with open(os.path.join(outdir or OUTDIR, fn), "rb") as f:
            h.update(f.read())
    return h.hexdigest()


def load_rows(outdir=None):
    rows = []
    for fn in FILES:
        with io.open(os.path.join(outdir or OUTDIR, fn), encoding="utf-8") as f:
            rows += [dict(json.loads(l), _file=fn) for l in f if l.strip()]          # `_file` is an in-memory tag (never written back): which split file the row came from (abstain_ceiling needs the TRAIN split)
    return rows


def run(outdir=None, B=None, write=True, checks=None):
    if B is None:
        import build_dataset as B                                    # noqa: N813
    rows = load_rows(outdir)
    rep = audit(rows, B, checks)
    rep["dataset_sha256"] = dataset_sha256(outdir)
    rep["capture_date_rows"] = len(rep["capture_dates"])
    if write:
        with io.open(os.path.join(outdir or OUTDIR, "audit_report.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    return rep


def plant(B):
    """(planted_firing, clean_quiet): each check fires on its violating row and is quiet on a clean one. Used by the tests."""
    ans = lambda a, facts, **kw: dict({"kind": "answer", "covers": True, "answer": a, "facts": facts, "question": "swali la jaribio", "id": "p"}, **kw)    # noqa: E731
    und = lambda frame, q="nina wafanyakazi 5", hist=(): {"kind": "understand", "question": q, "history": [list(h) for h in hist], "messages": [{}, {}, {"content": json.dumps(frame)}], "id": "p"}    # noqa: E731
    bad = {
        "A1_answer_numbers_in_facts": ans("Kiwango ni asilimia 9.", ["SDL ni asilimia 3.5"]),
        "A2_understand_slots_grounded": und({"numbers_raw": ["12"], "slots": {"employee_count": 12}}),
        "A3_banned_patterns": ans("Kwa kifungu 12 unalipa.", ["x"]),
        "A5_no_abbreviation_ending": ans("Tumia fomu Na.", ["x"]),
        "A8_no_dependent_opener": ans("Ndiyo. Wengine wanatoa risiti ya mkono yenye nakala.", ["x"]),
        "A9_lead_consistent": ans("Ndiyo. Si kila biashara.", ["x"]),
        "A10_qualifier_honoured": ans("Ndiyo. Kizingiti cha kusajiliwa VAT ni TZS 200,000,000 kwa mwaka.", ["Kizingiti cha kusajiliwa VAT ni TZS 200,000,000 kwa mwaka. Mtoa huduma za kitaalamu mwenye leseni anajisajili VAT bila kujali kiasi cha mauzo."], question="Mhandisi mwenye leseni anahitaji kusajili VAT?", qual="mtoa huduma wa kitaalamu"),
        "A7_multipart_uncovered_has_s1": ans("Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5.", ["x"], template="apst:nssf_penalty:9", question="nimechelewa kulipa NSSF mwezi huu, nitaadhibiwa vipi na naweza kulipa polepole?"),
        "A11_yes_no_polarity": ans("Hapana, ni ya mwajiri. SDL inalipwa na mwajiri peke yake.", ["SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara wa mfanyakazi."], question="Je, SDL si ya mwajiri?", claim="sdl_employer"),
        "A13_mainland_fact_never_served_to_zanzibar": ans("Ushuru wa hoteli wa Tanzania Bara ni asilimia 2.", ["x"], question="Hotel levy Zanzibar ni asilimia ngapi?", source="ap:council_hotel_levy_rate_current"),
        "A14_valid_never_from_v17_train": ans("Jibu.", ["x"], question="Ni asilimia ngapi ya mishahara ninayotakiwa kulipa kama SDL na pia SDL ni mzigo wa mwajiri au wa mwajiriwa?", split="valid"),
        "A15_no_licence_closure_claim": ans("Halmashauri inaweza kufunga biashara yako ukikosa leseni ya biashara.", ["x"]),
        "A16_list_fact_selected_entry_not_dump": ans("Kusajili kampuni yenye mtaji wa hisa: hadi TZS 1,000,000: 95,000; hadi 5,000,000: 175,000; hadi 20,000,000: 260,000; hadi 50,000,000: 290,000; hadi 100,000,000: 400,000; hadi 500,000,000: 450,000.", ["x"], question="Nataka kusajili kampuni yenye mtaji wa TZS 200,000,000, ada ni ngapi?", source="ap:company_registration_ladder"),
        "A17_reply_claims_grounded_in_shown_facts": ans("Mgeni anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini, pamoja na kufutwa kwa visa na kibali cha ukazi.", ["penalty imprisonment non citizen: six months"]),
        "A18_yes_no_lead_supported_by_reply": ans("Ndiyo. VAT ya ziada kwa kawaida hubebwa mbele kwenye vipindi vinavyofuata (hadi vipindi 6).", ["x"], question="biashara yetu inauza nje na ina VAT ya ziada, tunarudishiwa pesa?", source="ap:vat_refund_when"),
        "A19_where_question_gives_the_address": ans("Ili kujua kama msambazaji ameidhinishwa, angalia orodha kwenye tovuti ya TRA.", ["efd approved supplier verification: check tra.go.tz/page/efd-vfd-suppliers"], question="Nitapata wapi orodha ya wasambazaji wa EFD?"),
        "A12_multipart_keeps_sentences": ans("Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu.", ["Kodi ya mapato ya biashara Tanzania ni asilimia 30 kwa makampuni ya kawaida. Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu."], question="nimesikia kampuni za DSE zinapata punguzo, na hali ikoje kwa kampuni zisizoorodheshwa?", ask_type="rate_amount"),
        "A20_no_dangling_back_reference_start": ans("Mkupuo wa awali ni pensheni hiyo mara 12.5.", ["x"], source="ap:p1"),
        "A21_reply_answers_this_question": ans("Kesi ikisikilizwa upande mmoja, aliyeathirika anaweza kuomba ndani ya siku 14.", ["x"], question="nikitaka kupinga tuzo ya CMA kwa mapitio nina muda gani?", source="ap:p2",
                                              _stmt="Kesi ikisikilizwa upande mmoja, aliyeathirika anaweza kuomba ndani ya siku 14. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita."),
        "A22_list_entry_lead": ans("SDL haitozwi kwa: taasisi za Serikali zinazofadhiliwa kikamilifu na Serikali, balozi, mashirika ya hisani, taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu.", ["x"], question="kanisa letu lina wafanyakazi, SDL inatozwa?", source="ap:sdl_exemption_categories"),
        "A23_every_part_answered_or_s1": ans("Faini ya OSHA ni TZS 1,000,000 hadi TZS 5,000,000.", ["Faini ya OSHA ni TZS 1,000,000 hadi TZS 5,000,000."], question="Faini ya OSHA kwa kutosajili ni kiasi gani, na kifungu chake ni kipi?"),
        "A25_stated_equations_recomputed": ans("SDL ni 3.5% × TZS 2,000,000 = TZS 75,000.", ["SDL ni asilimia 3.5 ya mishahara."], question="payroll ni milioni 2, SDL ngapi"),
        "A24_asked_limb_present": ans("Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili.", ["x"], question="Nimesahau password ya Taxpayer Portal ya TRA, nifanyeje?", source="ap:tra_portal_login", _stmt="Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili."),
    }
    good = {
        "A1_answer_numbers_in_facts": ans("Kiwango ni asilimia 3.5.", ["SDL ni asilimia 3.5"]),
        "A2_understand_slots_grounded": und({"numbers_raw": ["5"], "slots": {"employee_count": 5}}),
        "A3_banned_patterns": ans("Kodi ni asilimia 18.", ["VAT 18"]),
        "A5_no_abbreviation_ending": ans("Tumia fomu Na. 128 ndani ya siku 30.", ["x"]),
        "A8_no_dependent_opener": ans("Ndiyo. Asiyesajiliwa VAT anatoa risiti ya mkono yenye nakala.", ["x"]),
        "A9_lead_consistent": ans("Ndiyo. Aliyesajiliwa VAT anatumia EFD kila mara.", ["x"]),
        "A10_qualifier_honoured": ans("Ndiyo. Mtoa huduma za kitaalamu mwenye leseni anajisajili VAT bila kujali kiasi cha mauzo.", ["Kizingiti cha kusajiliwa VAT ni TZS 200,000,000 kwa mwaka. Mtoa huduma za kitaalamu mwenye leseni anajisajili VAT bila kujali kiasi cha mauzo."], question="Mhandisi mwenye leseni anahitaji kusajili VAT?", qual="mtoa huduma wa kitaalamu"),
        "A7_multipart_uncovered_has_s1": ans("Ukichelewa kulipa michango ya NSSF, adhabu ni asilimia 5. Sina taarifa kuhusu kulipa kwa awamu.", ["x"], template="apst:nssf_penalty:9", question="nimechelewa kulipa NSSF mwezi huu, nitaadhibiwa vipi na naweza kulipa polepole?"),
        "A11_yes_no_polarity": ans("Ndiyo, ni ya mwajiri. SDL inalipwa na mwajiri peke yake.", ["SDL inalipwa na mwajiri peke yake. Haikatwi kwenye mshahara wa mfanyakazi."], question="Je, SDL si ya mwajiri?", claim="sdl_employer"),
        "A13_mainland_fact_never_served_to_zanzibar": ans("Ushuru wa hoteli wa Tanzania Bara ni asilimia 2.", ["x"], question="Hotel levy Tanzania Bara ni asilimia ngapi?", source="ap:council_hotel_levy_rate_current"),
        "A14_valid_never_from_v17_train": ans("Jibu.", ["x"], question="swali la kipekee kabisa la jaribio xyz", split="valid"),
        "A15_no_licence_closure_claim": ans("Ukikosa kutoa risiti ya EFD, TRA inaweza kufunga eneo la biashara.", ["x"]),
        "A16_list_fact_selected_entry_not_dump": ans("Kwa mtaji wa TZS 200,000,000, ada ni TZS 450,000.", ["x"], question="Nataka kusajili kampuni yenye mtaji wa TZS 200,000,000, ada ni ngapi?", source="ap:company_registration_ladder"),
        "A17_reply_claims_grounded_in_shown_facts": ans("Mgeni anaweza kufungwa kwa muda usiozidi miezi sita.", ["Mgeni anaweza kufungwa kwa muda usiozidi miezi sita, kama mbadala wa faini."]),
        "A18_yes_no_lead_supported_by_reply": ans("Marejesho ya pesa hupewa mwenye asilimia 50 au zaidi ya mauzo au pembejeo zake zinazohusu mauzo ya zero-rated, au Kamishna akiridhika kuwa biashara yake mara kwa mara ina VAT ya ziada. VAT ya ziada kwa kawaida hubebwa mbele kwenye vipindi vinavyofuata (hadi vipindi 6).", ["x"], question="biashara yetu inauza nje na ina VAT ya ziada, tunarudishiwa pesa?", source="ap:vat_refund_when"),
        "A19_where_question_gives_the_address": ans("Ili kujua kama msambazaji ameidhinishwa, angalia orodha kwenye tra.go.tz/page/efd-vfd-suppliers.", ["efd approved supplier verification: check tra.go.tz/page/efd-vfd-suppliers"], question="Nitapata wapi orodha ya wasambazaji wa EFD?"),
        "A12_multipart_keeps_sentences": ans("Kodi ya mapato ya biashara Tanzania ni asilimia 30 kwa makampuni ya kawaida. Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu.", ["Kodi ya mapato ya biashara Tanzania ni asilimia 30 kwa makampuni ya kawaida. Kampuni mpya iliyoorodheshwa DSE hulipa asilimia 25 kwa miaka mitatu."], question="nimesikia kampuni za DSE zinapata punguzo, na hali ikoje kwa kampuni zisizoorodheshwa?", ask_type="rate_amount"),
        "A20_no_dangling_back_reference_start": ans("Pensheni ya mwaka ni 1/580 mara idadi ya michango. Mkupuo wa awali ni pensheni hiyo mara 12.5.", ["x"], source="ap:p1"),
        "A21_reply_answers_this_question": ans("Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita.", ["x"], question="nikitaka kupinga tuzo ya CMA kwa mapitio nina muda gani?", source="ap:p2",
                                              _stmt="Kesi ikisikilizwa upande mmoja, aliyeathirika anaweza kuomba ndani ya siku 14. Aliyeathirika na dosari kwenye tuzo anaweza kuomba Mahakama ya Kazi iitengue ndani ya wiki sita."),
        "A22_list_entry_lead": ans("SDL haitozwi kwa: taasisi za dini kwa wafanyakazi wa ibada, mafundisho ya dini au afya ya umma tu.", ["x"], question="kanisa letu lina wafanyakazi, SDL inatozwa?", source="ap:sdl_exemption_categories"),
        "A23_every_part_answered_or_s1": ans("Faini ya OSHA ni TZS 1,000,000 hadi TZS 5,000,000. Sina taarifa kuhusu kifungu cha sheria.", ["Faini ya OSHA ni TZS 1,000,000 hadi TZS 5,000,000."], question="Faini ya OSHA kwa kutosajili ni kiasi gani, na kifungu chake ni kipi?"),
        "A25_stated_equations_recomputed": ans("SDL ni 3.5% × TZS 2,000,000 = TZS 70,000.", ["SDL ni asilimia 3.5 ya mishahara."], question="payroll ni milioni 2, SDL ngapi"),
        "A24_asked_limb_present": ans("Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako.", ["x"], question="Nimesahau password ya Taxpayer Portal ya TRA, nifanyeje?", source="ap:tra_portal_login", _stmt="Jina la mtumiaji kwenye Taxpayer Portal ya TRA ni TIN yako, na unahitaji nywila (password) uliyoibadilisha baada ya kupewa TIN. Ukisahau nywila, unaiweka upya na TRA inakutumia OTP kwenye simu yako. Ukipata ujumbe kuwa TIN haipo, huenda TIN yako haitumiki: weka namba yako ya NIDA na namba ya simu kwenye dirisha la kujisajili."),
    }
    fn = dict(ALL_CHECKS)
    return ({k: bool(fn[k](r, B)) for k, r in bad.items()}, {k: not fn[k](r, B) for k, r in good.items()})


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    try:
        rep = run()
    except Exception as e:                                           # noqa: BLE001
        print(f"AUDIT: COULD NOT RUN ({type(e).__name__}: {e}). This is NOT a pass.")
        return 2
    for name, c in rep["checks"].items():
        print(f"  {name}: {c['failures']}")
    print(f"  capture-date answers listed: {rep['capture_date_rows']}")
    if rep["failures"]:
        print(f"AUDIT: FAILED, {rep['failures']} failure(s) over {rep['rows']} rows (datasets/qwen17/audit_report.json).")
        return 1
    print(f"AUDIT: PASSED over {rep['rows']} rows (dataset sha256 {rep['dataset_sha256'][:12]}).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
