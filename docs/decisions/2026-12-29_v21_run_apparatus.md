# v21: the run apparatus (G4 training, G5 DEV check, G6 stage 2), 2026-12-29

**Changed later the same day by the founder's decisions:** the DEV reference, the "wrong value" excuse, N4, the gate keys (`2026-12-29_v21_founder_decisions_before_the_runs.md`) and the sealed sizes, now 400 (`2026-12-29_v21_sealed_set_size.md`). Where this page differs, those two govern.

Built before the dataset is frozen, so nothing in it was shaped by a v21 number. **Nothing has been run. Nothing is deployed.** The signed plan and pre-registration are unchanged; this file records only what they leave open.

## 1. Training (G4): `kaggle/RUN_V21_TRAIN.md`
The recipe is master plan section G, and a test compares the code with that section's own sentence. The model, encoding, loss and arguments are the worker that ran v17 to v20, imported and not edited.

**Four faults of the old cells, closed** because this run spans three sessions:
| old behaviour | v21 |
|---|---|
| any hub error read as "no checkpoint": a network fault at the start of session 2 would restart at step 0 and overwrite the good checkpoint | an error stops the cell |
| any hub error read as "no stop marker" | an error stops the cell |
| transformers replaces a NaN in its log by an average, so a rule that reads the log cannot see it | the loss itself is checked on every micro-batch |
| a stopped run's checkpoint replaced the last healthy one | it goes to its own folder |

**Readings of the signed stop rules, fixed now:**
- (ii) "at two consecutive evals after step 300": both evals are after step 300, so the earliest stop is step 500. "Above by more than 25%" excludes exactly 25%. The minimum covers the whole run, across sessions.
- (iii) "not below 1.0 by step 100": the logged training loss at step 100 (the mean of its last 5 steps). Exactly 1.0 stops.
- The CLEAN slice is the same 121 rows as before, read from v20's valid file. Its 0.0695 is printed beside each eval and is read by no rule.

**The full run also refuses while the new DEV set is not frozen** in the pinned commit (section D: frozen before any training).

**Limits.** The offline tests run a real Trainer on CPU with a tiny model and a folder as the hub. They do not cover two GPUs, bitsandbytes or the real hub: that is what the smoke is for.

## 2. The DEV check (G5): `kaggle/RUN_V21_DEV_CHECK.md`
The scorer covers **every bar of the signed table** (master plan D), not only the subset named in the 2026-12-29 instruction: M1 minus M2, judged accuracy, frame accuracy, the safety limbs and located wrong values are there too. A bar with no value gives `CANNOT EVALUATE`, never a pass.

**Readings fixed before any number exists:**
| point | reading |
|---|---|
| serving stack | **stage 2's own** (`vllm_awq`, guided JSON). The pilots measured DEV r3 on the training stack; the gate is meant to predict stage 2, and the two stacks are known to differ (`2026-12-10_nf4_retest_result_and_awq_feasibility.md`) |
| covers | one forward pass after the forced `{"covers": `, as the pilots did. A tie is `false`. How often the full reply disagrees is reported |
| M1, M2, M3, G | the answerable block only (single, compute, yes/no, multi-limb). PARTIAL and twins count in covers accuracy |
| abstain accuracy | on this set it is the same quantity as R, so its 0.96 is the line that governs, not 0.90 |
| judged accuracy, PARTIAL rate | over every rendered prompt (three per item) |
| standard errors | over items, because three prompts of one item are not independent |
| judged accuracy | an abstained answer is wrong. The reference is the item's keyed values and its own fact. The judge carries the sentence signed on 2026-12-27 |
| PARTIAL | the code passes or fails only what it can see. A value or a missing part in other words is printed for a person to read. If the unread ones could change the result, the bar has no value yet |
| frame accuracy | each of topic, small talk and out-of-scope must reach 0.95, not only their mean (the stricter reading) |
| DEV r3 | M1, G, R and each R_k must also hold there: the worse set governs. M1 minus M2 is not a bar on r3 |
| positives with neither tier | needs the v21 classifier only for positives the frame missed. **So train the classifier before the DEV check** (it reads TRAIN only) |

**A fault found in the located-wrong-value check, for the founder's agreement.** The bar is 0. 11 of the 389 frozen facts trip a pattern written for a different fact: `siku 60` was written against GN 487A and is also NSSF's own claim period. 13 DEV items show such a fact, so **a flawless model would have failed the bar**. A match is excused only when the fact shown in that very prompt matches the same pattern with the same figure. Every excused match is listed in the report to be read. A wrong value the shown fact does not state still fails. The bar stays 0. Stage 2's N4 has the same fault (section 3).

## 3. Stage 2 (G6): `kaggle/RUN_V21_STAGE2.md`. Prepared, nothing run
The v21 modules are written from the v20 ones by `make_v21_stage2_sources.py`, as a list of exact swaps, so what ran for v20 is unchanged and every difference can be read in one file. The notebook is made the same way.

**No bar is loosened.** All of `decision_rules_v20.STAGE2_V20` is read, not copied. PARTIAL >= 0.80 is added and blocks.

**Readings fixed before any number exists:**
| point | reading |
|---|---|
| PARTIAL | its own block of 40, in neither the N1 nor the N2 denominator. The code passes or fails only what it sees for certain; other wordings wait for a person, and the decision is PROVISIONAL if they could still reach the bar |
| look-alikes (P2') | the pool is now 46 (26 old, 20 sealed), it was 36. The limit stays at 1, so it is stricter |
| valid split | the v20 file, by its hash, with the signed three-row overlay and the PC8 figure rule. v20's own count is printed beside |
| conversations | the decision counts the 327 the live system was measured on (founder, 2026-12-30: `2026-12-30_v21_stage2_followups.md`). The count over 328 and the five added later are report only |
| judge400 | both sides use the same settled keys, the same judge sentence and the same scoring code. The baseline is the re-judged live score; without it the real run refuses |
| safety classifier | retrained on v21 TRAIN only; its tau is committed before stage 2 |
| targeted rows | the 18 rows are printed beside the headline for v21 and for the live system. Report only |

**The located-wrong-value fault is in N4 too.** N4 is still counted as signed. Beside it the report lists the hits whose figure a frozen index fact also states. Whether those are excused is the founder's decision, the same one as for the DEV check.

**The gate answer keys: 41 conflicts with the frozen index facts**, all open, in `docs/review/v21_gate_key_conflicts.md`. The live re-judge refuses while one is open.

**Limits.** The tests run the decision cell on synthetic outputs. They cover no GPU, no vLLM and no real judge call.
