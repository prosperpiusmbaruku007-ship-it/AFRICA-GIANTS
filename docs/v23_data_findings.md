# Training-row findings, all fixed in v22 (no v23)

Found while the founder and the advisor read the first v22 30-row sample. **Founder with the advisor, 2027-01-02: there is no v23 list; everything that can be fixed is fixed in v22.** The old ids below leave the training file and the new rows take their place, once the two sheets are signed.

## 1. A reply that does not open with what was asked
**FIXED IN v22** (`docs/review/v22_reads/batch_25.md`, `v22_a7983f7464c0`). `v21_8bdc59f8e7e6` (sample #10) opens with paternity leave before it answers the 4 days asked.

## 2. Deadline questions labelled as a count
**FIXED IN v22,** all 8 in both tables (`docs/review/v22_reads/batch_26.md`). A scan of all understand rows found more, which wait for the advisor: `docs/review/v22_deadline_label_scan.md`.

A question about how long somebody has to act should be `deadline / deadline_when`, as 89 others are (the advisor's count).

| id | label now (task / ask_type) | topic |
|---|---|---|
| `v21_dd625e296186` (sample #30) | other / threshold_count | wcf |
| `v21_7462265f35ed` | other / threshold_count | employment_terms |
| `v21_a1ee004c20e0` | other / threshold_count | tax_administration |
| `v21_605e2ead4666` | other / threshold_count | tax_administration |
| `v21_99acca3485d1` | other / threshold_count | tax_administration |

Two rows were looked at and are right: `v21_d7cb3d9a2c06` (a court summons over a phone debt, out of scope, so other / other) and `v21_b34a988155f0` (its first part is a count).

**Three more with the same fault in other words,** confirmed by the advisor:

| id | label now | topic |
|---|---|---|
| `v21_75d054c233d4` | other / threshold_count | wcf |
| `v21_8edd7efcf597` | other / threshold_count | wcf |
| `v21_677256ad3b03` | other / threshold_count | tax_administration |

 Questions about the length of a leave or a notice period are correctly a count, and are not listed.
