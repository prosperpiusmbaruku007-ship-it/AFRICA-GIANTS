# -*- coding: utf-8 -*-
"""After scripts/qwen17/build_v19.py: the AUDIT over ALL rows of datasets/qwen17_v19 (the R50 limb (a): the same checks as the v17 audit, run on THIS dataset's bytes) and the DRAW of the founder's random 30 (limb (b)).
The sample and the audit report are written next to the v18 files / as docs/founder_sample_30_v19.{json,md}; the v17 record docs/founder_sample_30.json is NEVER touched. The assistant never records a verdict: `founder_sample.cmd_record` is run only on the founder's reply
(python scripts/qwen17/v19_finish.py record <verdicts.json>). The gate check for v19 is `training_gate.check(dataset_dir, sample_path)`; it must be exit-0 equivalent before any training.
    python scripts/qwen17/v19_finish.py            # audit, then draw
    python scripts/qwen17/v19_finish.py gate       # print the gate verdict for v19 (REFUSED until the founder's 30 approvals are recorded)
Importing this module does nothing (R40)."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(REPO, "datasets", "qwen17_v19")
JSON_V19 = os.path.join(REPO, "docs", "founder_sample_30_v19.json")
MD_V19 = os.path.join(REPO, "docs", "founder_sample_30_v19.md")


def _setup():
    os.environ["CHIKE_V19_SOURCES"] = "1"                                            # BEFORE build_dataset is imported (the v19 statements are sources)
    import audit_dataset as AD
    import founder_sample as FS
    FS.JSON_PATH, FS.MD_PATH = JSON_V19, MD_V19                                      # never the v17 record
    AD.OUTDIR = OUTDIR
    import build_v19 as BV19
    import v18_authored as VA
    import answer_statements as AS
    BV19.register(VA, set(AS.BATCH_13))
    return AD, FS


def audit():
    AD, _FS = _setup()
    import build_dataset as B                                                       # noqa: N813
    rep = AD.run(OUTDIR, B, checks=AD.ALL_CHECKS)
    return rep


def draw():
    AD, FS = _setup()
    rows = AD.load_rows(OUTDIR)
    sha = AD.dataset_sha256(OUTDIR)
    picks = FS.draw(rows, sha)
    by_id = {r["id"]: r for r in rows}
    rec = {"dataset_sha256": sha, "dataset_dir": "datasets/qwen17_v19", "seed": FS.seed_of(sha), "n": FS.N, "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks], "recorded_by": None, "recorded_date": None}
    with io.open(JSON_V19, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    with io.open(MD_V19, "w", encoding="utf-8", newline="\n") as f:
        f.write(FS.render_md(by_id, picks, sha, FS.seed_of(sha)).replace("python scripts/qwen17/founder_sample.py draw", "python scripts/qwen17/v19_finish.py"))
    new = sum(1 for i, _ in picks if str(i).startswith("q19_"))
    return {"drawn": len(picks), "families": len(set(f for _, f in picks)), "seed": FS.seed_of(sha), "of_which_new_v19_rows": new, "sha": sha}


def gate():
    AD, FS = _setup()
    import training_gate as TG
    ok, rep = TG.check(OUTDIR, JSON_V19)
    return ok, rep


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    if argv and argv[0] == "gate":
        ok, rep = gate()
        print(json.dumps(rep, ensure_ascii=False, indent=1)[:3000])
        print("V19 TRAINING GATE:", "CLEARED" if ok else "REFUSED")
        return 0 if ok else 1
    if argv and argv[0] == "record":
        _AD, FS = _setup()
        return FS.cmd_record(argv[1])
    rep = audit()
    for name, c in rep["checks"].items():
        print("  %s: %s" % (name, c["failures"]))
    print("AUDIT over %d rows: %d failure(s); dataset sha256 %s" % (rep["rows"], rep["failures"], rep["dataset_sha256"][:12]))
    if rep["failures"]:
        return 1
    print(json.dumps(draw(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
