# v22: the founder's 30 approvals carry to the next build

**Decided 2027-01-02 by the founder with the advisor.** The DEV author must not read this file.

**The decision.** The founder read the 30 rows drawn from build `57078d0fba1106fcde7d9effc847b3dc94c716ca929da0f66f1c97553be96419` (train `9a0cd2419520530c72b6daee2c35c4ec376ef5325a993ae3697a26cbc263950e`) and approved them, row 15 (`v21_9e92b8aadf24`) with a new reply. No new rows are drawn: the approval carries to the next build, **because the only change is one row that the advisor and the founder both read and signed.**

**What the gate accepts** (`scripts/qwen17/v22_sample.py gate`, gate 6 of `v22_gates.py`). A carried sample passes only if all of this holds:
1. Put the old line of the changed row back, and the file is build `57078d0f`, byte for byte (sha256). So no other row was changed, added, removed or moved.
2. The changed row is exactly the row on its signed sheet, and its prompt is the one it had.
3. The record names this build, and the founder approved it, with a date.
4. The audit has 0 failures on the **new** build, and the 30 ids and verdicts pass the unchanged R50 rule on the **old** one.

Any later build breaks point 3 and needs a new decision. Tests: `test_the_approval_carries_when_only_a_signed_row_changed`, `test_the_approval_does_not_carry_past_anything_else`.

**Status: not in force yet.** The approved text of row 15 fails two checks of the build:
- **A17** (the reply's words are not the fact's: singular for plural). A signed reading may set this aside.
- **A12** (a question with two parts must keep the fact sentence that answers it). **No signature may set this aside.**

So row 15 waits for a text that passes. The verdicts and the carry record are written with that build.
