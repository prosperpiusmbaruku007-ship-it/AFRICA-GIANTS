# -*- coding: utf-8 -*-
"""The v18 fill: AUTHORED questions and AUTHORED understand rows (founder fill plan 2026-12-12), their loaders and their validators. Written by people or by a helper agent that is told the rules, NEVER by a model at build time, and every entry is checked here before it can reach a row.

ANSWER QUESTIONS (docs/qwen17_authored_questions_v18/*.json):  {"<source id>": [ {"q": "...", "reg": "formal|everyday|business|rural|mtaani|mix|typo|fragment", "ask": "R|D|W|P|T|H|O", "split": "train|valid", "lead": "Ndiyo."|"Hapana." (optional), "pick": <sentence index> (optional)} ]}
  A source id is a key of build_dataset.SOURCES: `card_021`, `st:vat_medicines`, `ap:<approved fact key>`. A fact key of an APPROVED statement is also accepted (it is read as `ap:<key>`).
  `split` is REQUIRED: a `valid` question becomes a VALID situation (no train row may share it), a `train` question a TRAIN situation.
UNDERSTAND ROWS (docs/qwen17_authored_understand_v18/*.json):  [ {"rule": "CV02", "rules": ["CV02", ...] (optional), "split": "train|valid", "history": [["user", "..."], ["assistant", "..."]] (optional, [] default), "q": "the NEW user message", "frame": {the 20 frame fields}} ]
Checks: python scripts/qwen17/v18_authored.py check <file.json>     (exit 0 = every entry passes; prints each problem; imports build_dataset, about 5 s)
Importing this module does nothing (R40)."""
import collections
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
Q_DIR = os.path.join(REPO, "docs", "qwen17_authored_questions_v18")
U_DIR = os.path.join(REPO, "docs", "qwen17_authored_understand_v18")
ASK = {"R": "rate_amount", "D": "deadline_when", "W": "who_pays", "P": "penalty", "T": "threshold_count", "H": "how_process", "O": "other"}
REGISTERS = {"formal", "everyday", "business", "rural", "mtaani", "mix", "typo", "fragment"}
_ZNZ = re.compile(r"zanzibar|unguja|pemba|\bznz\b|\bzra\b|\bzssf\b", re.I)
MAINLAND_ONLY_KEYS = {"business_licence_who_needs", "business_licence_one_per_place", "business_licence_renewal_tax_clearance", "business_licence_late_penalty", "business_licence_penalty_trading_without", "business_licence_penalty_within_21_days",
                      "business_licence_group_a_brela_vs_council", "business_licence_fee_paid_where", "business_licence_display_inspection", "business_licence_eligibility_age_other_permits", "council_service_levy_rate_current",
                      "council_service_levy_who_pays_threshold", "council_service_levy_non_corporate_schedule_conflict_current", "council_service_levy_in_lieu_of_produce_cess", "council_hotel_levy_rate_current",
                      "tmda_replaces_tfda", "sdl_calculation_example", "osha_registration_before_operations", "presumptive_excluded_services", "gn487a_shareholder_vs_operator_distinction", "market_dues_exemptions", "market_dues_no_national_amount", "vat_exempt_education_materials", "vat_exempt_education_materials_other"}


def norm(q):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", str(q).lower())).strip()


def _jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def jaccard(a, b):
    a, b = set(norm(a).split()), set(norm(b).split())
    return len(a & b) / max(1, len(a | b))


def resolve_sid(key, SOURCES):
    if key in SOURCES:
        return key
    return "ap:" + key if ("ap:" + key) in SOURCES else None


def mainland_only(sid):
    return sid.startswith("ap:") and sid[3:] in MAINLAND_ONLY_KEYS


def load_answer_questions(SOURCES):
    """[{sid, q, reg, ask, split, lead, pick, file}] from docs/qwen17_authored_questions_v18/*.json, in file order."""
    out = []
    for p in sorted(glob.glob(os.path.join(Q_DIR, "*.json"))):
        d = json.load(io.open(p, encoding="utf-8"))
        for k, qs in d.items():
            if k.startswith("_"):
                continue
            sid = resolve_sid(k, SOURCES)
            for q in qs:
                out.append({"sid": sid or k, "q": q["q"], "reg": q.get("reg"), "ask": ASK.get(q.get("ask", "O"), "other"), "split": q.get("split"), "lead": q.get("lead"), "pick": q.get("pick"), "file": os.path.basename(p)})
    return out


def load_understand(dir_=None):
    out = []
    for p in sorted(glob.glob(os.path.join(dir_ or U_DIR, "*.json"))):
        for e in json.load(io.open(p, encoding="utf-8")):
            e = dict(e)
            e["file"] = os.path.basename(p)
            out.append(e)
    return out


def existing_question_index():
    """normalised question -> where it already is (v17 train / v17 valid / v18 train / v18 valid), over every kind of row: a new question must not equal or nearly equal any of them."""
    idx = collections.defaultdict(set)
    for name, rel in (("v17_train", "datasets/qwen17/train.jsonl"), ("v17_valid", "datasets/qwen17/valid.jsonl"), ("v18_train", "datasets/qwen17_v18/train.jsonl"), ("v18_valid", "datasets/qwen17_v18/valid.jsonl")):
        p = os.path.join(REPO, rel)
        if os.path.exists(p):
            for r in _jl(p):
                idx[norm(r.get("question", ""))].add(name)
    return idx


def validate_answer_entries(entries, B, SR, SQ, idx=None, require_split=True):
    """Problems (list of strings) for a list of loader entries."""
    import audit_dataset as AD
    idx = idx if idx is not None else existing_question_index()
    probs = []
    seen = {}
    for i, e in enumerate(entries):
        tag = "%s #%d %r" % (e["sid"], i, str(e["q"])[:50])
        if e["sid"] not in B.SOURCES:
            probs.append(tag + ": unknown source id (use a key of build_dataset.SOURCES, e.g. card_021, st:xxx, ap:<key>)")
            continue
        q = e["q"]
        if not isinstance(q, str) or not (10 <= len(q) <= 240):
            probs.append(tag + ": question missing or not 10-240 characters")
            continue
        if e["reg"] not in REGISTERS:
            probs.append(tag + ": unknown register %r" % e["reg"])
        if require_split and e["split"] not in ("train", "valid"):
            probs.append(tag + ": split must be 'train' or 'valid'")
        text = B.SOURCES[e["sid"]]["text"]
        why = SQ.copies_answer(q, text)
        if why:
            probs.append(tag + ": copies the answer (" + why + ")")
        if e["reg"] == "mtaani" and SQ.kenyan_markers(q):
            probs.append(tag + ": Kenyan Sheng marker " + ",".join(SQ.kenyan_markers(q)))
        if AD._JE.match(q) and AD._NEGQ.search(q):
            probs.append(tag + ": a negatively phrased yes/no question (si / siyo / negative verb): only the declared AN15 claims may use that form (founder ruling 2026-12-12)")
        if re.match(r"(?i)\s*(?:[a-z]+,\s*)?je\b", q) and not e.get("lead"):
            probs.append(tag + ": a yes/no (Je, ...) question needs a 'lead' (Ndiyo. / Hapana.) and a 'pick' (index of the statement sentence that supports it)")
        if mainland_only(e["sid"]) and _ZNZ.search(q):
            probs.append(tag + ": a Zanzibar question about a MAINLAND-ONLY fact (it must be declined, never answered from this fact)")
        n = norm(q)
        where = idx.get(n)
        if where:
            probs.append(tag + ": the same question already exists in " + ",".join(sorted(where)))
        for q2, t2 in seen.items():
            if jaccard(q, q2) >= 0.8:
                probs.append(tag + ": near-duplicate (word overlap >= 0.8) of another new question: %r" % q2[:60])
                break
        seen[q] = tag
        if e["split"] == "valid":                       # a VALID question must also not be near-identical to anything the model trained on
            for q2, where2 in idx.items():
                if any(w.startswith("v17_train") or w.startswith("v18_train") for w in where2) and q2 and jaccard(q, q2) >= 0.85:
                    probs.append(tag + ": a VALID question near-identical to a TRAIN question (%r)" % q2[:60])
                    break
    return probs


FRAME_KEYS = ["topic", "task", "ask_type", "slots", "missing", "is_followup", "is_correction", "is_smalltalk", "is_out_of_scope", "multi_topics", "confidence", "meta_intent", "qualifier", "jurisdiction", "numbers_raw", "dates_raw", "multi_part", "parts", "safety_intent", "card_id"]


def _observed_values():
    """For each categorical frame field, the set of values the v17 training frames carry: a new frame may only use values the model has seen."""
    obs = collections.defaultdict(set)
    for r in _jl(os.path.join(REPO, "datasets", "qwen17", "train.jsonl")):
        if r["kind"] != "understand":
            continue
        fr = json.loads(r["messages"][-1]["content"])
        for k in ("topic", "task", "ask_type", "confidence", "meta_intent", "jurisdiction", "safety_intent", "qualifier"):
            obs[k].add(fr.get(k) if not isinstance(fr.get(k), (list, dict)) else json.dumps(fr.get(k)))
    return obs


def validate_understand_entries(entries, B, AD, idx=None, rules=None):
    idx = idx if idx is not None else existing_question_index()
    obs = _observed_values()
    probs = []
    seen = set()
    for i, e in enumerate(entries):
        tag = "%s #%d %r" % (e.get("rule"), i, str(e.get("q"))[:50])
        fr = e.get("frame")
        if not isinstance(fr, dict) or list(fr.keys()) != FRAME_KEYS:
            probs.append(tag + ": the frame must have exactly these 20 keys in this order: " + ",".join(FRAME_KEYS))
            continue
        if e.get("split") not in ("train", "valid"):
            probs.append(tag + ": split must be 'train' or 'valid'")
        if rules is not None and e.get("rule") not in rules:
            probs.append(tag + ": unknown rule id")
        if not isinstance(e.get("q"), str) or not (2 <= len(e["q"]) <= 400):
            probs.append(tag + ": q missing or too long")
            continue
        hist = e.get("history") or []
        if any((not isinstance(h, (list, tuple)) or len(h) != 2 or h[0] not in ("user", "assistant") or not isinstance(h[1], str)) for h in hist):
            probs.append(tag + ": history must be a list of [\"user\"|\"assistant\", text] pairs")
            continue
        for k in ("topic", "task", "ask_type", "confidence", "meta_intent", "jurisdiction", "safety_intent"):
            if fr.get(k) not in obs[k]:
                probs.append(tag + ": frame.%s = %r is not a value the v17 training frames use (%s)" % (k, fr.get(k), sorted(map(str, obs[k]))[:12]))
        row = {"kind": "understand", "question": e["q"], "history": [list(h) for h in hist], "messages": [{}, {}, {"content": json.dumps(fr, ensure_ascii=False)}], "id": "p", "rule_id": e.get("rule")}
        for why in AD.a2(row):
            probs.append(tag + ": " + why)
        B.ROWS.clear()                                                   # the REAL row, exactly as the builder makes it, through the builder's own check_row (prompt identity, memory identity: an assistant turn in the history must be one of PRODUCTION's own strings, slot grounding, enums)
        try:
            B.add_understand(e.get("rule"), e.get("rules") or [], "C00", [tuple(h) for h in hist], e["q"], dict(fr), origin="authored_v18")
            for why in B.check_row(B.ROWS[-1]):
                probs.append(tag + ": builder check_row says " + str(why) + (" (an assistant turn in `history` must be copied EXACTLY from an exemplar's history: only production's own strings are allowed)" if "memory" in str(why) else ""))
        except Exception as ex:                                          # noqa: BLE001
            probs.append(tag + ": the row could not be built: " + str(ex)[:120])
        B.ROWS.clear()
        n = norm(e["q"])
        if (n, tuple(map(tuple, hist))) in seen:
            probs.append(tag + ": duplicate of another new row")
        seen.add((n, tuple(map(tuple, hist))))
        where = idx.get(n)
        if where:
            probs.append(tag + ": the same message already exists in " + ",".join(sorted(where)) + " (a valid row must never match a v17 train row)")
    return probs


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    if len(argv) != 2 or argv[0] != "check":
        print(__doc__)
        return 2
    path = argv[1]
    d = json.load(io.open(path, encoding="utf-8"))
    import build_dataset as B                                        # noqa: N813
    import statement_rows as SR                                      # noqa: N813
    import sw_quality as SQ
    import audit_dataset as AD
    if isinstance(d, dict):
        entries = []
        for k, qs in d.items():
            if k.startswith("_"):
                continue
            sid = resolve_sid(k, B.SOURCES)
            for q in qs:
                entries.append({"sid": sid or k, "q": q.get("q"), "reg": q.get("reg"), "ask": ASK.get(q.get("ask", "O"), "other"), "split": q.get("split"), "lead": q.get("lead"), "pick": q.get("pick")})
        probs = validate_answer_entries(entries, B, SR, SQ)
        c = collections.Counter((e["sid"], e["split"]) for e in entries)
        print("%d questions; per source/split: %s" % (len(entries), dict(c)))
    else:
        probs = validate_understand_entries(d, B, AD)
        c = collections.Counter((e.get("rule"), e.get("split")) for e in d)
        print("%d understand rows; per rule/split: %s" % (len(d), dict(c)))
    for p in probs:
        print("PROBLEM:", p)
    print("OK: every entry passes" if not probs else "%d problem(s)" % len(probs))
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
