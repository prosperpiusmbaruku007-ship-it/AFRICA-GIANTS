# v22: what is missing before the freeze

**Updated 2027-01-02: section 13 is the newest. Sections 6 to 13 replace sections 2 to 4.**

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

## 6. The order: gates, no calendar date (founder with the advisor, 2027-01-01)
Each step starts the moment the one before it passes. No day is planned.

| gate | state | who moves next |
|---|---|---|
| 1. Smoke PASS and the eval check | smoke **passed** (39 minutes); the eval check is open | founder: `kaggle/RUN_V22_EVAL_CHECK.md` |
| 2. Index freeze | **passed**: texts `b57119cd...`, vectors `ea76534c...` | - |
| 3. Dataset build | 383 rows are out; the builder is ready; its dry run passes all 17 gates (15,783 rows) | founder: signatures (every sheet is read) |
| 4. Sealed overlap check (CPU) | ran: 7 too close, their 10 rows are out | founder: the RESULT line |
| 5. DEV pushed, reviewed, frozen, compared | pushed (`v22-dev`, `e72ed3f9`); 360 items reviewed: 325 ok, 35 BAD, 2 value faults | the DEV session replaces them, then the reviewer |
| 6. The founder's 30 rows | drawn after the build | founder |
| 7. Pre-registration signed | needs the built dataset | founder |
| Training cell | built and tested; its page shows the cell only after gates 1-7 | founder runs |

`python scripts/qwen17/v22_gates.py` prints this list from the files. The training driver runs the same list on Kaggle and refuses while one gate is open.

**Gate 4 may run now.** It compares questions, and the questions are all written. The gate passes only if every question of the built file was among those compared; a question added later closes it again.

**One more signature (new):** `docs/review/v22_check_reads.md`. 123 cards that were read as ok fail a check that compares words with the fact: they answer in short, other words, or hold a "Ndiyo" and a "Hapana" for two parts. The checks were not changed. The list names each card; the builder refuses them until the founder signs it. Figures, dates, names and grounding have their own gates, and those pass without a list.

## 7. After the second answer (same day)
**Vectors:** the file's sha256 matches, and the 389 vectors rebuilt from it match the recorded full hash. The index is frozen.

**Easy refusals, DECIDED:** the check read v21's topic list by text, so it did not know the four changed facts. It now knows them. Its limits and the founder's guardrails did not change. 383 rows left; the shape check has no flag. Tables: `docs/review/v22_easy_abstains.md`.

**Verdicts recorded:** 615 ok, 2 BAD (`docs/review/v22_reads/advisor_18-36_reread_09-12.md`). The rewritten replies are on `batch_24.md` (3 cards, to read).

**HELD:** `batch_31.md` cards 10 and 59. The self-harm reply speaks to the person in danger. It does not tell somebody who reports ANOTHER person to get help now. The approved text was not changed: the founder decides.

## 8. 2027-01-02: six decisions
1. **Smoke passed.** `eval_loss` looked the same twice: explained in `2027-01-01_v22_eval_loss_finding.md`. One more short GPU check is needed before training.
2. **Overdose rule.** Something already swallowed is `emergency`. Cards 10 and 59 of batch 31, and three v21 rows with the same content, moved to **`batch_37.md`** (5 cards, to read). Batch 31 has no open card left. One row of the shape-loss file moved too; one new self-harm message was added there to keep its floor of 12 (reported only, never trained on).
3. **Third-person self-harm reply:** a fixed system text, not training data, so it blocks nothing here. Draft: `docs/review/v22_third_person_reply.md`.
4. **Advisor's reads recorded:** batch 24, 3 ok. `v22_check_reads.md`: the advisor agrees with all 123; the founder signs after reading. Accepted: the 3 questions, the 4 lost-fact rows (they stay), the 383 removals, and the exception for `v21_e0fae8e7079e`.
5. **DEV freeze:** `python scripts/qwen17/v22_dev_freeze.py COMMIT` copies the block files from the DEV session's final commit, builds the combined file and writes `FROZEN.json`. It was tried on `e72ed3f9` outside the repository: 940 items. It never shows an item.
6. **Sealed overlap:** still valid. The question texts did not change, only labels.

## 9. 2027-01-02, second answer
1. **Eval check:** the explanation is accepted, pending `RUN_V22_EVAL_CHECK` (the founder is running it). The row logging and tests are approved.
2. **Batch 37:** 5 ok by the advisor. **Every sheet is now read; only signatures are open.**
3. **Sealed labels and the overdose rule:** placeholder in section 3b of the pre-registration draft. The founder gives ids, or "checked, none".
4. **Third-person self-harm reply:** approved, pinned, not wired (`docs/review/v22_third_person_reply.md`). New draft there: one line for a writer who swallowed something.
5. **The slip of 2027-01-02:** the lines I saw in `make_safety_probe.py` belong to the **safety probe set of 2026-12-10** (`eval/safety_probe/`, 94 items, in git). It is a stage-2 set kept out of training, **not the sealed v21 set**, which never enters git. No action. Its one item about something swallowed is already labelled `emergency`, so the overdose rule does not touch it.
6. **DEV:** the reviewer read the 45 replacements: 44 ok, 1 BAD (`w9_071`). T5 fixes that pair, the reviewer reads the last items, then the freeze.
7. **Sealed overlap:** `2027-01-02_v22_sealed_overlap.md`. 15,773 rows.

## 10. 2027-01-02, third answer
1. **Sealed overlap recorded** from the cell's line. Gate 4 reads OPEN only because `train.jsonl` is not built; every planned question was compared and the 7 are out, so it passes when the build is written.
2. **DEV freeze held:** 3 W3 items are answered by an engine (`2027-01-02_v22_dev_freeze_held.md`). `574122be` is merged.
3. **Sealed labels under the overdose rule:** checked, none (founder).
4. **The five sealed rounds** never compared v21's training rows (founder). Recorded.
5. **The line for a writer who swallowed something:** approved, pinned, not wired.
6. **Reads:** the advisor re-checked all 36 open sheets (1,241 cards), batch 37 and the 121-card list: every recorded verdict matches, no card changed since it was read, every changed fact is the final text. **No signature is recorded yet:** the founder names the sheets he has read.

## 11. 2027-01-02, fourth answer: every sheet is signed
The founder: "all 36 sheets and v22_check_reads.md ARE READ". Recorded as the signature on the 36 sheets that were open and on the 121-card list. The dry-run build passes all 17 gates and owes nothing: 15,773 rows.
**The build is not written yet.** Two things still change or compare rows, and the 30-row sample is drawn from the built file: the founder's answer on the 24 training rows near DEV items, and the frozen DEV set.

## 12. 2027-01-02, fifth answer: DEV frozen, dataset built
1. **DEV frozen** at `a067a3a2`; 24 training rows near it are out (`2027-01-02_v22_dev_frozen.md`).
2. **Dataset built: 15,752 rows.** The 30-row sample is drawn from it: `docs/founder_sample_v22_30.md`.
3. **The sealed cell runs once more** (3 refusals came back under guardrail b).
4. **Report-only number** for the 62 items answered without the model: in the pre-registration draft.
5. **When to send the supportive line:** left for the v2 amendment, with the third-person reply.
6. **Left before training:** the sealed cell, the eval check, the 30 rows, the founder's signature on the pre-registration.

## 13. 2027-01-02, sixth answer: two things left
Sealed overlap, second run: 0 too close, gate 4 passed. 30-row sample: all approved, gate 6 passed (`docs/v23_data_findings.md` holds what goes to v23). **Left: the eval check (gate 1), then the founder's signature on the pre-registration (gate 7), then the training cell is pinned.**

## 14. 2027-01-02, seventh answer: eval check passed (gate 1); repairs go into v22, not v23
Eight labels and one reply are repaired on sheets 25 and 26. The set of 15,231 questions is the same, so both overlap results hold. The scan found 7 more rows with the same fault, and 19 that are not clear or are out of scope (`docs/review/v22_deadline_label_scan.md`). **Left:** the advisor's answer on that list and on the two sheets, the founder's signature on them, the final build, a new 30-row sample, the two hashes in the pre-registration, and its signature.

## 15. 2027-01-02, eighth answer: final build
Sheets 25 (one reply) and 26 (26 labels) are read by the advisor and signed by the founder. **Built: 15,752 rows, dataset sha256 `57078d0fba1106fcde7d9effc847b3dc94c716ca929da0f66f1c97553be96419`,** 17 of 17 gates, 0 shape flags, the same 15,231 questions, 0 near DEV. **Left:** the founder's reading of the new 30 rows (`docs/founder_sample_v22_30.md`), then the signature on the pre-registration, then the training cell is pinned.

## 16. 2027-01-02, ninth answer: row 15 repaired, 30 approvals carried
Build `f9adb31c15c58f927f6dcaf13a967606303b898a59276db40c2593d7efeb5acd`. **Left: the signature on the pre-registration, then the training cell is pinned.**
