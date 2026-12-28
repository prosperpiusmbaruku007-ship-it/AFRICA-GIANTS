# -*- coding: utf-8 -*-
"""v21 register detector RE-CHECK (founder, 2026-12-28): the detector was changed after the first 40-row read, so its precision is read again on rows nobody has shown the founder.
Appends ONE section to docs/review/v21_register_validation.md: 40 fresh rows (20 detected real-user, 20 detected formal; 10 answer and 10 understand rows of each; a plain seeded random draw inside each group) and every word of the known-word list with one sentence
that holds it. Verdict fields are empty. The section is written once: a second run refuses (a sheet is a record).
    python scripts/qwen17/v21_register_recheck.py"""
import collections
import glob
import io
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import register_detector as D  # noqa: E402
import v21_register_measure as M  # noqa: E402

SEED = 20261229
HEADING = "## RE-CHECK after the fix: 40 fresh rows and the known-word list (2026-12-28, awaiting the founder's read)"
# every place a training question may already have been put in front of the founder: the review sheets and the founder samples
SHOWN_GLOBS = ("docs/review/*.md", "docs/review/*.json", "docs/founder_sample*", "docs/*sample*.md", "docs/*sample*.json", "docs/pilot2_replay*")


def key(q):
    return re.sub(r"\W+", " ", (q or "").lower()).strip()


def cell(q):
    return re.sub(r"\s+", " ", q.replace("|", "/")).strip()


def classified_pool():
    import json
    lex = json.load(io.open(os.path.join(M.OUT, "register_lexicon.json"), encoding="utf-8"))
    rows = M.load_pool()
    M.measure(rows, lex)                                                              # sets r["_d"]
    return rows




def shown_before(pool=None):
    """the normalised pool questions whose text occurs in any review sheet or founder sample (the re-check section itself is not counted)."""
    text = []
    for g in SHOWN_GLOBS:
        for p in sorted(glob.glob(os.path.join(REPO, g))):
            t = io.open(p, encoding="utf-8", errors="replace").read()
            text.append(key(t.split(HEADING)[0]))
    blob = " " + " ".join(text) + " "
    ids = set()
    for g in SHOWN_GLOBS:                                                             # samples that hold ids only
        for p in glob.glob(os.path.join(REPO, g)):
            ids.update(re.findall(r"\bq\d\d_\d{5}\b", io.open(p, encoding="utf-8", errors="replace").read().split(HEADING)[0]))
    return {key(r["question"]) for r in (pool or M.load_pool()) if r["id"] in ids or " %s " % key(r["question"]) in blob}


def draw_fresh(rows, shown):
    rng = random.Random(SEED)
    out, seen = [], set()
    for verdict in ("real_user", "formal"):
        for kind in ("answer", "understand"):
            pool = sorted((r for r in rows if r["_d"]["verdict"] == verdict and r["kind"] == kind and key(r["question"]) and key(r["question"]) not in shown), key=lambda r: r["id"])
            n = 0
            while n < 10:
                r = pool.pop(rng.randrange(len(pool)))
                if key(r["question"]) not in seen:
                    seen.add(key(r["question"]))
                    out.append(r)
                    n += 1
    rng.shuffle(out)
    return out


def word_examples(rows):
    """{word: (rows that hold it, the shortest question of 5+ words that holds it, else the longest shorter one)}"""
    hold = collections.defaultdict(set)
    known = D.known_words()
    for r in rows:
        for t in {x.lower() for x in D._TOKEN.findall(r["question"])} & known:
            hold[t].add(cell(r["question"]))
    out = {}
    for w, qs in hold.items():
        full = sorted((q for q in qs if len(q.split()) >= 5), key=lambda q: (len(q), q))
        out[w] = (len(qs), full[0] if full else max(sorted(qs), key=len))
    return out


def section(sample, examples):
    L = [HEADING, "",
         "**Why again.** The detector was changed after the first read, so that read no longer measures it. **The new shares (answer 26.8%, understand 47.3%) stand only after the founder's verdicts here.**",
         "**Rows 41-80.** Seeded random draw (seed %d) from the 16,019 unique v17-v20 rows: 20 the detector calls real-user, 20 it calls formal, 10 answer and 10 understand rows of each, safety rows included because the shares count them. No row whose question appears in any earlier review sheet or founder sample was eligible. Write AGREE or DISAGREE in the last column. An understand row can be a short reply inside a conversation; the detector reads only that message." % SEED,
         "**The known-word list (%d words).** The detector never calls these words typos. Claude Code chose them; nobody else has read them. Write WRONG beside any word that is a misspelling and should count as real-user. Three words are real but one question each uses them as a slip, and they were kept: `kucha`, `shabani`, `kuipa`." % len(examples), ""]
    for b in range(2):
        L += ["### Batch %d" % (b + 3), "", "| # | question | kind / round | detector | strong | weak | formal markers | founder verdict |", "|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(sample[b * 20:(b + 1) * 20], b * 20 + 41):
            d = r["_d"]
            L.append("| %d | %s | %s / %s | **%s** | %s | %s | %s |  |" % (i, cell(r["question"]), r["kind"], r["_round"], d["verdict"], ", ".join(d["strong"]) or "-", ", ".join(d["weak"]) or "-", ", ".join(d["formal"]) or "-"))
        L.append("")
    L += ["### The known-word list", "", "| word | questions that hold it | one of them | founder verdict |", "|---|---|---|---|"]
    L += ["| `%s` | %d | %s |  |" % (w, n, q) for w, (n, q) in sorted(examples.items())]
    return "\n".join(L) + "\n"


def append_section(path, text):
    old = io.open(path, encoding="utf-8").read()
    if HEADING in old:
        raise SystemExit("REFUSED: the re-check section is already in the sheet; it is a record and is not redrawn")
    io.open(path, "w", encoding="utf-8", newline="\n").write(old.rstrip("\n") + "\n\n" + text)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    rows = classified_pool()
    shown = shown_before(rows)
    sample = draw_fresh(rows, shown)
    ex = word_examples(rows)
    append_section(M.SHEET, section(sample, ex))
    print("questions already shown and excluded:", len(shown), "| drawn:", len(sample), "| words:", len(ex))
    return 0


if __name__ == "__main__":
    sys.exit(main())
