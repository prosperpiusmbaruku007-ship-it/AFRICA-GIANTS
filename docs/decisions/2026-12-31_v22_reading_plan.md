# v22 reading plan: batches 1 to 8

**2026-12-31, for the founder and the advisor.** Hard abstains and minimal pairs (options rows 1 and 2). No batch has been generated.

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
2. Keep the facts on the question's own topic that pass the non-answering rule (`non_answering.fact_ok`).
3. Swap the highest-ranked one in. The position rotates. No fact is used more than 6 times.

There is enough to pick from: 1,564 such questions, and 298 of a random 300 have at least five facts that pass step 2.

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

**A stricter reading I propose:** each half must reach 90% by itself, so at most 16 BAD of 160. The two methods fail differently: one picks a fact, the other writes a question. A good half could hide a bad one. If only one half passes, only that half goes on to batches 9 to 17.

## What I need
1. **The v22 index first.** The index changes once `docs/v22_index_findings.md` is worked through (F13 and F14 disagree on the 16% VAT rate). A row read before that must be read again if its fact changes. So: settle and freeze the v22 index, or confirm that batches 1 to 8 use the v21 index and leave out the facts under review.
2. **One CPU cell run by the founder** to rank the index for the 1,564 questions. No GPU and no model reply. I will build it after point 1.
3. **A yes for this session to write the 160 pair questions.** I have read the diagnosis, which is allowed for training rows. The overlap guards check them.
4. **One CPU cell run by the founder** for the sealed overlap guard, once the rows exist. It prints ids, scores and hashes only.
