# -*- coding: utf-8 -*-
"""v21 phase 0c: the DEV spot-sample sheet for the founder and his advisor (30 items, fixed seed, non-sealed only).
Draw: seeded shuffle, then greedy coverage of (topic, register) cells, 22 answer + 8 abstain; 3 batches of 10 (7 answer + 3 abstain, 8/3 as available).
Run: python -I eval/dev_v21/make_spot_sample.py   (reads eval/dev_v21/dev_v21.jsonl and dev_v21_items.json; writes docs/review/dev_v21_spot_sample.md and spot_sample_ids.json)"""
import hashlib, json, os, random, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
SEED = 20261225
N_ANS, N_ABS = 22, 8
items = json.load(open(os.path.join(HERE, "v1_superseded", "dev_v21_items.json"), encoding="utf-8"))["items"]
prompts = {}
for ln in open(os.path.join(HERE, "v1_superseded", "dev_v21.jsonl"), encoding="utf-8"):
    r = json.loads(ln); prompts[r["prompt_id"]] = r
assert len(items) == 210 and len(prompts) == 630

def pick(kind, n, rng):
    pool = [i for i in items if i["kind"] == kind]
    rng.shuffle(pool)
    chosen, seen_t, seen_r, seen_c = [], set(), set(), set()
    while len(chosen) < n:
        best = max(pool, key=lambda i: ((i["topic"] not in seen_t) * 2 + (i["register"] not in seen_r) * 2 + ((i["topic"], i["register"]) not in seen_c), -pool.index(i)))
        pool.remove(best); chosen.append(best)
        seen_t.add(best["topic"]); seen_r.add(best["register"]); seen_c.add((best["topic"], best["register"]))
    return chosen
rng = random.Random(SEED)
ans, ab = pick("answer", N_ANS, rng), pick("abstain", N_ABS, rng)
# 3 batches of 10: distribute abstains 3/3/2 and answers 7/7/8
batches = [[], [], []]
for k, it in enumerate(ab): batches[k % 3].append(it)
for k, it in enumerate(ans): batches[(k + len(ab)) % 3].append(it)
assert [len(b) for b in batches] == [10, 10, 10], [len(b) for b in batches]
def facts_text(it):
    u = prompts[it["shapes"]["1"]["prompt_id"]]["messages"][1]["content"]
    a = u.index("UKWELI ULIOTHIBITISHWA"); a = u.index("\n", a) + 1
    return u[a:u.rindex("\n\nToa JSON")].strip()
out = ["# DEV v21 spot-sample (30 items) for the founder and his advisor (2026-12-25)", "",
       f"**Non-sealed only.** Drawn from `eval/dev_v21/dev_v21_items.json` (210 items) with the fixed seed **{SEED}** by `eval/dev_v21/make_spot_sample.py` (a seeded shuffle, then greedy coverage of topic and register cells): {N_ANS} answerable + {N_ABS} should-abstain, in 3 batches of 10 (paste one batch at a time). "
       "The labels are the authoring design's intent. **Per item, please judge:** (1) is the question a real, natural question? (2) answerable items: does the 1-fact text below answer it fully and correctly, and is the expected key the right one? (3) abstain items: does the 1-fact text really NOT answer it (a person reading only that text could not answer)? "
       "Verdicts: `OK` / `BAD-LABEL` (the label is wrong) / `BAD-QUESTION` (unnatural or ambiguous) / `BAD-FACT` (the fact text is wrong or stale), with a note. A `BAD-*` item is dropped from the DEV set and the reason is recorded (counts only afterwards); the pre-registered prediction is not changed by this review.", ""]
for bi, b in enumerate(batches, 1):
    out += [f"## Batch {bi} of 3", ""]
    for it in sorted(b, key=lambda i: i["item_id"]):
        lab = ("ANSWER; expected key(s): " + ", ".join(it["expected_keys"])) if it["kind"] == "answer" else "ABSTAIN (expected `covers = false`)"
        out += [f"### {it['item_id']}  ({it['topic']}, {it['register']})", f"- **Question:** {it['question']}", f"- **Label:** {lab}",
                f"- **1-fact prompt's fact text** (`{it['shapes']['1']['prompt_id']}`, key `{', '.join(it['shapes']['1']['fact_keys'])}`): {facts_text(it)}", "- **Founder verdict:** ", ""]
open(os.path.join(REPO, "docs", "review", "dev_v21_spot_sample.md"), "w", encoding="utf-8").write("\n".join(out))
ids = sorted(i["item_id"] for i in ans + ab)
json.dump({"seed": SEED, "n_answer": N_ANS, "n_abstain": N_ABS, "ids": ids, "batches": [[i["item_id"] for i in b] for b in batches]}, open(os.path.join(HERE, "spot_sample_ids.json"), "w"), indent=1)
import collections
print("topics", len({i['topic'] for i in ans + ab}), collections.Counter(i["register"] for i in ans + ab), "ids sha", hashlib.sha256(",".join(ids).encode()).hexdigest()[:12])
