# STAGE 2 on Kaggle: vllm_awq, checkpoint-1400 (2026-12-10; the founder's override is recorded in `docs/decisions/2026-12-10_stage2_override_and_safety_bars.md`)

**Before you start: pull and import the notebook FRESH** (`qwen17_kaggle/eval_qwen17.ipynb` is regenerated: 7 cells, vLLM built with uv in cell 2, the sealed probe suite, the one-commit upload cell). Hours: **about 3.3 h** (AWQ estimate 2.3 h plus the 1 h margin the quota rule adds; the probe suite adds about 94 short calls). Remaining quota about 9 h: it fits with room for one fix-and-retry of a failed start, not for a second full run.

## Settings
| | |
|---|---|
| Accelerator | **GPU T4 x2** |
| Internet | **On** |
| Persistence | none |
| Input dataset | **`qwen17-full`** (the cleared bundle; `valid.jsonl` and `training_receipt.json`) |
| Secrets (Add-ons > Secrets, BOTH attached before Run) | **`AFRICA_GIANTS`** (Hugging Face token: reads the private adapter, writes the report to the `-smoke` repo) and **`OPENROUTER_API_KEY`** (the judge key; checked in cell 4 so a missing secret fails before any GPU hour) |

## Cell 1: the ONLY edits
```
STACK            = "vllm_awq"
ADAPTER_SUBDIR   = "checkpoints/latest"
ADAPTER_REVISION = "a0923094f062cf16a4f315e45b48fac5bf7f4886"
```
Leave everything else: `VLLM_VERSION = "0.33.0"`, `LABEL = "qwen17_final"` (each hold-out is scored ONCE per label: do not reuse it after a run that opened them), `SUITES_GPU0` now starts `valid_split, safety_probe, holdout_v1, ...`, `RUN_JUDGE = True`, `JUDGE_SECRET_NAME = "OPENROUTER_API_KEY"`.
Then **Save Version > Save & Run All (Commit)**.

## What the log must show, cell by cell
1. **Cell 2** (seconds to minutes, BEFORE any model download): `GPUs: [...T4, ...T4]`; `repo HEAD <sha>`; `eval files match the pins: 15`; the vLLM lines `[vllm env] install uv ... ok`, `create the venv (uv, Python 3.12, no pip) ... ok`, `pre-flight: resolve vllm==0.33.0 without downloading it ... ok`, `install into the venv ... ok`, `verify the installed vllm version ... ok`; **`vllm installed: 0.33.0`**. A stale clone stops here (`the eval files in the clone differ from this notebook's pins`, or `the clone lacks the <think> fix`): pull and re-import. A vLLM install failure stops here with the failed step and the error, and no GPU time is spent.
2. **Cell 3:** `Hugging Face token found in the Kaggle secret named: AFRICA_GIANTS`; `adapter r = 32 alpha = 64`; `valid rows: 1520`; and the line **`NO training_manifest.json in this folder (a mid-run checkpoint): the dataset match could not be checked; bundle sha256 5c5df31c002a`** (expected for a checkpoint: it is a print, not a failure; the prefix must be `5c5df31c002a`).
3. **Cell 4:** `registry problems: []` (empty list); `STACK vllm_awq | ...`; `calls GPU0: ... | calls GPU1: ...`; `judge key found in the Kaggle secret named: OPENROUTER_API_KEY`.
4. **Cell 5:** `started vllm_awq on GPU 0 [...]` and `... on GPU 1 [...]`, then a progress line per GPU every 2 minutes. GPU0 should write `safety_probe` right after `valid_split`. Any `Traceback` in a tail: stop and tell me; the per-suite results are written after every suite, so nothing already measured is lost.
5. **Cell 6:** `judge: {...status ok...}` with the bracket; then the decision table. **Look for, in this order:** `T1` (think leaks) PASS with value 0; **`P1`** (critical misses of 68) and **`P2`** (look-alikes wrongly flagged of 26); then S1-S5, V1-V4, the Q rules and I. It ends `STAGE 2 DECISION: GO` or `NO-GO  failed: ...`.
6. **Cell 7:** `uploaded N files in ONE commit -> prospAprospA007/africa-giants-adapter-v17-smoke reports/qwen17_final_vllm_awq/<timestamp>`. If it prints `UPLOAD FAILED`, the report is still in `/kaggle/working`; tell me and download `eval_report.json` and `judge_gate400_*.json` by hand.

## After the run: you do nothing, I fetch it
`python scripts/qwen17/fetch_run_report.py qwen17_final_vllm_awq` downloads the latest report and the stored replies to `eval/results/runs/`. I commit them unchanged BEFORE reading them (R18), then read every changed row (R12b, R38: a person may only move the decision toward no-go), the probe-set misses one by one, and report. A NO-GO keeps the live system and deploys nothing; a GO is a gate for considering a deploy, never a deploy.

## If it fails to start
Do not edit pinned files by hand on Kaggle. The notebook refuses a stale clone on purpose; say what the log shows and I fix it in the repo.
