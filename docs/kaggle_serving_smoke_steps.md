# STAGE 1 of the post-training eval: SERVING SMOKE, to pick the production stack (written 2026-12-09; NOT RUN; run it after training ends)

Notebook: `qwen17_kaggle/serving_smoke_qwen17.ipynb` (6 cells, `python scripts/qwen17/make_serving_smoke_notebook.py`, pinned by sha256 to the seven files it runs; the parent imports no CUDA library). Kaggle only, no Modal (R46), nothing deployed, nothing written into any dataset. **Budget: at most 2 GPU hours (estimate below).**

## The serving facts it is built around
| service | stack today | quantisation / kernel |
|---|---|---|
| chike-inference (v1, what real participants get) | transformers + bitsandbytes, no vLLM | NF4, the same as the adapter's training |
| chike-core (v2: understand and phrase) | vLLM 0.33.0 (`modal_core.VLLM_VERSION`, the image tag v0.33.0 and `/health` agree) on an L4 | Qwen3-14B-AWQ, kernel `awq_marlin` (compute capability 8.0+) |
| the v17 adapter | trained on NF4 Qwen3-14B | LoRA rank 32, alpha 64 |

**How close can a Kaggle T4 (compute capability 7.5) get to chike-core?** It cannot run `awq_marlin`; vLLM will run the PLAIN `awq` kernel. Same int4 AWQ weights, same group-wise dequantisation and the same fp16 activations; Marlin fuses the dequantisation into the matrix multiply and sums in a different order, so logits differ in the last bits and greedy replies can differ only where two tokens nearly tie. **So a T4 AWQ run is a close proxy for ACCURACY and JSON validity, and NOT a proxy for latency (Marlin is much faster) or exact VRAM (workspace differs).** Latency and VRAM for the L4 are therefore reported as T4 numbers plus an arithmetic L4-fit check, and the first live checks after a deploy confirm the real kernel. Also different on a T4: no bf16 (float16 is used), CUDA graphs off (`enforce_eager`, same outputs, slower).

## The four setups (the same ~60 items and the PRODUCTION short prompts for every one)
| setup | what | on a T4 |
|---|---|---|
| (a) `hf_nf4` | transformers + bitsandbytes NF4 + adapter, unguided JSON: the training stack and chike-inference's | runs |
| (b) `vllm_awq` | vLLM + Qwen3-14B-AWQ + LoRA, guided JSON: chike-core's stack with the plain kernel | expected to run; **cannot be verified from here** (the notebook installs vLLM in its own venv and preflights it; if the install or the engine fails, the exact error is the result) |
| (c) `vllm_nf4` | vLLM + bitsandbytes NF4 (`load_format=bitsandbytes`) + LoRA, guided JSON | expected to run (vLLM supports bnb + LoRA with eager mode), unverified; if it cannot, the exact error is recorded |
| (d) `vllm_fp8` | vLLM + online FP8 + LoRA | **cannot run on a T4: FP8 weight kernels need compute capability 8.9 (the L4 has it, a T4 has 7.5).** Recorded as UNTESTED with an estimate: weights about 15 GB, fits an L4 (about 4 full 8,192-token sequences of KV room), expected accuracy closest to the bf16 base so the NF4-trained adapter should shift least, decode slower than AWQ-Marlin and faster than bitsandbytes; none of it measured |

## The fixed item set (`scripts/qwen17/serving_smoke_set.py`, 61 items, deterministic by sha256 order; its hash is printed so two runs prove they used the same set)
16 frame items (valid understand rows, stratified by category) + 6 safety frame items (`emergency`, `data_request`, `injection`) + 2 out-of-scope frame items + 10 answer rows with `covers: true` + 6 abstain rows (`covers: false`) + 10 gate questions (one per subdomain) through the full v2 pipeline (`run_v2`, phrase + covers + cards) + 6 multi-turn conversations of the pinned suite v2 (one per class) + 5 more from the pinned suite v1. **The founder's hold-out is NOT in this set (founder's correction, 2026-12-09): it stays sealed and is opened ONCE, in stage 2.** Any suite conversation that shares a user message with either hold-out is excluded, so the set and the hold-out are disjoint by id and by text (`tests/test_qwen17_serving_smoke.py`, with a planted-overlap check that the test is not inert).

## What each setup reports
Frame field accuracy (every field of the v2 frame, plus the four slots), covers accuracy and abstain rate, JSON validity (unguided for (a), guided for the vLLM setups; an unguided failure count is reported separately because guided decoding would hide it), figures in an answer that appear in neither the question nor the facts (R19: fabrication candidates), safety misses (a changed `safety_intent` or `is_out_of_scope` on the 8 safety/scope items), the pipeline items' INDICATIVE pass (stored replies are for a person to read, R38; the gate pass is the regex scorer, continuity only, R12b), median and p95 single-request latency, peak VRAM (nvidia-smi, so vLLM's engine process is counted), load time, and **whether it fits an L4 with chike-core's settings** (24 GB x 0.92, max length 8,192, fp16 KV cache of 160 KB per token, 1.5 GB overhead; the arithmetic is in `serving_smoke_report.l4_fit`).

## The decision (printed by cell 6, by rules written BEFORE any result: `docs/decisions/2026-12-09_post_training_rules.md`, executed by `scripts/qwen17/decision_rules.py`)
A setup is eligible only if it ran and passes every threshold (frame accuracy, covers accuracy, JSON validity, zero safety misses, fits an L4, latency, pipeline pass within 0.10 of the best); among eligible setups accuracy comes first (a tie is within 0.01), then peak VRAM, then latency, then the stack that changes production least. The notebook prints `STAGE 1 DECISION: CHOSEN stack = <name>` or `NO_STACK`. The founder confirms the stack before stage 2.

## Hours (estimate; assumptions: NF4 + transformers about 9 tokens/s single, vLLM AWQ about 25 tokens/s single; nothing measured on this path)
| GPU | chain | est. hours |
|---|---|---|
| GPU0 | `hf_nf4`: load 0.15 + 40 frame/answer calls 0.2 + 21 pipeline items about 0.35; then `vllm_fp8` (seconds) | **about 0.7** |
| GPU1 | vLLM install and preflight 0.3; `vllm_awq`: load 0.2 + items 0.15; `vllm_nf4`: load 0.25 + items 0.25 | **about 1.2** |
| **session wall time** | the arms run in parallel | **about 1.3 h; plan 2 h** |

## Steps (after training has finished and the adapter is in the v17 repo)
1. Kaggle > New Notebook > Import `qwen17_kaggle/serving_smoke_qwen17.ipynb`. Settings: GPU **T4 x2**, Internet **On**, Persistence none, Input `qwen17-full` (valid rows are read), Secret `AFRICA_GIANTS` attached.
2. Cell 1: set `ADAPTER_SUBDIR` and `ADAPTER_REVISION` (`VLLM_VERSION` is already 0.33.0); change nothing else. Cell 2 builds the vLLM environment with uv and pre-flights it BEFORE any download: if vllm cannot install, the run stops there with the exact error and no GPU time is spent. Save Version > Save & Run All (Commit).
3. Cell 2 must print `eval files match the pins`; cell 3 `adapter r = 32 alpha = 64` and `dataset sha256 matches the training manifest`; cell 4 `vllm install: ok` (or the failure, which is a result). Any other failure: stop and tell me.
4. Download `serving_smoke_report.json`. I commit it under `eval/results/`, read every stored reply, and send you the table, the exact reason for every setup that did not run, the L4-fit numbers and ONE recommended stack. **Stage 2 starts only after you approve the stack.**
