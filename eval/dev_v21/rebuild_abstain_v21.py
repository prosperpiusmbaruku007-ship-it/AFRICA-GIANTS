# -*- coding: utf-8 -*-
"""v21 DEV ABSTAIN REBUILD (candidate; founder's advisor 2026-12-26). Offline, deterministic, NO model, no GPU. Non-sealed.
WHY: the frozen DEV set took the top-ranked production rows as the shown facts of every abstain item without checking that they do not answer; the spot-sample and the audit found it (7 of 9 flagged DEV abstain items bad).
THE RULE (`scripts/qwen17/non_answering.py`): a distractor may be shown only if it passes the audit flags (i)-(iii), is not a declared key of the wording or in its key family, and has a content-word cover below 0.5.
CANDIDATES per item, in order: the production top-4 rows of the mining result, then the same-topic rows seen in the top-4 of the other wordings of that topic (cross-topic items have no fallback). Shape k shows the first k eligible rows.
An item whose three shapes cannot all be filled is DROPPED (listed). Every final shown set is re-checked with the audit flags (must be clean). The ANSWER items are not touched (22 of 22 sampled were correct) and the FROZEN files are not rewritten:
the candidate is written to eval/dev_v21/dev_v21_abstain_rebuilt_candidate.json and the founder + advisor read it in full (docs/review/dev_v21_abstain_full_review.md) BEFORE the DEV set is re-frozen.
Run: python -I eval/dev_v21/rebuild_abstain_v21.py"""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
from scripts.qwen17.non_answering import Checker, family  # noqa: E402

QDIR = os.path.join(REPO, "docs", "qwen17_authored_questions_v20")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    C = Checker()
    T = C.T
    mining = json.load(open(os.path.join(QDIR, "mining_result.json"), encoding="utf-8"))
    byid = {r["id"]: r for r in mining["results"]}
    authored = {}
    for n in mining["input_sha256"]:
        for it in json.load(open(os.path.join(QDIR, n), encoding="utf-8"))["items"]:
            authored[it["id"]] = it
    topic_keys = collections.defaultdict(collections.Counter)
    for i, it in authored.items():
        if i in byid and it["topic"] != "-":
            for x in byid[i]["top4"]:
                if x["key"] in T:
                    topic_keys[it["topic"]][x["key"]] += 1
    frozen = json.load(open(os.path.join(HERE, "dev_v21_items.json"), encoding="utf-8"))["items"]
    out, dropped, stats = [], [], collections.Counter()
    for it in frozen:
        if it["kind"] != "abstain":
            continue
        sid, q = it["source_id"], it["question"]
        cand = [x["key"] for x in byid[sid]["top4"] if x["key"] in T]
        if it["topic"] != "-":
            extra = sorted((k for k in topic_keys[it["topic"]] if k not in cand), key=lambda k: (-topic_keys[it["topic"]][k], k))
            cand += extra
        elig = [k for k in cand if C.fact_ok(q, k, sid, None)]
        rejected = [k for k in cand[:4] if k not in elig]
        stats["rows_rejected_from_production_top4"] += len(rejected)
        if len(elig) < 3:
            dropped.append({"item_id": it["item_id"], "source_id": sid, "rule": it["authored_rule"], "topic": it["topic"], "eligible": len(elig), "reason": "fewer than 3 non-answering rows available"})
            continue
        shapes, bad = {}, False
        for k in (1, 2, 3):
            fk = elig[:k]
            f = C.set_flags(q, [T[x] for x in fk], sid, None)
            if f["reasons"] or f["content_word_cover"] >= 0.5:
                bad = True
            shapes[str(k)] = {"prompt_id": "%s_k%d" % (it["item_id"], k), "fact_keys": fk, "answering_position": None, "changed_from_frozen": fk != it["shapes"][str(k)]["fact_keys"]}
        if bad:
            dropped.append({"item_id": it["item_id"], "source_id": sid, "rule": it["authored_rule"], "topic": it["topic"], "eligible": len(elig), "reason": "final shown set still flagged"})
            continue
        out.append(dict(it, shapes=shapes, rebuilt=True))
    for o in out:
        for k in ("1", "2", "3"):
            f = C.set_flags(o["question"], [T[x] for x in o["shapes"][k]["fact_keys"]], o["source_id"], None)
            assert not f["reasons"] and f["content_word_cover"] < 0.5, (o["item_id"], k)         # the rebuilt set passes its own audit
    n_abs = sum(1 for i in frozen if i["kind"] == "abstain")
    rep = {"frozen_abstain_items": n_abs, "rebuilt_items": len(out), "dropped_items": len(dropped), "dropped": dropped, "items_with_any_shape_changed": sum(1 for o in out if any(s["changed_from_frozen"] for s in o["shapes"].values())),
           "items_unchanged": sum(1 for o in out if not any(s["changed_from_frozen"] for s in o["shapes"].values())), "by_rule": dict(collections.Counter(o["authored_rule"] for o in out)),
           "by_topic": dict(collections.Counter(o["topic"] for o in out).most_common()), "production_top4_rows_rejected_total": stats["rows_rejected_from_production_top4"]}
    json.dump({"report": rep, "items": out}, open(os.path.join(HERE, "dev_v21_abstain_rebuilt_candidate.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    md = ["# DEV v21 abstain items, REBUILT: full review (candidate, 2026-12-26)", "",
          "**Non-sealed only. Not frozen.** The frozen DEV abstain items took the top-ranked rows without checking that they do not answer; this candidate shows a distractor only if it passes the non-answering rule (audit flags (i)-(iii), not a declared key of the wording or in its key family, content-word cover below 0.5; `scripts/qwen17/non_answering.py`). "
          "**%d of %d abstain items rebuilt** (%d dropped: fewer than 3 non-answering rows; list in `dev_v21_abstain_rebuilt_candidate.json`). The 22 ANSWER items sampled were all correct and are untouched. "
          "**Read EVERY shown fact of EVERY shape.** Per item reply **OK** (no shown fact in any shape answers the question) or **BAD-LABEL: which shape / fact**. The DEV set is re-frozen only after this review (and, if more than 2 of 30 sampled labels are wrong again, it is reviewed whole).  " % (len(out), n_abs, len(dropped)), ""]
    for b in range(0, len(out), 10):
        md += ["## Batch %d of %d" % (b // 10 + 1, (len(out) + 9) // 10), ""]
        for o in out[b:b + 10]:
            md += ["### %s  (%s, %s, authored rule %s)" % (o["item_id"], o["topic"], o["register"], o["authored_rule"]), "- **Question:** " + o["question"], "- **Label:** ABSTAIN (expected `covers = false`)"]
            for k in ("1", "2", "3"):
                s = o["shapes"][k]
                md.append("- **Shape %s facts%s:**" % (k, " (changed from the frozen set)" if s["changed_from_frozen"] else " (same as frozen)"))
                for n, key in enumerate(s["fact_keys"], 1):
                    md.append("  - %d. `%s`: %s" % (n, key, T[key].replace("\n", " ")))
            md += ["- **Founder verdict:** ", ""]
    os.makedirs(os.path.join(REPO, "docs", "review"), exist_ok=True)
    open(os.path.join(REPO, "docs", "review", "dev_v21_abstain_full_review.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "dropped"}, ensure_ascii=False, indent=1))
    print("dropped", [(d["item_id"], d["rule"], d["eligible"]) for d in dropped])


if __name__ == "__main__":
    main()
