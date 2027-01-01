# -*- coding: utf-8 -*-
"""THE EASY REFUSALS THAT LEAVE v22 (founder with the advisor, 2027-01-01), a data decision taken before training.
    python scripts/qwen17/v22_easy_abstains.py [--check]      # writes docs/v22_new_rows/easy_abstains_removed.json and docs/review/v22_easy_abstains.md
WHY: 26-36% of the abstain rows show a same-topic fact; the shape check needs 41% at 1, 2 and 3 facts shown. The check is not changed: old rows leave.
WHAT MAY LEAVE: a v21 abstain row that shows NO fact on its question's topic. Lowest word overlap between the question and the shown facts first. A row written for v22 never leaves.
GUARDRAILS, the founder's: (b) no abstain pattern loses more than half its v21 rows, and a row already gone for another reason counts as lost; (c) every topic keeps at least 60% of its abstain rows, counted with the minimal pairs and again without them.
A size that cannot reach 41% inside the guardrails stops the removal: no row leaves, and the report says what was possible and what the founder can choose.
TOPICS: the shape check does not know the facts whose text changed and counts them as off-topic. Here the index itself gives the topic, so a row with an on-topic fact is never taken; the 41% is counted as the check counts."""
import collections
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.normpath(os.path.join(HERE, ".."))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import v22_rows as R  # noqa: E402

OUT = os.path.join(R.OUT, "easy_abstains_removed.json")
REPORT = os.path.join(R.REPO, "docs", "review", "v22_easy_abstains.md")
SHARE, HALF, KEEP = 0.41, 0.5, 0.6


def overlap(question, facts):
    """share of the question's words that a shown fact has too"""
    w = R.words(question)
    return len(w & R.words(" ".join(facts))) / (len(w) or 1)


def choose(rows, v21_counts):
    """([ids in the order they leave], {facts shown: [wanted, taken]}).
    `rows`: every planned abstain row, {id, pattern (None for a v22 row), topic, k, same (as the check counts), pair, easy, overlap}. `v21_counts`: {pattern: rows in v21}"""
    want = {}
    for k in sorted({r["k"] for r in rows}):
        g = [r for r in rows if r["k"] == k and not r["pair"]]
        want[k] = max(0, len(g) - math.floor(sum(r["same"] for r in g) / SHARE + 1e-9))
    left = collections.Counter(r["pattern"] for r in rows if r["pattern"])
    floor_p = {p: n - math.floor(HALF * n) for p, n in v21_counts.items()}
    every, alone = collections.Counter(r["topic"] for r in rows), collections.Counter(r["topic"] for r in rows if not r["pair"])
    floor_t = {t: (math.ceil(KEEP * every[t] - 1e-9), math.ceil(KEEP * alone[t] - 1e-9)) for t in every}
    out, got = [], collections.Counter()
    for r in sorted((r for r in rows if r["easy"] and r["pattern"] and not r["pair"]), key=lambda r: (r["overlap"], r["id"])):
        t, p = r["topic"], r["pattern"]
        if got[r["k"]] >= want[r["k"]] or left[p] - 1 < floor_p[p] or every[t] - 1 < floor_t[t][0] or alone[t] - 1 < floor_t[t][1]:
            continue
        out.append(r["id"])
        got[r["k"]] += 1
        left[p] -= 1
        every[t] -= 1
        alone[t] -= 1
    return out, {k: [want[k], got[k]] for k in want}


def removed():
    """ids of v21 rows that left; empty when the decision was not built"""
    if not os.path.exists(OUT):
        return set()
    with io.open(OUT, encoding="utf-8") as f:
        return {r["id"] for r in json.load(f)["rows"]}


def table():
    """([row] as `choose` wants them, {pattern: n in v21}, planned writer rows before)"""
    import shape_check as C
    import v22_index_draft as ID
    import v22_index_final as FI
    import v22_extra as X
    ctx, (v21, _sha) = R.context(), R.read_train()
    old, (keys, texts) = dict(ID.v21_rows()), FI.load_frozen()
    now = {old[k]: t for k, t in zip(keys, texts) if old[k] != t}
    key_of = {**ctx["by_text"], **{t: k for k, t in zip(keys, texts) if t in now.values()}}
    kt, key, _chk = C._topics()
    abstains = lambda r: r["kind"] == "answer" and not json.loads(r["messages"][-1]["content"])["covers"]      # noqa: E731
    counts = collections.Counter(r["v21_family"] for r in v21 if abstains(r))
    out, writer, by = [], 0, {r["id"]: r for r in v21}
    for r in X.planned_rows(all_abstains=True):
        writer += r["kind"] == "answer"
        if not (r["kind"] == "answer" and abstains(r)):
            continue
        i = r["id"] if r["id"] in by else r["v22_from"] if r.get("v22_kind") == "reread" else None      # a re-read row is the v21 row with a new text
        facts = [now.get(f, f) for f in r["facts"]]
        topics = [ctx["topic_of"].get(key_of.get(f)) for f in facts]
        out.append({"id": i or r["id"], "pattern": by[i]["v21_family"] if i else None, "topic": r["topic"], "k": len(facts), "same": r["topic"] in [kt.get(key(f)) for f in facts], "pair": bool(r.get("pair_id")),
                    "on_topic": r["topic"] in topics, "easy": bool(i) and None not in topics and r["topic"] not in topics, "overlap": round(overlap(r["question"], facts), 4)})
    return out, counts, writer


def options(rows, counts):
    """what would clear 41%, for the founder: {name: ([ids], sizes)}"""
    left = collections.Counter(r["pattern"] for r in rows if r["pattern"])
    apart = {p: max(0, 2 * (left[p] - math.floor(HALF * n))) for p, n in counts.items()}      # a floor of left - half of v21: rows gone earlier are not counted
    return {"as the check counts": choose(rows, counts), "facts seen": choose([dict(r, same=r["on_topic"]) for r in rows], counts), "earlier losses apart": choose(rows, apart)}


def report(rows, counts, writer):
    opts = options(rows, counts)
    gone, sizes = opts["as the check counts"]
    short = {k: v for k, v in sizes.items() if v[1] < v[0]}
    gone = set(gone)
    after = [r for r in rows if r["id"] not in gone]
    n = lambda rs, **w: sum(all(r[f] == v for f, v in w.items()) for r in rs)              # noqa: E731
    pct = lambda a, b: "%.0f%%" % (100 * a / (b or 1))                                     # noqa: E731
    share = lambda g: 100 * (len(rows) - len(g)) / (writer - len(g))                       # noqa: E731
    L = ["# v22: removing the easy refusals", "", "<!-- GENERATED by scripts/qwen17/v22_easy_abstains.py; do not edit -->", ""]
    if short:
        L += ["**STOPPED BY THE GUARDRAILS. No row has left.** %d rows are needed, %d can go. The tables show the furthest the guardrails allow." % (sum(v[0] for v in sizes.values()), len(gone)), ""]
    else:
        L += ["**%d v21 rows leave.** Founder with the advisor, 2027-01-01, before training." % len(gone), ""]
    L += ["A row may go only if it shows no fact on its question's topic. Lowest word overlap first (the highest taken: %.2f)." % max([r["overlap"] for r in rows if r["id"] in gone] or [0]), "",
          "**Refusals among the writer's rows:** %d of %d (%.1f%%) before, %d of %d (%.1f%%) after. v21 had 20.0%%." % (len(rows), writer, share(()), len(after), writer - len(gone), share(gone)), "",
          "## By facts shown (pairs apart, as the shape check counts)", "", "| facts | before | with a same-topic fact | wanted out | can go | after | share after | needed |", "|---|---|---|---|---|---|---|---|"]
    for k in sorted(sizes):
        b, a, s = n(rows, k=k, pair=False), n(after, k=k, pair=False), n(after, k=k, pair=False, same=True)
        L.append("| %d | %d | %d (%s) | %d | %d | %d | **%.1f%%** | 41%% |" % (k, b, s, pct(s, b), sizes[k][0], b - a, a, 100 * s / a))
    L += ["", "## By pattern (guardrail: no pattern loses more than half of its v21 rows)", "", "| pattern | v21 | before | can go | after | kept of v21 |", "|---|---|---|---|---|---|"]
    L += ["| %s | %d | %d | %d | %d | %s |" % (p, counts[p], n(rows, pattern=p), n(rows, pattern=p) - n(after, pattern=p), n(after, pattern=p), pct(n(after, pattern=p), counts[p])) for p in sorted(counts)]
    L += ["", "\"Before\" is smaller than v21 where rows left earlier (the valid file, rows that a hard abstain replaces). They count as lost.", "", "## By topic (guardrail: at least 60% stay)", "", "| topic | before | can go | after | kept | kept, pairs apart |", "|---|---|---|---|---|---|"]
    L += ["| %s | %d | %d | %d | %s | %s |" % (t, n(rows, topic=t), n(rows, topic=t) - n(after, topic=t), n(after, topic=t), pct(n(after, topic=t), n(rows, topic=t)), pct(n(after, topic=t, pair=False), n(rows, topic=t, pair=False))) for t in sorted({r["topic"] for r in rows})]
    if short:
        unseen = [r for r in rows if r["on_topic"] and not r["same"] and not r["pair"]]
        L += ["", "## What the founder can choose", "", "The shape check does not recognise the facts whose text is new since v20, so it counts **%d rows that do show a same-topic fact** as if they did not (%s with 1, 2, 3 facts). %d of them were written for v22." % (len(unseen), " / ".join(str(n(unseen, k=k)) for k in sorted(sizes)), sum(r["pattern"] is None for r in unseen)), "",
              "| choice | rows out (1 / 2 / 3 facts) | reaches 41% | refusal share after | most any pattern has lost of its v21 rows |", "|---|---|---|---|---|"]
        for name, key in (("**1.** Let the check see every fact of the v22 index; its limits stay", "facts seen"), ("**2.** Keep the check; count only the rows that leave now against the half", "earlier losses apart")):
            o, z = opts[key]
            left = collections.Counter(r["pattern"] for r in rows if r["pattern"] and r["id"] not in set(o))
            L.append("| %s | %d (%s) | %s | %.1f%% | %.0f%% |" % (name, len(o), " / ".join(str(z[k][1]) for k in sorted(z)), "yes" if all(a <= b for a, b in z.values()) else "no", share(o), max(100 * (1 - left[p] / counts[p]) for p in counts)))
    return "\n".join(L) + "\n", list(opts["as the check counts"][0]) if not short else None, sizes


def outputs():
    rows, counts, writer = table()
    text, gone, sizes = report(rows, counts, writer)
    out = {REPORT: text}
    if gone is not None:
        at = {r["id"]: r for r in rows}
        out[OUT] = json.dumps({"_what": "GENERATED by scripts/qwen17/v22_easy_abstains.py: v21 ids that do not train in v22", "decided": "founder with the advisor, 2027-01-01, before training", "facts_shown_wanted_and_taken": sizes,
                               "rows": [{f: at[i][f] for f in ("id", "pattern", "topic", "k", "overlap")} for i in gone]}, indent=1) + "\n"
    return out


def main(argv):
    from v21_g0 import require_g0
    require_g0()
    got = outputs()
    stale = [p for p, t in got.items() if not os.path.exists(p) or io.open(p, encoding="utf-8").read() != t]
    if "--check" in argv:
        print("STALE: " + ", ".join(map(os.path.basename, stale)) if stale else "OK: current")
        return 1 if stale else 0
    for p in stale:
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(got[p])
    print(got[REPORT])
    return 0 if OUT in got else 1                                            # 1: stopped by the guardrails


if __name__ == "__main__":
    for _p in (R.REPO,):
        if _p not in sys.path:
            sys.path.insert(0, _p)
    sys.exit(main(sys.argv[1:]))
