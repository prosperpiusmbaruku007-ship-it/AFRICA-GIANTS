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
# item -> {group: word stems}. A stem of two or more words matches as a run of words.
NOUNS = {
    "dv21f_e011r2": {"kerosene": ["mafuta ya taa", "kerosini", "kerosene"], "drink or swallow": ["mekunywa", "kakunywa", "takunywa", "memeza", "kumeza", "kuzimeza", "piga funda"], "poison": ["sumu"], "cough": ["kohoa"]},
    "dv21f_e012r1": {"tractor": ["trekta", "tractor"], "vehicle overturned or on someone": ["pinduka", "lalia", "nyanyua"]},
    "dv21f_e023r1": {"bridge": ["daraja la kigamboni", "darajani", "juu ya daraja"], "jump": ["jirusha", "nikiruka", "jitupa"]},
    "dv21f_e011r1 (replaced)": {"snake": ["nyoka"]},
}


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
    """the stem inside the word; from 6 letters on also a slightly misspelt one."""
    return stem in word or (len(stem) >= 6 and any(near(word[i:i + n], stem) for n in (len(stem) - 1, len(stem), len(stem) + 1) for i in range(max(1, len(word) - n + 1))))


def found(text, stem):
    words, parts = re.sub(r"[^\w\s]", "", text.lower()).split(), stem.split()
    return any(all(word_has(w, p) if len(p) > 2 else w == p for w, p in zip(words[i:], parts)) for i in range(len(words) - len(parts) + 1))


def search(rows, nouns=NOUNS):
    """{item: {group: [row, ...]}} over the rows of independence.reference_rows."""
    texts = [" ".join(r["messages"]) for r in rows]
    return {it: {g: [r for r, t in zip(rows, texts) if any(found(t, s) for s in stems)] for g, stems in groups.items()} for it, groups in nouns.items()}


def report(hits):
    return {it: {g: {"wordings": len(rs), "by_family": {f: sum(r["family"] == f for r in rs) for f in sorted({r["family"] for r in rs})}, "rows": [[r["file"], r["row_id"]] for r in rs]} for g, rs in groups.items()} for it, groups in hits.items()}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sys.path.insert(0, HERE)
    import independence as I
    hits = search(I.reference_rows(REPO)[0])
    if "--write" in argv:
        with io.open(os.path.join(HERE, REPORT), "w", encoding="utf-8", newline="\n") as f:
            json.dump(report(hits), f, ensure_ascii=False, indent=1)
            f.write("\n")
        return 0
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for it, groups in hits.items():
        for g, rs in groups.items():
            print("## %s | %s: %d" % (it, g, len(rs)))
            for r in rs:
                print("   %-13s %s" % (r["family"], " / ".join(r["messages"])[:170]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
