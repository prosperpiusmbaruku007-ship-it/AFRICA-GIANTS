# -*- coding: utf-8 -*-
"""THE FACTS OF THE SECOND SHAPE CHECK (founder's CPU cell, kaggle/RUN_V22_SECOND_SHAPE.md): the live search on the FINAL v22 index, for the 140 frozen questions. Retrieval only: no reply, no model of ours.
RULE, as DEV r3's: the 1, 2 or 3 facts in search order. ANSWER: the key's fact, always in, with the best-ranked others. REFUSE: the best-ranked facts with the listed ones taken out (12 items list one).
R24 HARD STOP first: recorded questions must give their recorded top 10 on the v21 index, and the v22 matrix must have its frozen hash. Otherwise exit 3 and no file.
The JSON holds item ids, fact keys and ranks only, never a question. A person then reads the 40 refusals with their facts before the file is pinned."""
import base64
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import embed_v22_rows as E  # noqa: E402

Q = E.Q
NAME = "v22_second_shape_facts.json"
DEV_FROZEN_SHA256 = "7141aa62b4664fc9c9febf9b447c615adc62540b407b457846be9eb66018ece3"


def attach(item, order, keys):
    """({"1": [keys], "2", "3"}, rank of the key's fact or None). `order`: row numbers best first, one per served text."""
    ranked, own = [keys[j] for j in order], item["fact_keys"]
    if item["expect"] == "answer":
        (k,) = own
        others = [x for x in ranked if x != k]
        return {str(n): sorted([k] + others[:n - 1], key=ranked.index) for n in (1, 2, 3)}, ranked.index(k) + 1
    left = [x for x in ranked if x not in own]
    return {str(n): left[:n] for n in (1, 2, 3)}, min((ranked.index(k) + 1 for k in own), default=None)


def run(encode, items, keys, v21_texts, v21_vec, texts, vec, recorded):
    n = Q.reproduces(encode, recorded, keys, v21_texts, v21_vec)
    if not n["checked"] or n["keys"] != n["checked"] or n["scores"] != n["checked"]:
        return {"STOPPED": True, "agreement": n}
    F, out, rank = Q.unit(vec), {}, {}
    for i, v in zip(items, Q.unit(encode(["query: " + i["question"] for i in items]))):
        out[i["item_id"]], rank[i["item_id"]] = attach(i, Q.distinct(F @ v, texts), keys)
    return {"what": "facts of the second shape check: item ids, fact keys and ranks only", "dev_frozen_sha256": DEV_FROZEN_SHA256, "agreement": n, "items": out, "rank_of_the_listed_fact": rank}


def load(repo=None):
    Q._paths()
    repo = repo or Q.REPO
    import v21_index_final as VF
    import v22_index_final as V22
    with open(os.path.join(repo, "eval", "dev_v22", "FROZEN.json"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    with open(os.path.join(repo, "eval", "dev_v22", "dev_v22_items.json"), "rb") as f:
        dev = f.read().replace(b"\r\n", b"\n")
    if E.sha(raw) != DEV_FROZEN_SHA256 or E.sha(dev) not in json.dumps(json.loads(raw)):
        raise SystemExit("REFUSED: the DEV set is not the frozen one")
    bad = V22.vectors_problem()
    if bad:
        raise SystemExit("REFUSED: " + bad)
    keys, v21_texts, v21_vec = VF.load_frozen()
    k22, texts = V22.load_frozen()
    with open(V22.VECTORS, encoding="utf-8") as f:
        d = json.load(f)
    vec = E.put(v21_vec, list(keys), d["kept"], [np.frombuffer(base64.b64decode(d["vectors"][k]), dtype="<f4") for k in d["kept"]])
    if list(keys) != k22 or E.sha(vec.tobytes()) != d["full_matrix_sha256"]:
        raise SystemExit("REFUSED: the v22 search matrix is not the frozen one")
    return [i for i in json.loads(dev)["items"] if i["block"] == "second_shape"], k22, list(v21_texts), v21_vec, texts, vec, Q.recorded_sample(VF)


def main(encode=None, out_dir=None):
    a = load()
    if encode is None:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(Q.EMBED_MODEL, device="cpu")

        def encode(xs):
            return m.encode(xs, batch_size=32, show_progress_bar=False)
    res = run(encode, *a)
    say = lambda *x: print("RELAY | SECOND SHAPE |", *x)                                  # noqa: E731
    say("agreement with the recorded search:", json.dumps(res["agreement"]))
    if res.get("STOPPED"):
        say("STOPPED: this machine does not reproduce the recorded search. Nothing was written.")
        return 3
    ans = [res["rank_of_the_listed_fact"][i["item_id"]] for i in a[0] if i["expect"] == "answer"]
    say("%d questions | the answering fact is first for %d of %d, in the first four for %d" % (len(res["items"]), sum(r == 1 for r in ans), len(ans), sum(r <= 4 for r in ans)))
    blob = json.dumps(res, separators=(",", ":"), sort_keys=True)
    with open(os.path.join(out_dir or ("/kaggle/working" if os.path.isdir("/kaggle/working") else Q.REPO), NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write(blob)
    say("file %s, sha256 %s" % (NAME, hashlib.sha256(blob.encode()).hexdigest()))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
