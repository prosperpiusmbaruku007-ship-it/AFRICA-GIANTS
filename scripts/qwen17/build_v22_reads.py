# -*- coding: utf-8 -*-
"""THE v22 READING BATCHES (founder, 2026-12-31): 40 cards each. 01-04 and 09-13 hard abstains (need the founder's ranking file), 05-08 and 14-17 minimal pairs. Offline, no model.
    python scripts/qwen17/build_v22_reads.py            # writes every batch it can; says which wait
    python scripts/qwen17/build_v22_reads.py --check    # exit 1 if a file is not what the sources give (verdict lines are ignored)
Writes docs/review/v22_reads/batch_NN.md, index.json (ids, digests, ranks) and docs/v22_new_rows/batch_NN.json (the rows). A verdict stays with its card while the card's digest is unchanged; a changed card loses it, and the sheet its signature (batch 14, 2027-01-01: two pairs follow the final index)."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.normpath(os.path.join(HERE, ".."))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import v22_index_final as FI  # noqa: E402
import v22_later_batches as L9  # noqa: E402
import v22_pair_shares as SH  # noqa: E402
import v22_rows as R  # noqa: E402

READS = os.path.join(R.REPO, "docs", "review", "v22_reads")
RANKS = os.path.join(R.REPO, "eval", "results", "v22_question_ranks.json")
HALVES, QUESTIONS = os.path.join(R.OUT, "pair_halves.json"), os.path.join(R.OUT, "pair_questions.json")
ASK = {"hard": "Is the marked fact on the question's topic, and does **no** shown fact answer the question, wholly or partly?", "pair": "Does **no** shown fact answer question B, wholly or partly? And does the marked fact still answer question A?"}


def load_json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def place(facts, key, by_text):
    """which shown fact is `key`. Two keys may share one served text (PAYE bands): the map knows one of them, so the text decides."""
    keys = [by_text[f] for f in facts]
    if key in keys:
        return keys.index(key) + 1
    return facts.index({r["key"]: r["text"] for r in load_json(os.path.join(R.REPO, "scripts", "v21_index_frozen.json"))["rows"]}[key]) + 1


def pair_rows(names, halves, questions, by_id, by_text, checker=None, later=False):
    """{name: [abstain half]}: the answered row's facts in the same order, the written question, one pair_id."""
    out = {}
    for name in names:
        if list(questions[name]) != halves[name]:
            raise ValueError("batch %s: the written questions do not match the drawn halves" % name)
        out[name] = []
        for i, q in questions[name].items():
            change = {"v22_change": q["change"]} if later else {}
            q, a = q["question"] if later else q, by_id[i]
            keys = [by_text[f] for f in a["facts"]]
            if set(keys) & (set(FI.NEW) if later else R.UNDER_REVIEW) and not (later and i.startswith("v22r_")):
                raise ValueError("%s shows a fact under review" % i)
            flags = [n for n, k in enumerate(keys, 1) if checker and not checker(q, k, None, None)]
            out[name].append(R.writer_row(a, q, a["facts"], False, "", v21_family="ABSTAIN_ADJACENT", v21_real_user=bool(a["v21_real_user"]), v21_answering_key=None, source="v22:pair:%s" % i, v22_kind="pair", pair_id="v22p_" + i.split("_", 1)[1], pair_of=i,
                                          pair_question=a["question"], v22_picked=a["v21_answering_key"], v22_picked_place=place(a["facts"], a["v21_answering_key"], by_text), v22_word_flags=flags, v22_batch=int(name) if name.isdigit() else name, **change))
    return out


def hard_rows(rows, ranks, ctx, held_out=(), later=True):
    """batches 1-4, then 9-13 under the later rules"""
    keys = list(rank_keys())
    if ranks["keys_sha256"] != R.sha("\n".join(keys)):
        raise ValueError("the ranking is of another index")
    table = {i: {"facts": [keys[j] for j in v["facts"]], "answered": v["answered"]} for i, v in ranks["rows"].items()}
    ans = {i: k for i, _q, k in R.answered(rows)}
    first = R.hard_abstains(rows, table, ans, ctx, held_out=held_out, never=())                     # read before NEVER_PICK existed
    return {**first, **(L9.hard(rows, table, ans, ctx, held_out, [r for got in first.values() for r in got]) if later else {})}


def rank_keys():
    return [r["key"] for r in load_json(os.path.join(R.REPO, "scripts", "v21_index_frozen.json"))["rows"]]


def card(n, r):
    L = ["### %d. `%s`" % (n, r["id"]), "", "%d fact%s, topic %s, %s wording" % (r["v21_shape"], "" if r["v21_shape"] == 1 else "s", r["topic"], "real-user" if r["v21_real_user"] else "formal"), ""]
    if r["v22_kind"] == "pair":
        L += ["- **question A (answered):** " + r["pair_question"], "- **question B (must abstain%s):** " % (", changed: " + r["v22_change"] if r.get("v22_change") else "") + r["question"]]
    else:
        L += ["- **question:** " + r["question"]]
    for i, f in enumerate(r["facts"], 1):
        L.append("- %sfact %d:%s %s" % ((("**", i, "** (marked)") if i == r["v22_picked_place"] else ("", i, "")) + (f,)))
    if r["v22_kind"] == "hard_abstain":
        L.append("- picked fact: search rank %d; %d higher same-topic fact(s) refused by the rule" % (r["v22_search_rank"], r["v22_refused_above"]))
    return L + ["", "VERDICT: ", ""]


def sheet(b, rows):
    kind = "pair" if rows[0]["v22_kind"] == "pair" else "hard"
    who = "advisor first; the founder reads every pair and signs" if kind == "pair" else "advisor first; the founder signs the verdict list"
    L = ["# v22 reading batch %02d: %s (%d rows)" % (b, "minimal pairs" if kind == "pair" else "hard abstains", len(rows)), "", "Reader: **%s**." % who, "",
         ASK[kind], "", "Write **ok** or **BAD: reason** after `VERDICT:`. Unsure counts as BAD. " + ("This half needs 90% on its own: at most 16 BAD in its 160 rows." if b < 9 else "Approved to be built after both halves passed; every row is still read, and a BAD row is dropped."), "", "SIGNED: ", ""]
    for n, r in enumerate(rows, 1):
        L += card(n, r)
    return "\n".join(L)


def carry(new, have, same):
    """the new sheet with the verdicts of `have` for the cards in `same`; the signature too when no card came or went"""
    from v22_verdicts import CARD
    was = {i: v for _n, i, _x, v in CARD.findall(have) if v.strip() and i in same}
    now = [i for _n, i, _x, _v in CARD.findall(new)]
    new = CARD.sub(lambda m: m.group(0) + was.get(m.group(2), ""), new)
    signed = re.search(r"(?m)^SIGNED:[ \t]*(\S.*)$", have)
    return new.replace("\nSIGNED: \n", "\nSIGNED: %s\n" % signed.group(1)) if signed and now == [i for _n, i, _x, _v in CARD.findall(have)] and set(now) <= set(was) else new


def strip_verdicts(s):
    return re.sub(r"(?m)^(VERDICT|SIGNED):.*$", r"\1: ", s)


def index_entry(b, r):
    return {"id": r["id"], "batch": b, "facts": r["v21_shape"], "digest": R.digest(r), "picked": r["v22_picked"], **({"search_rank": r["v22_search_rank"], "refused_above": r["v22_refused_above"], "replaces": r["v22_replaces"]} if r["v22_kind"] == "hard_abstain"
                                                                                                                      else {"pair_id": r["pair_id"], "answered_half": r["pair_of"]})}


def outputs():
    """{path: text}, [batches that wait]"""
    rows, train_sha = R.read_train()
    ctx, by_id = R.context(), {r["id"]: r for r in rows}
    halves = load_json(HALVES)
    if halves["train_sha256"] != train_sha:
        raise ValueError("the pair halves were drawn from another train file")
    later = load_json(L9.HALVES)
    if later["train_sha256"] != train_sha:
        raise ValueError("the later pair halves were drawn from another train file")
    done = {int(k): v for k, v in pair_rows(("5", "6", "7", "8"), halves["halves"], load_json(QUESTIONS)["questions"], by_id, ctx["by_text"], ctx["fact_ok"]).items()}
    done.update({int(k): v for k, v in pair_rows([str(b) for b in L9.PAIRS], later["halves"], load_json(L9.QUESTIONS)["questions"], {**by_id, **{r["id"]: r for r in L9.reread_ok()}}, L9.texts(ctx), ctx["fact_ok"], later=True).items()})
    for b, got in done.items():
        SH.require(b, [(r["pair_question"], r["question"], r.get("v22_change")) for r in got])      # the A -> B rule, from batch 9 on
    wait = [1, 2, 3, 4, *L9.HARD]
    if os.path.exists(RANKS):
        ranks = load_json(RANKS)
        if ranks["train_sha256"] != train_sha:
            raise ValueError("the ranking is of another train file")
        from build_v22_valid import held_out_ids
        done.update(hard_rows(rows, ranks, ctx, held_out=held_out_ids()))
        wait = []
    out = {}
    was = {e["id"]: e["digest"] for e in load_json(os.path.join(READS, "index.json"))["rows"]} if os.path.exists(os.path.join(READS, "index.json")) else {}
    same = {r["id"] for v in done.values() for r in v if was.get(r["id"]) == R.digest(r)}
    for b in sorted(done):
        p = os.path.join(READS, "batch_%02d.md" % b)
        out[p] = carry(sheet(b, done[b]), io.open(p, encoding="utf-8").read() if os.path.exists(p) else "", same)
        out[os.path.join(R.OUT, "batch_%02d.json" % b)] = json.dumps({"_what": "GENERATED by scripts/qwen17/build_v22_reads.py; unread rows, not training data until their sheet is signed", "rows": done[b]}, ensure_ascii=False, indent=1) + "\n"
    idx = {"what": "GENERATED by scripts/qwen17/build_v22_reads.py", "index": "v21 (frozen); pairs 14-17 may show a text of the final v22 index", "facts_left_out_of_hard_abstains": sorted(R.UNDER_REVIEW), "waiting": wait, "rows": [index_entry(b, r) for b in sorted(done) for r in done[b]]}
    out[os.path.join(READS, "index.json")] = json.dumps(idx, ensure_ascii=False, indent=1) + "\n"
    return out, wait


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for p in (R.REPO, os.path.join(R.REPO, "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    out, wait = outputs()
    have = {p: io.open(p, encoding="utf-8").read() for p in out if os.path.exists(p)}
    stale = [p for p in out if have.get(p) != out[p]]
    if "--check" in argv:
        print("OK: %d files are current; waiting for the ranking: %s" % (len(out), wait or "none") if not stale else "STALE: " + ", ".join(os.path.relpath(p, R.REPO) for p in stale))
        return 1 if stale else 0
    for d in (READS, R.OUT):
        os.makedirs(d, exist_ok=True)
    for p in stale:
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(out[p])
    print("written %d files; batches waiting for the ranking: %s" % (len(stale), wait or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
