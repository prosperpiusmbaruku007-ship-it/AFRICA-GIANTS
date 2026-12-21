# -*- coding: utf-8 -*-
"""W6 PARAPHRASE GUARD for the v20 NEW rows, as a Kaggle CPU program (the founder runs it; e5 is NEVER loaded on the working machine, 2026-12-21).
Uses scripts/qwen17/paraphrase_guard.py unchanged (e5 `query:` cosine >= 0.95 against the STRICT pre-v20 sealed question families, read by the program from the clone) over the questions of the NEW rows only (ids q20_*) of
datasets/qwen17_v20/train.jsonl and withheld_h13.jsonl. PRINTS IDS AND COUNTS ONLY: never a question, never a sealed text. Importing this module does nothing (R40).
    python -I -X utf8 scripts/qwen17/w6_paraphrase_cell.py --data datasets/qwen17_v20 --out /kaggle/working/w6_paraphrase.json"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))


def flagged_ids(new_rows, best, uq, threshold):
    """PURE: ids of the new rows whose normalised question is one of the unique questions with best similarity >= threshold. `uq` is the sorted unique-question list `best` is aligned to."""
    import build_dataset as B
    bad = {uq[i] for i in range(len(uq)) if best[i] >= threshold}
    return sorted(r["id"] for r in new_rows if B.norm(r["question"]) in bad)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = list(argv if argv is not None else sys.argv[1:])
    data = a[a.index("--data") + 1] if "--data" in a else os.path.join("datasets", "qwen17_v20")
    out = a[a.index("--out") + 1] if "--out" in a else "w6_paraphrase.json"
    os.chdir(REPO)
    for p in (HERE, os.path.join(REPO, "scripts"), REPO):
        sys.path.insert(0, p)
    os.environ["CHIKE_V19_SOURCES"] = "1"
    import hashlib
    import numpy as np
    import build_dataset as B
    import paraphrase_guard as PG
    new_rows = []
    for fn in ("train.jsonl", "withheld_h13.jsonl"):
        with io.open(os.path.join(data, fn), encoding="utf-8") as f:
            new_rows += [json.loads(l) for l in f if l.strip() and json.loads(l)["id"].startswith("q20_")]
    assert new_rows, "no new rows (ids q20_*) found: wrong --data path"
    sealed = PG.strict_sealed()
    assert sealed, "no strict sealed questions found in this clone"
    es = PG._enc(sealed)
    uq = sorted({B.norm(r["question"]) for r in new_rows if len(B.norm(r["question"])) >= 4})
    et = PG._enc(uq)
    best = PG.best_similarity(et, es)
    ids = flagged_ids([r for r in new_rows if len(B.norm(r["question"])) >= 4], best, uq, PG.THRESHOLD)
    rep = {"what": "W6 paraphrase guard over NEW rows only, ids and counts", "threshold": PG.THRESHOLD, "sealed_strict_questions": len(sealed), "new_rows": len(new_rows), "unique_new_questions": len(uq),
           "unique_questions_flagged": int((best >= PG.THRESHOLD).sum()), "within_1e-5_of_threshold": int((abs(best - PG.THRESHOLD) < 1e-5).sum()), "flagged_row_ids": ids,
           "dataset_files_sha256": {fn: hashlib.sha256(open(os.path.join(data, fn), "rb").read()).hexdigest() for fn in ("train.jsonl", "withheld_h13.jsonl")}}
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("=====W6 PARAPHRASE RESULT BEGIN")
    print(json.dumps(rep, ensure_ascii=False))
    print("=====W6 PARAPHRASE RESULT END")
    return 0


if __name__ == "__main__":
    sys.exit(main())
