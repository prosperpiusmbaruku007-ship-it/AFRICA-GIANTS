# -*- coding: utf-8 -*-
"""v21 phase 1: the CARRY POOL, offline, repo data only (no model, no e5, no sealed read).
Counts, per row type, the rows of the v17-v20 train files that could be carried into v21 if they pass the build gates:
unique by (question, history) over qwen17 / v18 / v19 / v20 train; answer rows split HEALTHY (every shown fact is still verbatim in the current served index, 381 rows) / STALE;
minus docs/v21_do_not_carry_rows.json. The gates themselves (distractor 0f, group-specific 0g, topic-vs-reply-fact 0h, multi-part 0j) are NOT applied here: the pool is an UPPER BOUND.
Run: python -I eval/controls/v21_phase1/carry_pool.py"""
import collections, hashlib, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)
from scripts.precompute_rag_embeddings import build_fact_texts  # noqa: E402
SERVED = set(build_fact_texts()[0])
DNC = json.load(open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))
DNC_IDS = set(DNC["do_not_carry_all_ids"])
assert DNC_IDS, "do_not_carry_all_ids is empty: the exclusion would silently not apply"
VERS = ["qwen17", "qwen17_v18", "qwen17_v19", "qwen17_v20"]


def facts_of(r):
    m = re.search(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", r["messages"][1]["content"], re.S)
    return None if not m else [re.sub(r"^\d+\.\s", "", x) for x in m.group(1).split("\n") if x.strip()]


seen, out = {}, collections.defaultdict(collections.Counter)
src = collections.Counter()
for v in VERS:
    for l in open(os.path.join(REPO, "datasets", v, "train.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        key = hashlib.sha256((r["messages"][1]["content"] if r["kind"] == "answer" else json.dumps(r["messages"][:2], ensure_ascii=False)).encode()).hexdigest()
        if key in seen:
            continue
        seen[key] = (v, r)
for key, (v, r) in seen.items():
    src[v] += 1
    fam = re.match(r"[A-Z]+", r["rule_id"]).group(0)
    if r["id"] in DNC_IDS:
        out["do_not_carry"][fam] += 1
        continue
    if r["kind"] == "answer":
        fs = facts_of(r)
        st = "no_facts" if fs is None else ("healthy" if all(f in SERVED for f in fs) else "stale")
        n = 0 if fs is None else len(fs)
        out["answer_" + st][fam] += 1
        if st == "healthy":
            out["answer_healthy_by_nfacts_covers"][f"{n}f/{'answer' if r['covers'] else 'abstain'}"] += 1
            out["answer_healthy_register"][str(r.get("register"))] += 1
    else:
        out["understand"][fam] += 1
res = {k: dict(sorted(c.items())) for k, c in out.items()}
res["unique_rows_by_first_version"] = dict(src)
res["unique_rows_total"] = len(seen)
res["served_index_rows"] = len(SERVED)
for k in ("understand", "answer_healthy", "answer_stale", "do_not_carry"):
    res[k + "_TOTAL"] = sum(out[k].values())
json.dump(res, open(os.path.join(HERE, "carry_pool_out.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
