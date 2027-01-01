# Index findings for v23

The v22 index is frozen (`scripts/v22_index_final.json`). What is still wrong or incomplete in it is written here and changed only in v23.

| found | fact | what the v22 text says | what the source says | what v23 needs |
|---|---|---|---|---|
| 2026-12-29; to v23 on 2027-01-01 (founder with the advisor) | `OSHA_safety_officer_threshold` | "Ukiwa na wafanyakazi zaidi ya 20, unateua mwakilishi", as the only threshold (the v21 text) | The Occupational Health and Safety Act, s.11(1), TanzLII text as at 31 December 2023, **contradicts itself**: more than **20** employees in the opening words, and a count that exceeds **4** in the limb on time | the official 2023 print of the Act, to see which number it has; then a text that also tells an employer with 5 to 20 employees what to do |

**Why v22 does not fix it.** Two texts were tried. Both changed the best search result for 3 control questions (`v22_vectors.json`; the RELAY lines of VECTORS 2). The fallback was set before the second run: the v21 text stays.

**Until then:** an employer with 5 to 20 employees who asks is told only the 20 rule. The reviewer should know this.
