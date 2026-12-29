# -*- coding: utf-8 -*-
"""EVERY NEW ABSTAIN ROW IS READ BESIDE ITS SHOWN FACTS, BATCH BY BATCH (founder, 2026-12-29): the word-match flags cannot see that a fact answers a question asked in other words.
    python scripts/qwen17/v21_abstain_reads.py show abstain_h08_02     # the rows of a batch beside the full text of their facts
    python scripts/qwen17/v21_abstain_reads.py record abstain_h08_02   # AFTER the read: writes the batch into docs/v21_abstain_reads.json
    python scripts/qwen17/v21_abstain_reads.py check                   # exit 1 when a batch is unread, or changed since its read
A record holds a digest of (question, shown facts), so an edited question or another shown fact makes the batch unread again. It proves WHICH rows were read, never that the reading was right."""
import collections
import datetime
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import v21_g0  # noqa: E402
RECORD = os.path.join(REPO, "docs", "v21_abstain_reads.json")
DRAFT = os.path.join(REPO, "datasets", "v21_parts", "drafts", "new_writer.jsonl")


def batches(rows):
    out = collections.defaultdict(list)
    for r in rows:
        if r.get("covers") is False:
            out[r["v21_from"].split(":")[0]].append(r)
    return dict(out)


def digest(rows):
    return hashlib.sha256(json.dumps(sorted([r["question"], r["fact_sha256"]] for r in rows), ensure_ascii=False).encode("utf-8")).hexdigest()


def unread(rows, record):
    """[reason] for every abstain batch with no record, or changed since."""
    out = []
    for b, rs in sorted(batches(rows).items()):
        x = record.get(b)
        if not x:
            out.append("%s: %d abstain rows never read beside their facts" % (b, len(rs)))
        elif x["digest"] != digest(rs):
            out.append("%s: changed since it was read on %s" % (b, x["read_on"]))
    return out


def load():
    if not os.path.exists(RECORD):
        return {}
    with io.open(RECORD, encoding="utf-8") as f:
        return json.load(f)["batches"]


def main(argv):
    v21_g0.require_g0()
    with io.open(DRAFT, encoding="utf-8") as f:
        rows = [json.loads(ln) for ln in f]
    by, rec = batches(rows), load()
    if argv[:1] == ["check"]:
        bad = unread(rows, rec)
        print("\n".join(bad) or "OK: every abstain batch was read as it stands")
        return 1 if bad else 0
    if argv[:1] == ["show"]:
        for b in argv[1:]:
            for r in by[b]:
                print("%s | %s\n%s" % (r["v21_from"], r["question"], "\n".join("      - " + t for t in r["facts"])))
        return 0
    if argv[:1] == ["record"] and argv[1:]:
        for b in argv[1:]:
            rec[b] = {"digest": digest(by[b]), "rows": len(by[b]), "read_on": datetime.date.today().isoformat(), "result": "no shown fact answers its question"}
        with io.open(RECORD, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"what": "new abstain batches read beside their shown facts (scripts/qwen17/v21_abstain_reads.py)", "batches": dict(sorted(rec.items()))}, ensure_ascii=False, indent=1) + "\n")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
