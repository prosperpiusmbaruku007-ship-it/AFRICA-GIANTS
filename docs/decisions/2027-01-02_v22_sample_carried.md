# v22: the founder's 30 approvals carry to the next build

**Decided 2027-01-02 by the founder with the advisor.** The DEV author must not read this file.

**The decision.** The founder read the 30 rows drawn from build `57078d0fba1106fcde7d9effc847b3dc94c716ca929da0f66f1c97553be96419` (train `9a0cd2419520530c72b6daee2c35c4ec376ef5325a993ae3697a26cbc263950e`) and approved them, row 15 (`v21_9e92b8aadf24`) with a new reply. No new rows are drawn: the approval carries to the next build, **because the only change is one row that the advisor and the founder both read and signed.**

**What the gate accepts** (`scripts/qwen17/v22_sample.py gate`, gate 6 of `v22_gates.py`). A carried sample passes only if all of this holds:
1. Put the old line of the changed row back, and the file is build `57078d0f`, byte for byte (sha256). So no other row was changed, added, removed or moved.
2. The changed row is exactly the row on its signed sheet, and its prompt is the one it had.
3. The record names this build, and the founder approved it, with a date.
4. The audit has 0 failures on the **new** build, and the 30 ids and verdicts pass the unchanged R50 rule on the **old** one.

Any later build breaks point 3 and needs a new decision. Tests: `test_the_approval_carries_when_only_a_signed_row_changed`, `test_the_approval_does_not_carry_past_anything_else`.

**In force, 2027-01-02.** New build: dataset `f9adb31c15c58f927f6dcaf13a967606303b898a59276db40c2593d7efeb5acd`, train `ce17c59078d7c601499365c7b0e2c086c13be6468fbf283159a2d914eaf08880`.

**Row 15.** The first approved text failed two checks of the build: A17 (singular for plural; a signature may set it aside) and A12 (the reply must keep the fact sentence that answers; no signature may). The advisor approved and the founder signed a text in the fact's own words (sheet 25, card 2). It passes with nothing set aside.

**The real diff against train `9a0cd241`:** 15,752 rows in both, the same ids in the same order, the same questions. One line differs. In it the prompt is the same; the reply changes, and so do the record fields of the row (source, origin, sheet, card), which are not trained on.

**Record:** `docs/founder_sample_v22_30_carried.json`; the 30 verdicts in `docs/founder_sample_v22_30.json`.
