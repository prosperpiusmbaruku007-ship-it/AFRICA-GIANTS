# Training-row findings, all fixed in v22 (no v23)

Found while the founder and the advisor read the first v22 30-row sample. **Founder with the advisor, 2027-01-02: there is no v23 list; everything that can be fixed is fixed in v22.** The old ids below leave the training file and the new rows take their place (sheets 25 and 26, signed by the founder 2027-01-02).

## 1. A reply that does not open with what was asked
**FIXED IN v22** (`docs/review/v22_reads/batch_25.md`, `v22_e503c24387c5`). `v21_8bdc59f8e7e6` (sample #10) opens with paternity leave before it answers the 4 days asked.

## 2. Deadline questions labelled as a count
**FIXED IN v22,** all 8 in both tables, and 18 more that a scan of all understand rows found (`docs/review/v22_reads/batch_26.md`; `docs/review/v22_deadline_label_scan.md`).

A question about how long somebody has to act should be `deadline / deadline_when`, as 89 others are (the advisor's count).

| id | label now (task / ask_type) | topic |
|---|---|---|
| `v21_dd625e296186` (sample #30) | other / threshold_count | wcf |
| `v21_7462265f35ed` | other / threshold_count | employment_terms |
| `v21_a1ee004c20e0` | other / threshold_count | tax_administration |
| `v21_605e2ead4666` | other / threshold_count | tax_administration |
| `v21_99acca3485d1` | other / threshold_count | tax_administration |

`v21_b34a988155f0` was looked at and is right (its first part is a count). `v21_d7cb3d9a2c06` (a court summons, out of scope) was first ruled right; the advisor withdrew that and it is relabelled too.

**Three more with the same fault in other words,** confirmed by the advisor:

| id | label now | topic |
|---|---|---|
| `v21_75d054c233d4` | other / threshold_count | wcf |
| `v21_8edd7efcf597` | other / threshold_count | wcf |
| `v21_677256ad3b03` | other / threshold_count | tax_administration |

 Questions about the length of a leave or a notice period are correctly a count, and are not listed.
