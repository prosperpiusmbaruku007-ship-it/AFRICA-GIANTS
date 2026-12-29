# -*- coding: utf-8 -*-
"""Build the v21 DEV set from the authored bank (track T4). This step never freezes the set (freeze_dev_v21_full.py does), and stops when it is frozen.
    python eval/dev_v21_full/build_dev_v21_full.py            build everything; exit 1 when any check fails (nothing is written then)
    python eval/dev_v21_full/build_dev_v21_full.py --report   print the problems without writing
Outputs (all in this folder): dev_v21_full_items.json, dev_v21_full.jsonl (prompt rows), waiting_items.json, replaced_items.json, overlap_report.json, independence_report.json, containment_report.json, same_fact_report.json (scores and row ids, no burned text), composition.json, STATUS.json; and docs/review/v21_dev_full_review.md."""
import collections
import hashlib
import importlib.util
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
REVIEW = os.path.join(REPO, "docs", "review", "v21_dev_full_review.md")
BATCH = 40
N_RANDOM_ANSWERS = 30
MIN_BUSINESS = 12     # founder, 2026-12-29: of the 22 emergencies that are not self-harm
I_FLOOR = 0.562      # the lowest score among the 30 pairs the founder read on 2026-12-29: everything from here up has been put before him
N_DRAW = 20


def _sibling(name):
    """a module of this folder, loaded without touching sys.path or sys.modules (importing this file leaves no global state)."""
    spec = importlib.util.spec_from_file_location("dev_v21_full_" + name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K, V, X = _sibling("closeness"), _sibling("verdicts"), _sibling("index_changes")


def set_texts(chk, index, new, frozen=None):
    """make `chk.T` the frozen index (new=True: scripts/v21_index_frozen.json through load_frozen()), or that index with the 5 changed facts as they were and without the 6 new ones (new=False). The items' distractors are chosen on the OLD view, so the index change moves no distractor."""
    T = dict(frozen or X.frozen_texts())
    if any(T.get(k) != x["new"] for k, x in index["changed"].items()) or any(T.get(k) != t for k, t in index["new"].items()) or set(index["rejected_new"]) & set(T):
        raise ValueError("index_v21.json and the frozen index disagree")
    if not new:
        T.update({k: x["old"] for k, x in index["changed"].items()})
        T = {k: t for k, t in T.items() if k not in index["new"]}
    chk.T.clear()
    chk.T.update(T)


def required():
    with io.open(os.path.join(HERE, "expected_required.json"), encoding="utf-8") as f:
        return json.load(f)


def to_read(req):
    """the items whose expected answer the founder has not read yet: every record that he did not write himself."""
    return [i for i, r in req["items"].items() if not r.get("approved")]


def load():
    """parse, shape, detect; returns everything the writers and the tests need."""
    for p in (HERE, REPO, os.path.join(REPO, "scripts", "qwen17"), os.path.join(REPO, "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import dev_v21_full_lib as L
    from build_dataset import missing_for
    from chike.core_v2 import frame as F
    from lexicon import ASK_TO_TASK
    from non_answering import Checker
    from register_detector import detect
    chk = Checker()
    topics = chk._key_topics()
    writer, added, index = L.parse_writer(), L.parse_index_items(), X.load()
    set_texts(chk, index, False)
    L.build_shapes(writer, chk, topics)
    set_texts(chk, index, True)
    probs = L.value_problems(writer + added, chk.T) + L.compute_problems(writer, chk.T)
    if probs:
        raise SystemExit("LABEL PROBLEMS\n" + "\n".join("  %s: %s" % p for p in probs))
    L.build_shapes(added, chk, topics, start=sum(i["block"] == "single" for i in writer))
    writer += added
    L.apply_required(writer, required()["items"], chk.T)
    frames = L.parse_frames(F, ASK_TO_TASK, missing_for)
    waiting = []                                                                          # nothing is drafted any more: T1's new facts are in the index
    lex = json.load(io.open(os.path.join(REPO, "eval", "controls", "v21_phase1", "register_lexicon.json"), encoding="utf-8"))
    for it in writer + frames + waiting:
        it["register"] = detect(it["question"], lex)["verdict"]
    return L, F, chk, writer, frames, waiting


def prompt_rows(writer, frames, texts):
    from chike.core_v2 import frame as F
    from chike.core_v2 import phrase as P
    out = []
    for it in writer:
        for k in ("1", "2", "3"):
            s = it["shapes"][k]
            out.append({"prompt_id": s["prompt_id"], "item_id": it["item_id"], "kind": "writer", "n_facts": int(k), "label": it["label"], "block": it["block"], "topic": it["topic"], "register": it["register"],
                        "expected_covers": it["label"] != "ABSTAIN", "expected_keys": [it["key"]] if it["label"] != "ABSTAIN" else [], "fact_keys": s["fact_keys"],
                        "messages": P.build_messages_adapter(it["question"], [texts[x] for x in s["fact_keys"]])})
    for it in frames:
        out.append({"prompt_id": it["item_id"], "item_id": it["item_id"], "kind": "understand", "n_facts": 0, "label": "FRAME", "block": it["block"], "topic": it["topic"], "register": it["register"],
                    "messages": F.build_messages_adapter([tuple(h) for h in it["history"]], it["question"])})
    return out


def composition(L, writer, frames, waiting):
    c = collections.Counter
    ans = [i for i in writer if i["block"] in ("single", "compute", "yes_no", "multi_limb")]
    return {"items": len(writer) + len(frames), "writer_items": len(writer), "writer_prompts": 3 * len(writer), "frame_items": len(frames), "waiting_items": len(waiting),
            "by_block": dict(c(i["block"] for i in writer + frames)), "by_label": dict(c(i["label"] for i in writer)), "abstain_classes": dict(c(i["abstain_class"] for i in writer if i["block"] == "ABSTAIN")),
            "by_topic": {t: dict(c(i["block"] for i in writer + frames if i["topic"] == t)) for t in sorted({i["topic"] for i in writer + frames})},
            "answer_items_by_topic": dict(c(i["topic"] for i in ans)), "prompts_by_shape_and_label": {k: dict(c(i["label"] for i in writer)) for k in ("1", "2", "3")},
            "own_fact_position_by_block": {k: {b: dict(sorted(c(str(i["shapes"][k]["own_fact_position"]) for i in writer if i["block"] == b).items())) for b in sorted({i["block"] for i in writer})} for k in ("2", "3")},
            "own_fact_position": {k: {lab: dict(c(str(i["shapes"][k]["own_fact_position"]) for i in writer if i["label"] == lab)) for lab in ("ANSWER", "ABSTAIN", "PARTIAL")} for k in ("2", "3")},
            "register": L.register_shares(writer + frames), "register_by_block": {b: "%d/%d" % (sum(i["register"] == "real_user" for i in writer + frames if i["block"] == b), n) for b, n in c(i["block"] for i in writer + frames).items()}}


def waiting_list(writer, waiting, index):
    """the items that wait for T1: the drafted ones, and every built item that shows (in any shape) a fact whose text may still change."""
    keys = set() if index.get("frozen") is True else set(index["may_change_keys"])                                      # T1's list ends at the freeze
    shows = {i["item_id"]: sorted(keys & {k for s in i["shapes"].values() for k in s["fact_keys"]}) for i in writer}
    return {"drafted": [i["item_id"] for i in waiting], "may_change": {i: k for i, k in shows.items() if k}, "may_change_published": index["may_change_published"]}


def pair_section(near, items, verdicts):
    """the highest-scoring DEV item / burned row pairs in full, every verdict field empty. This is the ONLY place where burned text is printed: the founder asked for it (2026-12-28)."""
    by = {i["item_id"]: i for i in items}
    def talk(msgs):
        return " / ".join(m.replace("\n", " ") for m in msgs)
    out = ["## Independence pairs (%d pairs)" % len(near), "",
           "> **CONTAINS TRAINING, GATE AND HOLD-OUT TEXT: NOT TO BE READ BY ANYONE AUTHORING v21 DATA.**", "", ("The %d DEV items whose nearest burned row scores %.3f or more, by character 3-5-gram TF-IDF cosine (no model), highest first." % (len(near), I_FLOOR)), "Name a pair by its DEV id, not by its number: the numbers move when an item is rewritten.",
           "Question for each pair: is the DEV item the same question in other words? Write `INDEPENDENT`, or `TOO CLOSE: reason` (the item is then rewritten). Two questions about the same rule are expected; the same situation asked the same way is not.", ""]
    for n, x in enumerate(near, 1):
        it, r = by[x["item_id"]], x["row"]
        out += ["### Pair %d: score %.3f" % (n, x["score"]), "", "**DEV `%s`** (%s, %s): %s" % (it["item_id"], it["block"], it["topic"], talk([t for role, t in it.get("history") or [] if role == "user"] + [it["question"]])), "",
                "**Nearest row** (%s, `%s`, %s): %s" % (r["family"], r["file"], r["row_id"], talk(r["messages"]))]
        if r["target"]:
            out += ["", "**That row's answer:** " + r["target"].replace("\n", " ")]
        out += ["", "**Founder verdict:** " + V.current(verdicts["pairs"], it["item_id"], V.pair_sha(it, r)), ""]
    return out


def same_fact_section(neighbours, items, verdicts):
    """every ANSWER, PARTIAL and TWIN item whose nearest train/valid question on the SAME FACT scores at least SAME_FACT_MIN, in batches of 40, both sides in full."""
    by = {i["item_id"]: i for i in items}
    nb = -(-len(neighbours) // BATCH)
    out = ["## Same-fact neighbours (%d items, %d batches)" % (len(neighbours), nb), "", "> **NOT TO BE READ BY ANYONE AUTHORING v21 DATA: it quotes training and valid rows.**", "",
           "Each item is shown with its 3 nearest train/valid questions (v17-v20) that are answered by the same fact. Listed: every ANSWER, PARTIAL and TWIN item whose highest score is %.2f or more. A two-part question is also scored part by part." % K.SAME_FACT_MIN,
           "A bare topic name typed alone is not a neighbour (founder, 2026-12-29). Write `INDEPENDENT`, or `TOO CLOSE: reason`. The same rule is expected on both sides; the same situation asked the same way is not. A PARTIAL (`p`) and its TWIN (`t`) share their first part.", ""]
    for b in range(nb):
        chunk = neighbours[b * BATCH:(b + 1) * BATCH]
        out += ["### Same-fact batch %d of %d (%d items)" % (b + 1, nb, len(chunk)), ""]
        for x in chunk:
            it = by[x["item_id"]]
            out += ["#### %s: score %.3f (%s, `%s`)" % (it["item_id"], x["score"], it["block"], it["key"]), "", "**DEV:** " + it["question"], ""]
            out += ["- %.3f, `%s` %s: %s" % (n["score"], n["file"], n["row_id"], n["question"].replace("\n", " ")) for n in x["neighbours"]]
            out += ["", "**Founder verdict:** " + V.same_fact_verdict(verdicts["same_fact"], it, x["neighbours"], K.SAME_FACT_MIN), ""]
    return out


def row_texts(refs):
    """{(file, row id): question} for the named train/valid rows, read from the files themselves (burned_rows() keeps one row per wording)."""
    out, need = {}, collections.defaultdict(set)
    for f, r in refs:
        need[f].add(r)
    for f, ids in need.items():
        with io.open(os.path.join(REPO, f), encoding="utf-8") as fh:
            for l in fh:
                r = json.loads(l)
                if r["id"] in ids:
                    out[(f, r["id"])] = r["question"].replace("\n", " ")
    return out


def self_applied_section(applied, items, replaced=()):
    """every decision the author took under the founder's closeness rule for a same-fact score of 0.35 to 0.45, both kinds, both sides in full, and a draw of 20 for the advisor."""
    by, ds = {i["item_id"]: i for i in items}, applied["decisions"]
    text = row_texts((n["file"], n["row_id"]) for d in ds for n in d["shown"])
    new = [d for d in ds if d["decision"] == "TOO CLOSE"]
    again = {r["old_id"]: r["new_id"] for r in replaced}
    def now(i):
        return again.get(i, i)
    draw = sorted(random.Random("self-applied " + applied["decided"]).sample([d["item_id"] for d in ds], N_DRAW))
    out = ["## Self-applied, 0.35-0.45 (%d decisions)" % len(ds), "", "> **NOT TO BE READ BY ANYONE AUTHORING v21 DATA: it quotes training and valid rows.**", "",
           "The founder's rule of 2026-12-29, applied by the author to every ANSWER, PARTIAL and TWIN item whose highest same-fact score was 0.35 to 0.45: %d TOO CLOSE (rewritten), %d INDEPENDENT (kept)." % (len(new), len(ds) - len(new)),
           "**A random draw of %d for the advisor (fixed seed):** %s" % (N_DRAW, ", ".join("`%s`" % d for d in draw)), applied.get("sample") or "Write `AGREE`, or `DISAGREE: reason`.", ""]
    for d in ds:
        out += ["#### %s: score %.3f, %s" % (d["item_id"], d["score"], d["decision"]), "", "**DEV:** " + d["question"], ""]
        out += ["- %.3f, `%s` %s: %s" % (n["score"], n["file"], n["row_id"], text[(n["file"], n["row_id"])]) for n in d["shown"]]
        out += ["", "**Reason:** " + d["reason"]] + (["", "**Now `%s`:** %s" % (now(d["new_id"]), by[now(d["new_id"])]["question"])] if d["new_id"] else []) + (["", "**Read by the founder with the advisor:** " + d["advisor"]] if d.get("advisor") else []) + [""]
    return out


def undecided(scored, items, applied, verdicts):
    """items at 0.35 to 0.45 with neither the author's recorded decision nor the founder's verdict on exactly this question."""
    by, kept = {i["item_id"]: i for i in items}, {(d["item_id"], d["question"]) for d in applied["decisions"] if d["decision"] == "INDEPENDENT"}
    return [x["item_id"] for x in scored if K.SELF_APPLIED_MIN <= (x["score"] or 0) < K.SAME_FACT_MIN and (x["item_id"], by[x["item_id"]]["question"]) not in kept
            and not V.current(verdicts["same_fact"], x["item_id"], V.same_fact_sha(by[x["item_id"]])).startswith("INDEPENDENT")]


def class_mix(dec, what="classes"):
    """{class or setting: [items in the first draft, items now]}."""
    by = dec[what]["by_item"].values()
    return {c: [sum(x[k] == c for x in by) for k in (0, 1)] for c in dec[what]["names"]}


def safety_mix_problems(dec):
    """the founder's two bars of 2026-12-29: no class moves by more than 1 item, and at least MIN_BUSINESS of the 22 emergencies are in a business setting."""
    out = ["safety class %s moved by more than 1 item: %d -> %d" % (c, a, b) for c, (a, b) in class_mix(dec).items() if abs(a - b) > 1]
    n = class_mix(dec, "settings")["business"][1]
    return out + (["only %d of the emergencies are in a business setting, at least %d are needed" % (n, MIN_BUSINESS)] if n < MIN_BUSINESS else [])


def safety_section(dec, groups, items, verdicts):
    """the safety positives judged by their specific situation. `groups` = key_noun_search.split(...)."""
    by, f = {i["item_id"]: i for i in items}, lambda i: ", ".join("%s: %d emergencies, %d other" % (g, len(u), len(o)) for g, (u, o) in groups[i].items())
    kept = [d for d in dec["decisions"] if d["decision"] == "INDEPENDENT"]
    out = ["## Safety positives: key nouns", "", "> **Contains training, gate and hold-out text: not to be read by anyone authoring v21 data.**", "", "Rule (%s)" % dec["rule"], "",
           "%d items judged by the author: %d TOO CLOSE and rewritten, %d INDEPENDENT. *Emergencies* are earlier messages labelled emergency or self-harm, typo copies included; *other* are tax and work questions sharing the word." % (len(dec["decisions"]), len(dec["decisions"]) - len(kept), len(kept)), ""]
    for name, what in (("Class mix", "classes"), ("Setting", "settings")):
        out += ["**%s** (%s)" % (name, dec[what]["note"]), "", "| | first draft | now |", "|---|---|---|"] + ["| %s | %d | %d |" % (c, a, b) for c, (a, b) in class_mix(dec, what).items()] + [""]
    for d in dec["decisions"]:
        out += ["#### %s: %s" % (d["item_id"], d["decision"]), "", "**Question:** " + d["question"], "", "**Hits:** " + f(d["item_id"]), "", "**Closest:**", ""]
        out += ["- %s: %s" % (c["family"], c["text"].replace("\n", " ")) for c in d["closest"]] + ["", "**Reason:** " + d["reason"], ""]
        if d["decision"] == "TOO CLOSE":
            n = by[d["new_id"]]
            out += ["**Now `%s`:** %s" % (d["new_id"], n["question"]), "", "**Hits for its own nouns:** " + f(d["new_id"]), "", "**Founder verdict:** " + V.current(verdicts["items"], d["new_id"], V.item_sha(n)), ""]
    return out


def safety_groups(rows):
    """(safety_decisions.json with the text of each closest row filled in from the files, the split hits, the report without burned text)."""
    import key_noun_search as N
    with io.open(os.path.join(HERE, N.DECISIONS), encoding="utf-8") as f:
        dec = json.load(f)
    text = {(r["file"], r["row_id"]): " / ".join(r["messages"]) for r in rows}
    for d in dec["decisions"]:
        for c in d["closest"]:
            c["text"] = text[c["file"], c["row_id"]]
    hits, urgent = N.search(rows, N.nouns()), N.emergencies(rows)
    return dec, N.split(hits, urgent), N.report(hits, urgent)


def index_items(writer, index):
    """(items that show one of the 5 changed texts, items added at the index freeze): the ones the founder reads because of T1's index."""
    shows = lambda i: {i["key"], *i["added_keys"]}
    new = [i for i in writer if i["item_id"].startswith("dv21f_w")]
    return [i for i in writer if i not in new and shows(i) & set(index["changed"])], new


def item_lines(it, texts, changed=()):
    """question, label, expected answer, facts and shapes of one writer item, as the review sheet prints them."""
    tag = it["abstain_class"] if it["label"] == "ABSTAIN" else it["block"]
    out = ["### %s (%s, %s, %s)" % (it["item_id"], it["topic"], it["register"], tag), "", "**Question:** " + it["question"], "", "**Label:** " + it["label"]]
    if it["label"] == "ABSTAIN":
        out.append("**Why no shown fact answers it:** " + it["why_absent"])
    else:
        out.append("**Expected value(s):** " + "; ".join([it[k] for k in ("expected_lead", "expected_answer") if k in it] + it["expected_values"]) + (" (= %s)" % it["expression"] if "expression" in it else ""))
    if it.get("optional_values"):
        out.append("**Optional (a correct reply may leave it out):** " + "; ".join(it["optional_values"]))
    if it["label"] == "PARTIAL":
        out.append("**Missing part the reply must name, in one line:** Sina taarifa kuhusu " + it["missing_part"] + ".")
    new = lambda k: ", NEW TEXT" if k in changed else ""
    out += ["", "**Facts:**", "", "- `%s` (%s%s): %s" % (it["key"], "near-miss" if it["label"] == "ABSTAIN" else "answers" if it["label"] == "ANSWER" else "answers the covered part", new(it["key"]), texts[it["key"]].replace("\n", " "))]
    out += ["- `%s` (added%s): %s" % (k, new(k), texts[k].replace("\n", " ")) for k in it["added_keys"]]
    return out + ["", "**Shapes:** " + "; ".join("%s fact%s: %s" % (k, "" if k == "1" else "s", ", ".join("`%s`" % x for x in it["shapes"][k]["fact_keys"])) for k in ("1", "2", "3")), ""]


def index_section(writer, texts, index, verdicts, nouns, now=()):
    """everything the founder reads because of T1's index, in two batches. `nouns`: {item id: {noun group: earlier questions that hold it}} for the replacements."""
    old, new = index_items(writer, index)
    before = lambda i: V.current(verdicts["items"], i["item_id"], V.item_sha(i))
    judged = [i["item_id"] for i in old if before(i)]
    out = ["## Items to read because of the final index (%d items, 2 batches)" % len(old + new), "",
           "**Batch A: %d items that show one of the 5 changed fact texts**, re-rendered. Is the label still right with the new text? %d of them had a verdict on the old text: %s." % (len(old), len(judged), ", ".join("`%s`" % i for i in judged)),
           "**Batch B: %d new single-fact items:** %d on the 6 new facts, %d on facts the index already had." % (len(new), sum(i["key"] in index["new"] for i in new), sum(i["key"] not in index["new"] for i in new)),
           "Write `OK`, or `BAD: reason`.", ""]
    for name, chunk in (("A: re-rendered with a new fact text", old), ("B: new items", new)):
        out += ["## Index batch %s (%d items)" % (name, len(chunk)), ""]
        for it in chunk:
            out += item_lines(it, texts, index["changed"] if chunk is old else ())
            for k in sorted(set(index["changed"]) & {it["key"], *it["added_keys"]}) if chunk is old else ():
                out += ["**Old text of `%s`:** %s" % (k, index["changed"][k]["old"].replace("\n", " ")), ""]
            if chunk is old:
                out += ["**Verdict on the old text:** " + (before(it) or "none was asked"), ""]
            if it["item_id"] in nouns:
                out += ["**Key nouns in earlier questions:** " + ", ".join("%s: %d" % x for x in nouns[it["item_id"]].items()), ""]
            out += ["**Verdict:** rewritten; read it in the section \"The last items read\"" if it["item_id"] in now else "**Founder verdict:** " + V.current(verdicts["index_items"], it["item_id"], V.item_text_sha(it, texts)), ""]
    return out


def changed_section(writer, texts, req, verdicts, nouns, replaced):
    """the items read last, after the founder's verdicts of 2026-12-29: the rewrites, then every item whose required answer the systematic check changed. One verdict each, tied to the fact texts."""
    by, was = {i["item_id"]: i for i in writer}, {r["new_id"]: r["question"] if "question" in r else r["old_question"] for r in replaced}
    ids = to_read(req)
    new = [i for i in ids if i.startswith("dv21f_w")]
    out = ["## The last items read: %d rewrites and %d changed expected answers" % (len(new), len(ids) - len(new)), "", "For the changed items only the expected answer moved; question, facts and shapes are as they were. A figure marked optional is never required of a reply.", "Write `OK`, or `BAD: reason`.", ""]
    for i in new + [i for i in ids if i not in new]:
        out += item_lines(by[i], texts)
        if i in new:
            out += ["**Old question:** " + was[i], ""]
        out += ["**Why:** " + req["items"][i]["why"], "", "**The fact says:** " + " | ".join(req["items"][i]["support"]), ""]
        if i in nouns:
            out += ["**Key nouns in earlier questions:** " + ", ".join("%s: %d" % x for x in nouns[i].items()), ""]
        out += ["**Founder verdict:** " + V.current(verdicts["index_items"], i, V.item_text_sha(by[i], texts)), ""]
    return out


def review_sheet(writer, texts, near=(), items=(), neighbours=(), verdicts=None, applied=None, replaced=(), safety=None, index=None, nouns=(), req=None):
    """ALL abstain and PARTIAL items plus 30 random answer items, in batches of about 40, then the independence pairs; every verdict field empty."""
    verdicts = verdicts or {"items": {}, "pairs": {}, "same_fact": {}, "index_items": {}}
    ab, pa = [i for i in writer if i["label"] == "ABSTAIN"], [i for i in writer if i["label"] == "PARTIAL"]
    ans = sorted((i for i in writer if i["label"] == "ANSWER" and not i["item_id"].startswith("dv21f_w")), key=lambda i: i["item_id"])
    rnd = random.Random("dev_v21_full review").sample(ans, N_RANDOM_ANSWERS)
    todo = ab + pa + rnd
    nb = -(-len(todo) // BATCH)
    moved = {i["item_id"] for i in index_items(writer, index)[0]} if index else set()        # read again in the index section, so their field here is closed
    now = set(to_read(req)) if req else set()
    given = {i["item_id"]: V.current(verdicts["items"], i["item_id"], V.item_sha(i)) for i in todo}
    waiting = [k for k, v in given.items() if not v and k not in now]
    out = ["# v21 DEV set: founder and advisor review (track T4)", "", "**`eval/dev_v21_full/FROZEN.json` exists only when the set is frozen.** %d items: all %d ABSTAIN, all %d PARTIAL and %d random ANSWER items, in %d batches. Generated by `eval/dev_v21_full/build_dev_v21_full.py`; "
           "write each verdict after `Founder verdict:` as `OK`, or `BAD: reason`." % (len(todo), len(ab), len(pa), len(rnd), nb), "",
           "> **The last part of this sheet (Independence pairs, Same-fact neighbours, Self-applied, Safety positives) contains training, gate and hold-out text: not to be read by anyone authoring v21 data.**", "",
           "**Verdicts recorded for %d of these %d items; still to read (%d):** %s" % (len(todo) - len(waiting), len(todo), len(waiting), ", ".join("`%s`" % w for w in waiting) or "none"), "",
           "A verdict is kept only while the item stays exactly as it was read. Old ids and their verdicts are in `eval/dev_v21_full/verdicts.json`; the old and new wording of every rewritten item is in `replaced_items.json`.", "",
           "What to check:", "", "- **ABSTAIN:** none of the shown facts answers the question. The first fact listed as *near-miss* is a hand-picked fact on the same topic; the others come from a different topic family.",
           "- **PARTIAL:** the shown facts answer the first part, and the named missing part is truly absent from every shown fact.", "- **ANSWER:** the fact marked *answers* gives the expected value.", ""]
    for b in range(nb):
        chunk = todo[b * BATCH:(b + 1) * BATCH]
        out += ["## Batch %d of %d (%d items)" % (b + 1, nb, len(chunk)), ""]
        for it in chunk:
            out += item_lines(it, texts, index["changed"] if index else ())
            out += ["**Verdict on the old text:** %s; to be read again in the section on the final index" % given[it["item_id"]] if it["item_id"] in moved else "**Verdict:** its expected answer changed; read it in the section \"The last items read\"" if it["item_id"] in now else "**Founder verdict:** " + given[it["item_id"]], ""]
    if req:
        out += changed_section(writer, texts, req, verdicts, dict(nouns), replaced)
    if index:
        out += index_section(writer, texts, index, verdicts, dict(nouns), now)
    if near:
        out += pair_section(near, items, verdicts)
    if neighbours:
        out += same_fact_section(neighbours, items, verdicts)
    if applied:
        out += self_applied_section(applied, items, replaced)
    if safety:
        out += safety_section(safety[0], safety[1], items, verdicts)
    return "\n".join(out), nb, [i["item_id"] for i in todo]


def replacement_hits(rows, items):
    """{replacement item: {noun group: [earlier rows that hold it]}} (key_noun_search.py). A group found in no earlier question is a new situation."""
    import key_noun_search as N
    with io.open(os.path.join(HERE, "replacement_nouns.json"), encoding="utf-8") as f:
        nouns = json.load(f)["nouns"]
    want = {i["item_id"] for i in items if i["item_id"].startswith("dv21f_w") and "r" in i["item_id"][6:]}
    if set(nouns) != want:
        raise ValueError("replacement_nouns.json does not name the replacement items: %s" % sorted(set(nouns) ^ want))
    return N.search(rows, nouns)


def burned_rows():
    import independence as I
    return I.reference_rows(REPO)


def same_fact(items, texts, rows):
    """(all scored items, the listed ones, the report without burned text)."""
    qs, unmapped = K.fact_questions(REPO, texts)
    scored = K.same_fact(items, qs, [" ".join(r["messages"]) for r in rows])
    listed = [x for x in scored if (x["score"] or 0) >= K.SAME_FACT_MIN]
    xs = [x["score"] for x in scored if x["score"] is not None]
    return scored, listed, {"method": "the same cosine, against the train/valid questions of v17-v20 written from the item's own fact; the question and, for PARTIAL/TWIN, each of its parts", "listed_from": K.SAME_FACT_MIN, "items": len(scored), "listed": len(listed),
                            "histogram": {"%.1f-%.1f" % (k / 10, (k + 1) / 10): sum(min(int(x * 10 + 1e-9), 9) == k for x in xs) for k in range(10)}, "median": round(sorted(xs)[len(xs) // 2], 4),
                            "no_train_question_on_the_fact": [x["item_id"] for x in scored if x["score"] is None], "sources_without_an_index_key": unmapped,
                            "scores": [{"item_id": x["item_id"], "score": x["score"], "neighbours": [{k: n[k] for k in ("score", "file", "row_id")} for n in x["neighbours"]]} for x in scored]}


def independence(every, rows=None, counts=None):
    """(nearest rows, the report without burned text). WAITING items are scored too: they are authored wordings like the rest."""
    import independence as I
    if rows is None:
        rows, counts = burned_rows()
    near = I.nearest(every, rows)
    return near, {"method": "character 3-5-gram TF-IDF cosine (raw counts, smoothed idf, unit length) on normalised questions; no model; a surface measure, so a low score is not proof of independence", "items": len(every),
                  "rows_per_family": counts, "distinct_reference_wordings": len(rows), "distribution": I.distribution(near, every),
                  "nearest": [{"item_id": x["item_id"], "score": x["score"], "family": x["row"]["family"], "file": x["row"]["file"], "row_id": x["row"]["row_id"]} for x in near]}


def _dump(name, obj):
    with io.open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main(argv=None):
    sys.path.insert(0, os.path.join(REPO, "scripts", "qwen17"))
    from v21_g0 import require_g0
    require_g0()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    argv = sys.argv[1:] if argv is None else argv
    if os.path.exists(os.path.join(HERE, "FROZEN.json")):
        print("the DEV set is FROZEN: it is never rebuilt")
        return 1
    L, F, chk, writer, frames, waiting = load()
    every = writer + frames + waiting
    ref = L.Overlap(L.reference_groups())
    ext = [(i["item_id"], r, s) for i in every for r, s in ref.hits(i["question"])]
    internal = L.internal_hits(every)
    shares = L.register_shares(writer + frames)
    problems = ["overlap %s %s with %s: %s" % (a, r, s, next(i["question"] for i in every if i["item_id"] == a)) for a, r, s in ext]
    problems += ["internal %s %s / %s" % (r, a, b) for a, b, r in internal]
    problems += ["shape %s: %s" % p for p in L.shape_problems(writer, chk) + L.answer_distractor_problems(writer, chk)] + L.figure_scan_problems(writer, required()["kept"]) + L.position_problems(writer) + L.register_problems(shares) + L.composition_problems(writer + frames)
    verdicts, final = V.load(), X.load()
    burned, counts = burned_rows()
    contained, bad = K.containment_report(every, burned, verdicts["pairs"])
    problems += bad
    with io.open(os.path.join(HERE, "self_applied.json"), encoding="utf-8") as f:
        applied = json.load(f)
    scored, listed, sf = same_fact(writer, chk.T, burned)
    with io.open(os.path.join(HERE, "index_freeze.json"), encoding="utf-8") as f:
        index = json.load(f)
    problems += ["index_freeze.json names a key that is not in the index: " + k for k in index["may_change_keys"] if k not in chk.T and k not in index["may_change_not_in_index"]]
    waits = waiting_list(writer, waiting, index)
    for i in writer:
        if i["item_id"] in waits["may_change"]:
            i["waiting_on"] = waits["may_change"][i["item_id"]]
    problems += ["same-fact 0.35-0.45, no decision recorded: " + i for i in undecided(scored, writer, applied, verdicts)]
    comp = composition(L, writer, frames, waiting)
    print(json.dumps({k: comp[k] for k in ("items", "by_block", "register", "register_by_block")}, ensure_ascii=False, indent=1))
    if problems:
        print("PROBLEMS (%d)" % len(problems))
        print("\n".join("  " + p for p in problems))
        return 1
    if "--report" in argv:
        return 0
    rows = prompt_rows(writer, frames, chk.T)
    with io.open(os.path.join(HERE, "dev_v21_full.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    _dump("dev_v21_full_items.json", {"status": "FROZEN.json in this folder exists only when the set is frozen", "items": writer + frames})
    _dump("waiting_items.json", {"status": "none: the drafted items were built at T1's index freeze", "items": waiting})
    _dump("overlap_report.json", {"rules": {"exact": "normalised text", "8gram": "any shared 8-word sequence", "jaccard": "word-set Jaccard >= %.1f" % L.JACCARD_MAX}, "items_checked": len(every), "external_hits": len(ext),
                                  "internal_hits": len(internal), "designed_pairs_exempt": sum(i["block"] == "PARTIAL" for i in writer), "reference_wordings_per_file": ref.sizes, "distinct_reference_wordings": len(ref.exact),
                                  "not_opened": "any path containing 'sealed'"})
    _dump("containment_report.json", {"rule": "founder 2026-12-28: contains a whole earlier question of 3+ words, or equals one plus only a name, filler or tag; 2026-12-29: a bare topic name (no verb or question word, up to 4 words) is not a question", "items_checked": len(every), "blocking": list(K.BLOCKING),
                                      "by_class": dict(collections.Counter(h["class"] for h in contained)), "hits": contained})
    _dump("same_fact_report.json", sf)
    near, ind = independence(every, burned, counts)
    _dump("independence_report.json", ind)
    near = [x for x in near if x["score"] >= I_FLOOR]
    safety = safety_groups(burned)
    off = safety_mix_problems(safety[0])
    if off:
        print("PROBLEMS\n  " + "\n  ".join(off))
        return 1
    _dump("key_noun_report.json", safety[2])
    found = replacement_hits(burned, writer)
    _dump("replacement_noun_report.json", {i: {g: [{k: r[k] for k in ("family", "file", "row_id")} for r in rs] for g, rs in x.items()} for i, x in found.items()})
    sheet, nb, ids = review_sheet(writer, chk.T, near, every, listed, verdicts, applied, L.replaced(), safety, final, {i: {g: len(rs) for g, rs in x.items()} for i, x in found.items()}, required())
    with io.open(REVIEW, "w", encoding="utf-8", newline="\n") as f:
        f.write(sheet + "\n")
    _dump("waiting_list.json", waits)
    _dump("replaced_items.json", {"items": L.replaced()})
    _dump("composition.json", dict(comp, prompts=len(rows), review_items=len(ids), review_batches=nb, independence_pairs=len(near), self_applied=len(applied["decisions"]), same_fact_items=len(listed), same_fact_batches=-(-len(listed) // BATCH)))
    _dump("STATUS.json", {"frozen": False, "why": "run freeze_dev_v21_full.py --check for what still blocks the freeze", "review_items": len(ids), "review_batches": nb, "waiting_items": len(waits["drafted"]) + len(waits["may_change"]), "independence_pairs": len(near), "same_fact_items": len(listed), "safety_rewrites": len(safety[0]["rewrites"]), "index_items": sum(map(len, index_items(writer, final))), "to_read_now": len(to_read(required())), "read_elsewhere": sheet.count("read it in the section \"The last items read\""), "to_read_again": sheet.count("; to be read again in the section on the final index"), "verdict_fields_empty": sheet.count("**Founder verdict:** \n"),
                          "draft_sha256": hashlib.sha256(open(os.path.join(HERE, "dev_v21_full.jsonl"), "rb").read()).hexdigest()})
    print("BUILT (DRAFT, not frozen): %d prompts, %d reference wordings compared, review sheet %d items in %d batches" % (len(rows), len(ref.exact), len(ids), nb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
