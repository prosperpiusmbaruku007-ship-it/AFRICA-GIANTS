# v19 plan item 4: the mechanical re-label of the 379 old CONFLICT valid rows (method and counts, recorded 2026-12-16 BEFORE any run that uses it)

## What this is
The v17 valid file (`datasets/qwen17/valid.jsonl`, 1,520 rows, sha256 `e742afdb537e8bef29b920fe84dce987af045615225d005c598c81e913603456`) is the stop yardstick. On 2026-12-12 every row was flagged CONFLICT or CLEAN against the v18 audit rules
(`eval/results/topup_stop_conflicts_2026_12_12.json`, sha256 `5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145`): **379 CONFLICT, all `answer` rows** (A17 ungrounded clause 312, A12 60, A10 35, A4 15, A19 5, A18 1, retired 2;
a row can carry several flags). This note records HOW each conflict row's expected output is re-derived, what came out, and what is excluded, so the relabelled yardstick can be used by the next stage-2 decision rule as plan item 4 says
(`docs/decisions/2026-12-15_round_v19_plan.md` section 4) and for no other reason.

**Reading rule kept.** The script reads the flags file only for `id`, `verdict` and the rule names; no model prediction, loss or eval result is read or used; the original `valid.jsonl` is never modified.

## The method (fixed before the first run; `scripts/qwen17/relabel_old_conflicts.py`, its sha is in the report)
Every step is the v18 builder's or the audit module's OWN function. No wording is written.
1. **RETIRED** (the 0.3% service-levy text, the Cap.106 market citation, the retired S1 wording) -> **excluded**.
2. **Any other flag** (A17, A12, A10, A4, A18, A19) -> the reply is **re-derived the way the v18 builder derives a target**, in this fixed order of candidates:
   a. (when the row names ONE source that the builder holds) the builder's own `build_dataset.target_for(source, ask_type, lead, question)`: the pinned statement's verified text cut to the ask;
   b. the sentences of the **shown fact** that best supports the old reply (word overlap), cut to the ask by `build_dataset.tailor(...)`, verbatim.
   Both keep the row's own lead (Ndiyo./Hapana.) and its own S1 tail ("Sina taarifa kuhusu ..."); `v18_ground.fix_lead` then repairs the lead (A18) and `v18_ground.where_url` / `where_sentence` add the address of a WHERE question (A19).
3. **Re-audit.** Each candidate is audited with the SAME checks as the flagging (A1-A19 minus A14, old-valid exemptions OFF, plus the retired-text tests). The first candidate with no flag is **kept (re-labelled)**; if none is clean the row is
   **excluded as unrecoverable** and listed (with the flags each candidate failed). `covers` is NEVER flipped by the script: a row the builder cannot ground is excluded, not turned into an abstention.
4. The 1,141 CLEAN rows are kept byte for byte.
Output: the SIDECAR `datasets/qwen17_v18/valid_relabel_2026_12_15.jsonl` and `datasets/qwen17_v18/valid_relabel_report_2026_12_15.json` (counts, every excluded id with its reason). A test re-runs the script and fails on any difference.

## Counts (the run is deterministic; `tests/test_valid_relabel.py` re-derives them)
| | rows |
|---|---|
| old valid rows | 1,520 |
| CONFLICT rows (all `answer`) | 379 |
| CLEAN, kept as they were | 1,141 |
| CONFLICT re-derived and CLEAN on re-audit (re-labelled, answer text changed) | **132** (all by candidate b, the shown fact's own sentences) |
| CONFLICT with covers flipped | 0 (by rule) |
| CONFLICT excluded as unrecoverable or retired | **247** (2 retired, 245 unrecoverable) |
| **relabelled valid (the sidecar)** | **1,273 rows** (1,141 + 132), of which 785 - 247 = 538 are `answer` rows and 735 `understand` rows |

Per flagging rule (a row with several flags counts under each): A17 312 flagged, 110 re-labelled, 202 excluded; A12 60 flagged, 37 re-labelled, 23 excluded; A10 35 flagged, 9 re-labelled, 26 excluded; A4 15 flagged, 0 re-labelled, 15 excluded;
A19 5 flagged, 0 re-labelled, 5 excluded; A18 1 flagged, 0 re-labelled, 1 excluded; RETIRED 2 excluded.

**Why 247 cannot be re-derived, stated plainly:** most (about 190) fail A4 ("answer sentence not in the pinned statement") or A17 on the statement candidate: the old row SHOWED an English `key: value` index row, while the pinned Swahili statement is the
target the v18 builder would write; to ground that target the builder would have to change the shown fact too (its `ans_fact`), and this script re-derives the OUTPUT only, so it excludes those rows rather than editing their input.

## How the next stage-2 uses it (pre-registered, plan item 4, unchanged)
Bars unchanged (V2 >= 0.95, V3 >= 0.95). The run reports V2/V3 on BOTH the original valid and the relabelled valid; the decision rule uses the relabelled yardstick only because this note, dated before the run, says so; the v18 numbers
(0.9277 / 0.8406; 0.9435 / 0.8398 without the conflict rows) remain the record of why. **Flagged:** the relabelled valid is 247 rows smaller than the old one (16.3%), all removed rows are `answer` rows that the v18 rules call defective;
the exclusion is of the YARDSTICK rows, and no training row is touched.
