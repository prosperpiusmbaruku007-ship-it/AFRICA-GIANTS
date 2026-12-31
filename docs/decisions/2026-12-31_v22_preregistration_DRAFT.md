# v22 PRE-REGISTRATION: DRAFT, NOT SIGNED

**Drafted 2026-12-31 for the founder and the advisor.** It has no force until the founder signs it, before v22 trains and before any v22 result exists. No bar is lower than v21's.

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
- Calculations are only those that production sends to the writer. This makes the judged bar easier to reach than v21's was, so the two numbers are not compared. The engines are tested apart, and routing misses are counted apart.
- **The second shape check replaces DEV r3,** which is spent, on the same bars (M1, M3, G, R_k). If the two disagree, the lower reading governs.

## 3. Before training may start
- The shape check exits 0 against `scripts/qwen17/shape_specs/dev_v22.json`.
- The new DEV set is frozen by hash, and the overlap guards have run on every v22 row against it, v21 DEV, r3 and the sealed v21 set.
- Every same-topic abstain row has a reader's verdict, and the auto-pick accuracy is recorded.
- The R50 training gate exits 0.

## 4. Training
The recipe and the three stop rules of the v21 plan, section G, unchanged. The stop rules read the same fixed 150 rows of the v20 valid file.
**New, reported only:** `eval_loss` for each new shape on a v22 valid file (hard abstains at 1, 2 and 3 facts, minimal pairs, one-fact two-part questions without the line, each safety set). It is built from the training side. No rule reads it.

## 5. The sealed set
The sealed v21 set judges v22: 400 items, unopened, at the pinned commit and hashes. It is opened once, for stage 2, and only if the DEV gate predicts GO. `s10` to `s12` are a known risk, recorded before any result.

## 6. The W5 classifier
Retrained on the v22 training split only. Tau is derived again by the signed rule and committed before any v22 stage-2 output exists.

## For the founder to settle before signing
1. **The replacement of r3** in section 2: 100 answerable and 40 unanswerable items, against r3's 157 and 37.
2. **What `s10` to `s12` are,** and how a failure on them is to be read. This must be written down before the result.
3. **The epoch and GPU plan,** once the row count is known.

**Signature: none.**
