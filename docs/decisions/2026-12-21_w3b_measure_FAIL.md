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

## v20_v19vec RESULT (founder run on `3f2bed9`, uploaded `58dd96abca`; all arms reproduced) AND THE FOUNDER'S ADJUDICATION (2026-12-21)
**Result:** 111/111 R15 guards PASS on `v20_v19vec`; (a) 3 PASS; (b'') **4 lost: `eval_064`, `eval_259`, `eval_317`, `eval_342`**. **The design is ADOPTED in principle:** served text = the landed Swahili; retrieval = the exact v19 vectors for every v19 key except the 5 batch-21 rows; the new rows keep their v20 vectors.

**Adjudicated per item, with written reasons, recorded like the adjudicated-benign guard anchors. The bar b'' itself is NOT changed:**
- `eval_064` ("EFD machine yangu imeharibika ghafla..."): **NOT A LOSS.** The new approved row `efd_device_failure_steps` is the exact answer; the v19 rank-1 (`efd_receipt_per_transaction_no_minimum`) answers a different question. Passing the bar here would require hiding the correct fact.
- `eval_259` (WCF estimate on business vehicles): **NOT A LOSS.** The v19 rank-1 (`council_service_levy_non_corporate_schedule_conflict_current`) is unrelated to WCF; losing an irrelevant retrieval is not a loss.
- `eval_317` (salon, foreigner) and `eval_342` (top PAYE rate premise): **REAL LOSSES, to be fixed.**

## THE FIX UNDER TEST: two RETRIEVAL-ONLY ENTRIES + dedupe by served text (this commit; nothing landed)
- **Entries** (`eval/controls/w3b_retrieval_entries_2026_12_21.json`): `gn487a_salon_exception` -> `gn487a_prohibited_activity_4`; `paye_all_bands_sequence` -> `paye_bands_monthly_2025_26`. Each is an extra index row with the EXACT v19 vector of the removed key that SERVES the successor's landed text: no new wording.
- **Smallest code change:** `chike/core_v2/phrase.py` `select_facts` now drops a repeated served text after its best occurrence (`distinct_by_text`); the same in `chike/core_v2/selection.py` `candidates`, and the evidence list in `phrase.run` (`distinct_texts`). **A fact never fills two slots.** With no repeated text the result is identical to before (500 random cases against the verbatim old function, plus a planted defect showing the old formula returns the text twice); v19 and v20 contain no repeated text, so their replays are unchanged (the cell re-checks this against the recorded runs before reading anything). The index FORMAT needs no change: an entry is just another row whose text equals its successor's.
- **The measurement:** one cell, run 3 in `kaggle/RUN_W3B_SELECTED_SET_2026_12_21.md` (script `eval/controls/w3b_v19vec_r_2026_12_21.py`), NOT RUN. **PASS for the arm, fixed before any result:** (a) >= 3, (b'') 0 after the two adjudicated items (intended removals `eval_079`, `eval_194` separately), 111/111 R15 guards, 44/44 new-row probes at rank <= 3. The binding (c) is still a full regen before any landing.

## LANDING REGEN CHANGE: SCOPED ONLY, NOT BUILT (founder asked for the list and a stop)
Goal: the landed index serves the Swahili texts unchanged while its retrieval vectors are the v19 passage embeddings for the v19 keys, the v20 passage embeddings for the 21 new rows and the 5 batch-21 rows, plus the two retrieval entries (383 rows).
1. **`kaggle/regenerate_rag_e5.py`** (**R10-protected: needs the founder's approval as the earlier R10 changes had**): at the embed step (`prefixed = precompute.embed_passages(...)`) build each row's passage string from the v19 PASSAGE string for the 355 v19-key rows, the v20 passage for the 21 new + 5 exception rows, and append the two entries (the v19 passage strings of the removed keys, with their successors' served texts as `fact_texts_to_embed`). Bump `EXPECTED_HEAD`. **Guards that assume one row per fact must count DISTINCT served texts:** the anchor-uniqueness check (an anchor inside a successor's text now matches two rows), every top-3 guard (`V.top3_distinct` is the model), the rank gate and the self-retrieval check (a successor and its entry share one text; the entry may be the rank-1 row). The 109 critical queries, the NSSF contrast guard and the eval_380 disambiguation guard keep their conditions.
2. **`scripts/precompute_rag_embeddings.py`:** `embed_passages` needs a per-key passage override; a new committed data file holds the **v19 passage strings by key** (generated by the builder at `8a6f345`, sha256-pinned; the founder reports cosine 1.00000 reproduction), and `build_fact_texts()` keeps returning the 381 served rows while a new function returns the 383 retrieval rows. Its tests (381-row builders, payload gates, sync) are re-pinned.
3. **Served index files:** `rag_facts_text.json` gains 2 rows (383), `rag_embeddings.npy` becomes (383, 768); both dual-committed to `chike-inference/` and `kaggle/`. **`EXPECTED_SERVED_SHA256` CHANGES** (it is the sha256 of the served `rag_facts_text.json`, which gains two rows; the embeddings sha changes as well). `rag_fact_count` in `kaggle/chike_config.json` goes 381 -> 383 (and the pins that read 381: the freshness test, `tests/test_modal_index_contract.py`, `tests/test_inference_health_endpoint.py`, `tests/test_gate_production_package.py` and the other files that pin the count).
4. **Serving path must dedupe too** (dual-file, R12): `chike-inference/modal_app.py` `retrieve_scored` / `retrieve_facts` (the v1 and engine path returns the top-k texts; a repeated text would double a fact there) and `kaggle/eval.py`; `phrase.py` and `selection.py` are done in this commit. **Dataset side:** the qwen17 builder and the index-frequency audits read the index; they must use the same distinct rule or the W6 dataset counts a successor twice.
5. **Pins:** `scripts/check_facts_index_sync.py`: the two keys' `absent` pins become `retrieval_only` pins; `present_elsewhere` first-word pins for the successors must tolerate two rows. Freshness flips to the next pending state until the regen lands.
6. **What does not change:** the served texts (the 381 landed texts byte for byte), the payload gates (they read served text), the approved statements, `locked_facts.json`. **Process:** R15 regen on Kaggle CPU (full guards), the founder's GO, the R16 pre-flight deploy window, R48 batching; `SAFETY_IMMEDIATE` stays OFF; nothing is landed or deployed by this commit.

## RUN 3 RESULT: `v20_v19vec_r` PASS (founder run on `cdf44c6`, uploaded `1c346cc9ef`; everything reproduced) — DESIGN ADOPTED (2026-12-21)
**VERDICT PASS:** (a) 3; (b'') 0 REAL losses (`eval_064` / `eval_259` adjudicated, `eval_079` / `eval_194` intended removals, `eval_317` / `eval_342` now selected via the entries); **111/111 R15 guards; 44/44 probes**. **The design is ADOPTED:** served text = the landed Swahili text; retrieval = the v19 passages for the v19 keys, the v20 passages for the 21 new rows and the 5 batch-21 rows, plus the 2 retrieval-only entries. This does not retroactively rescue the 381-row index measured on 2026-12-21: that index FAILED the bar in force and the verdict stands; the adopted design is a different index (383 rows) that has now passed.

## v20.1 REGEN PACKAGE (founder approval of the R10 change to `kaggle/regenerate_rag_e5.py` FOR THIS DESIGN ONLY; built, NOT RUN, NOT LANDED, NOT DEPLOYED)
- **Passage file:** `scripts/v20_retrieval_passages.json` (generated by `scripts/make_v20_retrieval_passages.py`, canonical sha256 `8c8aefd0...` pinned in the regen): for every one of the 383 rows the exact passage to embed and the served text it maps to (357 v19 passages = the strings the builder at `8a6f345` embedded, which reproduced the frozen v19 vectors at cosine 1.00000; 26 v20 passages; the 2 entries use their v19 passages and serve their successors' landed text). Pinned by tests to match the run-3 construction row for row.
- **Regen:** embeds those passages; saves `rag_facts_text.json` (383 served texts, 2 repeated) and `rag_embeddings.npy` (383, 768); **reproduction gate before saving** (every row's vector vs its run-3 vector at cosine >= 0.9999, else exit 1, nothing saved); every existing check kept (48 payload gates on the 381 served rows, anchor uniqueness over DISTINCT served texts, 109 critical queries, contrast, disambiguation, rank gate, correction sync); self-retrieval kept and run on the passages (the reading to confirm when the log is read: a row's self-query is its own passage text, and "retrieves itself" means the top row serves the same text).
- **Cell:** `kaggle/RUN_REGEN_V20_1_2026_12_21.md` (one cell): clone, regen (uploads only if every check passes), then on the SAVED files the 44 probes and the b'' replay (`eval/controls/w3b_replay_saved_2026_12_21.py`), printing (a), b'' (adjudicated and intended removals separately) and a VERDICT. **Expected:** `VERIFICATION PASSED`, 383 rows, 44/44, b'' 0 real, (a) >= 3.
- **Landing steps are WRITTEN in the run doc, NOT done.** Superseded detail: the earlier "LANDING REGEN CHANGE" list above is now implemented as this package; its `EXPECTED_SERVED_SHA256` / `rag_fact_count` / `modal_app.retrieve_scored` / `kaggle/eval.py` items are the landing steps (file edits only, after the founder's GO).


## LANDED (2026-12-21, repo-only): the v20.1 index (HF dataset commit `8a50652257`) is in `chike-inference/` and `kaggle/`; the regen and the replay on the saved index PASSED. Record: `docs/decisions/2026-12-21_r15_v20_1_landing.md`. Not deployed: deploy ONLY as part of the full v2 system change, after v2 results and the founder's explicit GO.
