# -*- coding: utf-8 -*-
"""Load and apply the R37 gate-key sidecar (eval/results/gate_key_sidecar_2026_12_10.json) WITHOUT editing the frozen gate file. `load` REFUSES when the sidecar's pinned sha256 does not match the gate file on disk (a key repair is a claim about bytes);
`apply` returns copies of question rows with the corrected fields and the old values kept under `_key_sidecar`. Pure Python. Importing this module does nothing (R40)."""
import copy
import hashlib
import io
import json
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SIDECAR = os.path.join(REPO, "eval", "results", "gate_key_sidecar_2026_12_10.json")
GATE = "eval/accuracy_gate/eval_questions_001.jsonl"


def load(path=SIDECAR, repo=REPO):
    doc = json.load(io.open(path, encoding="utf-8"))
    want = doc["pins"][GATE + "_sha256"]
    got = hashlib.sha256(io.open(os.path.join(repo, GATE), "rb").read()).hexdigest()
    if got != want:
        raise ValueError("the gate file changed under the sidecar (pinned %s, on disk %s): the sidecar is refused, not applied" % (want[:12], got[:12]))
    return doc


def apply(rows, doc):
    out = []
    for r in rows:
        c = (doc["key_corrections"] or {}).get(r.get("id"))
        if not c:
            out.append(r)
            continue
        n = copy.deepcopy(r)
        n["_key_sidecar"] = {"was": c["was"], "date": "2026-12-10"}
        n.update(c["corrected"])
        out.append(n)
    return out
