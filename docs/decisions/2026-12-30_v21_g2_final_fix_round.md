# v21: the advisor's G2 verdicts and the final fix round (founder with the advisor, 2026-12-30)

Branch `v21-t3`. **Not frozen, not trained, nothing deployed.** Candidate train file `aa707b6df8c3`. It replaces `d0a59ef2ce99` (first fix round, `2026-12-30_v21_g2_verdicts_and_fix_round.md`).

## Verdicts recorded
The file as received is `docs/review/v21_g2/advisor_verdicts_2026-12-30.md`. Batches 03-08 and 15-22: 535 rows, 527 ok, 7 BAD, 1 CHECK, written on the sheets; 03-08 are signed by the founder. `reread_02.md`: 36 of 36 ok. `ungrounded_wording_ids.md` carries the advisor's reading (52 read, 22 of the other 180 sampled). Two flagged rows were already put right in the first round (`v21_38bc0e93d575`, `v21_c26c5368ed69`).

## The seven rows and their siblings
| flagged | what was done | siblings |
|---|---|---|
| `v21_abc8703e8c09` | it stays an abstain and now shows the hotel levy, which does not answer | none: the two other abstains on the market-dues fact ask who pays, not how much |
| `v21_61bf3576bb20` | now shows the fact on severance after retrenchment, which says nothing about notice | none |
| `v21_7cc71b6d1bfb` | now shows the CMA 30-day mediation limit, which says nothing about a form or a representative | none |
| `v21_99cc9616ab6f` | the reply works the amount out: TZS 119,500 | none: every other row that names a price and asks for shillings already does; the two others that name a price ask for the rate |
| `v21_5f8f6410a1a7` | "au chini ya usimamizi wake" removed | nine rows with the same words: seven corrected, two replaced (below) |
| `v21_609f969d9993` | replaced by `v21_3beab1383897`, which answers "Ndiyo" and states both sellers | none: every other yes/no on a yearly EFD threshold already says "Ndiyo" |
| `v21_852af1b9c47d` | the business is now a hardware company: `v21_af55a0d51d1a` | see the scan |

**Sector scan (60% loss rule or AMT).** Every answered row on either rule was read. No other question names a business in agriculture, fishing, livestock, health, education or tea and gets the general rule: each says the rule does not apply, or abstains. `v21_6fa96920e6cf` names a charcoal company ("kampuni ya mkaa"), which is outside the verdict's list; it is unchanged and named here for the advisor.

**Three rows were replaced instead of re-worded.** `v21_609f969d9993`, `v21_219bab8aabbe` and `v21_a098aed32869` are old questions that sit close to other old questions. Gate B5 allows that only for a row carried byte for byte, so a new reply on the same question is refused. The gate was not touched: the three rows left the set (`docs/v21_swapped_out.json`), and new questions take their places: `v21_3beab1383897`, `v21_65b594844c39`, `v21_60d027abb535`. `swap_out` can now also drop a real-user row, only when its entry says so.

**In the validation file, unchanged:** the five rows `q18_11156` to `q18_11160` still hold "au chini ya usimamizi wake". valid.jsonl is v20's file byte for byte and training_gate.py pins it.

## Rows changed: 16
| family | rows | ids |
|---|---|---|
| ABSTAIN_GROUP | 1 | `v21_abc8703e8c09` |
| ABSTAIN_H08 | 2 | `v21_61bf3576bb20`, `v21_7cc71b6d1bfb` |
| ANSWER_1F | 6 | `v21_5f8f6410a1a7`, `v21_60d027abb535`, `v21_65b594844c39`, `v21_99cc9616ab6f`, `v21_f748c0fdd264`, `v21_fddadc5de725` |
| ANSWER_2F | 4 | `v21_266c50f96ace`, `v21_30d537d44930`, `v21_8a1d97b8137d`, `v21_b77a3475a874` |
| ANSWER_3F | 1 | `v21_72e1fdbee850` |
| COMPUTE | 1 | `v21_af55a0d51d1a` |
| YES_NO | 1 | `v21_3beab1383897` |

## Gates on the rebuilt set
| gate | result | measured |
|---|---|---|
| MAX_SEQ 2560 | PASS | 0 rows dropped (over 2560 tokens); longest kept 1176, mean 495.9, total 7537398 |
| counts and 15,000 floor | PASS | 15200 rows (floor 15000, designed 15200); carried 5433, re_rendered 1321, reply_renewed 394, new 8052; every family at its target |
| abstain 20.0% per shape | PASS | answered {1: 3308, 2: 2648, 3: 1260}, abstain {1: 827, 2: 662, 3: 315}: 20.0% in every shape |
| register floors 39/54/64, address cap 20% | PASS | 40 groups measured, none below its floor |
| B5 near-duplicates and point-3 cap | PASS | 0 pairs at or above 0.7 word overlap or an 8-word run, over 14940 questions and 14239 older ones; most rows on one one-fact reply 6 (cap 6) |
| same-topic distractor cap | PASS | 240 abstain rows show a same-topic fact, at most 300 |
| topic share 12% (PARTIAL, abstain) | PASS | largest share 12.0% (ABSTAIN_ADJACENT, non_citizen_rules), at most 12% |
| DEV isolation | PASS | the guard's file is current against the frozen DEV files; 0 assembled rows among its 2 refused questions |
| PC8 worked figures | PASS | 2451 proven figures in 707 replies recomputed by production's function; 0 other figures from outside question and facts |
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

## Sheets
Every verdict on an unchanged row stands; no sheet row is awaiting. To read: `docs/review/v21_g2/reread_03.md` (16 rows) and `docs/review/v21_g2/r50_03.md`, the R50 30 drawn again by the fixed rule (seed 2859498349, record in `docs/founder_sample_v21_30.json`, every verdict empty). `r50_02.md` is void and says so.
