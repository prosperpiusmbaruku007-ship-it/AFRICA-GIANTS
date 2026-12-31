# v21 DEV diagnosis: what is known, and what waits for the stored replies

**2026-12-31. Status: F answered. A to E are NOT answered per reply yet.** They need `dev_check_v21/measurements.json`, which is in the private adapter repo. This cloud session cannot open Hugging Face and may not hold a token. `kaggle/RUN_V21_DEV_DIAGNOSIS.md` is a CPU cell that counts A to E from the stored files and prints ids and counts only. No fix is proposed here.

## What the "r3" subset is
A second, older test set: `eval/dev_v21/`, 194 items (157 answerable, **37 abstain**), 582 prompts. It is **not** part of the 460 new DEV items.
- Its questions were written for v20 and never used in any training file. Each is shown with 1, 2 and 3 facts.
- The abstain items show the facts that **the live search ranks highest** for that question and that do not answer it. All 37 were read in full (2026-12-26).
- Only the covers decision was measured there, with no written reply. So r3 can show that the model wrongly decided to answer, not how it answered.

## What the relayed numbers already fix (arithmetic)
| | count |
|---|---|
| DEV abstain prompts answered instead of refused | **99 of 300**: 25 with 1 fact, 32 with 2, 42 with 3 |
| r3 abstain prompts answered instead of refused | **84 of 111** |
| covers errors in all | 128 of 1,380. **99 (77%) are the abstain failures**; 28 are single, compute, yes/no or multi-limb questions wrongly refused; 1 is a TWIN or PARTIAL prompt |
| judged answer failures | 163 of 957. At most 29 of them can be wrong refusals, so **at least 134 are answered but not graded correct** |
| spurious tails | 78 of 957 answer prompts |

## F. The training side (measured on the frozen training file)
- **PARTIAL: 260 rows; abstain families: 1,804 rows.** `Sina taarifa` stands in the 260 PARTIAL replies and in no other writer row. Every abstain reply is empty.
- **No training row pairs an ABSTAIN_ADJACENT-style question with a PARTIAL-style reply.** 0 PARTIAL questions are also abstain questions. I read the 129 PARTIAL questions with fewer than two plain question words: each asks two or more things. The other 131 hold at least two such words.
- **A gap in the abstain rows.** In most of them the shown facts have nothing to do with the question:

| facts shown | abstain rows | of them with a related fact | PARTIAL rows (always a related fact) | DEV abstain prompts with a same-topic fact |
|---|---|---|---|---|
| 1 | 827 | 238 | 100 | 100 of 100 |
| 2 | 662 | **2** | 104 | 100 of 100 |
| 3 | 315 | **0** | 56 | 100 of 100 |

"Related" is the builder's own test: same topic family. This was the signed design (plan B5: at most 300 such rows, because each needs a person's read), not a building error.

- **Words shared with the question.** The best shown fact holds this share of the question's content words (median): training answers 0.40, **training abstains 0.00**, DEV abstains 0.20, r3 abstains 0.36. Of the training rows at 0.3 or more, 65 of 5,000 are abstains.

## The hypothesis: "the PARTIAL template generalised onto abstain and full-answer items"
**Full-answer items: supported.** The gate's tail check looks for `Sina taarifa`, and only the PARTIAL rows teach those words. Nothing else in training teaches them, so PARTIAL is the most likely source, in spite of 360 TWIN rows written to prevent it.

**Abstain items: not shown yet.** The covers decision is made before any answer word is written, so the 99 failures say that the model chose to answer, not that it used the template. The cell counts how many are full answers (i) and how many carry the line (ii).

**A second explanation fits the same numbers and does not need the template:** the model learned "unrelated facts: refuse; related fact: answer".
- r3 shows facts closest to the question and has the lowest recall (0.24). DEV is in between (0.67).
- Misses grow with the number of facts (25, 32, 42), and training has almost no related-fact abstain at 2 and 3 facts.
- This is a correlation. The two explanations can both be true: at 2 and 3 facts, "a related fact that leaves something out" is taught by 160 PARTIAL rows and 2 abstain rows.

**What would separate them in the stored replies:** mostly (i) points to the second explanation; mostly (ii) points to the template. If misses rise with shared words inside DEV, that supports the second one.

## What else the numbers show
- At least 134 answers are wrong for a reason other than a wrong refusal, and at most 78 of those can have a tail. So **at least 56 failures have neither cause** (counting a refusal by the covers decision). D will name them.
- The safety misses and the frame-topic bar are in the understanding part, which shares no training rows with PARTIAL. The template cannot be assumed to explain them.
- Wrong refusals stayed within their bar with one fact (M1), so the model leans towards answering, not towards refusing.

## Not known from here
The split of A, B by family, C by id, the causes in D, and the 7 safety ids (E).
