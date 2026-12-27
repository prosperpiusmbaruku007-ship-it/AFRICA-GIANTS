# -*- coding: utf-8 -*-
"""v21 DEV SET, RE-FREEZE r3 (advisor, 2026-12-27: dev21_041 RESTORED, its rebuilt shown facts do not answer and the advisor read it OK). r2 is archived in eval/dev_v21/r2_superseded/ (36 abstain + 157 answer items). Otherwise as r2: Offline, deterministic, NO model, no GPU. Non-sealed.
THE LIST: the 48 rebuilt abstain items were READ IN FULL by the advisor: BAD-LABEL dev21_002, 049, 089, 114; PARTIAL (decision A) dev21_075, 108; AMBIGUOUS dev21_103, 105, 134, 175, 176; OK the other 37. The pilot DEV is the OK abstain items
(every shown fact of every shape was read, so they count as verified) + ALL answer items of the first freeze (22 of 22 sampled correct) i.e. 37 abstain items + 157 answer items = 194 items, 582 prompts (dev21_041 was dropped in r2 on the 2026-12-25 decision; its first-freeze facts were the bad ones, the rebuilt ones were read OK).
The first freeze is kept as eval/dev_v21/v1_superseded/ (it is burned for the 30 spot-sampled items; git history has it). Question wordings, item ids and the answer items' shapes are unchanged; only the abstain items' shown facts differ.
Run: python -I eval/dev_v21/freeze_dev_v21_r3.py"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)

REVIEWED = {"BAD_LABEL": ["dev21_002", "dev21_049", "dev21_089", "dev21_114"], "PARTIAL_decision_A": ["dev21_075", "dev21_108"], "AMBIGUOUS": ["dev21_103", "dev21_105", "dev21_134", "dev21_175", "dev21_176"]}
STAYS_DROPPED = []


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts, keys, _ = build_fact_texts()
    T = dict(zip(keys, texts))
    v1 = os.path.join(HERE, "v1_superseded")
    items1 = json.load(open(os.path.join(v1, "dev_v21_items.json"), encoding="utf-8"))["items"]
    prompts1 = {p["prompt_id"]: p for p in jl(os.path.join(v1, "dev_v21.jsonl"))}
    cand = json.load(open(os.path.join(HERE, "dev_v21_abstain_rebuilt_candidate.json"), encoding="utf-8"))["items"]
    excluded = set(sum(REVIEWED.values(), [])) | set(STAYS_DROPPED)
    keep_abstain = {c["item_id"]: c for c in cand if c["item_id"] not in excluded}
    system = next(iter(prompts1.values()))["messages"][0]["content"]
    items, prompts = [], []
    for it in items1:
        if it["kind"] == "answer":
            items.append(it)
            prompts += [prompts1[s["prompt_id"]] for s in (it["shapes"][k] for k in ("1", "2", "3") if k in it["shapes"])]
        elif it["item_id"] in keep_abstain:
            c = keep_abstain[it["item_id"]]
            new = {k: v for k, v in it.items() if k != "shapes"}
            new["shapes"] = {}
            for k in ("1", "2", "3"):
                fk = c["shapes"][k]["fact_keys"]
                body = "\n".join("%d. %s" % (j + 1, T[x]) for j, x in enumerate(fk))
                user = "Swali: %s\n\nUKWELI ULIOTHIBITISHWA (tumia hivi TU):\n%s\n\nToa JSON." % (it["question"], body)
                pid = "%s_k%s" % (it["item_id"], k)
                new["shapes"][k] = {"prompt_id": pid, "fact_keys": fk, "answering_position": None}
                prompts.append({"prompt_id": pid, "item_id": it["item_id"], "n_facts": int(k), "kind": "abstain", "expected_covers": False, "expected_keys": [], "topic": it["topic"], "register": it["register"],
                                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
            items.append(new)
    assert sum(1 for i in items if i["kind"] == "abstain") == len(keep_abstain) == 37 and sum(1 for i in items if i["kind"] == "answer") == 157
    assert len(prompts) == 3 * len(items) and len({p["prompt_id"] for p in prompts}) == len(prompts)
    with open(os.path.join(HERE, "dev_v21.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for p in prompts:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    json.dump({"items": items}, open(os.path.join(HERE, "dev_v21_items.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    old = json.load(open(os.path.join(v1, "overlap_report.json"), encoding="utf-8"))
    comp = {"freeze": "r3 (2026-12-27)", "items": len(items), "prompts": len(prompts), "by_kind": dict(collections.Counter(i["kind"] for i in items)),
            "prompts_by_kind_and_n_facts": {"%s/%d" % k: v for k, v in sorted(collections.Counter((p["kind"], p["n_facts"]) for p in prompts).items())},
            "items_by_topic": dict(collections.Counter(i["topic"] for i in items).most_common()), "items_by_register": dict(collections.Counter(i["register"] for i in items)),
            "abstain_items_by_authored_rule": dict(collections.Counter(i["authored_rule"] for i in items if i["kind"] == "abstain")),
            "reviewed_in_full_and_excluded": REVIEWED, "stays_dropped": STAYS_DROPPED, "restored_in_r3": ["dev21_041"], "r2_archived_in": "eval/dev_v21/r2_superseded/", "overlap": dict(old["overlap"], note="question wordings unchanged from the first freeze: the first freeze's overlap numbers hold (0 exact; highest near-duplicate score recorded there)")}
    json.dump(comp, open(os.path.join(HERE, "overlap_report.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    n = 37
    import math
    print(json.dumps({k: comp[k] for k in ("items", "prompts", "by_kind", "prompts_by_kind_and_n_facts", "abstain_items_by_authored_rule")}, ensure_ascii=False))
    print("binomial SE of R_k with n = %d abstain items: p=0.50 %.3f | p=0.80 %.3f | p=0.90 %.3f | p=0.96 %.3f" % (n, *(math.sqrt(p * (1 - p) / n) for p in (0.5, 0.8, 0.9, 0.96))))


if __name__ == "__main__":
    main()
