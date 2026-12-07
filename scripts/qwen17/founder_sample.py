# -*- coding: utf-8 -*-
"""THE FOUNDER'S 30-ROW SAMPLE (R50 as changed 2026-12-08; docs/decisions/2026-12-08_r50_sample_gate.md).

    python scripts/qwen17/founder_sample.py draw      # after the FINAL rebuild + audit: draws 30 rows, writes docs/founder_sample_30.json and docs/founder_sample_30.md
    python scripts/qwen17/founder_sample.py record V  # ONLY on the founder's reply: V = path to a JSON {"<row id>": "approve" | "reject: <reason>", ...} covering all 30 ids

The draw is REPRODUCIBLE and cannot be re-rolled by hand: the seed is the first 8 hex digits of the sha256 of the final train+valid bytes (`audit_dataset.dataset_sha256`), strata are the rule FAMILIES
(U, CV, RT, AN, H, SC, SF, AB, TN, ...), each family gets a share of the 30 proportional to its rows (largest remainder, at least one each, SF at least three because the safety replies are the
costliest to get wrong), and rows are drawn inside a family from the id-sorted list with `random.Random(seed)`. The training gate RECOMPUTES the draw from the current dataset and refuses a record whose
ids are not exactly that draw, whose dataset hash is not the current one, or whose verdicts are not all "approve" recorded as the founder's. A rebuild changes the hash and voids the sample: a new draw is needed.
The assistant never records a verdict on its own initiative: `record` is run only with the founder's own reply."""
import collections
import hashlib
import io
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audit_dataset as AD  # noqa: E402

REPO = AD.REPO
N = 30
JSON_PATH = os.path.join(REPO, "docs", "founder_sample_30.json")
MD_PATH = os.path.join(REPO, "docs", "founder_sample_30.md")
MIN_PER_FAMILY = {"SF": 3}


def family(rule_id):
    return re.match(r"[A-Z]+", str(rule_id)).group(0)


def seed_of(dataset_sha256):
    return int(dataset_sha256[:8], 16)


def allocate(counts, n=N):
    """Largest-remainder shares of n over the families, at least MIN_PER_FAMILY (default 1) each."""
    fams = sorted(counts)
    n = min(n, sum(counts.values()))
    floor = {f: min(MIN_PER_FAMILY.get(f, 1), counts[f]) for f in fams}
    spare = n - sum(floor.values())
    total = sum(counts.values())
    raw = {f: counts[f] / total * n for f in fams}
    share = dict(floor)
    extra = {f: max(0.0, raw[f] - floor[f]) for f in fams}
    order = sorted(fams, key=lambda f: (-(extra[f] - int(extra[f])), f))
    base = {f: int(extra[f]) for f in fams}
    # hand out the spare in whole units by the size of the fractional claim, after the integer parts that fit
    left = spare
    for f in fams:
        take = min(base[f], left, counts[f] - share[f])
        share[f] += take
        left -= take
    for f in order:
        if left <= 0:
            break
        if share[f] < counts[f]:
            share[f] += 1
            left -= 1
    while left > 0:                                                 # only if every family is already saturated by its claim: give to the largest families
        for f in sorted(fams, key=lambda f: -counts[f]):
            if left > 0 and share[f] < counts[f]:
                share[f] += 1
                left -= 1
        if all(share[f] >= counts[f] for f in fams):
            break
    return share


def draw(rows, dataset_sha256, n=N):
    """-> list of (id, family) in a fixed order. Pure: the same rows and hash give the same 30."""
    fam_rows = collections.defaultdict(list)
    for r in rows:
        fam_rows[family(r["rule_id"])].append(r["id"])
    share = allocate({f: len(v) for f, v in fam_rows.items()}, n)
    rng = random.Random(seed_of(dataset_sha256))
    out = []
    for f in sorted(fam_rows):
        ids = sorted(fam_rows[f])
        out += [(i, f) for i in rng.sample(ids, share[f])]
    return out


def render_md(rows_by_id, picks, sha, seed):
    L = ["# Founder sample: 30 rows drawn after the final rebuild", "",
         f"Dataset sha256 `{sha}` (train+valid). Seed {seed} (first 8 hex digits of the hash). Strata: rule family, proportional to rows, at least one each (SF at least three). The draw is reproducible: `python scripts/qwen17/founder_sample.py draw`.",
         "", "Reply per row **approve** or **reject: reason** (or approve all). Nothing is recorded until you reply; a reject blocks training and names the row to fix. A rebuild voids this sample.", ""]
    for n, (rid, fam) in enumerate(picks, 1):
        r = rows_by_id[rid]
        hist = r.get("history") or []
        L.append(f"### {n}. `{rid}` ({r['rule_id']}, family {fam}, {r['kind']})")
        for role, t in hist:
            L.append(f"- history {role}: {t}")
        L.append(f"- **message:** {r['question']}")
        if r["kind"] == "answer":
            L.append("- facts shown: " + " | ".join(x[:160] for x in r.get("facts") or []))
            L.append(f"- covers: {r.get('covers')}")
            L.append(f"- **reply:** {r.get('answer') or '(abstains: no answer text)'}")
        else:
            L.append("- **frame the model must write:** " + r["messages"][-1]["content"][:600])
        L.append("")
        L.append("VERDICT: &nbsp;")
        L.append("")
    return "\n".join(L)


def cmd_draw():
    rows = AD.load_rows()
    sha = AD.dataset_sha256()
    rep_path = os.path.join(AD.OUTDIR, "audit_report.json")
    if not os.path.exists(rep_path) or json.load(io.open(rep_path, encoding="utf-8")).get("dataset_sha256") != sha or json.load(io.open(rep_path, encoding="utf-8")).get("failures"):
        print("REFUSED: draw the sample only after a CLEAN audit of THIS dataset (python scripts/qwen17/audit_dataset.py).")
        return 1
    picks = draw(rows, sha)
    by_id = {r["id"]: r for r in rows}
    rec = {"dataset_sha256": sha, "seed": seed_of(sha), "n": N, "picks": [{"id": i, "family": f, "verdict": None} for i, f in picks], "recorded_by": None, "recorded_date": None}
    with io.open(JSON_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    with io.open(MD_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_md(by_id, picks, sha, seed_of(sha)))
    print(f"drew {len(picks)} rows over {len(set(f for _, f in picks))} families, seed {seed_of(sha)}: {MD_PATH}")
    return 0


def cmd_record(path):
    import datetime
    verdicts = json.load(io.open(path, encoding="utf-8"))
    rec = json.load(io.open(JSON_PATH, encoding="utf-8"))
    ids = [p["id"] for p in rec["picks"]]
    if set(verdicts) != set(ids):
        print("REFUSED: the verdicts must cover exactly the 30 drawn ids.")
        return 1
    for p in rec["picks"]:
        v = verdicts[p["id"]]
        if not (v == "approve" or str(v).startswith("reject:")):
            print(f"REFUSED: verdict for {p['id']} must be 'approve' or 'reject: <reason>'.")
            return 1
        p["verdict"] = v
    rec["recorded_by"] = "founder"
    rec["recorded_date"] = datetime.date.today().isoformat()
    with io.open(JSON_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    print("recorded", sum(1 for p in rec["picks"] if p["verdict"] == "approve"), "approvals,", sum(1 for p in rec["picks"] if p["verdict"] != "approve"), "rejections")
    return 0


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # in main(), never at import (R40)
    if argv and argv[0] == "draw":
        return cmd_draw()
    if len(argv) == 2 and argv[0] == "record":
        return cmd_record(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
