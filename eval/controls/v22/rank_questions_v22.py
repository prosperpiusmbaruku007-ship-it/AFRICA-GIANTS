# -*- coding: utf-8 -*-
"""THE v22 RANKING (founder's CPU cell, kaggle/RUN_V22_RANKING.md). Retrieval only: no reply is generated, nothing sealed or DEV is read, no index changes.
For each v21 abstain question that shows only other-topic facts: the frozen v21 index in the live search order (top KEEP rows), and the NEAREST answered training questions, whose facts the picker must refuse.
R24 HARD STOP first: sampled questions of the recorded V2 replay must give their recorded top-10 keys and scores (0.002). Otherwise exit 3 and nothing is written but the counts.
The JSON holds row ids and fact row numbers only."""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
PHASE1 = os.path.join(REPO, "eval", "controls", "v21_phase1")
EMBED_MODEL = "intfloat/multilingual-e5-base"
KEEP, NEAREST, SAMPLE = 100, 5, 25
CLEAR = 0.001          # a sampled question whose 4th and 5th facts are closer than this could swap on another CPU: it is not a fair check
NAME = "v22_question_ranks.json"


def _paths():
    for p in (REPO, os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "qwen17"), PHASE1):
        if p not in sys.path:
            sys.path.insert(0, p)


def unit(m):
    m = np.asarray(m, dtype="float64")
    return m / (np.linalg.norm(m, axis=-1, keepdims=True) + 1e-10)


def distinct(scores, texts):
    """row numbers best first, a served text counted once under its FIRST row (the live search's rule for twin rows)."""
    first, seen, out = {}, set(), []
    for j, t in enumerate(texts):
        first.setdefault(t, j)
    for j in np.argsort(-scores, kind="stable"):
        t = texts[int(j)]
        if t not in seen:
            seen.add(t)
            out.append(first[t])
    return out


def rank_all(ask_vec, fact_vec, ans_vec, texts, keep=KEEP, nearest=NEAREST):
    """([fact row numbers, best first], [answered numbers, best first]) per question."""
    F, A, out = unit(fact_vec), unit(ans_vec), []
    for v in unit(ask_vec):
        out.append((distinct(F @ v, texts)[:keep], [int(j) for j in np.argsort(-(A @ v), kind="stable")[:nearest]]))
    return out


def reproduces(encode, recorded, keys, texts, fact_vec, tol=0.002):
    """{"checked", "keys", "scores"} against [(question, [(key, score), ..])] recorded by the V2 replay."""
    F, n = unit(fact_vec), {"checked": 0, "keys": 0, "scores": 0}
    for q, top in recorded:
        sc = F @ unit(encode(["query: " + q]))[0]
        got = distinct(sc, texts)
        best = {k: max(float(sc[j]) for j, t in enumerate(texts) if t == texts[keys.index(k)]) for k, _s in top}
        n["checked"] += 1
        n["keys"] += {keys[j] for j in got[:4]} == {k for k, _s in top[:4]}
        n["scores"] += all(abs(best[k] - s) <= tol for k, s in top)
    return n


def run(encode, asks, ans, keys, texts, fact_vec, recorded):
    """asks, ans: [(id, question)]. A stub `encode` drives it in the tests."""
    n = reproduces(encode, recorded, keys, texts, fact_vec)
    if not n["checked"] or n["keys"] != n["checked"] or n["scores"] != n["checked"]:
        return {"STOPPED": True, "agreement": n}
    got = rank_all(encode(["query: " + q for _i, q in asks]), fact_vec, encode(["query: " + q for _i, q in ans]), texts)
    return {"what": "v22 ranking: row ids and fact row numbers only", "agreement": n, "questions": len(asks), "answered_questions": len(ans), "index_rows": len(keys),
            "rows": {i: {"facts": f, "answered": [ans[j][0] for j in a]} for (i, _q), (f, a) in zip(asks, got)}}


def load():
    _paths()
    import v21_index_final as VF
    import v22_rows as R
    rows, train_sha = R.read_train()
    keys, texts, vec = VF.load_frozen()
    ctx = R.context()
    first = {}
    for i, q, _k in R.answered(rows):
        first.setdefault(q.strip().lower(), (i, q))
    asks = [(r["id"], r["question"]) for r in R.pool(rows, ctx["by_text"], ctx["topic_of"])]
    return asks, sorted(first.values()), list(keys), list(texts), vec, recorded_sample(VF), train_sha


def recorded_sample(VF, n=SAMPLE):
    """questions whose top 10 on the FINAL index is stored in the V2 result."""
    L = VF.load()
    top = L["res"]["top10"]["final"]
    ids = sorted((i for i in top if i in L["ask"] and top[i][3][1] - top[i][4][1] >= CLEAR), key=lambda i: hashlib.sha256(i.encode()).hexdigest())[:n]
    return [(L["ask"][i], [tuple(x) for x in top[i]]) for i in ids]


def main(encode=None, out_dir=None):
    asks, ans, keys, texts, vec, recorded, train_sha = load()
    if encode is None:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(EMBED_MODEL, device="cpu")

        def encode(xs):
            return m.encode(xs, batch_size=32, show_progress_bar=len(xs) > 500)
    res = run(encode, asks, ans, keys, texts, vec, recorded)
    print("RELAY | RANK | agreement with the recorded search:", json.dumps(res["agreement"]))
    if res.get("STOPPED"):
        print("RELAY | RANK | STOPPED: this machine does not reproduce the recorded search. Nothing was written.")
        return 3
    res["train_sha256"], res["keys_sha256"] = train_sha, hashlib.sha256("\n".join(keys).encode("utf-8")).hexdigest()
    blob = json.dumps(res, separators=(",", ":"))
    out = os.path.join(out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else REPO), NAME)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(blob)
    print("RELAY | RANK | questions %d, answered questions %d, file %s, sha256 %s" % (res["questions"], res["answered_questions"], NAME, hashlib.sha256(blob.encode()).hexdigest()))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
