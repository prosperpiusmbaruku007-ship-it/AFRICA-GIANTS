# v22: hard abstains pass, three new rules, batches 09 to 17 built

**2026-12-31, the founder with the advisor; built by this session, finished 2027-01-01.** Nothing trained, nothing deployed, no sealed file read.

## 1. Hard abstains, batches 01 to 04: PASS
- **151 ok, 9 BAD of 160 = 94.4%** (bar 90%). By facts shown: 1 fact 41 of 44, 2 facts 76 of 80, 3 facts 34 of 36.
- BAD: 01#7, 01#19, 01#37, 03#17, 03#19, 03#34, 04#7, 04#8, 04#27. **Dropped**, and they stay BAD in the number.
- Read by the advisor (`docs/review/v22_reads/advisor_01-04_reread.md`). **Not signed:** the founder signs each sheet only after reading it himself. Until then no row of 01 to 04 is usable for training, and the code enforces it.
- Both halves passed, so batches 09 to 17 are approved by the earlier rule.

## 2. Re-reads, sheets 01 to 07
- 246 ok, 2 BAD. Both were rewritten and are on a new sheet, `reread_08.md`, for the advisor. The old rows keep their BAD.
- 02#23 (the user names 14, 16 and 20): the reply now opens with 18%, then says the law names 16%, for which sales, and that its use waits for the Commissioner General's notice.
- 04#8 (notice): the reply now gives 28 days (monthly pay), 4 days (daily or weekly pay) and 7 days (first month), and keeps its "Sina taarifa" half.

## 3. Rules for batches 09 to 17
| rule | where it is enforced |
|---|---|
| At most 10% of a hard-abstain batch is about another country or Zanzibar (4 of 40) | the picker stops taking them at 4, and `v22_batch_rules.hard_batch_problems` stops the build |
| Prefer a fact that covers a neighbouring point | the picked fact must be in the top 15 of the live search for that question |
| A reply written new for v22 opens with the conclusion for the person's case | each new reply names its opening; `new_reply_problems` refuses a reply that does not start with it, or a yes/no question that does not open with the yes or the no |
| A risk-assessment reply about an ordinary workplace carries the condition | the same function |

The place detector works by words. In 01 to 04 it finds 11, 14, 7 and 9; the advisor counted 10, 14, 7 and 9. Whether an opening really is the conclusion is still for a reader.

## 4. Batches 09 to 13: 200 hard abstains, unread
- 40 each: 11 / 20 / 9 rows with 1 / 2 / 3 facts, 19 real-user wordings, 4 about other countries or Zanzibar.
- v21 ranking and v21 texts. None shows one of the five changed facts, whose ranks are not measured yet. Use counts carry over from 01 to 04: no fact is picked more than 6 times in all.
- **The assistant read every pick before building the sheets.** Of the first 200, 5 answered the question and 8 might have. Those, and later picks that replaced them, are refused by name in `docs/v22_new_rows/hard_screen.json` (23 refusals over 16 questions). So a reader's number on these sheets measures the picker **plus** that screen, not the picker alone.

## 5. Batches 14 to 17: 160 minimal pairs, unread
Each pair names what changed. Share rule (A to B, of 40):

| batch | fee or amount | deadline or days | form | who / what / when / where |
|---|---|---|---|---|
| 14 | 3 to 3 | 6 to 5 | 1 to 1 | 10 / 9 / 11 / 10 |
| 15 | 1 to 0 | 8 to 9 | 1 to 0 | 11 / 9 / 10 / 10 |
| 16 | 5 to 2 | 6 to 7 | 0 to 0 | 10 / 10 / 9 / 11 |
| 17 | 6 to 3 | 9 to 10 | 1 to 1 | 10 / 11 / 10 / 9 |

- The rule stopped the first draft of 14, 15 and 16: too many "when" changes asked for a deadline. They were replaced by a change of time in the person's situation (a past year, before registration).
- Every answering fact is new: none was used in 05 to 08 or the valid file. Five pairs show a changed fact with its **v22** text; their answered halves are re-read rows the advisor marked ok.
- No written question is a near-duplicate of a training row or another pair. Overlap guard: 865 v22 questions against v21 DEV and r3, 0 hits.

**Count:** 151 + 155 rows passed, 200 + 160 are to be read: 666 at most, for a plan of 662. More than 4 BAD rows leaves the plan short by the rest.

## 6. The vector cell
`kaggle/RUN_V22_VECTORS.md`: a CPU cell for the four pending vectors. **Bar, set before the run (the v21 bar):** on the 400 gate questions, 44 probes and 109 guards, no rank-1 change, no shown correct fact lost, no guard broken. Reported without a bar: the rank of each changed fact on the training questions it answers, and every other training question that loses its fact.

One guard found the VAT fact by the words "SIYO 14%", which the approved text dropped. It now also has words of the new text; both forms name the same single fact in both indexes. Any other guard whose words moved would stop the cell.

Tested here with a stand-in for the search model only. Real scores come from the founder's run.

## Next
1. Founder: run the vector cell now.
2. Advisor: `reread_08.md`, then `batch_09.md` to `batch_17.md`. Founder: read and sign 01 to 04 and the re-read sheets.
3. Then: one-fact two-part rows, safety rows, the sealed overlap cell, the new DEV set by a fresh session, and the pre-registration.
