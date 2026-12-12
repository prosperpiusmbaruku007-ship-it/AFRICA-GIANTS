# STAGE 2 on the MERGED W4A16 model (plan step 4; prepared 2026-12-12; NOT RUN; the rules, bars, suites, judge and the rebalanced 2-GPU split are UNCHANGED from `docs/kaggle_stage2_steps_2026_12_10.md`)

The only new thing is the serving mode **`vllm_merged`** of `qwen17_kaggle/eval_qwen17.ipynb`: vLLM loads ONE merged, W4A16-quantized checkpoint (the step-3 model) with **no adapter and no LoRA anywhere**, float16 on the T4s (`MarlinLinearKernel`, shown by `requant_check2`), guided JSON as before, `chat_template_kwargs={"enable_thinking": False}` exactly as before (rule T1 unchanged). Import the notebook fresh (7 cells: the last block of cell 3 checks the merged model).

## Settings
Same as the stage-2 doc: **GPU T4 x2**, **Internet On**, no persistence, secrets **`AFRICA_GIANTS`** and **`OPENROUTER_API_KEY`** (both attached before Run), input dataset **`qwen17-v18-full`** (the cleared v18 bundle: `valid.jsonl` and `training_receipt.json`; this stage reads no train rows).

## Cell 1: the ONLY edits
```
STACK            = "vllm_merged"
ADAPTER_REPO     = "prospAprospA007/africa-giants-adapter-v17"        # unchanged
ADAPTER_SUBDIR   = "adapter_v18"                                        # the SAME values you put in the step-3 notebook
ADAPTER_REVISION = "<the 40-hex adapter revision of step 3>"
MERGED_REPO      = "prospAprospA007/africa-giants-v18-w4a16"          # unchanged
MERGED_REVISION  = "<the 40-hex revision step 3 printed after 'model uploaded in ONE commit'>"
LABEL            = "qwen17_v18"                                         # a NEW label: each hold-out is scored ONCE per label (do not reuse qwen17_final)
```
Leave everything else (`VLLM_VERSION = "0.33.0"`, the suites, `RUN_JUDGE = True`). Then **Save Version > Save & Run All (Commit)**.

## What is new in the log
- **Cell 3** (unchanged) downloads the ADAPTER only to check it against the cleared bundle (`adapter r = 32 alpha = 64`, `dataset sha256 matches the training manifest`); it is not used for serving.
- **Cell 3, last block (new):** `merged model OK: variant b, fallback used: False, adapter <12 hex>, dataset sha <12 hex>`. It REFUSES, with a message naming the cause, when: `MERGED_REVISION` is empty or short; the model has no `requant_provenance.json` (it was not built by the step-3 notebook); the provenance names another adapter repo / subfolder / revision or another dataset sha256 than the pins and the attached bundle; `config.json` has no 4-bit `quantization_config`; or an adapter file sits in the model folder. Nothing is served from a model that was not built from this adapter on this dataset.
- **Cell 4:** `STACK vllm_merged | vLLM + the MERGED, W4A16-quantized Qwen3-14B ...`.
- **Cell 5:** `started vllm_merged on GPU 0 [...]` and `... on GPU 1 [...]`; each worker log shows the vLLM start, then `model loaded in S s (vllm_merged)` and the `MarlinLinearKernel` line.
- **Cell 6:** the judge and the decision table exactly as before (T1 first, then P1 / P2, S, V, Q rules). `eval_report.json` now records `merged_repo`, `merged_revision` and the model's provenance.

## Estimate
About **4.7 h** (the rebalanced stage-2 figure) plus a few minutes for the 10 GB model download; the notebook stops waiting at 9.5 h. Nothing is deployed on any outcome; a NO-GO keeps the live system.

## After the run
`python scripts/qwen17/fetch_run_report.py qwen17_v18_vllm_merged`; I commit it unchanged first, then read every changed row (R12b, R38).
