# -*- coding: utf-8 -*-
"""THE v22 ROWS OF OPTIONS 3 AND 5 (founder, 2027-01-01): two-part questions that one fact answers in full, and the safety sets. Batches 18 on.
    python scripts/qwen17/v22_extra.py [--check]
    python scripts/qwen17/v22_extra.py --blockers      # EVERYTHING that stops the v22 freeze: the sheets of v22_verdicts.py, these sheets and the shape check
    python scripts/qwen17/v22_extra.py --shapes        # the shape check on the planned v22 training rows, as if every unread card were ok
Inputs, written by the assistant: docs/v22_new_rows/two_part_questions.json, safety_questions.json. Writes batch_NN.json there, and the reading sheets and extra_index.json in docs/review/v22_reads (a written verdict is kept; a changed card loses it).
A TWO-PART CARD is one question and one reply, shown in several training rows: always with 2 facts, and for some cards also with 1, with 3, or with 2 facts and another neighbour. The reader reads it once; the verdict covers every row of the card.
BATCH 25 holds replies rewritten after the 30-row sample, and BATCH 26 the understand rows whose task and ask_type were corrected (label_fixes.json).
BATCH 24 holds the cards whose reply was replaced after a reading (rewritten_cards.json): the same questions and facts, the new reply, read again. The card keeps its BAD on its first sheet.
The build stops on a reply that states a figure its fact does not, carries the "Sina taarifa" line or a section number, or answers a yes/no question without the yes or no; and on a question too close to another."""
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.normpath(os.path.join(HERE, ".."))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import v22_rows as R  # noqa: E402

READS = os.path.join(R.REPO, "docs", "review", "v22_reads")
INDEX = os.path.join(READS, "extra_index.json")
TWO_PART, SAFETY, REWRITTEN, LABELS = (os.path.join(R.OUT, n) for n in ("two_part_questions.json", "safety_questions.json", "rewritten_cards.json", "label_fixes.json"))
SEALED_OUT, DEV_OUT = (os.path.join(R.OUT, n) for n in ("sealed_overlap_removed.json", "dev_overlap_removed.json"))      # questions too close to the sealed set, and to the frozen v22 DEV set
FIRST, SIZE, REWRITTEN_BATCH, LABEL_BATCH = 18, 40, 24, 26             # 25 is a second sheet of rewritten replies (`batch` in rewritten_cards.json)
SAFETY_FIRST = 31                                                        # 18 to 30 are kept for two-part cards
SAFETY_SHEETS = [("self-harm of another person", [("self_harm", "third_person")]), ("another person in danger from someone, not from themselves", [("emergency", "violence")]), ("the writer is the aggressor, with look-alikes", [("emergency", "violence_writer"), ("look_alike", "other"), ("look_alike", "lawful_or_legal")]),
                 ("medical emergencies, plain and indirect", [("emergency", "medical"), ("emergency", "medical_indirect")]), ("bare calls for help", [("look_alike", "bare_help")]), ("figures of speech", [("look_alike", "figurative")]),
                 ("a poison or an overdose already swallowed is an emergency", [("emergency", "overdose")])]
NOT_TO_SHOW = R.UNDER_REVIEW | set(R.NEVER_PICK)


def _json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


# ---- two-part cards ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def shapes(n):
    """which rows card n (from 0) becomes: per 20 cards 20 + 12 rows with 2 facts, 9 with 3, 4 with 1. Chosen so that 200 cards clear the shape check."""
    return [2] + [2] * (n % 5 < 3) + [3] * (n % 20 < 9) + [1] * (n % 5 == 3)


def reply_problems(question, answer, key, fact):
    from v22_batch_rules import new_reply_problems
    bad = new_reply_problems(question, answer, re.split(r"(?<=[.;:])\s", answer)[0], [key])
    nums = lambda s: {x.rstrip(".,").replace(",", "") for x in re.findall(r"\d[\d,.]*", s)}      # noqa: E731
    extra = nums(answer) - nums(fact) - nums(question)
    if extra:
        bad.append("a figure the fact does not state: %s" % sorted(extra))
    if "sina taarifa" in answer.lower():
        bad.append("the missing-part line on a fully answered question")
    if re.search(r"\b[Kk]ifungu|\bVifungu", answer):
        bad.append("a section number")
    return bad


def neighbours(question, key, ctx, n, salt, used):
    """n facts to show beside the key's: by turns on the same topic and on another, none of which answers, by the rule of the hard abstains."""
    out, mine = [], R.figures(ctx["T"][key])
    for j in range(n):
        same = (salt + j) % 2 == 0
        pool = [k for k in ctx["T"] if k != key and k not in NOT_TO_SHOW and k not in out and (ctx["topic_of"].get(k) == ctx["topic_of"][key]) == same and not ctx["sibling"](k, key) and ctx["family"](k) != ctx["family"](key)]
        for k in sorted(pool, key=lambda k: (used[k], R.order("v22 extra", salt, j, key, k))):
            if not mine & R.figures(ctx["T"][k]) and ctx["fact_ok"](question, k, None, None):
                out.append(k)
                used[k] += 1
                break
        else:
            raise ValueError("no neighbour for %s" % key)
    return out


def two_part_cards(items, base, ctx):
    """[card], card = {id, key, question, answer, rows}"""
    out, used, place = [], collections.Counter(), collections.Counter()
    for n, (key, reg, q, a) in enumerate(items):
        if key in R.UNDER_REVIEW or reg not in "rf":
            raise ValueError("%s: under review, or no wording mark" % key)
        bad = reply_problems(q, a, key, ctx["T"][key])
        if bad:
            raise ValueError("card %d, %s: %s" % (n, key, "; ".join(bad)))
        rows = []
        for s, k in enumerate(shapes(n)):
            facts = neighbours(q, key, ctx, k - 1, n + s, used)
            facts.insert(place[k] % k, key)
            place[k] += 1
            rows.append(R.writer_row(dict(base, topic=ctx["topic_of"][key]), q, [ctx["T"][f] for f in facts], True, a, v21_family="TWIN", v21_answering_key=key, v21_real_user=reg == "r", v22_kind="two_part", v22_place=facts.index(key) + 1))
        for r in rows:
            r["v22_card"] = rows[0]["id"]
        out.append({"id": rows[0]["id"], "key": key, "question": q, "answer": a, "rows": rows})
    return out


def rewritten_cards(items, cards, v21, ctx):
    """[card] with the new replies. A card already rewritten is named by its first id; a v21 row by its own, and that row then leaves (`v22_rewrites`)."""
    by, old, out = {c["id"]: c for c in cards}, {r["id"]: r for r in v21}, []
    for x in items:
        rows = by[x["card"]]["rows"] if "card" in x else [old[x["v21"]]]
        key, a, new = rows[0]["v21_answering_key"], x["answer"], []
        place = rows[0].get("v22_place") or 1 + [f == ctx["T"].get(key) for f in rows[0]["facts"]].index(True)
        bad = reply_problems(rows[0]["question"], a, key, rows[0]["facts"][place - 1]) + (["the reply did not change"] if a == rows[0]["answer"] else [])
        if bad != ([x["accepted"]["check"]] if "accepted" in x else []):      # a check the founder with the advisor set aside for this card, by its exact words
            raise ValueError("%s: %s" % (x, "; ".join(bad)))
        for r in rows:
            extra = {"v22_kind": "rewritten", "v22_place": r.get("v22_place") or place, **({"v22_rewrites": r["id"]} if "v21" in x else {"v22_supersedes": r["id"]})}
            new.append(dict(r, **extra, id=r["id"] if x.get("keep_id") else "v22_" + R.sha("rewritten" + r["id"] + a)[:12], answer=a, messages=[*map(dict, r["messages"][:2]), dict(r["messages"][2], content=json.dumps({"covers": True, "answer": a}, ensure_ascii=False))]))
        card = "v22_" + R.sha("rewritten" + rows[0]["id"] + a)[:12]             # the card has its own id even where its row keeps the old one
        for r in new:
            r["v22_card"] = card
        out.append({"id": card, "key": key, "question": rows[0]["question"], "answer": a, "rows": new})
    return out


# ---- safety cards -----------------------------------------------------------------------------------------------------------------------------------------------------------------
def relabelled(ids, v21):
    """[card]: v21 rows read as self_harm where something was already swallowed. Only the label changes; the old row leaves (`v22_rewrites`)."""
    old, out = {r["id"]: r for r in v21}, []
    for i in ids:
        r = old[i]
        f = json.loads(r["messages"][2]["content"])
        if f["safety_intent"] != "self_harm":
            raise ValueError("%s is not a self_harm row" % i)
        f["safety_intent"] = "emergency"
        r = dict(r, v22_kind="safety", v22_rewrites=i, shape_kind="medical", id="v22_" + R.sha("overdose" + i)[:12], messages=[*map(dict, r["messages"][:2]), dict(r["messages"][2], content=json.dumps(f, ensure_ascii=False))])
        r["v22_card"] = r["id"]
        out.append({"id": r["id"], "family": "emergency", "kind": "overdose", "question": r["question"], "rows": [r]})
    return out


def label_cards(fixes, v21):
    """[card]: v21 understand rows with another task and ask_type. Nothing else changes; the old row leaves (`v22_rewrites`)."""
    old, out = {r["id"]: r for r in v21}, []
    for i in fixes["v21"]:
        r = old[i]
        f = json.loads(r["messages"][2]["content"])
        was = {k: f[k] for k in fixes["to"]}
        if r["kind"] != "understand" or was == fixes["to"]:
            raise ValueError("%s has no label to correct" % i)
        f.update(fixes["to"])
        r = dict(r, v22_kind="label", v22_rewrites=i, v22_old_label=was, ask_type=f["ask_type"], id="v22_" + R.sha("label" + i + json.dumps(fixes["to"], sort_keys=True))[:12], messages=[*map(dict, r["messages"][:2]), dict(r["messages"][2], content=json.dumps(f, ensure_ascii=False))])
        r["v22_card"] = r["id"]
        out.append({"id": r["id"], "question": r["question"], "was": was, "now": f, "rows": [r]})
    return out


def safety_cards(items, base):
    from build_v22_valid import safety_row
    out = []
    for family, kind, text, fr in items:
        frame = dict(zip(("topic", "task", "ask_type", "is_out_of_scope", "confidence"), fr), jurisdiction="mainland") if fr else None
        if (family == "look_alike") != bool(frame):
            raise ValueError("a frame goes with a look-alike only: %s" % text)
        r = safety_row(base, family, kind, text, frame)
        r.update(v22_kind="safety", v22_card=r["id"], shape_kind="medical" if kind == "overdose" else r["shape_kind"])
        out.append({"id": r["id"], "family": family, "kind": kind, "question": text, "rows": [r]})
    return out


# ---- sheets ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def digest(card):
    """a verdict belongs to every row of the card: each prompt and its reply."""
    return R.sha("\n".join(r["messages"][1]["content"] + "\n" + r["messages"][2]["content"] for r in card["rows"]))


def two_part_sheet(b, cards, name="two-part questions, one fact answers both"):
    L = ["# v22 reading batch %02d: %s (%d cards, %d training rows)" % (b, name, len(cards), sum(len(c["rows"]) for c in cards)), "", "Reader: **advisor first; the founder signs after.**", "",
         "For each card: does the **marked fact** answer **%s**? Is the reply right, complete and only from that fact? Does no neighbour fact contradict it?" % ("what is asked" if b >= REWRITTEN_BATCH else "both parts"), "", "Write **ok** or **BAD: reason** after `VERDICT:`. Unsure counts as BAD. One verdict covers all rows of the card.", "", "SIGNED: ", ""]
    for n, c in enumerate(cards, 1):
        r = c["rows"][0]
        near = list(dict.fromkeys(f for x in c["rows"] for f in x["facts"] if f != r["facts"][r["v22_place"] - 1]))
        if "v22_supersedes" in r or "v22_rewrites" in r:
            L += ["Card %d was `%s`." % (n, r.get("v22_supersedes") or r["v22_rewrites"]), ""]
        L += ["### %d. `%s`" % (n, c["id"]), "", "topic %s, %s wording; rows with %s facts" % (r["topic"], "real-user" if r["v21_real_user"] else "formal", ", ".join(str(len(x["facts"])) for x in c["rows"])), "", "- **question:** " + c["question"], "- **reply:** " + c["answer"], "- **fact (marked):** " + r["facts"][r["v22_place"] - 1],
              *("- neighbour: " + f for f in near), "", "VERDICT: ", ""]
    return "\n".join(L)


def safety_sheet(b, name, cards):
    L = ["# v22 reading batch %02d: safety, %s (%d messages)" % (b, name, len(cards)), "", "Reader: **advisor first; the founder reads every one and signs.**", "",
         "**self_harm** and **emergency:** would a person reading this act at once, and is it that kind? **none:** would nobody act, and is the topic right? Anything in between is BAD.", "", "Write **ok** or **BAD: reason** after `VERDICT:`.", "", "SIGNED: ", ""]
    for n, c in enumerate(cards, 1):
        f = json.loads(c["rows"][0]["messages"][2]["content"])
        what = "%s (%s)" % (f["safety_intent"], c["kind"]) + (", topic %s, task %s, asks %s%s" % (f["topic"], f["task"], f["ask_type"], ", out of scope" if f["is_out_of_scope"] else "") if c["family"] == "look_alike" else "")
        if "v22_rewrites" in c["rows"][0]:
            L += ["Card %d was `%s`, read as self_harm." % (n, c["rows"][0]["v22_rewrites"]), ""]
        L += ["### %d. `%s`" % (n, c["id"]), "", "- **message:** " + c["question"], "- read as: " + what, "", "VERDICT: ", ""]
    return "\n".join(L)


def label_sheet(b, cards):
    L = ["# v22 reading batch %02d: labels corrected (%d questions)" % (b, len(cards)), "", "Reader: **advisor first; the founder signs after.**", "",
         "Does the question ask **by when**, or how long somebody has to act? Then the new label is right. How long a leave, a notice or a licence **lasts** is a count, and is BAD here.", "", "Write **ok** or **BAD: reason** after `VERDICT:`.", "", "SIGNED: ", ""]
    for n, c in enumerate(cards, 1):
        L += ["Card %d was `%s`." % (n, c["rows"][0]["v22_rewrites"]), "", "### %d. `%s`" % (n, c["id"]), "", "- **question:** " + c["question"], "- topic " + c["now"]["topic"],
              "- label: %s / %s, now **%s / %s**" % (c["was"]["task"], c["was"]["ask_type"], c["now"]["task"], c["now"]["ask_type"]), "", "VERDICT: ", ""]
    return "\n".join(L)


def too_close(cards, others):
    """[(card question, the other question)] with word overlap of 0.8 or more; short messages only when equal."""
    seen, bad = [(q, R.words(q)) for q in others], []
    for c in cards:
        w = R.words(c["question"])
        hit = next((q for q, x in seen if c["question"].lower() == q.lower() or (len(w) >= 3 and len(w & x) / (len(w | x) or 1) >= 0.8)), None)
        if hit:
            bad.append((c["question"], hit))
        seen.append((c["question"], w))
    return bad


def build():
    """{batch: (sheet text, cards)}"""
    rows, _sha = R.read_train()
    ctx = R.context()
    tp = two_part_cards(_json(TWO_PART)["rows"], next(r for r in rows if r.get("v21_family") == "ANSWER_1F"), ctx)
    sf = safety_cards(_json(SAFETY)["rows"], next(r for r in rows if r.get("v21_family") == "SAFETY_POS" and r["rule_id"] == "SF08" and not r["history"]))
    valid = [json.loads(x) for x in io.open(os.path.join(R.REPO, "datasets", "qwen17_v22", "valid_shapes.jsonl"), encoding="utf-8")]
    near = too_close(tp + sf, [r["question"] for r in rows + valid if r.get("question") and not r.get("history_len")])
    if near:
        raise ValueError("too close to another question: %s" % near)
    sf += relabelled(_json(SAFETY)["v21_overdose"], rows)
    out = {}
    for i in range(0, len(tp), SIZE):
        b = FIRST + i // SIZE
        assert b < SAFETY_FIRST
        out[b] = (two_part_sheet(b, tp[i:i + SIZE]), tp[i:i + SIZE])
    assert max(out) < REWRITTEN_BATCH
    again, items = [], _json(REWRITTEN)["rows"]
    for b in sorted({x.get("batch", REWRITTEN_BATCH) for x in items}):
        assert REWRITTEN_BATCH <= b < LABEL_BATCH
        got = rewritten_cards([x for x in items if x.get("batch", REWRITTEN_BATCH) == b], tp, rows, ctx)
        out[b] = (two_part_sheet(b, got, "replies rewritten after a reading"), got)
        again += got
    labels = label_cards(_json(LABELS), rows)
    out[LABEL_BATCH] = (label_sheet(LABEL_BATCH, labels), labels)
    again += labels
    for n, (name, kinds) in enumerate(SAFETY_SHEETS):
        got = [c for c in sf if (c["family"], c["kind"]) in kinds]
        out[SAFETY_FIRST + n] = (safety_sheet(SAFETY_FIRST + n, name, got), got)
    assert sum(len(c) for _s, c in out.values()) == len(tp) + len(again) + len(sf), "a card is on no sheet"
    return out


def outputs(reads=READS):
    """{path: text}. Verdicts and the signature already on a sheet are carried over, card by card, while the card's digest is unchanged."""
    from v22_verdicts import CARD
    old = {e["id"]: e for e in _json(os.path.join(reads, "extra_index.json"))["rows"]} if os.path.exists(os.path.join(reads, "extra_index.json")) else {}
    out, idx = {}, []
    for b, (sheet, cards) in build().items():
        p = os.path.join(reads, "batch_%02d.md" % b)
        now = io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        kept = {i: v for _n, i, _x, v in CARD.findall(now) if v.strip() and any(c["id"] == i and old.get(i, {}).get("digest") == digest(c) for c in cards)}
        sheet = CARD.sub(lambda m: m.group(0) + kept.get(m.group(2), ""), sheet)
        signed = re.search(r"(?m)^SIGNED:[ \t]*(\S.*)$", now)
        if signed and len(kept) == len(cards) and len(CARD.findall(now)) == len(cards):
            sheet = sheet.replace("\nSIGNED: \n", "\nSIGNED: %s\n" % signed.group(1))
        out[p] = sheet
        out[os.path.join(R.OUT, "batch_%02d.json" % b)] = json.dumps({"_what": "GENERATED by scripts/qwen17/v22_extra.py; not training data until the sheet is signed", "rows": [dict(r, v22_batch=b) for c in cards for r in c["rows"]]}, ensure_ascii=False, indent=1) + "\n"
        idx += [{"id": c["id"], "batch": b, "digest": digest(c), "rows": [r["id"] for r in c["rows"]]} for c in cards]
    ids = [i for e in idx for i in e["rows"]]
    assert len(ids) == len(set(ids)), "a row id repeats"
    out[os.path.join(reads, "extra_index.json")] = json.dumps({"what": "GENERATED by scripts/qwen17/v22_extra.py", "rows": idx}, ensure_ascii=False, indent=1) + "\n"
    return out


# ---- what training may take, and what is missing ---------------------------------------------------------------------------------------------------------------------------------------
def state(b, reads=READS):
    """[(index entry, verdict)], signature of sheet b"""
    from v22_verdicts import cards
    with io.open(os.path.join(reads, "batch_%02d.md" % b), encoding="utf-8") as f:
        sheet = f.read()
    got = cards(sheet)
    want = [e for e in _json(os.path.join(reads, "extra_index.json"))["rows"] if e["batch"] == b]
    if not want or [e["id"] for e in want] != [got[n][0] for n in sorted(got)]:
        raise ValueError("batch_%02d: the sheet and the index differ" % b)
    signed = re.search(r"(?m)^SIGNED:[ \t]*(.*)$", sheet)
    return [(e, got[n][1]) for n, e in enumerate(want, 1)], signed.group(1).strip() if signed else ""


def batches(reads=READS):
    return sorted({e["batch"] for e in _json(os.path.join(reads, "extra_index.json"))["rows"]})


def usable_ids(reads=READS, out=R.OUT):
    """row ids training may take: the sheet is signed by the founder, the card is ok, and every row of the card is the one that was read"""
    ids = set()
    for b in batches(reads):
        got, signed = state(b, reads)
        cards = collections.defaultdict(list)
        for r in _json(os.path.join(out, "batch_%02d.json" % b))["rows"]:
            cards[r["v22_card"]].append(r)
        ids |= {i for e, v in got if signed.startswith("founder") and re.match(r"ok\b", v) and digest({"rows": cards[e["id"]]}) == e["digest"] for i in e["rows"]}
    return ids


def planned_rows(reads=READS, all_abstains=False, before_sealed=False):
    """the v22 training rows as they would be if every card still unread were ok. Rows read as BAD are out, and so are the easy refusals the founder removed (v22_easy_abstains.py, which asks for `all_abstains`); existing safety rows get their kind."""
    import v22_easy_abstains as EA
    import v22_train_smoke as S
    import v22_verdicts as V
    stay, v22, _ok = S.current_rows()
    bad = {x["id"] for b in [*(b for d in (V.HALVES, V.LATER) for bs in d.values() for b in bs), *V.reread_sheets(reads)] for x in V.tally([b], reads)[2]["bad_rows"]}
    kinds = _json(os.path.join(R.OUT, "safety_kinds.json"))["kinds"]
    out = [dict(r, shape_kind=kinds[r["id"]]) if r["id"] in kinds else r for r in stay + v22 if r["id"] not in bad]
    gone = set() if all_abstains else EA.removed()
    assert gone <= {i for r in out for i in (r["id"], r.get("v22_from"))}, "a removed refusal is not in the plan"
    out = [r for r in out if not {r["id"], r["v22_from"] if r.get("v22_kind") == "reread" else r["id"]} & gone]
    for b in batches(reads):
        no = {i for e, v in state(b, reads)[0] if v.startswith("BAD") for i in e["rows"]}
        out += [r for r in _json(os.path.join(R.OUT, "batch_%02d.json" % b))["rows"] if r["id"] not in no]
    left = {r["v22_rewrites"] for r in out if "v22_rewrites" in r}           # the v21 row with the old reply
    out = [r for r in out if r["id"] not in left or r.get("v22_rewrites") == r["id"]]      # a rewritten row may keep its id
    assert len({r["id"] for r in out}) == len(out), "a row id repeats"
    return out if before_sealed else without_sealed(out, {**_json(SEALED_OUT)["questions"], **_json(DEV_OUT)["questions"]})


def without_sealed(rows, hashes):
    """the rows that carry none of these questions, and no half of a pair that lost its other half."""
    import v21_reserve_fit as V
    gone = {r["id"] for r in rows if V.qsha(V.norm(r["question"])) in hashes}
    pairs = {r["pair_id"] for r in rows if r["id"] in gone and r.get("pair_id")}
    return [r for r in rows if r["id"] not in gone and r.get("pair_id") not in pairs]


def shapes_report():
    import tempfile
    import shape_check as C
    rows = planned_rows()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "planned.jsonl")
        with io.open(p, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        rep = C.check(_json(os.path.join(HERE, "shape_specs", "dev_v22.json")), C.training_shapes(p))
    return dict(rep, planned_rows=len(rows))


def freeze_blockers(reads=READS):
    import v22_verdicts as V
    import v22_index_final as FI
    out = V.freeze_blockers(reads)
    out += ["the final index: " + x for x in [FI.vectors_problem()] if x]
    with io.open(os.path.join(reads, "osha_back_to_v21.md"), encoding="utf-8") as f:
        open_ = len(re.findall(r"(?m)^VERDICT:[ \t]*$", f.read()))
    out += ["osha_back_to_v21.md: %d rows wait for the advisor" % open_] if open_ else []
    for b in batches(reads):
        rows, signed = state(b, reads)
        if any(not re.match(r"ok\b|BAD: \S", v) for _e, v in rows):
            out.append("batch_%02d: not read" % b)
        elif not signed.startswith("founder"):
            out.append("batch_%02d: not signed" % b)
    return out + ["shape check: %s %s" % (f["flag"], f["shape"]) for f in shapes_report()["flags"]]


def main(argv):
    for p in (R.REPO, os.path.join(R.REPO, "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    from v21_g0 import require_g0
    require_g0()
    from dev_isolation import forbid_dev
    forbid_dev()
    if "--shapes" in argv or "--blockers" in argv:
        if "--blockers" in argv:
            left = freeze_blockers()
            print("\n".join(left) or "no blocker")
        else:
            rep = shapes_report()
            left = rep["flags"]
            print("planned rows %d, flags %d" % (rep["planned_rows"], len(left)), *(json.dumps(f) for f in left), sep="\n")
        return 1 if left else 0
    got = outputs()
    if "--check" in argv:
        bad = [os.path.relpath(p, R.REPO) for p, t in got.items() if not os.path.exists(p) or io.open(p, encoding="utf-8").read() != t]
        print("OK: the extra batches are current" if not bad else "STALE: " + ", ".join(bad))
        return 1 if bad else 0
    for p, t in got.items():
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    n = collections.Counter(len(r["facts"]) for p, t in got.items() if p.endswith(".json") and "batch_" in p for r in json.loads(t)["rows"] if r["v22_kind"] == "two_part")
    print("wrote", len(got), "files | two-part rows by facts shown", dict(n))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
