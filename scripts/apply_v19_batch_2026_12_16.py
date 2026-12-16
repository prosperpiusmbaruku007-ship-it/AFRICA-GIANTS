# -*- coding: utf-8 -*-
"""Register the 119 founder-approved v19 statements (batches 1, 2, 2b, 3, 4, 5, 6 of docs/answer_statements/v19_batch_0*; the founder's approval is recorded in each note and was restated 2026-12-16) as BATCH_13 of the writer's statement
sources, exactly as scripts/apply_coverage_batch_2026_12_12.py did for BATCH_12: the text IS the approved served text of scripts/v19_index_rows.json; each approval is pinned by sha256 in docs/answer_statements/approvals.json ("13").
Idempotent.    python scripts/apply_v19_batch_2026_12_16.py"""
import hashlib
import io
import json
import os

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATE = "2026-12-16"


def _sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def main():
    rows = json.load(io.open(os.path.join(REPO, "scripts", "v19_index_rows.json"), encoding="utf-8"))["rows"]
    ap = os.path.join(REPO, "scripts", "qwen17", "answer_statements.py")
    a = io.open(ap, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in a else "\n"
    if "BATCH_13" not in a:
        block = "BATCH_13 = {" + nl + nl.join("    %r: (%r, %r)," % (k, v["text"], "founder-approved v19 batch %s #%s (2026-12-16); source: %s" % (v["batch"], v["num"], v["source"][:110])) for k, v in rows.items()) + nl + "}" + nl + nl
        anchor = "# Founder waiver (2026-12-08)"
        assert a.count(anchor) == 1
        a = a.replace(anchor, block + anchor, 1)
        assert a.count('"12": BATCH_12}') == 2, a.count('"12": BATCH_12}')
        a = a.replace('"12": BATCH_12}', '"12": BATCH_12, "13": BATCH_13}')
        io.open(ap, "w", encoding="utf-8", newline="").write(a)
    # statement_rows.approved_statements() adds "13" ONLY when CHIKE_V19_SOURCES is set (the v19 build), so the v18 source set and the pinned relabel sidecar are untouched.
    stp = os.path.join(REPO, "scripts", "qwen17", "statements_status.py")
    t = io.open(stp, encoding="utf-8", newline="").read()
    if '"BATCH_13"' not in t:
        t = t.replace('"BATCH_11", "BATCH_12")', '"BATCH_11", "BATCH_12", "BATCH_13")')
    io.open(stp, "w", encoding="utf-8", newline="").write(t)
    apv = os.path.join(REPO, "docs", "answer_statements", "approvals.json")
    d = json.load(io.open(apv, encoding="utf-8"))
    d.setdefault("13", {})
    for k, v in rows.items():
        d["13"][k] = {"by": "founder", "date": DATE, "number": v["num"], "text_sha256": _sha(v["text"]), "source": "v19 statement batch %s #%s, approved by the founder (batch notes docs/answer_statements/v19_batch_0*; restated 2026-12-16)" % (v["batch"], v["num"])}
    io.open(apv, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("BATCH_13 statements:", len(rows))


if __name__ == "__main__":
    main()
