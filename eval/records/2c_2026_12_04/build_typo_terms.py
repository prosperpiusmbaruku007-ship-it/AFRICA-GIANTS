# -*- coding: utf-8 -*-
"""Regenerates chike/core_v2/typo_terms_frozen.json (OPTION A of the 2c measurement, founder 2026-12-04): every single-edit variant of the named terms, minus collisions with the repo's corpora vocabulary.
The vocabulary is built from the AUTHORED and served text (training/eval corpora, locked facts, the served index), NEVER from the conversation suite (it contains generated typos, which would mark a typo as a
real word) and never from the hold-out. Deterministic: the same repo state gives the same file.
    python scripts/build_typo_terms.py [--check]      (--check exits 1 if the committed file differs from a fresh build)"""
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, REPO)
from chike.core_v2 import policy, typo_terms as T  # noqa: E402

WORD = re.compile(r"[a-zà-ÿ']+")


def vocabulary():
    words = set()
    files = (glob.glob(os.path.join(REPO, "datasets", "**", "*.jsonl"), recursive=True) + glob.glob(os.path.join(REPO, "eval", "accuracy_gate", "*.jsonl"))
             + glob.glob(os.path.join(REPO, "eval", "refusal_gate", "*.jsonl")) + [os.path.join(REPO, "scripts", "locked_facts.json")])
    for f in files:
        try:
            txt = open(f, encoding="utf-8", errors="ignore").read().lower()
        except OSError:
            continue
        words.update(WORD.findall(txt))
    return words


def supported_words():
    out = set()
    for t in policy._SUPPORTED_TERMS:
        for w in re.split(r"[^a-z]+", t.replace("\\s", " ").replace("?", "")):
            if len(w) >= 3:
                out.add(w)
    return out


def build():
    gen = T.generate()
    vocab = vocabulary()
    kept, removed = T.filter_collisions(gen, vocab, supported_words())
    return {"terms": list(T.TERMS), "generated": len(gen), "removed_collisions": dict(sorted(removed.items())), "variants": sorted(kept), "owner": dict(sorted(kept.items()))}


def main():
    new = build()
    out = T.FROZEN
    if "--check" in sys.argv:
        old = json.load(open(out, encoding="utf-8"))
        same = old == new
        print("typo list", "MATCHES a fresh build" if same else "DIFFERS from a fresh build")
        return 0 if same else 1
    json.dump(new, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"generated {new['generated']}, removed as collisions {len(new['removed_collisions'])}, kept {len(new['variants'])} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
