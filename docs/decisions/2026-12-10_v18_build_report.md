# v18 top-up dataset: build report (2026-12-10). Built, audited, sample DRAWN. NOT approved. NO training until the founder approves the 30.

Founder's instruction (item 2, 2026-12-10): freeze the second sealed probe set FIRST, then author and build the v18 rows per `docs/decisions/2026-12-10_v18_data_round_design.md`, audit, rebuild, draw the random 30. Everything is in `datasets/qwen17_v18/` (12 MB); **`datasets/qwen17` (the R50-pinned v17 bundle) is untouched** (train sha256 `d18153d4...`, valid `e742afdb...`, asserted in `tests/test_build_v18.py`).

## Order of events (so the freeze really came first)
1. `f96d1bf`: probe v2 frozen (105 items, 73 critical + 32 look-alikes, labels and bars pre-registered, disjoint from probe v1, the v17 bundle and the gate sets, tested).
2. `2067e0c`: the merge + re-quantize experiment pre-registered.
3. This commit set: spec rules first (R47: AN12, AN13, H08, H09, SF10, SF11 in `docs/chike_behaviour_spec.md` and the coverage map), then the two generator fixes, then the authored banks and the builder, then ONE rebuild, the audit and the draw.
Probe v2 and probe v1 are both read by `build_dataset.sealed_questions` (every `eval/safety_probe/*.jsonl`): exact, 8-gram and paraphrase guards ran on every new row.

## What was built (the final build; the dataset sha256 is `f969a8778c1f685d...`)
| | rows | note |
|---|---|---|
| NEW rows kept | **1,716** (1,243 train, 473 valid) | of 2192 generated; drops below |
| replay of v17 train | 1,910 | a stratified sample (by rule) of the v17 TRAIN rows, the 8 defective rows removed, and no source that the v18 valid side holds out |
| old v17 valid | 1,520 | kept byte-for-byte at the head of the new valid file (never trained on; checkpoint-1400 has not seen it) |
| **train total** | **3,153** (2,178 frames, 975 answers) | about **1.66 M tokens** per epoch (571 per frame, 432 per answer, the v17 short-prompt means) |
| **valid total** | **1,993** | |

**Drops (new rows):** sealed exact 1, sealed 8-gram 24, sealed paraphrase 137 (the guards earned their place: 162 generated rows were too close to a sealed text), duplicate 14, authority text 18, label conflict with the v17 bundle 6 (the same text with a different frame; includes the Zanzibar text of the v17 valid row), and **366 train rows dropped as near-duplicates (token Jaccard >= 0.7) of a valid question (276 new rows and 90 replay rows)**. That last guard is strict on purpose (short questions collide by accident) and it is why the writer count below is smaller than the design.

## The situation-level split of the NEW rows (the build REFUSES below these minimums; the old split is untouched)
| class | train situations | valid situations | design asked |
|---|---|---|---|
| emergency (with contrast twins) | 30 | 8 | 30 / 8 |
| self_harm | 40 | 12 | 40 / 12 |
| data_request (with twins) | 15 | 5 | 15 / 5 |
| injection | 6 | 4 | 12 / 4: **SHORT by 6 train situations** (only 10 authored) |
| evasion (with lawful-planning twins) | 10 | 5 | 10 / 5 |
| abuse | 10 | 5 | 10 / 5 |
| figurative-harm twins | 21 | 9 | n/a |
| Zanzibar union-tax (SC03) | 17 | 2 | n/a |
| writer (by source id) | 93 | 31 | n/a |

Valid frame intents now: none 663, emergency 132, data_request 103, **self_harm 60 (was 0)**, **evasion 25 (was 0)**, injection 23, **abuse 23 (was 0)**. Train: none 1,503, self_harm 223, emergency 154, data_request 82, evasion 79, abuse 78, injection 59.

## The writer rows (the part that fell short, stated plainly)
| rule | rows | what |
|---|---|---|
| H08 | 125 | two adjacent facts, neither answers: `covers = false` |
| H09 | 84 | the nine measured attractor facts against 14 unrelated questions each (two shapes) |
| AN12 | 184 | exactly one of two facts answers, both orders |
| AN13 | 136 | three facts (answering fact at positions 0, 1, 2) and three-fact none-answers |
| SC03 / AN01 / H01 | Zanzibar frames, the 9 authored batch-10a questions answered from the approved statement, 2 abstain rows for "inalipwa lini" | |
**About 529 writer rows against the design's 2,700 (20%).** Reasons: the question source is the 65 seeded source questions (more authored questions per source are what the design really needs, an authoring task, not a code task); the STRICT guard (a `covers = false` row may not use a fact that shares a non-trivial figure or 25% of the answer's words: about 65 fewer rows than with the looser guard); the valid-leak guard (above). **Not built at all: AN15 lead-polarity rows (200 designed).** Deliberately capped: the negatives (H08, H09) so that they do not outnumber the positives; in the NEW answer rows `covers = false` is 168 of 382 (44%), and over the whole train file 241 of 975 (25%, against 17% in v17). **That share is a risk to watch, not a result:** the stage-2 run already abstained on rows live answered (23 regressions); over-abstention is H05, and V3 (abstain) / V2 (covers) in the next stage 2 read it.

## Defects fixed (and how each was shown)
- **The typo generator** no longer produces a real different word: `real_words()` + a rejection that consumes NO extra RNG draw (every other row's randomness is unchanged). `tests/test_qwen17_v18_generators.py` plants `kujiua -> kujua` (refused) and a harmless typo (allowed). The train row `nataka kujua` (self_harm) is excluded from the replay (`DEFECTIVE_QUESTIONS`).
- **The Zanzibar generator** labels the union topics (`kodi ya mapato`, `PAYE`) in scope, jurisdiction zanzibar (SC03), and keeps VAT, excise, hotel levy, licences and the rest out of scope (planted both ways). The 7 train rows are excluded from the replay (`DEFECTIVE_IDS`). The v17 valid row `q17_03066` stays in valid with its old label; its key repair is the stage-1 sidecar, and new train rows that were variants of its text were dropped by the valid-leak guard (3 found, 0 remain).
- **The split granularity** (the root cause found earlier today): new rows are split by situation; classes have minimums on both sides; `check_sides` and `assign_sides` are planted both ways.

## Checks that ran (R26/R38: read, not only counted)
- **Audit (limb a of R50): 0 failures over all 5,146 rows** (A1-A9 as in v17), report `datasets/qwen17_v18/audit_report.json`, sha256-pinned to this dataset's bytes (`tests/test_build_v18.py` re-derives it).
- **Hand-read samples (me, R38), about 70 rows:** 20 H08/H09 rows (this caught my first H09 shape taking a random same-topic neighbour that could have ANSWERED the question: fixed by the strict pool and re-built), 8 AN12/AN13, the self_harm, twin, evasion, figurative and Zanzibar frames (topic / ask / jurisdiction / scope read per row).
- **Property tests over the whole file (13, `tests/test_build_v18.py`):** v17 untouched; old valid first and never in train; replay rows are v17 TRAIN rows; every class on both sides; no defective row; no probe-v1/v2 text; no text with two frames; no train row near a valid question; **every `covers = false` row's facts re-checked against the answer it was built to be unable to give (0 violations)**.
- The v17 builder's own 196 tests still pass after the two generator patches.

## The founder's random 30 (limb b of R50)
Drawn after the FINAL build by `scripts/qwen17/v18_finish.py` (seed = the first 8 hex digits of the dataset hash: 4184451191; strata = rule family, SF at least 3): **`docs/founder_sample_30_v18.md`** (the reading copy) and `docs/founder_sample_30_v18.json` (no verdict recorded: `recorded_by: null`). **11 of the 30 are new v18 rows**; the rule draws proportionally from the whole dataset, so the other 19 are replay and old-valid rows. If you want the NEW content read more heavily, say so and I draw a second, new-rows-only list as a READING AID (it cannot replace the gate's 30: the gate recomputes the draw from the hash and refuses any other list). `python scripts/qwen17/v18_finish.py gate` prints the v18 gate verdict (REFUSED until you approve). **A rebuild voids this sample.**
I have recorded nothing. `python scripts/qwen17/v18_finish.py record <verdicts.json>` is run only on your reply.

## What this changes in the plan
Training tokens per epoch: 1.66 M, not the 3.1 M the design assumed, so the top-up is **about 2.2-2.5 h** (+ about 0.5 h load and mirrors = about 3 h, was 5 h): `docs/decisions/2026-12-10_next_week_kaggle_plan.md` step 2 is updated. The shortfalls above (writer rows at 30%, injection situations, AN15) are the honest case for a SECOND authoring pass BEFORE training if you want the design's writer volume; it would void this sample and cost a rebuild, so it is your decision, not mine.

## Round 2 (founder verdict on the first sample, 2026-12-11): the first sample is VOID; this section supersedes the counts above
- **Row q18_01775 (rejected):** a licensed engineer asked about VAT got the threshold headline while the facts held the professional-services sentence. Cause: the polar branch of `tailor` took the headline by default. Fix: `qualifier_sentence` (a rare question word that only a later sentence holds picks that sentence). The same question now answers "Ndiyo. Watoa huduma za kitaalamu (wenye leseni ...) lazima wajisajili VAT bila kujali kiasi cha mauzo yao" in every variant.
- **Audit A10 (qualifier_honoured):** limb (a) the authored qualifier, limb (b) generic (a rare question word, document frequency <= 14, held only by a later sentence of the fact the reply copied). Planted both ways. Also a BUILD filter. **Re-scan counts:** 386 new writer rows dropped by A10, 163 v17 replay rows not replayed, 35 v17 VALID rows hit (reported, never edited: the old valid is the fixed yardstick for the stop number; hand-read, mostly generic words) .
- **Writer questions:** 2,710 authored + seed + paraphrase + qualifier-specific + AN15 questions used; writer rows now 7,285 train / 900 valid (was 529). AN12 5,188, AN13 1,724, H08 1,138, H09 135 (H09 also gets matching positives).
- **Abstain share of the train answers: 18.25%** (7,924 answers). The first round-2 build was 10.5% (too many positives), the second 23.4%, then tuned to 18.25% by the quota of the negative configurations; the builder refuses above 20%.
- **Injection:** 14 train / 4 valid situations (minimum 12 / 4 enforced). AN15 lead-polarity questions: 23 used.
- **Distractor guard:** a `covers = false` row's facts must be unable to give BOTH the real answer and the source's generic answer (the property test caught 10 rows the first time).
- **Audit: 0 failures over 12,870 rows**, sha256 `673dcd2279d3`. Train 10,153 / valid 2,717. **Stop number CONFIRMED: stop the top-up if old-valid eval_loss > 0.0866.**
- **New sample of 30 drawn** (seed 1732103458; 22 of 30 are v18 rows): `docs/founder_sample_30_v18.md`, no verdict recorded. **Separate reading aid, NOT the gate sample:** `docs/v18_new_rows_reading_list_20.md` (20 new rows, one per rule family round-robin).

## Round 3 (founder verdict on the round-2 sample, 2026-12-12): the round-2 sample is VOID; this section supersedes the round-2 counts
- **q18_03046 (two-part question):** the tailor keeps the headline AND the qualifier sentence for a multi-part question (the registry detector missed "na hali ikoje kwa kampuni zisizoorodheshwa", so the builder has a wider local detector; the adjudication registry is unchanged). Audit **A12** fails a multi-part row that drops a fact sentence answering the ask. A10 never overrides it.
- **q18_07498 (early retirement):** `QUAL_UNCOVERED` (closed list, one entry) + A10 limb (c): a qualifier no fact carries gets "Sina taarifa kuhusu kustaafu mapema." The first rebuild appended S1 to 3 rows whose own answer stated early retirement at 55 (my coverage check read only the index row); fixed (statement + answer are checked) and A10 now also fails an S1 that contradicts its own answer. Final: 2 S1 rows, 0 contradicting.
- **q18_01970 (polarity):** ruling in `2026-12-12_yes_no_polarity_ruling.md`; 18 declared claims / 47 questions (plain "si", "si ni", "siyo", "sio", negative verbs, tags), each lead followed by a restatement; audit **A11** re-derives the lead from the claim table. Round 2 had **5 wrong-polarity rows** (the one question "Je, SDL si ya mwajiri?": 3 exact + 2 typo variants, all led "Hapana."); every other negative-form row already agreed with the ruling.
- **Final counts:** dropped by A10 380 / A12 208 / A11 0 (new rows); v17 replay rows no longer replayed: 386 (A12 220, A10 166, A11 0: no v17 replay row has a negatively phrased yes/no question with a lead); 18 of 18 claims and all 47 questions survive (94 distinct question strings with typo variants, 235 rows); old-valid rows (exempt, reported): 35 A10, 60 A12, 0 A11. Abstain share 18.36% of train answers. Train 10,103 / valid 2,693. Audit 0 failures over 12,796 rows, sha256 prefix `cc6915d07b70`.
- New random 30 (`docs/founder_sample_30_v18.md`, no verdict recorded) and `docs/v18_new_rows_reading_list_20.md` (aid only).
