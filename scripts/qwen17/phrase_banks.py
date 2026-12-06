# -*- coding: utf-8 -*-
"""PHRASE BANKS FOR THE FLOORS PLAN (step 2, 2026-12-06): reviewed data, gated like the answer statements.

A bank is a JSON file in docs/qwen17_phrase_banks/ (`step2a_*.json` advisor, `step2b_safety.json` advisor + founder). It produces NO ROWS until every review it requires is recorded in
docs/qwen17_phrase_banks/approvals.json and PINNED to the file's sha256 (LF-normalised): an edit after the review voids it, exactly like an edited answer statement (answer_statements.approval_state).

approvals.json: {"<bank file>": {"advisor": {"by", "date", "sha256", "note"}, "founder": {...}}}
Required reviews per bank are declared IN the bank (`_required_reviews`), so adding a requirement is a change to a reviewed file, not a code change.
"""
import hashlib
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
BANK_DIR = os.path.join(REPO, "docs", "qwen17_phrase_banks")
APPROVALS = os.path.join(BANK_DIR, "approvals.json")


def sha256_lf(path):
    with open(path, "rb") as f:
        data = f.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def load_approvals():
    return json.load(io.open(APPROVALS, encoding="utf-8")) if os.path.exists(APPROVALS) else {}


def bank_files():
    return sorted(f for f in os.listdir(BANK_DIR) if f.startswith("step2") and f.endswith(".json") and f != "approvals.json") if os.path.isdir(BANK_DIR) else []


def state(fname, approvals=None):
    """('APPROVED'|'VOID ...'|'not approved ...', required roles). Every required role needs a record whose sha256 equals the CURRENT file."""
    path = os.path.join(BANK_DIR, fname)
    data = json.load(io.open(path, encoding="utf-8"))
    req = data.get("_required_reviews") or ["advisor"]
    recs = (approvals if approvals is not None else load_approvals()).get(fname, {})
    cur = sha256_lf(path)
    missing = [r for r in req if r not in recs]
    stale = [r for r in req if r in recs and recs[r].get("sha256") != cur]
    if missing:
        return "not approved (awaiting: %s)" % ", ".join(missing), req
    if stale:
        return "VOID (file changed after the %s review)" % ", ".join(stale), req
    return "APPROVED", req


def approved_banks():
    """[(file name, data)] for every bank whose required reviews are all current. A draft, a voided or a partly reviewed bank is ABSENT."""
    out = []
    ap = load_approvals()
    for fname in bank_files():
        st, _ = state(fname, ap)
        if st == "APPROVED":
            out.append((fname, json.load(io.open(os.path.join(BANK_DIR, fname), encoding="utf-8"))))
    return out


def status_table():
    ap = load_approvals()
    return [(f, state(f, ap)[0]) for f in bank_files()]
