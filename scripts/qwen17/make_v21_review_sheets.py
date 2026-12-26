# -*- coding: utf-8 -*-
"""Two review sheets (non-sealed): docs/review/an11_abstain_rows_review.md (the 14 other AN11 abstain rows of v19 / v20 train, one batch of 14) and docs/review/partial_valid_candidates.md (the 15 valid-split candidates
for the partial-coverage scoring overlay: `q18_09657` + the 14 broad-heuristic gold-FALSE multi-part rows, batches of 10). Verdict fields are empty; verdicts are the founder's and advisor's. The valid file is only READ.
Run: python -I scripts/qwen17/make_v21_review_sheets.py   (--check compares with the committed sheets)"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
RUN = os.path.join(REPO, "eval", "results", "runs", "qwen17_v20_vllm_awq_20261224T152557Z", "eval_out_gpu0", "valid_predictions_vllm_awq.json")
FACTS = re.compile(r"UKWELI ULIOTHIBITISHWA \(tumia hivi TU\):\n(.*?)\n\nToa JSON", re.S)
NL = chr(10)


def jl(p):
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()]


def facts(r):
    m = FACTS.search(r["messages"][1]["content"])
    return [re.sub(r"^\d+\.\s*", "", x.strip()) for x in (m.group(1).split(NL) if m else []) if x.strip()]


def an11():
    d = json.load(io.open(os.path.join(REPO, "docs", "v21_do_not_carry_rows.json"), encoding="utf-8"))
    skip = set(d["clear_bad_abstain_do_not_carry"]) | {"q17_15454"}
    ids = [i for i in d["rule_family_note"]["AN11_abstain_ids_in_v19_v20_train"] if i not in skip]
    rows = {}
    for ds in ("v20", "v19"):
        for r in jl(os.path.join(REPO, "datasets", "qwen17_" + ds, "train.jsonl")):
            if r["id"] in ids and r["id"] not in rows:
                rows[r["id"]] = (ds, r)
    assert len(ids) == 14 and len(rows) == 14, (len(ids), len(rows))
    md = ["# The other 14 AN11 abstain rows: review (2026-12-26)", "",
          "**Non-sealed only** (v19 / v20 train rows). AN11 = a qualifier the shown facts do not carry. Three AN11 rows were in the audit sample (`q17_15374`, `q17_15461` BAD; `q17_15454` BAD by the advisor's later decision: the general 5-year record rule answers it). "
          "Per row reply **OK-ABSTAIN** (no shown fact answers) or **BAD-LABEL** (a shown fact answers) or **AMBIGUOUS**. One batch of 14.", "", "## Batch 1 of 1", ""]
    for n, i in enumerate(sorted(ids), 1):
        ds, r = rows[i]
        md += ["### %d. `%s` (%s train)" % (n, i, ds), "- **Question:** " + r["question"], "- **Label:** ABSTAIN (`covers = false`)"]
        for k, f in enumerate(facts(r), 1):
            md.append("- **Shown fact %d:** %s" % (k, f.replace(NL, " ")))
        md += ["- **Founder verdict:** ", ""]
    return NL.join(md) + NL


def partial():
    d = json.load(io.open(os.path.join(REPO, "eval", "controls", "v21_phase0", "partial_coverage_impact_out.json"), encoding="utf-8"))
    ids = ["q18_09657"] + d["valid"]["broad_heuristic_multi_part__gold_covers_false"]["ids"]
    assert len(ids) == 15
    valid = {r["id"]: r for r in jl(os.path.join(REPO, "datasets", "qwen17_v20", "valid.jsonl"))}
    preds = json.load(io.open(RUN, encoding="utf-8"))["predictions"]
    md = ["# Valid-split candidates for the partial-coverage scoring overlay (2026-12-26)", "",
          "**Non-sealed (the valid split).** The valid file stays byte for byte; a confirmed partial row is relabelled ONLY in a scoring overlay (covers true, the gold answer being the covered part plus one S1 line). "
          "These are the 15 candidates: `q18_09657` (the strict detector's gold-FALSE partial) and the 14 gold-FALSE rows the broad heuristic found. Per row reply **PARTIAL** (some part of the question is answered by a shown fact and another part is not: relabel in the overlay), "
          "**NOT-PARTIAL** (no shown fact answers any part: the abstain label stands) or **AMBIGUOUS**. Batches of 10.", ""]
    for b in range(0, len(ids), 10):
        md += ["## Batch %d of %d" % (b // 10 + 1, (len(ids) + 9) // 10), ""]
        for n, i in enumerate(ids[b:b + 10], b + 1):
            r = valid[i]
            md += ["### %d. `%s` (rule %s, topic %s)" % (n, i, r.get("rule_id"), r.get("topic")), "- **Question:** " + r["question"], "- **Gold label:** ABSTAIN (`covers = false`)"]
            for k, f in enumerate(facts(r), 1):
                md.append("- **Shown fact %d:** %s" % (k, f.replace(NL, " ")))
            md += ["- v20's prediction: `%s`" % str(preds.get(i))[:160].replace(NL, " "), "- **Founder verdict:** ", ""]
    return NL.join(md) + NL


OUTS = {"an11_abstain_rows_review.md": an11, "partial_valid_candidates.md": partial}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    bad = 0
    for fn, f in OUTS.items():
        p = os.path.join(REPO, "docs", "review", fn)
        text = f()
        if "--check" in sys.argv:
            bad += 0 if io.open(p, encoding="utf-8", newline="").read() == text else 1
        else:
            io.open(p, "w", encoding="utf-8", newline=NL[0]).write(text)
            print(fn, text.count("Founder verdict"), "rows")
    sys.exit(1 if bad else 0)
