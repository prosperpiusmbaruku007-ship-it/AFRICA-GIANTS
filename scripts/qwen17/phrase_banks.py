# -*- coding: utf-8 -*-
"""PHRASE BANKS FOR THE FLOORS PLAN (step 2, 2026-12-06): reviewed data, gated like the answer statements, with TWO gates.

A bank is a JSON file in docs/qwen17_phrase_banks/. Reviews are recorded in docs/qwen17_phrase_banks/approvals.json and PINNED to the file's sha256 (LF-normalised): an edit after a review voids it, exactly like an edited
answer statement (answer_statements.approval_state).

  BUILD gate (`_build_reviews`, default ["advisor"]): a bank with its build reviews current ENTERS THE BUILD. Without them it produces NO rows.
  TRAINING gate (`_training_reviews`, default = the build reviews): the roles whose recorded read is needed before TRAINING. A bank whose training reviews are not all current is marked **AWAITING FOUNDER**:
  its rows are built and carry `awaiting_founder: true`, and `scripts/qwen17/training_gate.py` REFUSES to pass a dataset containing any such row (founder's change of gate, 2026-12-06: the founder's reading moves to the
  END of the dataset campaign, in one pack, in priority order: every SF row, then the naturalness samples per register, then anything else flagged).

approvals.json: {"<bank file>": {"advisor": {"by", "date", "sha256", "note"}, "founder_all_rows": {...}, "founder_naturalness": {...}}}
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


def _roles(data):
    build = data.get("_build_reviews") or data.get("_required_reviews") or ["advisor"]
    training = data.get("_training_reviews") or build
    return list(build), list(training)


def _check(roles, recs, cur):
    missing = [r for r in roles if r not in recs]
    stale = [r for r in roles if r in recs and recs[r].get("sha256") != cur]
    return missing, stale


def state(fname, approvals=None):
    """-> (build_state, training_state, awaiting). build_state: 'APPROVED' | 'VOID (...)' | 'not approved (awaiting: ...)'. training_state the same for the TRAINING roles.
    awaiting: the training roles NOT yet current (empty = nothing awaited)."""
    path = os.path.join(BANK_DIR, fname)
    data = json.load(io.open(path, encoding="utf-8"))
    build, training = _roles(data)
    recs = (approvals if approvals is not None else load_approvals()).get(fname, {})
    cur = sha256_lf(path)

    def render(roles):
        missing, stale = _check(roles, recs, cur)
        if missing:
            return "not approved (awaiting: %s)" % ", ".join(missing)
        if stale:
            return "VOID (file changed after the %s review)" % ", ".join(stale)
        return "APPROVED"

    tm, ts = _check(training, recs, cur)
    return render(build), render(training), sorted(set(tm) | set(ts))


def approved_banks():
    """[(file name, data, awaiting)] for every bank whose BUILD reviews are current. `awaiting` lists the training roles not yet current (empty = cleared for training). A draft or a voided bank is ABSENT."""
    out = []
    ap = load_approvals()
    for fname in bank_files():
        b, _t, awaiting = state(fname, ap)
        if b == "APPROVED":
            out.append((fname, json.load(io.open(os.path.join(BANK_DIR, fname), encoding="utf-8")), awaiting))
    return out


def status_table():
    ap = load_approvals()
    return [(f,) + state(f, ap) for f in bank_files()]


# ---- STEP 3 (2026-12-07): ANSWER-RULE banks (AN / H / TN). Same two gates and the same hash-pinned reviews as step 2, but a SEPARATE listing: `bank_files()` stays step-2 only so the step-2 tests and the step-2 generator
# never see a step-3 file, and a step-3 DRAFT cannot trip the "every bank is APPROVED" test or enter the build.
def answer_bank_files():
    return sorted(f for f in os.listdir(BANK_DIR) if f.startswith("step3") and f.endswith(".json")) if os.path.isdir(BANK_DIR) else []


def approved_answer_banks():
    """[(file name, data, awaiting)] for every STEP-3 bank whose BUILD reviews are current (the same rule as `approved_banks`). A draft or a voided bank is ABSENT."""
    out = []
    ap = load_approvals()
    for fname in answer_bank_files():
        b, _t, awaiting = state(fname, ap)
        if b == "APPROVED":
            out.append((fname, json.load(io.open(os.path.join(BANK_DIR, fname), encoding="utf-8")), awaiting))
    return out


def answer_status_table():
    ap = load_approvals()
    return [(f,) + state(f, ap) for f in answer_bank_files()]
