# -*- coding: utf-8 -*-
"""THE ROOM OF THE ANSWER FAMILIES on the frozen index (founder, 2026-12-29, point B): how many rows each plain answer family still lacks, how many its per-fact cells can hold, and how many the receiving families can take under the same gates. Counts only; reads the committed parts.
    python scripts/qwen17/v21_family_room.py            # writes eval/controls/v21_phase1/v21_family_room_out.json
    python scripts/qwen17/v21_family_room.py --check
PLAIN FAMILIES: 6 / 4 / 2 wordings of a fact at 1 / 2 / 3 shown facts.
YES_NO: at most 6 of a fact over all shapes, AND, at one shown fact, the same-reply rule over that fact alone (6 rows with near-equal words). The replies counted are the safe ones: Ndiyo / Hapana before one sentence of the fact as it stands. A row at 2 or 3 facts has a fact set of its own, so only the cell binds. That is a LOWER bound.
COMPUTE: a fact with a figure to compute with, whose topic no engine owns (paye, sdl); 6 rows of a fact at most, the plain families' own number, though no gate sets one."""
import collections
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import build_v21_renewed as RN  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_index as IX  # noqa: E402
import v21_reserve_fit as V  # noqa: E402

OUT = os.path.join(REPO, "eval", "controls", "v21_phase1", "v21_family_room_out.json")
MONEY = re.compile(r"TZS\s*\d|\d\s*%|asilimia\s+\d", re.I)


def parts():
    out = []
    for p in sorted(glob.glob(os.path.join(REPO, "datasets", "v21_parts", "**", "*.jsonl"), recursive=True)):
        with io.open(p, encoding="utf-8") as f:
            out += [json.loads(ln) for ln in f]
    assert out, "no rows"
    return out


def sentences(fact):
    body = fact.split("? ", 1)[1] if "? " in fact else fact
    return [s.strip() for s in re.split(r"(?<=[.;])\s+(?=[A-Z])", body) if len(s.split()) >= 4]


def yes_no_room(fact, used, replies):
    """(rows YES_NO can still take for this fact at any shape, of them surely at ONE shown fact)."""
    free, groups = max(0, RN.YES_NO_PER_FACT - used), []
    for s in sentences(fact):
        w = RN.words("Ndiyo. " + s)
        if not any(V.jaccard(w, g) >= 0.8 for g in groups):
            groups.append(w)
    one = sum(max(0, V.SAME_REPLY[1] - sum(V.jaccard(g, a) >= 0.8 for a in replies)) for g in groups)
    return free, min(free, one)


def measure(rows, targets):
    T, CH = IX.load(), IX.checker()
    topics = CH._key_topics()
    fam, cell, by_fact, comp = collections.Counter(r["v21_family"] for r in rows), collections.Counter(), collections.defaultdict(list), collections.Counter()
    for r in rows:
        if r["kind"] == "understand" or not r["covers"]:
            continue
        k = r["v21_answering_key"].split("+")[0]
        if r["v21_family"] in V.WRITER_3 or r["v21_family"] == "YES_NO":
            cell[k, "Y" if r["v21_family"] == "YES_NO" else r["v21_shape"]] += 1
        comp[k] += r["v21_family"] == "COMPUTE"
        if len(r["facts"]) == 1:
            by_fact[r["facts"][0]].append(RN.words(r["answer"]))
    plain = {}
    for n, f in enumerate(V.WRITER_3, 1):
        need, free = targets[f] - fam[f], sum(max(0, V.PER_FACT[n] - cell[k, n]) for k in T)
        plain[f] = {"target": targets[f], "rows": fam[f], "to_write": need, "free_cells": free, "short": max(0, need - free)}
    yn = [yes_no_room(T[k], cell[k, "Y"], by_fact[T[k]]) for k in T]
    ck = [k for k in T if topics.get(k) not in ("paye", "sdl", None) and MONEY.search(T[k])]
    return {"facts": len(T), "plain": plain, "short_total": sum(x["short"] for x in plain.values()),
            "YES_NO": {"target": targets["YES_NO"], "rows": fam["YES_NO"], "to_write": targets["YES_NO"] - fam["YES_NO"], "room_any_shape": sum(a for a, _ in yn), "room_at_one_fact": sum(b for _, b in yn), "facts_with_room": sum(a > 0 for a, _ in yn)},
            "COMPUTE": {"target": targets["COMPUTE"], "rows": fam["COMPUTE"], "to_write": targets["COMPUTE"] - fam["COMPUTE"], "facts_with_a_figure_and_no_engine": len(ck), "room_at_6_a_fact": sum(max(0, 6 - comp[k]) for k in ck)}}


def main(argv):
    from v21_g0 import require_g0
    require_g0()
    text = json.dumps(dict({"what": "room of the answer families on the frozen index, against the SIGNED targets (scripts/qwen17/v21_family_room.py)"}, **measure(parts(), {f: v[1] for f, v in DS.SIGNED_FAMILIES.items()})), ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        with io.open(OUT, encoding="utf-8", newline="") as f:
            ok = f.read() == text
        print("OK" if ok else "STALE")
        return 0 if ok else 1
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
