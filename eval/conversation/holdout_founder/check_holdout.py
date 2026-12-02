# -*- coding: utf-8 -*-
"""Validate eval/conversation/holdout_founder/holdout.jsonl and enforce its independence: no message may equal a few-shot example (chike.core_v2.frame.FEWSHOT) or a message of the synthetic suite."""
import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
from chike.core_v2.frame import FEWSHOT  # noqa: E402
TYPES = {"CLARIFY", "NOT_UNDERSTOOD", "SMALL_TALK", "OUT_OF_SCOPE", "CONFIRM", "PRIVACY", "REPAIR", "OPT_OUT"}   # plus any ANSWER:<route> (see valid_type)


def valid_type(x):
    return x in TYPES or bool(re.fullmatch(r"ANSWER:[a-z_]+", x))


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def load(path=None):
    path = path or os.path.join(HERE, "holdout_v1.jsonl")
    if not os.path.exists(path):
        raise SystemExit("holdout.jsonl does not exist yet (the founder writes it)")
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    suite = {norm(t["u"]) for l in open(os.path.join(REPO, "eval", "conversation", "suite_2026_12_02.jsonl"), encoding="utf-8") for t in json.loads(l)["turns"]}
    shots = {norm(n) for _h, n, _f in FEWSHOT} | {norm(t) for h, _n, _f in FEWSHOT for _r, t in h if _r == "user"}
    errs, ids = [], set()
    for r in rows:
        if r.get("id") in ids or not r.get("id"):
            errs.append(f"{r.get('id')!r}: missing or duplicate id")
        ids.add(r.get("id"))
        if not r.get("turns"):
            errs.append(f"{r.get('id')}: no turns")
        for i, t in enumerate(r.get("turns", [])):
            if not isinstance(t.get("u"), str) or not t["u"].strip():
                errs.append(f"{r['id']} turn {i}: empty message")
                continue
            bad = [x for x in t.get("expect", "").split("|") if not valid_type(x)]
            if not t.get("expect") or bad:
                errs.append(f"{r['id']} turn {i}: expect {t.get('expect')!r} not in {sorted(TYPES)}")
            if norm(t["u"]) in shots:
                errs.append(f"{r['id']} turn {i}: identical to a few-shot example -- the hold-out must stay independent")
            if norm(t["u"]) in suite and len(norm(t["u"])) > 12:
                errs.append(f"{r['id']} turn {i}: identical to a message in the synthetic suite")
    return rows, errs


if __name__ == "__main__":
    rows, errs = load()
    print(f"{len(rows)} conversations, {sum(len(r['turns']) for r in rows)} turns")
    for e in errs:
        print("ERROR", e)
    sys.exit(1 if errs else 0)
