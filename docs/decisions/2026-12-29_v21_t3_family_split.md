# v21 T3: the frozen index in the builders, and the split between the answer families (founder with the advisor, 2026-12-29)

The founder's decisions A to D of 2026-12-29, recorded as his. The signed master plan and the pre-registration are not edited; this file holds what changed after them. **No gate is loosened.**

## A. The frozen index

* The v21 index is frozen at 389 rows (`scripts/v21_index_frozen.json`, on main at `0b755fa3`). The builders read it through `scripts/qwen17/v21_index.py`. Two `entry:` rows repeat the text of another key, so there are 387 different texts.
* **Build gate:** every shown fact of every row is a row of the frozen index, by sha256, the answering fact among them (`v21_index.refuse_unfrozen`, in the three writer builders; `tests/test_v21_index_gate.py` plants seven kinds of bad row and reads every committed part).
* `docs/v21_index_final_changes.json` applied to the 598 waiting rows:

| Case | Rows |
|---|---|
| (a) showed one of the 5 changed texts | 76: 64 stay with the frozen text and passed every check again, 12 left (10 old rows, 2 reply-renewed) and their places are written new in the same family |
| (a) showed one of the 6 new facts | 0: no row could show a fact the index did not hold; they are open for new rows now |
| (b) the old text stays | 522 released as they were |
| (c) needed one of the 7 rejected new facts | 0: none had been written on them |

* 28 stored replies of the reply-renewed file were written again from the two changed facts they answer from. The three new abstain rows whose shown text changed were read again beside their facts.
* The DEV guard ran again after T4 built its 26 waiting items into the main DEV set. That file is now empty and says so ("none: ..."); the guard accepts an empty waiting set only with that word, and never an empty main set.
* **Worked figures:** the audit (A1, A17, A25) and the writer now use production's own function, `chike/worked_equation.py`; spec rule AN02 says the same. All 140 COMPUTE rows were run through it: 140 pass, 0 refused.

## B. The split between the answer families

**Reason.** The signed near-duplicate rule allows 6 rows of one fact shown alone (4 at two facts, 2 at three). The frozen index has 387 different facts, so the three plain answer families cannot be filled: 285 + 121 + 62 = **468 rows short**, measured on the frozen index (`eval/controls/v21_phase1/v21_family_room_out.json`). The rows move to other answer families **with the same number of shown facts**, so the total (15,200), the answer rows (7,216), the rows by shape (3,308 / 2,648 / 1,260), the abstain share (exactly 20.0% per shape) and the register floors are all unchanged.

**The room was measured first.** YES_NO still owed 196 rows and has room for 2,118 (at most 6 of a fact), at least 1,692 of them at one shown fact, so it can take the whole shortfall. COMPUTE can take none: 112 facts hold a figure and belong to no engine, which is room for about 557 rows at 6 a fact, and it already owes 560. MULTI_LIMB has no per-fact limit; each row needs all of its facts.

**The move:** one fact: 285 to YES_NO. Two facts: 61 to YES_NO, 60 to MULTI_LIMB. Three facts: 31 to YES_NO, 31 to MULTI_LIMB.

**Re-measured when the last plain rows were written (same day): 7 more one-fact rows move to YES_NO, 292 in all, 475 rows in total.** `gn487a_prohibited_activity_2` (5 cells) and `sdl_threshold` and `application_fee_patent` (1 cell each) had free one-fact cells, but each fact is one sentence, and that same reply over that same single fact is already used 6 times across the plain, yes/no and trademark/patent rows. A 7th is refused by the founder's point 3 of 2026-12-29. No gate is loosened; rows by shape are unchanged. The table below holds the re-measured numbers.

**What this leaves tight:** the plain families must now use EVERY free cell of every fact. A cell that no honest new wording can fill becomes a new shortfall, and is reported, never filled with a near copy.

| Family | Signed | Now |
|---|---|---|
| ANSWER_1F | 2,608 | 2,316 |
| ANSWER_2F | 1,674 | 1,553 |
| ANSWER_3F | 838 | 776 |
| COMPUTE | 700 | 700 |
| YES_NO | 400 | 784 |
| MULTI_LIMB | 300 | 391 |
| PARTIAL | 260 | 260 |
| TWIN | 360 | 360 |
| TOPIC_FLOOR_IP | 76 | 76 |
| ABSTAIN_H08 | 350 | 350 |
| ABSTAIN_ADJACENT | 609 | 609 |
| ABSTAIN_SCOPE_TRAP | 330 | 330 |
| ABSTAIN_UNRELATED | 295 | 295 |
| ABSTAIN_GROUP | 120 | 120 |
| ABSTAIN_NO_ROW | 100 | 100 |
| U | 1,230 | 1,230 |
| RT | 800 | 800 |
| CV | 1,260 | 1,260 |
| SC | 630 | 630 |
| ABTN | 630 | 630 |
| SAFETY_POS | 700 | 700 |
| SAFETY_HARD_NEG | 930 | 930 |

## C. The real-user swaps

U was 26 real-user rows short and ABSTAIN_H08 19. Under D the H08 number is 22, because more than 20% of its real-user rows rest on an address word alone. So 26 + 22 = **48 formal reserve rows** leave (`docs/v21_swapped_out.json`, chosen by a fixed hash) and 48 new real-user rows of the same rule and topic take their places (`u_03`, `u_04`, `abstain_h08_03`). The builder refuses a name on that list that is no longer a formal reserve row of that cell.

## D. The address-word cap is a measuring rule

In each group the rows that are real-user ONLY because of an address word count as real-user up to 20% of the group's real-user rows; the rest are counted as formal when the floor (39 / 54 / 64) is measured. The rows stay. This replaces the refusal above 20%. The same count is made for each family, for the answer and abstain rows as wholes, and for each topic (`scripts/qwen17/v21_register_floors.py`).

## Addendum: batch 03 and one topic label corrected (2026-12-29)

- **Topic label.** The older rows label the fact `tax_late_filing_penalty` as `company_registration`. It is a tax administration fact. `scripts/qwen17/v21_index.py` now holds `ROW_TOPIC`, which gives new rows the correct topic. No existing row was answered from this fact, so none changed. Test: `tests/test_v21_index_gate.py`.
- **Batch 03** adds 714 new answer rows (one-fact 231, two-fact 218, three-fact 132, yes/no 117, compute 16). It covers A4: the GN 487A penalty shown and answered, no per-sale EFD minimum, and lending a name.
- Two questions were refused by the DEV guard as too close (ids and scores only) and were replaced by different questions. Three others were refused by the reply audit or the same-reply cap; two were rewritten and one was removed.
