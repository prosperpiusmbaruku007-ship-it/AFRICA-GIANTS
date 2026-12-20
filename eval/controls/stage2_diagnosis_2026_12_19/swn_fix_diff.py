# -*- coding: utf-8 -*-
"""Before/after of chike.swahili_numbers on EVERY non-sealed suite text (the same 5,993 texts as the W4 scan): `snapshot <file>` records parse_amounts / parse_amounts_located / parse_count / sole_headcount outputs per text id (no text), `diff <before> <after>` lists the ids whose output changed.
Used for the 2026-12-20 repo fix of `<scale> na nusu` (= 1.5 x scale) and `laki-laki` / adjacent scale words (no value): the fix must change ONLY the targeted parses."""
import json, os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.dirname(__file__))


def snapshot(path):
    import w4_measure
    from chike import swahili_numbers as swn
    texts = w4_measure.suite_texts()
    out = {}
    for k, t in texts.items():
        row = {}
        for name, fn in (("amounts", lambda x: [str(v) for v in swn.parse_amounts(x)]), ("located", lambda x: [[p, str(v)] for p, v in swn.parse_amounts_located(x)]), ("count", lambda x: swn.parse_count(x)), ("sole_headcount", lambda x: swn.sole_headcount(x))):
            try:
                row[name] = fn(t)
            except Exception as e:                     # a parser that raises is itself a finding
                row[name] = "ERR:" + type(e).__name__
        out[k] = row
    json.dump(out, open(path, "w", encoding="utf-8"))
    return len(out)


def diff(a, b):
    A, B = json.load(open(a, encoding="utf-8")), json.load(open(b, encoding="utf-8"))
    changed = [k for k in A if A[k] != B.get(k)]
    return len(A), changed


if __name__ == "__main__":
    if sys.argv[1] == "snapshot":
        print(snapshot(sys.argv[2]), "texts snapshotted")
    else:
        n, ch = diff(sys.argv[2], sys.argv[3])
        print("texts", n, "| changed", len(ch), ch[:40])
