# -*- coding: utf-8 -*-
"""The v21 REGISTER FLOOR GATE (master plan B3 + the 4-point margin): a build whose detected real-user share is below 39% (writer), 54% (understand) or 64% (safety hard negatives) REFUSES.
WHERE it applies: every row family of the design on its own, the answer rows and the abstain rows as wholes, and every writer topic of at least 40 rows (answer and abstain rows of the topic together).
Every row must carry `v21_family` (a family of design_v21.FAMILIES) and every writer row a `topic`; an unknown or missing one refuses: a row the gate cannot place is not a row that passed. The share is counted by register_detector on the QUESTION, never from the row's own `register` field.
A shortfall is closed by ADDING real-user rows (P2); the report says how many. Import `require_register_floors(rows)` in every builder that writes a v21 dataset."""
import ast
import collections
import json
import os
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
    """-> {group: {floor, rows, real_user, share, need, short, add, applies, ok}}; `short` = rows of the group to turn real-user at the same size, `add` = real-user rows to add on top."""
    n, h, fl = collections.Counter(), collections.Counter(), {}
    for r in rows:
        ru = is_real_user(r["question"], lexicon)
        for g, f in groups_of(r):
            n[g] += 1
            h[g] += ru
            fl[g] = DS.MEASURED_FLOOR[f]
    out = {}
    for g in sorted(n):
        applies = not g.startswith("topic:") or n[g] >= DS.TOPIC_CELL_MIN
        need = need_at(fl[g], n[g])
        out[g] = {"floor": fl[g], "rows": n[g], "real_user": h[g], "share": round(100.0 * h[g] / n[g], 1), "need": need, "short": max(0, need - h[g]), "add": rows_to_add(fl[g], n[g], h[g]), "applies": applies, "ok": h[g] >= need or not applies}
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
    return ["%s: %d of %d real-user (%.1f%%), below the measured floor of %d%%; ADD %d real-user rows" % (g, x["real_user"], x["rows"], x["share"], x["floor"], x["add"]) for g, x in m.items() if not x["ok"]]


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
        if names and not calls:
            out.append(p)
    return out
