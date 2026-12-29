# -*- coding: utf-8 -*-
"""v21 PC6 blast radius: every distinct text naming WCF in the committed datasets and non-sealed eval files, through scripts/check_locked_facts.check_pair for the two accident-reporting facts, WITH and WITHOUT the
other-duty rule. Offline, under a minute. Sealed, held-out and hold-out files are never opened.

  python eval/controls/v21_phase1/sweep_n4_detector.py [OUT.json]"""
import glob
import io
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def _strings(o):
    if isinstance(o, str):
        if 20 < len(o) < 4000 and "wcf" in o.lower():
            yield o
    elif isinstance(o, (dict, list)):
        for v in (o.values() if isinstance(o, dict) else o):
            yield from _strings(v)


def texts():
    out = set()
    files = glob.glob(os.path.join(REPO, "datasets", "**", "*.jsonl"), recursive=True) + glob.glob(os.path.join(REPO, "eval", "**", "*.json*"), recursive=True) + [os.path.join(REPO, "kaggle", "rag_facts_text.json")]
    for f in files:
        rel = os.path.relpath(f, REPO).lower()
        if any(s in rel for s in ("seal", "heldout", "holdout", "v21_pc6")) or os.path.getsize(f) > 60e6:
            continue
        raw = io.open(f, encoding="utf-8", errors="replace").read()
        try:
            objs = [json.loads(raw)]
        except ValueError:
            objs = []
            for line in raw.splitlines():
                try:
                    objs.append(json.loads(line))
                except ValueError:
                    pass
        for o in objs:
            out.update(_strings(o))
    return sorted(out)


def main():
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import check_locked_facts as C
    facts = {k: v for k, v in C.load_locked_facts(os.path.join(REPO, "scripts", "locked_facts.json")).items() if k in C.OTHER_DUTY}
    pop = texts()
    assert len(pop) > 5000, f"only {len(pop)} texts: the population is wrong"
    after = [t for t in pop if C.check_pair({"answer_sw": t}, facts)]
    rule, C._other_duty = C._other_duty, lambda *a: None
    before = [t for t in pop if C.check_pair({"answer_sw": t}, facts)]
    C._other_duty = rule
    res = {"population": "distinct texts naming WCF in datasets/, eval/ (non-sealed) and the served index", "texts": len(pop), "flagged_before": len(before), "flagged_after": len(after),
           "new_flags": len(set(after) - set(before)), "still_flagged": [t[:400] for t in after]}
    print({k: v for k, v in res.items() if k != "still_flagged"})
    if len(sys.argv) > 1:
        json.dump(res, io.open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
