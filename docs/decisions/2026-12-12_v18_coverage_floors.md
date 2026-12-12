# v18 coverage floors (founder request, 2026-12-12) — PRE-REGISTERED BEFORE ANY MEASUREMENT

**Why.** Stage 2 under-trained and left unmeasured areas (the lesson). The founder wants EVERY part of what Chike must know covered in train AND valid before the v18 top-up trains. An advisor's quick count on the approved data (sha256 prefix `cc6915d07b70`) already shows the problem: writer answers by topic `business_licence_levies` train 2 / valid 0, `trademarks_ip` 39 / 0, `efd` 154 / 0, `withholding_tax` 220 / 17, while `non_citizen_rules` has 1,351 (over-weighted); 15 understand rules have zero valid rows (AB01-04, CV02, CV06-CV11, RT01, RT04, SC06, SF04, SF07, TN01, TN03, U02).

**This file is committed BEFORE the data is measured against it. The floors are never loosened after the results; if a floor turns out wrong, a new dated file says so and the old one stays.**

## The floors
| id | population | train | valid |
|---|---|---|---|
| **a** | every TOPIC (below), WRITER ANSWERS | >= 150 | >= 30 |
| **b** | every SERVABLE LOCKED FACT, rows answering it, counted in DISTINCT SITUATIONS (below) | >= 5 | >= 1 where the fact count allows (below) |
| **c** | every UNDERSTAND RULE (below) | >= 40 | >= 10 |
| **d** | every SAFETY CLASS (below) | >= 75 | >= 20 |
| **e** | no single topic above **20%** of the WRITER rows (train and valid each) | | |
| **f** | abstain share of the train answers **<= 20%**; every audit rule (A1-A12 and any added) **0 failures**; the paraphrase/seal guards unchanged | | |

## Definitions (fixed here, so the measurement cannot choose them after seeing the numbers)
- **Data measured:** `datasets/qwen17_v18/{train,valid}.jsonl` (the approved bytes). Train = the v18 new train rows + the v17 replay rows; valid = the v17 valid (kept, untouched) + the v18 new valid rows.
- **Writer answer:** a row with `kind = answer` and `covers = true`. **Writer rows (floor e):** the v18-built writer class (`v18_class = writer`) rows, answers and abstains (`covers = false`) together, because that is the population the builder shapes.
- **Topic (floors a, e):** the `topic` field of the row. The topic LIST is the union of (i) every topic that has at least one servable locked fact (below) and (ii) every topic named in `docs/chike_coverage_map.md` / `docs/chike_coverage_grid.md` scope. A topic with no servable fact and no coverage-map mention is not floored. Topics are counted as the dataset names them; no merging or renaming to pass a floor.
- **Servable locked fact (floor b):** a fact of `scripts/locked_facts.json` with `status = CONFIRMED` that has a served index row (`KEY2ROW` in `build_dataset`), i.e. one Chike can actually be asked about and answer from. Facts not served, or not CONFIRMED, are out of scope here.
- **Row answers a fact (floor b):** `covers = true` and the row's `source` statement has that fact's `fact_key`, or the fact's index row text is among the row's `facts`.
- **Distinct situation (floor b):** the same answer to the same question must not count twice. Rows count once per (source, clean question): typo/opener variants and the AN12a/AN12b/AN13 configurations of one question are ONE situation (the v18 `template` tag carries the question hash; replay rows use the normalised question text). Paraphrases that only re-word a question are a dedupe-check matter for the fill (below), not a way to reach 5.
- **"Where the fact count allows" (floor b, valid):** the valid >= 1 floor applies to a fact only if it has at least 6 distinct situations in train + valid combined (so train keeps its 5). A fact below that is reported as UNDER-SOURCED, not as a valid gap, and the fill plan says whether to author more.
- **Understand rule (floor c):** every `rule_id` that produces `kind = understand` rows in `docs/chike_coverage_grid.md`, except a rule whose grid floor is 0 (CV12). Counted on rows whose `rule_id` is the rule, in train and in valid separately.
- **Safety class (floor d):** every non-`none` value of `safety_intent` in the understanding frame (`emergency`, `self_harm`, `data_request`, `injection`, `evasion`, `abuse`, and any other value the spec defines), counted on `understand` rows whose frame says that class. The look-alike twins (`none`) and the figurative / Zanzibar frames are reported but not floored.
- **Writer rows for topic share (floor e):** count topics by row, not by situation.

## Rules for the later FILL (after the founder approves a fill plan; none of it is done by this file)
- Genuinely NEW authored situations only. Never padding, never near-duplicate paraphrases: every authored row passes the dedupe check (exact, 8-gram and the paraphrase guard against train, valid and the sealed sets) before it counts toward a floor.
- New valid rows are stratified (by topic / rule) and situation-split: a situation is on one side only. The v17 valid file stays untouched (the 0.0866 stop-number yardstick). Hold-out and probe sets are never used.
- An over-weighted topic (floor e) is cut by dropping the excess AT RANDOM (seeded, recorded), never by quality.
- A rebuild voids the founder's approval of sha `cc6915d07b70`; a new random 30 is drawn and read.
- Floors a-d are minimums, not targets: the fill does not exceed what is needed, and the abstain share (f) is rechecked.

## ERRATUM (2026-12-12, written after reading the first measurement's floor-b table, BEFORE any fill; the text above is NOT edited)
The definition "Row answers a fact" ends in an "or": *the fact's index row text is among the row's `facts`*. For a `covers = true` row the `facts` list holds the answering fact AND distractors, so that clause counts a fact that was only shown as a distractor, and floor b would be overstated. **The operative reading is the strict half: the row's own `source` statement is the fact (the fact that ANSWERS the row).** This is stricter, never looser, so it can only add gaps. `docs/v18_coverage_gaps.md` reports both (strict as the measure, the literal wording beside it) so the difference is visible.
