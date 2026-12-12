# -*- coding: utf-8 -*-
"""Draw the v18 NEW-ROWS reading list (20), a reading aid and NOT the R50 gate sample (docs/founder_sample_30_v18.md is). Seeded by the dataset hash. Strata: 6 helper-authored answer rows (docs/qwen17_authored_questions_v18/agentA_*),
4 helper-authored understand rows (agentB_*), 6 rows of the 2026-12-12 coverage batch (the nine newly approved facts), 4 other new rows. Read-only on the dataset. Output: docs/v18_new_rows_reading_list_20.md"""
import glob
import hashlib
import io
import json
import os
import random
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
norm = lambda q: re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", str(q).lower())).strip()   # noqa: E731


def main():
    rows = []
    h = hashlib.sha256()
    for sp in ("train", "valid"):
        raw = io.open(os.path.join(REPO, "datasets/qwen17_v18/%s.jsonl" % sp), "rb").read()
        h.update(raw)
        for l in raw.decode("utf-8").splitlines():
            r = json.loads(l)
            r["_split"] = sp
            rows.append(r)
    sha = h.hexdigest()
    qd = os.path.join(REPO, "docs/qwen17_authored_questions_v18")
    helperA = {norm(q["q"]) for p in glob.glob(qd + "/agentA_*.json") for k, v in json.load(io.open(p, encoding="utf-8")).items() if not k.startswith("_") for q in v}
    cov = {norm(q["q"]) for k, v in json.load(io.open(qd + "/coverage_batch_2026_12_12.json", encoding="utf-8")).items() if not k.startswith("_") for q in v}
    ud = os.path.join(REPO, "docs/qwen17_authored_understand_v18")
    helperB = {norm(e["q"]) for p in glob.glob(ud + "/agentB_*.json") for e in json.load(io.open(p, encoding="utf-8"))}
    new = [r for r in rows if r["id"].startswith("q18_")]
    pools = {"helper answer (agentA)": [r for r in new if r["kind"] == "answer" and norm(r["question"]) in helperA],
             "helper understand (agentB)": [r for r in new if r["kind"] == "understand" and norm(r["question"]) in helperB],
             "coverage batch (nine new facts)": [r for r in new if r["kind"] == "answer" and norm(r["question"]) in cov],
             "other new rows": [r for r in new if norm(r["question"]) not in helperA | helperB | cov]}
    take = {"helper answer (agentA)": 6, "helper understand (agentB)": 4, "coverage batch (nine new facts)": 6, "other new rows": 4}
    rng = random.Random(int(sha[:8], 16))
    out = ["# v18 new-rows-only reading list (20). READING AID ONLY: not the R50 gate sample (docs/founder_sample_30_v18.md is). Dataset sha256 prefix %s, seed %d\n" % (sha[:12], int(sha[:8], 16))]
    n = 0
    for name, k in take.items():
        pool = sorted(pools[name], key=lambda r: r["id"])
        for r in rng.sample(pool, min(k, len(pool))):
            n += 1
            ans = r["messages"][-1]["content"]
            out.append("## %d. %s (%s, %s, %s, %s)\n- Q: %s\n- A: %s\n" % (n, r["id"], r.get("rule_id"), r["kind"], r["_split"], name, r["question"], ans[:700]))
    io.open(os.path.join(REPO, "docs/v18_new_rows_reading_list_20.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("pool sizes:", {k: len(v) for k, v in pools.items()}, "| drawn", n, "| sha", sha[:12])


if __name__ == "__main__":
    main()
