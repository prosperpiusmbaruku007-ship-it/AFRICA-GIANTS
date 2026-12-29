# -*- coding: utf-8 -*-
"""Independence beyond wording (founder, 2026-12-28): character 3-5-gram TF-IDF cosine between every DEV item and every burned row. NO model. Pure functions, numpy only; called by build_dev_v21_full.py.

The overlap guards (exact, 8-gram, word-set Jaccard) see shared WORDS. Character n-grams also see the same stem under another prefix or suffix, a code-switched spelling and a re-ordered sentence.
It is still a surface measure: a paraphrase in wholly different words scores low, so a low score is NOT proof of independence. That is why the highest pairs go to a person.
A path with 'sealed' in it is never opened. An item or row with conversation history is compared twice, as its last message and as all its user messages joined; the higher score counts."""
import collections
import glob
import io
import json
import os
import re

import numpy as np

QUANTILES = (50, 75, 90, 95, 99, 100)
SEALED = re.compile(r"sealed", re.I)
# family -> files. Order matters: a wording found in several files is credited to the first.
FAMILIES = (
    ("DEV r3", ("eval/dev_v21/dev_v21_items.json",)),
    ("gate", ("eval/accuracy_gate/*.jsonl", "eval/refusal_gate/**/*.jsonl")),
    ("hold-out", ("eval/conversation/holdout_founder/*.jsonl", "eval/fidelity/negated_premise_heldout/*.jsonl", "eval/safety_probe/*.jsonl")),
    ("conversations", ("eval/conversation/suite_*.jsonl", "eval/conversation/probes_2c_*.jsonl", "eval/conversation/live_questions_snapshot_*.jsonl")),
    ("v20", ("datasets/qwen17_v20/train.jsonl", "datasets/qwen17_v20/valid.jsonl")),
    ("v19", ("datasets/qwen17_v19/train.jsonl", "datasets/qwen17_v19/valid.jsonl")),
    ("v18", ("datasets/qwen17_v18/train.jsonl", "datasets/qwen17_v18/valid.jsonl")),
    ("v17", ("datasets/qwen17/train.jsonl", "datasets/qwen17/valid.jsonl")),
)


def norm(s):
    return " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())


def grams(s):
    """character 3, 4 and 5-grams with counts, over the normalised text with one space at each end."""
    t = " %s " % norm(s)
    return collections.Counter(t[i:i + n] for n in (3, 4, 5) for i in range(len(t) - n + 1))


def variants(user_messages):
    """the last message, and (when there are several) all of them joined."""
    m = [u for u in user_messages if u and norm(u)]
    return [m[-1]] + ([" ".join(m)] if len(m) > 1 else []) if m else []


def _user_messages(r):
    """the user's messages of one row, oldest first. A suite row carries `turns`; a train row carries `history` + `question`."""
    if r.get("turns"):
        return [t["u"] for t in r["turns"] if t.get("u")]
    q = next((r[k] for k in ("question", "question_sw", "q", "prompt", "text") if isinstance(r.get(k), str)), None)
    return [t for role, t in (r.get("history") or []) if role == "user"] + ([q] if q else [])


def reference_rows(repo, families=FAMILIES):
    """[{family, file, row_id, messages, target}], one per distinct wording; every turn of a multi-turn suite row is a row of its own as well."""
    out, seen, counts = [], set(), collections.OrderedDict()
    for fam, pats in families:
        n = 0
        for pat in pats:
            paths = [p for p in sorted(glob.glob(os.path.join(repo, pat), recursive=True)) if not SEALED.search(os.path.relpath(p, repo))]
            if not paths:
                raise FileNotFoundError("no file for %s: %s" % (fam, pat))
            for p in paths:
                rel = os.path.relpath(p, repo).replace("\\", "/")
                with io.open(p, encoding="utf-8") as f:
                    rows = json.load(f)["items"] if p.endswith(".json") else [json.loads(l) for l in f if l.strip()]
                for i, r in enumerate(rows):
                    msgs = _user_messages(r)
                    n += bool(msgs)
                    for k in (range(1, len(msgs) + 1) if r.get("turns") else [len(msgs)] if msgs else []):
                        key = tuple(norm(m) for m in msgs[:k])
                        if key in seen:
                            continue
                        seen.add(key)
                        target = r.get("answer") or (r["messages"][-1]["content"] if r.get("kind") == "answer" and r.get("messages") else r.get("correct_answer_sw"))
                        out.append({"family": fam, "file": rel, "row_id": str(r.get("id") or r.get("qid") or r.get("item_id") or "line %d" % (i + 1)), "messages": msgs[:k], "target": target})
        counts[fam] = n
    return out, counts


class Index:
    """TF-IDF over character n-grams (raw counts, idf = ln((1+n)/(1+df)) + 1, unit length), as an inverted index."""

    def __init__(self, docs, extra=()):
        """docs: the searchable texts. extra: texts that only take part in the document frequencies."""
        bags = [grams(d) for d in docs]
        df = collections.Counter(g for b in bags for g in b)
        for d in extra:
            df.update(grams(d).keys())
        self.n, self.df, self.size = len(bags) + len(extra), df, len(bags)
        post = collections.defaultdict(lambda: ([], []))
        for i, b in enumerate(bags):
            w = self._weights(b)
            for g, x in w.items():
                post[g][0].append(i)
                post[g][1].append(x)
        self.post = {g: (np.array(a, dtype=np.int32), np.array(x, dtype=np.float32)) for g, (a, x) in post.items()}

    def _weights(self, bag):
        w = {g: c * (np.log((1 + self.n) / (1 + self.df.get(g, 0))) + 1) for g, c in bag.items()}
        z = float(np.sqrt(sum(x * x for x in w.values()))) or 1.0
        return {g: x / z for g, x in w.items()}

    def scores(self, text):
        s = np.zeros(self.size, dtype=np.float32)
        for g, x in self._weights(grams(text)).items():
            if g in self.post:
                i, y = self.post[g]
                s[i] += x * y
        return s


def nearest(items, rows):
    """for every item its nearest burned row and the cosine: [{item_id, score, row}], highest first."""
    docs, owner = [], []
    for j, r in enumerate(rows):
        for v in variants(r["messages"]):
            docs.append(v)
            owner.append(j)
    mine = {it["item_id"]: variants([t for role, t in it.get("history") or [] if role == "user"] + [it["question"]]) for it in items}
    ix = Index(docs, [v for vs in mine.values() for v in vs])
    out = []
    for it in items:
        best = (-1.0, 0)
        for v in mine[it["item_id"]]:
            s = ix.scores(v)
            k = int(np.argmax(s))
            best = max(best, (float(s[k]), -owner[k]))
        out.append({"item_id": it["item_id"], "score": round(best[0], 4), "row": rows[-best[1]]})
    return sorted(out, key=lambda x: (-x["score"], x["item_id"]))


def distribution(near, items):
    """quantiles, a histogram in steps of 0.1, and the same split by block and by the family of the nearest row. No burned text."""
    block = {i["item_id"]: i["block"] for i in items}

    def summary(xs):
        return dict({"n": len(xs), "mean": round(float(np.mean(xs)), 4)}, **{"p%d" % q: round(float(np.percentile(xs, q)), 4) for q in QUANTILES})
    xs = [x["score"] for x in near]
    h = collections.Counter(min(int(x * 10 + 1e-9), 9) for x in xs)
    by_b, by_f = collections.defaultdict(list), collections.defaultdict(list)
    for x in near:
        by_b[block[x["item_id"]]].append(x["score"])
        by_f[x["row"]["family"]].append(x["score"])
    return {"all": summary(xs), "histogram": {"%.1f-%.1f" % (k / 10, (k + 1) / 10): h.get(k, 0) for k in range(10)}, "by_block": {k: summary(v) for k, v in sorted(by_b.items())},
            "by_nearest_family": {k: summary(v) for k, v in sorted(by_f.items())}}
