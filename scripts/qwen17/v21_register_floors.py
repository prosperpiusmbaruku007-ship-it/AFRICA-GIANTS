# -*- coding: utf-8 -*-
"""The v21 REGISTER FLOOR GATE (master plan B3 + the 4-point margin): a build whose detected real-user share is below 39% (writer), 54% (understand) or 64% (safety hard negatives) REFUSES.
WHERE it applies: every row family of the design on its own, the answer rows and the abstain rows as wholes, and every writer topic of at least 40 rows (answer and abstain rows of the topic together).
Every row must carry `v21_family` (a family of design_v21.FAMILIES) and every writer row a `topic`; an unknown or missing one refuses: a row the gate cannot place is not a row that passed. The share is counted by register_detector on the QUESTION, never from the row's own `register` field.
THE ADDRESS-WORD CAP, A MEASURING RULE (founder, 2026-12-29, point D): rows that are real-user ONLY because of an address word (kaka, bro, jamani, boss, mkuu ...: take the word out, and the detector calls the question formal) count as real-user up to 20% of
the group's real-user rows; the rest are COUNTED AS FORMAL when the floor is measured. The rows stay. `share` is the capped share, the one the floor reads; `raw_share` is the plain one. The same count is made in every group (family, whole kind, topic).
A shortfall is closed by ADDING real-user rows (P2); the report says how many. Import `require_register_floors(rows)` in every builder that writes a v21 dataset."""
import ast
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import register_detector  # noqa: E402
import design_v21 as DS  # noqa: E402
import v21_g0  # noqa: E402

LEXICON = os.path.join(REPO, "eval", "controls", "v21_phase1", "register_lexicon.json")


def is_real_user(question, lexicon):
    return register_detector.detect(question, lexicon)["verdict"] == "real_user"


NOT_ADDRESS = ("mambo", "poa", "niaje", "mchongo", "nisadie", "nisaidie bro")                  # slang of the detector that addresses nobody
_ADDRESS_WORD = re.compile(r"\b(?:" + "|".join(re.escape(w) for w in register_detector.SLANG if w not in NOT_ADDRESS) + r"|mkuu|bos)\b", re.I)
ADDRESS_CAP = 20                                            # percent of a family's real-user rows


def without_address(question):
    return re.sub(r"\s+", " ", re.sub(r"\s+(?=[,?.!])", "", _ADDRESS_WORD.sub("", question))).strip(" ,")


def address_only(question, lexicon):
    """real-user, and formal once its address words are out."""
    return bool(_ADDRESS_WORD.search(question)) and is_real_user(question, lexicon) and not is_real_user(without_address(question), lexicon)


def address_share(rows, lexicon):
    """{family: {real_user, address_only, share, counted_formal}}"""
    n, a = collections.Counter(), collections.Counter()
    for r in rows:
        if is_real_user(r["question"], lexicon):
            n[r["v21_family"]] += 1
            a[r["v21_family"]] += address_only(r["question"], lexicon)
    return {f: {"real_user": n[f], "address_only": a[f], "share": round(100.0 * a[f] / n[f], 1), "counted_formal": n[f] - capped(n[f], a[f])} for f in sorted(n)}


def capped(real, address):
    """the real-user rows that count: at most ADDRESS_CAP percent of the group's `real` rows may be real-user by an address word alone."""
    return real - max(0, address - ADDRESS_CAP * real // 100)


def need_at(floor, n):
    """the fewest real-user rows that make floor% of n (integer arithmetic: 39.0% passes, 38.99% does not)."""
    return -(-floor * n // 100)


def rows_to_add(floor, n, hits):
    """real-user rows to ADD to a group of n rows with `hits` real-user ones so that it reaches floor%."""
    return max(0, -(-(floor * n - 100 * hits) // (100 - floor)))


def groups_of(row):
    fam = row.get("v21_family")
    if fam not in DS.FAMILIES:
        raise ValueError("row %s has no known v21_family (%r)" % (row.get("id"), fam))
    kind, _, floor = DS.FAMILIES[fam]
    out = [("family:" + fam, floor)]
    if floor == "writer":
        if row.get("topic") not in DS.TOPIC_ROWS:
            raise ValueError("writer row %s has no known topic (%r)" % (row.get("id"), row.get("topic")))
        out += [("all:" + kind, floor), ("topic:" + row["topic"], floor)]
    return out


def measure(rows, lexicon):
    """-> {group: {floor, rows, raw, raw_share, real_user, share, need, short, add, applies, ok}}; `short` = rows of the group to turn real-user at the same size, `add` = real-user rows to add on top."""
    n, raw, ad, fl = collections.Counter(), collections.Counter(), collections.Counter(), {}
    for r in rows:
        ru = is_real_user(r["question"], lexicon)
        only = ru and address_only(r["question"], lexicon)
        for g, f in groups_of(r):
            n[g] += 1
            raw[g] += ru
            ad[g] += only
            fl[g] = DS.MEASURED_FLOOR[f]
    out, h = {}, {g: capped(raw[g], ad[g]) for g in n}
    for g in sorted(n):
        applies = not g.startswith("topic:") or n[g] >= DS.TOPIC_CELL_MIN
        need = need_at(fl[g], n[g])
        out[g] = {"floor": fl[g], "rows": n[g], "raw": raw[g], "raw_share": round(100.0 * raw[g] / n[g], 1), "real_user": h[g], "share": round(100.0 * h[g] / n[g], 1), "need": need, "short": max(0, need - h[g]), "add": rows_to_add(fl[g], n[g], h[g]), "applies": applies, "ok": h[g] >= need or not applies}
    return out


def problems(rows, lexicon):
    if not rows:
        return ["no rows: the register floors cannot be evaluated, and that is not a pass"]
    if not lexicon:
        return ["no register lexicon: the typo signal would be silent and the shares wrong"]
    try:
        m = measure(rows, lexicon)
    except ValueError as e:
        return [str(e)]
    return ["%s: %d of %d real-user (%.1f%%)%s, below the measured floor of %d%%; ADD %d real-user rows" % (g, x["real_user"], x["rows"], x["share"], " (%d more only by an address word, counted as formal)" % (x["raw"] - x["real_user"]) if x["raw"] > x["real_user"] else "", x["floor"], x["add"]) for g, x in m.items() if not x["ok"]]


def load_lexicon():
    with open(LEXICON, encoding="utf-8") as f:
        return json.load(f)


def require_register_floors(rows, lexicon=None):
    """stops the build (exit 1) when any floor is missed or cannot be evaluated; returns the measurement otherwise. Checks the G0 signature first: floors of an unsigned design mean nothing."""
    v21_g0.require_g0()
    lexicon = load_lexicon() if lexicon is None else lexicon
    p = problems(rows, lexicon)
    if p:
        sys.stderr.write("REFUSED: v21 register floors\n  " + "\n  ".join(p) + "\n")
        raise SystemExit(1)
    return measure(rows, lexicon)


DATASET_DIR = "qwen17_v21"                                  # the v21 dataset folder: a build step that names it writes (or reads) the dataset
NOT_BUILDERS = {                                            # named one by one: they run after the freeze, take the rows as they are and write no row into the folder. A new file is still caught
    "scripts/qwen17/v21_train_run.py": "trains on the frozen files after checking their hash",
    "scripts/qwen17/make_v21_train_cell.py": "hashes the files of a pinned commit",
    "scripts/qwen17/make_v21_stage2_sources.py": "writes the path into the classifier's source, which reads train.jsonl",
    "scripts/qwen17/make_v21_notebook.py": "the run label only",
    "scripts/qwen17/v21_sealed_rejudge.py": "the run label only",
}


def builders_without_the_gate(root=None):
    """v21 build steps that name the v21 dataset folder in a string and never CALL require_register_floors (AST: a comment or an import is not a call)."""
    root = root or REPO
    out = []
    for p in v21_g0.build_steps(root):
        if p.endswith("/v21_register_floors.py"):
            continue
        with open(os.path.join(root, p), encoding="utf-8") as f:
            nodes = list(ast.walk(ast.parse(f.read())))
        names = any(isinstance(n, ast.Constant) and isinstance(n.value, str) and DATASET_DIR in n.value for n in nodes)
        calls = any(isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "require_register_floors" for n in nodes)
        if names and not calls and p not in NOT_BUILDERS:
            out.append(p)
    return out
