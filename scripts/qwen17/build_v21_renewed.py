# -*- coding: utf-8 -*-
"""v21 BUILDER 2 (track T3): the REPLY-RENEWED rows. An old v17-v20 question lost only because its OLD reply no longer matches the served fact keeps its question and gets a new reply written against the CURRENT fact (approved as a source by the founder, 2026-12-28, point 4).
    python scripts/qwen17/build_v21_renewed.py            # writes datasets/v21_parts/drafts/renewed_writer.jsonl + renewed_report.json
    python scripts/qwen17/build_v21_renewed.py --check
The replies are docs/v21_renewed_replies.json (author: the T3 session; each pins the sha256 of the fact it was written from, so a changed fact refuses its reply instead of serving it). A renewed row counts as NEW, never as carried, and meets every check of a new row:
its question has no near-duplicate among all v17-v20 questions except itself, the evaluation questions, the reserve rows and the other renewed rows; its reply passes every W6 audit; the same reply is shown at most 6 times over one fact alone and once over the same 2 or 3 facts (B5(d) as resolved 2026-12-29).
The output sits in drafts/ with `v21_gate_read: false`: it is not part of any dataset until its gate read."""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import build_v21_reserve as R  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_index as IX  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

REPLIES = os.path.join(REPO, "docs", "v21_renewed_replies.json")
DRAFTS = os.path.join(R.PARTS, "drafts")
LEAD = re.compile(r"(?:Ndiyo|Hapana)\b")
FAMILY_OF = {1: "ANSWER_1F", 2: "ANSWER_2F", 3: "ANSWER_3F"}
YES_NO_PER_FACT = 6


def words(t):
    return frozenset(V.norm(t).split())


def make(J, old, key, reply):
    """the old row with its new reply, showing only the answering fact; fields that described the old reply go."""
    x = {k: v for k, v in old.items() if k not in ("list_entry", "polar_lead", "template")}
    x.update(answer=reply, source="v21r:" + key)
    x["messages"] = [dict(m) for m in old["messages"]]
    x["messages"][2]["content"] = json.dumps({"covers": True, "answer": reply}, ensure_ascii=False)
    return x


def gate(J, x, key, reply):
    """why this reply may not be used, or None (the checks that do not depend on the other rows)."""
    if J.ev.hit(V.norm(x["question"])):
        return "eval_overlap"
    if V.qsha(x["question"]) in J.near_dev:
        return "dev_overlap"
    if V.multi_part(x["question"], [J.T[key]], reply):
        return "multi_part"
    if not V.answer_supported(reply, J.T[key]):
        return "unsupported"
    if V.topic_mismatch(x.get("topic"), key, J.CH):
        return "topic_vs_reply"
    return None


def load_reserve():
    out = []
    for n in ("reserve_understand.jsonl", "reserve_writer.jsonl"):
        with io.open(os.path.join(R.PARTS, n), encoding="utf-8") as f:
            out += [json.loads(ln) for ln in f]
    assert out, "no reserve rows: run build_v21_reserve.py first"
    return out


def build():
    J = V.Judge()
    old = {"%s:%s" % (r["_round"], r["id"]): r for r in V.load_rows()}
    with io.open(REPLIES, encoding="utf-8") as f:
        replies = json.load(f)["replies"]
    reserve = load_reserve()
    refused, cand = collections.Counter(), []
    pool = sorted({V.norm(r["question"]) for r in old.values()})
    nb, ix = V.near_neighbours(pool), {q: i for i, q in enumerate(pool)}                       # every reserve question is a v17-v20 question, so this covers near copies in the old, reserve and renewed rows
    taken = {V.norm(r["question"]) for r in reserve}                                       # the SAME question drawn as an understand row is an exact duplicate, which `nb` cannot show (one text, one index)
    for o in replies:
        r, k = old[o["old_row"]], o["key"]
        assert r["question"] == o["question"], o["old_row"]
        if k not in J.T or R.sha(J.T[k]) != o["fact_sha256"]:
            refused["fact_changed_since_the_reply"] += 1
            continue
        x = make(J, r, k, o["reply"])
        why = "question_already_in_the_reserve" if V.norm(r["question"]) in taken else "near_duplicate" if nb.get(ix[V.norm(r["question"])]) else gate(J, x, k, o["reply"])
        if why:
            refused[why] += 1
            continue
        cand.append((not J.F.is_real_user(r["question"], J.lex), V.H("v21renew|" + r["question"]), x, k, o))
    cand.sort(key=lambda c: c[:2])                                                            # real-user questions first
    answers, per, fam, formal = collections.defaultdict(list), collections.Counter(), collections.Counter(), collections.Counter()
    for r in reserve:
        fam[r["v21_family"]] += 1
        formal[r["v21_family"]] += not r["v21_real_user"]
        if r["kind"] == "answer" and r["covers"]:
            answers[frozenset(r["facts"])].append(words(r["answer"]))
            per[r["v21_answering_key"], "Y" if r["v21_family"] == "YES_NO" else r["v21_shape"]] += 1
    rows = []
    for is_formal, _h, x, k, o in cand:
        w, sets, done = words(o["reply"]), J.answer_sets(x, k), False
        slots = ([("YES_NO", n, "Y") for n in (1, 2, 3)] if LEAD.match(o["reply"]) else []) + [(FAMILY_OF[n], n, n) for n in (1, 2, 3)]
        blocked = set()
        for f, n, cell in slots:
            tgt = DS.FAMILIES[f][1] - V.NEW_ONLY.get(f, 0)                                     # the rows of the 17 new facts and the H06 rows keep their places
            if fam[f] >= tgt or (is_formal and formal[f] >= DS.FAMILIES[f][1] - V.need(DS.FAMILIES[f][1])):
                blocked.add("family_full")
            elif per[k, cell] >= (YES_NO_PER_FACT if cell == "Y" else V.PER_FACT[n]):
                blocked.add("fact_cell_full")
            elif n not in sets:
                blocked.add("no_distractor")
            elif sum(V.jaccard(w, a) >= 0.8 for a in answers[frozenset(sets[n])]) >= V.SAME_REPLY.get(n, 1):
                blocked.add("same_reply_same_facts")
            else:
                y = J.render(x, sets[n])
                if not J.ok(y):
                    blocked.add("audit")
                    continue
                rf, rid = y.pop("_round"), y.pop("id")
                y.update(id="v21_" + R.sha("renewed|%s|%d|%s" % (rid, n, y["question"]))[:12], split="train", topic=y["topic"] if y.get("topic") in DS.TOPIC_ROWS else J.CH._key_topics().get(k), v21_family=f, v21_origin="reply_renewed", v21_from="%s:%s" % (rf, rid),
                         v21_real_user=not is_formal, v21_shape=n, v21_answering_key=k, v21_gate_read=False, fact_sha256=[R.sha(t) for t in y["facts"]])
                rows.append(y)
                answers[frozenset(sets[n])].append(w)
                per[k, cell] += 1
                fam[f] += 1
                formal[f] += is_formal
                done = True
                break
        if not done:
            refused["no_free_cell:" + "+".join(sorted(blocked))] += 1
    IX.refuse_unfrozen(rows)
    order = {f: i for i, f in enumerate(DS.FAMILIES)}
    rows.sort(key=lambda r: (order[r["v21_family"]], r["id"]))
    rep = {"what": "v21 reply-renewed DRAFTS (scripts/qwen17/build_v21_renewed.py): old question, new reply from the current fact; counts as NEW; not in any dataset until its gate read", "rows": len(rows), "real_user": sum(r["v21_real_user"] for r in rows), "replies_written": len(replies),
           "not_used": dict(sorted(refused.items())), "families": {f: {"reply_renewed": sum(r["v21_family"] == f for r in rows), "real_user": sum(r["v21_family"] == f and r["v21_real_user"] for r in rows)} for f in DS.FAMILIES if any(r["v21_family"] == f for r in rows)}}
    return {"renewed_writer.jsonl": R.lines(rows), "renewed_report.json": json.dumps(rep, ensure_ascii=False, indent=1) + "\n"}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    files = build()
    if "--check" in argv:
        bad = [n for n, t in files.items() if not os.path.exists(os.path.join(DRAFTS, n)) or io.open(os.path.join(DRAFTS, n), encoding="utf-8", newline="").read() != t]
        print("OK: the committed renewed drafts are what the code writes" if not bad else "STALE: %s" % bad)
        return 1 if bad else 0
    os.makedirs(DRAFTS, exist_ok=True)
    for n, t in files.items():
        with io.open(os.path.join(DRAFTS, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(files["renewed_report.json"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
