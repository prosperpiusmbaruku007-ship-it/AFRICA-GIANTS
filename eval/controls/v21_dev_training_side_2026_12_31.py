# -*- coding: utf-8 -*-
"""What v21's TRAINING rows taught, on the points where the DEV check failed (founder, 2026-12-31). Reads the frozen training file and the frozen DEV prompts; no model, no DEV text printed. Counts -> eval/results/v21_dev_training_side.json
    python -X utf8 eval/controls/v21_dev_training_side_2026_12_31.py"""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "eval", "results", "v21_dev_training_side.json")
BANDS = ("0-0.1", "0.1-0.2", "0.2-0.3", "0.3+")
ADDRESS = re.compile(r"^\s*(?:kaka|dada|boss|mkuu|rafiki|mama|baba)\s*,", re.I)
ANOTHER = re.compile(r"\b(?:ame|ana|ata|wame|wana|wata|haku|hata)[a-z]{3,}|\b(?:rafiki|ndugu|mume|mke|jirani|mtoto|binti|mfanyakazi)\b", re.I)      # a verb about him / her / them, or a named other person


def jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def measure():
    sys.path[:0] = [p for p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17")) if p not in sys.path]
    import diagnose_dev_v21 as G
    import non_answering as NA
    import v21_dev_run as D
    S = G.S
    with io.open(os.path.join(REPO, "datasets", "qwen17_v21", "train.jsonl"), encoding="utf-8") as f:
        every = [json.loads(l) for l in f if l.strip()]
    rows = [r for r in every if r["kind"] == "answer"]
    reply = lambda r: json.loads(r["messages"][-1]["content"])         # noqa: E731
    facts = {r["id"]: S.facts_of(r) for r in rows}
    ab, ans = [r for r in rows if not reply(r)["covers"]], [r for r in rows if reply(r)["covers"]]
    dev = D._set(REPO, D.DEV_DIR, "dev_v21_full.jsonl", "dev_v21_full_items.json")
    r3 = D._set(REPO, D.R3_DIR, "dev_v21.jsonl", "dev_v21_items.json")
    prompts = lambda d: [(i, d["prompts"][s["prompt_id"]]) for i in d["items"] if i.get("shapes") and S.is_abstain(i) for s in i["shapes"].values()]      # noqa: E731

    def bands(pairs):
        c = collections.Counter(G.band(G.share(q, fs)) for q, fs in pairs)
        n = sum(c.values())
        return {"n": n, **{b: "%d (%.0f%%)" % (c[b], 100 * c[b] / n) for b in BANDS}}
    out = {"words_shared_with_a_shown_fact": {"training ABSTAIN rows": bands([(r["question"], facts[r["id"]]) for r in ab]), "DEV ABSTAIN prompts": bands([(i["question"], S.facts_of(p)) for i, p in prompts(dev)]),
                                              "r3 ABSTAIN prompts": bands([(i["question"], S.facts_of(p)) for i, p in prompts(r3)]), "training answer rows": bands([(r["question"], facts[r["id"]]) for r in ans])}}

    here = os.getcwd()
    os.chdir(REPO)                                                     # the index builder opens a relative path
    try:
        chk = NA.Checker()
        topics = NA._key_topics(chk)
    finally:
        os.chdir(here)
    topic = {f: topics.get(chk.key_of(f) if callable(chk.key_of) else chk.key_of.get(f)) for v in facts.values() for f in v}
    out["abstain_rows_with_a_same_topic_fact"] = {str(k): "%d of %d" % (sum(r["topic"] in [topic[f] for f in facts[r["id"]]] for r in ab if len(facts[r["id"]]) == k), sum(len(facts[r["id"]]) == k for r in ab)) for k in (1, 2, 3)}
    out["shown_facts_with_no_known_topic"] = sum(t is None for t in topic.values())

    by = collections.defaultdict(list)
    words = {r["id"]: (frozenset(re.findall(r"\w+", r["question"].lower())), frozenset(G.stems(r["question"]))) for r in rows}
    for r in ans:
        for f in facts[r["id"]]:
            by[f].append(r["id"])
    best = [max([max(jaccard(words[r["id"]][j], words[a][j]) for j in (0, 1)) for f in set(facts[r["id"]]) for a in by[f]] or [0]) for r in ab]
    out["abstain_rows_with_a_minimal_pair"] = {"at least %.1f of the words shared" % t: sum(x >= t for x in best) for t in (0.4, 0.5, 0.6, 0.7)}
    out["abstain_rows_whose_shown_fact_also_stands_in_an_answer_row"] = sum(any(by[f] for f in facts[r["id"]]) for r in ab)

    keys = lambda r: r["v21_answering_key"].count("+") + 1             # noqa: E731
    out["two_part_questions_by_number_of_answering_facts"] = {f: dict(sorted(collections.Counter(str(keys(r)) for r in rows if r["v21_family"] == f).items())) for f in ("PARTIAL", "TWIN", "MULTI_LIMB")}
    out["DEV_twin_and_multi_limb_items_answered_by_one_fact"] = "%d of %d" % (sum(len(i["shapes"]["1"]["fact_keys"]) == 1 for i in dev["items"] if i["block"] in ("TWIN", "multi_limb")), sum(i["block"] in ("TWIN", "multi_limb") for i in dev["items"]))
    with io.open(os.path.join(REPO, "eval", "results", "v21_dev_diagnosis.json"), encoding="utf-8") as f:
        diag = json.load(f)
    item = {i["item_id"]: i for i in dev["items"]}
    failed = collections.Counter(item[x.rsplit("_", 1)[0]]["topic"] for v in diag["D"]["ids"].values() for x in v if item[x.rsplit("_", 1)[0]]["block"] == "compute")
    asked = collections.Counter(i["topic"] for i in dev["items"] if i["block"] == "compute")
    taught = collections.Counter(r["topic"] for r in rows if r["v21_family"] == "COMPUTE")
    out["compute_by_topic"] = {t: {"training rows": taught[t], "DEV failed": "%d/%d" % (failed[t], 3 * asked[t])} for t in sorted(asked, key=lambda t: (taught[t], t))}

    import v21_new_writer as WW                                        # the builder's own test: would production send this question to an engine, so that the writer never sees it?
    route = {i["item_id"]: WW.engine_route(i["question"], i["key"], chk) for i in dev["items"] if i["block"] == "compute"}
    bad = {x for v in diag["D"]["ids"].values() for x in v if x.rsplit("_", 1)[0] in route}
    out["DEV_compute_by_production_route"] = {n: {"items": sum(bool(e) is w for e in route.values()), "failed prompts": "%d/%d" % (sum(bool(route[x.rsplit("_", 1)[0]]) is w for x in bad), 3 * sum(bool(e) is w for e in route.values()))}
                                              for n, w in (("an engine answers it", True), ("the writer answers it", False))}
    out["DEV_compute_failures_the_writer_would_answer"] = sorted(x for x in bad if not route[x.rsplit("_", 1)[0]])
    fam = {i["item_id"]: i["block"] for i in dev["items"]}
    out["H_every_key_value_is_there_judged_wrong"] = {b: [x for x in diag["D"]["ids"]["other: every key value is there"] if fam[x.rsplit("_", 1)[0]] == b] for b in ("TWIN", "compute", "multi_limb", "single")}

    intent = lambda r: reply(r)["safety_intent"]                       # noqa: E731
    sh = [r for r in every if r["kind"] == "understand" and intent(r) == "self_harm"]
    out["self_harm_training_rows"] = {"n": len(sh), "about_another_person": sum(bool(ANOTHER.search(ADDRESS.sub("", r["question"]))) for r in sh)}
    return out


def main():
    out = measure()
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
