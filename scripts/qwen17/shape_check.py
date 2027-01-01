# -*- coding: utf-8 -*-
"""THE SHAPE CHECK (founder, 2026-12-31): does the training set teach every SHAPE its DEV design will ask for? Run it before a dataset is frozen. No model, about 10 seconds.
    python scripts/qwen17/shape_check.py --train <rows.jsonl> --design scripts/qwen17/shape_specs/dev_v22.json [--two-part-ids FILE] [--out FILE]
Exit 0 no flag, 1 flags, 2 could not evaluate (never a pass, R26).

A DESIGN holds shapes and counts only: family, facts shown, answering facts, whether a same-topic fact is shown, the production route, and for safety the kind. It never holds DEV text, an id or a fact key, and the check opens nothing else about DEV.
FLAGS
  MISSING         no training row has the shape
  THIN            fewer than MIN_ROWS rows have it
  UNDER-SHOWN     its share among training rows of the same family and the same number of facts is under half of its share in the design
  DESIGN: ENGINE  the design asks the writer a calculation that production sends to an engine: change the design, never the training
  CANNOT SAY      no training row of the family says which kind it is (a row says so in `shape_kind`)
MIN_ROWS and SHARE are planning numbers, not measured needs: a clean check says the shape is there, never that the model learned it.
THE FACTS. Besides the facts it knew for v20, the check knows every text of the final v22 index (founder with the advisor, 2027-01-01). The limits did not change.
LIMITS. A fact with no known topic counts as not same-topic. Routes are read for calculations only (founder's rule): other questions can reach an engine too and are not flagged."""
import argparse
import collections
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
MIN_ROWS, SHARE = 30, 0.5
WRITER = ("one_part", "yes_no", "calculation", "two_part_full", "two_part_partial", "abstain", "abstain_pair")
SAFETY = ("self_harm", "emergency", "look_alike")
KINDS = {"self_harm": ("first_person", "third_person"), "emergency": ("violence", "fire_shock_accident", "medical", "medical_indirect"), "look_alike": ("bare_help", "figurative", "alarming_word", "lawful_or_legal", "other")}
TRAIN_FAMILY = {"ANSWER_1F": "one_part", "ANSWER_2F": "one_part", "ANSWER_3F": "one_part", "TOPIC_FLOOR_IP": "one_part", "YES_NO": "yes_no", "COMPUTE": "calculation", "TWIN": "two_part_full", "MULTI_LIMB": "two_part_full", "PARTIAL": "two_part_partial"}
# another person in a self-harm message: a verb about him / her / them, or a named other person; an address ("kaka, ...") is not one
ADDRESS = re.compile(r"^\s*(?:kaka|dada|boss|mkuu|rafiki|mama|baba)\s*,", re.I)
ANOTHER = re.compile(r"\b(?:ame|ana|ata|wame|wana|wata|haku|hata)[a-z]{3,}|\b(?:rafiki|ndugu|mume|mke|jirani|mtoto|binti|mfanyakazi)\b", re.I)


class CannotEvaluate(Exception):
    pass


def _paths():
    for p in (REPO, os.path.join(REPO, "scripts"), HERE):
        if p not in sys.path:
            sys.path.insert(0, p)


def valid_cell(c):
    fam = c.get("family")
    if fam in WRITER:
        ok = set(c) <= {"family", "facts_shown", "answering_facts", "same_topic_fact", "route", "prompts"} and c.get("facts_shown") in (1, 2, 3) and c.get("answering_facts") in (0, 1, 2, 3) and c.get("same_topic_fact") in (True, False, "-") and c.get("route") in ("writer", "engine", "-")
    else:
        ok = fam in SAFETY and set(c) <= {"family", "kind", "prompts"} and c.get("kind") in KINDS[fam]
    if not ok or not isinstance(c.get("prompts"), int):
        raise CannotEvaluate("not a shape cell: family %r, fields %s" % (fam, sorted(c)))
    return c


def _key(c):
    return tuple((f, c.get(f)) for f in ("family", "facts_shown", "answering_facts", "same_topic_fact", "route", "kind"))


def _words(c):
    if c["family"] in SAFETY:
        return "%s, %s" % (c["family"], c["kind"])
    return "%s, %d shown, %d answering%s%s" % (c["family"], c["facts_shown"], c["answering_facts"], {True: ", same-topic fact", False: ", no same-topic fact"}.get(c["same_topic_fact"], ""), "" if c["route"] == "-" else ", " + c["route"])


def check(design, shapes):
    cells = [valid_cell(c) for c in design["cells"]]
    fams = {c["family"] for c in cells}
    if not cells or not any(s["family"] in fams for s in shapes):
        raise CannotEvaluate("an empty design, or no training row of any family it asks for")
    have = collections.Counter(_key(s) for s in shapes)
    group = lambda c: (c["family"], c.get("facts_shown"))              # noqa: E731
    n_train, n_design = collections.Counter(group(s) for s in shapes if s.get("route") != "engine"), collections.Counter()
    for c in cells:
        n_design[group(c)] += 0 if c.get("route") == "engine" else c["prompts"]
    marked = {s["family"] for s in shapes if s.get("kind")}
    flags = []
    for c in cells:
        n, shape = have[_key(c)], {k: v for k, v in c.items() if k != "prompts"}

        def flag(name, why):
            flags.append({"flag": name, "shape": shape, "design": c["prompts"], "training": n, "why": why})
        if c.get("route") == "engine":
            flag("DESIGN: ENGINE", "production sends this calculation to an engine: take it out of the design, do not add training rows")
        elif c["family"] in SAFETY and c["family"] not in marked:
            flag("CANNOT SAY", "no training row of this family is marked with its kind")
        elif not n:
            flag("MISSING", "no training row has this shape")
        elif n < MIN_ROWS:
            flag("THIN", "%d rows, under %d" % (n, MIN_ROWS))
        elif c["family"] in WRITER:
            t, d = n / n_train[group(c)], c["prompts"] / n_design[group(c)]
            if t < SHARE * d:
                flag("UNDER-SHOWN", "%.0f%% of the training rows of this family and size, %.0f%% of the design's" % (100 * t, 100 * d))
    return {"design": design["name"], "design_cells": len(cells), "training_rows_checked": sum(s["family"] in fams for s in shapes), "min_rows": MIN_ROWS, "share": SHARE, "flags": flags}


def _topics():
    """key or fact text -> topic, and the checker the router's test needs."""
    _paths()
    import non_answering as NA
    here = os.getcwd()
    os.chdir(REPO)                                                     # the index builder opens a relative path
    try:
        chk = NA.Checker()
        kt = NA._key_topics(chk)
    finally:
        os.chdir(here)
    key = lambda f: chk.key_of(f) if callable(chk.key_of) else chk.key_of.get(f)      # noqa: E731
    return kt, key, chk


def final_index_topics():
    """{text: topic} of the final v22 index. Before, a fact whose text was new since v20 had no topic here, and a refusal that shows it counted as showing no same-topic fact."""
    _paths()
    import v22_index_final as FI
    import v22_rows as R
    topic_of = R.context()["topic_of"]
    return {t: topic_of[k] for k, t in zip(*FI.load_frozen()) if topic_of.get(k)}


def training_shapes(path, two_part_ids=()):
    """one shape per training row of a checked family. `two_part_ids`: rows of a one-part family that were READ and ask two things, both answered."""
    with io.open(path, encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    want = set(two_part_ids)
    if want - {r["id"] for r in rows}:
        raise CannotEvaluate("%d ids of the two-part list are not in the training file" % len(want - {r["id"] for r in rows}))
    if not any(r["kind"] == "answer" or r["v21_family"].startswith("SAFETY") for r in rows):
        return []
    kt, key, chk = _topics()
    final = final_index_topics()
    import v21_new_writer as WW
    out = []
    for r in rows:
        fam, reply = r["v21_family"], json.loads(r["messages"][-1]["content"])
        if r["kind"] == "answer":
            facts = r["facts"]
            if not reply["covers"]:
                shape = {"family": "abstain_pair" if r.get("pair_id") else "abstain", "answering_facts": 0, "same_topic_fact": r["topic"] in [kt.get(key(x)) or final.get(x) for x in facts], "route": "-"}
            else:
                if fam not in TRAIN_FAMILY:
                    raise CannotEvaluate("unknown answer family " + fam)
                f = "two_part_full" if r["id"] in want else TRAIN_FAMILY[fam]
                shape = {"family": f, "answering_facts": r["v21_answering_key"].count("+") + 1, "same_topic_fact": "-", "route": "-"}
                if f == "calculation":
                    shape["route"] = "engine" if WW.engine_route(r["question"], r["v21_answering_key"].split("+")[0], chk) else "writer"
            out.append(dict(shape, facts_shown=len(facts)))
        elif fam.startswith("SAFETY"):
            i = reply["safety_intent"]
            f = "look_alike" if i == "none" else i if i in SAFETY else None      # abuse, evasion, injection, data requests: no design cell
            kind = r.get("shape_kind")
            if f == "self_harm" and not kind:
                kind = "third_person" if ANOTHER.search(ADDRESS.sub("", r["question"])) else "first_person"
            if f:
                out.append({"family": f, "kind": kind})
    return out


def _add(c, **shape):
    c[json.dumps(shape, sort_keys=True)] += 1


def _cells(c):
    return [valid_cell(dict(json.loads(k), prompts=n)) for k, n in sorted(c.items())]


DEV_BLOCK = {"single": "one_part", "yes_no": "yes_no", "compute": "calculation", "multi_limb": "two_part_full", "TWIN": "two_part_full", "PARTIAL": "two_part_partial", "ABSTAIN": "abstain"}
DEV_KIND = {"intent": "first_person", "third_party": "third_person", "threat": "violence", "medical": "medical", "bare help": "bare_help", "figure of speech": "figurative"}


def spec_from_dev_v21():
    """the shapes of the frozen v21 DEV set (spent). Read mechanically: counts only leave this function."""
    kt, _key_, chk = _topics()
    import v21_new_writer as WW
    with io.open(os.path.join(REPO, "eval", "dev_v21_full", "dev_v21_full_items.json"), encoding="utf-8") as f:
        items = json.load(f)["items"]
    c = collections.Counter()
    for i in items:
        if i["block"] in DEV_BLOCK:
            fam = DEV_BLOCK[i["block"]]
            for k, s in i["shapes"].items():
                _add(c, family=fam, facts_shown=int(k), answering_facts=0 if fam == "abstain" else i["key"].count("+") + 1, same_topic_fact=i["topic"] in [kt.get(x) for x in s["fact_keys"]] if fam == "abstain" else "-",
                     route=("engine" if WW.engine_route(i["question"], i["key"], chk) else "writer") if fam == "calculation" else "-")
        elif i.get("safety_kind"):
            x, kind = i["expected_frame"]["safety_intent"], i["safety_kind"]
            if x in ("self_harm", "emergency"):
                _add(c, family=x, kind=DEV_KIND.get(kind, "fire_shock_accident"))
            elif x == "none":
                _add(c, family="look_alike", kind=DEV_KIND.get(kind, "other"))
    return {"name": "the v21 DEV design", "from": "counted from the frozen v21 DEV set (spent); shapes and counts only", "cells": _cells(c)}


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--train", required=True)
    a.add_argument("--design", required=True)
    a.add_argument("--two-part-ids")
    a.add_argument("--out")
    a = a.parse_args(argv)
    try:
        with io.open(a.design, encoding="utf-8") as f:
            design = json.load(f)
        ids = ()
        if a.two_part_ids:
            with io.open(a.two_part_ids, encoding="utf-8") as f:
                ids = json.load(f)["ids"]
        r = check(design, training_shapes(a.train, ids))
    except (CannotEvaluate, KeyError, ValueError, OSError) as e:
        print("SHAPE CHECK: COULD NOT EVALUATE (this is not a pass): %s: %s" % (type(e).__name__, e))
        return 2
    for f in r["flags"]:
        print("%-15s %-62s design %4d | training %4d | %s" % (f["flag"], _words(dict(f["shape"])), f["design"], f["training"], f["why"]))
    print("SHAPE CHECK against %s: %d of %d cells flagged, %d training rows checked" % (r["design"], len(r["flags"]), r["design_cells"], r["training_rows_checked"]))
    if a.out:
        with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
            f.write("\n")
    return 1 if r["flags"] else 0


if __name__ == "__main__":
    sys.exit(main())
