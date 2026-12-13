# v18 top-up: forgetting-guard correction (founder decision, 2026-12-13; recorded BEFORE any further run)

**Status: a founder decision that OVERRIDES the 2026-12-12 stop-diagnosis rule's "one restart, then STOP" for this round.** The rule (`2026-12-12_topup_stop_diagnosis_rule.md`) was applied mechanically and chose FORGETTING (`eval/results/topup_stop_verdict_2026_12_12.json`); its one restart ran and stopped. Nothing below edits that rule, its verdict, or either marker: it adds a different guard and a different run, and says so.

## What happened (facts, committed unchanged)
- v18 top-up, LR 5e-5: stopped at step 200, old-valid (150-row slice) eval_loss **0.08805** > 0.0866 (marker commit `fe95a706`, mirror `23f7fbab`).
- Diagnostic `topupdiag1` (report committed unchanged, `355d643`): the 150-slice rise is 61.4% from the 29 CONFLICT rows (the rule needed 75%), so the verdict was FORGETTING. The 121 CLEAN rows (flagged mechanically before any loss, flag file sha256 `5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145`) rose only **0.04954 -> 0.05835 (+0.0088)**; the 300 NEW v18 valid rows **improved 0.06393 -> 0.03881**.
- The ONE restart (LR 2e-5, `checkpoints_v18b/`): stopped at step 200, old-valid eval_loss **0.09254** > 0.0866 (record: `eval/results/topup_v18b_stop_marker_2026_12_13.json`, stop commit `65d50948`, mirror `c7d87656`). Per the 2026-12-13 addendum there is **no v18b candidate**.

## Evidence for the correction (stated as the founder's reasoning, not a new measurement)
Two runs stopped at step 200, and the LOWER learning rate moved the old-valid loss MORE (0.0925 vs 0.0881): the rise is driven by the data's direction (v18 rules vs old-valid answers that contradict them), not by step size. The full-slice guard cannot separate intended change from forgetting; the CLEAN rows can.

## The new forgetting guard (replaces the full-slice guard for THIS run only)
- **Stop if the eval_loss on the 121 CLEAN rows of the stop slice exceeds 0.0695** (CLEAN ckpt-1400 mean 0.04954 + 0.02, the original rule's margin; 0.0695 is the founder's figure, 0.00004 below the exact 0.069539), evaluated every 200 steps. Checkpoint-200 is already at 0.05835 on these rows, so it passes.
- **Information only (never a stop decision):** the mean loss on the 300 NEW v18 valid rows (the topupdiag1 sample, ids sha256 pinned in the notebook) is logged at every eval and written to `info_evals.json` and into any stop marker.

## The run
- **RESUME the LR 5e-5 run from its checkpoint-200** (Hub commit `23f7fbab55021ce503e8b85eeb46a6da3e01e387`, byte-checked before use; optimizer and cosine schedule continue), same dataset (sha `2928ea8c55b5`), writing to `checkpoints_v18/` and `adapter_v18` only.
- **The v18 step-200 marker is cleared ONLY via `docs/decisions/2026-12-12_topup_marker_clearance.json`** (`recorded_by: founder`, naming THIS file's sha256); the notebook moves the marker to `checkpoints_v18/stop_rule_step200_cleared.json` in one commit and refuses without that file. **The v18b marker is left in place.**
- Notebook: `qwen17_kaggle/topup_resume_clean_qwen17.ipynb`, regenerated for this guard. NOT run; the founder starts it.

## Candidate rule
If the CLEAN guard stops at step N: the candidate for plan steps 3-4 is the **step N-200 checkpoint, pinned by the Hub commit sha of that mirror** (a stop at step 400 therefore gives checkpoint-200, `23f7fbab`). If the run finishes: the **final checkpoint**. **No further retries in this round.**

## Unchanged and binding
Stage 2 rules, bars, suites and judge exactly as signed (2026-12-09 and T1/P1/P2); merge + requant per the step-3 pre-registration. R50 gate state for sha `2928ea8c55b5` is untouched. Nothing here deploys.

## Honest limits (stated before the run)
- **This guard was chosen after seeing the diagnostic's numbers.** The CLEAN/CONFLICT flags themselves were fixed before any loss, but the decision to rely on the CLEAN rows alone is post hoc. It is recorded as a founder override with its reason, and its threshold is the original margin, not a looser one.
- A CLEAN-row guard sees only the old rows the audit calls clean; forgetting on old behaviour the audit cannot see shows up here only if it moves those 121 rows. The 300 new rows are information, not protection.
- The old-valid (150-slice) loss will very likely stay above 0.0866 if this run goes on; that is expected under this decision and is logged (the worker prints the guard's own eval_loss; the 150-slice number is not computed in this run).
