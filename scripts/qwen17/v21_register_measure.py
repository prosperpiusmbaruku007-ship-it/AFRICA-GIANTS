# -*- coding: utf-8 -*-
"""v21 T3 step 1: build the typo LEXICON, MEASURE the register detector over the v17-v20 carry pool, and write the 40-row VALIDATION SHEET (docs/review/v21_register_validation.md). Offline, no model, no sealed read.
    python -I scripts/qwen17/v21_register_measure.py            # lexicon + measurement (eval/controls/v21_phase1/register_lexicon.json, register_measure_out.json) + sheet
The lexicon is every word seen >= 3 times in the pool's answers, facts and questions (a legitimate rare word that recurs is KNOWN, so never a typo). The sheet shows 20 rows the detector calls real-user and 20 it calls formal, mixed over answer and understand rows, the four train rounds and the rule families, drawn with a fixed seed; safety (SF) rows are left for the G2 safety reads. Each row has an empty founder verdict: AGREE / DISAGREE (and what it should be)."""
import collections, hashlib, io, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import register_detector as D  # noqa: E402

VERS = ["qwen17", "qwen17_v18", "qwen17_v19", "qwen17_v20"]
OUT = os.path.join(REPO, "eval", "controls", "v21_phase1")
SHEET = os.path.join(REPO, "docs", "review", "v21_register_validation.md")
SEED = 20261228


def load_pool():
    """unique rows over the four train files, by (kind, question, history); first round wins."""
    seen = {}
    for v in VERS:
        for line in io.open(os.path.join(REPO, "datasets", v, "train.jsonl"), encoding="utf-8"):
            r = json.loads(line)
            k = (r["kind"], r["question"], json.dumps(r.get("history", []), ensure_ascii=False))
            if k not in seen:
                r["_round"] = v
                seen[k] = r
    return list(seen.values())


def build_lexicon(rows):
    cnt = collections.Counter()
    for r in rows:
        for t in re.findall(r"[a-zA-Z']+", " ".join([r.get("answer") or "", r["question"]] + (r.get("facts") or []))):
            cnt[t.lower()] += 1
    return {w: c for w, c in sorted(cnt.items()) if c >= 3}


def family(r):
    return re.match(r"[A-Z]+", r["rule_id"]).group(0)


def measure(rows, lex):
    by = collections.defaultdict(collections.Counter)
    sig = collections.Counter()
    for r in rows:
        d = D.detect(r["question"], lex)
        r["_d"] = d
        by[r["kind"]][d["verdict"]] += 1
        by["family:" + family(r)][d["verdict"]] += 1
        by["register_field:%s" % r.get("register")][d["verdict"]] += 1
        for s in d["strong"] + d["weak"]:
            sig[s] += 1
    return {k: dict(v) for k, v in sorted(by.items())}, dict(sig)


def draw(rows):
    rng = random.Random(SEED)
    pick = {}
    for verdict in ("real_user", "formal"):
        pool = [r for r in rows if r["_d"]["verdict"] == verdict and family(r) != "SF" and not r["rule_id"].startswith("SF")]
        groups = collections.defaultdict(list)
        for r in pool:
            groups[(r["kind"], r["_round"])].append(r)
        keys = sorted(groups)
        out = []
        while len(out) < 20:                                         # round-robin over (kind, round) so the sources are mixed
            for k in keys:
                if len(out) < 20 and groups[k]:
                    out.append(groups[k].pop(rng.randrange(len(groups[k]))))
        pick[verdict] = out
    mixed = pick["real_user"] + pick["formal"]
    rng.shuffle(mixed)                                               # the reader does not see the verdict order
    return mixed


def write_sheet(rows40):
    L = ["# v21 register detector: validation sheet (T3 step 1, 2026-12-28)", "",
         "**What this is.** The register detector (`scripts/qwen17/register_detector.py`) decides whether a question is REAL-USER register (how a person types on a phone: colloquial amounts like \"laki mbili na nusu\", typos, slang, English loan words, fragments) or FORMAL / business. The register floors of the plan (35% of answer and abstain rows, 50% of understand rows, 60% of safety hard negatives) are counted with it, so it is only as good as this read.",
         "**What to do.** For each row read the question and the detector's verdict. Write AGREE or DISAGREE in the last column; for DISAGREE write what it should be and (if you can) why. 40 rows in 2 batches of 20: 20 the detector calls real-user and 20 it calls formal, mixed over answer and understand rows and the four training rounds (shuffled, so the verdict order tells you nothing). Safety rows are left for the safety reads. Only the question is shown; the answer and the facts are not part of this check.",
         "**Signals.** *strong* (one is enough): colloquial_amount, slang, typo, elongation, chat_abbrev. *weak* (two together, with no formal marker): loanword, fragment, lowercase_nopunct, casual_opener. *formal* markers hold weak signals back.", ""]
    for b in range(2):
        L += ["## Batch %d" % (b + 1), "", "| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |", "|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(rows40[b * 20:(b + 1) * 20], b * 20 + 1):
            d = r["_d"]
            q = r["question"].replace("|", "/").replace("\n", " ")
            L.append("| %d | %s | %s / %s | **%s** | %s | %s | %s |  |" % (i, q, r["kind"], r["_round"], d["verdict"], ", ".join(d["strong"]) or "-", ", ".join(d["weak"]) or "-", ", ".join(d["formal"]) or "-"))
        L.append("")
    io.open(SHEET, "w", encoding="utf-8", newline="\n").write("\n".join(L))


def sheet_verdicts(path):
    """{row number: founder verdict} of a validation sheet; only rows whose last column is filled."""
    out = {}
    if os.path.exists(path):
        for line in io.open(path, encoding="utf-8"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) == 8 and c[0].isdigit() and c[7]:
                out[int(c[0])] = c[7]
    return out


def sheet_has_verdicts(path):
    return bool(sheet_verdicts(path))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    rows = load_pool()
    lex = build_lexicon(rows)
    io.open(os.path.join(OUT, "register_lexicon.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(lex, ensure_ascii=False, sort_keys=True))
    by, sig = measure(rows, lex)
    keep = sheet_has_verdicts(SHEET)                                                  # a validated sheet is a record: a re-measure never redraws or overwrites it
    if keep:
        sheet_ids = json.load(io.open(os.path.join(OUT, "register_measure_out.json"), encoding="utf-8"))["sheet_ids"]
    else:
        rows40 = draw(rows)
        write_sheet(rows40)
        sheet_ids = [r["id"] for r in rows40]
    res = {"what": "register detector measured over the unique v17-v20 train rows (counts only)", "unique_rows": len(rows), "lexicon_words": len(lex), "lexicon_sha256": hashlib.sha256(json.dumps(lex, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
           "verdict_by_group": by, "signal_counts": sig, "sheet_ids": sheet_ids, "seed": SEED}
    io.open(os.path.join(OUT, "register_measure_out.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(res, indent=1, ensure_ascii=False))
    k = res["verdict_by_group"]
    for kind in ("answer", "understand"):
        t = sum(k[kind].values())
        print("%s: real_user %d of %d (%.1f%%)" % (kind, k[kind].get("real_user", 0), t, 100.0 * k[kind].get("real_user", 0) / t))
    print("signals", sig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
