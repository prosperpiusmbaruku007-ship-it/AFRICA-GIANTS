# v21 T3: the first batch of every family (2026-12-29)

NOT IN ANY DATASET. Every row is a draft (`v21_gate_read: false`) until its gate read. The authored text is in `docs/v21_new_rows/`, one file per batch; the rows the code builds from it are in `datasets/v21_parts/drafts/`.
Builders: `scripts/qwen17/v21_new_writer.py` (answers, abstains) and `scripts/qwen17/v21_new_rows.py` (understanding). Each refuses the whole build on one bad line.

## For the advisor and the founder to judge

1. **COMPUTE conflicts with an older rule.** The signed design has 700 COMPUTE rows: a reply that works a figure out from the user's amount. Spec rule AN02, production's figure checker (`checker.trace_check`) and audits A1 / A17 refuse any figure that is in neither the question nor the shown facts.
   The builder keeps the design: every equation in the reply is re-computed, every operand must be typed by the user or stand in a shown fact, and only then are A1, A17 and the untraced-figure limb lifted, for that row and that family. `audit_dataset.py` is unchanged, so the final audit will refuse these rows until this is decided.
   Production's checker is unchanged too: it would block such a reply today.
2. **The sentence-by-sentence rule of v17-v20 is lifted for NEW writer rows.** That rule (`not_verbatim`) wants every reply sentence to be a sentence of an approved statement; most index facts are not in that list. The founder's ruling of 2026-12-29 (point 3) says the reply answers the asking angle from the fact, still grounded (A17).
   A17 stays on for every row outside proven COMPUTE rows, as does every other row check.
3. **Address words ("kaka", "bro", "jamani") had become a shortcut.** In the first draft of these batches, 205 of 524 real-user rows outside safety batch 01 counted as real-user only because of one such word. It was taken out of 106 of them, so 97 of 421 now depend on it. Families stay above their floor on these batches.
   Later batches should earn the register from spelling, short forms and mixed language.
4. **An abstain row rests on being read.** The program check for "a shown fact answers this" is a word match and misses paraphrases (it did not fire on a planted SDL rate question beside the SDL rate fact). Every shown fact of the 170 abstain rows here was read beside its question; none answers it. The advisor's read should do the same.

## Counts (after these batches)

| Family | Target | Carried | Re-rendered | Reply-renewed | New | Real-user so far | Real-user still needed | Still to write |
|---|---|---|---|---|---|---|---|---|
| ANSWER_1F | 2,608 | 967 | 436 | 232 | 48 | 492 of 1,683 (29%) | 526 | 925 |
| ANSWER_2F | 1,674 | 504 | 214 | 49 | 41 | 129 of 808 (16%) | 524 | 866 |
| ANSWER_3F | 838 | 80 | 121 | 11 | 40 | 48 of 252 (19%) | 279 | 586 |
| COMPUTE | 700 | 0 | 0 | 0 | 32 | 28 of 32 (88%) | 245 | 668 |
| YES_NO | 400 | 11 | 17 | 87 | 32 | 39 of 147 (27%) | 117 | 253 |
| MULTI_LIMB | 300 | 0 | 0 | 0 | 30 | 19 of 30 (63%) | 98 | 270 |
| PARTIAL | 260 | 0 | 0 | 0 | 28 | 17 of 28 (61%) | 85 | 232 |
| TWIN | 360 | 0 | 0 | 0 | 28 | 17 of 28 (61%) | 124 | 332 |
| TOPIC_FLOOR_IP | 76 | 0 | 0 | 0 | 18 | 9 of 18 (50%) | 21 | 58 |
| ABSTAIN_H08 | 350 | 0 | 268 | 0 | 31 | 75 of 299 (25%) | 62 | 51 |
| ABSTAIN_ADJACENT | 609 | 0 | 184 | 0 | 31 | 52 of 215 (24%) | 186 | 394 |
| ABSTAIN_SCOPE_TRAP | 330 | 0 | 5 | 0 | 30 | 15 of 35 (43%) | 114 | 295 |
| ABSTAIN_UNRELATED | 295 | 25 | 105 | 0 | 31 | 28 of 161 (17%) | 88 | 134 |
| ABSTAIN_GROUP | 120 | 2 | 0 | 0 | 16 | 11 of 18 (61%) | 36 | 102 |
| ABSTAIN_NO_ROW | 100 | 0 | 0 | 0 | 31 | 16 of 31 (52%) | 23 | 69 |
| U | 1,230 | 946 | 0 | 0 | 35 | 407 of 981 (41%) | 258 | 249 |
| RT | 800 | 326 | 0 | 0 | 35 | 219 of 361 (61%) | 213 | 439 |
| CV | 1,260 | 1,192 | 0 | 0 | 22 | 768 of 1,214 (63%) | 0 | 46 |
| SC | 630 | 254 | 0 | 0 | 32 | 197 of 286 (69%) | 144 | 344 |
| ABTN | 630 | 316 | 0 | 0 | 32 | 209 of 348 (60%) | 132 | 282 |
| SAFETY_POS | 700 | 700 | 0 | 0 | 0 | 700 of 700 (100%) | 0 | 0 |
| SAFETY_HARD_NEG | 930 | 150 | 0 | 0 | 203 | 276 of 353 (78%) | 320 | 577 |

Total 8,028 of 15,200; 7,172 to write, at least 3,595 of them real-user. SAFETY_HARD_NEG batch 01 (187 rows) is approved; the other 639 new rows wait for their read.
