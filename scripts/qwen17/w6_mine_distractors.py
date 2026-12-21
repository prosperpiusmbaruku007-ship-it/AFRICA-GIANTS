# -*- coding: utf-8 -*-
"""W6 DISTRACTOR MINING (H11), 2026-12-21. For EACH authored question wording, what would the PRODUCTION retriever hand the writer over the LANDED v20.1 index (383 rows: 381 served + 2 retrieval-only entries)?
Runs on the authored question TEXT ONLY (docs/qwen17_authored_questions_v20/*.json). It never reads a burned or sealed question. CPU only: the only heavy step is the e5 query encoding, which is the FOUNDER's one-cell Kaggle
notebook (kaggle/RUN_W6_MINING_2026_12_21.md); this module is never run with e5 on the commit-limited local machine (importing it loads nothing heavy: R40, the model is imported inside `embed_questions` only).

THE PRODUCTION PATH, reproduced with the production functions and nothing re-implemented (chike-inference/modal_app.py `retrieve_scored(question, 4)` -> chike/core_v2/phrase.py `run`):
    scores  = normalised index vectors . normalised e5 vector of "query: <question>"
    top rows = chike.served_dedupe.top_rows_distinct(scores, served texts, 4)      (the 4 best ROWS first, a repeated SERVED text dropped after)
    selected = chike.core_v2.phrase.select_facts([(text, score)], 0.80)               (floor 0.80, margin 0.03, at most 3)
(modal's plain retrieve_scored has no numeric second arm; that hybrid is the v1 path's.)

INPUT (one or more *.json files in the questions directory): {"items": [{"id": "<stable id>", "q": "<the wording>", "answering_keys": ["<served key>", ...], ...}, ...]}
  `answering_keys` is DECLARED BY THE AUTHOR, from the served index, when the question is written and BEFORE mining (an empty list means nothing in the index answers it). The result carries the sha256 of every input file, so
  a declaration edited after the run is visible. A declared key that is not a key of the index is an ERROR, never skipped. A row ANSWERS a question when its key is declared OR its SERVED text equals the served text of a
  declared key (a retrieval-only entry serves its successor's text).
OUTPUT (ids, keys, ranks, scores and booleans ONLY: no question text, no fact text): per question the top-4 rows (rank, key, kind, score), the selected set, the top NON-ANSWERING selected row (the H11 distractor: the highest-ranked
  selected row that does not answer; None when there is none, and then the question cannot be an H11 abstain row), `distractor_valid` (rank <= 4 and score >= 0.80), and the overlap shares (>= 0.4 of the question's 4+-letter content
  words occur in the handed facts = the HIGH band, the same measure as scripts/qwen17/outputs.overlap_share) for: the distractor alone, the answering fact(s) alone, and answering + distractor together.
Run:  python -I -X utf8 scripts/qwen17/w6_mine_distractors.py --questions docs/qwen17_authored_questions_v20 --out w6_mining.json   (writes the artifact after EVERY question and RESUMES from it: R16)"""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
FLOOR = 0.80            # phrase.DEFAULT_MIN_SCORE (re-read from phrase at run time and asserted equal in `check_constants`)
TOP_ROWS = 4            # modal_app `_Answerer.retrieve_scored` -> self.retrieve_scored(q, 4)
HIGH_BAND = 0.4         # H11: >= 0.4 of the question's content words occur in the handed facts
INDEX_ROWS = 383
RETRIEVAL_ONLY = {"gn487a_salon_exception", "paye_all_bands_sequence"}
_WORDS = re.compile(r"[\w']{4,}")


def _jl(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def content_words(text):
    return set(_WORDS.findall((text or "").lower()))


def overlap_of(question, facts):
    """Share of the question's 4+-letter content words found in the handed facts. PURE. The SAME measure as scripts/qwen17/outputs.overlap_share (pinned equal by tests/test_w6_mining.py); None when no facts are handed."""
    if not facts:
        return None
    qw = content_words(question)
    fw = set()
    for f in facts:
        fw |= content_words(str(f))
    return len(qw & fw) / max(1, len(qw))


def band(share):
    return None if share is None else ("high" if share >= HIGH_BAND else "mid" if share >= 0.2 else "low")


def load_index(repo=REPO):
    """-> (keys, kinds, texts, emb): the landed 383-row index. Asserts the structure the whole design rests on; never loads e5."""
    import numpy as np
    d = _jl(os.path.join(repo, "scripts", "v20_retrieval_passages.json"))["rows"]          # ONLY the `key`, `kind` and `served_text` columns are read; the `passage` column is a retrieval string, never gold
    texts = _jl(os.path.join(repo, "kaggle", "rag_facts_text.json"))
    emb = np.load(os.path.join(repo, "kaggle", "rag_embeddings.npy"))
    assert len(d) == len(texts) == emb.shape[0] == INDEX_ROWS and emb.shape[1] == 768, "the index is not the landed 383-row v20.1 index"
    assert all(r["served_text"] == t for r, t in zip(d, texts)), "served text column differs from rag_facts_text.json"
    keys = [r["key"] for r in d]
    kinds = [r["kind"] for r in d]
    assert len(set(keys)) == INDEX_ROWS and {k for k, kd in zip(keys, kinds) if kd == "entry"} == RETRIEVAL_ONLY
    return keys, kinds, list(texts), emb


def load_questions(qdir):
    """-> (items, {file: sha256}). Every item needs a unique id, a non-empty q and a list `answering_keys`."""
    items, shas, seen = [], {}, set()
    for fn in sorted(os.listdir(qdir)):
        if not fn.endswith(".json") or fn.startswith("mining_result"):
            continue
        p = os.path.join(qdir, fn)
        with open(p, "rb") as f:
            shas[fn] = hashlib.sha256(f.read()).hexdigest()
        for it in _jl(p)["items"]:
            assert isinstance(it.get("id"), str) and it["id"] and it["id"] not in seen, "duplicate or missing id: %r" % it.get("id")
            assert isinstance(it.get("q"), str) and it["q"].strip(), "empty question: %s" % it["id"]
            assert isinstance(it.get("answering_keys"), list), "answering_keys must be a list (empty = nothing answers): %s" % it["id"]
            seen.add(it["id"])
            items.append(it)
    return items, shas


def answering_rows(declared, keys, texts):
    """Row indices that ANSWER: the declared keys' rows, plus any row whose served text equals a declared row's served text. Raises on an unknown key. PURE."""
    pos = {k: i for i, k in enumerate(keys)}
    bad = [k for k in declared if k not in pos]
    if bad:
        raise KeyError("declared answering key(s) not in the index: %s" % bad)
    served = {texts[pos[k]] for k in declared}
    return {i for i, t in enumerate(texts) if t in served}


def rank_question(q_vec, emb_norm, keys, kinds, texts, declared, select_facts, top_rows_distinct, floor=FLOOR):
    """One question -> the mining record (no text). `q_vec` is the raw e5 vector; `emb_norm` the row-normalised index (computed once). `select_facts` and `top_rows_distinct` are the PRODUCTION functions, passed in so a test
    can plant a fake without importing e5; the caller imports them from chike."""
    import numpy as np
    qn = q_vec / (np.linalg.norm(q_vec) + 1e-10)
    scores = np.dot(emb_norm, qn)
    top = top_rows_distinct(scores, texts, TOP_ROWS)
    scored = [(texts[i], float(scores[i])) for i in top]
    sel_texts, best = select_facts(scored, floor)
    ans = answering_rows(declared, keys, texts)
    pos_of = {texts[i]: (r + 1, i) for r, i in reversed(list(enumerate(top)))}        # served text -> (rank, row), the FIRST (best) occurrence wins
    selected = []
    for t in sel_texts:
        rank, i = pos_of[t]
        selected.append({"rank": rank, "key": keys[i], "kind": kinds[i], "score": round(float(scores[i]), 4), "answers": i in ans})
    dis = next((s for s in selected if not s["answers"]), None)
    return {"top4": [{"rank": r + 1, "key": keys[i], "kind": kinds[i], "score": round(float(scores[i]), 4), "answers": i in ans} for r, i in enumerate(top)],
            "selected": selected, "best_score": None if best is None else round(float(best), 4), "answering_selected": any(s["answers"] for s in selected),
            "distractor": dis, "distractor_valid": bool(dis and dis["rank"] <= TOP_ROWS and dis["score"] >= floor)}


def overlap_block(question, rec, keys, texts):
    pos = {k: i for i, k in enumerate(keys)}
    ans_texts = [texts[pos[s["key"]]] for s in rec["selected"] if s["answers"]]
    dis_text = [texts[pos[rec["distractor"]["key"]]]] if rec["distractor"] else []
    out = {"distractor_alone": overlap_of(question, dis_text), "answering_alone": overlap_of(question, ans_texts[:1]), "answering_plus_distractor": overlap_of(question, ans_texts[:1] + dis_text) if dis_text else None}
    out = {k: (None if v is None else round(v, 4)) for k, v in out.items()}
    out["bands"] = {k: band(v) for k, v in list(out.items())}
    return out


def embed_questions_factory():
    """The e5 encoder, imported HERE and nowhere else (R40; never on the local machine: 3.3 GB < 10 GB commit). One question at a time, exactly as production encodes (`encode([f"query: {q}"])[0]`)."""
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("intfloat/multilingual-e5-base")
    return lambda q: m.encode(["query: %s" % q])[0]


def summarise(results):
    n = len(results)
    d = [r for r in results if r["distractor"]]
    dv = [r for r in results if r["distractor_valid"]]
    bands = {}
    for r in results:
        b = (r["overlap"]["bands"] or {}).get("answering_plus_distractor")
        bands[str(b)] = bands.get(str(b), 0) + 1
    return {"questions": n, "with_distractor": len(d), "distractor_valid_rank<=4_and_score>=0.80": len(dv), "answering_fact_selected": sum(1 for r in results if r["answering_selected"]),
            "no_answering_fact_in_the_selected_set": sum(1 for r in results if not r["answering_selected"]), "answering_plus_distractor_band": bands}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")                      # in main(), never at import (R40)
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=os.path.join(REPO, "docs", "qwen17_authored_questions_v20"))
    ap.add_argument("--out", default="w6_mining.json")
    a = ap.parse_args(argv)
    import numpy as np
    sys.path.insert(0, REPO)
    from chike.served_dedupe import top_rows_distinct
    from chike.core_v2 import phrase
    assert phrase.DEFAULT_MIN_SCORE == FLOOR and phrase.MAX_FACTS == 3 and abs(phrase.SECOND_FACT_MARGIN - 0.03) < 1e-9, "production selector constants moved: re-read the brief"
    keys, kinds, texts, emb = load_index()
    items, shas = load_questions(a.questions)
    assert items, "no authored questions found in %s" % a.questions
    for it in items:
        answering_rows(it["answering_keys"], keys, texts)                           # validate EVERY declaration before any encoding (an unknown key aborts the run, nothing is skipped)
    emb_norm = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-10)
    done = {}
    if os.path.exists(a.out):                                                        # RESUME: carry DATA forward (the recorded ranks), re-derive every conclusion
        prev = _jl(a.out)
        if prev.get("input_sha256") == shas:
            done = {r["id"]: r for r in prev["results"]}
    encode = embed_questions_factory()
    results = []
    for n, it in enumerate(items, 1):
        if it["id"] in done:
            results.append(done[it["id"]])
            continue
        rec = rank_question(np.asarray(encode(it["q"]), dtype="float64"), emb_norm, keys, kinds, texts, it["answering_keys"], phrase.select_facts, top_rows_distinct)
        rec["id"] = it["id"]
        rec["declared_answering_keys"] = list(it["answering_keys"])
        rec["overlap"] = overlap_block(it["q"], rec, keys, texts)
        results.append(rec)
        art = {"what": __doc__.split("\n")[0], "input_sha256": shas, "index_rows": INDEX_ROWS, "floor": FLOOR, "top_rows": TOP_ROWS, "results": results, "complete": False}
        with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:                 # after EVERY question
            json.dump(art, f, ensure_ascii=False)
        if n % 50 == 0:
            print("mined %d / %d" % (n, len(items)), flush=True)
    art = {"what": __doc__.split("\n")[0], "input_sha256": shas, "index_rows": INDEX_ROWS, "floor": FLOOR, "top_rows": TOP_ROWS, "results": results, "summary": summarise(results), "complete": True}
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(art, f, ensure_ascii=False, indent=1)
    print("=====W6 MINING RESULT BEGIN (ids, keys, ranks, scores only)")
    print(json.dumps(art, ensure_ascii=False, separators=(",", ":")))
    print("=====W6 MINING RESULT END")
    print(json.dumps(art["summary"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
