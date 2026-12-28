# v21 DEV set (track T4): DRAFT for review, NOT frozen (2026-12-28)

**What it is.** 704 authored items, 1,572 prompts (each writer item in the 1, 2 and 3-fact shape; frames once), per master-plan section D. Source: `eval/dev_v21_full/bank/`; builder `build_dev_v21_full.py` (G0-gated; it writes nothing if any check fails); checks in `dev_v21_full_lib.py`; tests `tests/test_dev_v21_full.py`. Sizes, register and overlap: `composition.json`, `overlap_report.json`.

**What must happen before the freeze**
1. Verdicts on `docs/review/v21_dev_full_review.md`: all 100 ABSTAIN and 41 PARTIAL items in full, 30 random answer items; 171 items, 5 batches.
2. The 26 WAITING items (two for each of T1's 13 draft facts, `waiting_items.json`) join only after T1's index freeze: then their expected values are taken from the frozen text and the overlap guards are re-run. They are in no prompt today.
3. Rebuild against the frozen index: an item whose own fact or added fact changed text is read again.

**Label rules used**
- ABSTAIN: the item's own fact is a hand-picked same-topic near-miss (this is what needs the full human read); every ADDED fact comes from a different topic family and passes the non-answering rule. The author read all 100 with their facts and replaced five near-misses or questions whose fact allowed an inferred answer.
- PARTIAL: covered part(s) from the shown fact, exactly one missing-part line. Its TWIN asks only what the same fact covers and must carry no "Sina taarifa" line.
- Expected values are strings present in the item's fact; compute items are re-evaluated from an expression whose rates or fixed amounts are present in the fact.

**Limits, stated**
- Section D asks for an author who has read none of the burned sets. The author read the governing documents first, as instructed, and through them saw a few DEV r3 questions, 40 register-validation train questions, quoted fragments, and some v20 train rows (to match the served format). The overlap guards compare wording, not intent: 0 hits is a lower bound on independence.
- The register shares are the detector's verdicts, not a measurement of real traffic.
- Both the questions and the checks have one author. The human read is the independent check.
