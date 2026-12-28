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

## Follow-up, 2026-12-28 (founder's reply to the T4 report)
- **Own-fact position.** In the 2-fact shape PARTIAL was 27/14 and its twins 14/27; both are now 21/20. `compute` in the 3-fact shape was 12/13/15 and is now 14/13/13. Fact ORDER changed only: 134 prompts, every fact set the same. `position_problems` stops the build when any block and shape has a gap above 2; planted test.
- **Independence beyond wording.** `independence.py`: character 3-5-gram TF-IDF cosine, no model, all 730 authored wordings (704 items + 26 WAITING) against 20,200 distinct burned wordings (v17-v20 train and valid, DEV r3, gate, hold-outs, conversations; nothing sealed opened). Nearest-row score: median 0.393, p90 0.565, p95 0.625, p99 0.779, max 0.882; 19 items at 0.7 or above. Scores and row ids for every item: `independence_report.json`.
- The 30 highest pairs are the last section of the review sheet, with empty verdict fields. That section quotes burned rows (including gate and hold-out text), so nobody who authors v21 data should read it.
- It is still a surface measure: a paraphrase in wholly different words scores low.
- **Freeze needs 171 item verdicts + 30 pair verdicts**, then T1's index freeze for the WAITING items.

## Rewrite of dv21f_y012 (founder, 2026-12-28)
- `dv21f_y012` -> **`dv21f_y012r1`** (`bank/replaced.txt`, `replaced_items.json`): same fact `VAT_zero_rated_vs_exempt_input_VAT`, same block and shapes, lead still "Hapana". The question is now two traders and a wrong belief that both get the VAT back. Score 0.872 -> 0.229 (nearest v20 `q20_01341`); 0 overlap hits. The two added facts differ, because they are drawn by item id.
- A first rewrite ("is zero-rated the same as exempt?") passed every guard at 0.475 and was rejected by reading: v20 train `q20_01330` asks exactly that. **So a score near the median can still hide the same question; the 30-pair cut does not catch such cases.**
- Pair list: `dv21f_y012` left, `dv21f_v018` (0.636, v20 `q17_11363`) entered as the 30th; the other 29 are unchanged. Items at 0.7 or above: 18.
