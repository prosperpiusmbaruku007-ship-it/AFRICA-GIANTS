#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE v21 INDEX FREEZE (T1 task 2, 2026-12-28): the exact served text of the v21 index and the VECTORS PLAN, hashed and pinned, so the replay, the regen and the dataset build all name the same index.

    python scripts/v21_index_freeze.py            # (re)write scripts/v21_index_freeze.json (deterministic)
    python scripts/v21_index_freeze.py --check    # exit 1 if the committed freeze is not what the repo builds

THE TEXT: the 383 rows of the landed v20.1 index, unchanged and in order, then the 13 founder-approved v21 rows (scripts/v21_index_rows.json) at rows 383-395. Each row has its own sha256: a dataset row that shows a fact pins that
hash, so a later change to one fact makes exactly the rows that show it stale.
THE VECTORS PLAN: rows 0-382 keep the landed vectors (kaggle/rag_embeddings.npy, pinned); rows 383-395 are embedded from the passages hashed here. It is a PLAN until the Kaggle replay clears its pre-registered bars
(docs/decisions/2026-12-28_v21_c3_retrieval_plan.md section 6); `vectors_status` says so and no code may read it as a finished index. NOTHING here embeds anything, loads a model, or writes locked_facts.json or a served index."""
import ast
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
TEXTS = os.path.join(REPO, "kaggle", "rag_facts_text.json")
VECTORS = os.path.join(REPO, "kaggle", "rag_embeddings.npy")
PASSAGES = os.path.join(HERE, "v20_retrieval_passages.json")
REGEN = os.path.join(REPO, "kaggle", "regenerate_rag_e5.py")
OUT = os.path.join(HERE, "v21_index_freeze.json")
TEXT_PIN, VECTOR_PIN = "41d99e93", "4578f20f"           # the R15 v20.1 landing
N_OLD, N_NEW = 383, 13


def _sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _file_sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _read(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def passage_of(text, aliases):
    """the string that is embedded for a row: the same convention as scripts/precompute_rag_embeddings.py (embed_passages + embed_suffix), pinned equal to it in tests/test_v21_index_freeze.py."""
    return "passage: " + text + ((" Maneno ya kawaida ya swali: " + "; ".join(aliases) + ".") if aliases else "")


def prospective_index(rows=None):
    """(keys, served texts, passages) of the v21 index, 396 rows. Refuses when the landed index or the approved rows are not the pinned ones."""
    ts, vs = _file_sha(TEXTS), _file_sha(VECTORS)
    if not ts.startswith(TEXT_PIN) or not vs.startswith(VECTOR_PIN):
        raise ValueError("the index in this checkout is not the landed v20.1 index (text %s, vectors %s)" % (ts[:8], vs[:8]))
    texts = list(_read(TEXTS))
    pas = _read(PASSAGES)["rows"]
    if len(texts) != N_OLD or [r["served_text"] for r in pas] != texts:
        raise ValueError("the retrieval passages do not name the landed served texts, row for row")
    if rows is None:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import v21_index_rows as V                      # its build() refuses a text or wording that moved after the founder's approval
        rows = V.build()["new_rows"]
    keys = [r["key"] if r["kind"] == "served" else "entry:" + r["key"] for r in pas]
    if len(rows) != N_NEW or set(rows) & set(keys) or len(set(keys)) != N_OLD:
        raise ValueError("expected %d new rows with new keys and %d distinct old keys" % (N_NEW, N_OLD))
    for k, r in rows.items():
        if r["text"] in texts:
            raise ValueError("%s repeats a served text" % k)
    return (keys + list(rows), texts + [r["text"] for r in rows.values()], [r["passage"] for r in pas] + [passage_of(r["text"], r["aliases"]) for r in rows.values()])


def regen_guards(path=None):
    """(critical queries, names whose ambiguity is adjudicated) read out of kaggle/regenerate_rag_e5.py, never re-typed."""
    with io.open(path or REGEN, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    got = {}
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("critical_queries", "ACCEPTED_AMBIGUOUS"):
            got[n.targets[0].id] = ast.literal_eval(n.value)
    if len(got.get("critical_queries", ())) < 100 or not got.get("ACCEPTED_AMBIGUOUS"):
        raise ValueError("the regen's guard tables were not found")
    return got["critical_queries"], set(got["ACCEPTED_AMBIGUOUS"])


def anchor_problems(texts, guards=None):
    """bar (e): every committed anchor names exactly one DISTINCT served text (the adjudicated names may match several, never none)."""
    queries, accepted = guards or regen_guards()
    out = []
    for name, _q, anchors in queries:
        for a in anchors:
            n = len({t for t in texts if a.lower() in t.lower()})
            if n == 0 or (n > 1 and name not in accepted):
                out.append({"guard": name, "anchor": a, "matches": n})
    return out


def build():
    keys, texts, passages = prospective_index()
    return {"_what": "GENERATED by scripts/v21_index_freeze.py; do not edit. The served text of the v21 index and its vectors plan, pinned. NOT a served index: the regen writes that, after the replay bars pass.",
            "text_status": "FROZEN 2026-12-28", "vectors_status": "PLAN: waits for the Kaggle retrieval replay",
            "counts": {"rows": len(texts), "landed_v20_1": N_OLD, "new_v21": N_NEW},
            "text_sha256": _sha("\n".join(texts)),
            "landed_index": {"rag_facts_text.json": _file_sha(TEXTS), "rag_embeddings.npy": _file_sha(VECTORS)},
            "vectors_plan": {"model": "intfloat/multilingual-e5-base", "normalised": "at read time (L2)", "rows_0_382": "the landed vectors, not re-embedded", "rows_383_395": "embedded from the passages below",
                             "alternatives_measured_by_the_replay": ["VA: V + draft alias lines on targeted rows that V misses", "S: every row re-embedded from its served text", "SA: S + the same alias rule"],
                             "adopt": "V unless a bar fails; another arm only if it clears EVERY bar and the founder approves it",
                             "passages_sha256": _sha("\n".join(passages))},
            "open_bar_e": anchor_problems(texts),
            "rows": [{"row": i, "key": k, "text_sha256": _sha(t), "passage_sha256": _sha(p)} for i, (k, t, p) in enumerate(zip(keys, texts, passages))]}


def dump(d):
    return json.dumps(d, ensure_ascii=False, indent=1) + "\n"


def main(argv=None):
    sys.path.insert(0, os.path.join(HERE, "qwen17"))
    from v21_g0 import require_g0              # noqa: E402
    require_g0()
    argv = sys.argv[1:] if argv is None else argv
    d = build()
    if "--check" in argv:
        cur = io.open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != dump(d):
            print("scripts/v21_index_freeze.json is not what this repo builds: the frozen index moved")
            return 1
        print("OK: v21 index text %s, %d rows; vectors: %s" % (d["text_sha256"][:12], d["counts"]["rows"], d["vectors_status"]))
        return 0
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(dump(d))
    print("wrote", os.path.relpath(OUT, REPO), d["counts"], d["text_sha256"][:12])
    for p in d["open_bar_e"]:
        print("OPEN bar (e): guard %(guard)r, anchor %(anchor)r matches %(matches)d facts" % p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
