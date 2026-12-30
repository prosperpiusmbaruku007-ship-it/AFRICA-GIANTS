# -*- coding: utf-8 -*-
"""ROWS THAT WAIT FOR T1's INDEX FREEZE (founder, 2026-12-29): a row that SHOWS a fact of docs/v21_t1_waiting_fact_keys.json, as the answering fact or as a distractor, is WAITING and enters no build until the freeze.
    python scripts/qwen17/v21_waiting.py            # writes datasets/v21_parts/waiting_report.json (ids per file and family)
    python scripts/qwen17/v21_waiting.py --check
The list is a copy of docs/v21_v2_waiting_fact_keys.json on branch v21-t1; it is matched on the SERVED TEXT (sha256), so a row is found by what it shows. `refuse_waiting(rows)` is the gate of the final assembler."""
import collections
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import v21_g0  # noqa: E402
LIST = os.path.join(REPO, "docs", "v21_t1_waiting_fact_keys.json")
PARTS = os.path.join(REPO, "datasets", "v21_parts")
REPORT = os.path.join(PARTS, "waiting_report.json")


def load(path=None):
    """{sha256 of the served text: key}; empty once T1 records the freeze. An unreadable or miscounted list is an error, never "nothing waits"."""
    with io.open(path or LIST, encoding="utf-8") as f:
        d = json.load(f)
    if d["count"] != len(d["keys"]) or not d["keys"]:
        raise ValueError("the waiting list is damaged: count %r, %d keys" % (d["count"], len(d["keys"])))
    if not d["status"].startswith("WAITING"):
        if not d["status"].startswith("FROZEN"):
            raise ValueError("unknown status of the waiting list: %r" % d["status"])
        return {}
    return {v["served_text_sha256_today"]: k for k, v in d["keys"].items()}


def listed():
    """the keys of the list, ended or not: the batches written while it stood took no distractor from it, and keep the facts they were read with."""
    with io.open(LIST, encoding="utf-8") as f:
        return set(json.load(f)["keys"])


def keys_shown(row, waiting):
    import hashlib
    return sorted({waiting[h] for h in (hashlib.sha256(t.encode("utf-8")).hexdigest() for t in row.get("facts") or []) if h in waiting})


def refuse_waiting(rows, waiting=None):
    w = load() if waiting is None else waiting
    bad = [(r["id"], k) for r in rows for k in [keys_shown(r, w)] if k]
    if bad:
        sys.stderr.write("REFUSED: %d rows show a fact that waits for T1's index freeze, first: %s %s\n" % (len(bad), bad[0][0], bad[0][1]))
        raise SystemExit(1)


def report(parts=None, waiting=None):
    w, out, fam = load() if waiting is None else waiting, {}, collections.Counter()
    for p in sorted(glob.glob(os.path.join(parts or PARTS, "**", "*.jsonl"), recursive=True)):
        ids = []
        with io.open(p, encoding="utf-8") as f:
            for ln in f:
                r = json.loads(ln)
                if keys_shown(r, w):
                    ids.append(r["id"])
                    fam[r["v21_family"]] += 1
        out[os.path.relpath(p, parts or PARTS).replace(os.sep, "/")] = sorted(ids)
    return {"what": "rows waiting for T1's index freeze (scripts/qwen17/v21_waiting.py)", "facts_waiting": len(w), "rows_waiting": sum(map(len, out.values())), "by_family": dict(sorted(fam.items())), "files": out}


def main(argv):
    v21_g0.require_g0()
    t = json.dumps(report(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        ok = os.path.exists(REPORT) and io.open(REPORT, encoding="utf-8", newline="").read() == t
        print("OK: the waiting report is current" if ok else "STALE: waiting_report.json")
        return 0 if ok else 1
    with io.open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    print(json.dumps({k: v for k, v in json.loads(t).items() if k != "files"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
