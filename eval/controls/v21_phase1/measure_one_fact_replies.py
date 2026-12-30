# -*- coding: utf-8 -*-
"""How many DIFFERENT replies (word-set Jaccard < 0.8, master plan B5 (d)) can one index fact give when it is shown alone? Evidence for docs/decisions/2026-12-28_v21_near_duplicate_reading.md. Counts only; reads the index text and the v21 reserve parts.
    python eval/controls/v21_phase1/measure_one_fact_replies.py        # writes measure_one_fact_replies_out.json
A reply is any non-empty choice of the fact's own sentences, or of its parts between semicolons, in order (a leading question sentence is not a reply). The set of mutually different replies is chosen greedily, shortest first, so each figure is a close estimate, not a proof of the maximum. A reply reworded by an author is not counted."""
import collections
import io
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
WANT = 6                                                                 # plan B2: 6 wordings of every fact shown alone


def pieces(text, semicolons):
    s = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    s = [x for x in s if not x.endswith("?")]
    return [p.strip() for x in s for p in x.split(";") if p.strip()] if semicolons else s


def different_replies(text, semicolons, stop=WANT + 1):
    norm = lambda t: frozenset(re.sub(r"[^\w\s]", " ", t.lower()).split())  # noqa: E731
    p = pieces(text, semicolons)[:9]
    kept = []
    for c in sorted((norm(" ".join(x)) for k in range(1, len(p) + 1) for x in itertools.combinations(p, k)), key=len):
        if c and all(len(c & y) / len(c | y) < 0.8 for y in kept):
            kept.append(c)
            if len(kept) == stop:
                break
    return len(kept)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.path.insert(0, REPO)
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts = build_fact_texts()[0]
    out = {"facts": len(texts), "wanted_per_fact": WANT}
    for name, semi in (("whole_sentences", False), ("sentences_and_semicolon_parts", True)):
        c = collections.Counter(different_replies(t, semi) for t in texts)
        out[name] = {"facts_by_number_of_different_replies": {str(k): v for k, v in sorted(c.items())}, "facts_with_fewer_than_6": sum(v for k, v in c.items() if k < WANT), "rows_possible": sum(min(k, WANT) * v for k, v in c.items()), "rows_wanted": WANT * len(texts)}
    with io.open(os.path.join(REPO, "datasets", "v21_parts", "reserve_writer.jsonl"), encoding="utf-8") as f:
        ab = [json.loads(ln) for ln in f]
    sets = collections.Counter(frozenset(r["facts"]) for r in ab if not r["covers"])
    out["reserve_abstain_rows_that_repeat_a_shown_fact_set"] = {str(n): sum(v - 1 for k, v in sets.items() if len(k) == n) for n in (1, 2, 3)}
    with io.open(os.path.join(HERE, "measure_one_fact_replies_out.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
