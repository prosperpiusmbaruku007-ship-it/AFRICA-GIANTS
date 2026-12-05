# Qwen17 dataset: drop ledger, every rebuild of 2026-12-05

Source: `datasets/qwen17/build_report.json` as committed at each rebuild (`git show <sha>:datasets/qwen17/build_report.json`). **Rows built = kept + dropped**: the builder records only the FIRST failing reason per row (`build()` in `scripts/qwen17/build_dataset.py`), so the reasons are exclusive and add up. The report's own `rows_built` field is **0 in every version** (a reporting bug: `write_outputs` is never given the built count); the "built" column below is derived, not read.

| rebuild | commit | built | kept | train | valid | duplicate | sealed exact | sealed 8-gram | sealed paraphrase | realism | authority text | bad slots | SF01 removal | other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v0 | `8a9ec91` 16:26 | 3,732 | 3,050 | 2,809 | 241 | 497 | 84 | 51 | not yet built | 0 | 50 | 0 | 0 | 0 |
| + paraphrase-level sealed guard | `ebbcd32` 16:49 | 3,732 | 2,784 | 2,559 | 225 | 497 | 84 | 51 | **266** | 0 | 50 | 0 | 0 | 0 |
| advisor fixes 1-14 | `afaf88d` 17:20 | 3,566 | 2,611 | 2,382 | 229 | 505 | 86 | 52 | 264 | 1 | 38 | 9 | 0 | 0 |
| SF01 now a fixed string | `2cd6bdd` 18:06 | 3,560 | **2,605** | **2,376** | **229** | 505 | 86 | 52 | 264 | 1 | 38 | 9 | **6 (never built)** | 0 |

(`5f064c7`, the U05 parser fix at 16:45, did not regenerate the report.)

**Reading the table.**
- **Sealed overlap is 402 of 3,560 built rows (11.3%)** in the current build: 86 exact + 52 8-gram + 264 paraphrase (cosine >= 0.95 to the strict set, 1,391 sealed questions compared). None of those rows is in training. The paraphrase guard is the largest single removal and was added after v0 shipped 266 near-copies of sealed questions.
- **Duplicates are 505 (14.2%)**, the second largest, mostly template collisions across rules.
- **Authority text** fell 50 -> 38 and **realism** is 1: the advisor fixes (tailoring, production-accurate memory, slot, realism, polar checks) changed what is generated, so the built count fell 3,732 -> 3,566 as well as the kept count.
- **Bad slots (9)** are rows whose slot number is missing from the question (`slot_number_missing`).
- **SF01 (6 rows)** is not a drop: the model-written decline + lawful-route ANSWER rows for SF01 are no longer generated at all (category C12: 138 -> 132), because SF01 is a fixed string (founder, 2026-12-06). Built fell 3,566 -> 3,560 by exactly those six. The UNDERSTAND rows for the evasion `safety_intent` remain.
- "Other" is 0 in every rebuild: the builder's other check flags (`untraced`, `section_number`, `usd_invented`, `too_long`, `echoes_identifier`, `date_arithmetic`, `rebuttal`, `not_verbatim`, `english_label`, `prompt_identity`) fired as a FIRST reason on no row.

## Projected size once all 224 statements are approved and the teacher stage has run

**This is an extrapolation from 15 statement sources, not a measurement, and it is a range.** (A first draft of this section extrapolated from the report's per-fact `answered/distractor/abstain` counts, about 43 per covered fact. Those counts are references that a single row can satisfy for several facts, and their sum exceeded the number of answer rows in the file, so they are NOT row counts and the first projection of ~11,000 was wrong. Re-derived below from the rows themselves.)

Measured in the current 2,605 kept rows (`datasets/qwen17/train.jsonl` + `valid.jsonl`, grouped by the row's `source`):

| source of the row | rows | of which answer / understand | notes |
|---|---|---|---|
| approved **statements** (`st:`) | **260** | 168 / 92 | from **15 distinct statement keys** (29 statements are approved; 14 have no row yet); **17.3 rows per statement**, spread 1 to 27; 125 answer rows cover the fact, 43 are distractor/abstain |
| approved **cards** (`card_*`) | 1,153 | 860 / 293 | 22 approved cards; fixed until more cards are approved |
| everything else (routing, scope, safety, social, style, numbers, fragments, amendments) | 1,192 | 0 / 1,192 | does not grow with statements |

| scenario | statement rows | teacher rows | + cards + other (fixed, 2,345) | projected kept |
|---|---|---|---|---|
| low: 224 statements at today's 17.3 rows each, **no teacher uplift** | ~3,800 | 0 | 2,345 | **~6,150** |
| central: the same, plus the teacher stage (the full plan is **581 items for 205 facts**; 19 facts are hand-authored; assume half the items survive the answerability and sealed filters and each survivor feeds ~3.5 rows) | ~3,800 | ~1,000 | 2,345 | **~7,150** |
| high: 27 rows per statement (the best current sources) and 80% of items surviving at ~4 rows each | ~6,050 | ~1,860 | 2,345 | ~10,250 |

**What would move it:** how many of the 581 teacher items survive the realism, answerability and sealed-overlap filters (sealed overlap is 11.3% of built rows today, duplicates 14.2%); and whether the 14 approved statements with no rows yet are a seed-frame gap in the builder or by design. **Only the teacher smoke test and a first full teacher run measure the survival rate; until then trust the low figure and treat the central one as a hope (its 50% survival and 3.5 rows per survivor are assumptions, not measurements).** Today: **29/224 statements approved; 15 of them producing rows.**
