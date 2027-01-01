# -*- coding: utf-8 -*-
"""THE v22 VECTORS (founder's CPU cell, kaggle/RUN_V22_VECTORS.md). Embeds the pending passages of scripts/v22_index_frozen.json (four facts) and compares search on the v22 index with the frozen v21 index. Retrieval only: no reply, nothing sealed or DEV read, no index written.
R24 HARD STOP first: recorded questions must give their recorded top-10 keys and scores, and unchanged passages must give their frozen vectors. Otherwise exit 3, no file.
THE BAR, set before any run (the bar v21 used): on all 400 gate questions, the probes and the guards, 0 rank-1 changes, 0 shown correct facts lost, 0 guards broken. Anything else is FAIL: the texts go back to the founder.
REPORTED, no bar: for v21 training questions, where each changed fact ranks for the questions it answers, and every other question whose own fact was shown and is not any more.
The JSON holds row ids, keys, ranks, hashes and the new vectors. One file, so nothing else has to be sent back."""
import base64
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import rank_questions_v22 as Q  # noqa: E402

NAME = "v22_vectors.json"
SAME = 8               # unchanged passages embedded again
# A guard finds its fact by words of the served text. The approved VAT text dropped the words of this one, so it also gets words that name the SAME single fact in both indexes.
ANCHOR_MOVED = {"VAT standard rate (nat_27 displacement guard)": "ni asilimia 18, kiwango cha kawaida cha Tanzania Bara"}


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def b64(v):
    return base64.b64encode(np.ascontiguousarray(v, dtype="<f4").tobytes()).decode("ascii")


def moved_guards(guards, keys, old_texts, new_texts, moved=None):
    """the guards with anchors that name the same facts before and after. ValueError when one does not and has no entry in ANCHOR_MOVED."""
    moved, out = ANCHOR_MOVED if moved is None else moved, []

    def facts(texts, anchors):
        return {k for k, t in zip(keys, texts) if any(a.lower() in t.lower() for a in anchors)}
    for g, anchors in guards:
        anchors = list(anchors) + ([moved[g]] if g in moved else [])
        if facts(old_texts, anchors) != facts(new_texts, anchors) or not facts(new_texts, anchors):
            raise ValueError("the guard %r no longer names the same fact" % g)
        out.append((g, anchors))
    return out


def put(vec, keys, pending, got):
    """the v21 vectors with the pending rows replaced, in the frozen row order"""
    out = np.array(vec, dtype="float32", copy=True)
    for n, k in enumerate(pending):
        out[keys.index(k)] = np.asarray(got[n], dtype="float32")
    return out


def same_passages(encode, passages, vec, tol=0.9999):
    """{"checked", "match"} over [(row, passage)] of rows that did not change"""
    cos = [float(Q.unit(encode([p])[0]) @ Q.unit(vec[j])) for j, p in passages]
    return {"checked": len(cos), "match": sum(c >= tol for c in cos)}


def own_fact(ix, qvec, key):
    a = ix.ask(qvec)
    t = ix.texts[ix.keys.index(key)]
    return {"rank": a["rank"][t], "shown": t in a["shown"]}


def compare_training(old, new, asks, qv, changed):
    """asks: [(id, question, answering key)]"""
    per, lost = {k: {"questions": 0, "top4_before": 0, "top4_after": 0, "shown_before": 0, "shown_after": 0, "rows": {}} for k in changed}, []
    for (i, _q, k), v in zip(asks, qv):
        b, a = own_fact(old, v, k), own_fact(new, v, k)
        if k in per:
            p = per[k]
            p["questions"] += 1
            p["top4_before"] += b["rank"] <= 4
            p["top4_after"] += a["rank"] <= 4
            p["shown_before"] += b["shown"]
            p["shown_after"] += a["shown"]
            p["rows"][i] = [b["rank"], a["rank"]]
        elif b["shown"] and not a["shown"]:
            lost.append({"id": i, "key": k, "rank": [b["rank"], a["rank"]]})
    return {"questions": len(asks), "changed_facts": per, "other_questions_that_lost_their_fact": lost}


def run(encode, old_index, v22_texts, pending, same, recorded, control_questions, gate, probes, guards, asks, V):
    """old_index: (keys, texts, vectors). control_questions: {id: question}; gate: {id: correct keys}; probes: [(id, key)]; guards: [(name, anchors)]. `V`: the v21 replay module, whose Index and Controls are used unchanged."""
    keys, texts, vec = old_index
    n = {"search": Q.reproduces(encode, recorded, keys, texts, vec), "unchanged_passages": same_passages(encode, same, vec)}
    s, u = n["search"], n["unchanged_passages"]
    if not s["checked"] or s["keys"] != s["checked"] or s["scores"] != s["checked"] or not u["checked"] or u["match"] != u["checked"]:
        return {"STOPPED": True, "agreement": n}
    got = [encode([p])[0] for p in pending.values()]
    full = put(vec, keys, pending, got)
    old, new = V.R.Index(keys, texts, vec), V.R.Index(keys, v22_texts, full)
    ids = sorted(control_questions)
    qv = dict(zip(ids, Q.unit(encode(["query: " + control_questions[i] for i in ids]))))
    c = V.Controls(old, qv, gate, [(i, qv[i], k) for i, k in probes], [(g, qv["guard:" + g], a) for g, a in guards])
    b = c.bar_b(new)
    tr = compare_training(old, new, asks, Q.unit(encode(["query: " + q for _i, q, _k in asks])), sorted(pending))
    return {"what": "v22 vectors and search comparison: ids, keys, ranks, hashes, vectors only", "agreement": n, "bar": {k: b[k] for k in ("zero", "population", "rank1_changed", "rank1_detail", "lost_correct", "guards_broken", "lost_other_to_read", "gained")},
            "verdict": "PASS" if b["zero"] else "FAIL", "training": tr, "vectors": {k: b64(v) for k, v in zip(pending, got)}, "dims": int(full.shape[1]), "full_matrix_sha256": sha(full.tobytes())}


def load():
    Q._paths()
    if os.path.join(Q.REPO, "scripts") not in sys.path:
        sys.path.insert(0, os.path.join(Q.REPO, "scripts"))
    import replay_retrieval_v21_v2 as V
    import v21_index_final as VF
    import v22_index_draft as ID
    import v22_rows as R
    keys, texts, vec = VF.load_frozen()
    k22, t22 = ID.load_frozen()
    d = ID._json(ID.FROZEN)
    pending = d["vectors"]["pending"]
    by = {r["key"]: r for r in d["rows"]}
    if k22 != list(keys) or any(sha(p) != by[k]["passage_sha256"] for k, p in pending.items()) or d["vectors"]["the_other_rows"]["file_sha256"] != VF.VECTOR_FILE_SHA:
        raise ValueError("the pending passages or the v21 vectors are not the frozen ones")
    L = VF.load()
    (_v2, _freeze, gate_q, _inputs, _rec, _run, expected, probes, guards, _landed) = V.load()
    same = sorted((j for j, k in enumerate(keys) if k not in d["changed_texts"]), key=lambda j: sha(keys[j]))[:SAME]
    rows, _sha = R.read_train()
    asks = [(i, q, k) for i, q, ks in R.answered(rows) for k in ks]
    return {"old_index": (list(keys), list(texts), vec), "v22_texts": t22, "pending": pending, "same": [(j, L["final"][j][2]) for j in same], "recorded": Q.recorded_sample(VF), "control_questions": L["ask"],
            "gate": {i: expected.get(i) or [] for i in gate_q}, "probes": [(n, k) for n, _t, k in probes], "guards": moved_guards([(g[0], g[2]) for g in guards[0]], keys, texts, t22), "asks": asks, "V": V}


def main(encode=None, out_dir=None):
    a = load()
    if encode is None:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(Q.EMBED_MODEL, device="cpu")

        def encode(xs):
            return m.encode(xs, batch_size=32, show_progress_bar=len(xs) > 500)
    res = run(encode, **a)
    print("RELAY | VECTORS | agreement with the frozen index:", json.dumps(res["agreement"]))
    if res.get("STOPPED"):
        print("RELAY | VECTORS | STOPPED: this machine does not reproduce the frozen index. Nothing was written.")
        return 3
    b, t = res["bar"], res["training"]
    print("RELAY | VECTORS | %s | rank-1 changed %d, correct lost %d, guards broken %d, to read %d, of %s" % (res["verdict"], len(b["rank1_changed"]), len(b["lost_correct"]), len(b["guards_broken"]), len(b["lost_other_to_read"]), json.dumps(b["population"])))
    for k, p in t["changed_facts"].items():
        print("RELAY | VECTORS | %s: %d training questions, top 4 %d -> %d, shown %d -> %d" % (k, p["questions"], p["top4_before"], p["top4_after"], p["shown_before"], p["shown_after"]))
    print("RELAY | VECTORS | other training questions that lost their fact: %d of %d" % (len(t["other_questions_that_lost_their_fact"]), t["questions"]))
    blob = json.dumps(res, separators=(",", ":"))
    with open(os.path.join(out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else Q.REPO), NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write(blob)
    print("RELAY | VECTORS | file %s, sha256 %s" % (NAME, sha(blob)))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
