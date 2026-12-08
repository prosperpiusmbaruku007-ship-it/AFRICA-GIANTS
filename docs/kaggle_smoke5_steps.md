# Smoke #5 (2026-12-08): DDP across both T4s via `torch.distributed.run`, short prompts. Plain-Python cells only.

Smoke #4 failed at launch: `accelerate.notebook_launcher` refused because the notebook process had imported bitsandbytes (and touched CUDA). The notebook now never imports torch / transformers / peft / bitsandbytes / accelerate and never
calls torch.cuda in the notebook process: it probes the GPUs with `nvidia-smi`, writes the training worker (`scripts/qwen17/train_worker.py`, embedded in the notebook with its sha256) to `/kaggle/working/train_worker.py`, and runs
`python -m torch.distributed.run --standalone --nproc_per_node=2 train_worker.py --config worker_config.json` as a separate process, streaming its log (also saved as `worker.log`). Kept: reply-only loss, 8 micro-batches per rank
(16 rows per optimizer step), rank-0-only checkpoint mirroring and upload, session-limit stop synchronised across ranks, resume (tested in a FRESH model), per-GPU VRAM peaks, a smoke report merged from both ranks,
`PARALLEL = "split"` / `"single"` fallbacks.

The 200-row bundle is `scratch/kaggle_bundle_smoke5/` (train.jsonl, valid.jsonl, training_receipt.json): built from the SHORT-PROMPT dataset (rows average about 507 tokens), so the speed measured is the real one. Smoke-only
(`SMOKE_ONLY_NOT_CLEARED`): accepted in MODE = "smoke" only, never uploads, needs no HF token.

## Steps
1. Kaggle > Datasets > New Dataset. Upload the 3 files from `C:\Users\jhjh\AFRICA-GIANTS\scratch\kaggle_bundle_smoke5\`. Title it `qwen17-smoke5` (the path must contain "qwen17"). Create (private). (You may delete `qwen17-smoke4`.)
2. Kaggle > Code > New Notebook > File > Import Notebook > upload `qwen17_kaggle/train_qwen17.ipynb` from the repo (7 cells; cell 4 holds the embedded worker). Do NOT reuse the notebook from smoke #4.
3. Right panel: Session options > Accelerator **GPU T4 x2**; Internet **On**; Persistence **No persistence**. Add Input: `qwen17-smoke5` only.
4. Cell 1 stays `MODE = "smoke"` and `PARALLEL = "ddp"`. Run > Run All. If cell 2 prints "installing:", just let it finish: no restart is needed now, because the training runs in a fresh process.
5. Cell 5 prints `LAUNCH: ... torch.distributed.run ...` and then the worker's log (both ranks interleaved). Loading the model happens twice per GPU (the second, fresh load is the resume test). Allow about 25 minutes.
6. Wait for `SMOKE PASS` or `SMOKE FAIL`, then copy the whole `SMOKE REPORT` block to me (or `smoke_report.json` and `worker.log` from the Output tab).

## What to read
- `vram_peak_gb_per_gpu` (gpu0, gpu1) and `vram_reserved_gb_per_gpu`: BOTH well under 15 GB. `vram_peak_gb_max` is the one that matters.
- `sec_per_optimizer_step`, `tokens_per_sec`: smoke #3 (split, long prompts) was 219.9 s and 108 tok/s; the rows are now about a third as long, so compare tokens/s, not seconds. Ideal DDP is about 217 tok/s.
- `hours_1_epoch`, `full_run_hours`, `weeks_of_quota_needed`: the notebook's projection from the 200 smoke rows against the full 13,454 (target: 2 epochs within 30 h).
- `resume_ok: True`, `loss_finite: True`, `avg_tokens_per_row` about 507.

## If DDP fails
Set `PARALLEL = "split"` in cell 1 and run again (one process, layers spread over both T4s, as in smoke #3), and send me the last 40 lines of the log (the notebook prints them on a non-zero exit). If the DDP run hangs after both ranks have loaded, send the log as it is; do not change anything else.
