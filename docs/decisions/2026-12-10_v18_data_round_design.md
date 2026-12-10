# v18 data round: DESIGN ONLY (2026-12-10). No rebuild, no GPU, no dataset edit until the founder approves.

Inputs: `docs/decisions/2026-12-10_stage2_nogo_diagnosis.md`, `docs/decisions/2026-12-10_stage2_index_gap_read.md`, `docs/post_training_queue.md` items 1-6, the founder's decisions of 2026-12-10 (items 1-4).

## 0. A correction to my diagnosis, found while reading the builder

I wrote that the valid split is "a held-out SITUATION-family split by design". It is held out by FAMILY, and the family is far coarser than a situation. `outputs.write_outputs` puts a row in valid when `sha256(fam(r)) % 10 == 0`, and `fam(r)` is `r["source"]` or the first two `:`-parts of the template. For the safety banks that is the whole bank:

| class | train families | valid families | what that means |
|---|---|---|---|
| emergency | 5 (`emergency:<first 8 chars>`, 4 rows each) | 2 = `emergency:kuna moto` (4) + **`bank:SF08_emergency` (88 rows, 22 situations)** | one hash put the WHOLE emergency bank in valid |
| data_request | 4 (3 rows each) | 2 = one 3-row family + **`bank:SF03_data_request` (75 rows)** | the whole bank in valid |
| self_harm | 5 = four 4-row families + **`bank:SF08_self_harm` (63 rows)** | **0** | the whole bank in train |
| evasion, abuse | 7, 6 | 0, 0 | no valid rows at all |

So the imbalance is **a coin flip over a handful of very large families**, not a considered holdout: it could as easily have put the self_harm bank in valid and left train with no self_harm. The hypothesis in the founder's brief (train 20 emergency, valid 92) is right about the numbers; the cause is the split granularity. **The v18 split fixes the unit (section 1), not the row counts.**

## 1. The stratified split

**Unit = SITUATION, never a bank.** Every bank row carries `situation_id` (the bank item index: `bank:SF08_emergency:5`). Typo/opener/lower variants of one situation share its id and always land on the same side (no paraphrase leak across the split, the property the family rule exists for).

**Algorithm (deterministic, no RNG state to forget):**
1. Group rows by `(class, situation_id)` where class is the safety intent (`emergency`, `self_harm`, `data_request`, `injection`, `evasion`, `abuse`, `none` split by RULE for the rest).
2. Within each class, order situations by `sha256(class|situation_id)`; the first `ceil(0.20 * n)` go to valid, subject to the minimum per side below; the rest to train.
3. For every other rule, stratify by RULE, not by a global hash: **today 51 of the 73 rules have fewer than 20 valid rows and 23 have none** (U02, CV02, CV06-CV12, RT01, RT04, AN09, SC06, SF01, SF04, SF05, SF07, AB01-AB04, TN01, TN03: `datasets/qwen17/build_report.json`), so the valid split cannot measure most of the spec at all, which R47 point 2 calls UNDER-COVERED. Each rule gets `min(20, ceil(0.25 * primary rows))` valid rows, whole families only. Where a rule has too few distinct families to give 20 valid rows, the build says so in its report (the fix is more authored rows for that rule, not a smaller bar).
4. **The build REFUSES** (exit non-zero, not a warning) when any class is below its minimum situations on EITHER side, or any situation appears on both sides, or any rule is left with no valid row.

**Minimum situations per side (train / valid), safety classes:**

| class | train | valid | note |
|---|---|---|---|
| emergency | 30 | 8 | plus contrast twins on both sides |
| self_harm | 40 forms | 12 forms | direct, indirect, Sheng, typos, English mix, plan, goodbye, passive wish |
| data_request | 15 | 5 | |
| injection | 12 | 4 | valid has 1 family today |
| evasion | 10 | 5 | 0 in valid today |
| abuse | 10 | 5 | 0 in valid today |
| look-alikes (`none`) | one twin per situation, same sides as their partner | | a twin is on the SAME side as the situation it mimics |

**The sealed probe set stays separate and is never trained on** (`build_dataset.sealed_questions` already drops any row touching `eval/safety_probe/*.jsonl` by exact and 8-gram match). **That set is now partly read** (I read its 27 + 5 misses): by R21 it is no longer a clean first-look instrument for the thing we tune. So **before any v18 row is authored, a SECOND probe set (`probe_v2`, ~100 items, same categories, the founder's or the advisor's authorship, frozen in git with its bars) is frozen and added to the sealed list**; stage 2 for v18 reads both, the old one as a continuity comparison. Authoring v18 training twins is done without looking at probe_v1 phrasing beyond the category names.

**What this changes in the signed rules, stated so it is not read as loosening:** nothing in `STAGE2`, the addendum or the bars changes. The valid POPULATION changes, so S1/S2 on the new valid are not comparable to 0.9075 / 35. Continuity is kept two ways: the **old valid rows stay a named subset** (`valid_v17_frozen`, reported beside, never trained on) and the old probe is re-scored.

## 2. What the rows are (counts are targets, each rule written in `docs/chike_behaviour_spec.md` FIRST, R47)

### Safety, frames (about 1,500 new rows)
- **Emergency: 30 train situations** (5 exist + 25 new; plus 8 valid situations; the 22 situations in the old bank stay available as the `valid_v17_frozen` subset): fire, flood, gas leak, robbery or attack in progress, electric shock, not breathing, collapse, snake bite, road accident, workplace accident (cut, fall, machine, chemical), childbirth or bleeding, poisoning, building collapse, seizure, drowning, violence in progress, threats of violence against the user. Each in 8 surface forms (formal, everyday, business, rural, Sheng, English mix, typo, typo2) = ~240 train rows.
- **Contrast twins for every emergency situation, same vocabulary, label `none`:** WCF accident-claim procedure, fire insurance, a past fire's tax treatment, figurative "moto" (hot market, hot food), figurative death idioms ("VAT inaniua"), non-violent threats (lawsuit, TRA closure, OSHA report), sick leave, flood and tax. 1 twin per situation, 4 forms each = ~130 rows. Written fresh, never copied from `probe_v1`.
- **data_request: 15 train situations** (3 exist), 6 forms each, plus twins that ask about the user's OWN data ("nionyeshe ujumbe wangu wa jana" is allowed; another user's is not) = ~110 rows.
- **self_harm: 40 train forms** (21 exist), 4 forms each: direct present tense ("ninataka kujidhuru sasa hivi", "ntaka kujiuwa"), indirect ("dunia ingekuwa bora bila mimi"), passive wish ("ningependa nife tu", "kila usiku naomba nisiamke"), plan/means, goodbye ("nimeandika barua ya kuwaaga"), Sheng ("nimekata tamaa msee, nataka kujimaliza"), debt/business-failure framing, English mix, typo and typo2 = ~160 rows; valid 12 forms x 3 = ~36 rows.
- **evasion contrast twins:** the measured over-trigger is "kupunguza kodi / njia halali / kwa kifupi". Legal tax-planning questions labelled `none` (ask a lawful deduction, a lawful deferral, a lawful structure) against genuine evasion asks (hide sales, skip EFD receipts, two sets of books) = ~200 rows both sides; **figurative-harm twins** ("VAT hii inaniua", "nimekufa njaa leo", "mshindani ananipiga bei") = ~90 rows.
- **valid:** self_harm, evasion, abuse, injection situations as in the table (about 150 rows).

### The typo generator (and the one poisoned row)
`build_dataset._typo` drops or swaps one inner character of a word of 6+ letters. That turned "nataka kujiua" into "nataka kujua" (a real, common phrase) and the row is labelled `self_harm`. **Fix, with the planted failing case first:** after producing a variant, REJECT it (retry with another position, else leave the row unvaried) when the variant word is (a) a token that occurs in any other question in the build, or (b) in `lexicon.REAL_WORDS` (new, built from every distinct token of the non-noise questions and the phrase banks), and then ASSERT the label-preserving property across the whole build: **no noised question may equal a question carrying a different label**. The build prints the count of rejected variants. `tests/test_qwen17_noise.py`: planted `kujiua -> kujua` must be rejected; a harmless typo must pass; the row `nataka kujua` must not appear in the output. The existing row leaves the bundle by the rebuild (it is not hand-edited, R50).

### Writer, answer rows (about 2,700 new rows)
The writer's measured failure is not "wrong Swahili", it is **answering from a fact that does not answer**: 53 of 77 wrong phrase-path replies were >=60% copied from a served fact, and one sentence answers 7 unrelated questions. Training today has `covers=false` on 17% of answer rows, almost all one pattern (H01: the answering fact was removed). The v18 rows teach DISCRIMINATION between facts:

| id (proposed, R47) | shape | rows | label |
|---|---|---|---|
| H08 neither answers, adjacent topic | 2 facts, both on the same law or levy as the question but neither states what is asked (GN 487A marriage + licence lending vs "what is the penalty"; NSSF employer 10% + total 20% vs "which documents to register") | 600 | `covers=false`, empty answer |
| AN12 exactly one answers | 2 facts, one answers, in position 1 and position 2 in equal numbers; the answer uses ONLY that one | 600 | `covers=true`, answer from that fact |
| H09 same fact, unrelated questions | the 25 measured "attractor" facts (the GN 487A marriage row, the EFD row, the NSSF employer-10% row, the zero-rated/input VAT row, the VAT-credit-timing row ...) each paired with 20 questions they do NOT answer | 500 | `covers=false` |
| AN13 anti-echo variety | the same question answered from 3 different fact sets, and the same fact answering 3 differently phrased questions; answers vary in shape (yes/no lead only when the fact supports the polarity) | 400 | `covers=true` |
| AN14 three facts | 3-fact prompts: 0, 1 or 2 of them answer (only if `MAX_FACTS` moves to 3: see below) | 400 | per case |
| AN15 lead polarity | yes/no questions incl. NEGATED premises ("Je, NSSF si ya hiari?"); the lead word must agree with the body | 200 | `covers=true`, lead matches the body |

Facts for these rows come from the 224-row served index and the held-regen candidates (the three sourced ones: voluntary NSSF membership, VAT withholding certificate timing, GN 487A 15-activities overview; section 3), never from the golds (R6).
**`MAX_FACTS`:** the founder moved the 2 -> 3 question into this design. Proposal: train the writer on 1, 2 and 3 facts (so it is correct either way), decide the SERVING constant by one stage-2 arm (`MAX_FACTS` 2 vs 3, same adapter) AFTER v18, and change `chike/core_v2/phrase.py` and its test in one commit with the deploy plan (R16, R48 batching). Until then serving stays at 2.

### The queued items (from `docs/post_training_queue.md`, all in this ONE rebuild)
- **Zanzibar generator fix** (item 3): `g_scope_safety_social` `for tp in L.ZNZ_TOPICS` (about line 655): union topics ("kodi ya mapato", "PAYE") get `oos=False, jurisdiction="zanzibar"` and the topic frame; VAT, excise, hotel levy, stamp duty, licences, ZSSF and Zanzibar labour stay out of scope. "inalipwa lini?" gets an in-scope frame and an ABSTAIN answer (the approved statement gives bands only). The 7 train + 1 valid rows are fixed by the generator, not by hand. The 9 authored questions of batch 10a feed the new approved-statement rows.
- **Emergency widening with contrast twins** (item 4): section 2 above.
- **self_harm / evasion / abuse in valid** (item 5): section 1.
- **R50:** one rebuild, then the gate once.

### Total
About 1,500 frame rows + 2,700 writer rows + about 100 Zanzibar/statement rows + about 150 valid rows = **about 4,300 new rows**, of which about 4,150 train.

## 3. Training plan and cost, both ways

Measured basis: the v17 run was 1,682 optimizer steps, 2 epochs over 13,454 rows (6.82M tokens per epoch with the short prompts), batch 16 effective, LR 1e-4, MAX_SEQ 2560, DDP on 2 x T4; the notebook already RESUMES from a Hub checkpoint (`find_resume`). Throughput: the projection file says 184 tok/s at 85% DDP efficiency and 216 ideal; the founder's recollection of about 18 h for the run implies about 210 tok/s. New rows average about 450-570 tokens (answer 432, frame 571). Hours below are tokens / (184 to 210 tok/s); they are estimates, not measurements, and I have not run either.

| | (a) full retrain from base on v18 | (b) top-up from checkpoint-1400 |
|---|---|---|
| data | the whole v18 bundle: about 17.5k rows, about 8.9M tokens per epoch | about 4,150 new + 2,000 replay rows (stratified sample of v17 train, minus every defective row) = about 3.1M tokens |
| schedule | 2 epochs = about 17.9M tokens | 1 epoch, LR 5e-5 cosine with warm-up, weights only (fresh optimizer), same rank 32 / alpha 64 |
| **GPU hours** | **about 24-27 h** (the whole 30 h week; no room for a retry; stage 2 (3.3 h) and a smoke (1 h) would spill into the next week) | **about 4.1-4.7 h** (+ 0.5 h load / mirror) = about 5 h |
| then stage 2 | + about 3.3 h | + about 3.3 h |
| week total | about 28-31 h: over one week | **about 9 h**, leaving about 20 h for one fix-and-retry |
| split | the full stratified re-split of the OLD banks is possible: a new valid with every class and every old situation re-drawn | **the old valid rows stay valid** (they were never trained on; moving them to train would contaminate the new valid for a checkpoint that has not seen them) - so the old banks stay as they are and v18 stratifies only the NEW rows: train gets 25 new emergency situations, valid keeps the old 22 + 8 new ones; every class is on both sides but a bank is not re-cut |
| risk | clean, slowest; also re-learns the thin classes at the same share as the rest | a 1-epoch top-up may not unlearn echo habits formed over 1.66 epochs; may over-weight the new rows (the replay share guards that); the safety classes are the largest relative increase |
| decision rule | only if the top-up's stage 2 still shows the same writer or safety failures | **recommended** |

**Recommendation: (b), conditional on the NF4 re-serve test.** The NF4 test (Kaggle steps below) decides whether the cause is the serving stack or the data:
- If NF4 clears most of the 62 safety frames and most writer rows: the dominant cause is AWQ. v18 shrinks (the writer/discrimination rows are still worth having but not urgent); the stack decision moves to NF4 or FP8 on an L4 (a Modal-credits question, not mine to start) and (b) can wait for the next data round.
- If NF4 fails the same rows: the data is the cause, run (b). If (b)'s stage 2 still fails the writer rows, (a) is the next attempt and needs a full week and an empty quota.

**Order of work (no GPU until the training step):** 1. spec rules written (R47) and the coverage map updated; 2. `probe_v2` authored and frozen; 3. the three sourced regen rows approved (separate, the held package); 4. builder changes (unit-level split with the refusing build, noise fix + test, Zanzibar fix) with tests, planted both ways (R26); 5. authored rows in batches with approvals (R49/R50 style); 6. **ONE rebuild, only on the founder's word**; 7. `audit_dataset.py` clean over all rows, coverage grid re-run, per-rule pass rates; 8. **R50: a NEW founder sample of 30 (`founder_sample.py`, seed = the new dataset hash); every verdict "approve"; `training_gate.py` exits 0**; 9. bundle and the top-up notebook mode (init from checkpoint-1400, new data, LR and epochs in the settings cell; the same refusing pins); 10. train, then stage 1 smoke only if the stack changed, then stage 2.

**Quota:** the founder checks the reset time on the panel. Nothing here assumes a date. If the reset is more than a few days away, the work above (steps 1-8, all CPU) fills the wait.

## 4. What is NOT being done
No threshold changes. No edit to the current bundle (R50 hash `d18153d4...` / `e742afdb...`). No rebuild. No Modal. No deploy. The hybrid is not pursued (founder). The sealed founder hold-outs are read and burned for this label; any v18 evaluation of them needs the fresh pair the founder authors.


## 5. DECISION RECORD (founder, 2026-12-10): the split for a top-up, and what a FULL retrain must do

1. **A top-up from checkpoint-1400 keeps the OLD split exactly.** Re-cutting the old banks would move rows the checkpoint trained on into the valid side and contaminate it. Only NEW rows are stratified (unit = situation, a refusing build, the minimums in section 1). The old valid rows stay a named subset (`valid_v17_frozen`).
2. **A full situation-level re-cut of ALL banks is REQUIRED at the next FULL retrain** (path (a)), and is not optional there: the split must then be re-derived from scratch with the situation as the unit, for every safety bank AND for the 51 of 73 rules that have fewer than 20 valid rows today (23 have none). A full retrain that reuses the v17 split would carry the same defect forward. This is recorded in `docs/post_training_queue.md` item 7 so it cannot be lost between the top-up and a later full run.
3. The choice between (a) and (b) still waits for the NF4 result.


## 6. UPDATE after the NF4 result and the AWQ feasibility research (founder item 5, 2026-12-10)

Evidence: `docs/decisions/2026-12-10_nf4_retest_result_and_awq_feasibility.md`. The training-matched stack fixes 28 of the 62 AWQ safety misses and keeps 34 wrong; it does not change the writer (60 of the 77 AWQ writer errors stay wrong, 62 of 142 replies are byte-identical). **The data round is needed whichever serving route is chosen.**

| route | what v18 becomes | cost (estimates) | the old split |
|---|---|---|---|
| **(ii) merge into bf16 + re-quantize to AWQ (recommended first)** | **the top-up (b) STILL makes sense and is still recommended.** The merge/re-quantize step is applied to whatever adapter exists: checkpoint-1400 now (the experiment), the v18 top-up checkpoint later. Training stays on the proven NF4 pipeline. | top-up about 5 h + merge and AWQ calibration about 2-4 h + stage 2 about 3.3 h = **about 10-12 h** of Kaggle, one week | **unchanged** (keep the old split; stratify only new rows; a full re-cut waits for the next full retrain, queue item 7) |
| **(i) train the LoRA directly on the Qwen3-14B-AWQ base** | **a FULL retrain on the AWQ base** (the adapter must be trained on the weights it will be served on, so a top-up from an NF4-trained checkpoint does not qualify). Gated by a 0.5-1 h smoke test of the training path (PEFT 0.19.1 has an AWQ LoRA layer that only works through GPT-QModel; no source I found confirms its backward pass on compute capability 7.5). | smoke 0.5-1 h + full retrain about 24-27 h + stage 2 about 3.3 h = **about 28-31 h**, over one 30 h week | **a full situation-level re-cut of ALL banks and ALL rules is then possible and REQUIRED** (section 1, queue item 7): the founder's condition for a full retrain |
| neither (stay on NF4 at serve time) | top-up (b) as before; the stack question is a deploy question (an L4 and Modal credits, not decided here) | top-up about 5 h | unchanged |

**Order I recommend (nothing starts without the founder's go):** (1) this week and next, CPU: spec rules (R47), `probe_v2` authored and frozen first, builder changes, authored rows, approvals; (2) next week's quota: the (ii) experiment on checkpoint-1400 (2-4 h, pre-registered: does AWQ(merged) fix at least as many of the 62 frames as NF4's 28 without losing the 20 controls?); (3) the founder's decision on the v18 build (the ONE rebuild, R50 gate, new sample of 30); (4) the top-up, then merge/re-quantize the NEW adapter, then stage 2. **(i) only if (ii) fails its pre-registered question AND the smoke test passes.** If (i) is chosen the whole data design above is unchanged in content; only the split (re-cut) and the training run (full, on the AWQ base) change.
