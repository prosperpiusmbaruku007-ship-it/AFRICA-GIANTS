# Pending served-row package (R48): HELD, not run

**Package: `2026-12-06b`** (cell and expected output: `kaggle/RUN_REGEN_2026_12_06b.md`; dry run: `eval/results/dryrun_regen_2026_12_06b.json`, SAFE TO RUN, 26 payload gates, 107 guards). Held by the founder's decision of 2026-12-06 (R48). Runs at the next milestone (a demo, the first cohort, or weekly if many fixes are pending), or at once if a participant is live and the row is a common question.

| row | key | served now | will say | measured reach | held by |
|---|---|---|---|---|---|
| **74** | `GN605A_rate_range` | English `key: value` row calling TZS 175,000 the "floor" (a live reply read it as the START of the range) | Swahili-first: the lowest monthly rate is **TZS 80,000** (domestic workers), the highest 765,900; 175,000 is agriculture and the unspecified-sector rate | served ranks **101 / 80 / 93** -> **1 / 1 / 1** | payload gate `GN605A_rate_range` (bans "floor", "kuanzia/kutoka TZS 175,000"), 2 guards, `wrong_patterns` guard, suite v2 specimen `live2_06` |
| **1** | `paye_penalty_rate` | "alama 5 / alama 15" | TZS 100,000 (currency points 5) / TZS 300,000 (currency points 15); one currency point TZS 20,000 (FA2024 s.97) | rank 1 before and after | payload gate, guard `PAYE late payment: shilling values` |
| **207** | `late_return_penalty` | same "alama 5 / 15" for the VAT / income-tax return penalty | TZS 100,000 / 300,000, point TZS 20,000 | consistency | payload gate, guard `Late return penalty: shilling values` |
| **214** | `severance_pay_income_tax` | the colloquial word was absent | leads with "Severance au kiinua mgongo (malipo ya kuachishwa kazi)" | worst phrasing rank **7 -> 1-2** | payload gate, guard `Severance: kiinua mgongo` |

**Not in the package, by decision:** row 62 (`vat_late_registration_penalty`, ranks 27/14/3, English-key row): the retrain addresses it (founder, 2026-12-06); its three phrasings are re-asked live in the window.

**Add here, in the same commit, every new served-row fix** (and extend the dry run's guards and the RUN doc): the row, why, the measured rank before and after, and what holds it.
