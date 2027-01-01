# -*- coding: utf-8 -*-
"""THE SECOND SEARCH CHECK OF THE v22 TEXTS (founder's CPU cell, kaggle/RUN_V22_VECTORS_2.md). Two revised texts and the two that did not fail, against the frozen v21 index.
THE BAR IS THE ONE OF THE FIRST RUN: on the 400 gate questions, the probes and the guards, 0 rank-1 changes, 0 shown correct facts lost, 0 guards broken.
THE RULE FOR A TEXT THAT FAILS, set before the run: the four texts are added one at a time in ORDER, the unchanged two first. A text stays only if the index still clears the whole bar with it; otherwise that fact keeps its v21 text in v22 (founder's fallback, 2027-01-01). So the index this writes always clears the bar, and nothing is chosen after seeing a number.
REPORTED, no bar: each text alone; the training questions that lose their fact, with the fact that took the place; and the same for the texts of the first run, whose JSON could not name them all.
R24 HARD STOP and inputs: embed_v22_rows.py, unchanged. The JSON holds ids, keys, ranks, hashes and vectors."""
import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import embed_v22_rows as E  # noqa: E402

Q = E.Q
NAME = "v22_vectors_2.json"
FIRST_RUN = os.path.join(HERE, "v22_vectors.json")
FIRST_SHA = "39e0a8221bee3a1bb9f5d814c6cd21a131e9a9695cdc6b4e4d24c3819697577e"
ORDER = ("efd_device_failure_steps", "risk_assessment_frequency", "vat_standard_rate", "OSHA_safety_officer_threshold")
BAR_FIELDS = ("zero", "rank1_changed", "rank1_detail", "lost_correct", "guards_broken", "lost_other_to_read", "gained")


def with_texts(V, base, new_texts, vectors, on):
    """the v21 index with the new text and vector of the facts in `on`"""
    keys, texts, vec = base
    return V.R.Index(keys, [n if k in on else t for k, t, n in zip(keys, texts, new_texts)], E.put(vec, keys, list(on), [vectors[k] for k in on]))


def adopt(bar, order=ORDER):
    """(kept, [step]). `bar(facts)` -> the bar result of the index with those new texts"""
    kept, steps = [], []
    for k in order:
        b = bar(kept + [k])
        steps.append({"fact": k, "kept": bool(b["zero"]), **b})
        if b["zero"]:
            kept.append(k)
    return kept, steps


def lost_training(old, new, asks, qv, changed):
    """training questions whose own fact was shown and is not any more. `because`: the changed facts that now rank above it and did not, and 'its own text' when the fact itself has a new text; 'score gap' when neither holds: a better first result left it too far behind"""
    out, ranks = [], {k: {} for k in changed}
    for (i, _q, k), v in zip(asks, qv):
        b, a = old.ask(v), new.ask(v)
        at = lambda ix, r, key: r["rank"][ix.texts[ix.keys.index(key)]]                   # noqa: E731
        was, now = at(old, b, k), at(new, a, k)
        sb, sa = old.texts[old.keys.index(k)] in b["shown"], new.texts[new.keys.index(k)] in a["shown"]
        if k in ranks:
            ranks[k][i] = [was, now, int(sb), int(sa)]
        if sb and not sa:
            over = [c for c in changed if c != k and at(new, a, c) < now and at(old, b, c) > was]
            out.append({"id": i, "key": k, "rank": [was, now], "because": over + (["its own text"] if k in changed else []) or ["score gap"]})
    return {"questions": len(asks), "lost": out, "changed_facts": {k: {"questions": len(r), "shown_before": sum(x[2] for x in r.values()), "shown_after": sum(x[3] for x in r.values()), "rows": r} for k, r in ranks.items()}}


def run(encode, old_index, v22_texts, pending, first_texts, first_vectors, same, recorded, control_questions, gate, probes, guards, asks, V, order=ORDER):
    keys, texts, vec = old_index
    n = {"search": Q.reproduces(encode, recorded, keys, texts, vec), "unchanged_passages": E.same_passages(encode, same, vec)}
    s, u = n["search"], n["unchanged_passages"]
    if not s["checked"] or s["keys"] != s["checked"] or s["scores"] != s["checked"] or not u["checked"] or u["match"] != u["checked"]:
        return {"STOPPED": True, "agreement": n}
    if set(order) != set(pending):
        raise ValueError("the order does not name the pending facts")
    got = {k: np.asarray(encode([p])[0], dtype="float32") for k, p in pending.items()}
    old = V.R.Index(keys, texts, vec)
    ids = sorted(control_questions)
    qv = dict(zip(ids, Q.unit(encode(["query: " + control_questions[i] for i in ids]))))
    c = V.Controls(old, qv, gate, [(i, qv[i], k) for i, k in probes], [(g, qv["guard:" + g], a) for g, a in guards])

    def bar(on):
        b = c.bar_b(with_texts(V, old_index, v22_texts, got, on))
        return {k: b[k] for k in BAR_FIELDS}
    alone = {k: bar([k]) for k in order}
    kept, steps = adopt(bar, order)
    av = Q.unit(encode(["query: " + q for _i, q, _k in asks]))
    final = with_texts(V, old_index, v22_texts, got, kept)
    first = with_texts(V, old_index, first_texts, first_vectors, list(first_vectors))
    full = E.put(vec, keys, kept, [got[k] for k in kept])
    return {"what": "v22 texts, second search check: ids, keys, ranks, hashes, vectors only", "agreement": n, "population": c.population, "alone": alone, "steps": steps, "kept": kept, "keeps_v21_text": [k for k in order if k not in kept],
            "final_bar": bar(kept), "training": lost_training(old, final, asks, av, kept), "first_run_explained": lost_training(old, first, asks, av, list(first_vectors))["lost"],
            "passage_sha256": {k: E.sha(p) for k, p in pending.items()}, "vectors": {k: E.b64(got[k]) for k in order}, "dims": int(vec.shape[1]), "full_matrix_sha256": E.sha(full.tobytes())}


def load():
    a = E.load()
    import v22_index_revisions as RV
    with open(FIRST_RUN, "rb") as f:
        raw = f.read()
    if E.sha(raw) != FIRST_SHA:
        raise ValueError("the first run's file is not the one the founder sent")
    a["first_texts"], a["first_vectors"] = a["v22_texts"], {k: np.frombuffer(base64.b64decode(v), dtype="<f4") for k, v in json.loads(raw)["vectors"].items()}
    keys, a["v22_texts"] = RV.texts()
    if keys != a["old_index"][0]:
        raise ValueError("the revised texts are of another index")
    a["pending"] = RV.pending()
    a["guards"] = E.moved_guards(a["guards"], keys, a["old_index"][1], a["v22_texts"], moved={})
    return a


def main(encode=None, out_dir=None):
    a = load()
    if encode is None:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(Q.EMBED_MODEL, device="cpu")

        def encode(xs):
            return m.encode(xs, batch_size=32, show_progress_bar=len(xs) > 500)
    res = run(encode, **a)
    say = lambda *x: print("RELAY | VECTORS 2 |", *x)                                     # noqa: E731
    say("agreement with the frozen index:", json.dumps(res["agreement"]))
    if res.get("STOPPED"):
        say("STOPPED: this machine does not reproduce the frozen index. Nothing was written.")
        return 3
    count = lambda b: "rank-1 changed %d, correct lost %d, guards broken %d, to read %d" % tuple(len(b[k]) for k in ("rank1_changed", "lost_correct", "guards_broken", "lost_other_to_read"))    # noqa: E731
    for s in res["steps"]:
        say("%s: %s | %s" % (s["fact"], "KEPT" if s["kept"] else "FAILS, keeps its v21 text", count(s)))
    t = res["training"]
    say("final index with %d of %d new texts: %s, of %s" % (len(res["kept"]), len(res["steps"]), count(res["final_bar"]), json.dumps(res["population"])))
    for k, p in t["changed_facts"].items():
        say("%s: %d training questions, shown %d -> %d" % (k, p["questions"], p["shown_before"], p["shown_after"]))
    say("training questions that lost their fact: %d of %d" % (len(t["lost"]), t["questions"]))
    blob = json.dumps(res, separators=(",", ":"))
    with open(os.path.join(out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else Q.REPO), NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write(blob)
    say("file %s, sha256 %s" % (NAME, E.sha(blob)))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
