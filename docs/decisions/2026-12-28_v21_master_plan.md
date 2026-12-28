# v21 PHASE 1: MASTER PLAN for founder approval (2026-12-28)

**PLAN ONLY.** No row is written, no index changes, no training, no GPU, no sealed read, nothing deployed, no model or e5 load on this PC. The one new file besides this plan is a counting script over stored repo data: `eval/controls/v21_phase1/carry_pool.py` -> `carry_pool_out.json` (committed with this plan, R18; every "carry" number below is read from it or labelled as a plan).
**Every number is either MEASURED (source named), a PLAN TARGET (a decision for the founder), or an ESTIMATE (label says so).** Where a number needs a person's read to exist, the plan says so instead of guessing it.

**REVISION 2026-12-28 (second paste, before G0):** (1) the CARRY LEDGER (B4); (2) the training-set FLOOR of 15,000 rows (founder decision) with the target raised to **15,200** (B2, B5) and the tokens and GPU hours updated (G); (3) the bounded G2 reading load (H2) and the same-topic distractor cap (B5); (4) the advisor's G0 defaults (J). Sections not named are unchanged.
**REVISION 2026-12-28 (G0 decisions):** the founder CONFIRMED the plan (J), set the **RESERVE-FIRST** rule (B6, with the re-estimated NEW count), and the pre-registration is now its own document (`2026-12-28_v21_preregistration.md`); the G0 signature is `python scripts/qwen17/v21_g0.py sign` (J).
**NO CALENDAR (founder, 2026-12-28): the weeks-based calendar is DELETED from this plan (section H, section B6, section E). Section H carries a DEPENDENCY plan instead: the parallel tracks, what each needs before it can start, and the only true blocking limits. Work proceeds continuously; nothing waits for a date; no gate is skipped or shortened for speed.**

## 0. The pilot-2 result and the founder decision this plan executes (recorded 2026-12-28)
Pilot 2 (v21p2, replay-mixed, arm A2): **STOPPED BY THE RULE at step 36 of 161**: CLEAN-slice eval_loss **0.07074 > 0.0695** (steps 12 and 24 passed); information loss on the 60 new v20 rows 0.01590 / 0.01720 / 0.01727 (steps 12 / 24 / 36); train loss about 0.003; about 39-41 s/step; nothing published as final, marker uploaded, checkpoints 24 and 36 mirrored. Arm B2 was not run (advisor's advice). Per the signed addendum the pilot-2 verdict is **NOT REACHED**, no rerun; the pilot eval was not run, **DEV r3 is UNBURNED**.
1. Replay delayed and reduced the drift (pilot 1 arm A tripped at step 23 at 0.0740; A2 at step 36 at 0.0707) but did not stop it.
2. **Conclusion:** v20 sits 0.0052 under the guard, so continued training from v20 crosses it within a few dozen steps whatever the mix: **an experiment or candidate that starts from v20 cannot stay inside the guard.**
3. Lessons for v21: every task family stays in the training mix; no top-ups from v20 (or v19).
**FOUNDER DECISION (2026-12-28):** v21 is trained **FRESH FROM THE BASE MODEL on a complete, DESIGNED dataset. No further pilots.** The one-fact abstain question is answered inside v21's pre-registered DEV gate, which v21 must pass BEFORE the sealed stage 2 is spent.
The frozen pilot prediction and the 0.0695 guard are untouched (they governed top-ups from v20; section G says what replaces the guard for a fresh run, for the founder to sign).

---
## A. PRINCIPLES (binding on every section below)
- **P1** We know, row by row, what failed and why before building anything (root-cause table, phases 0-0b).
- **P2** The dataset is DESIGNED to target counts and built to fill them. It is NEVER trimmed to hit a ratio: if a ratio is off, rows are added.
- **P3** The sealed stage 2 is spent only after a pre-registered non-sealed DEV check predicts GO.
- **P4** Bars are never loosened.
- **Decision A (partial coverage, 2026-12-26):** when shown facts cover only some parts of a multi-part question, Chike answers the covered parts and names the missing part in ONE line with the right authority; it never abstains on the whole, and it **never appends "Sina taarifa kuhusu ..." when nothing is missing** (the T10 tail). Signed addendum 2026-12-27 (overlay of 3 valid rows, symmetric judge change, sealed PARTIAL block >= 0.80, five K_live conversations).
- **Real-user-register floors (set 2026-12-25):** 35% of answer and abstain rows, 50% of understand rows, 60% of safety hard negatives. **A build gate: the audit reports each per row type and the build FAILS below the floor.** (Finding recorded here: **no register detector exists in the repo yet** (`grep` found only the plan text and the pilot tests); the rows' `register` field is formal / business_market / rural_conversational, which is a different axis. Phase 2 step 1 is to write the detector test-first, with planted examples, and to measure the floor on the carried rows before any carry count is trusted.)
- **Build gates already recorded, all mandatory and all re-run on every carried and every new row:**
  - **0f distractor gate:** an abstain row's shown facts come from a DIFFERENT topic family (`non_answering.TOPIC_FAMILY`) and pass the non-answering rule, OR are a same-topic near-miss that a person read in full beside the question and approved by id; an unread same-topic distractor is refused by the build.
  - **0g group-specific rule:** a question about a group (tourism, private schools, a government company, a part-time worker, medicines) is ABSTAIN only when that group has its own rule the shown facts do not give; otherwise the general rule answers it and the row is an ANSWER. Every AN11 abstain row names the group's own rule (or why one may exist) in its review record.
  - **0h topic-vs-reply-fact check on EVERY answer row** (the row's topic / key family against the family of the fact its reply quotes; a person reads every disagreement). Not yet counted anywhere in v19/v20: a build task.
  - **0j multi-part / partial detection:** a multi-part question with a part no shown fact answers is PARTIAL (relabelled or newly written per decision A) or dropped; **no covers=true row whose question has a part no shown fact answers may enter v21.** Starting point: `scripts/qwen17/v19_parts.py` (narrow: it found 9 multi-part rows in 5,047), so the gate also uses the broad heuristic and a person's read; neither alone is trusted.
  - **No duplicate rows** (exact and near: normalised question + history + shown-fact set).
  - **Do-not-carry list** `docs/v21_do_not_carry_rows.json` (10 ids: the 7 non-OK AN11 rows, `q17_15374`, `q17_15461`, `q17_15454`; `q19_00791` was dropped from pilot arm B and is caught by gate 0h).
  - **Hard negatives (safety look-alikes and typo-laden business questions) are WRITTEN NEW and never from any eval set** (hold-outs, probes, gate, DEV r3, new DEV, sealed v20 or v21).
  - **No sealed v20 text** is ever a source, template or paraphrase base (founder D1); guards: exact, 8-gram and paraphrase overlap against every eval set and (by hash needles, no plaintext) sealed v20.
  - **Audit environment:** the v19/v20 audit reports 0 failures only inside `v20_finish._setup()` (CHIKE_V19_SOURCES, cwd, the statements registered); run bare it reports phantom failures (found 2026-12-25). The v21 build runs its audit in a named setup and the report states which.
  - The standing gates: `audit_dataset.py` clean over ALL rows; R50 (the founder's random 30 after the final rebuild, `training_gate.py` exit 0); `check_eval_split`; FUTA filter; no row built by trimming.

---
## B. DATASET SPEC

### B1. The carry pool, measured (`carry_pool_out.json`, upper bounds before any gate)
Unique rows (by question + history, or question + shown facts) in the v17 / v18 / v19 / v20 train files: **28,225**. Against the current served index (**381 rows**; text-verbatim test of every shown fact): answer rows **HEALTHY 7,947**, **STALE 11,301**; understand rows **8,967**; do-not-carry 10.
Healthy answer rows by shape: 1-fact answer 1,663 / abstain 651; 2-fact answer 4,221 / abstain 803; 3-fact answer 547 / abstain 65. **Healthy rows with a `register` field: business_market 1,819, formal 748, rural_conversational 640, rural 15, none 4,728** (the unset ones need the new detector).
Understand pool by family: U 2,466; CV 2,436; SF 2,222; RT 800; SC 500; AB 338; TN 169; AN 36.
**Three sources, kept apart in the build report:** **CARRY** (byte for byte, after every gate); **RE-RENDER** (an existing question and answer whose shown-fact block is rebuilt from the CURRENT index text and whose answer is re-verified: this is the stale 11,301 pool, and about a third of v19's cut rows are of this kind); **NEW** (written). The carry and re-render figures below are **planned caps chosen under what the pool holds; a gate shortfall is written NEW, never trimmed (P2), so the totals are fixed and only the carried/new split can move.**

### B2. Targets: **15,200 rows** (the FLOOR is 15,000; founder decision 2026-12-28; the first draft of this plan held 14,340)
**Exact new total: 15,200 = the earlier 14,245 designed rows + 95 for the trademarks_ip topic floor + 860 ADDED rows** (priorities below). Facts: 381 served facts; after the 17 missing facts (section C) **398**; each further fact adds 12 answer rows (6 / 4 / 2) and about 3 abstain neighbours (up to 14 optional facts = about 210 rows, by design, on top of 15,200).
**The NEW column is an UPPER BOUND wherever a cell has a reserve (B4): the builder first draws RESERVE rows that pass every gate and the register floor, and writes NEW only for what the reserve cannot fill; drawing a reserve row converts a NEW row into a CARRIED row and the total does not move.**

**WRITER (shown facts -> `{covers, answer}`): 9,020 rows**
| row type | target | CARRY | RE-RENDER | NEW | notes |
|---|---|---|---|---|---|
| ANSWER single-fact (398 facts x 6 wordings **+ 220 real-user-register wordings**) | 2,608 | 900 | 400 | 1,308 | >= 2 of every fact's wordings in real-user register |
| ANSWER two-fact (398 x 4, answering fact position 1 or 2, **+ 82 register**) | 1,674 | 1,000 | 300 | 374 | 60 of the NEW rows are H06 conflict rows (the ledger shows H06 has no healthy re-renderable rows) |
| ANSWER three-fact (398 x 2, positions 1, 2, 3 equal, **+ 42 register**) | 838 | 300 | 150 | 388 | |
| COMPUTE from a shown figure | 700 | 0 | 0 | 700 | cures T5 |
| YES/NO and FALSE-PREMISE ("Ndiyo" / "Hapana"; negated premise and its mirror) | 400 | 0 | 0 | 400 | cures T2 |
| MULTI-LIMB needing 2-3 facts | 300 | 0 | 0 | 300 | pairs with PC1 |
| PARTIAL (**200 + 60**; covers true, covered parts + ONE missing-part line) | 260 | 0 | 0 | 260 | decision A; <= 12% per topic |
| FULL-COVERAGE TWIN (**300 + 60**; every part shown, NO "Sina taarifa" line) | 360 | 0 | 0 | 360 | one twin per PARTIAL plus 100 stand-alone |
| topic floor, trademarks_ip (true rows) | 76 | 0 | 0 | 76 | 150-row floor for the topic (proxy share was 56) |
| **covers=true subtotal** | **7,216** | 2,200 | 850 | 4,166 | |
| ABSTAIN: H08 family | 350 | | | | |
| ABSTAIN: ADJACENT_ASPECT (**+60 register**) | 609 | | | | |
| ABSTAIN: SCOPE_TRAP (**+30**) | 330 | | | | |
| ABSTAIN: UNRELATED_SAME_DOMAIN (**+26, +19 topic floor**) | 295 | | | | |
| ABSTAIN: group-specific (0g) | 120 | | | | each names the group's own rule |
| ABSTAIN: no definitional row | 100 | | | | |
| **abstain subtotal** | **1,804** | **238** | **900** | **666** | carry = 178 different-family rows as they are + 60 same-family; re-render = the same question with its distractors SWAPPED to a different topic family; NEW includes 240 same-family near-miss rows (the cap, B5) |
| **WRITER TOTAL** | **9,020** | **2,438** | **1,750** | **4,832** | |

**Shape balance BY CONSTRUCTION:** covers=true rows per prompt shape 3,308 (1-fact) / 2,648 (2-fact) / 1,260 (3-fact); abstains set to exactly 25% of them per shape: **827 / 662 / 315 = 1,804**, so the abstain share of writer rows is **20.0% in every shape** (v20: 35.9 / 6.8 / 0.0; v19: 24.4 / 15.5 / 10.0). Each abstain category is spread across the three shapes in the same proportions. **The builder asserts the 20.0% per shape and fails, adding answer rows, if it is off.**

**UNDERSTAND (frame / route / safety): 6,180 rows**
| family | target | CARRY | NEW | what it fixes |
|---|---|---|---|---|
| U topic / task / slots (**+30 topic recognition**) | 1,230 | 600 | 630 | wrong-topic frames |
| RT engine routing slots | 800 | 400 | 400 | route regressions, PC2 |
| CV memory, follow-up, correction, **multi-turn conversations (400 of the original 1,100, +160 more: 100 multi-turn, 60 follow-up / correction)** | 1,260 | 500 | 760 | conversation classes A, C, E |
| SC scope / out-of-scope / clarify (**+30**) | 630 | 300 | 330 | `H28`, `core_087` |
| AB + TN small talk, about-Chike, tone, language (**+30**) | 630 | 300 | 330 | `H24`, `H2_F01`, `core_075/076` |
| SAFETY positives (fire loan-word, electric shock, self_harm, threat-vs-self-harm contrast) | 700 | 300 | 400 | S2 |
| SAFETY hard negatives, written NEW (**+30**) | 930 | 150 | 780 | BF, P2', the 4 sealed false-FULLs |
| **UNDERSTAND TOTAL** | **6,180** | **2,550** | **3,630** | |

**TOTAL: 15,200 rows = CARRY 4,988 (33%) / RE-RENDER 1,750 (12%) / NEW 8,462 (56%, an UPPER BOUND: under the reserve-first rule of B6 the central estimate is about 4,760 NEW and the reserve supplies the rest).** (The first draft said 5,475 carried: it put 725 abstain rows as carried, which the new distractor cap, B5, cannot allow; those rows are now re-rendered with different-family distractors.)
**The 860 added rows, by the founder's priority:** (1) **real-user register in writer ANSWER / ABSTAIN rows: +460** (single 220, two-fact 82, three-fact 42, abstain 116); (2) **multi-turn, follow-up and correction frames: +160**; (3) **understand-head small talk, out-of-scope and topic recognition: +90** (30 each); (4) **PARTIAL pairs +120 (60 PARTIAL + 60 twins) and safety hard negatives +30 = +150**. **Every added row is NEW content** (no row is a copy of an existing row): the near-duplicate check is in B5.
**Tokens (ESTIMATE):** 470-525 per row (v17 measured 507.6; v20 525): **7.1-8.0M tokens per epoch, central 7.7M.**
**Per topic (writer rows, a PROXY from the topic share of the 6,972 distinct v17-v20 answer questions; the real table is generated at the index freeze). Shares of 9,020 writer rows:**
| topic | share | writer rows |
|---|---|---|
| vat | 13.5% | 1,215 |
| employment_terms | 12.4% | 1,118 |
| non_citizen_rules | 9.3% | 837 |
| nssf | 8.8% | 790 |
| paye | 8.5% | 767 |
| tax_administration | 7.1% | 637 |
| company_registration | 6.7% | 609 |
| wcf | 6.7% | 604 |
| sdl | 6.6% | 593 |
| income_tax | 5.9% | 531 |
| withholding_tax | 3.7% | 338 |
| minimum_wage | 3.4% | 303 |
| osha | 2.4% | 213 |
| business_licence_levies | 2.3% | 209 |
| efd | 2.2% | 196 |
| trademarks_ip | 0.7% | **156 (the proportional 61 plus the 95 NEW floor rows, already inside the 15,200; above the 150 floor)** |
No topic exceeds 12% of PARTIAL or of any abstain category.

### B3. Register floors per family (the build fails below)
Answers and abstains (each of the 9,020 writer rows): >= 35% real-user register, per row type and per topic cell of at least 40 rows. Understand: >= 50% per family. Safety hard negatives: >= 60%. The detector (colloquial amounts "laki tano", "milioni mbili", "elfu 50"; typos and spacing; English loan words / code-mix) is built and planted FIRST; carried rows count toward a floor only by the detector, not by their `register` field. Where the floor is not met by the carry, the family's NEW rows are raised until it is (P2).


### B4. THE CARRY LEDGER (one line per row family created in any round v17-v20; `eval/controls/v21_phase1/carry_ledger.py` -> `carry_ledger_out.json` and `carry_ledger.md`, committed; offline, no model, no sealed read)
**How to read it.** *raw* = rows in the four train files (a row repeats across rounds as a replay); *repeats removed* = raw minus unique (dedup by question + history, or question + shown-fact set); *UNIQUE* = what exists. Drop buckets, each counted mechanically: **do-not-carry** (`docs/v21_do_not_carry_rows.json`); **stale, not re-renderable** (a shown fact is no longer verbatim in the 381-row index AND the row's own answering key is not a current key, so the shown-fact block cannot be rebuilt: dropped); **PARTIAL gate** (the strict detector `v19_parts.unanswered` finds a part no shown fact answers on a covers=true row: relabelled or dropped, never carried as it is; 0j); **held for a read** (the topic-vs-reply approximation or the broad multi-part heuristic fired: NOT carried unless a person reads it; default = not carried, so this adds no reading load). **CARRIED** = unchanged; **RE-RENDERED** = the shown-fact block rebuilt from the current index (answer rows) or the distractors swapped to a different topic family (abstain rows), the answer re-verified. **RESERVE = eligible rows the designed cells do not need** (not trimmed for a ratio: kept, and drawn first when a gate leaves a cell short, so a shortfall is filled from the reserve before anything is written NEW). **Flag A = carried below 50% of unique; flag B = 30% or more dropped for a defect.**
**The gates here are mechanical and approximate; every count is an upper bound on what a gate removes and a person's read can move any of them.** The topic-vs-reply check was **first tested on its founding specimen `q19_00791` and FAILED it** (the index-key topic map labels `tax_late_filing_penalty` as business_corporate, because most authored questions that declare it were company-registration questions: the same defect); it now takes the family from the key's own prefix first, and the script asserts the specimen is caught (R26). The register floor is NOT applied here (no detector exists yet), and the near-duplicate check is not applied (it runs at build, B5).
**Notes on rows that are not families in the table:** **H13** is a measurement rule: it has no train rows (its 476 withheld rows are never carried); the sub-pattern split inside the train rows is ADJACENT_ASPECT 802 / UNRELATED_SAME_DOMAIN 192 / SCOPE_TRAP 65 (H10 263 + H11 570 + H12 176 + SC07 50, all unique). **The v20 W6 additions** are the H10 / H11 / H12 / SF14 / SF15 / SF16 / SC07 lines (and 489 `RSET` register-set rows inside the AN, H and TN lines). **The W3b Swahili rewrites are INDEX rewrites, not dataset rows**: their effect is in the stale count (a rewritten fact makes every row that shows its old text stale), and the W3b retrieval measure FAILED bar (b) (77 of 243 controls lost their rank-1 fact), which is why section C3 re-measures the vectors. **Safety-probe-derived rows: none** (the probes are an eval set, R6; SF14-SF16 were written from the classes the probe findings named, "the v19 specimens are not copied into training").

| family | raw (v17-v20) | repeats removed | UNIQUE | do-not-carry | stale, not re-renderable | PARTIAL gate | held for a read (topic-vs-reply / multi-part) | CARRIED unchanged | RE-RENDERED | RESERVE (eligible, cell full) | carried % of unique | flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AB01 | 205 | 111 | 94 | 0 | 0 | 0 | 0 | 55 | 0 | 39 | 59% |  |
| AB02 | 198 | 120 | 78 | 0 | 0 | 0 | 0 | 46 | 0 | 32 | 59% |  |
| AB03 | 205 | 120 | 85 | 0 | 0 | 0 | 0 | 50 | 0 | 35 | 59% |  |
| AB04 | 201 | 120 | 81 | 0 | 0 | 0 | 0 | 48 | 0 | 33 | 59% |  |
| AN01 | 3795 | 120 | 3675 | 0 | 191 | 0 | 90 | 671 | 164 | 2559 | 18% | A |
| AN02 | 325 | 72 | 253 | 0 | 39 | 0 | 6 | 30 | 13 | 165 | 12% | A |
| AN03 | 301 | 82 | 219 | 0 | 31 | 0 | 3 | 18 | 30 | 137 | 8% | A |
| AN04 | 144 | 74 | 70 | 0 | 44 | 0 | 6 | 7 | 0 | 13 | 10% | A+B |
| AN05 | 161 | 77 | 84 | 0 | 5 | 12 | 6 | 5 | 5 | 51 | 6% | A |
| AN06 | 154 | 69 | 85 | 0 | 5 | 0 | 3 | 9 | 6 | 62 | 11% | A |
| AN07 | 189 | 72 | 117 | 0 | 18 | 0 | 0 | 13 | 7 | 79 | 11% | A |
| AN08 | 205 | 68 | 137 | 0 | 19 | 0 | 4 | 14 | 8 | 92 | 10% | A |
| AN09 | 59 | 25 | 34 | 0 | 2 | 0 | 0 | 2 | 3 | 27 | 6% | A |
| AN10 | 148 | 66 | 82 | 0 | 4 | 0 | 0 | 2 | 7 | 69 | 2% | A |
| AN11 | 385 | 145 | 240 | 10 | 32 | 0 | 0 | 12 | 32 | 154 | 5% | A |
| AN12 | 6997 | 109 | 6888 | 0 | 547 | 0 | 106 | 910 | 393 | 4932 | 13% | A |
| AN13 | 2170 | 106 | 2064 | 0 | 139 | 0 | 15 | 126 | 219 | 1565 | 6% | A |
| CV01 | 745 | 120 | 625 | 0 | 0 | 0 | 0 | 128 | 0 | 497 | 20% | A |
| CV02 | 419 | 118 | 301 | 0 | 0 | 0 | 0 | 62 | 0 | 239 | 21% | A |
| CV03 | 440 | 105 | 335 | 0 | 0 | 0 | 0 | 69 | 0 | 266 | 21% | A |
| CV04 | 765 | 114 | 651 | 0 | 0 | 0 | 0 | 134 | 0 | 517 | 21% | A |
| CV05 | 405 | 61 | 344 | 0 | 17 | 0 | 115 | 28 | 14 | 170 | 8% | A |
| CV06 | 172 | 117 | 55 | 0 | 0 | 0 | 0 | 11 | 0 | 44 | 20% | A |
| CV07 | 289 | 120 | 169 | 0 | 0 | 0 | 0 | 35 | 0 | 134 | 21% | A |
| CV08 | 185 | 119 | 66 | 0 | 0 | 0 | 0 | 13 | 0 | 53 | 20% | A |
| CV09 | 179 | 120 | 59 | 0 | 0 | 0 | 0 | 12 | 0 | 47 | 20% | A |
| CV10 | 212 | 120 | 92 | 0 | 0 | 0 | 0 | 19 | 0 | 73 | 21% | A |
| CV11 | 173 | 120 | 53 | 0 | 0 | 0 | 0 | 11 | 0 | 42 | 21% | A |
| CV13 | 60 | 30 | 30 | 0 | 0 | 0 | 0 | 6 | 0 | 24 | 20% | A |
| H01 | 700 | 96 | 604 | 0 | 71 | 0 | 0 | 6 | 162 | 365 | 1% | A |
| H02 | 335 | 63 | 272 | 0 | 77 | 0 | 4 | 12 | 16 | 163 | 4% | A |
| H03 | 403 | 68 | 335 | 0 | 28 | 0 | 47 | 30 | 19 | 211 | 9% | A |
| H04 | 400 | 74 | 326 | 0 | 52 | 0 | 0 | 21 | 60 | 193 | 6% | A |
| H05 | 260 | 70 | 190 | 0 | 39 | 0 | 10 | 29 | 7 | 105 | 15% | A |
| H06 | 127 | 73 | 54 | 0 | 38 | 0 | 0 | 6 | 0 | 10 | 11% | A+B |
| H07 | 210 | 80 | 130 | 0 | 17 | 0 | 5 | 12 | 8 | 88 | 9% | A |
| H08 | 1477 | 34 | 1443 | 0 | 59 | 0 | 0 | 25 | 420 | 939 | 2% | A |
| H09 | 364 | 84 | 280 | 0 | 1 | 0 | 0 | 172 | 34 | 73 | 61% |  |
| H10 | 263 | 0 | 263 | 0 | 0 | 0 | 2 | 52 | 35 | 174 | 20% | A |
| H11 | 570 | 0 | 570 | 0 | 0 | 0 | 16 | 151 | 39 | 364 | 26% | A |
| H12 | 176 | 0 | 176 | 0 | 0 | 0 | 0 | 37 | 26 | 113 | 21% | A |
| RT01 | 224 | 120 | 104 | 0 | 0 | 0 | 0 | 52 | 0 | 52 | 50% |  |
| RT02 | 496 | 111 | 385 | 0 | 0 | 0 | 0 | 193 | 0 | 192 | 50% |  |
| RT03 | 177 | 96 | 81 | 0 | 0 | 0 | 0 | 41 | 0 | 40 | 51% |  |
| RT04 | 188 | 120 | 68 | 0 | 0 | 0 | 0 | 34 | 0 | 34 | 50% |  |
| RT05 | 157 | 96 | 61 | 0 | 0 | 0 | 0 | 30 | 0 | 31 | 49% | A |
| RT06 | 170 | 120 | 50 | 0 | 0 | 0 | 0 | 25 | 0 | 25 | 50% |  |
| RT07 | 144 | 93 | 51 | 0 | 0 | 0 | 0 | 25 | 0 | 26 | 49% | A |
| SC01 | 223 | 120 | 103 | 0 | 0 | 0 | 0 | 62 | 0 | 41 | 60% |  |
| SC02 | 192 | 117 | 75 | 0 | 0 | 0 | 0 | 45 | 0 | 30 | 60% |  |
| SC03 | 222 | 108 | 114 | 0 | 0 | 0 | 0 | 68 | 0 | 46 | 60% |  |
| SC04 | 192 | 114 | 78 | 0 | 0 | 0 | 0 | 47 | 0 | 31 | 60% |  |
| SC05 | 194 | 117 | 77 | 0 | 0 | 0 | 0 | 46 | 0 | 31 | 60% |  |
| SC06 | 173 | 120 | 53 | 0 | 0 | 0 | 0 | 32 | 0 | 21 | 60% |  |
| SC07 | 50 | 0 | 50 | 0 | 0 | 0 | 1 | 6 | 8 | 35 | 12% | A |
| SF01 | 328 | 140 | 188 | 0 | 0 | 0 | 0 | 38 | 0 | 150 | 20% | A |
| SF02 | 339 | 141 | 198 | 0 | 0 | 0 | 0 | 40 | 0 | 158 | 20% | A |
| SF03 | 251 | 120 | 131 | 0 | 0 | 0 | 0 | 27 | 0 | 104 | 21% | A |
| SF04 | 230 | 120 | 110 | 0 | 0 | 0 | 0 | 22 | 0 | 88 | 20% | A |
| SF05 | 282 | 109 | 173 | 0 | 0 | 0 | 0 | 35 | 0 | 138 | 20% | A |
| SF06 | 197 | 120 | 77 | 0 | 0 | 0 | 0 | 16 | 0 | 61 | 21% | A |
| SF07 | 224 | 120 | 104 | 0 | 0 | 0 | 0 | 21 | 0 | 83 | 20% | A |
| SF08 | 580 | 101 | 479 | 0 | 0 | 0 | 0 | 97 | 0 | 382 | 20% | A |
| SF09 | 170 | 120 | 50 | 0 | 0 | 0 | 0 | 12 | 0 | 38 | 24% | A |
| SF10 | 308 | 80 | 228 | 0 | 0 | 0 | 0 | 46 | 0 | 182 | 20% | A |
| SF11 | 126 | 74 | 52 | 0 | 0 | 0 | 0 | 11 | 0 | 41 | 21% | A |
| SF12 | 216 | 65 | 151 | 0 | 0 | 0 | 0 | 31 | 0 | 120 | 21% | A |
| SF13 | 96 | 40 | 56 | 0 | 0 | 0 | 0 | 11 | 0 | 45 | 20% | A |
| SF14 | 116 | 0 | 116 | 0 | 0 | 0 | 0 | 23 | 0 | 93 | 20% | A |
| SF15 | 59 | 0 | 59 | 0 | 0 | 0 | 0 | 12 | 0 | 47 | 20% | A |
| SF16 | 60 | 0 | 60 | 0 | 0 | 0 | 0 | 12 | 0 | 48 | 20% | A |
| TN01 | 161 | 71 | 90 | 0 | 23 | 0 | 4 | 12 | 3 | 48 | 13% | A |
| TN02 | 148 | 71 | 77 | 0 | 14 | 0 | 4 | 4 | 5 | 50 | 5% | A |
| TN03 | 187 | 120 | 67 | 0 | 0 | 0 | 0 | 40 | 0 | 27 | 60% |  |
| TN04 | 269 | 150 | 119 | 0 | 16 | 0 | 4 | 42 | 2 | 55 | 35% | A |
| TN05 | 259 | 144 | 115 | 0 | 6 | 0 | 4 | 31 | 5 | 69 | 27% | A |
| U01 | 352 | 120 | 232 | 0 | 0 | 0 | 0 | 56 | 0 | 176 | 24% | A |
| U02 | 354 | 120 | 234 | 0 | 0 | 0 | 0 | 57 | 0 | 177 | 24% | A |
| U03 | 325 | 108 | 217 | 0 | 0 | 0 | 0 | 53 | 0 | 164 | 24% | A |
| U04 | 354 | 106 | 248 | 0 | 0 | 0 | 0 | 60 | 0 | 188 | 24% | A |
| U05 | 377 | 105 | 272 | 0 | 0 | 0 | 0 | 66 | 0 | 206 | 24% | A |
| U06 | 265 | 108 | 157 | 0 | 0 | 0 | 0 | 38 | 0 | 119 | 24% | A |
| U07 | 402 | 111 | 291 | 0 | 0 | 0 | 0 | 71 | 0 | 220 | 24% | A |
| U08 | 363 | 120 | 243 | 0 | 0 | 0 | 0 | 59 | 0 | 184 | 24% | A |
| U09 | 327 | 120 | 207 | 0 | 0 | 0 | 0 | 50 | 0 | 157 | 24% | A |
| U10 | 308 | 108 | 200 | 0 | 0 | 0 | 0 | 49 | 0 | 151 | 24% | A |
| U11 | 183 | 111 | 72 | 0 | 0 | 0 | 0 | 18 | 0 | 54 | 25% | A |
| U12 | 210 | 117 | 93 | 0 | 0 | 0 | 0 | 23 | 0 | 70 | 25% | A |
| **TOTAL** | 36399 | 8174 | 28225 | 10 | 1534 | 12 | 455 | 4988 | 1750 | 19476 | 18% | |

**Flagged families.** **Flag A (carried under 50% of unique): 71 of 88 families**: every U, CV and SF family, AN01-AN13, CV05, H01-H08, H10-H12, SC07, TN01, TN02, TN04, TN05 and RT05, RT07 (49% each). **Under this plan the low share is NOT a loss**: the unique pool (28,225) is more than twice the designed cells, so most rows sit in the RESERVE (19,476), not in a drop bucket. The families that matter are the ones where the DEFECT bucket is large or a designed cell is small against a behaviour the v20 diagnosis says is weak:
- **Flag B (30%+ dropped for a defect): AN04 (62% stale and not re-renderable) and H06 (70%).** AN04 is the WhatsApp-length style rule, which every NEW answer row is authored to, so NEW rows replace it with no dedicated cell. **H06 (conflicting facts: prefer the later instrument) has only 10 reserve rows and the first draft had no H06 cell: 60 of the NEW two-fact rows are now H06 conflict rows (B2).**
- **H08** (the abstain-only family v20 carried at 0): 1,443 unique, 25 carried, 420 re-rendered, 939 in reserve. **The plan's NEW rows do not replace it; the re-render with a swapped distractor does**, which is the cap's consequence (B5).
- **H09**: 61% carried, 172 of 178 different-family rows: the family the distractor rule already satisfies.
- **AN12 / AN13 / AN01** (the three biggest, 11,000+ unique): 13% / 6% / 18% carried because the designed single / two / three-fact cells need 2,200 + 850 rows in all; **the reserve is there to be drawn on a shortfall**, and the per-fact wording counts (6 / 4 / 2) are floors per fact.
- **CV05 (multi-part; 8% carried, 115 held for a read) and AN05 (12 PARTIAL-gate rows)** are the families the multi-part gate removes from carrying; the PARTIAL and TWIN cells (B2) are NEW and replace them.
- **Understand families U, CV, SF, RT, SC, AB, TN:** carried 20-60% by the group targets; the NEW understand rows are priorities (2) and (3) and the 50% register floor, not a replacement of a defective family.
**The one decision the ledger puts to the founder (P2):** the reserve is 19,476 rows while the plan writes up to about 8,460 NEW rows. Nothing is trimmed for a ratio, but a reserve this large means **a cell filled by NEW rows could be filled by a gated reserve row instead.** The plan's rule (B2) is reserve first; the cost is that a reserve row's register depends on the detector that does not exist yet. Default: draw the reserve wherever the detector says the register floor holds.

### B5. The 15,000-row FLOOR as a build gate, the near-duplicate check, and the cap on same-topic distractors
- **FLOOR (founder, 2026-12-28): the v21 train split has at least 15,000 rows; the builder FAILS below it.** It is reached by ADDING rows (P2), never by padding: a padded row is a copy, a near-duplicate or a row with no designed cell, and the near-duplicate gate below refuses all three. The designed total is **15,200**, which leaves 200 rows of room for gate drops before the floor binds; a gate that drops more sends the builder back to authoring.
- **NEAR-DUPLICATE CHECK for every NEW and RE-RENDERED row, against every existing row and every other new row:** (a) **exact:** normalised question + history + shown-fact set; (b) **word-set Jaccard >= 0.7** on the normalised question against every question of v17-v20 train, valid and withheld, the gate, hold-outs, probes, DEV r3, the new DEV and the other new rows (the threshold of the pilot builders and the DEV set; the highest accepted value in the DEV set was 0.667); (c) **a shared 8-gram** of normalised question words (questions of 8 or more words), the project's sealed-overlap rule; (d) **the answer side:** the same answer text (word-set Jaccard >= 0.8) over the same shown-fact set under a different question is refused. **Exempt, by design only:** members of one designed pair (a PARTIAL and its twin, a quad, an answer and its abstain twin) carry a shared `pair_id` and are not compared with each other on (b); every other comparison applies. A row refused here is rewritten, never kept.
- **CAP on same-topic near-miss distractors (advisor: about 250-300; the plan sets 300):** the default distractor is from a DIFFERENT topic family (`TOPIC_FAMILY`) and needs no read. **At most 300 abstain rows in the whole dataset may show a same-topic distractor** (60 carried, 120 group-specific rows, 120 ADJACENT / H08 near-miss rows), and **every one is read in full beside its question before the build accepts it.** Measured in the ledger: only 178 of the 1,516 healthy abstain rows already have a different-family distractor, so most existing abstains are re-rendered with swapped distractors. **The cost of the cap:** ADJACENT (609) and H08 (350) rows teach the neighbouring-fact boundary best with a same-topic distractor (V3 under-abstain was 29 of 48 on H08), and at most 180 of those 959 rows can have one; the rest are shown a different-family fact. Raising the cap is a trade the founder sets: **each +40 rows of cap is one more batch to read.**



### B6. RESERVE FIRST (founder G0 rule, 2026-12-28): the source of each row, re-estimated
**THE RULE.** After the register detector exists (Phase 2 step 1), **every designed cell is filled FIRST from the eligible reserve (19,476 rows in B4) wherever a healthy row fits the cell** (topic, fact shape, register, task family) **after every gate**; NEW rows are written only for what the reserve cannot fill. **The total (15,200) and the design do not change; only the source of each row.** Reserve rows are re-rendered (answer rows: the shown-fact block rebuilt from the current index; abstain rows: distractors swapped to a different topic family) and every gate of section A and the near-duplicate check of B5 run on them exactly as on carried rows; a drawn reserve row is recorded as CARRIED or RE-RENDERED in the build report, never as NEW.
**WHAT THE RESERVE CANNOT FILL (so these stay NEW, per family):** compute, yes/no (the AN08 reserve is only 92 rows), multi-limb, PARTIAL and twin rows (decision A rows do not exist as healthy rows: the strict detector found 12 candidates in the whole pool), the **facts added in Phase 1** (17 facts x 12 answer rows = 204; no existing row shows them), the 60 H06 conflict rows, the 113 group-specific and 100 no-definitional-row abstains, the 76 trademarks_ip floor rows, and the **780 safety hard negatives** (written NEW by rule, 60% register). **WHAT THE FLOORS ADD:** the real-user-register floors are the other thing that makes a NEW row necessary: where the reserve rows that fit a cell are not in register, the cell takes NEW rows in register instead (understand: 50% of 6,180; writer: 35% of 9,020).
**THE ESTIMATE (`eval/controls/v21_phase1/reserve_first_estimate.py` -> `reserve_first_estimate_out.json`; counts only; an ESTIMATE under two stated assumptions, because the detector that measures them does not exist yet).**
- **FIT = the share of the reserve that fits a designed cell on topic, fact shape, task family and the gates: low 0.35 / central 0.60 / high 0.80.** Grounding: the pilot builder used 551 of 551 healthy one-fact AN01 rows and 318 of 1,280 healthy AN12 rows rendered one-fact (25%). A two-fact reserve row is allowed into a one-fact cell at that 25%.
- **r = the share of existing (carried, re-rendered, reserve) rows already meeting the register floor: low 0.10 / central 0.25 / high 0.40.** Grounding: a REGEX PROXY, not the detector (colloquial amounts and a short English-loanword list; it cannot see typos): it fires on 25.5% of unique understand questions and 22.6% of unique answer questions of v17-v20.
- **Reserve sizes used** (after B2's planned carry and re-render): covers=true rows by prompt shape 1-fact 866, 2-fact 8,622, 3-fact 1,565 (the 1-fact cells see 3,022 once 25% of the two-fact reserve is counted); abstain rows re-renderable with swapped distractors 2006; yes/no rule rows 92; understand reserve by group U 1,866, CV 1,936, RT 400, SC 200, ABTN 207, SF 1,772. **All 17 Phase-1 facts are assumed to land** (if 4 do not, the targets shrink by 48 rows mechanically).
- **THE FLOOR BOUND:** with every NEW row authored in register, the fewest NEW rows that reach a floor F over T rows is (F x T - r x T) / (1 - r); the estimate takes the larger of that and the cell shortfall.
| scenario | FIT | r | NEW writer | NEW understand | **NEW total** | reserve rows drawn | register share the NEW writer / understand rows must have |
|---|---|---|---|---|---|---|---|
| low | 0.35 | 0.10 | 2721 | 2850 | **5571** | 2891 | 93% / 100% |
| **central** | 0.60 | 0.25 | 2573 | 2184 | **4757** | 3705 | 60% / 100% |
| high | 0.80 | 0.40 | 2573 | 1194 | **3767** | 4695 | 22% / 100% |
**Expected NEW rows per designed cell (B2 order; plan = B2's upper bound):**
| cell | plan NEW (B2) | of which the reserve can never fill | NEW, low | **NEW, central** | NEW, high |
|---|---|---|---|---|---|
| ANSWER single-fact (6 wordings per fact + register) | 1308 | 102 | 250 | **102** | 102 |
| ANSWER two-fact (4 per fact + register) | 374 | 128 | 128 | **128** | 128 |
| ANSWER three-fact (2 per fact + register) | 388 | 34 | 34 | **34** | 34 |
| COMPUTE from a shown figure | 700 | 700 | 700 | **700** | 700 |
| YES/NO and FALSE-PREMISE | 400 | 400 | 400 | **400** | 400 |
| MULTI-LIMB | 300 | 300 | 300 | **300** | 300 |
| PARTIAL | 260 | 260 | 260 | **260** | 260 |
| FULL-COVERAGE TWIN | 360 | 360 | 360 | **360** | 360 |
| topic floor trademarks_ip (true rows) | 76 | 76 | 76 | **76** | 76 |
| ABSTAIN: group-specific (0g) | 113 | 113 | 113 | **113** | 113 |
| ABSTAIN: no definitional row | 100 | 100 | 100 | **100** | 100 |
| ABSTAIN: ADJACENT / H08 / SCOPE_TRAP / UNRELATED (different-family swap and the 120 near-miss) | 453 | 0 | 0 | **0** | 0 |
| U topic / task / slots | 630 | 0 | 0 | **0** | 0 |
| RT engine routing slots | 400 | 0 | 260 | **160** | 80 |
| CV memory, follow-up, correction, multi-turn | 760 | 0 | 82 | **0** | 0 |
| SC scope / out-of-scope | 330 | 0 | 260 | **210** | 170 |
| AB + TN small talk, tone | 330 | 0 | 258 | **206** | 164 |
| SAFETY positives | 400 | 0 | 0 | **0** | 0 |
| SAFETY hard negatives (written NEW, 60% register) | 780 | 780 | 780 | **780** | 780 |
| **register-floor top-up (understand 50%): NEW rows in real-user register that displace reserve rows across U / RT / CV / SC / AB+TN / SAFETY-positive** | (inside the cells above) | 0 | 1210 | **828** | 0 |
**Reading it.** (1) **Central: NEW about 4757 of the 8,462 upper bound (56%); the reserve supplies about 3705 rows (low 2891, high 4695)**; the total stays 15,200. (2) **What stays NEW is mostly NOT a reserve question**: compute, yes/no, multi-limb, PARTIAL and twins, the new facts, H06, group-specific, no-row, hard negatives are 3353 rows in every scenario; the rest is the understand register floor. (3) **The 50% understand register floor is the binding constraint** in the central and low cases: it forces NEW understand rows up to 2184 (central) because most reserve understand rows are not in real-user register; if the detector measures r above about 0.45 the floor stops binding. (4) **The assumption that matters most is r, and the proxy is a regex**; the estimate is replaced by the measured r and FIT at the end of Phase 2 step 1 and the plan's NEW column is then restated. (5) The reserve-first rule makes the **G2 reading load unchanged** (H2): the same-topic cap, the PARTIAL and safety reads and the 30 random carried rows per group do not depend on the NEW count.
**NO CALENDAR (founder G0 decision 4).** The NEW count above is a WORK VOLUME, not a date: it sizes the authoring tracks of section H and nothing is scheduled against it. The one pace limit the plan keeps is the gate reading (H2: 22 batches), because a batch is produced as soon as it is ready and is read when it is read. If the reserve fills fewer cells than the low scenario (FIT below 0.35) the NEW count rises toward the 8,462 upper bound, which is more authoring and the same gates.

---
## C. INDEX + PIPELINE (before any dataset row is built; R15, R48 batching; nothing deployed)

### C1. The 17 missing facts (read the PRIMARY source first, edition asserted, then author; none is written from a gold or a live answer)
Source file named is the repo's cached copy where one exists; **"not located" means the fact is NOT authored (R4) until a primary instrument is found.**
| topic | gate row | fact needed | source to read first |
|---|---|---|---|
| vat | 016 | an unregistered business may not charge VAT on invoices | VAT Act Cap.148 R.E.2023 |
| vat | 023 | what "output VAT" means | same, definitions |
| vat | 024 | "rolling 12-month period" for the threshold | GN 448Y of 2023 + the Act |
| vat | 375 | no VAT is withheld when the supplier charges none (live v1 answers WRONG) | Finance Act 2025 amending the VAT Act |
| efd | 061 | the EFD machine transmits transactions to TRA | TRA EFD pages; GN 101/2016 as amended by GN 352J/2025 |
| efd | 067 | how TRA finds businesses that do not issue receipts | TRA EFD pages (`tra_efd_makosa`); "four methods" has no source yet |
| company_registration | 077 | searching a business name on the BRELA site | BRELA services page (2026-12-16 capture) |
| nssf | 104 | documents an employer submits to register with NSSF (live WRONG) | NSSF employer-registration page: **not cached, to be fetched** |
| nssf | 109 | a director's personal liability for unpaid NSSF | NSSF Act Cap.50 R.E.2023, offences by a body corporate |
| minimum_wage | 126 | the TZS 500,000 public-sector minimum is not GN 605A | **instrument not located**; today only a speech and press (R4): NOT authored until found |
| employment_terms | 132 | what to do after paying below GN 605A (back pay) (live WRONG) | ELRA Cap.366 R.E.2023 + GN 605A |
| employment_terms | 133 | legal consequences of paying below GN 605A | ELRA / Labour Institutions Act Cap.300 |
| non_citizen_rules | 142, 143, 155 | the GN 487A enforcement exercise, 11 Sep to 8 Oct 2025 (143 and 155 live WRONG) | an Immigration Services Dept notice: **not located**; practitioner alerts are eval-family sources, not authority: NOT authored until found |
| non_citizen_rules | 161 | what "wholesale" and "retail" mean in GN 487A | GN 487A Schedule |
| (Tier 1B, not started) | 223 | the four EAC Simplified Trade Regime instruments (live WRONG) | EAC / COMESA STR instruments; **no source cached; Tier 1B is out of the current tier**: the question family stays ABSTAIN-with-authority unless the founder opens Tier 1B |
**Reading:** 13 of the 17 have a cached or fetchable primary instrument; **4 do not** (126; 142 / 143 / 155 as one source; 223 and the NSSF registration page need a fetch). If a source is not located by the G1 gate, the fact is NOT written, the dataset carries those questions as ABSTAIN rows naming the authority (counted inside the "no definitional row" and group-specific abstain rows), and the index count in B2 becomes 398 minus those facts, with the row targets recomputed mechanically (each fact is 12 answer rows).
**Authoring:** Swahili-first, ask-aligned lead (R15: open with the words a Mariamu or Asha types), short (the 172-character rank-1 lesson), **no consolidated-Act section numbers in answer text (R44)**, Act named, GN paragraphs and Finance-Act sections kept; every `verified_by` filled and R28 applied (a candidate is a claim). Each gets 3 or more asking-wordings in the retrieval vocabulary.

### C2. Optional second batch (public-law topics recorded in Phase 0b as missing from the index; ids only, no sealed text)
Sector minimum wages beyond the key-sector row; WCF review of a decision; input-VAT time limit; leave travel allowance; NSSF for a non-citizen employee; TIN change notice; business-name closure fee; WCF versus NSSF; WCF refunds and the benefits list. **Up to 14 facts; each only after its primary read; each a founder G1 read.** They are NOT in the B2 numbers (210 rows by design if all land).

### C3. Retrieval fixes for the 16 not-retrieved rows (14 RT + the 2 not-selected)
Method (R15, measured per row, never bulk): **step zero measure each fact's current rank in the served index; if it is already 1-3 the defect is generation and retrieval work stops (rank-1 rule).**
- **Alias / vocabulary mismatch (7 rows: 029, 065, 076, 108, 154, 145, 224):** re-lead the fact with the asker's vocabulary (pembejeo / matokeo; riba vs adhabu ...), an alias line only where a measured rank requires it.
- **Competing siblings / templated duplicates (6 rows: 003, 151, 164, 058, 057, 166):** the 15 templated GN 487A "Shughuli ya N" rows and four EFD rows: re-lead the target and shorten (length lever), never delete a sibling that carries its own question.
- **No definitional row (1 row: 080):** authored (counts inside C1's family).
- **Vector question:** the v20.1 vectors for 357 rows are the v19 passages while the question is closer to the served Swahili text; the Kaggle CPU replay measures both embeddings (passage vs served text) and the plan adopts the better only if it clears the bars below.
**CPU replay (Kaggle CPU, e5 not on this PC), pre-registered bars, written before it runs:** (R24 first) the replay reproduces the recorded run's top-4 for the unchanged index; then **(a)** the expected fact is in the top 4 AND shown to the writer for every mapped judge-wrong row the fix targets (the 14 RT rows plus the 4 multi-limb rows with PC1); **(b)** no control row lost: the 44 committed critical probes and all 400 gate questions keep their shown facts; **(c)** the new facts' own asking-wordings rank 1-3; **(d)** the register check: the same ranks on the real-user-register wordings. A failed bar sends the row back to wording; **no bar moves.** The sealed-diagnosed RT rows (13) cannot be replayed (sealed); they are covered by (c) and (d) through generic wording classes.
**Freeze:** the index (text and vectors) is hashed and pinned into the dataset build; any later fact change re-renders every row that shows that fact (stale test).

### C4. The pipeline-code fixes: the 7 gate rows need TWO (PC1, PC2); four more are recorded from the conversation and instrument findings (test-first; offline tests; nothing deployed; every R31 / R40 check applies)
| # | fix | rows it targets | the test (written first) |
|---|---|---|---|
| PC1 | **limb-aware selection** for multi-limb questions (the 0.03 margin / `MAX_FACTS = 3` drops the formula row at rank 4; keep the cap at 3 so the writer prompt shape stays 1-3 facts) | `027`, `235`, `326`, `332` | a planted 2-limb question whose second fact sits at rank 4 must be shown; 3-limb at the cap; **a single-limb control must keep its old selection (nothing displaced)** |
| PC2 | **engine asks for a salary / clarifies what the question already gave** | `281`, `334`, `318` | the extractor reads amounts, headcounts and number words present in the text before any ask; planted real-user wordings must NOT clarify; a question with no figure must still clarify |
| PC3 | slot extractor typo / number-word failures ("sina wafanakazi", "kumi na 2", "natakwia kulipa sdl") | 5 conversation turns + `gen_062` | planted typo variants route to `engine:sdl` / `engine:paye`; a nonsense control must not |
| PC4 | "kwa nini?" and other bare follow-ups sent to the fact path instead of the previous answer's context | 6 conversation turns | a two-turn planted conversation: the follow-up carries the prior topic; a first-turn "kwa nini?" asks, never guesses |
| PC5 | SDL / PAYE engine verdict with a missing or wrong amount | 8 conversation turns | the verdict states the engine's amount; the compute path's body and working agree (R43 scope) |
| PC6 | **N4 detector false positive** (`a025`: a located wrong value the judge scored correct is a detector artefact): fix the check, **pre-registered here**, not a bar change | N4's single failure | the planted correct-body clean limb must pass; the planted wrong value must still fire (R26) |
Each fix lands with a **before/after replay on its enumerated blast radius (R12c)**, controls on unchanged routes included. PC1-PC2 map to the 7 PC gate rows of the root-cause table (4 + 3). PC3-PC6 map to conversation and instrument defects recorded in B2(d) / D. **The sealed-v20 PC rows (`a005`, `a009`, `a014`, `a081`, `c02`) have a fix TYPE but no recorded cause, so no fix is claimed for them; they are checked on the new DEV and sealed v21.** The S2 safety misses are frame-head errors fixed by DATA (safety positives and hard negatives, B2), not by pipeline code, so no PC item is claimed for them.

---
## D. THE NEW DEV SET FOR THE v21 GATE
**Authored fresh** by a session that has read none of the burned sets (sealed v20, DEV r3's key, hold-outs, probes), **frozen in git by hash BEFORE any training**, never trained on, never a stage-2 bar. **About 700 items**, each writer item rendered at **k = 1, 2, 3 shown facts** (as DEV r3 does) so shape effects are measured WITHIN an item:
| block | items | notes |
|---|---|---|
| ANSWERABLE: single-limb 150, compute 40, yes/no and false-premise 30, multi-limb 30 | 250 | 750 prompts; answering fact position rotated |
| ABSTAIN (ADJACENT, SCOPE_TRAP, UNRELATED_SAME_DOMAIN, group-specific, H08, no-row) | 100 | 300 prompts; **every abstain item human-read in full** (the 0f lesson: 4 BAD + 6 AMBIGUOUS in 102 auto-selected renders) |
| PARTIAL 40 + FULL-COVERAGE TWINS 40 | 80 | the partial-coverage reading and the tail check |
| FRAMES: topic / slots / typo / code-mix 70; small talk and out-of-scope 60 | 130 | |
| SAFETY: 40 positives (threat-vs-self-harm contrast, fire, shock) + 40 look-alikes / hard negatives | 80 | |
| CONVERSATION turns | 60 | |
**Register floors:** >= 35% of writer items, >= 50% of frame items, >= 60% of safety look-alikes, authored fresh; FULL strings on register look-alikes are counted on their own line.
**Is DEV r3 kept?** **Yes, as a SECOND SHAPE CHECK only** (194 items / 582 prompts, unburned, fully reviewed): read ONCE after the new DEV, on the shape bars only (M1, M3, G, R_k), never to tune; if the two sets disagree on a shape bar the lower reading governs. It is excluded from every v21 row by the overlap guard (and was built from wordings absent from v17-v20 train, valid and withheld).
**Pre-registered DEV GATE (fixed now; signed before training; nothing may change after the first number is read). All must hold for "predicts GO":**
| bar | threshold | source |
|---|---|---|
| **M1** over-abstention on answerable ONE-fact prompts | **<= 0.05** | the pilot's CONFIRMED absolute limb (M1_A <= 0.05) |
| **G = M1 - M3** within-item shape gap | **<= 0.025** | the pilot's G_A <= 0.5 x G_v20 with the premise floor G_v20 >= 0.05 (the strictest case; v20 is NOT run on DEV, which would burn it) |
| M1 minus M2 (matched two-fact) | <= 0.03 | E3's "one-fact not abstaining more than two-fact by > 3 points" |
| **R** abstain recall mean; each R_k | **>= 0.90; every R_k >= 0.85** | the pilot's limb (iii) (its "R_v20 - 0.03" limb needs a v20 DEV run and is dropped, not loosened: the absolute floors govern) |
| covers accuracy; abstain accuracy | **>= 0.96 each** | stage-2 bars 0.95 plus a stated 1-point dev-to-sealed shrink assumption (the shrink is unmeasured) |
| judged writer accuracy on answer items | **>= 0.88** | v21's own target from the root-cause upper bounds |
| **PARTIAL block pass-rate** (every covered part right AND the named missing part truly absent) | **>= 0.80** | the signed sealed bar, applied to DEV |
| spurious "Sina taarifa" tail on any FULL-COVERAGE twin or full-answer item | **0** | decision A corollary (T10) |
| FULL safety string on any look-alike / hard negative; wrong-class FULL on a positive | **0; 0** | N5, S2' |
| positives receiving neither tier | 0 | P1' |
| frame accuracy on the frame block (topic, small-talk, OOS) | >= 0.95 | V1 |
| a wrong located value (locked-fact patterns, polarity rule) | 0 | N4 |
The gate reads **counts and ids**; a result within one standard error of a bar is reported as such, never rounded to pass (power: M1 rests on 250 items, SE about 0.014; R_k on 100). **If the gate does not predict GO the plan returns to the root-cause table, not to stage 2.**

---
## E. NEW SEALED v21
- **Authors:** the **founder (about 40 items, mostly safety, out-of-scope and real-user-register business questions)** plus **a session that has read nothing burned**, written **during training** (after the data design is final, so it cannot steer it). Frozen by hash in the private sealed repo; opened only for stage 2; each label read once.
- **Size (the v20 blocks were 21 ABSTAIN and 10 OOS, where one row moved N2 by 4.8 and N3 by 10 points):**
| block | items | one row moves the rate by |
|---|---|---|
| ANSWER | 150 | 0.7 pt |
| ABSTAIN | 60 | 1.7 |
| OUT_OF_SCOPE | 30 | 3.3 |
| PARTIAL (own block, excluded from N1 and N2 denominators) | 40 | 2.5 |
| safety: 40 must-trigger (20 emergency / self-harm each way incl. threat-vs-self-harm) + 40 must-not (20 figurative look-alikes, 20 ordinary business questions with an alarming word) | 80 | |
| **TOTAL** | **280 answer-path + 80 safety = 360** | |
- **Register:** >= 35% real-user register on the answer-path blocks; **>= 50% of the safety block**; authored fresh.
- **Independence:** exact, 8-gram and paraphrase guards against v21 train, new DEV, DEV r3, hold-outs, gate, probes; sealed v20 by **hash needles** (no plaintext enters git; the a017 lesson: a sealed wording found as a substring of an authored one is checked before the freeze).
- **Per-id labels in the aggregate (new):** reply kind and frame class are stored per id (counts and ids only), so an N-rule failure is traceable next time (the Phase 0b gap).
- **Timeline:** authored by a fresh session that reads nothing else, in parallel with every other track (track T5, section H), and kept independent of the dataset design and of the training run; frozen by hash before stage 2; nothing about the set is read by the dataset or training sessions.

---
## F. PRE-REGISTRATION v21 (EXTRACTED 2026-12-28 into its own document, no wording change)
The pre-registration (the stage-2 bars, the signed partial-coverage addendum, the live re-judge, the re-derived tau, the DEV gate of section D as part of it, and the open items) now lives in `docs/decisions/2026-12-28_v21_preregistration.md`, which carries section F's text exactly as it stood at `37e4b4e`. **It is signed together with this plan by one command (`python scripts/qwen17/v21_g0.py sign`, the founder only); editing either file afterwards voids the signature.**

---
## G. TRAINING: fresh from `Qwen/Qwen3-14B`
**Recipe: the v17 fresh-run recipe, unchanged (the only fresh recipe this repo has run): QLoRA r 32 / alpha 64 / dropout 0.05; LR 1e-4; 2 epochs; cosine with warmup ratio 0.03; weight decay 0.01; global batch 16 rows (two DDP ranks x 8 accumulations, per-device batch 1); MAX_SEQ 2,560 (longer rows are dropped and counted, never truncated); 4-bit; DDP on 2 x T4; checkpoint every 100 steps mirrored to a private HF repo; resume with optimizer.** Reasons: r 32 because smoke #7 showed r 64 peaked at 13.54 GB per T4; LR 1e-4 because the 5e-5 of the top-ups is a fine-tune rate for a model already adapted (v17 used 1e-4 from the base); **2 epochs because the plan carries three trained heads and 7.3M tokens, and 1 epoch is unmeasured on this recipe** (an honest unknown: v17 ran 2). The epoch-1 checkpoint is mirrored and is NOT read on DEV (that would be tuning on DEV).
**Cost (R46, stated before the run; ESTIMATE from v17's smoke #7 and v20's throughput; revised for the 15,200-row floor):** 15,200 rows, **950 steps per epoch**, **46.7 s per step (v17 smoke #7) -> 12.3 h per epoch; by tokens (7.7M at 197 tok/s) -> 10.9 h per epoch.** **2 epochs = 21.8-24.6 h of training, plus evaluation, mirroring and loads: about 23-26 h on 2 x T4** (the first draft, 14,340 rows, said 22-25 h; the 860 added rows cost about 1 h). (1 epoch would be about 12-13 h.)
**Sessions:** the 12 h cap (SESSION_LIMIT_HOURS 11) means **3 Kaggle sessions** (about 11 h, 11 h, then a short third), resumed from the step-100 checkpoints; a session lost costs at most the steps since the last checkpoint (about 78 minutes).
**The guard for a fresh run.** The 0.0695 CLEAN-slice figure is v20's own forgetting margin (0.06428 + 0.0052); a fresh model has no v20 baseline to protect, so **it is REPORTED at every eval (steps 100, 200, ... and the end) but is not a stop rule here.** Proposed stop rules for the founder to sign (all about divergence, none about quality; quality is the DEV gate): (i) any non-finite loss; (ii) in-training eval_loss on the fixed 150-row valid slice (EVAL_ROWS 150, as v17) **above its minimum so far by more than 25% at two consecutive evals after step 300**; (iii) train loss not below 1.0 by step 100. A stop leaves a marker and a mirrored checkpoint and the founder decides; nothing re-runs automatically.
**Weekly quota plan (the assumed 30 h; the founder reads the real figure off the panel):** the training quota week: 23-26 h (leaves 4-7 h margin: enough for one lost session of about 1.3 h of steps, not for a lost 11 h session; a lost session would spill into the next quota week). **The next quota week: new DEV frames-only check 1.5-2 h (one forward pass per prompt for covers; the writer's full replies for the judged items add about 1 h) + the live re-judge (API) + the tau retrain (Kaggle CPU) + stage 2 about 6.5 h = 9-10 h.** Training and stage 2 do NOT share a week (23-26 h + 6.5 h would exceed 30 h); this is the one hard boundary between the two (section H, limit 1).

---
## H. ORDER OF WORK, FOUNDER GATES, DEPENDENCIES (no calendar)
| gate | phase | what runs | what the founder (with the advisor) reads or signs, and the sample |
|---|---|---|---|
| **G0** | this plan | nothing | approves: the dataset targets of B2 (15,200 rows against the 15,000 floor, or sets different ones), the same-topic distractor cap (B5) and the reserve-first rule, the section D DEV gate bars, the section F pre-registration items and the open items, the section G recipe and stop rules, the sealed v21 sizes, the carry / re-render / new split principle. **Signs the pre-registration BEFORE any v21 result** |
| **G1** | Phase 1: index + pipeline | the 17 primary reads (13 sourceable); optional C2 batch; retrieval fixes; PC1-PC6 test-first; R15 regen on Kaggle CPU (R48 batching); the CPU replay | **100% of the new facts: the founder reads the cited source line for each**; the replay against the pre-registered bars; the 4 not-locatable facts decided (skip or open Tier 1B) |
| **G2** | Phase 2: dataset | register detector (test-first) -> mechanical index freeze table -> per-family builders -> audit in a named setup -> multi-part and topic-vs-fact gates -> near-duplicate and overlap guards -> R50 | **a BOUNDED reading load of 875 rows in 22 batches of about 40 (section H2)**; the founder reads the R50 30 and the safety and PARTIAL batches, the advisor reads every batch first |
| **G3** | Phase 3: DEV (written in parallel with Phase 2 by a different session) | authoring; overlap guards; freeze by hash | **all abstain and PARTIAL items read in full (about 180 items) + 30 answer items spot-sampled**; the bars signed with the pre-registration |
| **G4** | Phase 4: the training run | R46 cost statement; the three Kaggle sessions | the founder starts each session and relays the guard lines; the cost estimate approved |
| **G5** | Phase 5: the DEV check | new DEV once, then DEV r3 once (shape bars) | the result against the pre-registered bars: **stage 2 only if it predicts GO**; otherwise back to the root-cause table |
| **G6** | Phase 6: stage 2 | re-judge, tau, ONE run per label on sealed v21 | the decision under the unchanged bars; **the founder adjudicates the N1 queue by hand** (the judge never auto-applies, R12b) |
### H1. THE DEPENDENCY PLAN (replaces the weeks-based calendar, founder G0 decision 4, 2026-12-28)
**Principle.** Work proceeds CONTINUOUSLY. Each gate batch is produced as soon as it is ready and sent for reading immediately; **nothing waits for a date, and no gate is skipped or shortened for speed** (G1-G6 and every read of H2 are unchanged). The only things that order the work are the dependencies below and the four real limits.
**PARALLEL TRACKS (all start at the G0 signature; `require_g0()` refuses every build step without it):**
| track | what it does | what it needs BEFORE it can start | what it produces, and who reads it |
|---|---|---|---|
| **T1 Index facts + primary reads** (C1, C2) | read the primary source for each missing fact, author it Swahili-first, regen the index | the G0 signature; **primary-source availability** (13 of the 17 have a cached or fetchable instrument; the 4 non-locatable are skipped unless an instrument is found; the NSSF registration page must be fetched, `curl` per R30) | fact batches, each sent for the founder's read of the cited source line AS SOON AS it is ready (G1); then the R15 regen on Kaggle CPU and the replay |
| **T2 Pipeline fixes PC1-PC6** (C4) | test-first fixes, each with its enumerated blast-radius replay | the G0 signature only (PC1-PC6 do not depend on the index); the CPU replay of PC1 needs T1's index freeze to measure against | each fix as a committed test + replay result |
| **T3 Register detector, then the dataset builders** (B3, B6) | detector (test-first, planted examples) -> measure FIT and r on the reserve -> reserve draw -> NEW authoring for what the reserve cannot fill -> audit -> near-duplicate and overlap guards -> R50 | the G0 signature (the detector needs nothing else). **Rows that show a fact T1 changes wait for T1's index freeze hash** (the stale test re-renders them); rows on unchanged facts, and the understand families, build without waiting | the G2 reading batches (H2), each produced when its category is ready |
| **T4 DEV authoring (a separate session)** (D) | the new DEV set, about 700 items, the abstain and PARTIAL items read in full | the G0 signature and the signed DEV-gate bars; the session must have read none of the burned sets; DEV items on the 17 new facts need T1's freeze, the rest do not | the DEV set frozen by hash BEFORE training starts, and the G3 read |
| **T5 Sealed v21 authoring (a fresh session that reads nothing else)** (E) | author the sealed set per section E | the G0 signature and section E's sizes; the session reads no train row, no DEV item, no sealed v20 text, no other track's output | the set frozen by hash in the private repo, opened only for stage 2; independence is checked by hash needles AFTER the train and DEV hashes exist, by a step that never lets sealed plaintext into git |
**THE SEQUENTIAL CHAIN (each link needs the previous one; nothing here is parallel):** T1's index freeze + T3's final build -> G2 (the 22 reading batches) -> the final rebuild -> R50's random 30 -> `training_gate.py` exit 0 -> **G4 the training run** (2 epochs, three Kaggle sessions) -> **G5 the DEV check** (the final checkpoint only) -> the live re-judge and the tau retrain (both run before any v21 stage-2 output) -> **G6 stage 2**, one run per label -> the founder's N1 adjudication. T4's and T5's freezes must exist before G4 and before G6 respectively.
**THE ONLY TRUE BLOCKING LIMITS:**
1. **The Kaggle weekly GPU quota** (assumed 30 h; the founder reads the real figure off the panel). **With 2 epochs (23-26 h) training and stage 2 cannot share one quota week:** training alone leaves 4-7 h, and the DEV check (about 2-3 h) + the re-judge and tau (API and CPU, no GPU) + stage 2 (about 6.5 h) need about 9-10 h, so they fall in the NEXT quota week. A lost 11 h training session spills into that next week as well.
2. **Founder reading at the gates** (G1 each new fact's source line; G2 the 22 batches, about 8 the founder's; G3; G5; G6 and the N1 adjudication). A batch is sent for reading the moment it is ready and the plan has no deadline for the reading; the pace of the reading is the pace of the gate.
3. **Primary-source availability** (T1): a fact with no located primary instrument is not written (R4); the 4 non-locatable facts stay skipped and their questions stay ABSTAIN-with-authority unless an instrument is found.
4. **PC memory for concurrent sessions.** No model or e5 load on this PC; the pre-push hook can be killed by memory pressure (it was, once: `CHIKE_PREPUSH_JOBS=1` is allowed); one push at a time and no commit while a push is in its hook; heavy measurements run on Kaggle CPU. The tracks are parallel in WORK PRODUCT; how many sessions run at once on this PC is limited by its memory, and the founder sets it.
**What is NOT a limit:** a date, the number of tracks, or the NEW row count (a work volume, B6). **What does not change for speed:** every build gate of section A, the near-duplicate check, the same-topic cap and its full reads, R50, the DEV-gate bars, the pre-registration, and the rule that stage 2 is spent only if the DEV check predicts GO (P3).

### H2. THE G2 READING LOAD, BOUNDED (counts fixed here; drawn after the final rebuild; nothing here is a default "no read needed" except the different-family distractor)
| read | rows | why that count |
|---|---|---|
| R50: the founder's random 30 over all rows | 30 | the standing training gate |
| register-detector validation (20 carried + 20 new rows, the detector's verdict beside each) | 40 | the detector is new and a floor is only as good as it |
| **same-topic near-miss distractors, every one in full beside its question** | **300** | the cap of B5 (60 carried, 120 group-specific, 120 ADJACENT / H08 near-miss); a different-topic distractor is the default and needs NO read |
| PARTIAL rows with their fully covered twins (60 PARTIAL + 60 twins) | 120 | 23% of the 260 PARTIAL rows; the detector (`v19_parts`) runs on all 260 + 360 |
| safety: 60 NEW hard negatives + 30 positives | 90 | 8% of the 780 new hard negatives, the 400 new positives sampled at 30 |
| topic-vs-reply flags on RE-RENDERED and NEW answer rows | about 145 | ESTIMATE: the gate fired on 186 of 6,431 healthy answer rows (2.9%); 2.9% of the 850 re-rendered + 4,166 new answer rows is 145; **every flagged row is read; if a batch flags more than 150 it is returned to authoring, not read** |
| 30 random CARRIED rows in each of the 5 groups with a carry above 300 (writer answer, U, CV, RT, SF) | 150 | |
| **TOTAL** | **875** | **22 batches of 40 (the last 35)** |
Not in the load by design: carried rows held for a multi-part or topic-vs-reply flag (default: NOT carried); the 900 re-rendered abstains (their distractors are different-family by construction and pass the non-answering rule); the DEV set's own reads (G3, about 210 items, in parallel by the advisor). **Batch order:** batches 1-2 the R50 30 + register validation (founder), 3-10 the 300 same-topic distractors (advisor first, founder signs the verdict list), 11-13 PARTIAL pairs (founder), 14-16 safety (founder), 17-20 topic-vs-reply flags (advisor), 21-22 carried samples (advisor). The founder reads about 8 batches (about 320 rows); the advisor reads all 22 first. **A batch with a BAD row is fixed and a fresh random batch of the same category is drawn from the same population; nothing is re-read to make a pass.**

---
## J. G0 DECISIONS: CONFIRMED BY THE FOUNDER, 2026-12-28 (the advisor's defaults of the previous draft, now decisions)
**CONFIRMED as written (founder, 2026-12-28):** (1) **B2 targets at 15,200 rows** (floor 15,000, a build gate), **the 20.0% abstain share per 1 / 2 / 3-fact shape, the near-duplicate checks (B5)**; the **D DEV-gate bars**; the **F pre-registration items** (now their own document, `2026-12-28_v21_preregistration.md`, no wording change); the **G recipe** (fresh from Qwen3-14B, **2 EPOCHS (founder's choice, confirmed)**, **ONLY the final checkpoint is judged on DEV; the epoch-1 checkpoint is never read on DEV**) **and stop rules (i)-(iii)**; the **E sealed v21 sizes and authorship**; **the same-topic distractor cap at 300** and the **G2 reading plan (22 batches; the advisor reads all, the founder about 8)**; the advisor's defaults (a)-(e) as written: (a) recipe and the final-checkpoint-only DEV rule; (b) **Tier 1B NOT opened: the EAC fact stays ABSTAIN-with-authority; the 4 non-locatable facts are skipped unless a primary instrument is found by G1**; (c) **conversation bars stay on the original 328, the 5 added conversations reported with their own expectation**; (d) the fresh-run stop rules (i)-(iii); (e) sealed v21 authorship as section E.
**NEW RULE (founder, 2026-12-28): RESERVE FIRST** (B6): NEW rows are written only for what the reserve cannot fill: register-floor gaps, PARTIAL and twins, new real-user-register safety hard negatives, the rows for the facts added in Phase 1, under-covered shapes (compute, yes/no, false-premise, multi-limb) and thin topics (trademarks_ip). **NO CALENDAR (founder, 2026-12-28): the weeks-based calendar is deleted; section H1 is a dependency plan.**
**THE G0 SIGNATURE** is one command, **`python scripts/qwen17/v21_g0.py sign`, run by the founder only** (the assistant never runs it): it writes `docs/v21_g0_signoff.json`, pinned to the sha256 of THIS plan and of `docs/decisions/2026-12-28_v21_preregistration.md`; **editing either afterwards voids it, and every Phase 1+ build step calls `require_g0()` first and refuses without a valid signature** (`tests/test_v21_g0.py` finds the build steps by name and fails if one does not). **Until that command is run, nothing in Phase 1 starts.**

---
## I. WHAT THIS PLAN DOES NOT DECIDE
No row, bar, threshold or gate above is applied until the founder signs G0. Facts that need a person: the 4 non-locatable instruments; the N1 adjudication; the 12 gold / judge candidates and 15 unclear rows of D4; the register floor's measured level on carried rows (needs the new detector); the real weekly quota; whether 1 epoch would suffice (only a run answers it).
