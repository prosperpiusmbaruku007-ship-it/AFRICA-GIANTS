# -*- coding: utf-8 -*-
"""THE 400 GATE QUESTIONS WITH THE KEYS THE FOUNDER SETTLED (eval/controls/v21_gate_keys/verdicts.json). One loader for the live re-judge AND stage 2, so both sides are graded by the same keys. The frozen gate files are never edited.
`questions()` REFUSES while any conflict is open, when a gate file changed under the verdicts, or when the verdicts say something other than fix / keep. Importing this module does nothing (R40)."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
VERDICTS = os.path.join("eval", "controls", "v21_gate_keys", "verdicts.json")
# the gate files the conflicts were read against
GATE_SHA256 = {
    "eval/accuracy_gate/eval_questions_001.jsonl": "90f857dc1b65ceb73ed4d273b1d0fec0708632f906e5ea8a5f376ab2d6eeac62",
    "eval/accuracy_gate/eval_questions_002_additions.jsonl": "2123ee81b109e672a20f2241f00b183e573a6e65d7a79d2b19750d89670fe24a",
    "eval/accuracy_gate/eval_questions_003.jsonl": "5796fd731f866b3c42d3404c56f033a4602890f7fc217ad3636322eb00d27a8d",
}


def questions(repo=REPO, verdicts=None):
    """(rows, summary). A "fix" row carries the proposed key, the old one stays under `_key_was`; its stale English key is emptied."""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import eval_gate400 as G
    for rel, want in GATE_SHA256.items():
        with io.open(os.path.join(repo, rel), "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != want:
            raise ValueError("REFUSED: %s changed after its keys were checked (pinned %s, on disk %s)" % (rel, want[:12], got[:12]))
    if verdicts is None:
        with io.open(os.path.join(repo, VERDICTS), encoding="utf-8") as f:
            verdicts = json.load(f)
    v = verdicts["conflicts"]
    odd = sorted(i for i, c in v.items() if c.get("founder") not in ("fix", "keep"))
    if odd or not v:
        raise ValueError("REFUSED: %d gate-key conflicts have no founder answer (%s): see docs/review/v21_gate_key_conflicts.md" % (len(odd), ", ".join(odd[:6])))
    rows, seen = [], set()
    for r in G.load_questions(repo):
        c = v.get(r["id"])
        if c:
            seen.add(r["id"])
            if c["founder"] == "fix":
                r = dict(r, _key_was=r["correct_answer_sw"], correct_answer_sw=c["proposed_key"], answer_type=c["answer_type"], correct_answer_en="")
        rows.append(r)
    if seen != set(v):
        raise ValueError("REFUSED: conflicts name questions the gate does not have: %s" % sorted(set(v) - seen))
    return rows, {"fixed": sorted(i for i, c in v.items() if c["founder"] == "fix"), "kept": sorted(i for i, c in v.items() if c["founder"] == "keep")}
