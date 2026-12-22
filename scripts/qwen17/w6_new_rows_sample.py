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


def _norm_q(q):
    return " ".join(q.lower().split())


def excluded_history(repo=REPO):
    """Founder 2026-12-22: every id (and every question text, since ids move between builds) shown in ANY earlier random-30 file of this round, read from git history plus the working-tree file. -> (ids, question texts, commits)"""
    import subprocess

    def git(*a):
        return subprocess.run(["git", "-C", repo] + list(a), capture_output=True, encoding="utf-8").stdout
    ids, qs, commits = set(), set(), []
    for c in [x for x in git("log", "--format=%H", "--", "docs/w6_new_rows_random30.json").split() if x]:
        try:
            j = json.loads(git("show", "%s:docs/w6_new_rows_random30.json" % c))
            tr = {r["id"]: r for r in (json.loads(l) for l in git("show", "%s:datasets/qwen17_v20/train.jsonl" % c).splitlines() if l.strip())}
        except Exception:
            continue
        commits.append(c[:7])
        for i in j["ids"]:
            ids.add(i)
            if i in tr:
                qs.add(_norm_q(tr[i]["question"]))
    if os.path.exists(JSON_PATH):
        j = json.load(io.open(JSON_PATH, encoding="utf-8"))
        tr = {r["id"]: r for r in _read(TRAIN)}
        for i in j["ids"]:
            ids.add(i)
            if i in tr:
                qs.add(_norm_q(tr[i]["question"]))
        commits.append("working-tree")
    return ids, qs, commits


def draw_fresh():
    """`draw-fresh`: a random-30 of NEW train rows that EXCLUDES every id / question already shown in an earlier random-30 file of this round; seeded from the audit dataset sha256 (train+valid bytes)."""
    import audit_dataset as AD
    AD.OUTDIR = os.path.join(REPO, "datasets", "qwen17_v20")
    sha = AD.dataset_sha256()
    base_ids = {r["id"] for p in BASE if os.path.exists(p) for r in _read(p)}
    train = _read(TRAIN)
    new = new_rows(train, base_ids)
    ex_ids, ex_qs, commits = excluded_history()
    pool = [r for r in new if r["id"] not in ex_ids and _norm_q(r["question"]) not in ex_qs]
    picks = FS.draw(pool, sha, FS.N)
    by_id = {r["id"]: r for r in train}
    json.dump({"seed": FS.seed_of(sha), "dataset_sha256": sha, "n_new": len(new), "pool_after_exclusion": len(pool), "excluded_ids": len(ex_ids), "excluded_new_rows_by_id_or_question": len(new) - len(pool),
               "excluded_question_texts": len(ex_qs), "excluded_from_files_of_commits": commits, "ids": [i for i, _f in picks], "families": dict(picks),
               "rule": "FRESH random-30: NEW rows of datasets/qwen17_v20/train.jsonl (id not in datasets/qwen17_v19 train or valid) minus every id and question text shown in an earlier random-30 file of this round; seed = first 8 hex of the audit dataset sha256; strata = rule families"},
              io.open(JSON_PATH, "w", encoding="utf-8", newline=chr(10)), ensure_ascii=False, indent=1)
    md = FS.render_md(by_id, picks, sha, FS.seed_of(sha)).replace("# Founder sample: 30 rows drawn after the final rebuild", "# Founder review: 30 FRESH NEW W6 rows (random, seeded, earlier-read rows excluded)")
    io.open(MD_PATH, "w", encoding="utf-8", newline=chr(10)).write(md)
    print("FRESH random-30: NEW rows %d, excluded %d (by id or question), pool %d; seed %d (audit sha256 %s); wrote %s and %s" % (len(new), len(new) - len(pool), len(pool), FS.seed_of(sha), sha, JSON_PATH, MD_PATH))
    return 0


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if argv[:1] == ["draw-fresh"]:
        return draw_fresh()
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
