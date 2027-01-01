# -*- coding: utf-8 -*-
"""THE v21 TRAINING ROWS THAT SHOW ONE OF THE FOUR CHANGED FACTS (founder, 2026-12-31 and 2027-01-01): the new text goes in, and every row is read again. Offline, no model.
    python scripts/qwen17/build_v22_rereads.py [--check]
Writes docs/review/v22_reads/reread_NN.md, reread_index.json and docs/v22_new_rows/rereads.json. Sheet 01 holds group (a): the old reply states a changed claim, so docs/v22_new_rows/reread_rewrites.json gives a new one. The rest is group (b): the reply stays, a confirm read.
`changed_claim()` finds group (a); a row it finds that has no rewrite stops the build, and so does a rewrite it does not call for. A sheet that holds a verdict is never rewritten.
A row the reader called BAD gets a second rewrite (docs/v22_new_rows/reread_second.json), group (c). If its text has changed since, only the rewrite goes on a sheet.
THE FINAL INDEX (founder, 2027-01-01): the OSHA text failed the search check, so a row that shows only that fact is the v21 row again and is on no sheet. The VAT text was revised, so its rows are read again, on new sheets. Sheets 01 to 08 keep the cards that did not change, with their verdicts (docs/v22_new_rows/reread_earlier.json)."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.normpath(os.path.join(HERE, ".."))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_v22_reads as B  # noqa: E402
import v22_batch_rules as BR  # noqa: E402
import v22_index_draft as ID  # noqa: E402
import v22_index_final as FI  # noqa: E402
import v22_rows as R  # noqa: E402

REWRITES, SECOND, ROWS, INDEX = os.path.join(R.OUT, "reread_rewrites.json"), os.path.join(R.OUT, "reread_second.json"), os.path.join(R.OUT, "rereads.json"), os.path.join(B.READS, "reread_index.json")
EARLIER = os.path.join(R.OUT, "reread_earlier.json")
PER_SHEET, NEW_FROM = 40, 9                                               # sheets 01 to 08 were read before the last two texts settled
CHANGED = {"manual_receipts_without_the_condition": re.compile(r"[Uu]kishatoa taarifa hiyo, unaweza kutumia risiti za mkono|kutumia risiti za mkono kwa muda(?<!kuruhusiwa kutumia risiti za mkono kwa muda)"),
           "the_english_only_text": re.compile(r"hazardous (?:processes|equipment|chemicals)", re.I),
           "the_16_percent_rate": re.compile(r"(?:asilimia 16\b|\b16\s?%)(?!.*yanasubiri tangazo)"),
           "a_dropped_sentence": re.compile(r"tangu 2015|si(?:yo)? (?:asilimia )?14\b|B2B|malipo taslimu|mauzo nje ya nchi", re.I)}


def changed_claim(answer):
    return sorted(k for k, rx in CHANGED.items() if rx.search(answer or ""))


def build(rows, old_text, new_text, rewrites, held=()):
    """[row] with the new facts; `old_text` / `new_text`: {key: text}"""
    back, out, called = {old_text[k]: k for k in FI.NEW}, [], set()
    for r in rows:
        keys = [back[f] for f in r.get("facts") or [] if f in back]
        if not keys:
            continue
        if r["id"] in held or r.get("history_len") or r["messages"][1]["content"] != R.user_message(r["question"], r["facts"]):
            raise ValueError("%s is not a plain writer row, or it left training" % r["id"])
        why = changed_claim(r["answer"]) if set(keys) & set((r.get("v21_answering_key") or "").split("+")) else []
        if bool(why) != (r["id"] in rewrites) or (why and changed_claim(rewrites[r["id"]])):
            raise ValueError("%s: a changed claim %s and a rewrite must go together" % (r["id"], why))
        called |= {r["id"]} & set(rewrites)
        facts = [new_text[back[f]] if f in back else f for f in r["facts"]]
        answer = rewrites.get(r["id"], r["answer"])
        reply = json.dumps({"covers": r["covers"], "answer": answer}, ensure_ascii=False) if why else r["messages"][2]["content"]
        out.append(dict(r, id="v22r_" + R.sha(r["id"] + "\n".join(facts) + answer)[:12], facts=facts, fact_sha256=[R.sha(f) for f in facts], answer=answer, v22_from=r["id"], v22_kind="reread", v22_group="a" if why else "b", v22_why=why, v22_changed=keys,
                        v22_old_answer=r["answer"] if why else None, messages=[dict(r["messages"][0]), dict(r["messages"][1], content=R.user_message(r["question"], facts)), dict(r["messages"][2], content=reply)]))
    if called != set(rewrites):
        raise ValueError("rewrites of rows that are not here: %s" % sorted(set(rewrites) - called))
    return sorted(out, key=lambda r: (r["v22_group"], not r["covers"], FI.NEW.index(r["v22_changed"][0]), r["v22_changed"][0] not in (r.get("v21_answering_key") or ""), r["v22_from"]))


def second(rows, answers):
    """[row] of group (c): a row that was read BAD, with a newer reply that keeps the rules for new replies (v22_batch_rules)."""
    by, out = {r["v22_from"]: r for r in rows}, []                       # a row whose text changed after the BAD verdict leaves `rows` in outputs()
    for i, w in answers.items():
        r, text = by[i], w["answer"]
        bad = BR.new_reply_problems(r["question"], text, w["conclusion"], (r.get("v21_answering_key") or "").split("+")) + changed_claim(text)
        if bad or text == r["answer"]:
            raise ValueError("%s: %s" % (i, bad or "the reply did not change"))
        out.append(dict(r, id="v22r_" + R.sha(i + "\n".join(r["facts"]) + text)[:12], answer=text, v22_group="c", v22_supersedes=r["id"], v22_old_answer=r["answer"],
                        messages=[*map(dict, r["messages"][:2]), dict(r["messages"][2], content=json.dumps({"covers": r["covers"], "answer": text}, ensure_ascii=False))]))
    return out


def digest(r):
    return R.sha(json.dumps([r["question"], [R.sha(f) for f in r["facts"]], r["covers"], r["answer"]], ensure_ascii=False))


def sheets(rows, stay):
    """{sheet number: rows}. `stay`: {card id: sheet} of the cards read earlier; the others go on new sheets, one group per sheet"""
    out = {}
    for r in rows:
        if r["id"] in stay:
            out.setdefault(stay[r["id"]], []).append(r)
    n = NEW_FROM
    for g in "acb":
        new = [r for r in rows if r["v22_group"] == g and r["id"] not in stay]
        for i in range(0, len(new), PER_SHEET):
            out[n] = new[i:i + PER_SHEET]
            n += 1
    if {r["id"] for x in out.values() for r in x} != {r["id"] for r in rows} or set(stay) - {r["id"] for r in rows}:
        raise ValueError("a card that was read changed or is missing")
    return dict(sorted(out.items()))


def sheet(n, rows, new_text):
    group = rows[0]["v22_group"]
    keys = [k for k in FI.NEW if any(k in r["v22_changed"] for r in rows)]
    L = ["# v22 re-read %02d: %s (%d rows)" % (n, {"a": "group (a), the reply was rewritten", "b": "group (b), the reply is unchanged, confirm it", "c": "group (c), rewritten after a BAD verdict"}[group], len(rows)), "", "Reader: **advisor first; the founder signs the verdict list**.", "",
         "With the **new** fact text: is the reply right, complete for the question, and nothing more than the shown facts say? Where the reply is **ABSTAIN**: does no shown fact answer the question?", "",
         "Write **ok** or **BAD: reason** after `VERDICT:`. Unsure counts as BAD. A BAD row is dropped or rewritten and read again. These rows are not part of the 90% number of the two new halves.", "", "SIGNED: ", "", "## The new texts on this sheet", ""]
    L += ["- **NEW `%s`:** %s" % (k, new_text[k]) for k in keys] + [""]
    for i, r in enumerate(rows, 1):
        L += ["### %d. `%s`" % (i, r["id"]), "", "- **question:** " + r["question"]]
        if group != "b":
            L += ["- **old reply:** " + r["v22_old_answer"], "- **new reply:** " + r["answer"]]
        else:
            L += ["- **reply:** " + (r["answer"] if r["covers"] else "ABSTAIN")]
        back = {new_text[k]: k for k in FI.NEW}
        L += ["- fact %d: %s" % (j, "**NEW `%s`** (above)" % back[f] if f in back else f) for j, f in enumerate(r["facts"], 1)] + ["", "VERDICT: ", ""]
    return "\n".join(L)


def outputs():
    from build_v22_valid import held_out_ids
    rows, _sha = R.read_train()
    old, new = dict(ID.v21_rows()), dict(zip(*FI.load_frozen()))
    halves = B.load_json(B.HALVES)["halves"]
    replaced = {r["v22_replaces"] for b in (1, 2, 3, 4) for r in B.load_json(os.path.join(R.OUT, "batch_%02d.json" % b))["rows"]}
    got, again = build(rows, old, new, B.load_json(REWRITES)["answers"], held=set(held_out_ids()) | {i for v in halves.values() for i in v} | replaced), B.load_json(SECOND)["answers"]
    extra, stay = second(got, again), B.load_json(EARLIER)["stay"]
    got = [r for r in got if r["v22_from"] not in again or r["id"] in stay] + extra
    out, idx = {}, []
    was = {e["id"]: e["digest"] for e in B.load_json(INDEX)["rows"]} if os.path.exists(INDEX) else {}
    same = {r["id"] for r in got if was.get(r["id"]) == digest(r)}
    for n, part in sheets(got, stay).items():
        p = os.path.join(B.READS, "reread_%02d.md" % n)
        out[p] = B.carry(sheet(n, part, new), io.open(p, encoding="utf-8").read() if os.path.exists(p) else "", same)
        idx += [{"id": r["id"], "sheet": n, "group": r["v22_group"], "from": r["v22_from"], "changed": r["v22_changed"], "digest": digest(r)} for r in part]
    out[ROWS] = json.dumps({"_what": "GENERATED by scripts/qwen17/build_v22_rereads.py; unread rows, not training data until their sheet is signed", "rows": got}, ensure_ascii=False, indent=1) + "\n"
    out[INDEX] = json.dumps({"what": "GENERATED by scripts/qwen17/build_v22_rereads.py", "index": "v22 final (scripts/v22_index_final.json)", "rows": idx}, ensure_ascii=False, indent=1) + "\n"
    return out, got


def main(argv):
    from v21_g0 import require_g0
    require_g0()
    out, got = outputs()
    have = {p: io.open(p, encoding="utf-8").read() for p in out if os.path.exists(p)}
    empty = [os.path.join(B.READS, f) for f in sorted(os.listdir(B.READS)) if re.match(r"reread_\d\d\.md$", f) and os.path.join(B.READS, f) not in out]
    stale = [p for p in out if have.get(p) != out[p]]                       # the verdicts of unchanged cards are carried over, so the whole file is compared
    if "--check" in argv:
        print("STALE: " + ", ".join(map(os.path.basename, stale + empty)) if stale or empty else "OK: %d files are current" % len(out))
        return 1 if stale or empty else 0
    if empty:
        print("no card is left on: %s (delete by hand)" % ", ".join(map(os.path.basename, empty)))
    for p in stale:
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(out[p])
    print("rows", len(got), {g: sum(r["v22_group"] == g for r in got) for g in "abc"}, "abstain", sum(not r["covers"] for r in got), "files", len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
