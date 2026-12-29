# Stage-2 report, v21: template of the parts added for v21

The decision table and every pre-registered number come first, unchanged. The section below is added by the founder's decision of 2026-12-28. **It is report only: no bar reads it, and it never replaces or adjusts the number over all rows.**

## Rows the retrieval work was aimed at

The retrieval aliases were written after reading these gate rows, so a gain here may show that these rows were reached and not that new questions would be. Print `v21_targeted_rows.format_block(block(verdicts))` with the judge verdicts of the run and copy the numbers here.

| group | correct / judged / n, v21 | live baseline, re-judged |
|---|---|---|
| all 400 (the pre-registered number) |  |  |
| the 18 targeted rows |  |  |
| of them, the 13 alias targets |  |  |
| the 382 rows not targeted |  |  |

**Always state the "not targeted" line next to the headline.** A row with no reply or no verdict is NOT MEASURED, never a pass.

| gate row | alias target | expected fact(s) | v21 | live |
|---|---|---|---|---|
| `eval_003` | yes | `vat_registration_threshold_six_months` |  |  |
| `eval_027` | no | `vat_withholding_formula_correct` |  |  |
| `eval_029` | yes | `vat_refund_when` |  |  |
| `eval_057` | yes | `efd_device_failure_steps` |  |  |
| `eval_058` | yes | `efd_customer_must_demand_receipt` |  |  |
| `eval_065` | yes | `efd_approved_supplier_verification` |  |  |
| `eval_076` | yes | `tin_apply_deadline`, `tin_apply_duty_scope` |  |  |
| `eval_080` | no | `brela_what_is_brela` |  |  |
| `eval_108` | yes | `nssf_penalty`, `nssf_payment_deadline` |  |  |
| `eval_145` | yes | `gn487a_msaidizi_definition`, `gn487a_license_lending_is_facilitation` |  |  |
| `eval_151` | yes | `gn487a_prohibited_activity_2` |  |  |
| `eval_154` | yes | `gn487a_visa_revocation` |  |  |
| `eval_164` | yes | `gn487a_penalty_noncitizen`, `gn487a_visa_revocation` |  |  |
| `eval_166` | yes | `gn487a_penalty_noncitizen`, `gn487a_visa_revocation` |  |  |
| `eval_224` | yes | `tra_vat_registration_online`, `vat_late_registration_penalty` |  |  |
| `eval_235` | no | `minimum_monthly_contributions_for_retirement_pension`, `nssf_retirement_age`, `pensionable_age` |  |  |
| `eval_326` | no | `paye_bands_monthly_2025_26`, `paye_bands_with_examples`, `paye_nonresident_flat_rate` |  |  |
| `eval_332` | no | `gn487a_msaidizi_definition`, `gn487a_penalty_citizen_facilitator`, `gn487a_penalty_noncitizen`, `gn487a_prohibited_activity_1`, `gn487a_wholesale_retail_exceptions`, `gn487a_wholesale_retail_meaning` |  |  |

**Before stage 2:** the gate answer of `eval_076` is read by a person in the re-judge. It says a BRELA certificate and a TIN are separate and both are needed; the index fact `tra_company_return_filer` says a company's BRELA number is its TIN. The gate is not changed by this note.
