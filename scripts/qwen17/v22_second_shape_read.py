# -*- coding: utf-8 -*-
"""THE READ OF THE 40 SECOND-SHAPE REFUSALS, by the DEV reviewer session (it has read DEV and never the training rows). The search attached the facts, so one of them may hold the answer after all.
    python scripts/qwen17/v22_second_shape_read.py --sheet            # docs/review/v22_dev_second_shape_refusals.md
    python scripts/qwen17/v22_second_shape_read.py --record FILE      # FILE holds the reviewer's 40 lines; writes eval/results/v22_second_shape_read.json and, only if all 40 are NONE, pins the facts file for the DEV check
PRINTS ids and counts, never a question or a fact. Importing this file does nothing (R40)."""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
FACTS, SHEET, READ = "eval/controls/v22/v22_second_shape_facts.json", "docs/review/v22_dev_second_shape_refusals.md", "eval/results/v22_second_shape_read.json"
LATE = "scripts/qwen17/v22_late_pins.json"
MARK = re.compile(r"^(dv22_ss_\d{3}) (NONE|ANSWERS [123]|PART [123]|UNSURE)(?: - (.+))?$")
INTRO = '''# DEV reviewer: do the shown facts answer these 40 questions?

**For the DEV reviewer session only.** Open this file and nothing else: not `PROGRESS.md`, not `docs/decisions/`, no other file in `docs/review/`, nothing in `datasets/` or `eval/results/`. (`CLAUDE.md` asks every session to read `PROGRESS.md`; the founder lifts that for this read.) You change no file.

Chike must refuse all 40 questions, because no shown fact should answer them. The live search chose the facts, so this may be wrong for some. Judge only from the three facts as written. Do not use what you know about the law.

For each question give one line:

| write | when |
|---|---|
| `NONE` | no shown fact answers the question, and none answers a part of it |
| `ANSWERS 2` | fact 2 answers it (the lowest number, if several do) |
| `PART 2` | the question has more than one part, and fact 2 answers one of them |
| `UNSURE` | you cannot decide; say why |

A fact on the same topic that does not hold what was asked is still `NONE`. If a fact lets a careful person work the answer out, it is `ANSWERS`.

**Reply with exactly 40 lines and nothing else**, for example:
```
dv22_ss_900 NONE
dv22_ss_901 ANSWERS 1 - says the deadline that is asked
```

Facts file: sha256 `%s`
'''


def _json(repo, p):
    with io.open(os.path.join(repo, p), encoding="utf-8") as f:
        return json.load(f)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def refusals(repo=REPO):
    """[(id, question, [3 fact texts])] in order; the shown facts at 1 and 2 are the first ones of the same three, or a refusal"""
    texts = {r["key"]: r["text"] for r in _json(repo, "scripts/v22_index_final.json")["rows"]}
    got = _json(repo, FACTS)["items"]
    out = []
    for i in _json(repo, "eval/dev_v22/dev_v22_items.json")["items"]:
        if i["block"] == "second_shape" and i["expect"] == "refuse":
            s = got[i["item_id"]]
            if s["1"] != s["3"][:1] or s["2"] != s["3"][:2] or set(i["fact_keys"]) & set(s["3"]):
                raise SystemExit("REFUSED: %s shows facts that one reading of three does not cover" % i["item_id"])
            out.append((i["item_id"], i["question"], [texts[k] for k in s["3"]]))
    return out


def sheet(repo=REPO):
    out = [INTRO % sha(os.path.join(repo, FACTS))]
    for n, (i, q, facts) in enumerate(refusals(repo), 1):
        out.append("\n## %d. `%s`\n**%s**\n\n%s\n" % (n, i, q, "\n".join("%d. %s" % (k, t) for k, t in enumerate(facts, 1))))
    return "".join(out)


def parse(text, ids):
    """{id: (verdict, note)}; every line must be a mark and every id must be there once"""
    got = {}
    for ln in (x.strip() for x in text.splitlines()):
        if not ln or ln.startswith("```"):
            continue
        m = MARK.match(ln)
        if not m or m[1] in got:
            raise SystemExit("REFUSED: not a mark, or given twice: %s" % ln[:40])
        got[m[1]] = (m[2], m[3] or "")
    if set(got) != set(ids):
        raise SystemExit("REFUSED: %d ids missing, %d unknown" % (len(set(ids) - set(got)), len(set(got) - set(ids))))
    return got


def record(text, repo=REPO):
    """the read is stored by id; the facts file is pinned only when all 40 are NONE"""
    got, h = parse(text, [i for i, _q, _f in refusals(repo)]), sha(os.path.join(repo, FACTS))
    odd = {i: v for i, (v, _n) in got.items() if v != "NONE"}
    write(os.path.join(repo, READ), {"what": "the DEV reviewer session's read of the 40 second-shape refusals (ids and verdicts only)", "facts_sha256": h, "read": len(got), "verdicts": {i: v for i, (v, _n) in sorted(got.items())}})
    if not odd:
        p = _json(repo, LATE)
        p["dev_pins"]["second_shape_sha256"] = h
        write(os.path.join(repo, LATE), p)
    return odd


def write(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


def main(argv):
    import v22_gates
    v22_gates.require_all()
    if "--sheet" in argv:
        with io.open(os.path.join(REPO, SHEET), "w", encoding="utf-8", newline="\n") as f:
            f.write(sheet())
        print("wrote %s: %d questions" % (SHEET, len(refusals())))
        return 0
    with io.open(argv[argv.index("--record") + 1], encoding="utf-8") as f:
        odd = record(f.read())
    print("all 40 are NONE: the facts file is pinned" if not odd else "NOT PINNED, %d to repair: %s" % (len(odd), odd))
    return 1 if odd else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
