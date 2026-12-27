# v21 pilot: founder samples recorded (29 approved picks per arm), two rows dropped, bundles built (NOT RUN) (2026-12-27, second paste)

## 1. Advisor verdicts on `docs/review/pilot_samples_for_review_v2.md`, recorded as the founder's (2026-12-27)
Arm A: approve all except **#25 `q20_00298_k2`: REJECT (AMBIGUOUS)**: a shown fact states that personal / family expenses are not deductible, which answers part of "which expenses are not deductible"; under decision A it is not a clean abstain.
Arm B: approve all except **#2 `q19_00791`: REJECT**: topic company_registration (the BRELA annual-return late fine, TZS 2,500 a month) but the reply gives the TRA tax-return penalty (TZS 300,000): a wrong answer inherited from v19 train (spec finding: `2026-12-24_v21_phase0_root_causes.md` Phase 0h).

## 2. Decisions
1. **The base row `q20_00298` is removed from arm A (all its renders); `q19_00791` from arm B** (and from arm A's P2 pool, where it was in no row). Balance and the B/A token match are kept and both reported below.
2. **No redraw** (the pilot is an instrument, never a candidate; each defect rate is 1 in 30). The founder samples are recorded as the **29 approved picks per arm** against the rebuilt train sha256 and the pinned v20 valid sha256, with the rejected row and its reason listed. Implementation: `pilot_gate.py record-frozen` writes `docs/founder_sample_pilot_<arm>.json` in mode `frozen_draw_minus_rejected`; the gate (`frozen_sample_problems`) refuses unless picks == the original 30-id draw minus the rejected, every pick is still a row of the CURRENT train file, no rejected row is, every verdict is approve, and it is recorded as the founder's with a date. A rebuild voids it, as before. The original draw (its train sha256 `c7b3e8ba...` / `46de7eaa...`, seed, ids) is inside the record.
3. SPEC finding recorded (Phase 0h).

## 3. A build defect the first rebuild exposed (fixed, so the advisor's approval still describes the bytes)
Dropping `q20_00298` INSIDE the P3 / P4 selection loops shifted the fact-position rotation (`len(P3) % 2`, `len(P4) % 3`) of every later row and changed which rows fill P3 and P4 (`q20_00408_k3` left, two new rows entered): **175 arm A rows changed, 5 of them approved picks** (their fact order was no longer what the advisor read). The drop is therefore applied AFTER the selection (`BASE_DROPPED_LATE`), and the dropped slot is refilled in place by the next unused candidate at the same position. Result, measured against the committed `48fbdf0` files: **arm A: 1 row removed (`q20_00298_k2`), 1 added (`q20_00877_k2`), 0 other rows changed; arm B: 1 removed (`q19_00791`), 1 added (`q19_03472`), 0 other rows changed; all 29 approved picks per arm byte for byte what the advisor read** (`tests/test_pilot_v21p.py::test_the_29_approved_rows_are_byte_for_byte_the_rows_the_advisor_read`). The 2 added rows were not in any sample; they pass the audit over all rows like every other row.

## 4. Measured after the rebuild
| | arm A | arm B |
|---|---|---|
| rows | 1,104 (P1 551, P2 318, P3 173, P4 62) | 1,104 (AN12 two-fact) |
| train sha256 | `d0203a3dd01396c8cccbab50f8b18ec44775323251fdc3a9eb2ab9da463fe812` | `bcc691d97b8e9e27244c0a9a19e6c251979138f552d76d955ed554a1f702519d` |
| train + valid sha256 (receipt) | `1c8aca75f9921cf9fcfe7e0c56e2d78b347d3719591b3843da64bdae0d4be27f` | `a52e00a29cf3d584d353ec42d99fdf0a48b9f684967aaee2af29dafd9fb33ae7` |
| audit over all rows (v20's audit environment) | 0 failures | 0 failures |
| abstain share, combined with v20 train | 1 fact 0.2000, 2 facts 0.2000, 3 facts 0.1994, overall 0.1999 (unchanged) | (no abstain rows) |
| tokens | 459,752 | 557,951; **B / A = 1.2136** (was 1.2136) |
| DEV overlap | 0 exact, 0 near-duplicate, 0 shared 8-gram | same |
| pilot gate | **CLEARED** (sample of 29 approved) | **CLEARED** (sample of 29 approved) |

## 5. A defect found by reading the eval cell (fixed test-first)
`kaggle/RUN_PILOT_EVAL_V21P_2026_12_25.md` pinned the DEV r3 files (582 prompts, 194 items) but still ASSERTED 630 prompts and 210 items (the first freeze) right after the pin check, so the real run would have crashed before any GPU work. Fixed in the generator (582 / 194; R46 line 582 x 3 = 1,746 passes); `test_the_eval_cells_own_dev_count_assertion_matches_the_frozen_dev_r3_files` reads the counts from the frozen files and was watched failing on the old cell. Nothing was run.

## 6. Prepared, not run
Bundles built (`scratch/kaggle_bundle_pilot_A`, `_B`: train.jsonl, valid.jsonl, training_receipt.json; no eval file). Cells extracted to `kaggle/pilot_train_A_cell.py`, `pilot_train_B_cell.py`, `pilot_eval_cell.py` (in `.git/info/exclude`). Steps for the founder: `kaggle/PILOT_RUN_STEPS_2026_12_28.md`. Nothing deployed; no GPU, no model, no sealed file.
