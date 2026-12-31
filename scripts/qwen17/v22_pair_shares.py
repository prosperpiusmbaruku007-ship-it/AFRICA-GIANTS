# -*- coding: utf-8 -*-
"""THE A -> B RULE FOR PAIR BATCHES 9-17 (founder, 2026-12-31). In batches 5-8 the unanswered half asked for a fee, a deadline or a form more often than the answered half: a shortcut that raises wrong refusals.
    python scripts/qwen17/v22_pair_shares.py            # the shares of every pair batch that exists
From batch 9 on, for each batch: (1) every pair names what changed, one of who / what / when / where, spread evenly (counts differ by at most 2); (2) for each kind of ask, the share of B questions may exceed the share of A questions by at most 5 points.
The kinds are found by words, so a count is a close estimate, the same for A and B."""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "docs", "v22_new_rows"))
CHANGES = ("who", "what", "when", "where")
MAX_POINTS = 5
FIRST = 9
ASKS = {"fee_or_amount": re.compile(r"\bsh(?:ilingi)? ngapi\b|\b(?:elfu|laki|milioni|pesa|hela|dollar|naira|rand) ngapi\b|\bkiasi gani\b|\bbei gani\b|\b(?:ada|fee|fees|gharama|bei|cost|faini|fine|bill)\b[^?]*\b(?:ngapi|kiasi|gani)\b|\b(?:ngapi|kiasi)\b[^?]*\b(?:ada|fee|gharama|bei)\b"),
        "deadline_or_days": re.compile(r"\b(?:siku|miezi|miaka|masaa|saa|wiki|tarehe|mwezi|mwaka)\s+(?:mingapi|ngapi|gani|zipi|ipi)\b|\bmuda gani\b|\blini\b|\bdeadline\b|\b(?:siku|miezi|miaka|saa|masaa|wiki)\b[^?]{0,12}\bm?ngapi\b|\bmuda (?:upi|wa siku)\b"),
        "form": re.compile(r"\b(?:fomu|form|forms)\b")}


def asks(q):
    q = q.lower()
    return {k for k, rx in ASKS.items() if rx.search(q)}


def shares(pairs):
    """`pairs`: [(A question, B question, change or None)] -> the counts, the shares in points, and what breaks the rule"""
    n = len(pairs)
    a, b = (collections.Counter(k for p in pairs for k in asks(p[i])) for i in (0, 1))
    table = {k: {"A": a[k], "B": b[k], "points_over": round(100 * (b[k] - a[k]) / n, 1)} for k in ASKS}
    ch = collections.Counter(p[2] for p in pairs)
    bad = ["%s: B is %s points over A" % (k, t["points_over"]) for k, t in table.items() if t["points_over"] > MAX_POINTS]
    if set(ch) - set(CHANGES):
        bad.append("a pair does not name its change (who, what, when, where)")
    elif max(ch[c] for c in CHANGES) - min(ch[c] for c in CHANGES) > 2:
        bad.append("the changes are not spread evenly: %s" % dict(ch))
    return {"pairs": n, "asks": table, "changes": {c: ch[c] for c in CHANGES}, "breaks": bad}


def require(b, pairs):
    """raises when a batch from 9 on breaks the rule; batches 5-8 were read before it existed."""
    r = shares(pairs)
    if b >= FIRST and r["breaks"]:
        raise ValueError("pair batch %d: %s" % (b, "; ".join(r["breaks"])))
    return r


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    every = []
    for p in sorted(os.listdir(OUT)):
        if re.match(r"batch_\d+\.json$", p):
            with io.open(os.path.join(OUT, p), encoding="utf-8") as f:
                rows = [r for r in json.load(f)["rows"] if r["v22_kind"] == "pair"]
            if rows:
                pairs = [(r["pair_question"], r["question"], r.get("v22_change")) for r in rows]
                every += pairs
                print(p, shares(pairs)["asks"])
    print("all", shares(every)["asks"])


if __name__ == "__main__":
    main()
