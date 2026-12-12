# v18 coverage fill: result (2026-12-12). Built, audited, floors re-measured, new random 30 DRAWN. NOT approved. NO training until the founder approves the 30.

Dataset `datasets/qwen17_v18`, sha256 `8b1dd30d9934` (train + valid), seed 2333987597. **Audit: 0 failures over 14,894 rows** (A1-A15). Train 11,277 / valid 3,617 (new rows 10,978: 8,833 train + 2,097 valid; 2,444 replay; 1,520 old v17 valid rows kept untouched). Abstain share of train answers 18.69% (<= 20%).
Harness: `eval/controls/measure_v18_coverage_floors_2026_12_12.py after_fill` (committed before this run, R18); raw `eval/results/v18_coverage_gaps_after_fill_2026_12_12.json`, `docs/v18_coverage_gaps_after_fill.md`.

## Before / after (gaps against the pre-registered floors, `2026-12-12_v18_coverage_floors.md`)
| floor | before | after | closed | open |
|---|---|---|---|---|
| a topic writer rows | 7 | 4 | 3 | efd train 142/150, efd valid 15/30, trademarks_ip train 32/150, valid 18/30 |
| b servable facts | 96 | 10 | 86 | 10 (4 of them measured for the first time: the per-fact floor replaced the old topic floor); see below |
| c understand rules | 83 | 30 | 53 | 20 train gaps (30-39 of 40) and 10 valid gaps (5-9 of 10) |
| d safety classes | 0 | 0 | | |
| e topic share | 1 | 0 | 1 | |
| f abstain share / audit | 0 | 0 | | |
| **total** | **187** | **44** | **147** | **44** (40 carried over, 4 first measured) |

## Open, with the reason
- **trademarks_ip train 32/150: FACT-LIMITED** (one servable trademark statement; more rows would be padding). R28 item in `docs/regen_pending.md`. Valid 18/30 is the same cause.
- **efd train 142/150, valid 15/30:** the authored situations were reduced by the build filters (sealed-set paraphrase guard, near-duplicate of a valid question, A10/A12); not diagnosed row by row. Close with a later authored top-up.
- **Floor b, 10 facts, each 1-3 situations short of 5 train (or 1 valid short):** business_licence_group_a_brela_vs_council 4, business_licence_late_penalty 3, business_licence_one_per_place 4, council_service_levy_in_lieu_of_produce_cess valid 1 of 2, employment_particulars_required 4, gn605a_effective_date 4, osha_registration_before_operations 4, severance_pay_income_tax 4, tin_apply_duty_scope 2, wcf_new_employer_registration 3. The nine newly approved facts are all at or above the floor except OSHA (4 of 5; 1 before the statement-row questions were added). The five older facts went from 0 to 2-4.
- **Floor c:** the replay floor reported no shortfall by its own count (40 per rule); the harness counts distinct situations and still finds 30 short by 1-10. SF11 and TN05 are closed.

## What changed in this round
- Statements 1-9 of `docs/answer_statements/coverage_batch_2026_12_12.md` approved by the founder 2026-12-12 as BATCH_12 (ten statements: #9 split into two, each within 360 characters; #3 and #6 with the founder's wording). TMDA (Finance Act 2019 ss.25, 40), OSHA (OSH Act 2003 s.16) and the presumptive exclusions (Cap.332 R.E.2023 First Schedule para 2(1)(a); Finance Acts 2024-2026 read, none amends it) were read from primary text and confirmed.
- Nine facts are tagged Mainland (all except the PAYE example); each has a Zanzibar abstain pair (48 rows in total with the earlier 15 facts' pairs).
- 70 authored situations (5 train + 2 valid per statement) in `docs/qwen17_authored_questions_v18/coverage_batch_2026_12_12.json`, plus 60 statement-row questions (6 per statement) in `docs/qwen17_authored_questions/batch_12a.json`, which `tests/test_qwen17_statement_rows.py` requires for every approved statement.
- **Audit A4 exemption (a ruling for the founder to confirm):** 15 of the 1,520 untouched old v17 valid rows carry the v17 wording of `vat_exempt_education_materials`, which the approved split replaced, so A4 flagged them. The old valid file is the fixed yardstick of the stop number (0.0866); I extended its existing exemption (A10/A11/A12/A14) to A4 rather than edit or drop those rows. No train row teaches that wording. Reversible in one line (`audit_dataset.a4`).
- **Three build runs:** (1) the first run's audit failed A4 on those 15 old-valid rows; I changed the replay filter, rebuilt, and the sha came out identical, so I reverted that no-op change and fixed the audit instead (run 2). (2) The pre-push hook then found two tests failing on the committed dataset: the statement-row test needs authored questions for every approved statement (60 added), and `test_build_v18` did not know the Zanzibar-asks-a-Mainland-fact rows carry their fact deliberately (exempted, A13 holds them). The 60 questions change the dataset, so run 3 is the final one: sha `8b1dd30d9934`. Nothing was shown to the founder from runs 1 and 2.

## Numbers for the top-up
New-row and replay mix and the stop number are unchanged (stop if old-valid eval_loss > 0.0866). Train bytes grew about 11% over the approved v18 build (25.8 MB to about 28.8 MB), so the top-up estimate scales from the 2.2-2.5 h of the 10,153-row build: **about 2.4-2.75 h of training + about 0.5 h load and mirrors = about 3-3.3 h** (a scaled estimate; tokens not re-counted).

## Reading material
`docs/founder_sample_30_v18.md` (the R50 random 30; 19 of the 30 are new v18 rows) and `docs/v18_new_rows_reading_list_20.md` (20 new rows: 6 helper-authored answers, 4 helper-authored understand rows, 6 from the nine newly approved facts, 4 others; reading aid only).
