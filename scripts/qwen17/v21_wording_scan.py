# -*- coding: utf-8 -*-
"""UNGROUNDED WORDING (founder, 2026-12-30, G2 fix 3): one mechanical pass over the answered rows of the v21 train file. REPORT ONLY; it fixes and refuses nothing.
    python scripts/qwen17/v21_wording_scan.py        # writes docs/review/v21_g2/ungrounded_wording_ids.md (ids and family only, no text)
A row is listed when its reply holds RUN or more consecutive words, none of which is a word of any fact it shows. Words are compared as written, lower case, so a run also appears when the reply only inflects or rephrases a fact: a listed row is
one to READ, not one that is wrong. Two things are told apart: a run made partly of the asker's own words, and a run in the sentence that says what is missing (`Sina taarifa kuhusu ...`), which by design no fact can hold."""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
RUN = 5
OUT = os.path.join(REPO, "docs", "review", "v21_g2", "ungrounded_wording_ids.md")
GROUPS = (("neither", "Runs found neither in a shown fact nor in the question"), ("question", "Runs that hold words of the question"), ("missing", "Runs only in the sentence that names what is missing"))
_WORD = re.compile(r"[^\W_]+(?:['.,][^\W_]+)*")
_MISSING = re.compile(r"Sina taarifa[^.]*\.?")


def words(t):
    return [w.lower() for w in _WORD.findall(t or "")]


def runs(reply, facts):
    """[[words]] of every maximal run of RUN or more reply words that no fact holds. A run never crosses a sentence."""
    have, out = {w for f in facts for w in words(f)}, []
    for s in re.split(r"(?<=[.:;?!])\s+", reply or ""):
        cur = []
        for w in words(s) + [None]:
            if w is not None and w not in have:
                cur.append(w)
                continue
            if len(cur) >= RUN:
                out.append(cur)
            cur = []
    return out


def group(row):
    """'neither' | 'question' | 'missing' | None for one row."""
    if row["kind"] != "answer" or row.get("covers") is False or not row.get("answer"):
        return None
    said = " ".join([row["question"]] + [str(x) for h in (row.get("history") or []) for x in (h.values() if isinstance(h, dict) else [h])])
    rs, asked = runs(_MISSING.sub(" ", row["answer"]), row["facts"]), set(words(said))
    if rs:
        return "neither" if any(not set(r) & asked for r in rs) else "question"
    return "missing" if runs(row["answer"], row["facts"]) else None


def main():
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    import hashlib
    path = os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl")
    with io.open(path, "rb") as f:
        raw = f.read()
    rows = [json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
    from v21_register_floors import require_register_floors
    require_register_floors(rows)
    got = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        g = group(r)
        if g:
            got[g][r["v21_family"]].append(r["id"])
    n = {g: sum(len(v) for v in got[g].values()) for g, _t in GROUPS}
    L = ["# v21: replies with a run of %d or more words that no shown fact holds" % RUN, "", "Mechanical, report only (founder, 2026-12-30, fix 3). Train file `%s`. Ids only; a listed row is one to read, not one that is wrong. Exact word forms are compared, so an inflected or rephrased fact word counts as not held." % hashlib.sha256(raw).hexdigest()[:12],
         "", "Answered rows scanned: %d. Listed: %d." % (sum(r["kind"] == "answer" and r.get("covers") is not False for r in rows), sum(n.values())), ""]
    for g, title in GROUPS:
        L += ["## %s: %d" % (title, n[g]), ""]
        for fam in sorted(got[g]):
            L += ["**%s** (%d): %s" % (fam, len(got[g][fam]), ", ".join("`%s`" % i for i in sorted(got[g][fam]))), ""]
    if os.path.exists(OUT):
        with io.open(OUT, encoding="utf-8") as f:
            if "## Advisor's reading" in f.read():
                raise SystemExit("REFUSED: the list holds the advisor's reading; it stands for the train file it names")
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L).rstrip() + "\n")
    print(json.dumps({"scanned": len(rows), **n}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
