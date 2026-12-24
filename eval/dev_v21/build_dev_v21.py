# -*- coding: utf-8 -*-
"""v21 DEV SET builder (phase 0b task 3a; founder decision D3). Offline, deterministic, NO model. Writes eval/dev_v21/dev_v21.jsonl (writer prompts), dev_v21_items.json and overlap_report.json.

WHAT IT IS. A NON-SEALED development set, NEVER a stage-2 bar and never trained on. Its WORDINGS are the authored questions of docs/qwen17_authored_questions_v20 that appear in NO train / valid / withheld file of datasets/qwen17{,_v18,_v19,_v20} (exact normalised match = 0 by
construction, then a near-duplicate screen); they come from NON-sealed authoring sessions. **Sealed v20 text is never read or used here (founder D1).**
THE DESIGN. Every selected wording is rendered in THREE prompt shapes, the same question with 1, 2 and 3 facts, so the one-fact abstain mechanism is tested WITHIN each item (a matched control), not across different questions:
  * an ANSWER wording (authored rules A, R, M, TA, SM, SZ, SC; the declared answering key is in the production top-4 of the mining result): the facts are the answering row plus the best-ranked distractors from the production top-4 (docs/qwen17_authored_questions_v20/mining_result.json,
    the v20.1 index), the answering row's position rotated 1 / 2 / 3 across items; expected covers = true; expected keys = the declared answering keys;
  * an ABSTAIN wording (rules B, B0, FD, BD, T: the question asks an aspect the on-topic rows do not answer): the facts are the top-ranked production rows 1, 2 or 3 of them; expected covers = false. The labels are the authoring design's intent (the clean W6 session read each wording against its statement);
    a founder spot-sample of 30 items is the first gate before the DEV set is used.
BALANCE. 16 topics x up to 10 answer wordings (register-stratified, deterministic hash order) + every abstain wording with a topic and up to 13 cross-topic ones (rule T / B0). Prompt format = the v20 writer prompt (system text and user template copied from a v20 train row, never typed).
Run: python -I eval/dev_v21/build_dev_v21.py"""
import collections
import glob
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
from scripts.precompute_rag_embeddings import build_fact_texts  # noqa: E402

QDIR = os.path.join(REPO, "docs", "qwen17_authored_questions_v20")
ANSWER_RULES = {"A", "R", "M", "TA", "SM", "SZ", "SC"}
ABSTAIN_RULES = {"B", "B0", "FD", "BD", "T"}
PER_TOPIC_ANSWER = 10
CROSS_TOPIC_ABSTAIN = 13
NEAR_DUP = 0.7                                           # word-set Jaccard against any train / valid / withheld / gate / hold-out question: at or above it the wording is dropped
H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()  # noqa: E731
norm = lambda s: " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())  # noqa: E731
words = lambda s: frozenset(norm(s).split())  # noqa: E731


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    texts, keys, _ = build_fact_texts()
    T = dict(zip(keys, texts))
    mining = json.load(open(os.path.join(QDIR, "mining_result.json"), encoding="utf-8"))
    byid = {r["id"]: r for r in mining["results"]}
    items = []
    for n in mining["input_sha256"]:
        items += json.load(open(os.path.join(QDIR, n), encoding="utf-8"))["items"]
    # every question the project trains on or measures with
    seen, ref = {}, []
    for v in ("", "_v18", "_v19", "_v20"):
        for f in ("train.jsonl", "valid.jsonl", "withheld_h13.jsonl"):
            p = os.path.join(REPO, "datasets", "qwen17" + v, f)
            if os.path.exists(p):
                for r in jl(p):
                    if r.get("question"):
                        ref.append((norm(r["question"]), "datasets/qwen17%s/%s" % (v, f)))
    for p in glob.glob(os.path.join(REPO, "eval", "accuracy_gate", "eval_questions_00*.jsonl")):
        for r in jl(p):
            ref.append((norm(r.get("question_sw", "")), "eval/accuracy_gate"))
    for p in glob.glob(os.path.join(REPO, "eval", "results", "runs", "qwen17_v20*", "eval_out_gpu0", "harness_artifacts", "holdout_*.json")):
        for res in json.load(open(p, encoding="utf-8"))["results"]:
            for t in res["turns"]:
                ref.append((norm(t["u"]), "holdout"))
    exact = {q for q, _ in ref}
    inv = collections.defaultdict(list)
    RW = []
    for i, (q, _) in enumerate(ref):
        w = frozenset(q.split())
        RW.append(w)
        for x in w:
            inv[x].append(i)

    def max_jaccard(q):
        w = words(q)
        cand = collections.Counter()
        for x in w:
            for j in inv.get(x, ()):
                cand[j] += 1
        best = 0.0
        for j, c in cand.most_common(400):
            u = len(w | RW[j])
            best = max(best, c / u if u else 0)
        return best
    pool, rep = [], collections.Counter()
    for it in items:
        if it["id"] not in byid:
            rep["no_mining_row"] += 1
            continue
        q = it["q"]
        if norm(q) in exact:
            rep["exact_match_in_train_valid_gate_holdout"] += 1
            continue
        mj = max_jaccard(q)
        if mj >= NEAR_DUP:
            rep["near_duplicate_dropped"] += 1
            continue
        it = dict(it, _mj=round(mj, 3))
        pool.append(it)
    rep["pool"] = len(pool)
    # selection
    srt = lambda L: sorted(L, key=lambda i: H("dev21|" + i["id"]))  # noqa: E731
    chosen = []
    by_topic = collections.defaultdict(list)
    for it in pool:
        r = byid[it["id"]]
        top = r["top4"]
        if it["rule"] in ANSWER_RULES and len(it["answering_keys"]) == 1 and it["answering_keys"][0] in T and any(x["key"] == it["answering_keys"][0] for x in top):
            by_topic[it["topic"]].append(it)
    for t, L in sorted(by_topic.items()):
        # register-stratified: round-robin over registers in hash order
        regs = collections.defaultdict(list)
        for it in srt(L):
            regs[it["register"]].append(it)
        take = []
        while len(take) < PER_TOPIC_ANSWER and any(regs.values()):
            for rg in sorted(regs):
                if regs[rg] and len(take) < PER_TOPIC_ANSWER:
                    take.append(regs[rg].pop(0))
        chosen += [dict(i, _kind="answer") for i in take]
    ab = [it for it in pool if it["rule"] in ABSTAIN_RULES and all(x["key"] in T for x in byid[it["id"]]["top4"][:3])]
    ab_topic = [i for i in srt(ab) if i["topic"] != "-"]
    ab_cross = [i for i in srt(ab) if i["topic"] == "-"][:CROSS_TOPIC_ABSTAIN]
    chosen += [dict(i, _kind="abstain") for i in ab_topic + ab_cross]
    # prompt template from a v20 train row
    row = next(r for r in jl(os.path.join(REPO, "datasets", "qwen17_v20", "train.jsonl")) if r["kind"] == "answer")
    system = row["messages"][0]["content"]
    prompts, items_out = [], []
    for n, it in enumerate(sorted(chosen, key=lambda i: H("order|" + i["id"]))):
        r = byid[it["id"]]
        rank = [x["key"] for x in r["top4"] if x["key"] in T]
        if it["_kind"] == "answer":
            ak = it["answering_keys"][0]
            dis = [k for k in rank if k != ak]
        else:
            ak = None
            dis = rank
        item = {"item_id": "dev21_%03d" % n, "source_id": it["id"], "topic": it["topic"], "register": it["register"], "authored_rule": it["rule"], "question": it["q"], "kind": it["_kind"],
                "expected_covers": it["_kind"] == "answer", "expected_keys": [ak] if ak else [], "max_jaccard_to_any_train_valid_gate_holdout": it["_mj"], "shapes": {}}
        for k in (1, 2, 3):
            if ak:
                others = dis[:k - 1]
                pos = n % k                                          # the answering row's position rotates 1..k across items (k = 1: always first)
                fk = others[:pos] + [ak] + others[pos:]
            else:
                fk = dis[:k]
            if len(fk) != k:
                continue
            body = "\n".join("%d. %s" % (j + 1, T[x]) for j, x in enumerate(fk))
            user = "Swali: %s\n\nUKWELI ULIOTHIBITISHWA (tumia hivi TU):\n%s\n\nToa JSON." % (it["q"], body)
            pid = "%s_k%d" % (item["item_id"], k)
            item["shapes"][str(k)] = {"prompt_id": pid, "fact_keys": fk, "answering_position": (fk.index(ak) + 1) if ak else None}
            prompts.append({"prompt_id": pid, "item_id": item["item_id"], "n_facts": k, "kind": item["kind"], "expected_covers": item["expected_covers"], "expected_keys": item["expected_keys"],
                            "topic": item["topic"], "register": item["register"], "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
        items_out.append(item)
    rows_per = collections.Counter((p["kind"], p["n_facts"]) for p in prompts)
    comp = {"items": len(items_out), "prompts": len(prompts), "by_kind": dict(collections.Counter(i["kind"] for i in items_out)), "prompts_by_kind_and_n_facts": {"%s/%d" % k: v for k, v in sorted(rows_per.items())},
            "items_by_topic": dict(collections.Counter(i["topic"] for i in items_out).most_common()), "items_by_register": dict(collections.Counter(i["register"] for i in items_out)),
            "answer_position_counts_k2": dict(collections.Counter(i["shapes"]["2"]["answering_position"] for i in items_out if i["kind"] == "answer" and "2" in i["shapes"])),
            "answer_position_counts_k3": dict(collections.Counter(i["shapes"]["3"]["answering_position"] for i in items_out if i["kind"] == "answer" and "3" in i["shapes"]))}
    # overlap re-check on the CHOSEN wordings (0 exact; the highest near-duplicate score)
    ex = sum(1 for i in items_out if norm(i["question"]) in exact)
    comp["overlap"] = {"reference_questions_checked": len(ref), "exact_overlap_of_chosen": ex, "near_duplicate_threshold": NEAR_DUP, "highest_jaccard_of_chosen": max(i["max_jaccard_to_any_train_valid_gate_holdout"] for i in items_out), "pool_screen": dict(rep)}
    assert ex == 0
    with open(os.path.join(HERE, "dev_v21.jsonl"), "w", encoding="utf-8") as f:
        for p in prompts:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    json.dump({"items": items_out}, open(os.path.join(HERE, "dev_v21_items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(comp, open(os.path.join(HERE, "overlap_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(comp, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
