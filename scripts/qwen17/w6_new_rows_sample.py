# -*- coding: utf-8 -*-
"""THE FOUNDER'S RANDOM-30 OF THE NEW W6 ROWS (2026-12-21; the clean-session brief, section 6). A TOOL, not training rows.

    python scripts/qwen17/w6_new_rows_sample.py draw     # after the FINAL rebuild + a passing audit: writes docs/w6_new_rows_random30.json and docs/w6_new_rows_random30.md

NEW rows = rows of datasets/qwen17_v20/train.jsonl whose id is not in the base dataset (datasets/qwen17_v19 train and valid). The draw is REPRODUCIBLE and cannot be re-rolled by hand: the seed is the first 8 hex digits of the
sha256 of the sorted NEW-row id list (joined by newlines), recorded in the file; strata are the rule FAMILIES, shares proportional to the NEW rows (largest remainder, at least one each, SF at least three), and rows are drawn
inside a family from the id-sorted list with `random.Random(seed)`: exactly the method of `founder_sample.py` (imported, not copied). The founder reads and marks the 30 BEFORE any GPU. The session never records a verdict.
This is the founder's NEW-rows review; the R50 TRAINING GATE (`founder_sample.py draw` over the whole dataset, then `training_gate.py`) is separate and still runs on the final dataset."""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import founder_sample as FS  # noqa: E402

REPO = FS.REPO
TRAIN = os.path.join(REPO, "datasets", "qwen17_v20", "train.jsonl")
BASE = [os.path.join(REPO, "datasets", "qwen17_v19", "train.jsonl"), os.path.join(REPO, "datasets", "qwen17_v19", "valid.jsonl")]
JSON_PATH = os.path.join(REPO, "docs", "w6_new_rows_random30.json")
MD_PATH = os.path.join(REPO, "docs", "w6_new_rows_random30.md")


def _read(path):
    return [json.loads(l) for l in io.open(path, encoding="utf-8") if l.strip()]


def new_rows(train_rows, base_ids):
    """The rows of the v20 TRAIN split whose id is not in the base dataset. PURE."""
    base_ids = set(base_ids)
    return [r for r in train_rows if r["id"] not in base_ids]


def new_ids_sha256(rows):
    return hashlib.sha256("\n".join(sorted(r["id"] for r in rows)).encode("utf-8")).hexdigest()


def sample(train_rows, base_ids, n=FS.N):
    """-> {"seed", "new_ids_sha256", "n_new", "picks": [(id, family)]}. PURE: the same rows and base give the same 30. Fails (ValueError) with no NEW rows: a sample of nothing is not a sample."""
    new = new_rows(train_rows, base_ids)
    if not new:
        raise ValueError("no NEW rows: every train row is in the base dataset; nothing to sample")
    sha = new_ids_sha256(new)
    return {"seed": FS.seed_of(sha), "new_ids_sha256": sha, "n_new": len(new), "picks": FS.draw(new, sha, n)}


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if argv[:1] != ["draw"]:
        print(__doc__)
        return 2
    if not os.path.exists(TRAIN):
        print("cannot evaluate: %s does not exist (build the v20 dataset and pass the audit first)" % TRAIN)
        return 2
    base_ids = {r["id"] for p in BASE if os.path.exists(p) for r in _read(p)}
    if not base_ids:
        print("cannot evaluate: the base dataset (datasets/qwen17_v19) is missing, so NEW cannot be defined")
        return 2
    train = _read(TRAIN)
    out = sample(train, base_ids)
    by_id = {r["id"]: r for r in train}
    json.dump({"seed": out["seed"], "new_ids_sha256": out["new_ids_sha256"], "n_new": out["n_new"], "ids": [i for i, _f in out["picks"]], "families": dict(out["picks"]),
               "rule": "NEW rows of datasets/qwen17_v20/train.jsonl (id not in datasets/qwen17_v19 train or valid); seed = first 8 hex of the sha256 of the sorted NEW-row id list; strata = rule families"},
              io.open(JSON_PATH, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    md = FS.render_md(by_id, out["picks"], out["new_ids_sha256"], out["seed"]).replace("# Founder sample: 30 rows drawn after the final rebuild", "# Founder review: 30 NEW W6 rows (random, seeded)")
    md = md.replace("Dataset sha256 `%s` (train+valid)" % out["new_ids_sha256"], "New-row id-list sha256 `%s` (the sha256 of the sorted list of the NEW row ids, newline-joined; it is NOT a dataset hash: the dataset sha256 of the build is in datasets/qwen17_v20/audit_report.json)" % out["new_ids_sha256"])
    io.open(MD_PATH, "w", encoding="utf-8", newline="\n").write(md)
    print("NEW rows %d; seed %d; wrote %s and %s" % (out["n_new"], out["seed"], JSON_PATH, MD_PATH))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
