# -*- coding: utf-8 -*-
"""v22 ROWS AGAINST THE SPENT v21 DEV AND r3: ids, scores and hashes only, never DEV text. The same rule and reader as v21_overlap_guard.py (word-set Jaccard >= 0.7 or a shared run of 8 words).
    python scripts/qwen17/v22_overlap_guard.py [--check]      # exit 0 clean, 1 hits or stale, 2 could not run (never a pass)
It reads the questions this repository WROTE for v22 (pairs, valid file, read batches). The sealed v21 set and the v22 DEV set are separate cells, not done here."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import v21_overlap_guard as G  # noqa: E402
import v22_rows as R  # noqa: E402

OUT = os.path.join(R.REPO, "docs", "v22_new_rows", "overlap_hits.json")


def questions():
    """{question: row id} of every v22 row that exists."""
    out = {}
    for n in sorted(os.listdir(R.OUT)):
        if n.startswith("batch_") and n.endswith(".json"):
            with io.open(os.path.join(R.OUT, n), encoding="utf-8") as f:
                out.update({r["question"]: r["id"] for r in json.load(f)["rows"]})
    with io.open(os.path.join(R.REPO, "datasets", "qwen17_v22", "valid_shapes.jsonl"), encoding="utf-8") as f:
        out.update({r["question"]: r["id"] for r in map(json.loads, f)})
    return out


def report(items, pins, qs):
    ids = {G.V.qsha(G.V.norm(q)): i for q, i in qs.items()}
    return {"what": "v22 rows too close to a v21 DEV or r3 item: ids, scores and hashes only", "rule": "word-set Jaccard >= 0.7 or a shared run of 8 words", "dev": pins, "questions_checked": len(ids), "questions_sha256": R.sha("\n".join(sorted(ids))),
            "hits": [dict(h, row=ids[h["question_sha"]]) for h in G.hits(list(qs), items)]}


def main(argv):
    from v21_g0 import require_g0
    require_g0()
    try:
        items, pins = G.read_dev()
        rep = report(items, pins, questions())
    except Exception as e:                                                                # a parser's message could quote the text it failed on
        print("GUARD NOT RUN: %s. This is not a pass." % type(e).__name__)
        return 2
    s = json.dumps(rep, ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        ok = os.path.exists(OUT) and io.open(OUT, encoding="utf-8").read() == s
        print("OK: current" if ok else "STALE")
        return 0 if ok and not rep["hits"] else 1
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("questions checked %d, too close %d: %s" % (rep["questions_checked"], len(rep["hits"]), [(h["row"], h["dev_id"], h["jaccard"], h["run8"]) for h in rep["hits"]]))
    return 1 if rep["hits"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
