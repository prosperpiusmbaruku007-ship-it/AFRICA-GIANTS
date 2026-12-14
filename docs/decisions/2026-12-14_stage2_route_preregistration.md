# Stage 2 runs ONCE, on one route chosen BEFORE the merged attempt (founder decision 2026-12-14, pre-registered before any run)

**Context.** Step 3 (merge + re-quantize) STOPPED twice (report `requant_v18_20261214T182307Z`, committed unchanged `3965efd`: swapon refused, save-path peak RSS 6.18 GB at 1 layer and 7.86 GB at 2, projected 71.7 GB vs 32 GB). The founder authorises ONE more attempt at the merged route TONIGHT with a save that can never hold two copies (`2026-12-14_requant_streaming_save.md`). Kaggle quota left about 10 h.

## The rule (fixed now, before the attempt runs)
1. **If the streaming-save attempt UPLOADS the merged model** (the notebook reached its upload cell: quantize finished and finite, packed, the packed model loaded in vLLM on the T4 and generated one reply, provenance written, model uploaded in ONE commit): stage 2 runs ONCE, on **`STACK = vllm_merged`** (`qwen17_kaggle/eval_merged_qwen17.ipynb`, pinned to that repo revision, provenance-checked).
2. **If the attempt fails at ANY point** (SAVE PRE-FLIGHT FAILED, SAVE WOULD OOM, a failed write / pack / vLLM load, a non-finite layer, the 3 h cap, an upload failure, anything else): stage 2 runs ONCE, on **`STACK = vllm_awq`** (the public Qwen3-14B-AWQ base + the v18 adapter `53a13b42458f7a7b4ecdca7faef0d64d1831a237`, subfolder `adapter_v18`, the current production serving stack) (`qwen17_kaggle/eval_vllm_awq_qwen17.ipynb`).
3. **NEVER BOTH, and no choosing the better result.** Whichever route 1 / 2 selects is the only stage-2 run on this adapter; its result is the result. A second stage-2 run on the other stack is a new decision, not an option held in reserve. The two notebooks refuse mechanically: each checks the -smoke repo for a stage-2 report of the other stack (label `qwen17_v18`) and refuses to start if one exists.
4. **Unchanged and binding:** all stage-2 rules, bars, suites, the judge and the T1 / P1 / P2 rules exactly as signed (`2026-12-09_post_training_rules.md`, `2026-12-10_stage2_override_and_safety_bars.md`, `eval/safety_probe/BARS.json`); the rebalanced 2-GPU split; a NEW label (`qwen17_v18`), each hold-out scored once per label. A NO-GO keeps the live system. Nothing deploys.

## What is NOT decided here
Whether the merged model, if built and evaluated, becomes production: that is a stage-2 decision-table outcome plus the founder's deploy call, as before. This note decides only which stack the single stage-2 run uses.

## Honest limit
`vllm_merged` and `vllm_awq` are different serving systems (a merged W4A16 model vs a public AWQ base with a LoRA on top), so their results are not interchangeable evidence about the adapter; that is why the route is fixed in advance and the run is not repeated on the other one.
