# Training-row findings for v23

Found while the founder and the advisor read the v22 30-row sample (2027-01-02: all 30 approved). **Not blocking:** v22 trains on the rows as they are. Index findings are in `v23_index_findings.md`.

## 1. A reply that does not open with what was asked
`v21_8bdc59f8e7e6` (sample #10) opens with paternity leave before it answers the 4 days asked.

## 2. Deadline questions labelled as a count
A question about how long somebody has to act should be `deadline / deadline_when`, as 89 others are (the advisor's count).

| id | label now (task / ask_type) | topic |
|---|---|---|
| `v21_dd625e296186` (sample #30) | other / threshold_count | wcf |
| `v21_7462265f35ed` | other / threshold_count | employment_terms |
| `v21_a1ee004c20e0` | other / threshold_count | tax_administration |
| `v21_605e2ead4666` | other / threshold_count | tax_administration |
| `v21_99acca3485d1` | other / threshold_count | tax_administration |
| `v21_d7cb3d9a2c06` | other / other | other (a court summons, outside the topics) |

The founder's message named #30 and "5 other" rows by kind. These five are every one-part v21 row with the words "ndani ya siku ngapi" that is not labelled as a deadline.

**Three more with the same fault in other words,** found in the same search: `v21_75d054c233d4` (wcf), `v21_8edd7efcf597` (wcf), `v21_677256ad3b03` (tax_administration). Questions about the length of a leave or a notice period are correctly a count, and are not listed.
