# -*- coding: utf-8 -*-
"""docs/review/pilot_armA_abstain_renders_review.md: every arm A abstain render (P3 / P4) whose ADDED fact was replaced under the non-answering rule, plus a random 20 of the rest (fixed seed), in batches of 10, with an empty verdict field.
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

OUT = os.path.join(REPO, "docs", "review", "pilot_armA_abstain_renders_review.md")
SEED = 20261226


def render():
    from scripts.precompute_rag_embeddings import build_fact_texts
    texts, keys, _ = build_fact_texts()
    T = dict(zip(keys, texts))
    rows = [r for r in BP.jl(os.path.join(BP.ARM_DIRS["A"], "train.jsonl")) if r["pilot_kind"] in ("P3_abstain_k2", "P4_abstain_k3")]
    rep = [r for r in rows if r.get("pilot_added_fact_replaced")]
    rest = [r for r in rows if not r.get("pilot_added_fact_replaced")]
    rng = random.Random(SEED)
    pick = sorted(rng.sample(rest, 20), key=lambda r: r["id"])
    sheet = rep + pick
    md = ["# Pilot arm A: abstain renders review (2026-12-26)", "",
          "> **ON HOLD (the pilot is not run or approved).** Non-sealed only. Arm A adds %d abstain renders (P3: v20 one-fact abstain wordings shown with 2 facts, P4: with 3). Every added fact was checked with the non-answering rule (`scripts/qwen17/non_answering.py`); "
          "**%d renders had an added fact REPLACED** (it was flagged: it answers or may answer the question) and all %d are below, plus a random 20 of the other %d (seed %d), %d rows in batches of 10." % (len(rows), len(rep), len(rep), len(rest), SEED, len(sheet)), "",
          "Per row reply **OK** (no shown fact answers the question) or **BAD: which fact**. An ADDED fact is marked; for a replaced render the fact it replaced is named." , ""]
    for b in range(0, len(sheet), 10):
        md += ["## Batch %d of %d" % (b // 10 + 1, (len(sheet) + 9) // 10), ""]
        for r in sheet[b:b + 10]:
            added = set(r.get("pilot_extra_keys") or [])
            md += ["### `%s` (%s, source row `%s`, %s)" % (r["id"], r["pilot_kind"], r["pilot_src_id"], "ADDED FACT REPLACED" if r.get("pilot_added_fact_replaced") else "random of the unreplaced"), "- **Question:** " + r["question"], "- **Label:** ABSTAIN (`covers = false`)"]
            for n, f in enumerate(BP.shown(r), 1):
                k = next((kk for kk in added if T.get(kk) == f), None)
                md.append("- **Fact %d%s:** %s" % (n, " (ADDED, `%s`)" % k if k else " (the original row's fact)", f.replace("\n", " ")))
            if r.get("pilot_replaced_from"):
                md.append("- Replaced added fact(s): " + ", ".join("`%s`" % k for k in r["pilot_replaced_from"]))
            md += ["- **Founder verdict:** ", ""]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    text = render()
    if "--check" in sys.argv:
        sys.exit(0 if io.open(OUT, encoding="utf-8", newline="").read() == text else 1)
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(text)
    print(text.count("Founder verdict"), "rows")
