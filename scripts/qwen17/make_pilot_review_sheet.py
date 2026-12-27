"""Writes docs/review/pilot_samples_for_review_v2.md (the first sheet is archived as pilot_samples_for_review_v1_superseded.md): the two 30-row pilot samples (arm A, arm B), the same rows the gate expects
(docs/founder_sample_pilot_<arm>.json), in batches of 10, with an empty verdict field per row. Reads only the committed sample sheets;
nothing sealed. The assistant never records verdicts."""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "review", "pilot_samples_for_review_v2.md")


def blocks(arm):
    md = io.open(os.path.join(ROOT, "docs", "founder_sample_pilot_%s.md" % arm), encoding="utf-8").read()
    rec = json.load(io.open(os.path.join(ROOT, "docs", "founder_sample_pilot_%s.json" % arm), encoding="utf-8"))
    ids = list(rec["original_draw"]["ids"]) if rec.get("mode") == "frozen_draw_minus_rejected" else [p["id"] for p in rec["picks"]]      # the sheet the advisor read is the ORIGINAL draw (30)
    parts = re.split(r"(?m)^(?=### \d+\. `)", md)[1:]
    out = []
    for p in parts:
        m = re.match(r"### (\d+)\. `([^`]+)`", p)
        body = re.sub(r"\n*VERDICT:[^\n]*\n*$", "", p.rstrip() + "\n").rstrip()
        out.append((m.group(2), body))
    assert [i for i, _ in out] == ids and len(ids) == 30, "sheet and json disagree"
    return out


def render():
    s = ["# Pilot training samples for review, v2 (2026-12-27): 30 TRAIN rows per arm", "",
         "> **ON HOLD (founder, 2026-12-25 evening): do not approve these samples and do not run the pilot.** Arm A reuses v20's abstain wordings; the abstain-label audit (`docs/decisions/2026-12-26_abstain_label_audit.md`) decides whether those labels are sound.", "",
         "**Non-sealed only.** Redrawn 2026-12-27 on the advisor's decision: the first draw covered train + valid and held only 6 (A) and 1 (B) pilot train rows. These are 30 rows per arm drawn from the arm's TRAIN file only (the 1,104 new rows; valid is v20's byte for byte and was approved in the v20 round), stratified over P1-P4 (A) or topic (B), the SAME rows the pilot gate expects (`docs/founder_sample_pilot_A.json`, `_B.json`); "
         "recording is still done with `python scripts/qwen17/pilot_gate.py record` on your reply. A rebuild voids a sample. Reply per row **approve** or **reject: reason**.", ""]
    for arm in ("A", "B"):
        rows = blocks(arm)
        s += ["## Arm %s (%s)" % (arm, "one-fact answers + abstains, P1-P4" if arm == "A" else "two-fact control"), ""]
        for b in range(3):
            s += ["### Arm %s, batch %d of 3" % (arm, b + 1), ""]
            for i, body in rows[b * 10:(b + 1) * 10]:
                body = re.sub(r"^### ", "#### ", body)
                s += [body, "- **Founder verdict:** ", ""]
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    text = render()
    if "--check" in sys.argv:
        sys.exit(0 if io.open(OUT, encoding="utf-8", newline="").read() == text else 1)
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(text)
