# v21 reserve fit: how many rows must be written NEW (2026-12-28)

**Status: MEASURED under reading A, the founder's decision** (`2026-12-28_v21_near_duplicate_reading.md`). Track T3, task 2. The signed master plan is not edited. This replaces the assumption-based estimate of its section B6 (NEW 3,767 / 4,757 / 5,571).
Code: `scripts/qwen17/v21_reserve_fit.py`. Output: `eval/controls/v21_phase1/v21_reserve_fit_out.json`. The rows themselves: `scripts/qwen17/build_v21_reserve.py` -> `datasets/v21_parts/`. All register counts use the detector whose 40-row re-check the founder has not read yet.

## Result
**6,485 existing rows fit; 8,715 rows must be written NEW, at least 4,246 of them real-user.** The plan's central estimate (4,757) counted ROWS, and the pool repeats itself: 15,467 answer rows are 3,427 different usable questions.

The first version of this file reported 6,736 / 8,464 for the literal rule. It compared re-rendered rows only with the rows drawn; B5 compares them with every old question. It also read the DEV r3 questions as an overlap reference, which the founder's DEV-isolation rule now forbids; that comparison moved to the T4 side.

| Family | Target | Carried | Re-rendered | NEW | of NEW, at least this many real-user |
|---|---|---|---|---|---|
| ANSWER_1F | 2,608 | 304 | 99 | 2,205 | 817 |
| ANSWER_2F | 1,674 | 792 | 263 | 619 | 431 |
| ANSWER_3F | 838 | 126 | 273 | 439 | 283 |
| COMPUTE | 700 | 0 | 0 | 700 | 273 |
| YES_NO | 400 | 16 | 47 | 337 | 149 |
| MULTI_LIMB | 300 | 0 | 0 | 300 | 117 |
| PARTIAL | 260 | 0 | 0 | 260 | 102 |
| TWIN | 360 | 0 | 0 | 360 | 141 |
| TOPIC_FLOOR_IP | 76 | 0 | 0 | 76 | 30 |
| ABSTAIN_H08 | 350 | 0 | 263 | 87 | 87 |
| ABSTAIN_ADJACENT | 609 | 0 | 224 | 385 | 205 |
| ABSTAIN_SCOPE_TRAP | 330 | 0 | 5 | 325 | 129 |
| ABSTAIN_UNRELATED | 295 | 32 | 155 | 108 | 108 |
| ABSTAIN_GROUP | 120 | 2 | 0 | 118 | 45 |
| ABSTAIN_NO_ROW | 100 | 0 | 0 | 100 | 39 |
| U | 1,230 | 945 | 0 | 285 | 285 |
| RT | 800 | 327 | 0 | 473 | 236 |
| CV | 1,260 | 1,192 | 0 | 68 | 0 |
| SC | 630 | 254 | 0 | 376 | 168 |
| ABTN | 630 | 316 | 0 | 314 | 155 |
| SAFETY_POS | 700 | 700 | 0 | 0 | 0 |
| SAFETY_HARD_NEG | 930 | 150 | 0 | 780 | 446 |
| **Total** | 15,200 | 5,156 | 1,329 | 8,715 | 4,246 |

What each relaxation would have been worth, for the record: re-rendered rows compared with drawn rows only +249; kinds +21; history +137; (d) off +332.

## What the gates refused (first gate that refuses a row)

| | Answer | Abstain | Understand |
|---|---|---|---|
| rows | 15,467 | 3,373 | 8,967 |
| fail the standing audit as rendered | 3,316 | 0 | 0 |
| answering fact not in the current index | 916 | | |
| reply names a missing part (a PARTIAL row) | 459 | | |
| reply not supported by the current fact text | 421 | | |
| multi-part, held | 373 | | |
| needs two facts | 361 | | |
| overlaps an evaluation question (DEV not included) | 288 | 138 | 541 |
| topic differs from the answering fact, held | 30 | | |
| do-not-carry / group-specific / no distractor / no cell | | 10 / 169 / 7 | 36 no cell |
| **rows that pass** | 9,303 | 3,049 | 8,390 |
| **different questions** (real-user) | 3,427 (778) | 2,922 (539) | 8,390 (4,038) |

- **Reply renewal (approved by the founder, 2026-12-28):** 1,476 answer questions (393 real-user) are lost only because their OLD reply does not match today's fact text. 843 of them have no near-copy among the old questions. Each kept question gets a NEW reply and counts as NEW.
- **69 of the 381 served facts get no drawn answer row.** They need all their wordings NEW.

## Choices made here that the founder can change

- The per-fact rule (6 / 4 / 2 wordings) is applied, not the plan's per-topic table. The two disagree: the table gives PAYE 767 writer rows, but PAYE has 16 facts, about 192 rows. The plan calls the table a proxy.
- Abstain rows without a recorded pattern: H01 / H04 / AN03 are counted as ADJACENT, H09 / AN13 as UNRELATED.
- Every re-rendered abstain gets different-topic distractors, so this draw adds nothing to the 300 same-topic reads except the 2 approved group rows.
- 4,179 evaluation questions in this repo (gate, suites, hold-outs, probes, valid and withheld) are the overlap reference. **NOT checked here:** DEV r3 and the new DEV (the T4 side checks the pushed rows and returns row ids only) and sealed v20 (hash needles, at the final build).
- The draw is greedy: a filled count can be slightly below the best possible one.

## Defects of the instrument found and fixed while measuring

- The carry ledger's family table reads every `annual_*` key as the BRELA annual return, so annual LEAVE rows looked like topic mismatches (130 rows here). Fixed here only; the ledger's own counts still carry it.
- The first form of the history option was stricter than the literal rule. A test now fails if a relaxed reading fills less.
- The first parallel version chose distractors by whichever copy of a question a worker met first, so two runs disagreed by 4 rows. The choice now depends only on the question.
- 8 yes/no rows were written twice while the counts were right, and 2 carried rows showed one fact twice. Both have tests.
