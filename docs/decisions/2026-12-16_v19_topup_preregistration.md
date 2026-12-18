# v19 top-up: PRE-REGISTRATION (founder-approved design, 2026-12-16; recorded BEFORE the notebook is regenerated and before any run)

Nothing here runs. The training gate is REFUSED until the founder's verdicts on the new random 30 are recorded (R50); the notebook is regenerated only after `python scripts/qwen17/v19_finish.py gate` is exit 0 on this exact dataset sha.

## Dataset
`datasets/qwen17_v19`, sha256 `df6c3a38e65c5389039d1af8659350ef9a72f07905fc106b98259d7b4ea75da8` (**amended 2026-12-17 (step 5g) after the founder's re-approval of three statements (`wcf_earnings_basis`, `fixed_term_contract_breach_compensation`, `vat_return_due_and_payment`); the earlier shas 951fb675c326, be0aa1ba6a16 and 41f3c675ca49 are superseded**): train 6,413 / valid 5,039 = 11,452 rows; audit A1-A23 0 failures; abstain share of train answers 16.8%. The train file is the same size to within 4 rows (6,413 rows, about 401 steps), so the run design and the hours estimate below are unchanged. A rebuild voids this record and the gate.

## The run (founder's decision, applied as written)
- **Start:** `prospAprospA007/africa-giants-adapter-v17`, subfolder `adapter_v18`, revision `53a13b42458f7a7b4ecdca7faef0d64d1831a237` (the v18 final candidate; record `2026-12-14_v18_candidate.json`). Byte-checked against the candidate file before use.
- **Optimiser:** LR 5e-5, 1 epoch over the train file (about 401 optimizer steps at batch 16), **fresh optimizer** (weights only), same LoRA rank 32 / alpha 64, cosine with warm-up as in v18.
- **Writes only** `checkpoints_v19/` and `adapter_v19` in the adapter repo. `adapter_v18`, the v17 final, `checkpoints_v18/` and every marker file are never written.
- **Stop rule (the CLEAN-slice guard of `2026-12-13_topup_guard_correction.md`, unchanged):** every 200 steps, eval_loss on the **121 CLEAN rows** (flag file `eval/results/topup_stop_conflicts_2026_12_12.json`, sha256 `5a7138e6611633dfd33ddeb53e980294a335a75de482ec91febc71242e772145`; the rows are v17 valid rows and are all still in the v19 valid file). **Stop if eval_loss > 0.0695.** Evals at steps 200, 400 and at the end.
- **Candidate rule:** if the guard stops at step N, the candidate is the **previous checkpoint** (a stop at 200 means the start checkpoint, adapter_v18); if the run finishes, the **final checkpoint**. No retry in this round.
- **Information slice (never a stop decision):** a **pinned sample of 300 NEW v19 valid rows** (rows with id `q19_*` in `valid.jsonl`, both kinds), drawn with `random.Random(20261217).sample` over the ids sorted ascending; the ids' sha256 is pinned in the notebook and logged with every eval, like the v18 info slice.
- **Honest limit, stated before the run:** the CLEAN guard sees only the old rows the audit calls clean; forgetting the audit cannot see shows up there only if it moves those 121 rows. v18 ended at 0.05978 on them (margin 0.00972).

## Projected Kaggle hours (an estimate from the v18 design's measured basis, not a measurement)
6,409 rows x about 450-570 tokens = about 2.9-3.7M tokens; at 184-210 tok/s (2 x T4, DDP) that is **3.8-5.7 h of training**, plus about 0.5 h to load and mirror, plus three small evals: **about 4.3-6.2 h**, one session. R46: the founder's OK on the estimate is the starting condition; R48: this is the single window for the v19 package.

## After the run (unchanged, not part of this approval)
Stage 2 ONCE on `vllm_awq` with the item 2/3/4 configuration of `2026-12-15_round_v19_plan.md`; nothing deploys without the founder's GO.


## Amendment 2026-12-17 (the dataset pin only; NO design change)
After the founder's step 5h verdict (all 30 rows approved, sha `c5ce0c9b79b2`; sealed overlap check flagged 0) the pinned dataset is **`c5ce0c9b79b2a9b5e338668d547d341b8a32f6bc4b5d4116df07b6fbb29c7ab2`** (train 6,413 / valid 5,047 = 11,460 rows; audit A1-A24 0 failures); the sha `df6c3a38e65c` above is superseded. Every other term above is applied as written. **Exact step count, measured offline:** 6,413 train rows, 0 dropped at MAX_SEQ 2560, 3,292,641 tokens, **401 optimizer steps** (as pre-registered); about 4.9-5.5 h. Notebook `qwen17_kaggle/topup_v19_qwen17.ipynb`, steps `docs/kaggle_topup_v19_steps_2026_12_17.md`. The worker's top-up path guard now also allows exactly `checkpoints_v19/` and `adapter_v19` (the v18 notebooks were regenerated only to carry the updated embedded worker; their behaviour is unchanged).
