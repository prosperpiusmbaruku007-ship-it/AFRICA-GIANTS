# -*- coding: utf-8 -*-
"""The founder's 2026-12-16 request: self-review a seeded random 120 of the NEW v19 answer rows BEFORE rebuilding. The draw (seed 20261216) was made on the committed build ede9b1b (dataset sha 506ce8e81d8e) and is reproduced here;
the reading itself was by hand, and its findings (defect type -> ids) are in eval/results/v19_self_review_2026_12_16.json. Run against the old build: `git show ede9b1b:datasets/qwen17_v19/train.jsonl` into a folder and pass it as argv[1].
    python eval/controls/draw_v19_review_sample_2026_12_16.py <dir with train.jsonl and valid.jsonl>"""
import json
import os
import random
import sys

SEED = 20261216


def main(d):
    rows = []
    for sp in ("train", "valid"):
        for l in open(os.path.join(d, sp + ".jsonl"), encoding="utf-8"):
            r = json.loads(l)
            if r["kind"] == "answer" and str(r["id"]).startswith("q19_"):
                rows.append(r)
    rows.sort(key=lambda r: r["id"])
    pick = random.Random(SEED).sample(rows, 120)
    print(json.dumps([r["id"] for r in pick]))


if __name__ == "__main__":
    main(sys.argv[1])
