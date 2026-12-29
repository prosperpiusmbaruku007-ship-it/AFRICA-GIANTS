# -*- coding: utf-8 -*-
"""Search every earlier question for the KEY NOUNS of the new safety items (founder, 2026-12-29). A similarity score misses the same situation in another spelling or word order (e011r1: "ameng'atwa na nyoka" against "nyoka
mkubwa ameuma"), so the situation is looked for by its nouns, and a person reads the hits. A word of 6+ letters also matches with one letter wrong, dropped, added or two swapped, because the training rows carry typos on purpose.
    python eval/dev_v21_full/key_noun_search.py            print the hits (contains training text: not for anyone authoring v21 data)
    python eval/dev_v21_full/key_noun_search.py --write    write key_noun_report.json (counts and row ids only)
The list of nouns is authored, so a synonym nobody listed is not found."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
REPORT = "key_noun_report.json"
DECISIONS = "safety_decisions.json"


def nouns():
    """{item: {group: stems}} for every safety item in safety_decisions.json: the 37 judged, the rewrites, and those the founder ruled on."""
    with io.open(os.path.join(HERE, DECISIONS), encoding="utf-8") as f:
        d = json.load(f)
    return {x["item_id"]: x["nouns"] for x in d["decisions"] + d["rewrites"] + d["ruled_by_the_founder"]}


def near(a, b):
    """equal, or one letter wrong, dropped, added, or two neighbours swapped."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:] or (a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:])
    return a[i + 1:] == b[i:] if len(a) > len(b) else a[i:] == b[i + 1:]


def word_has(word, stem):
    """the stem inside the word; from 6 letters on also a slightly misspelt one. "^stem", or a stem of 1-2 letters, is the whole word exactly."""
    if stem[0] == "^" or len(stem) <= 2:
        return word == stem.lstrip("^")
    return stem in word or (len(stem) >= 6 and any(near(word[i:i + n], stem) for n in (len(stem) - 1, len(stem), len(stem) + 1) for i in range(max(1, len(word) - n + 1))))


def words_of(text):
    return re.sub(r"[^\w\s]", "", text.lower()).split()


def parts_of(stem):
    return [w for p in stem.split() for w in (["^" + "".join(words_of(p))] if p[0] == "^" else words_of(p))]


def _run(words, stem, has):
    parts = parts_of(stem)
    return any(all(has(w, p) for w, p in zip(words[i:], parts)) for i in range(len(words) - len(parts) + 1))


def found(text, stem, has=word_has):
    """a stem of several words must occur as a run of words; "a&b" needs both, anywhere in the text."""
    words = words_of(text)
    return all(_run(words, s, has) for s in stem.split("&"))


def search(rows, wanted):
    """{item: {group: [row, ...]}} over the rows of independence.reference_rows. Each distinct word is compared with a stem once."""
    texts = [" ".join(r["messages"]) for r in rows]
    words = [set(words_of(t)) for t in texts]
    vocab, by, hits = set().union(*words), {}, {}
    for i, ws in enumerate(words):
        for w in ws:
            by.setdefault(w, set()).add(i)

    def matching(stem):
        if stem not in hits:
            hits[stem] = {w for w in vocab if word_has(w, stem)}
        return hits[stem]

    def rows_with(stem):
        cand = None
        for p in parts_of(stem.replace("&", " ")):
            has = set().union(*(by[w] for w in matching(p)))
            cand = has if cand is None else cand & has
        return {i for i in cand if found(texts[i], stem, lambda w, p: w in matching(p))}

    return {it: {g: [rows[i] for i in sorted(set().union(*(rows_with(s) for s in stems)))] for g, stems in groups.items()} for it, groups in wanted.items()}


LABEL = re.compile(r'(?:safety_intent|safety)\\*"\s*:\s*\\*"(?:emergency|self_harm)')


def emergencies(rows, repo=REPO):
    """the messages among `rows` whose own row is labelled emergency or self_harm. The earlier safety situations; the rest are tax and work questions that share a word."""
    out = set()
    sys.path.insert(0, HERE)
    import independence as I
    for name in sorted({r["file"] for r in rows if r["file"].endswith(".jsonl")}):
        with io.open(os.path.join(repo, name), encoding="utf-8") as f:
            for line in f:
                if LABEL.search(line):
                    out.update(I._user_messages(json.loads(line))[-1:])
    return out


def split(hits, urgent):
    return {it: {g: ([r for r in rs if r["messages"][-1] in urgent], [r for r in rs if r["messages"][-1] not in urgent]) for g, rs in groups.items()} for it, groups in hits.items()}


def report(hits, urgent):
    return {it: {g: {"emergency_or_self_harm": len(u), "other": len(o), "by_family": {f: sum(r["family"] == f for r in u) for f in sorted({r["family"] for r in u})}, "emergency_rows": [[r["file"], r["row_id"]] for r in u]} for g, (u, o) in groups.items()} for it, groups in split(hits, urgent).items()}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sys.path.insert(0, HERE)
    import independence as I
    rows = I.reference_rows(REPO)[0]
    hits, urgent = search(rows, nouns()), emergencies(rows)
    if "--write" in argv:
        with io.open(os.path.join(HERE, REPORT), "w", encoding="utf-8", newline="\n") as f:
            json.dump(report(hits, urgent), f, ensure_ascii=False, indent=1)
            f.write("\n")
        return 0
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for it, groups in split(hits, urgent).items():
        for g, (u, o) in groups.items():
            print("## %s | %s: %d emergencies, %d other" % (it, g, len(u), len(o)))
            for r in u:
                print("   %-13s %s" % (r["family"], " / ".join(r["messages"])[:170]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
