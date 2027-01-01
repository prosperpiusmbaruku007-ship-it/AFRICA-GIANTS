# v22: the search check failed on two texts; every new row is read

**2027-01-01, the founder with the advisor.** Nothing trained, nothing deployed, no sealed file read.

## 1. Search check, first run: FAIL
The founder's file is kept as sent: `eval/controls/v22/v22_vectors.json`, sha256 `39e0a8221bee3a1bb9f5d814c6cd21a131e9a9695cdc6b4e4d24c3819697577e` (matches the RELAY line). The machine reproduced the frozen index (25 of 25, 8 of 8). **The bar is not changed.**

### The five failures (all are gate questions; no probe and no guard failed)
| id | best result before | best result after | correct key(s) on record | caused by |
|---|---|---|---|---|
| eval_055 | `vat_standard_rate` | `vat_insurance_exempt_kinds` | `vat_standard_rate` | `vat_standard_rate`: its own new text fell |
| eval_186 | `small_headcount_still_register` | `OSHA_safety_officer_threshold` | none recorded | `OSHA_safety_officer_threshold` rose |
| eval_190 | `small_headcount_still_register` | `OSHA_safety_officer_threshold` | none recorded | the same |
| eval_217 | `osha_vs_wcf_roles` | `OSHA_safety_officer_threshold` | none recorded | the same |
| eval_216 | not changed | not changed | `small_headcount_still_register`, `osha_registration_threshold_b004` (the second one was lost) | the same: it took the place |

**Worth knowing:** eval_186, 190 and 217 ask whether an OSHA safety officer must be hired. There the search moved **to** the fact about safety officers. By reading, those three look like improvements; the bar counts them as changes all the same, and it stands. eval_055 and eval_216 are real losses.

### The five "to read" (a shown fact left; not failures)
| id | left | why |
|---|---|---|
| eval_064 | `efd_receipt_per_transaction_no_minimum` | the broken-EFD fact scored higher and left it behind; the question is about a broken EFD |
| eval_176, eval_217 | `osha_vs_wcf_roles`, `small_headcount_still_register` | the safety-officer fact scored higher and left them behind |
| eval_186 | `osha_registration_before_operations` | the same |
| eval_177 | `osha_licence_renewal_frequency` | `risk_assessment_frequency` took the place; the question is about inspections |

### Training questions that lost their fact (no bar)
| question | fact | rank | cause |
|---|---|---|---|
| v21_d3846cbf9783 | OSHA safety officer | 2 to 11 | its own text: "ni kuteua, si kuajiri mtu mpya" was gone |
| v21_d08737774233 | OSHA safety officer | 3 to 7 | its own text |
| v21_d40e3b44c7e0 | OSHA safety officer | 1 to 4 | its own text, most likely |
| v21_cd9353968a95 | risk assessment | 1 to 3 | its own text, most likely: the only one of the 13 whose rank moved |
| v21_e8021ea73ed0 | `wcf_accident_reporting_deadline` | 3 to 4 | **inferred** from the topic: risk assessment |
| v21_573f1cdff7b8 | `efd_threshold_tzs_11m` | 3 to 4 | **inferred**: broken EFD |
| v21_f3fd9e7c14af | `vat_deferment_threshold_percentage` | 3 to 4 | **inferred**: VAT rate |

The file holds a question's own rank, not which fact took the place, so the last three cannot be proved from it. The ids in rows 1 to 4 are read from the ranks. The second run prints the cause of each.

## 2. Two revised texts, PROPOSED
`docs/review/v22_index_texts_revised.md`: v21, approved and proposed next to each other. Only the two facts behind the failures are revised. **`efd_device_failure_steps` and `risk_assessment_frequency` stay as approved:** neither caused a failure of the bar. Risk assessment cost one training question its place in what is shown (rank 3, still in the top four).

## 3. Second run
`kaggle/RUN_V22_VECTORS_2.md`, CPU, after the founder approves the texts. Same bar, same questions, same hard stop. Rule set before the run: the four texts are added one at a time, in this order: broken EFD, risk assessment, VAT rate, OSHA. A text stays only if the whole bar is still clear with it. **Fallback (founder):** a fact that fails keeps its v21 text in v22, and the problem is recorded for v23. One more run is enough whatever the result.

If a fact falls back, its re-read rows must go back to fit the v21 text. For VAT that text calls 16% a narrow exception in force; for OSHA it gives only "more than 20". That is a known cost of the fallback.

## 4. Reading
| | read | ok | BAD | |
|---|---|---|---|---|
| hard abstains 01-04 | 160 | 151 | 9 | 94.4%, PASS |
| pairs 05-08, second pass | 160 | 154 | 6 | 96.3%, PASS |
| hard abstains 09-13 | 200 | 195 | 5 | 97.5% |
| pairs 14-17 | 160 | 157 | 3 | 98.1% |
| **new rows** | **680** | **657** | **23** | |
| re-reads 01-08 | 250 | 248 | 2 | the two BAD rows were rewritten and read ok on sheet 08 |

- Second pass: one change, 07#8 is now BAD. A second pass can only turn an ok into a BAD; the code refuses anything else.
- **Recorded deviation (founder):** 657 rows against the plan of 662. Accepted, no top-up batch.
- **Picker rule:** `gn487a_shareholder_vs_operator_distinction` is never picked for a hard abstain again. It was picked four times: 01#7, 10#11 and 12#34 are BAD and dropped; 11#16 (a question about Ghana) was read ok and stays.

## 5. Signatures
- 05-08: the founder confirmed on 2027-01-01 that he read them himself. The signatures stay, also on 07, where the second pass made one row stricter.
- Nothing from an unsigned sheet enters training. `v22_verdicts.py --blockers` lists what still stops the freeze: today 21 unsigned sheets and the second search check.
- **Sign now:** 01-04, 09-13, 15-17. **Wait with** 14 and the re-read sheets: 14#1, 14#5 and 152 of the 250 re-read rows show one of the two texts. A changed text means those rows are read again, so a signature now would not last.
