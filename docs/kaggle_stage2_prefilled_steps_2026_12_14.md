# STAGE 2, ONCE (prepared 2026-12-14; NOT RUN): two pre-filled notebooks, ONE of which you run

Rule (committed first): `docs/decisions/2026-12-14_stage2_route_preregistration.md`. **If the streaming-save attempt (`requant_qwen17.ipynb`) UPLOADED the merged model -> run `eval_merged_qwen17.ipynb`. If it failed anywhere -> run `eval_vllm_awq_qwen17.ipynb`. Never both, and no choosing the better result:** each notebook refuses to start when the other stack's report for label `qwen17_v18` already exists in the -smoke repo.
All stage-2 rules, bars, suites, the judge, T1 / P1 / P2 and the rebalanced 2-GPU split are UNCHANGED (`docs/kaggle_stage2_steps_2026_12_10.md`, `docs/kaggle_stage2_merged_steps_2026_12_12.md`). Both are the same 7 cells as `eval_qwen17.ipynb` (same pins) with cell 1 filled and one block appended to cell 3.

## Settings (both)
**GPU T4 x2, Internet On, no persistence**, secrets **`AFRICA_GIANTS`** and **`OPENROUTER_API_KEY`** both attached before Run, input dataset **`qwen17-v18-full`**. Estimate about **4.7 h** (+ ~10 GB model download for the merged one); the notebook stops waiting at 9.5 h. Then Save Version > Save & Run All (Commit).

## `eval_vllm_awq_qwen17.ipynb` (STACK `vllm_awq`): nothing to edit
Pre-filled: `STACK = "vllm_awq"`, adapter repo `prospAprospA007/africa-giants-adapter-v17`, `ADAPTER_SUBDIR = "adapter_v18"`, `ADAPTER_REVISION = 53a13b42458f7a7b4ecdca7faef0d64d1831a237`, `LABEL = "qwen17_v18"`. vLLM 0.33.0 serves the public Qwen3-14B-AWQ with the v18 LoRA on top (the current production stack).

## `eval_merged_qwen17.ipynb` (STACK `vllm_merged`): ONE value is missing until the upload exists
Pre-filled like the above with `STACK = "vllm_merged"`, but **`MERGED_REVISION = ""`**: the 40-hex revision does not exist until the step-3 notebook uploads the model, and the notebook REFUSES an empty one. After the upload, tell me the revision the notebook printed ("model uploaded in ONE commit ... <40-hex>") and I regenerate and commit it (`python scripts/qwen17/make_eval_notebook.py merged --merged-revision <sha>`), or paste it into cell 1 yourself. Cell 3 then downloads the model at that revision and REFUSES unless `requant_provenance.json` names the same adapter repo / subfolder / revision and dataset sha256 as the pins and the attached bundle, `config.json` has a 4-bit `quantization_config`, and no adapter file is in the folder.

## After the run
`python scripts/qwen17/fetch_run_report.py qwen17_v18_vllm_awq` (or `..._vllm_merged`); I commit it unchanged first, then read every changed row (R12b, R38).
