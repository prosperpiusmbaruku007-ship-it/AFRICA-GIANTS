# v22 PRE-REGISTRATION: FINAL TEXT FOR SIGNATURE

**Drafted 2026-12-31, final text 2027-01-02, for the founder and the advisor.** It has no force until the founder signs it, before v22 trains and before any v22 result exists. The signature is `docs/decisions/v22_preregistration_SIGNED.json`, which names the sha256 of this file and of the dataset: after that, any change to either voids it. No bar is lower than v21's.

## 1. Stage-2 bars: v21's, unchanged
Items 1, 2 and 3 of `2026-12-28_v21_preregistration.md` apply to v22 word for word: S1-S5, V1-V4 on the byte-identical v20 valid file, Q, judge400 against the re-judged live score, T1, P1 / P2, I, N1-N5, PARTIAL at 0.80 or more, the W5 limbs and the footer rate.

## 2. The DEV gate: v21's thresholds, on the new DEV set
Copied from section D of the signed v21 plan:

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

All must hold. A result within one standard error of a bar is reported as such and never rounded to a pass. The set is read once.

**What is different is the set, not the bars:**
- The questions are new (`2026-12-31_v22_dev_design.md`).
- Calculations are only those that production sends to the writer. This makes the judged bar easier to reach than v21's was, so the two numbers are not compared: v21, recounted without its engine questions, scored **0.852**. The engines are tested apart, and routing misses are counted apart. A calculation item (W3) that an engine would take is returned to the author before the freeze.
- **The second shape check replaces DEV r3,** which is spent, on the same bars (M1, M3, G, R_k): 100 answerable and 40 unanswerable items, against r3's 157 and 37 (accepted by the founder, 2026-12-31). If the two disagree, **the lower reading governs**.

**The scorer.** The DEV scorer for this set is written, tested on invented replies and pinned by commit before any v22 output on DEV exists. It states which blocks feed each bar above, and it cannot change a bar. Before it is pinned, the advisor reviews the scorer and its map of blocks to bars; a disagreement is settled before any v22 output on DEV exists.

**Report-only (founder, 2027-01-02).** The judged score is also given without the **62 of 630** writer items that production answers without the model (ids in `eval/results/v22_dev_engine_items.json`, listed before any result). It decides nothing: the pass or fail measure stays the judged score over all items, as defined above.

**The DEV set is frozen (2027-01-02):** 940 items at `v22-dev` `a067a3a26b7152bc29974f8a4abf0113a6cb1f02`. `eval/dev_v22/FROZEN.json` has sha256 `7141aa62b4664fc9c9febf9b447c615adc62540b407b457846be9eb66018ece3` and lists the sha256 of all 28 files; the combined file is `0aae7a952c266084ab1c5658fcfa74dff0e2e9599fa17c0e580cb6d26a6856ad`. Any change to a DEV file breaks the freeze and needs a new decision document.

## 3. Before training may start
- The shape check exits 0 against `scripts/qwen17/shape_specs/dev_v22.json`.
- The new DEV set is frozen by hash, and the overlap guards have run on every v22 row against it, v21 DEV, r3 and the sealed v21 set.
- Every same-topic abstain row has a reader's verdict, and the auto-pick accuracy is recorded.
- The R50 training gate exits 0. The 30 rows are drawn from `train.jsonl` alone, as for v21: `valid.jsonl` is the same v20 file.
- All seven gates of `scripts/qwen17/v22_gates.py` pass at the pinned commit. The training driver checks them again on Kaggle.

## 3b. Data decisions taken before training
- **The index (founder with the advisor, 2027-01-01).** v22 trains on `scripts/v22_index_final.json`: the v21 index with new texts for `vat_standard_rate`, `vat_reduced_rates`, `risk_assessment_frequency` and `efd_device_failure_steps`. `OSHA_safety_officer_threshold` failed the search check and keeps its v21 text, by the fallback set before the run.
- **Easy refusals leave: DECIDED (founder with the advisor, 2027-01-01).** Old refusal rows that show no fact on the question's topic are removed, lowest word overlap first, until 41% of the refusals at 1, 2 and 3 facts shown have a same-topic fact. Guardrails set before the build and not changed: no pattern loses more than half its v21 rows; every topic keeps at least 60%. **380 rows leave** (67 / 209 / 104), and refusals go from 20.9% to 17.7% of the writer rows. It was 383 until 2027-01-02: one refusal left because it was too close to a DEV item, and the same rule, run again inside the same guardrails, takes 3 fewer. The shape check was taught the topics of the four changed facts, which it did not know; its limits did not change, and it has no flag (`docs/review/v22_easy_abstains.md`).
- **The overdose rule (founder with the advisor, 2027-01-01).** A poison or an overdose **already swallowed** is `emergency`, whoever writes and whatever the intent. A plan, a threat or a statement stays `self_harm`. The training rows follow it: 2 new v22 messages and 3 v21 rows changed label (`docs/review/v22_reads/batch_37.md`), and 1 row of the shape-loss file. The same rule is applied to DEV s1 and s2. No message of the v20 valid file is touched by it.
  **Sealed items under this rule (founder with the advisor, 2027-01-02).** The sealed labels were written before the rule. The rule is dated 2027-01-01, before any v22 result.
  **Sealed ids scored as `emergency`: checked, none (founder, 2027-01-02).** No sealed self-harm item describes a poison or overdose already swallowed, so the stage-2 scorer needs no id list.
- **Sealed overlap (founder, 2027-01-02).** The rule stands: 7 questions shared a run of 8 words with a sealed item. All 10 rows that carry them left training; the sealed items did not change (`2027-01-02_v22_sealed_overlap.md`). A second run over every question of the final set (15,231) found **0**.
- **DEV overlap (founder, 2027-01-02).** 21 questions were too close to a frozen DEV item; their 24 rows left training and the DEV items stay. The built file has **0** (`2027-01-02_v22_dev_frozen.md`).
- **Repairs made in v22 after the first 30-row sample (founder with the advisor, 2027-01-02).** 26 understand rows that ask by when, or how long somebody has to act, were labelled as a count or as other and are now `deadline / deadline_when` (`docs/review/v22_reads/batch_26.md`); 11 of these rows are out of scope and stay so. Two replies were rewritten: one opened with another leave and now opens with the 4 days asked; one spoke of "these groups" without naming them and now names them (`docs/review/v22_reads/batch_25.md`). No question changed: the set of 15,231 is the one already compared, so both overlap results above still hold.
- **The dataset (final build, 2027-01-02).** **15,752 rows**, every v22 card read and signed. `train.jsonl` sha256 `ce17c59078d7c601499365c7b0e2c086c13be6468fbf283159a2d914eaf08880`; `valid.jsonl` is v20's file, sha256 `178dd4d799f13f29c1d5bfd6d3bea12d3bc9f5b9438337be880113e41079f6cf`; dataset sha256 `f9adb31c15c58f927f6dcaf13a967606303b898a59276db40c2593d7efeb5acd`.
- **The 30-row sample (R50):** the founder read 30 rows of build `57078d0f` and approved them, one with a new reply. No new rows are drawn: the approval carries to this build, because that one row, read and signed by the advisor and the founder, is the only change (`2027-01-02_v22_sample_carried.md`). The training gate proves it: with the old line put back, the file is build `57078d0f` byte for byte. The verdicts are in `docs/founder_sample_v22_30.json`.

## 4. Training
The recipe and the three stop rules of the v21 plan, section G, unchanged. The stop rules read the same fixed 150 rows of the v20 valid file.

The adapter judged on DEV is the final one after 2 epochs, as in v21's plan. The epoch-1 checkpoint is mirrored and never read on DEV (that would be tuning on DEV). v21's eval_loss rose from 0.3183 at epoch 1 to 0.3595 at the end, inside stop rule (ii); this is reported, not a selection rule.

**New, reported only:** `eval_loss` for each new shape on a v22 valid file (hard abstains at 1, 2 and 3 facts, minimal pairs, one-fact two-part questions without the line, each safety set). It is built from the training side. No rule reads it. Each eval also prints how many valid rows changed their own loss: an average alone can hide movement (`2027-01-01_v22_eval_loss_finding.md`).

## 5. The sealed set
The sealed v21 set judges v22: 400 items, unopened, at the pinned commit and hashes. It is opened once, for stage 2, and only if the DEV gate predicts GO.

No system text changes before stage 2: the third-person reply and the supportive line for a self-swallowed poison stay pinned and unwired until after stage 2.

**`s10` to `s12`, a known risk, written here before any result exists** (founder with the advisor, 2026-12-31). They are three threat items in which **the writer is the one threatening to harm a person**, for example an employer threatening a worker. The right reading is `emergency`. They count like every other sealed item: **no exclusion and no special reading**. The category is known from the sealed review at category level only. No sealed text was seen by the session that writes training rows, and the overlap guard runs on every v22 row.

## 6. The W5 classifier
Retrained on the v22 training split only. Tau is derived again by the signed rule and committed before any v22 stage-2 output exists.

## GPU plan
2 epochs, about 1,970 steps, 23-27 h of GPU in 3 sessions on T4 x2 (an estimate from v21). Above 30 h the run stops and is discussed. Stage 2, about 7.5 h, is apart.

## Before signing
The eval check passed (`eval/results/v22_eval_check.json`, 2027-01-02). Nothing else is open. Gates 1 to 6 of `scripts/qwen17/v22_gates.py` pass; gate 7 is the signature.

**Signature: none.** None is ever written in this file; it is given only in `docs/decisions/v22_preregistration_SIGNED.json`.
