# -*- coding: utf-8 -*-
"""Derive scripts/qwen17/a10_valid_df_v19era.json: the A10 rarity table (word -> number of distinct sentences holding it) of the index the base VALID rows were written against (founder, 2026-12-21, option 1).
The index is the 373-row served index of commit 8a6f345 (the state before v20), read from GIT, never from eval/. The verified sources are the ones the builder loads today (statements are sources; the table is the same shape as audit_dataset._df).
    python scripts/qwen17/make_a10_valid_df.py        # writes the file and prints its sha256 (paste it into audit_dataset.A10_VALID_DF_SHA256)"""
import collections
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "a10_valid_df_v19era.json")
OUT_CURRENT = os.path.join(HERE, "a10_current_df.json")
INDEX_COMMIT = "8a6f345"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.environ["CHIKE_V19_SOURCES"] = "1"
    os.chdir(REPO)
    for p in (HERE, os.path.join(REPO, "scripts"), REPO):
        sys.path.insert(0, p)
    import build_dataset as B
    import audit_dataset as AD
    texts = json.loads(subprocess.check_output(["git", "show", INDEX_COMMIT + ":kaggle/rag_facts_text.json"]).decode("utf-8"))
    assert len(texts) == 373, len(texts)
    c = collections.Counter()
    for t in texts + [s["text"] for s in B.SOURCES.values()]:
        for sent in AD._sent_split(t):
            for w in B._words6(sent):
                c[w] += 1
    doc = {"what": "A10 rarity table for the frozen VALID split: the 373-row served index of git %s plus the verified sources the builder loads (founder decision 2026-12-21, option 1)" % INDEX_COMMIT, "index_commit": INDEX_COMMIT, "index_rows": len(texts), "df": dict(sorted(c.items()))}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=0, sort_keys=False)
    print("valid table", hashlib.sha256(open(OUT, "rb").read()).hexdigest(), len(c))
    # THE CURRENT TABLE (A10 on train / new rows): a function of COMMITTED inputs only. The served-index texts (build_dataset.FACT_TEXTS) plus the verified sources of the approved statements; the `sv:` sources that w6_gen.register_served_sources
    # adds DURING a build are trimmed COPIES of served-index text, so counting them double-counted the index and made the build-time audit see a different (higher) rarity table than the standalone audit (2026-12-22: 44 added sources changed 395 words).
    cur = collections.Counter()
    for t in list(B.FACT_TEXTS) + [x["text"] for x in B.SOURCES.values() if x.get("kind") != "served_trimmed" and not x["id"].startswith("sv:")]:
        for sent in AD._sent_split(t):
            for w in B._words6(sent):
                cur[w] += 1
    doc2 = {"what": "A10 rarity table for train and new rows: served-index texts (FACT_TEXTS) + verified sources of the approved statements, WITHOUT the derived sv: trimmed copies. Regenerate with scripts/qwen17/make_a10_valid_df.py; tests/test_a10_valid_df.py fails if it drifts from the committed inputs.", "index_rows": len(B.FACT_TEXTS), "df": dict(sorted(cur.items()))}
    with open(OUT_CURRENT, "w", encoding="utf-8", newline=chr(10)) as f:
        json.dump(doc2, f, ensure_ascii=False, indent=0)
    print("current table", hashlib.sha256(open(OUT_CURRENT, "rb").read()).hexdigest(), len(cur))


if __name__ == "__main__":
    main()
