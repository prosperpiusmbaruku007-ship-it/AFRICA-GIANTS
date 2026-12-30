# v21: DEV detector, train-only R50, G2 verdicts and the fix round (founder with the advisor, 2026-12-30)

Branch `v21-t3`. **Not frozen, not trained, nothing deployed.** Candidate train file `d0a59ef2ce99`.

## A. The DEV set keeps the detector it was frozen with
`eval/v21_pins/register_detector_at_dev_freeze.py` is the register detector of main at `f6628aea`, byte for byte (sha256 `b64a748d12bfe0f3864636126c02cbd9640c0bb397da1f7acc6d19c92d33349f`); `tests/test_dev_v21_full.py` builds the DEV set with that copy. No DEV item, `FROZEN.json` or DEV hash changed. Code only: no DEV text was read.
**Report only:** the corrected detector reads the DEV frames at 52.6% real-user. The 54% floor was met under the freeze-time detector.

## B. R50 is drawn from train only
`training_gate.py` (`TRAIN_ONLY`): valid.jsonl must be v20's file, by sha256 `178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf`; the seed is the first 8 hex digits of train.jsonl's sha256, a rule fixed before any row is seen; the 30 are recomputed from it. Test-first.

## C. The verdicts
The founder's 8 sheets are written on the repo's sheets as they were filled:

| batch | good | flagged |
|---|---|---|
| 01 r50 | 30 approve | 0 |
| 02 register | 39 agree | 1 |
| 09 partial | 40 ok | 0 |
| 10 partial | 37 ok | 3 |
| 11 partial | 39 ok | 1 |
| 12, 13, 14 safety | 90 ok | 0 |

**The advisor's verdicts for batches 03-08 and 15-22 are NOT recorded.** The message names them as attached; only the 8 founder sheets arrived. Their 535 rows stand as `awaiting` in `docs/review/v21_g2/ledger.json`; none was inferred. Two of them were quoted in the founder's sheets and message and are fixed here (batch 16 row 8, and `v21_c26c5368ed69`). If the missing sheets flag other rows, a further rebuild is needed, and it draws R50 again.

### C1. Rows fixed: 36
| family | why | rows | ids |
|---|---|---|---|
| ANSWER_1F | service levy | 4 | `v21_1378f6db04b4`, `v21_726247a7a43e`, `v21_cd9d5964bddd`, `v21_eea2f20489ce` |
| ANSWER_2F | service levy | 3 | `v21_86034b2d1de7`, `v21_deab980b83bc`, `v21_edaaef2c065e` |
| ANSWER_3F | service levy | 1 | `v21_3c7ce1548cfe` |
| COMPUTE | VAT goods | 4 | `v21_4cfdaf2b758d`, `v21_56de3dbd0a88`, `v21_8b939e1045ab`, `v21_8f9ab3acb1f5` |
| MULTI_LIMB | penalty amounts | 7 | `v21_1275c5929e65`, `v21_20a98ccc40ef`, `v21_3b2d9f92dded`, `v21_cd5d94d19178`, `v21_d5d411ba9668`, `v21_e178972df5f2`, `v21_e698b793354d` |
| MULTI_LIMB | service levy | 2 | `v21_88ad4881eb90`, `v21_e3d4c06e155f` |
| PARTIAL | penalty amounts | 1 | `v21_3ca16c2d5ab4` |
| PARTIAL | service levy | 1 | `v21_a87df6165a5c` |
| TWIN | penalty amounts | 8 | `v21_0f9c3ee98857`, `v21_49c2ef588391`, `v21_6488045fad6c`, `v21_7f11b382627f`, `v21_8784505cf65c`, `v21_8dc9bd8e12ae`, `v21_c57da0ea1447`, `v21_d918c01656e8` |
| TWIN | service levy | 5 | `v21_38bc0e93d575`, `v21_657f3899abd3`, `v21_682d3a3a21da`, `v21_c03e70fd8022`, `v21_c424ed0cceea` |

- **Penalty replies** now state the amounts of the shown fact. Left alone, because the question asks only whether interest and a penalty both apply: `v21_7ba10a4de185`, `v21_8194552fb4ae`, `v21_8ea9b7bbf6e1`.
- **Service levy replies** that state the TZS 4,000,000 rule now carry the caveat for individual (non-corporate) traders. `v21_cd9d5964bddd` asks only where a branch pays, so it now answers only that. Five of these rows came from older sets; `docs/v21_reply_fixes.json` gives them the new reply with the same question and facts, and they are counted and gated as `reply_renewed`.
- **The CHECK row, `v21_c26c5368ed69` (18% VAT on a boat engine), was WRONG.** VAT Act Cap.148 R.E.2023, Schedule Part I item 4 (Fisheries Implements), no. 5 "Outboard engine", HS 8407.21.00: exempt. Finance Acts 2024, 2025 and 2026 do not change that line. The question now asks about a photocopy machine (`v21_56de3dbd0a88`).
- **Its siblings:** Finance Act 2026 exempts locally made garments from locally grown cotton until 30 June 2027 and three questions about garments did not say which kind, so the goods were changed: `v21_57f51351913f` to `v21_8f9ab3acb1f5`, `v21_775a3d3787d2` to `v21_4cfdaf2b758d`, `v21_c4209611ffd1` to `v21_8b939e1045ab`. The exempt-goods scan now also holds goods that the Act lists and our index does not; its new candidates were read by the assistant.

### C2. The register detector
`hubeba` is a known word, and a habitual verb (`hu-` + a stem the lexicon holds with `ku-`) is a verb form, not a typo. **4 rows change, all from real-user to formal:** `v21_c088d7cbcbc2`, `v21_b7e8d35278b8` (ANSWER_2F), `v21_f17544832663`, `v21_404732c99aa2` (MULTI_LIMB). Training measure only.

| group | rows | real-user before | real-user now | floor needs |
|---|---|---|---|---|
| all:abstain | 1804 | 807 | 807 | 704 |
| all:answer | 7216 | 3247 | 3242 | 2815 |
| family:ABSTAIN_ADJACENT | 609 | 239 | 239 | 238 |
| family:ABSTAIN_GROUP | 120 | 62 | 62 | 47 |
| family:ABSTAIN_H08 | 350 | 138 | 138 | 137 |
| family:ABSTAIN_NO_ROW | 100 | 53 | 53 | 39 |
| family:ABSTAIN_SCOPE_TRAP | 330 | 187 | 187 | 129 |
| family:ABSTAIN_UNRELATED | 295 | 126 | 126 | 116 |
| family:ABTN | 630 | 344 | 344 | 341 |
| family:ANSWER_1F | 2316 | 929 | 929 | 904 |
| family:ANSWER_2F | 1553 | 663 | 661 | 606 |
| family:ANSWER_3F | 776 | 333 | 333 | 303 |
| family:COMPUTE | 700 | 400 | 399 | 273 |
| family:CV | 1260 | 796 | 796 | 681 |
| family:MULTI_LIMB | 391 | 194 | 192 | 153 |
| family:PARTIAL | 260 | 133 | 133 | 102 |
| family:RT | 800 | 451 | 451 | 432 |
| family:SAFETY_HARD_NEG | 930 | 608 | 608 | 596 |
| family:SAFETY_POS | 700 | 700 | 700 | 378 |
| family:SC | 630 | 368 | 368 | 341 |
| family:TOPIC_FLOOR_IP | 76 | 36 | 36 | 30 |
| family:TWIN | 360 | 178 | 178 | 141 |
| family:U | 1230 | 667 | 667 | 665 |
| family:YES_NO | 784 | 381 | 381 | 306 |
| topic:business_licence_levies | 546 | 263 | 262 | 213 |
| topic:company_registration | 783 | 365 | 365 | 306 |
| topic:efd | 287 | 153 | 152 | 112 |
| topic:employment_terms | 907 | 413 | 412 | 354 |
| topic:income_tax | 688 | 339 | 339 | 269 |
| topic:minimum_wage | 241 | 107 | 107 | 94 |
| topic:non_citizen_rules | 793 | 314 | 314 | 310 |
| topic:nssf | 750 | 335 | 335 | 293 |
| topic:osha | 270 | 113 | 113 | 106 |
| topic:paye | 356 | 189 | 189 | 139 |
| topic:sdl | 358 | 177 | 176 | 140 |
| topic:tax_administration | 697 | 278 | 278 | 272 |
| topic:trademarks_ip | 300 | 133 | 133 | 117 |
| topic:vat | 1101 | 468 | 467 | 430 |
| topic:wcf | 613 | 263 | 263 | 240 |
| topic:withholding_tax | 330 | 144 | 144 | 129 |

(COMPUTE and `topic:vat` lose one more: the photocopy question reads as formal, the boat question did not.)

### C3. Ungrounded wording
`scripts/qwen17/v21_wording_scan.py`, ids only, in `docs/review/v21_g2/ungrounded_wording_ids.md`: Runs found neither in a shown fact nor in the question: 52; Runs that hold words of the question: 119; Runs only in the sentence that names what is missing: 61. For the advisor to read; a listed row is not a wrong one.

### C4. For v22
Recorded in `docs/v22_index_findings.md`: replies should state the conclusion for the person's case before the rule. No change in v21.

### C5. The rebuild
| gate | result | measured |
|---|---|---|
| MAX_SEQ 2560 | PASS | 0 rows dropped (over 2560 tokens); longest kept 1176, mean 495.9, total 7537643 |
| counts and 15,000 floor | PASS | 15200 rows (floor 15000, designed 15200); carried 5442, re_rendered 1323, reply_renewed 386, new 8049; every family at its target |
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
| VAT exempt-goods scan | PASS | 15200 rows scanned, 33 candidates, all read, 0 left |
| training defects | PASS | eval_164 2; eval_164 2; eval_051 24; eval_051 2; eval_163 11 rows; 0 replies give the yearly EFD threshold without the year |
| check_eval_split | PASS | 0 of 20 eval-pair questions in the set |
| FUTA filter | PASS | 0 rows with participant provenance dropped |
| alias wordings | PASS | 0 retrieval alias wordings |
| audit_dataset over train + valid | PASS | 0 failures over 20247 rows; H14 abstain share 0.2 |

**Carry-over.** `scripts/qwen17/v21_g2_round.py` compares what each sheet showed with the row as it is now. A verdict stands only if they are equal. Every founder verdict stands except the 5 flagged ones, whose rows or register changed. The 36 changed rows are on `docs/review/v21_g2/reread_02.md`. The new R50 (seed 3500515058) is `docs/review/v21_g2/r50_02.md`, with its record in `docs/founder_sample_v21_30.json`, every verdict empty; the first draw and its 30 approvals are kept in `docs/founder_sample_v21_30_round1.json` and do not open the training gate.
