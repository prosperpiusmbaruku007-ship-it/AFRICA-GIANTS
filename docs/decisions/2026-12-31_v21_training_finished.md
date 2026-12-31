# v21 training finished; the final adapter is pinned for the DEV check

**Founder with the advisor, 2026-12-31.** Numbers as relayed; stored in `eval/results/v21_training_result.json`.

| | |
|---|---|
| Steps | 1,900 of 1,900, 2 epochs, no stop rule fired |
| Final adapter | `prospAprospA007/africa-giants-adapter-v21`, folder `adapter_v21` |
| Revision | `0a7bb1c3d7782880e02ad2791f78503aa9845ef7` |
| Weights sha256 | `41a949549fbedbd28d1a2a96a146f00f0f882992e7a2d555cf45182de07663e6` |
| eval_loss | lowest 0.31764 (step 900); peak 0.37344 (step 1100, +17.6%); final 0.35953 (+13.2%) |
| CLEAN slice loss, reported only | best 0.08787 (step 900); final 0.11212 |
| train_loss | 0.01164 |
| GPU peak | 12.16 GB |
| Speed | 36.2 and 41.4 s a step |

**The FINAL adapter is the one evaluated.** No checkpoint is chosen by its loss, although eval_loss was lowest at step 900.

## Read against the signed stop rules
- (i) no loss was not a number: no rule fired.
- (ii) more than 25% above the lowest eval_loss at two evals in a row: the peak is +17.6%.
- (iii) training loss at step 100 below 1.0: that value was not relayed; the run would have stopped there.
- 1,900 steps is what 15,200 rows, 2 epochs and 16 rows a step give.

**The CLEAN slice** ended at 0.11212, above 0.0695, v20's own margin. The signed plan reports this number and makes no rule of it, because a fresh model has no v20 baseline. Quality is the DEV check's question.

## Pinned
`kaggle/RUN_V21_DEV_CHECK.md` carries the revision and the weights hash. MODE stays `smoke`; the founder changes it to `full` only after the smoke passes. The full check also refuses a folder whose own manifest does not say FINAL.

## Hours for the DEV check (estimate)
Measured on v20's stage 2, one GPU: 476 writer replies in 473 s (0.99 s each); 5,047 mixed replies in 6,521 s, which gives 2.07 s a frame; model load 199 s; everything outside the GPU work, judge included, 11 to 12 minutes.

| FULL, both GPUs working at once | minutes |
|---|---|
| set-up: install and download | up to 12 |
| model load | 3-4 |
| 690 writer replies and 135 frames per GPU | 16-21 |
| 981 forward passes per GPU (at most the cost of a whole reply) | up to 16 |
| judge: 957 replies and 36 planted ones, five votes each | up to about 25 |
| **total** | **about 60-75; plan 1.5 h** |

The smoke takes about 15-25 minutes (its measuring part took 4). **Smoke and full together: about 1.5 h, at most about 2 h of session.** Kaggle's quota counts session time, so this fits in 6 h; it would still fit if each GPU were counted (about 4 h). Not measured: the judge's speed that day, and the forward passes.
**Stage 2 does not fit in what is left:** about 7.5 h.

## Stage 2
The generator takes these adapter pins and then waits for one thing: the DEV PASS (tested). The real notebook is not built, and the stage-2 pin file is not changed yet.
