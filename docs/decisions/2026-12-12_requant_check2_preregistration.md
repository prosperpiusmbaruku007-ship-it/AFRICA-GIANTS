# requant check 2: pre-registration (founder, 2026-12-12). Written BEFORE the run and before any of its results.

## What the first check established (report `reports/requant_check/20261212T094143Z`, committed unchanged in `eval/results/runs/requant_check_20261212T094143Z/`)
- Both venvs see the T4s with torch 2.14.x+cu130 on driver CUDA 13.0: the "CPU compression" theory was wrong.
- The real 14B quantize was not broken, it was infeasible on a T4: AWQ's grid search on layer 0 ran 8.55 s/it for the attention mapping and 32.25 s/it for the gate/up mapping (n_grid 20, GPU 0 at 100%, peak 10.6 GB): about 16 h projected for 40 layers by the notebook's own arithmetic (`requant_timing.project_awq_layer` on those two lines). The 25-minute "stalled" rule fired at 10 minutes because the layer counter counts SUBGRAPHS started, not grid steps (subgraph 1 is the embedding, decoder layer j is subgraph j + 2).
- The tiny merge failed on a torchao 0.10.0 import error in Kaggle's default environment; vLLM loading of a W4A16 model on a T4 (compute 7.5, no Marlin) is therefore still UNPROVEN.

## The second check (`qwen17_kaggle/requant_check2_qwen17.ipynb`, 30-minute watchdog, T4 x2)
1. **Tiny end to end on Qwen3-0.6B** with torchao uninstalled: dummy-LoRA merge, W4A16 RTN quantize on the GPU, load in vLLM 0.33.0 on a T4, one reply, and the linear kernel vLLM chose. If the asymmetric W4A16 checkpoint does not load, the symmetric one is tried once.
2. **Timing on a 2-layer slice of the real Qwen3-14B** (real weights of layers 0-1, `num_hidden_layers = 2`), the real calibration settings (256 pinned texts, 2048 tokens, sequential pipeline), seconds per layer and "projected full 40-layer quantize" for:
   a. AWQ, bf16, activations offloaded to the CPU (today's baseline); b. AWQ, fp16, offload to CUDA (GPU 1); c. GPTQ W4A16, fp16, offload to CUDA; d. RTN W4A16 (no calibration).
   Each variant has a time cap; a layer not finished by its cap is PROJECTED from the mappings seen (completed mappings at their real time, the one in progress at s/it x 20, an unseen mapping at the dearest seen) and labelled a projection, never a measurement. The number of AWQ mappings per layer (3 for this model, the o_proj one being skipped under grouped-query attention) is assumed, not observed in full. inf/nan (an fp16 overflow) and out-of-memory are flagged.
3. **Decision rule (final for v18 step 3; no switching after quality results):** choose **AWQ** if its best eligible variant (a or b) projects <= 3 h for the full 40-layer quantize; else **GPTQ** if its projection is <= 3 h; else **RTN**. A variant that overflowed, ran out of memory or produced no projection is not eligible. Implemented as `scripts/qwen17/requant_timing.decide` and planted in `tests/test_requant_check2.py`.
4. Same watchdog (kills every child at 30 minutes), one-commit report upload (`python scripts/qwen17/fetch_run_report.py requant_check2`).

## What this does not decide
The quality of any variant (no bars are tested, nothing is evaluated), and whether the chosen method's checkpoint loads on a T4 at the 14B size (the tiny check proves the format and the kernel, not the scale).
