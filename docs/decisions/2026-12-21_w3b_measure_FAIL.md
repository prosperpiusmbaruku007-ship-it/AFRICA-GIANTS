# W3b retrieval measurement: VERDICT FAIL (2026-12-21)

**Run:** founder, Kaggle CPU, on `fc73d65`; JSON `w3b/retrieval_measure_2026_12_21.json` in the private diagnostics repo (HF commit `57b872655a`), committed here as `eval/results/w3b_retrieval_measure_2026_12_21.json` (ids, keys, ranks, scores; no row text). Harness: `eval/controls/w3b_retrieval_measure_2026_12_21.py`.
**R24 baseline reproduced:** 96/96 best-score, 52/52 exact, 96/96 n_facts. **The result is readable.**

| bar | result |
|---|---|
| (a) targets selected, v20 at least v19 | **PASS**: v19 3 -> v20 4 (`eval_035` fell from rank 1 to rank 3 and is still selected) |
| (b) 0 controls lose their rank-1 fact | **FAIL**: **77 of 243** lost, 166 unchanged |
| (c) R15 guards already pass | **PASS** |
| **VERDICT** | **FAIL (bar b)** |

**The verdict stands. No bar, threshold or control set changes.** The landed 381-row index is **NOT cleared for v20 training or W6** until a FIXED index passes the same three bars. Nothing is deployed (no `modal deploy`, no secret edit, `SAFETY_IMMEDIATE` stays OFF). Recorded in `docs/regen_pending.md`.

## Diagnosis (offline, from the JSON; `eval/controls/w3b_diagnosis_2026_12_21.py` -> `eval/results/w3b_diagnosis_2026_12_21.json`)
Rules stated in the script BEFORE they were applied: status = NEW / REWRITTEN / REMOVED / UNCHANGED from `scripts/v20_index_rows.json`; topic family = the `docs/chike_coverage_grid.md` topic of the key, else `prefix:` + first key token (26 key-slots had no grid topic, so (c) is coarse there); question-led = first sentence ends in `?`; language = fixed Swahili/English marker lists over `question_sw`.

| | 77 LOST | 166 unchanged (sanity) |
|---|---|---|
| **a) v20 rank of the v19 rank-1 key <= 4** (NECESSARY for "selected"; the exact test is the Kaggle cell `kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md`, NOT RUN) | 54 may be selected, **23 are certainly DROPPED** (rank > 4 or no successor) | 166 of 166 (rank 1) |
| **b) status of the v19 rank-1 key** | REWRITTEN 44, UNCHANGED 27, REMOVED 6 | REWRITTEN 89, UNCHANGED 77 |
| **c) v20 rank-1 key vs the lost key** | same family 39, **different family 38** | same 166 (it is the same key) |
| **d) v20 rank-1 text opens with a question** | 62 of 77; **lead added in v20: 55** | 66 of 166; added 33 |
| v20 rank-1 key status | NEW 16, REWRITTEN 49, UNCHANGED 12 | REWRITTEN 89, UNCHANGED 77 |
| **e) query language** | Swahili 69, mixed 8 | Swahili 142, mixed 22, English 1, none 1 |

**Loss rate by the status of the v19 key (all 243):** REWRITTEN 44 of 133 (33%), UNCHANGED 27 of 104 (26%), REMOVED **6 of 6**. Rewriting a row did not by itself make it lose (89 rewritten rows still hold rank 1); and 27 UNCHANGED keys lost, so the damage is mostly rows CROWDING a key, not the key's own text changing.

**Magnet table (v20 rank-1 keys that took >= 2 lost controls):**

| v20 rank-1 key | took | status | opens with a question | lead added in v20 | same family |
|---|---|---|---|---|---|
| `vat_required_from_first_day_of_month` | 5 | NEW | yes | yes | 0 of 5 (**mislabelled**: all five are VAT-threshold questions, see the correction below) |
| `efd_not_every_business` | 4 | UNCHANGED | yes | no | 4 of 4 |
| `SDL_source_law` | 4 | REWRITTEN | yes | yes | 4 of 4 |
| `sdl_calculation_example` | 4 | REWRITTEN | no | no | 0 of 4 |
| `vat_withholding_agent_who` | 3 | NEW | yes | yes | 0 of 3 |
| `NSSF_split_triggers` | 3 | REWRITTEN | yes | yes | 2 of 3 |
| `nssf_deducted_but_not_remitted_benefits` | 3 | NEW | yes | yes | 1 of 3 |
| `sdl_no_return_if_not_required` | 3 | NEW | yes | yes | 0 of 3 |
| `gn487a_msaidizi_definition` | 3 | REWRITTEN | yes | yes | 2 of 3 |
| `paye_bands_with_examples` | 3 | REWRITTEN | no | no | 2 of 3 |
| `vat_deferment_limit_date` | 2 | REWRITTEN | yes | yes | 2 of 2 |
| `vat_deferment_minimum_value` | 2 | REWRITTEN | yes | yes | 1 of 2 |
| `vat_withholding_remittance_deadline` | 2 | REWRITTEN | yes | yes | 0 of 2 |
| `minimum_monthly_contributions_for_retirement_pension` | 2 | REWRITTEN | yes | yes | 1 of 2 |
| `nssf_calculation_example` | 2 | REWRITTEN | no | no | 1 of 2 |
| `GN605A_effective_date` | 2 | REWRITTEN | yes | yes | 2 of 2 |
| `wcf_paid_to_fund_not_tra` | 2 | REWRITTEN | yes | yes | 0 of 2 |
| `paye_nonresident_flat_rate` | 2 | REWRITTEN | yes | yes | 0 of 2 |

**Reading (a statement of the numbers, not a fix):** question-led leads are the common feature (55 of the 77 winning rows had the lead added in v20), 38 of the 77 lost controls are labelled by the coarse rule as taken by a row of a DIFFERENT topic family (overstated: see the correction below), and three of the biggest magnets are NEW rows (`vat_required_from_first_day_of_month`, `vat_withholding_agent_who`, `sdl_no_return_if_not_required`) that did not exist under v19. **CORRECTION (founder, 2026-12-21):** the five lost controls taken by `vat_required_from_first_day_of_month` (`eval_268`, `eval_333`, `eval_352`, `eval_353`, `eval_366`) are VAT-THRESHOLD questions, and that row states BOTH thresholds (TZS 200,000,000 over 12 months, TZS 100,000,000 over 6 months). They are not cross-topic pulls: the coarse family rule (coverage-grid topic, else key prefix) mislabelled them as different-family, so the "different family 38" figure above overstates real topic crossings. The magnets that really took keys from a different topic are, per the founder, `sdl_calculation_example`, `vat_withholding_agent_who`, `sdl_no_return_if_not_required` and `nssf_deducted_but_not_remitted_benefits` (the next measurement reports what each pushes out of the selected set). **The FAIL verdict of the 2026-12-21 run stands unchanged.**

**NOT YET ANSWERED: item (a), exact (DEMOTED-BUT-SELECTED vs DROPPED).** The JSON has no selected set for controls and the e5 query embedding is not computable here (no e5 locally). Cell: `kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md` (script `eval/controls/w3b_selected_set_2026_12_21.py`; stops with exit 3 unless it reproduces the founder's run on every control), NOT RUN. Bar (b) is strict by design (rank 1, not selected); a DEMOTED-BUT-SELECTED control still reaches the writer, but the verdict stays FAIL either way.

## CANDIDATE FIX, SCOPED ONLY (not implemented; founder decision)
**Keep every served text as landed, and add each REWRITTEN row's v19 text as a RETRIEVAL-ONLY alias** (embedded, never served), so retrieval approximates v19 while answers stay Swahili.
- **Mechanism exists:** `precompute_rag_embeddings.embed_passages` appends alias text to the EMBEDDED copy only (`_V19_ALIASES`, batch 8/9/10 files; `_V19_REVERTED` drops aliases that hurt a row's leave-one-out rank). A new alias batch file for the 115 rewritten keys (v19 text = mostly the English `key: value` rows) would load the same way.
- **Touches:** embeddings only (`rag_embeddings.npy`, so a new Kaggle regen under R15 and R48), the alias file, and the dry run. **Does NOT touch:** served text (`rag_facts_text.json` byte-identical), payload gates (they read served text), critical-query ANCHORS (served text). **Does affect:** every rank-based guard (critical queries rank <= 3, the three VAT/EFD displacement guards, contrast, eval_380, the rank gate, self-retrieval) because embeddings move; all must be re-run, and the row-57 length lesson applies (an alias lengthens the embedded passage and can dilute).
- **Limits, stated now:** it can only restore a key's OWN v19 signal. It does nothing for the **16 losses taken by NEW rows** (they have no v19 text), the **6 REMOVED-key controls** (their successors), or the **12 taken by UNCHANGED rows**, unless the lost key's own v19 signal returns. It is not expected to reach zero by itself, and its result must be measured, not assumed.
- **Bars it must pass, fixed NOW before any measurement, the SAME three, unchanged:** (a) targets selected >= v19 (v19 = 3); (b) 0 of the 243 controls lose their rank-1 fact; (c) R15 guards PASS (the landing verification VERIFIED plus the Kaggle regen's own guards on the candidate). Same populations, same script, same strict rank-1 rule.

Not changed by this note: any served row, `locked_facts.json`, the bars in force for the 2026-12-21 run, the control set. R35: the founder owns the choice between this candidate and other fixes; the held package stays held.

## BAR FOR THE NEXT MEASUREMENT: A CHANGE MADE AFTER SEEING THE 2026-12-21 RESULT (founder, 2026-12-21)
**This is a change to the bar, decided after the result was read, and it is recorded as such.** Reason: the rank-1 bar was written for rewording existing rows; the package also added 21 new rows that can legitimately outrank old ones; the new bar measures what reaches the writer. **It does NOT apply to or rescue the 381-row index already measured: that index FAILED the bar in force when it was measured, and the verdict stands.**
- **(a)** unchanged: targets selected >= v19's 3.
- **(b')** 0 of the 243 controls lose their v19 rank-1 key (or its mapped successor: the same 13-key map, no other exceptions) from the arm's SELECTED set (production `phrase.select_facts`, MAX_FACTS 3, margin 0.03, floor 0.80).
- **(c)** unchanged: R15 guards pass. For an unlanded candidate that means a FULL REGEN before any landing.
- **Always reported:** the strict rank-1 loss count (the old bar b) beside b', as information.

**Instrument:** the three-arm cell `kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md` (v19 frozen, v20 landed, v20 + the alias candidate built in memory; alias map `eval/controls/w3b_alias_candidate_2026_12_21.json` = the frozen v19 text of the 115 rewritten rows by key, NOT applied to any build). Each arm must reproduce its recorded run first. NOT RUN; the founder runs it. The terms for its information-only column are `eval/controls/w3b_key_terms_2026_12_21.json`, fixed before the run.

## THREE-ARM RESULT (founder run on `4b6d322`, uploaded `2e9ca5036a`; all three arms reproduced their recorded runs)
- Out of the SELECTED set relative to v19: **v20 landed 35**; **v20 + alias candidate 21** (the alias adds 3 new drops: `eval_137`, `eval_316`, `eval_366`; bar (a) 4 -> 3). Strict rank-1 loss: v20 77, v20 + alias 68. Under the b' of that run (0 controls out of the selected set): v19 itself 1 (`eval_192`, never selected under v19), v20 36, v20 + alias 22.
- **ALIAS CANDIDATE: REJECTED** (founder): 21 drops plus 3 new ones; appending dilutes. Its files (`w3b_alias_candidate_2026_12_21.json`, the three-arm script and cell, the result JSON) stay as a record.

## FOUNDER DECISIONS ON THE THREE-ARM RESULT: changes made AFTER seeing the results (2026-12-21). None rescues a measured index. THE BAR IS FROZEN AFTER THIS: no further change this round.
1. **Bar (b'') replaces b':** 0 controls that are SELECTED under v19 drop out of the arm's SELECTED set (production `phrase.select_facts`, MAX_FACTS 3, margin 0.03, floor 0.80; the same 13-key successor map). A control not selected under v19 (`eval_192`) cannot count as lost.
2. **INTENDED REMOVALS, reported separately and not counted in b'':** `eval_079` (`brela_partnership_registration`, unsourced) and `eval_194` (`trademark_renewal_period`, unconfirmed). We never re-add an unsourced claim to pass a retrieval bar. Both golds are queued for re-check in `docs/regen_pending.md` (a gold built on an unsourced fact is suspect); no gold is edited.
3. **(a) unchanged, (c) unchanged** (a full regen before any landing). The strict rank-1 count is always printed beside b''.
4. **New arm "v20 served / v19 retrieval" (`v20_v19vec`):** served text = the landed 381 texts; every key in BOTH v19 and v20 takes its exact v19 vector, except 5 founder-revised rows (`council_service_levy_non_corporate_schedule_conflict_current`, `council_service_levy_who_pays_threshold`, `penalty_fine_tanzanian_citizen`, `gn487a_msaidizi_definition`, `gn487a_penalty_noncitizen`) which keep their v20 vectors; the 21 new rows keep their landed vectors; the 13 removed keys are absent. Offline construction check: 360 keys in both, 355 take a v19 vector. Cell: `kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md` (second section), script `eval/controls/w3b_v19vec_2026_12_21.py`, NOT RUN. It also prints the R15 critical queries, the NSSF contrast guard and the eval_380 disambiguation guard on the v20_v19vec vectors as INFORMATION (the binding bar (c) is the full regen), with the same harness run on the landed vectors as its control.
