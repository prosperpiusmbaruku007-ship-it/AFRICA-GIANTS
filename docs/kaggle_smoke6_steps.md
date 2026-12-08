# Smoke #6 (2026-12-08): DDP across both T4s, the resume test as a SECOND LAUNCH, the longest rows in the bundle. Plain-Python cells only.

Smoke #5 proved DDP: 10 optimizer steps at about 37.5 s/step (smoke #3: 219.9 s), loss 0.391 to 0.179. It failed only at the resume test, which loaded a SECOND model in the same two processes while model 1 and its optimizer were
still resident (14.3 GB on each T4: CUDA out of memory). Fixed:
1. **The resume test is a second `torch.distributed.run` launch** (fresh processes, empty GPUs, exactly like a new Kaggle session): phase A trains 12 steps and saves checkpoints; phase B loads the newest checkpoint and trains 2 more steps.
   A process never holds two models (a test pins this: each `run_*` function calls `build_model` once). `free_gpu()` (del, gc.collect, empty_cache) runs at the end of each phase as a safety net.
2. **The bundle carries the 20 LONGEST rows** of the final dataset (that fit MAX_SEQ 2560) plus random rows: 192 train rows = 12 optimizer steps = exactly one epoch, so every row, the longest included, is trained on once and the
   phase-A peak is the real worst case. Measured on the final dataset (Qwen3 tokenizer): the longest row is **1,078 tokens**, the top 20 run 964 to 1,078, **0 of 13,454 rows exceed MAX_SEQ 2560** (nothing is dropped), the average is 507.6.
   Long rows are therefore not an out-of-memory risk at this dataset; the smoke #5 OOM was the second model. If the phase-A peak on the longest rows still comes out within 5% of the GPU, the report prints a WARNING and the fix is
   to lower MAX_SEQ (e.g. to 1,280: still 0 rows dropped) before the full run.
3. **The projection uses measured tokens/s and the full dataset's real tokens:** hours = epochs x 6,829,674 tokens / measured tokens per second (the report also prints the step-based figure). At smoke #5's speed (16 rows x 511 tokens / 37.5 s = 218 tok/s)
   that is about 8.7 h per epoch and 17.4 h for 2 epochs.

The bundle is `scratch/kaggle_bundle_smoke6/` (train.jsonl 192 rows, valid.jsonl 20 rows, training_receipt.json; built from the FINAL dataset, dataset sha256 of the sources in the receipt). Smoke-only (`SMOKE_ONLY_NOT_CLEARED`): accepted in MODE = "smoke" only, never uploads, needs no HF token.

## Steps
1. Kaggle > Datasets > New Dataset. Upload the 3 files from `C:\Users\jhjh\AFRICA-GIANTS\scratch\kaggle_bundle_smoke6\`. Title it `qwen17-smoke6` (the path must contain "qwen17"). Create (private). Remove the older smoke datasets from the notebook's inputs.
2. Kaggle > Code > New Notebook > File > Import Notebook > upload `qwen17_kaggle/train_qwen17.ipynb` from the repo (7 cells). Do NOT reuse the smoke #5 notebook: it has the old resume test.
3. Right panel: Session options > Accelerator **GPU T4 x2**; Internet **On**; Persistence **No persistence**. Add Input: `qwen17-smoke6` only.
4. Cell 1 stays `MODE = "smoke"` and `PARALLEL = "ddp"`. Run > Run All.
5. Cell 5 prints `LAUNCH: ... torch.distributed.run ...` TWICE: the first launch is phase A (training; both GPUs), the second is phase B (resume, fresh processes). Each loads the model once; allow about 25 minutes in all.
6. Wait for `SMOKE PASS` or `SMOKE FAIL`, then copy the whole `SMOKE REPORT` block to me (or `smoke_report.json` and `worker.log` from the Output tab).

## What to read
- `phase_a_vram_peak_gb_per_gpu` and `phase_a_vram_reserved_gb_per_gpu` (gpu0, gpu1): the peak while training the longest rows. Both well under 15 GB. `resume_peak_gb_max` should be about the same (a fresh process).
- `smoke_longest_row_tokens` should read 1078 (the longest row was trained on), `full_rows_over_max_seq` 0.
- `resume_ok: True`, `resumed_from_step: 12`, `loss_finite: True`.
- `tokens_per_sec` (expect about 218), `hours_1_epoch`, `full_run_hours` (token-based), `full_run_hours_step_based`, `weeks_of_quota_needed`.

## If it fails
Send the last 40 lines of the log (printed on a non-zero exit). If phase A passes and phase B fails, send `worker.log`. Set `PARALLEL = "split"` only if DDP itself fails; do not change anything else.
