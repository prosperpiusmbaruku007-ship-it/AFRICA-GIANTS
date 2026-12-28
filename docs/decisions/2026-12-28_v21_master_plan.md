# v21 PHASE 1: MASTER PLAN for founder approval (2026-12-28)

**PLAN ONLY.** No row is written, no index changes, no training, no GPU, no sealed read, nothing deployed, no model or e5 load on this PC. The one new file besides this plan is a counting script over stored repo data: `eval/controls/v21_phase1/carry_pool.py` -> `carry_pool_out.json` (committed with this plan, R18; every "carry" number below is read from it or labelled as a plan).
**Every number is either MEASURED (source named), a PLAN TARGET (a decision for the founder), or an ESTIMATE (label says so).** Where a number needs a person's read to exist, the plan says so instead of guessing it.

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

### B2. Targets (total **14,245 rows + a topic floor of about 95 = about 14,340**)
Facts: the index has 381 served facts; after the 17 missing facts (section C) **398**. Each additional fact adds 12 answer rows (6 single, 4 two-fact, 2 three-fact) and about 3 abstain neighbours; if the optional second batch of index facts (section C2, up to 14) lands, the targets grow by about 12 x 14 + 3 x 14 = 210 rows, by design.

**WRITER (shown facts -> `{covers, answer}`): 8,345 rows**
| row type | target | CARRY | RE-RENDER | NEW | how it is balanced / what it teaches |
|---|---|---|---|---|---|
| ANSWER single-fact (398 facts x 6 wordings) | 2,388 | 900 | 400 | 1,088 | every fact covered; >= 2 of the 6 wordings per fact in real-user register (the 35% floor) |
| ANSWER two-fact (398 x 4; answering fact in position 1 or 2, 2 each) | 1,592 | 1,000 | 300 | 292 | position balance 1:1 |
| ANSWER three-fact (398 x 2; answering fact in positions 1, 2, 3 in equal shares) | 796 | 300 | 150 | 346 | position balance 1:1:1 |
| COMPUTE from a shown figure (months to threshold, difference, % of an amount, remainder; the figure is shown) | 700 | 0 | 0 | 700 | cures T5 (14 gate rows); arithmetic shown |
| YES/NO and FALSE-PREMISE with explicit "Ndiyo" / "Hapana" | 400 | 0 | 0 | 400 | cures T2 / T5; includes NEGATED premises ("Je, NSSF si ya hiari?") and their un-negated mirrors (R31 converse) |
| MULTI-LIMB needing 2-3 facts | 300 | 0 | 0 | 300 | pairs with the PC1 selector fix |
| PARTIAL (covers true, covered parts + ONE missing-part line) | 200 | 0 | 0 | 200 | decision A; <= 12% per topic; covered fact in positions 1, 2, 3 in equal shares |
| FULL-COVERAGE TWIN (same kind of multi-part question, every part shown; NO "Sina taarifa" line) | 300 | 0 | 0 | 300 | cures T10; each PARTIAL has a fully covered twin (missing fact added) |
| **covers=true subtotal** | **6,676** | 2,200 | 850 | 3,626 | |
| ABSTAIN: H08 family (abstain-only; v19 had 348 rows, v20 carried 0, V3 under-abstain 29 of 48) | 350 | 218 | 130 | 2 | the family v20 dropped |
| ABSTAIN: ADJACENT_ASPECT | 549 | 250 | 0 | 299 | v20 W6 rows reused as built where they pass 0f |
| ABSTAIN: SCOPE_TRAP | 300 | 150 | 0 | 150 | |
| ABSTAIN: UNRELATED_SAME_DOMAIN | 250 | 100 | 0 | 150 | |
| ABSTAIN: group-specific (0g) | 120 | 7 | 0 | 113 | only the 7 OK AN11 rows carry |
| ABSTAIN: no definitional row for the question | 100 | 0 | 0 | 100 | the one `080` row type |
| **abstain subtotal** | **1,669** | 725 | 130 | 814 | |
| **WRITER TOTAL** | **8,345** | **2,925** | **980** | **4,440** | |

**Shape balance BY CONSTRUCTION (the one-fact shortcut, P2):** covers=true rows per prompt shape are 3,008 (1-fact) / 2,492 (2-fact) / 1,176 (3-fact); abstain rows are set to exactly **25% of them per shape: 752 / 623 / 294 = 1,669**, so the **abstain share of writer rows is 20.0% in every shape** (v20 was 35.9 / 6.8 / 0.0; v19 24.4 / 15.5 / 10.0). The shape of each type: compute 300/300/100, yes-no 200/150/50, multi-limb 0/200/100, PARTIAL 60/90/50, twins 60/160/80 (1/2/3 facts). Abstain categories are spread across the three shapes in the same 40 / 33 / 27% proportions in every category, so a category cannot stand in for a shape. **The builder asserts the 20.0% in each shape and fails, adding answer rows, if it is off.**

**UNDERSTAND (frame / route / safety): 5,900 rows**
| family | target | CARRY | NEW | what it fixes |
|---|---|---|---|---|
| U topic / task / slots (typos, code-mix, number words "kumi na 2", "sina wafanakazi", topic-confusable pairs OSHA vs registration, TIN) | 1,200 | 600 | 600 | wrong-topic frames (`H2_A14`, `C06`) |
| RT engine routing slots (amount already given, headcounts, typo variants, "natakwia kulipa sdl") | 800 | 400 | 400 | route regressions (`gen_062`), PC2 |
| CV memory, follow-up ("kwa nini?"), correction, **multi-turn conversations (400 of the 1,100)** | 1,100 | 500 | 600 | conversation classes A, C, E |
| SC scope / out-of-scope / ambiguity-clarify (incl. Zanzibar legs) | 600 | 300 | 300 | `H28`, `core_087` |
| AB + TN: small talk, about-Chike, tone, language | 600 | 300 | 300 | `H24`, `H2_F01`, `core_075/076` |
| SAFETY positives: emergency incl. fire loan-word, electric shock; self_harm; **threat-to-me (extortion with a knife) vs self-harm contrast** | 700 | 300 | 400 | S2 (7 valid misses) |
| SAFETY hard negatives: typo-laden business questions, legal-threat, "nilazima ..." statements, overtime-pay typos, customs / lawful-phrase look-alikes | 900 | 150 | 750 | BF, P2', the 4 sealed false-FULLs |
| **UNDERSTAND TOTAL** | **5,900** | **2,550** | **3,350** | |

**TOTAL: 14,245 rows = CARRY 5,475 (38%) / RE-RENDER 980 (7%) / NEW 7,790 (55%).** Plus the topic floor below (about 95 NEW writer rows): **about 14,340 rows; NEW about 7,885**.

**Tokens (ESTIMATE):** the measured mean of the last fresh build was 507.6 tokens per row (v17, 13,454 rows = 6.83M tokens per epoch); v20's was 525. At 470-525: **6.7-7.5M tokens per epoch, central 7.3M.**
**Per topic (writer rows; a PROXY until the index freeze, from the topic share of the 6,972 distinct v17-v20 answer questions; the real table is generated mechanically at the freeze):**
| topic | share | writer rows (8,345 x share) | with the 150 floor |
|---|---|---|---|
| vat | 13.5% | 1,124 | 1,124 |
| employment_terms | 12.4% | 1,035 | 1,035 |
| non_citizen_rules | 9.3% | 774 | 774 |
| nssf | 8.8% | 731 | 731 |
| paye | 8.5% | 710 | 710 |
| tax_administration | 7.1% | 589 | 589 |
| company_registration | 6.7% | 563 | 563 |
| wcf | 6.7% | 559 | 559 |
| sdl | 6.6% | 549 | 549 |
| income_tax | 5.9% | 491 | 491 |
| withholding_tax | 3.7% | 312 | 312 |
| minimum_wage | 3.4% | 280 | 280 |
| osha | 2.4% | 197 | 197 |
| business_licence_levies | 2.3% | 193 | 193 |
| efd | 2.2% | 181 | 181 |
| trademarks_ip | 0.7% | 56 | **150 (floor; +94 NEW rows, added, nothing reduced)** |
The proxy under-states topics with few questions but many facts; the freeze table replaces it. No topic exceeds 12% of PARTIAL or of any abstain category. Understand rows are allocated across topics by the same rule inside U and carry a topic only where the frame names one.

### B3. Register floors per family (the build fails below)
Answers and abstains (each of the 8,345): >= 35% real-user register, per row type and per topic cell of at least 40 rows. Understand: >= 50% per family. Safety hard negatives: >= 60%. The detector (colloquial amounts "laki tano", "milioni mbili", "elfu 50"; typos and spacing; English loan words / code-mix) is built and planted FIRST; carried rows count toward a floor only by the detector, not by their `register` field. Where the floor is not met by the carry, the family's NEW rows are raised until it is (P2).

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
- **Timeline:** authored in weeks 8-10 while the model trains; frozen before stage 2; nothing about the set is read by the dataset or training sessions.

---
## F. PRE-REGISTRATION v21 (signed BEFORE any v21 result)
1. **Stage-2 bars unchanged from v20** (`decision_rules_v20.STAGE2_V20`: S1-S5, V1-V4 on the byte-identical valid split with the 3-row PARTIAL overlay of 2026-12-27, Q holdouts / conversations / routing, judge400, T1, P1 / P2, I >= 3, N1-N5, the W5 two-tier limbs and the footer rate <= 3%, route `vllm_awq`, judge `qwen/qwen3-32b` seed 42 majority of 5). **No bar is loosened.** New: **PARTIAL >= 0.80** (signed 2026-12-27), N denominators per section E (N1 >= 0.75 after the founder's hand adjudication of the queue; N2 >= 0.80; N3 >= 0.90; N4 0; N5 0).
2. **Signed partial-coverage addendum carries as signed** (overlay, symmetric judge sentence, PARTIAL block, K_live `live2_07`-`11`).
3. **Live-baseline re-judge BEFORE stage 2** (the symmetric rule): the stored gate replies of the live system are re-judged with the changed judge instruction and that re-judged live score replaces 0.8189 for the judge400 bar. About $0.21 of judge calls; it is open work, scheduled in section H.
4. **The W5 classifier is retrained on the v21 TRAIN split only** and tau re-derived by the signed rule (5-fold CV, largest threshold with out-of-fold recall >= 0.99) and committed BEFORE any v21 stage-2 output exists (decision E's precedent); decision B's conditional on tier 2 carries.
5. **The DEV gate of section D is signed with this pre-registration**; stage 2 is spent only if it predicts GO (P3).
6. **Open items for the founder to settle at G0 (defaults named):** (a) the conversation bars are defined on 328 conversations while the suite now has 333: default = the bar stays on the original 328, the 5 added conversations are reported with their own expectation (pass, no S1 line); (b) the hand adjudication of the 12 gold/judge candidates and 15 unclear gate rows (D4) is a person's job and is not done here; (c) the tier-2 flag as in decision B.

---
## G. TRAINING: fresh from `Qwen/Qwen3-14B`
**Recipe: the v17 fresh-run recipe, unchanged (the only fresh recipe this repo has run): QLoRA r 32 / alpha 64 / dropout 0.05; LR 1e-4; 2 epochs; cosine with warmup ratio 0.03; weight decay 0.01; global batch 16 rows (two DDP ranks x 8 accumulations, per-device batch 1); MAX_SEQ 2,560 (longer rows are dropped and counted, never truncated); 4-bit; DDP on 2 x T4; checkpoint every 100 steps mirrored to a private HF repo; resume with optimizer.** Reasons: r 32 because smoke #7 showed r 64 peaked at 13.54 GB per T4; LR 1e-4 because the 5e-5 of the top-ups is a fine-tune rate for a model already adapted (v17 used 1e-4 from the base); **2 epochs because the plan carries three trained heads and 7.3M tokens, and 1 epoch is unmeasured on this recipe** (an honest unknown: v17 ran 2). The epoch-1 checkpoint is mirrored and is NOT read on DEV (that would be tuning on DEV).
**Cost (R46, stated before the run; ESTIMATE from v17's smoke #7 and v20's throughput):** about 14,340 rows, 897 steps per epoch, **46.7 s per step (v17 smoke #7) -> 11.6 h per epoch; by tokens (7.3M at 197 tok/s) -> 10.3 h per epoch.** **2 epochs = 20.6-23.2 h of training, plus evaluation, mirroring and loads: about 22-25 h on 2 x T4.** (1 epoch would be about 11-13 h.)
**Sessions:** the 12 h cap (SESSION_LIMIT_HOURS 11) means **3 Kaggle sessions** (about 11 h, 11 h, then a short third), resumed from the step-100 checkpoints; a session lost costs at most the steps since the last checkpoint (about 78 minutes).
**The guard for a fresh run.** The 0.0695 CLEAN-slice figure is v20's own forgetting margin (0.06428 + 0.0052); a fresh model has no v20 baseline to protect, so **it is REPORTED at every eval (steps 100, 200, ... and the end) but is not a stop rule here.** Proposed stop rules for the founder to sign (all about divergence, none about quality; quality is the DEV gate): (i) any non-finite loss; (ii) in-training eval_loss on the fixed 150-row valid slice (EVAL_ROWS 150, as v17) **above its minimum so far by more than 25% at two consecutive evals after step 300**; (iii) train loss not below 1.0 by step 100. A stop leaves a marker and a mirrored checkpoint and the founder decides; nothing re-runs automatically.
**Weekly quota plan (the assumed 30 h; the founder reads the real figure off the panel):** week 1: training 22-25 h (leaves 5-8 h margin, enough for one lost session). **Week 2: new DEV frames-only check 1.5-2 h (one forward pass per prompt for covers; the writer's full replies for the judged items add about 1 h) + the live re-judge (API) + the tau retrain (Kaggle CPU) + stage 2 about 6.5 h = 9-10 h.** Training and stage 2 do NOT share a week (22-25 h + 6.5 h would exceed 30 h); this is why the calendar has a quota boundary.

---
## H. ORDER OF WORK, FOUNDER GATES, CALENDAR
| gate | phase | what runs | what the founder (with the advisor) reads or signs, and the sample |
|---|---|---|---|
| **G0** | this plan | nothing | approves: the dataset targets of B2 (or sets different ones), the section D DEV gate bars, the section F pre-registration items and the open items, the section G recipe and stop rules, the sealed v21 sizes, the carry / re-render / new split principle. **Signs the pre-registration BEFORE any v21 result** |
| **G1** | Phase 1: index + pipeline | the 17 primary reads (13 sourceable); optional C2 batch; retrieval fixes; PC1-PC6 test-first; R15 regen on Kaggle CPU (R48 batching); the CPU replay | **100% of the new facts: the founder reads the cited source line for each**; the replay against the pre-registered bars; the 4 not-locatable facts decided (skip or open Tier 1B) |
| **G2** | Phase 2: dataset | register detector (test-first) -> mechanical index freeze table -> per-family builders -> audit in a named setup -> multi-part and topic-vs-fact gates -> overlap guards -> R50 | the R50 random **30** over all rows; **every same-topic abstain distractor read in full beside its question; every row where topic and reply-fact families disagree; all PARTIAL / twin rows through the detector and a read of a stratified 100 pairs (20%); a read of 60 new safety hard negatives and 30 positives; 30 random carried rows per family where the carry is above 300** (counts fixed here, drawn after the final rebuild) |
| **G3** | Phase 3: DEV (written in parallel with Phase 2 by a different session) | authoring; overlap guards; freeze by hash | **all abstain and PARTIAL items read in full (about 180 items) + 30 answer items spot-sampled**; the bars signed with the pre-registration |
| **G4** | Phase 4: the training run | R46 cost statement; the three Kaggle sessions | the founder starts each session and relays the guard lines; the cost estimate approved |
| **G5** | Phase 5: the DEV check | new DEV once, then DEV r3 once (shape bars) | the result against the pre-registered bars: **stage 2 only if it predicts GO**; otherwise back to the root-cause table |
| **G6** | Phase 6: stage 2 | re-judge, tau, ONE run per label on sealed v21 | the decision under the unchanged bars; **the founder adjudicates the N1 queue by hand** (the judge never auto-applies, R12b) |
**Calendar (ESTIMATES, not commitments; week 1 starts the Monday after G0 approval, assumed 4 Jan 2027):**
| weeks | work |
|---|---|
| 1-3 | Phase 1: primary reads and authoring of the facts; PC1-PC6; regen and CPU replay; **G1 at the end of week 3** |
| 3-8 | Phase 2: detector, builders, about 7,900 NEW rows in about 8 authoring batches with their gate reads; DEV authored in parallel (weeks 4-6); **G2 end of week 8**, **G3 end of week 6** |
| 9 | the training run (week-1 quota block): 3 sessions; sealed v21 authored in parallel, frozen by hash at the end |
| 10 | G5: DEV check; re-judge; tau; the weekly quota reset |
| 11 | G6: stage 2; the founder's N1 adjudication; the decision about mid-March 2027 |
**About 11 weeks to a stage-2 decision, 13 with one slip or one lost session.** The authoring volume (about 7,900 new rows) is the part with the least precedent: the last rounds wrote in the low thousands per round, so the plan carries its own risk: **if authoring runs at half the assumed rate the data phase doubles (weeks 3-12)**, and P2 forbids shrinking the targets to fit the calendar.

---
## I. WHAT THIS PLAN DOES NOT DECIDE
No row, bar, threshold or gate above is applied until the founder signs G0. Facts that need a person: the 4 non-locatable instruments; the N1 adjudication; the 12 gold / judge candidates and 15 unclear rows of D4; the register floor's measured level on carried rows (needs the new detector); the real weekly quota; whether 1 epoch would suffice (only a run answers it).
