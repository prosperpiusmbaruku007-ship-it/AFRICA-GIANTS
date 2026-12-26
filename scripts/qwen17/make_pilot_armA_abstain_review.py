# -*- coding: utf-8 -*-
"""docs/review/pilot_armA_abstain_renders_review_v2.md: 20 random arm A abstain renders (fixed seed) in batches of 10, with an empty verdict field.
Non-sealed only (v20 train rows re-shown with extra index rows). Verdicts are the founder's; nothing is recorded here by the assistant."""
import collections
import io
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, REPO)
import build_pilot_v21p as BP  # noqa: E402

OUT = os.path.join(REPO, "docs", "review", "pilot_armA_abstain_renders_review_v2.md")
SEED = 20261226


def render():
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts, keys, _ = build_fact_texts()
    T = dict(zip(keys, texts))
    rows = [r for r in BP.jl(os.path.join(BP.ARM_DIRS["A"], "train.jsonl")) if r["pilot_kind"] in ("P3_abstain_k2", "P4_abstain_k3")]
    rng = random.Random(SEED)
    sheet = sorted(rng.sample(rows, 20), key=lambda r: r["id"])
    md = ["# Pilot arm A: abstain renders review, v2 (2026-12-26)", "",
          "> **ON HOLD (the pilot is not run or approved).** Non-sealed only. After the advisor's review of the first 102 renders (3 of 20 random un-replaced renders were bad: automatic same-topic distractor selection is about 85-90%% reliable), "
          "**every ADDED fact of arm A's %d abstain renders (P3 2-fact, P4 3-fact) is drawn from a DIFFERENT topic family than the question** (payroll / labour, tax, business / corporate; `scripts/qwen17/non_answering.py`), the original row's fact stays, and the base rows whose own fact was read BAD or AMBIGUOUS are dropped. "
          "This sheet is **20 random renders (seed %d) in 2 batches of 10**." % (len(rows), SEED), "",
          "Per row reply **OK** (no shown fact answers the question) or **BAD: which fact**. An ADDED fact is marked.", ""]
    for b in range(0, len(sheet), 10):
        md += ["## Batch %d of %d" % (b // 10 + 1, (len(sheet) + 9) // 10), ""]
        for r in sheet[b:b + 10]:
            added = set(r.get("pilot_extra_keys") or [])
            md += ["### `%s` (%s, source row `%s`)" % (r["id"], r["pilot_kind"], r["pilot_src_id"]), "- **Question:** " + r["question"], "- **Label:** ABSTAIN (`covers = false`)"]
            for n, f in enumerate(BP.shown(r), 1):
                k = next((kk for kk in added if T.get(kk) == f), None)
                md.append("- **Fact %d%s:** %s" % (n, " (ADDED, `%s`)" % k if k else " (the original row's fact)", f.replace("\n", " ")))
            md += ["- **Founder verdict:** ", ""]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    text = render()
    if "--check" in sys.argv:
        sys.exit(0 if io.open(OUT, encoding="utf-8", newline="").read() == text else 1)
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(text)
    print(text.count("Founder verdict"), "rows")
