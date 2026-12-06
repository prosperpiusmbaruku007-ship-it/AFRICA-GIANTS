# Pending served-row package (R48): HELD, not run

**Package: `2026-12-06b`** (cell and expected output: `kaggle/RUN_REGEN_2026_12_06b.md`; dry run: `eval/results/dryrun_regen_2026_12_06b.json`, SAFE TO RUN, 27 payload gates, 109 guards, 224 -> **225** rows). Held by the founder's decision of 2026-12-06 (R48). Runs at the next milestone (a demo, the first cohort, or weekly if many fixes are pending), or at once if a participant is live and the row is a common question.

| row | key | served now | will say | measured reach | held by |
|---|---|---|---|---|---|
| **74** | `GN605A_rate_range` | English `key: value` row calling TZS 175,000 the "floor" (a live reply read it as the START of the range) | Swahili-first: the lowest monthly rate is **TZS 80,000** (domestic workers), the highest 765,900; 175,000 is agriculture and the unspecified-sector rate | served ranks **101 / 80 / 93** -> **1 / 1 / 1** | payload gate `GN605A_rate_range` (bans "floor", "kuanzia/kutoka TZS 175,000"), 2 guards, `wrong_patterns` guard, suite v2 specimen `live2_06` |
| **1** | `paye_penalty_rate` | "alama 5 / alama 15" | TZS 100,000 (currency points 5) / TZS 300,000 (currency points 15); one currency point TZS 20,000 (FA2024 s.97) | rank 1 before and after | payload gate, guard `PAYE late payment: shilling values` |
| **207** | `late_return_penalty` | same "alama 5 / 15" for the VAT / income-tax return penalty | TZS 100,000 / 300,000, point TZS 20,000 | consistency | payload gate, guard `Late return penalty: shilling values` |
| **214** | `severance_pay_income_tax` | the colloquial word was absent | leads with "Severance au kiinua mgongo (malipo ya kuachishwa kazi)" | worst phrasing rank **7 -> 1-2** | payload gate, guard `Severance: kiinua mgongo` |
| **224 (NEW)** | `zanzibar_individual_income_tax_same_bands` | no row: a Zanzibar PAYE question was refused or answered from the Mainland row | "PAYE na kodi ya mapato ya mfanyakazi wa Zanzibar (Unguja, Pemba) ni sawa na ya Tanzania Bara? Ndiyo, viwango vya kila mwezi ni vilevile ..." (founder + R28: TRA prints identical bands; individual income tax / PAYE ONLY) | first draft ranked 13 for one phrasing; final wording **1/1/1/1/1** over five | payload gate, 2 guards |

**Queued for this package, NOT yet drafted (added 2026-12-07, advisor hold): `company_name_reservation_fee`.** Served text says 'company name reservation fee: 50,000 TZS'; the live BRELA page (item 3, captured 2026-12-07) says 'Ada ya utunzaji wa Jina la Kampuni' (maintenance), and says nothing about reservation or recurrence. Needs a Swahili-first row using the page's word, a payload gate that refuses 'reservation', a guard, a dry-run extension and the freshness flip; the statement (batch 2 #37) stays unapproved until then.

**Code that MUST ship before the first real participant (founder, 2026-12-06), in the same `chike-whatsapp` deploy as this package (R48):** the APPROVED first-contact notice ("Chike iko katika hatua za mwanzo ...", the team reads the messages, used to train, FUTA keeps them out of future training, what already trained cannot be removed), the new FUTA reply (`FUTA_DONE_TEXT`) and the FUTA deletion list (`FUTA_DELETIONS`, written before the purge). None of these is live today.

**Code in the same `chike-inference` deploy window (not index rows):** `chike/core_v2/policy.py` (Zanzibar income tax / PAYE / TIN no longer refused; every other Zanzibar-own rule is declined naming the RIGHT body: ZRA for taxes, ZSSF for social security, BPRA for registration and licences, no body for labour law) and the new `stop_info` route (`V2_STOP_INFO`; the model's stop label never acts). Both are behind the CORE_V2 flag (not live for anyone).

**Not in the package, by decision:** row 62 (`vat_late_registration_penalty`, ranks 27/14/3, English-key row): the retrain addresses it (founder, 2026-12-06); its three phrasings are re-asked live in the window.

**Add here, in the same commit, every new served-row fix** (and extend the dry run's guards and the RUN doc): the row, why, the measured rank before and after, and what holds it.

**Before this package is released:** bump `EXPECTED_HEAD` in `kaggle/regenerate_rag_e5.py` to the final packaging commit (it is `591aaf9` today, which predates the Zanzibar row, the new guards and gates), re-run the dry run, and re-read the RUN doc against the dry-run JSON. A held package is edited, not re-created.
