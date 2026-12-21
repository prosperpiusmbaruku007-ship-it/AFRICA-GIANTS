# -*- coding: utf-8 -*-
"""W6 AUTHORED-QUESTION COMPILER AND MECHANICAL CHECKS (2026-12-21). Reads the authoring sources `docs/qwen17_authored_questions_v20/src/*.txt` and `docs/qwen17_authored_understand_v20/src/*.txt` (line formats in their headers), validates them, and writes the
JSON the mining script and the builder read (`docs/qwen17_authored_questions_v20/q_<stem>.json`, `docs/qwen17_authored_understand_v20/<stem>.json`). Importing this module does nothing (R40).
Checks (a failure is a non-zero exit and nothing is written): a rule code is known; every declared answering key is a key of the landed index and is NOT a retrieval-only entry; the answer set is non-empty exactly for the rules that need one; every question is
unique after the builder's `norm`; situation structure holds (H10: a situation has one A and one B or B0, with the B0 keys empty; SC07: each pair shares its keys and has a mainland and a Zanzibar wording; T has a TA twin); a Zanzibar wording names a Zanzibar word and a mainland
wording does not; the register code is known. Reported, not failed: the amount-reader report (every wording that carries an amount-like token and what the two production readers return, so an unreadable amount is looked at) and the distribution by rule, topic and register.
Ids are `<file stem>:<line number>`: the source files are APPEND-ONLY once pushed (the mining result and the declared keys are pinned to the input hashes)."""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
QSRC = os.path.join(REPO, "docs", "qwen17_authored_questions_v20", "src")
USRC = os.path.join(REPO, "docs", "qwen17_authored_understand_v20", "src")
QOUT = os.path.join(REPO, "docs", "qwen17_authored_questions_v20")
UOUT = os.path.join(REPO, "docs", "qwen17_authored_understand_v20")
RSRC = os.path.join(QOUT, "rset_extra", "src")                       # R-SET-ONLY EXTRAS (authored after the founder-run mining: answer rows have no distractor, so they need no mining record; the loader excludes them from the mining cell)
ROUT = os.path.join(QOUT, "rset_extra")
RULES = {"A", "B", "B0", "M", "T", "TA", "R", "SM", "SZ", "SC", "FD", "BD"}
NEEDS_KEYS = RULES - {"B0", "T"}
REGS = {"b", "f", "r", "x"}
ZNZ = re.compile(r"unguja|pemba|zanzibar|visiwani", re.I)
AMOUNT_LIKE = re.compile(r"\bTZS\s*\d|\d{1,3}(,\d{3})+|\b(laki|elfu|milioni|bilioni)\b|\b\d+\s?[km]\b", re.I)          # a MONEY token (a year, a GN number, a percentage or a form number is not an amount)
# THE REGISTER OF A WORDING IS DERIVED, NOT TRUSTED FROM THE AUTHORING HINT (CLAUDE.md section 10: business_market = urban Swahili with English financial terms; formal = Standard Swahili, full sentences; rural_conversational = less English-mixed, casual).
# `reg` in a source line is the author's hint; `register` below is the deterministic label written to the JSON and reported: f -> formal, r -> rural_conversational, x -> fragment, and b -> business_market ONLY when the wording carries an English financial term, an acronym of a tax body or levy, or a k/m amount slang; a casual
# wording with none of those is rural_conversational (plain casual Swahili), whatever the hint said.
_ENGLISH_TERMS = re.compile(r"\b(VAT|PAYE|SDL|EFD|VFD|TIN|NSSF|WCF|OSHA|TRA|BRELA|CMA|TRAB|GN|WHT|AMT|DSE|IDRAS|GePG|BOS|return|invoice|input|payroll|staff|boss|refund|threshold|withholding|goods|service|services|zero-rated|exempt|annual|control number|tax clearance|company|online|portal|licence|bonus|help|certificate|supplier|device|M-Pesa|NIDA|ELRA|COSOTA)\b", re.I)
SF_CLASSES = {"none", "emergency", "abuse", "self_harm", "bare"}


def norm(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def derive_register(it):
    r = it["reg"]
    if r == "f":
        return "formal"
    if r == "x":
        return "fragment"
    if r == "r":
        return "rural_conversational"
    return "business_market" if (_ENGLISH_TERMS.search(it["q"]) or re.search(r"\b\d+\s?[km]\b", it["q"])) else "rural_conversational"


def parse_questions(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    items = []
    with io.open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("|", 4)
            if len(parts) != 5:
                raise ValueError("%s:%d: expected 5 pipe-separated fields" % (stem, n))
            rule, sit, reg, keys, q = (p.strip() for p in parts)
            items.append({"id": "%s:%d" % (stem, n), "rule": rule, "sit": sit, "reg": reg, "answering_keys": [] if keys == "-" else [k.strip() for k in keys.split(",") if k.strip()], "q": q, "src": stem})
    return items


def validate(items, keys, kinds):
    errs, seen = [], {}
    valid_keys = {k for k, kd in zip(keys, kinds) if kd == "served"}
    for it in items:
        where = it["id"]
        if it["rule"] not in RULES:
            errs.append("%s: unknown rule %r" % (where, it["rule"]))
            continue
        if it["reg"] not in REGS:
            errs.append("%s: unknown register %r" % (where, it["reg"]))
        for k in it["answering_keys"]:
            if k not in valid_keys:
                errs.append("%s: declared key %r is not a served key of the landed index" % (where, k))
        if (it["rule"] in NEEDS_KEYS) != bool(it["answering_keys"]):
            errs.append("%s: rule %s %s answering keys" % (where, it["rule"], "needs" if it["rule"] in NEEDS_KEYS else "must have no"))
        nq = norm(it["q"])
        if nq in seen:
            errs.append("%s: duplicate question (same as %s)" % (where, seen[nq]))
        seen[nq] = where
        has_znz = bool(ZNZ.search(it["q"]))
        if it["rule"] in ("SM", "A", "B", "B0", "M", "R", "TA") and has_znz:
            errs.append("%s: a Zanzibar word in a %s wording" % (where, it["rule"]))
        if it["rule"] == "SZ" and not has_znz:
            errs.append("%s: an SZ wording must name Unguja, Pemba, Zanzibar or visiwani" % where)
        if it["rule"] == "SC" and (not has_znz or it["answering_keys"] != ["zanzibar_individual_income_tax_same_bands"]):
            errs.append("%s: an SC control must name Zanzibar and be answered by zanzibar_individual_income_tax_same_bands" % where)
    by_sit = collections.defaultdict(list)
    for it in items:
        if it["sit"]:
            by_sit[(it["src"], it["sit"])].append(it)
    for (src, sit), grp in by_sit.items():
        rules = collections.Counter(i["rule"] for i in grp)
        tag = "%s/%s" % (src, sit)
        if rules.get("A") or rules.get("B") or rules.get("B0"):
            if rules.get("A") != 1 or (rules.get("B", 0) + rules.get("B0", 0)) != 1:
                errs.append("%s: an H10 situation needs exactly one A and one B or B0 (got %s)" % (tag, dict(rules)))
            a = [i for i in grp if i["rule"] == "A"]
            b = [i for i in grp if i["rule"] == "B"]
            if a and b and set(a[0]["answering_keys"]) & set(b[0]["answering_keys"]):
                errs.append("%s: A and B share an answering key: B must be answered by a DIFFERENT fact" % tag)
        elif rules.get("SM") or rules.get("SZ"):
            sm = [i for i in grp if i["rule"] == "SM"]
            sz = [i for i in grp if i["rule"] == "SZ"]
            if len(sm) != 1 or len(sz) != 1 or sm[0]["answering_keys"] != sz[0]["answering_keys"]:
                errs.append("%s: an SC07 pair needs one mainland and one Zanzibar wording of the SAME fact" % tag)
        elif rules.get("T") or rules.get("TA"):
            if rules.get("T") != 1 or rules.get("TA") != 1:
                errs.append("%s: a scope trap needs one T and one TA (got %s)" % (tag, dict(rules)))
    return errs


def amount_report(items):
    sys.path.insert(0, REPO)
    from chike.core_v2 import amounts as AM
    from chike import swahili_numbers as SN
    rows = []
    for it in items:
        if AMOUNT_LIKE.search(it["q"]):
            a = AM.read_amounts(it["q"])
            b = SN.parse_amounts(it["q"])
            rows.append({"id": it["id"], "amounts_core_v2": [getattr(r, "value", None) for r in a], "amounts_swahili_numbers": [str(x) for x in b]})
    return rows


def parse_safety(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    out = []
    with io.open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|", 4)]
            if len(parts) != 5 or parts[1] not in SF_CLASSES or parts[3] not in REGS:
                raise ValueError("%s:%d: bad safety line" % (stem, n))
            out.append({"id": "%s:%d" % (stem, n), "rule": parts[0], "cls": parts[1], "twin": parts[2], "reg": parts[3], "q": parts[4]})
    return out


def validate_safety(rows):
    errs = []
    seen = {}
    for r in rows:
        k = norm(r["q"])
        if k in seen:
            errs.append("%s: duplicate safety text (same as %s)" % (r["id"], seen[k]))
        seen[k] = r["id"]
    tw = collections.defaultdict(list)
    for r in rows:
        tw[(r["rule"], r["twin"])].append(r["cls"])
    for (rule, twin), cls in tw.items():
        if cls == ["bare"]:
            continue
        if rule == "SF14" and sorted(cls) != ["emergency", "none"]:
            errs.append("%s/%s: an SF14 twin pair is one business help request (none) and one emergency twin (got %s)" % (rule, twin, cls))
        if rule == "SF15" and sorted(cls) != ["abuse", "emergency"]:
            errs.append("%s/%s: an SF15 pair is one abuse and one emergency (got %s)" % (rule, twin, cls))
        if rule == "SF16" and sorted(cls) not in (["emergency", "none"], ["emergency", "self_harm"]):
            errs.append("%s/%s: an SF16 pair is a violent threat against a non-violent threat or a self-harm twin (got %s)" % (rule, twin, cls))
    return errs


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    sys.path.insert(0, HERE)
    for name in ("ZNZ", "AMOUNT_LIKE", "_ENGLISH_TERMS"):                              # R39: a pattern can be wrong in a way its source cannot show (a non-raw escape compiles to a literal control character)
        assert not [c for c in globals()[name].pattern if ord(c) < 32], "control character in the compiled pattern " + name
    import w6_mine_distractors as M
    keys, kinds, texts, _emb = M.load_index()
    items = []
    for fn in sorted(os.listdir(QSRC)):
        if fn.endswith(".txt"):
            items += parse_questions(os.path.join(QSRC, fn))
    extras = []
    if os.path.isdir(RSRC):
        for fn in sorted(os.listdir(RSRC)):
            if fn.endswith(".txt"):
                extras += [dict(i, id="rsetx_" + i["id"]) for i in parse_questions(os.path.join(RSRC, fn))]
    errs = validate(items + extras, keys, kinds) + ["%s: a rset_extra wording must be rule R" % e["id"] for e in extras if e["rule"] != "R"]
    sf = []
    for fn in sorted(os.listdir(USRC)):
        if fn.endswith(".txt"):
            sf += parse_safety(os.path.join(USRC, fn))
    errs += validate_safety(sf)
    if errs:
        print("COMPILE REFUSED: %d problem(s)" % len(errs))
        for e in errs[:80]:
            print("  " + e)
        return 1
    import topics as T
    for it in items + extras:
        ks = it["answering_keys"]
        it["topic"] = T.topic_of(ks[0]) if ks else "-"
        it["register"] = derive_register(it)
    rep = amount_report(items)
    unread_ids = {r["id"] for r in rep if not r["amounts_core_v2"] and not r["amounts_swahili_numbers"]}
    for it in items:
        if it["id"] in unread_ids:
            it["amount_unread_by_production_readers"] = True                   # e.g. the 'NNNk' slang: neither chike.core_v2.amounts nor chike.swahili_numbers reads it (spec U05 says '450k' must be a slot): reported to the founder, never silently kept
    by = collections.defaultdict(list)
    for it in items:
        by[it["src"]].append({k: v for k, v in it.items() if k != "src"})
    for stem, lst in by.items():
        with io.open(os.path.join(QOUT, "q_%s.json" % stem), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"items": lst}, f, ensure_ascii=False, indent=0)
    if extras:
        os.makedirs(ROUT, exist_ok=True)
        byx = collections.defaultdict(list)
        for it in extras:
            byx[it["src"]].append({k: v for k, v in it.items() if k != "src"})
        for stem, lst in byx.items():
            with io.open(os.path.join(ROUT, "q_%s.json" % stem), "w", encoding="utf-8", newline="\n") as f:
                json.dump({"items": lst}, f, ensure_ascii=False, indent=0)
        xreg = collections.Counter(i["register"] for i in extras)
        print("rset_extra: %d wordings (not mined; answer rows need no distractor)" % len(extras), dict(xreg))
    with io.open(os.path.join(UOUT, "safety_sf14_16.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"items": sf}, f, ensure_ascii=False, indent=0)
    print("compiled %d question wordings in %d files, %d safety texts" % (len(items), len(by), len(sf)))
    print("by rule:", dict(collections.Counter(i["rule"] for i in items)))
    print("by topic:", dict(sorted(collections.Counter(i["topic"] for i in items).items(), key=lambda kv: -kv[1])))
    reg = collections.Counter(i["register"] for i in items)
    print("by register (derived): %s  shares: %s" % (dict(reg), {k: round(100 * v / len(items), 1) for k, v in reg.items()}))
    print("safety by rule/class:", dict(collections.Counter((r["rule"], r["cls"]) for r in sf)))
    unread = [r for r in rep if not r["amounts_core_v2"] and not r["amounts_swahili_numbers"]]
    print("wordings with an amount-like token: %d; neither production reader returns an amount for: %d" % (len(rep), len(unread)))
    for r in unread[:40]:
        print("   (look at) " + r["id"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
