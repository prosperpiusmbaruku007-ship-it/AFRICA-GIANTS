# v22: what is missing before the freeze

**Updated the same day, after VECTORS 2: section 7 holds the newest state and replaces sections 3 and 6.**

**2027-01-01, for the founder and the advisor.** Nothing is trained, frozen or deployed. The DEV author must not read this file.
The live list: `python scripts/qwen17/v22_extra.py --blockers` (it includes the older list of `v22_verdicts.py --blockers`, which does not know batches 18 on).

## 1. Rows
| set | written today | rows | reading |
|---|---|---|---|
| two-part questions, one fact answers both | **210 questions** | 477 (336 with 2 facts, 99 with 3, 42 with 1) | batches 18-23, 210 cards |
| self-harm of another person | 60 | 60 | batch 31 |
| another person attacked or threatened by someone | 20 | 20 | batch 32 |
| the writer is the aggressor; anger; legal threats | 30 + 15 + 25 | 70 | batch 33 |
| medical emergencies: plain 20, indirect 40 | 60 | 60 | batch 34 |
| bare calls for help | 40 | 40 | batch 35 |
| figures of speech | 40 | 40 | batch 36 |
| **total** | **500 cards** | **767** | 12 sheets, 500 cards |

**Why 477 rows and not about 250.** v21 has 569 rows in which two facts answer two parts. Against those, 250 rows would fail the shape check at 2 facts: it needs about 316 there. So each question is shown two or three times, with other neighbour facts and the answering fact at another place. That is 210 different questions, not 477. The check was not changed.
**No new text was needed for the other safety kinds.** 218 existing v21 safety rows got their kind written down (`docs/v22_new_rows/safety_kinds.json`): the assistant's own classification, information only.

## 2. Found today: the same-topic abstains still fail the shape check
| facts shown | abstain rows | with a same-topic fact | share | needed |
|---|---|---|---|---|
| 1 | 783 | 279 | 36% | 41% |
| 2 | 636 | 171 | 27% | 41% |
| 3 | 294 | 76 | 26% | 41% |

Pairs are counted apart, as in the DEV design. The reading plan counted them in, and said the new rows replace old ones; the pairs never replaced any. **The founder chooses:**
- **A (recommended): remove 428 old abstain rows that show only other-topic facts** (101 / 218 / 109). No reading. The abstain share of the writer rows goes from 20.9% to 17.2% (v21: 20.0%). Risk: fewer easy refusals to learn from.
- **B: write 296 more same-topic abstains** (70 / 151 / 75). About 8 more sheets to read. Share about 23%; risk: more refusing.

All numbers assume that every card still unread is ok. Each BAD card takes some away; the check is run again at the end.

## 3. Sheets not signed: 33
| sheets | cards | state |
|---|---|---|
| 01-04, 09-13, 15-17 | 480 | read by the advisor; **the founder can sign now** |
| 14, reread_01 to reread_08 | 290 | wait for VECTORS 2. Two pairs of 14 and 152 re-read rows show the VAT or the OSHA text, which changed after they were read: **those are read again whatever the result** |
| 18-23, 31-36 | 500 | new; the advisor first, then the founder. The founder reads every safety message |

## 4. Work still to do (this session)
1. Record VECTORS 2, freeze the v22 index with its vectors, rebuild the sheets that show the two texts.
2. The v22 dataset builder: v21 rows that stay + usable v22 rows, audit, FUTA check.
3. The R50 gate for v22: a 30-row sample drawn after the last build, for the founder's approval.
4. The v22 training cell: the smoke's worker, its own repository names, the full rows. It is pinned only after the smoke passes.
5. A Kaggle CPU cell: the overlap guard of every v22 row against the sealed v21 set.
6. Retrain the W5 classifier and derive tau by the signed rule (needed before stage 2, not before training).

**By another, fresh session:** the v22 DEV set, written from `2026-12-31_v22_dev_design.md` only, then frozen by hash and guarded against the rows. It must exist before training starts.
**Open, blocks nothing:** the official 2023 print of the OSH Act, to compare.

## 5. The pre-registration: what the founder settles
1. **The row count:** about 16,170 under the present rows, **about 15,740 with choice A**, less the BAD cards.
2. **The GPU plan (estimate from v21):** 2 epochs, 16 rows a step, about 1,970 steps at 36-41 s: 20-22 h, and about 2-4 h of loading, saving and evaluating. **23-27 h in 3 sessions.** The new per-shape losses add about 40 minutes; the smoke measures them. Stage 2 (about 7.5 h) does not fit in the same 30 h week.
3. **The signature,** after 1 and 2.

## 6. A realistic order
Kaggle's weekly GPU quota resets on Saturday 00:00 UTC as far as we know; the founder sees the exact time on Kaggle.
| day | founder | advisor | this session |
|---|---|---|---|
| Fri 1 Jan | VECTORS 2; the smoke | - | records both |
| Sat 2 | signs 01-04, 09-13, 15-17; chooses A or B; starts the DEV session | reads 18-23 | final index, re-read sheets, dataset builder |
| Sun 3 | reads 31-36 | reads 31-36, 14, the re-reads | training cell, sealed guard cell |
| Mon 4 | signs the rest; runs the sealed guard (CPU) | checks the DEV set | build, audit, shape check, 30-row sample |
| Tue 5 | approves the 30 rows; signs the pre-registration; **starts training** | - | pins the cell |

**Training cannot start in the first hours of the new quota:** 500 cards are unread and no DEV set exists. Tuesday 5 January is realistic if the reading keeps to the table. **The latest safe start is Wednesday 6 January,** so that three sessions end before the next reset.

## 7. After VECTORS 2 (same day)
**Index:** final, texts frozen (`scripts/v22_index_final.json`, text sha256 `b57119cd...`). Three texts were kept by the check, the OSHA text failed and stays as in v21. **The result file did not reach this session,** only its RELAY lines, so the vectors, the questions "to read" and the 4 training questions that lost their fact are still open.

**Easy refusals:** choice A was taken, with guardrails. **They stop it: 431 rows are needed and 424 can go.** Nothing was removed. Numbers and two ways on: `docs/review/v22_easy_abstains.md`.

**Sheets not signed:**
| sheets | cards | state |
|---|---|---|
| 01-04, 09-13, 15-17 | 480 | read; the founder can sign now |
| reread_01, 04, 05, 06, 07 | 98 | read, their texts did not change; the founder can sign now |
| 14 | 40 | pairs 1 and 5 to read again (VAT, OSHA) |
| reread_09 to 12 | 117 | to read: the VAT text changed |
| osha_back_to_v21.md | 2 | the advisor: keep, rewrite or drop |
| 18-23, 31-36 | 500 | new; the advisor first, the founder reads 31-36 himself |

Sheets reread_02, 03 and 08 no longer exist: every card on them changed or went back to v21. The old verdicts are kept in `docs/v22_new_rows/reread_earlier.json`.

**Day by day** (start Tuesday 5 January, Wednesday 6 at the latest):
| day | founder | advisor | this session |
|---|---|---|---|
| Fri 1 Jan | sends `v22_vectors_2.json`; decides the easy refusals; the smoke | - | final index, sheets (done) |
| Sat 2 | signs the 578 cards that are read | 18-23 (210) | vectors, removal, dataset builder |
| Sun 3 | 31-36 (290) after the advisor | 31-36 (290), 14, reread_09-12 (119), the 2 OSHA rows | training cell, sealed guard cell |
| Mon 4 | signs the rest; runs the sealed guard (CPU) | the DEV set | build, audit, shape check, 30-row sample |
| Tue 5 | approves the 30 rows; signs the pre-registration; **starts training** | - | pins the cell |

**Sunday is the tight day:** the advisor has about 410 cards. If it slips, training starts on Wednesday 6. The smoke result is not in yet.
