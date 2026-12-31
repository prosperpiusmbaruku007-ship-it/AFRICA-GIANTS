# v22 reading plan: batches 1 to 8

**2026-12-31, for the founder and the advisor.** Hard abstains and minimal pairs (options rows 1 and 2). **Adopted by the founder on 2026-12-31**, with the answers at the end. All 8 batches exist; the result so far is in `2026-12-31_v22_reading_and_index.md`.

## The target
About half of the 1,804 abstain rows show a same-topic fact, **the same share at each number of facts**.

| facts shown | abstain rows | same-topic now (read for v21) | target | new | in batches 1-8 |
|---|---|---|---|---|---|
| 1 | 827 | 238 | 413 | 175 | 88 |
| 2 | 662 | 2 | 331 | 329 | 160 |
| 3 | 315 | 0 | 158 | 158 | 72 |
| **all** | **1,804** | **240** | **902** | **662** | **320** |

The new rows **replace** abstain rows of the same size, so the total and the 20% abstain share do not move. The 300 pair halves are part of the 662. The signed v21 plan caps same-topic rows at 300; the v22 documents set a new cap, and the v21 plan is not edited.

## How a row is picked
**Hard abstains (batches 1-4, 160 rows).** The question already exists: it is a v21 abstain row that shows only other-topic facts.
1. Rank the index for that question with the live search.
2. Keep the facts on the question's own topic that pass the non-answering rule (`non_answering.fact_ok`), **and that do not answer any of the closest answered training questions** (added 2026-12-31: see the trial below).
3. Swap the highest-ranked one in. The position rotates. No fact is used more than 6 times.

There is enough to pick from: 1,524 such questions show none of the five facts under review.

**The trial that changed step 2.** For the valid file, 48 questions with 2 or 3 facts got the same-topic fact that shared the most words and passed the old rule. The assistant read all 48: **11 answered the question or could not be ruled out (23%)**. Most abstain rows do not record which fact would answer them, so the old rule cannot refuse it. The closest answered questions usually name it. A last step was added when batches 1 to 4 were built: the pick may not state the same **figure** as one of those facts. The reading measures the result.

**Minimal pairs (batches 5-8, 160 rows).** The answered half is an **existing** v21 answer row (4,645 to choose from, across all 16 topics), so it needs no new read. Only the abstain half is written: the same facts in the same order, and the question changed in one thing (who, what, when or where) so that no shown fact answers it. The half goes through the same rule, and both halves carry one `pair_id`.

Every question also goes through the near-duplicate and overlap guards (v21 DEV, r3, and the sealed v21 set by ids, scores and hashes only). At least 40% are in real-user wording. Each batch holds 11 rows with 1 fact, 20 with 2 and 9 with 3.

## Files
| file | what |
|---|---|
| `docs/review/v22_reads/batch_01.md` to `batch_08.md` | 40 cards each: the question, every shown fact in full, the picked fact marked, and an empty verdict line. A pair card also shows its answered half |
| `docs/review/v22_reads/index.json` | row id, batch, facts shown, the search rank of the pick, a digest of question and facts, the seed |
| `docs/review/v22_reads/accuracy.json` | written after the 8 batches |

A changed row loses its verdict, because the digest no longer matches.

## Who reads (as in G2)
| batches | first read, every row | second |
|---|---|---|
| 1-4 hard abstains | advisor | the founder signs the verdict list |
| 5-8 minimal pairs | advisor | the founder reads every pair, as with the PARTIAL pairs, and signs |

Per row: **ok**, or **BAD: reason**. The question is: "Is the marked fact on the question's topic, and does **no** shown fact answer it, wholly or partly?" Unsure counts as BAD. If the readers differ, BAD stands.

## The number after batch 8
Accuracy = rows with **ok** at the first read / 320. A repaired or replaced row still counts as BAD. It is reported for hard abstains and for pairs apart, and by facts shown.

**Adopted: each half must reach 90% by itself,** so at most 16 BAD of 160. A half that fails stops alone. The two methods fail differently: one picks a fact, the other writes a question.

## Settled (founder, 2026-12-31)
1. **Batches 1 to 8 use the v21 index.** No row may show `efd_device_failure_steps`, `OSHA_safety_officer_threshold`, `vat_standard_rate`, `vat_reduced_rates` or `risk_assessment_frequency`.
2. **The ranking cell** is `kaggle/RUN_V22_RANKING.md`: a CPU cell the founder runs. Batches 1 to 4 need it.
3. **The 160 pair questions** are written by this session: `docs/v22_new_rows/pair_questions.json`.
4. **The sealed overlap guard** is one more CPU cell, run once all v22 rows exist.
