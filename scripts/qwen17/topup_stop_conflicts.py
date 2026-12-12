# -*- coding: utf-8 -*-
"""STEP 1 of the top-up stop diagnosis (founder, 2026-12-12; docs/decisions/2026-12-12_topup_stop_diagnosis_rule.md): flag every OLD v17 valid row CONFLICT or CLEAN, BEFORE any per-row loss is computed.

    python scripts/qwen17/topup_stop_conflicts.py        # writes eval/results/topup_stop_conflicts_2026_12_12.json, prints counts

CONFLICT = the row's expected output violates a v18 audit rule (A1-A19, run with the audit's old-valid exemptions SWITCHED OFF so the rules actually see these rows) or states a retired fact
(the 0.3% service levy, the Cap.106 market citation, the retired S1 wording). Rows that carry no field a rule needs (the old rows have no `claim`, `qual`, `split`) are judged by what the rule can see; that is a LIMIT, stated in the output.
A14 is not a conflict (a memory measure, not a rule the answer breaks): the 55 rows whose question sits in v17 train are listed as information only, never counted as CONFLICT.
The stop slice = the first 150 rows of datasets/qwen17/valid.jsonl (the worker's eval slice; datasets/qwen17_v18/valid.jsonl carries the same 1,520 rows byte for byte, asserted here)."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, REPO)
OUT = os.path.join(REPO, "eval", "results", "topup_stop_conflicts_2026_12_12.json")
RETIRED_S1 = "Sina taarifa ya sehemu ya pili"


def _rows(p):
    with io.open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    import audit_dataset as AD
    import build_dataset as B
    import v18_fill as FILL
    rows = _rows(os.path.join(REPO, "datasets", "qwen17", "valid.jsonl"))
    v18_old = [r for r in _rows(os.path.join(REPO, "datasets", "qwen17_v18", "valid.jsonl")) if str(r["id"]).startswith("q17_")]
    assert rows == v18_old and len(rows) == 1520, "the v18 old-valid rows are not the v17 valid file"
    AD._old_valid_ids = lambda: set()                      # exemptions OFF: the point is to see what the rules say about these rows
    checks = [(n, f) for n, f in AD.CHECKS if not n.startswith("A14")]
    train_qs = {AD._normq(r["question"]) for r in _rows(os.path.join(REPO, "datasets", "qwen17", "train.jsonl"))}
    out, errs = [], {}
    for i, r in enumerate(rows):
        flags = []
        for n, f in checks:
            try:
                for why in f(r, B):
                    flags.append({"rule": n.split("_")[0], "why": why[:160]})
            except Exception as e:                           # noqa: BLE001  a check that cannot read the row is reported, not silently clean
                errs[n] = errs.get(n, 0) + 1
        blob = (r.get("answer") or "") + " " + " ".join(r.get("facts") or []) + " " + " ".join(m["content"] for m in r["messages"] if m["role"] == "assistant")
        if FILL.states_old_levy(blob):
            flags.append({"rule": "RETIRED", "why": "retired 0.3% service-levy text"})
        if FILL.MARKET_OLD in blob:
            flags.append({"rule": "RETIRED", "why": "old market-dues citation (Cap 106)"})
        if RETIRED_S1 in blob:
            flags.append({"rule": "RETIRED", "why": "retired S1 wording"})
        out.append({"id": r["id"], "idx": i, "in_slice": i < 150, "kind": r["kind"], "verdict": "CONFLICT" if flags else "CLEAN", "flags": flags,
                    "v17_train_question": AD._normq(r["question"]) in train_qs})
    sl = out[:150]
    by_rule = {}
    for o in out:
        for fl in o["flags"]:
            by_rule[fl["rule"]] = by_rule.get(fl["rule"], 0) + 1
    rep = {"valid_sha256": hashlib.sha256(open(os.path.join(REPO, "datasets", "qwen17", "valid.jsonl"), "rb").read()).hexdigest(),
           "slice_ids_sha256": hashlib.sha256("\n".join(o["id"] for o in sl).encode()).hexdigest(),
           "rows": len(out), "conflict_all": sum(o["verdict"] == "CONFLICT" for o in out), "slice_rows": len(sl), "conflict_slice": sum(o["verdict"] == "CONFLICT" for o in sl),
           "flag_counts_all_rows": by_rule, "checks_that_raised_on_some_row": errs,
           "info_v17_train_question_rows_all": sum(o["v17_train_question"] for o in out), "info_v17_train_question_rows_slice": sum(o["v17_train_question"] for o in sl),
           "limits": "old rows carry no claim/qual/split fields, so A10(a)/A11 (declared claims)/A14 see less than on new rows; understand rows are judged by A2 only. A check that raises on a row is counted in checks_that_raised_on_some_row, not treated as clean silently.",
           "rows_detail": out}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print({k: v for k, v in rep.items() if k != "rows_detail"})
    print("sha256", hashlib.sha256(open(OUT, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
