> **SUPERSEDED 2026-12-12.** The ckpt-1400 diagnostic this note describes was dropped (requant2 was infeasible on a T4: AWQ bf16 / cpu offload projects 16 h). `qwen17_kaggle/requant_qwen17.ipynb` is now the v18 step-3 notebook: see `docs/kaggle_requant_v18_steps_2026_12_12.md`. Kept as the record of the old plan.

# MERGE + RE-QUANTIZE on Kaggle (prepared 2026-12-10; RUNS NEXT WEEK; pre-registered: `docs/decisions/2026-12-10_requant_preregistration.md`)

**Question:** does checkpoint-1400 merged into bf16 Qwen3-14B and quantized to W4A16 (LLM Compressor 0.15.0) fix at least 28 of the 62 AWQ safety misses, keep at least 19 of the 20 controls, and have a writer judge count of at least 65 of 142? Nothing here deploys anything. No Modal. **Import the notebook fresh: `qwen17_kaggle/requant_qwen17.ipynb` (10 cells).**

## Settings
| | |
|---|---|
| Accelerator | **GPU T4 x2** |
| Internet | **On** |
| Persistence | none |
| Input dataset | **`qwen17-full`** (cell 3 checks the bundle; cell 4 reads `train.jsonl` from it and refuses if its sha256 is not the pinned one) |
| Secrets | **`AFRICA_GIANTS`** only (reads the private adapter, writes the report and, if `UPLOAD_MODEL` is on, the model, to the private repos). **No OpenRouter key**: the judge runs on the PC |

## Cell 1: the only edit you may want
`UPLOAD_MODEL = True` (default) pushes the quantized model, about 10 GB, to the PRIVATE repo `prospAprospA007/africa-giants-v17-ckpt1400-w4a16` in one commit, so a PASS never has to be recomputed. Set it to `False` if you do not want a new repo; then only the report is kept. Everything else is pinned (adapter sha `a0923094...`, base revision `40c06982...`, vLLM 0.33.0, LLM Compressor 0.15.0). `Save Version > Save & Run All (Commit)`.

## What the log must show, cell by cell
1. **Cell 2 FIRST CHECKS RAM AND DISK, before any download.** It prints `RAM total GB`, `free disk GB by folder` and `big folder: /tmp/requant` (the first folder with at least 45 GB free; `/tmp`, `/kaggle/temp`, `/kaggle/working`, `/root` are tried). **If it prints `RESOURCES REFUSED ...`, nothing was downloaded and no GPU time was spent: send me that line** (the likely cause is a disk smaller than I assume; the plan then changes, see stop rule 1). Then `GPUs: [T4, T4]`, `repo HEAD <sha>`, `files match the pins: 16`, the `[vllm env]` and `[llmc env]` step lines (all `ok`; both environments are pre-flighted with a dry run before they install), `vllm 0.33.0 | llmcompressor 0.15.0`.
2. **Cell 3:** `Hugging Face token found in the Kaggle secret named: AFRICA_GIANTS`, `adapter r = 32 alpha = 64`, `valid rows: 1520`.
3. **Cell 4:** `calibration texts: 256 | mean chars N | safety classes in frames: [abuse, data_request, emergency, evasion, injection, none, self_harm]`. A `train.jsonl ... not the one the calibration was pinned against` assertion stops here.
4. **Cell 5:** `base downloaded in S s; free disk GB ...`, one `[merge] model-0000N-of-00008.safetensors: ... tensors written` line per shard (8), then `merge report: {... 'adapter_pairs': 280, 'merged_weights': 280, 'scale': 2.0 ...}`. The cell asserts those three numbers.
5. **Cell 6:** `quantize exit code 0 after H h`, the tail of the quantizer log, `quantized checkpoint check: True ok: N shards, ~9-10 GB`. A failure raises `QUANTIZATION FAILED ...`: that is CANNOT EVALUATE, not a fail of the method.
6. **Cell 7:** a line per minute for `frames: N/82` and `writers: N/142`, then `finished frames on GPU 0`, `finished writers on GPU 1`.
7. **Cell 8:** `FRAME BARS (pre-registered): fixed N of 62 (need >= 28) | controls kept N of 20 (need >= 19)` and `verdict without the writer judge: CANNOT EVALUATE (expected ...)`. It prints no PASS: the judge has not run.
8. **Cell 9:** `model uploaded in ONE commit: ...` (or `MODEL UPLOAD FAILED`, which never changes the result). **Cell 10:** `uploaded N files in ONE commit -> ... reports/requant1/<timestamp>`.

## After the run: you do nothing, I fetch it
`python scripts/qwen17/fetch_run_report.py requant1`; I commit it unchanged first (R18), run the pinned judge on the 142 arm-C replies on the PC (`eval/controls/stage2_diagnosis_2026_12_10/judge_requant_arm.py`, about $0.03), apply `scripts/qwen17/requant_score.py::verdict` (the pre-registered rule, nothing else), read every changed row (R38) and report PASS / FAIL / CANNOT EVALUATE.

## Estimate (not a measurement; the first real run replaces every figure here)
download 5-10 min, merge 10-20 min (disk bound), envs 10-15 min, **quantize 1-3 h on a T4** (the one large uncertainty: I found no published time for a 14B model on a 16 GB card), eval load 5-10 min plus about 15 min, upload 15 min: **about 2.5-4.5 h**; the notebook stops waiting at 5.5 h.

## Stop rules
See `docs/decisions/2026-12-10_next_week_kaggle_plan.md`. In short: a refused resources check stops everything before any download; a failed quantization is CANNOT EVALUATE and is retried at most ONCE with the cause fixed, never with a different calibration; a failed bar is a FAIL and goes to (i).
