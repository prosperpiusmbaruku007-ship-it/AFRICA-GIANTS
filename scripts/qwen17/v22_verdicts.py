# -*- coding: utf-8 -*-
"""THE v22 READERS' VERDICTS (founder, 2026-12-31): from a reader's list into the sheets, and from the sheets into the numbers.
    python scripts/qwen17/v22_verdicts.py --record docs/review/v22_reads/advisor_05-08.md --by "advisor, 2026-12-31"    # fills empty VERDICT lines; never changes one
    python scripts/qwen17/v22_verdicts.py --second-pass <list> --by "..."      # a second read: may only turn an ok into a BAD
    python scripts/qwen17/v22_verdicts.py --sign batch_05,batch_06 --by "founder, 2026-12-31"      # ONLY on the founder's word, sheet by sheet, after the founder read it; refused while a verdict of the batch is open
    python scripts/qwen17/v22_verdicts.py [--check]                                      # writes accuracy.json
    python scripts/qwen17/v22_verdicts.py --blockers      # what still stops the v22 freeze
A verdict is bound to the row's digest. `usable_ids()` gives the rows training may take: signed batch, verdict ok, digest unchanged. BAD rows are dropped and still count as BAD."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v22_rows as R  # noqa: E402

READS = os.path.join(R.REPO, "docs", "review", "v22_reads")
OUT = os.path.join(READS, "accuracy.json")
HALVES = {"hard_abstains": (1, 2, 3, 4), "pairs": (5, 6, 7, 8)}
LATER = {"hard_abstains": (9, 10, 11, 12, 13), "pairs": (14, 15, 16, 17)}      # pre-approved after the two halves passed; still read row by row
BAR = 0.90
CARD = re.compile(r"(?ms)^### (\d+)\. `(v2[12]r?_\w+)`$(.*?)^VERDICT:[ \t]*(.*?)$")


def _read(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def _write(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


PLAN = 662                                     # new rows planned for v22. Fewer is accepted as a recorded deviation (founder, 2027-01-01): no top-up batch


def reader_list(text):
    """{sheet: {place: (id, verdict)}} of a list with '## batch_NN' or '## reread_NN' headings and '- n. `id`: ok' or '- n. `id`: BAD: reason' lines. Any other list line raises."""
    out, b = {}, None
    for line in text.splitlines():
        m = re.match(r"## ((?:batch|reread)_\d\d)\b", line)
        if m:
            b = m.group(1)
            if b in out:
                raise ValueError("%s is listed twice" % b)
            out[b] = {}
        elif line.startswith("#"):
            b = None                                                                     # another section: its lines are not verdicts
        elif line.startswith("- "):
            m = re.match(r"- (\d+)\. `(v22r?_\w+)`: (ok|BAD(?: \(second pass\))?: \S.*|BAD on the A half\. \S.*)$", line.rstrip())
            if not m or b is None or int(m.group(1)) in out[b]:
                raise ValueError("not a verdict line: %s" % line[:80])
            out[b][int(m.group(1))] = (m.group(2), m.group(3).replace("BAD (second pass): ", "BAD: ").replace("BAD on the A half. ", "BAD: on the A half. "))
    return out


def cards(sheet):
    return {int(n): (i, v.strip()) for n, i, _x, v in CARD.findall(sheet)}


def fill(sheet, verdicts, by):
    """the sheet with every empty VERDICT line filled. Ids and places must be the sheet's own, all of them; a written verdict is never changed."""
    have = cards(sheet)
    if {n: i for n, (i, _v) in have.items()} != {n: i for n, (i, _v) in verdicts.items()}:
        raise ValueError("the list is not of this sheet")

    def put(m):
        v = verdicts[int(m.group(1))][1]
        new = "ok (%s)" % by if v == "ok" else "%s (%s)" % (v, by)
        if m.group(4).strip() not in ("", new):
            raise ValueError("row %s already holds another verdict" % m.group(1))
        return "### %s. `%s`%sVERDICT: %s" % (m.group(1), m.group(2), m.group(3), new)
    return CARD.sub(put, sheet)


def second_pass(sheet, verdicts, by):
    """a second read of a sheet that holds verdicts. It may only turn an ok into a BAD; every other verdict must be the one on the sheet."""
    have = cards(sheet)
    if {n: i for n, (i, _v) in have.items()} != {n: i for n, (i, _v) in verdicts.items()}:
        raise ValueError("the list is not of this sheet")

    def put(m):
        v, now = verdicts[int(m.group(1))][1], m.group(4).strip()
        if not now:
            raise ValueError("row %s was never read" % m.group(1))
        if re.sub(r" \([^()]*\)$", "", now) == v:
            return m.group(0)
        if not (now.startswith("ok") and v.startswith("BAD: ")):
            raise ValueError("row %s: a second pass may only turn ok into BAD" % m.group(1))
        return "### %s. `%s`%sVERDICT: %s (%s)" % (m.group(1), m.group(2), m.group(3), v, by)
    return CARD.sub(put, sheet)


def sign(sheet, by):
    left = [n for n, (_i, v) in cards(sheet).items() if not re.match(r"ok\b|BAD: \S", v)]
    if left:
        raise ValueError("open verdicts: %s" % left)
    if sheet.count("\nSIGNED: \n") != 1:
        raise ValueError("no empty signature line")
    return sheet.replace("\nSIGNED: \n", "\nSIGNED: %s\n" % by)


def state(b, reads=READS):
    """[(entry of the index file, verdict)], signature of one sheet. `b`: a batch number, or 'reread_NN'"""
    again = isinstance(b, str)
    s = _read(os.path.join(reads, (b if again else "batch_%02d" % b) + ".md"))
    got = cards(s)
    rows = [e for e in json.loads(_read(os.path.join(reads, "reread_index.json" if again else "index.json")))["rows"] if (e["sheet"] == int(b[-2:]) if again else e["batch"] == b)]
    if [e["id"] for e in rows] != [got[n][0] for n in sorted(got)]:
        raise ValueError("%s: the sheet and the index differ" % b)
    m = re.search(r"(?m)^SIGNED:[ \t]*(.*)$", s)
    return [(e, got[n][1]) for n, e in enumerate(rows, 1)], m.group(1).strip() if m else ""


def _bad(done):
    return [{"id": e["id"], "digest": e["digest"], "reason": re.sub(r" \([^()]*\)$", "", v[len("BAD: "):])} for e, v in done if not v.startswith("ok")]


def tally(batches, reads=READS):
    rows, signed = [], {}
    for b in batches:
        r, signed[b if isinstance(b, str) else "%02d" % b] = state(b, reads)
        rows += r
    done = [(e, v) for e, v in rows if v]
    return rows, done, {"rows": len(rows), "read": len(done), "ok": len(done) - len(_bad(done)), "bad": len(_bad(done)), "signed": signed, "bad_rows": _bad(done)}


def reread_sheets(reads=READS):
    return ["reread_%02d" % n for n in sorted({e["sheet"] for e in json.loads(_read(os.path.join(reads, "reread_index.json")))["rows"]})]


def accuracy(reads=READS):
    out = {"what": "GENERATED by scripts/qwen17/v22_verdicts.py from the sheets", "bar": "each half by itself: at least 90% ok at the first read; a repaired or dropped row stays BAD", "halves": {}, "batches_9_to_17": {}}
    for half, batches in HALVES.items():
        rows, done, t = tally(batches, reads)
        full = len(done) == len(rows)
        by = {str(k): "%d of %d" % (sum(e["facts"] == k and v.startswith("ok") for e, v in done), sum(e["facts"] == k for e, _v in done)) for k in (1, 2, 3)}
        out["halves"][half] = {**t, "accuracy": round(t["ok"] / len(rows), 4) if full else None, "ok_by_facts_shown": by if full else None, "result": "NOT READ" if not full else "PASS" if t["ok"] >= BAR * len(rows) else "STOP"}
    for half, batches in LATER.items():
        there = [b for b in batches if os.path.exists(os.path.join(reads, "batch_%02d.md" % b))]
        out["batches_9_to_17"][half] = tally(there, reads)[2]
    new = [*out["halves"].values(), *out["batches_9_to_17"].values()]
    out["new_rows"] = {"read": sum(t["read"] for t in new), "bad_dropped": sum(t["bad"] for t in new), "left": sum(t["ok"] for t in new), "plan": PLAN}
    out["rereads"] = tally(reread_sheets(reads), reads)[2]
    return out


def usable_ids(rows, reads=READS):
    """ids of `rows` that training may take"""
    out = set()
    by = {r["id"]: r for r in rows}
    for b in sorted({r["v22_batch"] for r in rows}):
        got, signed = state(b, reads)
        out |= {e["id"] for e, v in got if signed.startswith("founder") and v.startswith("ok") and e["id"] in by and R.digest(by[e["id"]]) == e["digest"]}
    return out


def freeze_blockers(reads=READS, rerun=os.path.join(R.REPO, "eval", "controls", "v22", "v22_vectors_2.json")):
    """why the v22 data may not be frozen yet (founder, 2027-01-01): every sheet read and signed by the founder, and the second search check done and clean. Empty list = clear. Anything missing is a blocker."""
    out = []
    for b in [*(x for v in HALVES.values() for x in v), *(x for v in LATER.values() for x in v), *reread_sheets(reads)]:
        rows, signed = state(b, reads)
        name = b if isinstance(b, str) else "batch_%02d" % b
        if any(not v for _e, v in rows):
            out.append("%s: not read" % name)
        elif not signed.startswith("founder"):
            out.append("%s: not signed" % name)
    done = json.loads(_read(rerun)) if os.path.exists(rerun) else {}
    if (done.get("final_bar") or {}).get("zero") is not True:
        out.append("the second search check is not done")
    return out


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    arg = lambda n: argv[argv.index(n) + 1]                                              # noqa: E731
    mode = next((m for m in ("--record", "--second-pass") if m in argv), None)
    if mode or "--sign" in argv:
        todo = reader_list(_read(arg(mode))) if mode else dict.fromkeys(arg("--sign").split(","))
        new = {}
        for b, v in todo.items():
            p = os.path.join(READS, b + ".md")
            new[p] = (fill if mode == "--record" else second_pass)(_read(p), v, arg("--by")) if v else sign(_read(p), arg("--by"))
        for p, s in new.items():
            _write(p, s)
    if "--blockers" in argv:
        left = freeze_blockers()
        print("\n".join(left) or "no blocker")
        return 1 if left else 0
    s = json.dumps(accuracy(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        ok = os.path.exists(OUT) and _read(OUT) == s
        print("OK: current" if ok else "STALE")
        return 0 if ok else 1
    _write(OUT, s)
    a = accuracy()
    for k, v in [*a["halves"].items(), *(("9-17 " + k, v) for k, v in a["batches_9_to_17"].items()), ("rereads", a["rereads"])]:
        print(k, {x: v[x] for x in ("rows", "read", "ok", "bad", "accuracy", "ok_by_facts_shown", "result", "signed") if x in v})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
