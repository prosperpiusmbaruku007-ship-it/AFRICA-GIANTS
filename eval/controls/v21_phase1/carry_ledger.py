# -*- coding: utf-8 -*-
"""v21 phase 1: the CARRY LEDGER, offline, repo data only (no model, no e5, no sealed read). One line per row FAMILY (rule_id; H10-H12 and the H13 sub-patterns and the v20 W6 additions split out), over the train files of v17 / v18 / v19 / v20.
Columns: raw rows (with repeats across rounds), UNIQUE rows (dedup by question+history, or question+shown facts for writer rows; repeats = raw - unique), do-not-carry, then for writer rows the gate counts:
  STALE (a shown fact is no longer verbatim in the current 381-row served index), of which RE-RENDERABLE (the row's own answering key, `source` / declared key, is a current index key) and NOT re-renderable;
  PARTIAL gate (strict detector v19_parts.unanswered finds a part no shown fact answers, on a covers=true row); MULTI-PART TO READ (broad heuristic; read by a person, not dropped);
  TOPIC-vs-REPLY (the shown fact the answer overlaps most belongs to a different TOPIC FAMILY than the row's topic: an APPROXIMATION, to be read by a person);
  DISTRACTOR gate on abstain rows: the shown distractors are all a different topic family (no read), or some are the SAME family (a person reads), or unknown family.
Planted controls (R26), asserted: q19_00791 must be caught by the topic-vs-reply check, and a do-not-carry id must be excluded.
The gates here are mechanical and approximate: counts are UPPER BOUNDS on what a gate drops and a person's read can move any of them. Run: python -I eval/controls/v21_phase1/carry_ledger.py"""
import collections, hashlib, importlib.util, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
from scripts.precompute_rag_embeddings import build_fact_texts  # noqa: E402
import v19_parts as VP  # noqa: E402
import non_answering as NA  # noqa: E402
TEXTS, KEYS = build_fact_texts()[0], build_fact_texts()[1]
SERVED = set(TEXTS)
KEY_OF = dict(zip(TEXTS, KEYS))
CUR_KEYS = set(KEYS)
DNC = set(json.load(open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))["do_not_carry_all_ids"])
assert DNC and "q17_15374" in DNC
CH = NA.Checker()
FB = re.compile(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", re.S)
STOP = set("na ya wa za kwa ni la cha vya katika kama au hii huo hizo kuwa si je ni ili".split())


def facts_of(r):
    m = FB.search(r["messages"][1]["content"])
    return None if not m else [re.sub(r"^\d+\.\s", "", x) for x in m.group(1).split("\n") if x.strip()]


def toks(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2 and w not in STOP}


def broad_multi(q):
    ql = q.lower()
    asks = sum(1 for a in ("ngapi", "lini", "nani", "vipi", "kwa nini", "nini", "wapi", "kipi") if a in ql)
    return bool(re.search(r"\bna pia\b|\bpamoja na\b|\bna vilevile\b", ql)) or asks >= 2 or q.count("?") >= 2


def family_of(r):
    fam = r["rule_id"]
    if fam in ("H10", "H11", "H12") or r.get("w6_rule"):
        return fam
    return fam


PREFIX_FAMILY = {"tax": "tax", "vat": "tax", "efd": "tax", "tra": "tax", "income": "tax", "corporate": "tax", "withholding": "tax", "wht": "tax", "rent": "tax", "presumptive": "tax",
                 "paye": "payroll_labour", "sdl": "payroll_labour", "nssf": "payroll_labour", "wcf": "payroll_labour", "osha": "payroll_labour", "wage": "payroll_labour", "elra": "payroll_labour", "overtime": "payroll_labour", "leave": "payroll_labour",
                 "brela": "business_corporate", "company": "business_corporate", "business": "business_corporate", "annual": "business_corporate", "gn487a": "business_corporate", "trademark": "business_corporate", "licence": "business_corporate"}


def key_family2(key):
    """the family of an index key: its own first token when that names a family (tax_late_filing_penalty is TRA tax whatever the questions that declare it were about), else the topic map. A key whose first token is not listed falls back to the declared-topic majority."""
    if not key:
        return None
    return PREFIX_FAMILY.get(key.split("_")[0]) or CH.key_family(key)


def topic_family(r):
    return NA.TOPIC_FAMILY.get(r.get("topic"))


def main():
    seen, raw = {}, collections.Counter()
    for v in ("qwen17", "qwen17_v18", "qwen17_v19", "qwen17_v20"):
        for l in open(os.path.join(REPO, "datasets", v, "train.jsonl"), encoding="utf-8"):
            r = json.loads(l)
            fam = family_of(r)
            raw[fam] += 1
            key = hashlib.sha256((r["messages"][1]["content"] if r["kind"] == "answer" else json.dumps(r["messages"][:2], ensure_ascii=False)).encode()).hexdigest()
            if key not in seen:
                seen[key] = (v, r)
    L = collections.defaultdict(collections.Counter)
    caught_planted = False
    for key, (v, r) in seen.items():
        fam = family_of(r)
        c = L[fam]
        c["unique"] += 1
        c["v_" + v] += 1
        if r["id"] in DNC:
            c["do_not_carry"] += 1
            continue
        if r.get("sub_pattern") and r["sub_pattern"] != "-":
            c["sp_" + r["sub_pattern"]] += 1
        if r["kind"] != "answer":
            c["understand_carry_candidate"] += 1
            continue
        fs = facts_of(r)
        if fs is None:
            c["no_facts"] += 1
            continue
        healthy = all(f in SERVED for f in fs)
        covers = bool(r.get("covers"))
        sfx = "_A" if covers else "_B"
        c["writer_answer" if covers else "writer_abstain"] += 1
        if not healthy:
            c["stale"] += 1
            own = (r.get("source") or "").replace("ap:", "")
            if own in CUR_KEYS or (CH.declared(r.get("qid"), r.get("source")) & CUR_KEYS):
                c["stale_re_renderable"] += 1
                c["rr" + sfx] += 1
                c["rr%s_n%d" % (sfx, len(fs))] += 1
            else:
                c["stale_not_re_renderable"] += 1
            continue
        c["healthy"] += 1
        held = False
        if covers:
            if VP.unanswered(r["question"], fs, r["answer"] or ""):
                c["gate_partial_strict"] += 1
                held = True
            if broad_multi(r["question"]):
                c["gate_multi_part_to_read"] += 1
                held = True
            tf = topic_family(r)
            at = toks(r["answer"] or "")
            best, bs = None, 0.0
            for f in fs:
                ft = toks(f)
                s = len(at & ft) / max(1, len(at | ft))
                if s > bs:
                    best, bs = f, s
            kf = key_family2(KEY_OF.get(best)) if best else None
            if tf and kf and tf != kf:
                c["gate_topic_vs_reply_to_read"] += 1
                held = True
                if r["id"] == "q19_00791":
                    caught_planted = True
            c["healthy_held_A" if held else "healthy_free_A"] += 1
            if not held:
                c["free_A_n%d" % len(fs)] += 1
        else:
            fam_row = CH.row_family(r)
            fams = [CH.key_family(KEY_OF.get(f)) for f in fs]
            c["healthy_B"] += 1
            if fam_row is None or any(x is None for x in fams):
                c["abstain_distractor_family_unknown"] += 1
            elif any(x == fam_row for x in fams):
                c["abstain_distractor_same_family_READ"] += 1
            else:
                c["abstain_distractor_different_family"] += 1
    assert caught_planted, "planted control failed: q19_00791 was not caught by the topic-vs-reply check (R26: the gate is inert or the specimen is bad)"
    out = {"raw_by_family": dict(raw), "ledger": {k: dict(sorted(v.items())) for k, v in sorted(L.items())}}
    out["tot"] = {x: sum(v[x] for v in L.values()) for x in ("unique", "do_not_carry", "healthy", "stale", "stale_re_renderable", "stale_not_re_renderable", "gate_partial_strict", "gate_multi_part_to_read", "gate_topic_vs_reply_to_read", "abstain_distractor_same_family_READ", "abstain_distractor_different_family", "abstain_distractor_family_unknown", "understand_carry_candidate")}
    out["raw_total"] = sum(raw.values())
    json.dump(out, open(os.path.join(HERE, "carry_ledger_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out["tot"], indent=1), out["raw_total"])


if __name__ == "__main__":
    main()


# ---- the PLAN allocation (2026-12-28, master plan section B4): planned carry / re-render per family, by largest remainder over each family's candidates; totals are asserted against section B2 ----
def alloc(total, cand):
    s = sum(cand.values())
    assert s >= total, ("candidates fewer than the planned count", total, s)
    raw = {k: total * v / s for k, v in cand.items()}
    out = {k: int(x) for k, x in raw.items()}
    for k in sorted(raw, key=lambda k: -(raw[k] - out[k]))[: total - sum(out.values())]:
        out[k] += 1
    assert sum(out.values()) == total and all(out[k] <= cand[k] for k in out)
    return out


UGROUP = {"U": 600, "CV": 500, "RT": 400, "SC": 300, "ABTN": 300, "SF": 450}   # planned understand carry (B2)
WRITER_CARRY, WRITER_RERENDER, ABSTAIN_CARRY_SAME, ABSTAIN_RERENDER = 2200, 850, 60, 900


def ugroup(f):
    return "ABTN" if f[:2] in ("AB", "TN") else re.match(r"[A-Z]+", f).group(0)


def plan():
    d = json.load(open(os.path.join(HERE, "carry_ledger_out.json"), encoding="utf-8"))
    L, raw = d["ledger"], d["raw_by_family"]
    cu = {f: c.get("understand_carry_candidate", 0) for f, c in L.items() if c.get("understand_carry_candidate")}
    P = {f: {"carry": 0, "rerender": 0} for f in L}
    for g, n in UGROUP.items():
        a = alloc(n, {f: v for f, v in cu.items() if ugroup(f) == g})
        for f, v in a.items():
            P[f]["carry"] += v
    for f, v in alloc(WRITER_CARRY, {f: c.get("healthy_free_A", 0) for f, c in L.items() if c.get("healthy_free_A")}).items():
        P[f]["carry"] += v
    for f, v in alloc(WRITER_RERENDER, {f: c.get("rr_A", 0) for f, c in L.items() if c.get("rr_A")}).items():
        P[f]["rerender"] += v
    diff = {f: c.get("abstain_distractor_different_family", 0) for f, c in L.items()}
    for f, v in diff.items():
        P[f]["carry"] += v
    for f, v in alloc(ABSTAIN_CARRY_SAME, {f: c.get("abstain_distractor_same_family_READ", 0) for f, c in L.items() if c.get("abstain_distractor_same_family_READ")}).items():
        P[f]["carry"] += v
    same_left = {f: L[f].get("abstain_distractor_same_family_READ", 0) - (P[f]["carry"] - diff[f] - (P[f]["carry"] - diff[f] if False else 0)) for f in L}
    cand_rr = {f: c.get("rr_B", 0) + c.get("abstain_distractor_same_family_READ", 0) for f, c in L.items() if c.get("rr_B", 0) + c.get("abstain_distractor_same_family_READ", 0)}
    for f, v in alloc(ABSTAIN_RERENDER, cand_rr).items():
        P[f]["rerender"] += v
    return d, P


def markdown():
    d, P = plan()
    L, raw = d["ledger"], d["raw_by_family"]
    rows, tot = [], collections.Counter()
    for f, c in L.items():
        U = c["unique"]
        rep = raw[f] - U
        dnc = c.get("do_not_carry", 0)
        snr = c.get("stale_not_re_renderable", 0)
        part = c.get("gate_partial_strict", 0)
        held = c.get("healthy_held_A", 0) - part
        dropped = dnc + snr + part
        carry, rr = P[f]["carry"], P[f]["rerender"]
        reserve = U - dropped - carry - rr - held
        assert reserve >= 0, (f, U, dropped, carry, rr, held)
        share = carry / U
        flag = []
        if share < 0.5:
            flag.append("A")
        if dropped / U >= 0.3:
            flag.append("B")
        rows.append((f, raw[f], rep, U, dnc, snr, part, held, carry, rr, reserve, "%d%%" % round(100 * share), "+".join(flag)))
        for k, v in zip(("raw", "rep", "U", "dnc", "snr", "part", "held", "carry", "rr", "reserve"), rows[-1][1:11]):
            tot[k] += v
    assert tot["carry"] == 2550 + 2200 + 178 + ABSTAIN_CARRY_SAME and tot["rr"] == WRITER_RERENDER + ABSTAIN_RERENDER, dict(tot)
    hdr = "| family | raw (v17-v20) | repeats removed | UNIQUE | do-not-carry | stale, not re-renderable | PARTIAL gate | held for a read (topic-vs-reply / multi-part) | CARRIED unchanged | RE-RENDERED | RESERVE (eligible, cell full) | carried % of unique | flag |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    lines = [hdr] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    lines.append("| **TOTAL** | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d%% | |" % (tot["raw"], tot["rep"], tot["U"], tot["dnc"], tot["snr"], tot["part"], tot["held"], tot["carry"], tot["rr"], tot["reserve"], round(100 * tot["carry"] / tot["U"])))
    open(os.path.join(HERE, "carry_ledger.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    flags = collections.defaultdict(list)
    for r in rows:
        for x in r[12].split("+"):
            if x:
                flags[x].append(r[0])
    return tot, dict(flags)


if __name__ == "__main__":
    t, fl = markdown()
    print(dict(t))
    print({k: len(v) for k, v in fl.items()})
    print("B:", fl.get("B"))
