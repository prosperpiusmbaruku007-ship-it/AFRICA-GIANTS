# -*- coding: utf-8 -*-
"""After scripts/qwen17/build_v20.py: the AUDIT over ALL rows of datasets/qwen17_v20 (the R50 limb (a): the same checks as the v17-v19 audits, run on THIS dataset's bytes, including the H14 abstain ceiling with the real numbers) and the regeneration of the
coverage grid (docs/chike_coverage_grid.md, the v20 axes). It does NOT draw any sample (the random 30 is stop point 3, run by scripts/qwen17/w6_new_rows_sample.py after the founder's go) and records no verdict.
    python scripts/qwen17/v20_finish.py            # audit, then the grid
Importing this module does nothing (R40)."""
import collections
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(REPO, "datasets", "qwen17_v20")


def _setup():
    os.environ["CHIKE_V19_SOURCES"] = "1"                                            # BEFORE build_dataset is imported (the v19 statements are sources)
    os.chdir(REPO)
    import audit_dataset as AD
    AD.OUTDIR = OUTDIR
    import build_v19 as BV19
    import v18_authored as VA
    import answer_statements as AS
    BV19.register(VA, set(AS.BATCH_13))
    return AD


def audit():
    AD = _setup()
    import build_dataset as B                                                       # noqa: N813
    return AD.run(OUTDIR, B, checks=AD.ALL_CHECKS)


def grid():
    """Regenerate docs/chike_coverage_grid.md over the v20 train + valid rows (the withheld H13 file is reported in the build report, not in the grid)."""
    _setup()
    import build_dataset as B                                                       # noqa: N813
    import outputs as O
    import re
    rows = []
    for fn in ("train.jsonl", "valid.jsonl"):
        with io.open(os.path.join(OUTDIR, fn), encoding="utf-8") as f:
            rows += [dict(json.loads(l), _file=fn) for l in f if l.strip()]
    spec = io.open(os.path.join(B.REPO, "docs", "chike_behaviour_spec.md"), encoding="utf-8").read()
    rules = re.findall(r"^\| ((?:U|CV|RT|AN|H|SC|SF|AB|TN)\d+) \|", spec, re.M)
    alloc = json.load(io.open(os.path.join(HERE, "allocation.json"), encoding="utf-8"))
    heavy = set(alloc["HEAVY"])
    rep = {}
    for rid in rules:
        prim = [r for r in rows if r["rule_id"] == rid]
        qs = [B.norm(r["question"]) for r in prim]
        floor = 0 if (rid in O.HANDLER_OWNED or rid in O.PROPERTY_RULES) else O.FLOOR_OVERRIDES.get(rid, 200 if rid in heavy else 50)
        tcount = collections.Counter(r.get("template") for r in prim)
        rep[rid] = {"floor": floor, "primary": len(prim), "any": sum(1 for r in rows if rid in r["rule_ids"]), "distinct_questions": len(set(qs)), "distinct_templates": len(tcount), "dup_share": round(1 - len(set(qs)) / len(qs), 3) if qs else None,
                    "valid_rows": sum(1 for r in prim if r["_file"] == "valid.jsonl"), "under_floor": len(prim) < floor, "mostly_one_template": bool(prim) and max(tcount.values()) / len(prim) > 0.5}
    ans, dis, abst = collections.Counter(), collections.Counter(), collections.Counter()
    text2key = {v["text"]: v["fact_key"] for v in B.SOURCES.values()}
    text2key.update({txt: k for k, txt in zip(B.FACT_KEYS, B.FACT_TEXTS)})
    for r in rows:
        if r["kind"] != "answer" or not r.get("source"):
            continue
        mains = [s for s in r["source"].split("+") if s in B.SOURCES]
        main_texts = {B.SOURCES[s]["text"] for s in mains} | {B.KEY2ROW.get(B.SOURCES[s]["fact_key"]) for s in mains}
        for s in mains:
            (ans if r["covers"] else abst)[B.SOURCES[s]["fact_key"]] += 1
        for x in r["facts"]:
            if x in text2key and x not in main_texts:
                dis[text2key[x]] += 1
    facts = {}
    for k in B.FACT_KEYS:
        a, d, b = ans[k], dis[k], abst[k]
        facts[k] = {"topic": B.FACT_TOPIC[k], "answered": a, "distractor": d, "abstain": b, "status": "covered" if a and d and b else ("PARTIAL" if a or d or b else "PENDING_TEACHER")}
    report = {"rows_kept": len(rows), "train": sum(1 for r in rows if r["_file"] == "train.jsonl"), "valid": sum(1 for r in rows if r["_file"] == "valid.jsonl"), "dropped": "see datasets/qwen17_v20/build_report.json", "sealed_questions_compared": "n/a (v20 grid)", "per_rule": rep, "facts": facts}
    O.write_grid(rows, report)
    return {"rows": len(rows), "under_floor": sorted(k for k, v in rep.items() if v["under_floor"]), "fact_status": dict(collections.Counter(v["status"] for v in facts.values()))}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    rep = audit()
    for name, c in rep["checks"].items():
        print("  %s: %s" % (name, c["failures"]))
    print("dataset checks:", json.dumps(rep["dataset_checks"], ensure_ascii=False))
    print("AUDIT over %d rows: %d failure(s); dataset sha256 %s" % (rep["rows"], rep["failures"], rep["dataset_sha256"]))
    if rep["failures"]:
        for name, c in rep["checks"].items():
            for ex in c["examples"][:3]:
                print("   FAIL", name, ex["id"], ex["why"][:160])
        return 1
    if argv and argv[0] == "--no-grid":
        return 0
    print(json.dumps(grid(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
