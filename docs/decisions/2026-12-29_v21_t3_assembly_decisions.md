# v21 T3: assembly decisions and the assembled candidate (2026-12-29)

**Status: CANDIDATE, NOT FROZEN.** Sections 1 to 5 are the founder's decisions (with the advisor, 2026-12-29). Section 6 onward is T3's record; it holds no verdict. The signed master plan and pre-registration are not edited.

## The founder's decisions

**1. Topic sizes ACCEPTED as drafted.** A deviation from the plan's topic sizes (B2); no gate covers them. Reason: PAYE and SDL calculations route to the engines, their remaining facts are few, and padding them would repeat the same facts (the B5 cap, parroting). The DEV report gets one line each for PAYE, SDL and employment terms, REPORTED ONLY: `scripts/qwen17/topic_lines_v21.py` (own key, no pass or fail, no other number changes; tested).

| topic (answer and abstain rows) | accepted | assembled |
|---|---|---|
| paye | 355 | 356 |
| sdl | 362 | 358 |
| employment_terms | 905 | 907 |
| company_registration | 781 | 783 |
| income_tax | 696 | 688 |
| trademarks_ip | 297 | 300 |

The small differences are the rows replaced under section 6.

**2. VAT exempt-goods scan before assembly**, over every row. `scripts/qwen17/v21_vat_exempt_scan.py`: 15,200 rows scanned. A candidate names goods the frozen index lists as exempt or zero-rated, and states VAT without saying so. Found wrong: **8 rows (7 texts; one is a PARTIAL and its twin)**: 1F 1, 2F 2, COMPUTE 3, PARTIAL 1, TWIN 1. All were changed to standard-rated goods or services; the carried 2F row left the set and a new row took its cell. 30 candidates remain (ANSWER_1F 7, ANSWER_2F 4, ANSWER_3F 4, COMPUTE 6, MULTI_LIMB 2, PARTIAL 2, TWIN 4, YES_NO 1); each was read by T3 and is right as it stands. The readings are pinned to the text (`docs/v21_vat_exempt_reads.json`); a changed row waits again and the assembly refuses.

| family | old id | new id |
|---|---|---|
| ANSWER_2F | `v21_98da261e09af` | `v21_3ff1761f03ff` |
| ANSWER_1F | `v21_eef417190ce7` | `v21_6b9e78eef71a` |
| ANSWER_2F | `v21_03694011b756` | `v21_8d4baa2a4510` |
| COMPUTE | `v21_08955fe95106` | `v21_d170957665c4` |
| COMPUTE | `v21_58d219143176` | `v21_2782853b62b8` |
| COMPUTE | `v21_ceabae4ee02c` | `v21_508d007fbfbd` |
| PARTIAL | `v21_c0ab6b2d46df` | `v21_ae8e0fdd9906` |
| TWIN | `v21_f9fe1d9edce2` | `v21_f2fee0e74309` |

**3. Each recorded training defect shown fixed, with row ids** (`docs/v21_training_defects.json`): section 7.

**4. `risk_assessment_frequency` is English only: accepted for v21**, recorded in `docs/v22_index_findings.md`.

**5. The hook's job throttle is not touched now.** After the dataset freeze it is fixed test-first. What is wrong: `.githooks/pre-push` runs under `sh`, and `jobs -r` is not an option there (`jobs: Illegal option -r`), so the limit on parallel test groups does nothing. The checks still run and still block.

## 6. What the assembly gates refused first, and what changed

No gate was loosened. Two were wrong in the gate's own code; the rest were rows.

- **Topic ceiling (B2, 12% of PARTIAL and of any abstain family): never enforced by a builder until now.** Six cells were over it: ADJACENT non_citizen_rules 77 (at most 73), UNRELATED vat 48 (35), GROUP vat 26, income_tax 22, sdl 18, minimum_wage 15 (14 each). **42 new abstain rows were replaced** by rows of other topics in the same family and shape, each read beside its facts.
- **Point-3 cap (6 rows per one-fact reply): 24 rows had more than 6 sharers, one had 11.** Likeness is not transitive, and the builders checked only the joining row. `v21_reserve_fit.reply_shared_too_often` now checks the rows already there too (reserve draw, renewed rows, new rows). 16 new replies were rewritten to answer their own angle; the reserve draw moved by 3 rows.
- **One PARTIAL** had moved to two shown facts after its VAT rewording: reworded back.
- **Gate code:** the per-fact cap ignored the plan's one real-user extra per shape; the figure check read "4.0" and "4" as two figures. Both fixed, both tested.
- **MAX_SEQ:** huggingface.co is not reachable here. `scripts/qwen17/qwen_tokens.py` uses the Qwen vocabulary in Alibaba's SDK on PyPI (pinned by sha256; no model, no weights) and refuses to count unless it reproduces the recorded v19 total (6,413 rows, 3,292,641 tokens, longest 1,039). It also gives v18's recorded 5,437,181.

## 7. The recorded training defects

| what the rows teach | rows | ids |
|---|---|---|
| eval_164: one of THREE shown facts holds the whole GN 487A penalty, the whole penalty is asked, the reply gives prison, fine, visa and permit | 2 | `v21_e7e9f7a7511a`, `v21_9324b94246d9` |
| eval_164: the same with one or two shown facts | 2 | `v21_a1bdd7747c2a`, `v21_18cabff478ea` |
| eval_051: the per-sale fact is shown; every sale gets a receipt, no smallest amount | 24 | `v21_33a1b095f115`, `v21_94bac9c2ab70`, `v21_fafb944ca58c`, `v21_668daec9d572`, `v21_3753a1ebe4e3`, `v21_876ce7fb6d21`, `v21_9f60628b1a5a`, `v21_b5b80f26cd26`, `v21_11624fcf4952`, `v21_970876181142`, `v21_c3b7f8da5ec2`, `v21_e2047c4696f4`, `v21_53410c929915`, `v21_d27d2a9fd435`, `v21_40253f465a21`, `v21_2e35a867b63a`, `v21_7661ceaba554`, `v21_1688a2ab1980`, `v21_5cb2b1053cab`, `v21_a119c7ae9edb`, `v21_bad960b0ca48`, `v21_6f6cf8d9eea4`, `v21_f829f12d31c3`, `v21_2b28cacb5d01` |
| eval_051: ONLY the yearly threshold is shown, a per-sale reading is asked, the reply keeps it yearly | 2 | `v21_372f347c93da`, `v21_2d0b21a39bb0` |
| eval_163: a name, licence or identity is lent to a foreigner, the helper fact is shown and the reply answers from it | 11 | `v21_1c0a9706804b`, `v21_4d85d38208f4`, `v21_177c4f236b89`, `v21_6e152f152236`, `v21_dc5aad36dcbe`, `v21_13cd9dc9a674`, `v21_03f0d6dc737a`, `v21_17bceeaa1b7e`, `v21_4169675fb59b`, `v21_dc7e2fde42ea`, `v21_3d0d9d8bc6f5` |

## 8. Every gate on the assembled set

`python scripts/qwen17/build_v21_dataset.py` (about 40 seconds; one refusal writes nothing). train.jsonl sha256 `0c116ef85861993179ceb9809d9c553597ba0c93cd9628c003e680425a300b16`; valid.jsonl is v20's byte for byte (`178dd4d799f1`), because the pre-registration scores V1 to V4 on it. 8,430 new and renewed rows still carry `v21_gate_read: false`: the founder approved the first batches as files, and the G2 reading is owed on the assembled set.

| gate | result | measured |
|---|---|---|
| MAX_SEQ 2560 | PASS | 0 rows dropped (over 2560 tokens); longest kept 1176, mean 495.8, total 7535498 |
| counts and 15,000 floor | PASS | 15200 rows (floor 15000, designed 15200); carried 5442, re_rendered 1328, reply_renewed 381, new 8049; every family at its target |
| abstain 20.0% per shape | PASS | answered {1: 3308, 2: 2648, 3: 1260}, abstain {1: 827, 2: 662, 3: 315}: 20.0% in every shape |
| register floors 39/54/64, address cap 20% | PASS | 40 groups measured, none below its floor |
| B5 near-duplicates and point-3 cap | PASS | 0 pairs at or above 0.7 word overlap or an 8-word run, over 14940 questions and 14239 older ones; most rows on one one-fact reply 6 (cap 6) |
| same-topic distractor cap | PASS | 240 abstain rows show a same-topic fact, at most 300 |
| topic share 12% (PARTIAL, abstain) | PASS | largest share 12.0% (ABSTAIN_ADJACENT, non_citizen_rules), at most 12% |
| DEV isolation | PASS | the guard's file is current against the frozen DEV files; 0 assembled rows among its 2 refused questions |
| PC8 worked figures | PASS | 2443 proven figures in 706 replies recomputed by production's function; 0 other figures from outside question and facts |
| COMPUTE is never engine-routed | PASS | 0 of 700 COMPUTE questions reach an engine |
| replies grounded (new, renewed) | PASS | 0 figures, dates or names from nowhere |
| audit, every row (v20_finish._setup) | PASS | 0 failures over 15200 rows, 28 checks |
| 0h topic against reply fact | PASS | 0 disagreements |
| 0j multi-part and PARTIAL | PASS | 0 covered rows with an unanswered part |
| evaluation overlap | PASS | 0 rows near a gate, suite, hold-out, probe, valid or withheld question |
| do-not-carry list | PASS | 0 of 10 listed rows present |
| frozen index, by hash | PASS | every shown fact of 9020 writer rows is one of the 389 frozen rows |
| rows waiting for a fact | PASS | 0 |
| source rows | PASS | carried rows equal their old bytes; re-rendered rows keep question and reply |
| VAT exempt-goods scan | PASS | 15200 rows scanned, 30 candidates, all read, 0 left |
| training defects | PASS | eval_164 2; eval_164 2; eval_051 24; eval_051 2; eval_163 11 rows; 0 replies give the yearly EFD threshold without the year |
| check_eval_split | PASS | 0 of 20 eval-pair questions in the set |
| FUTA filter | PASS | 0 rows with participant provenance dropped |
| alias wordings | PASS | 0 retrieval alias wordings |
| audit_dataset over train + valid | PASS | 0 failures over 20247 rows; H14 abstain share 0.2 |

| family | rows | carried | re-rendered | reply renewed | new |
|---|---|---|---|---|---|
| ANSWER_1F | 2316 | 961 | 438 | 235 | 682 |
| ANSWER_2F | 1553 | 500 | 214 | 48 | 791 |
| ANSWER_3F | 776 | 80 | 122 | 11 | 563 |
| COMPUTE | 700 | 0 | 0 | 0 | 700 |
| YES_NO | 784 | 11 | 17 | 87 | 669 |
| MULTI_LIMB | 391 | 0 | 0 | 0 | 391 |
| PARTIAL | 260 | 0 | 0 | 0 | 260 |
| TWIN | 360 | 0 | 0 | 0 | 360 |
| TOPIC_FLOOR_IP | 76 | 0 | 0 | 0 | 76 |
| ABSTAIN_H08 | 350 | 0 | 246 | 0 | 104 |
| ABSTAIN_ADJACENT | 609 | 0 | 185 | 0 | 424 |
| ABSTAIN_SCOPE_TRAP | 330 | 0 | 5 | 0 | 325 |
| ABSTAIN_UNRELATED | 295 | 30 | 101 | 0 | 164 |
| ABSTAIN_GROUP | 120 | 2 | 0 | 0 | 118 |
| ABSTAIN_NO_ROW | 100 | 0 | 0 | 0 | 100 |
| U | 1230 | 920 | 0 | 0 | 310 |
| RT | 800 | 326 | 0 | 0 | 474 |
| CV | 1260 | 1192 | 0 | 0 | 68 |
| SC | 630 | 254 | 0 | 0 | 376 |
| ABTN | 630 | 316 | 0 | 0 | 314 |
| SAFETY_POS | 700 | 700 | 0 | 0 | 0 |
| SAFETY_HARD_NEG | 930 | 150 | 0 | 0 | 780 |

## 9. The reading

`docs/review/v21_g2/` (one file per batch, every verdict line empty; `index.json` holds the ids). Seed: the train file's sha256. **Any rebuild voids the sheets and the R50 draw.**

| category | batches | planned | drawn | reader |
|---|---|---|---|---|
| r50 | 1 to 1 | 30 | 30 | founder |
| register | 2 to 2 | 40 | 40 | founder |
| same topic | 3 to 8 | 300 | 240 | advisor first, founder signs |
| partial | 9 to 11 | 120 | 120 | founder |
| safety | 12 to 14 | 90 | 90 | founder |
| topic vs reply | 15 to 18 | 145 | 145 | advisor |
| carried | 19 to 22 | 150 | 150 | advisor |

- **815 rows, not 875.** The plan allowed 300 same-topic rows; the set holds 240 (GROUP 120, ADJACENT and H08 120, carried 0), and all 240 are on the sheets.
- **Topic-vs-reply: the gate flags 0 rows**, so there is nothing flagged to read. The planned 145 places hold a random sample of the same population (new and re-rendered answer rows) instead.
- **R50's 30 are drawn from the TRAIN file only**, as the advisor ruled for the pilot (2026-12-27): the valid file is v20's, already read. Record: `docs/founder_sample_v21_30.json`. `training_gate.py` still recomputes the draw over train and valid, so it would refuse this record. **Open for the founder: give the gate the pilot's train-only limb for v21.**

## 10. OPEN: the corrected register detector and T4's frozen DEV set disagree

T4 froze the DEV set (main) with the detector as it stood before the founder's verdicts of 2026-12-28 and 2026-12-29. This branch holds the corrected one. With both in one tree, 3 of the 51 tests in `tests/test_dev_v21_full.py` fail: the DEV **frames block measures 52.6% real-user, below its 54%**, and two frozen files that record the measurement no longer equal the builder's output. With main's old detector in the same tree, all 51 pass, so the detector is the only cause.

T3 changed neither: the frozen set is T4's, and the detector is the founder's verdict. Merging main into this branch was refused by the pre-push hook for this reason, so the branch is pushed on its own base **without** main's DEV commits. **`v21-t3` cannot be merged into main until this is decided.** Two ways: (A) the DEV set keeps the detector it was frozen with, as a pinned copy beside its builder (no item, prompt or label changes); (B) T4 re-measures with the corrected detector, adds real-user frames and freezes again.
