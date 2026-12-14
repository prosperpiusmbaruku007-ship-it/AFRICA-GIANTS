# MERGE + RE-QUANTIZE THE v18 ADAPTER on Kaggle (plan step 3; prepared 2026-12-12; NOT RUN; pre-registered: `docs/decisions/2026-12-12_requant_step3_preregistration.md`)

**Question this step answers:** does the v18 adapter merged into bf16 Qwen3-14B and quantized W4A16 (LLM Compressor 0.15.0, AWQ variant b, fp16, activations offloaded to cuda: the settings `requant_check2` measured) finish, finite in every layer, and load? It does NOT test any quality bar: stage 2 does. Nothing here deploys anything. No Modal. **The old ckpt-1400 diagnostic is dropped: the notebook has 7 cells and no eval cells.**
**Notebook:** `qwen17_kaggle/requant_qwen17.ipynb` (import it fresh).

## UPDATE 2026-12-14b (read first; supersedes the update below): the ONE more attempt, STREAMING save
See `docs/decisions/2026-12-14_requant_streaming_save.md` (and `2026-12-14_stage2_route_preregistration.md`: if this fails at any point, stage 2 runs on `vllm_awq`). **Nothing to edit in cell 1.** Settings: **T4 x2, Internet On, no persistence, dataset `qwen17-v18-full`, secret `AFRICA_GIANTS` only.** Cell 6 now runs, in order: a pre-flight on 1- and 2-layer slices of the real merged weights (quantize, streaming write, pack, vLLM load; about 15-25 min; `SAVE WOULD OOM` or `SAVE PRE-FLIGHT FAILED` stops here and uploads the logs), then variant c once (quantize + layer-by-layer write ~1 h, pack ~10-15 min, finite + vLLM load check ~10 min), then the model upload. `[mem]` lines every 20 s; `PHASE <name> peak=...` lines per step. Free disk needed 75 GB (/tmp). **The whole notebook is capped at 3 h.** The line to send me if it stops: the `SAVE WOULD OOM` / `SAVE PRE-FLIGHT FAILED` / `STOP (...)` message; the logs are fetched with `python scripts/qwen17/fetch_run_report.py requant_v18`.

## UPDATE 2026-12-14 (read first): the first run STOPPED; this notebook is the ONE founder-approved retry
See `docs/decisions/2026-12-14_requant_c_memory_retry.md`. Cell 6 now (1) tries a 16 GB swap file (a refusal is printed and is fine), (2) prints a `[mem] ...` line every 20 s, (3) runs a **save pre-flight** on a 1-layer and a 2-layer slice (a few minutes) and stops with `SAVE WOULD OOM` if the projected peak for 40 layers is over 30 GB, then (4) runs **variant c only** (no AWQ), saving in 2 GB shards. A failure STOPS and uploads the logs to the -smoke repo (`python scripts/qwen17/fetch_run_report.py requant_v18`). Settings, secrets and cell 1 are unchanged (nothing to edit). Estimate: pre-flight ~10 min + c ~0.8 h projected + save + upload, about 2 h.

## Before you start
**UPDATE 2026-12-14: cell 1 is already pinned to the chosen candidate (`docs/decisions/2026-12-14_v18_candidate.md`): `ADAPTER_REVISION = 53a13b42458f7a7b4ecdca7faef0d64d1831a237`, `ADAPTER_SUBDIR = "adapter_v18"`. You edit NOTHING. The paragraph below is the original text, kept.**

You need the 40-hex revision of the adapter the checkpoint rule chose after the top-up (I give it to you after step 2: `python scripts/qwen17/choose_checkpoint.py`). It goes in cell 1 as `ADAPTER_REVISION` (and `ADAPTER_SUBDIR` stays `"adapter_v18"` for the final adapter, or becomes `"checkpoints_v18/latest"` if the rule chose a mid-run checkpoint). **Empty is refused before anything is downloaded.**

## Settings
| | |
|---|---|
| Accelerator | **GPU T4 x2** (the quantizer uses GPU 0 only: the one visible T4 it was measured on) |
| Internet | **On** |
| Persistence | none |
| Input dataset | **`qwen17-v18-full`** (the same private bundle as the top-up: cell 3 checks its receipt against the adapter's training manifest; cell 4 derives the 256 calibration rows from its `train.jsonl`) |
| Secrets | **`AFRICA_GIANTS`** only (reads the private adapter; writes the model repo and the report). **No OpenRouter key** |

## Cell 1: the ONLY edit
`ADAPTER_REVISION = "<40-hex>"`. Everything else is pinned: base revision `40c06982...`, vLLM 0.33.0, LLM Compressor 0.15.0, `VARIANT_ORDER = ["b", "c"]`, `MAX_IDLE_MIN = 25`, `MAX_PROJECTED_H = 3.5`, `MODEL_REPO = prospAprospA007/africa-giants-v18-w4a16` (PRIVATE). The quantization settings are written out in the cell's comment (variant b: AWQ, fp16, offload cuda, W4A16_ASYM, 256 texts x 2048 tokens, sequential, ONE T4; 166.5 s per layer, 1.85 h projected, 11.8 GB peak).

## What the log must show, cell by cell
1. **Cell 2 (minutes, before any download):** `RAM total GB`, `free disk GB by folder`, `big folder: /tmp/requant`; **`RESOURCES REFUSED` or `ADAPTER_REVISION must be the full 40-hex ...` means nothing was downloaded: send me that line.** Then `driver CUDA: [13, 0] | torch backend ... cu130`, `GPU check in the llmc venv` and `... in the vllm venv` (both with `cuda_available true`, `Tesla T4`, `problems []`), `recipe pre-flight (exit 0): recipe ok: [AWQModifier, QuantizationModifier]`.
2. **Cell 3:** the token line, `adapter r = 32 alpha = 64`, `dataset sha256 matches the training manifest: <12 hex>` (or the NO training_manifest line if you chose a mid-run checkpoint).
3. **Cell 4:** `calibration texts: 256 | frames 128 answers 128 | ... | ids sha256 <12 hex>`. A refusal here (`the attached train.jsonl + valid.jsonl are not the bytes the receipt names`, or a selection that touches an eval set) stops before the big download.
4. **Cell 5:** `base downloaded in S s`, one `[merge] ... tensors written` line per shard (8), `merge report: {... 'cast': 'float16', 'cast_overflow_n': 0, 'adapter_pairs': 280, 'merged_weights': 280, 'scale': 2.0}`. A merge that overflows fp16 STOPS here (the fallback does not cover it).
5. **Cell 6 (about 2 h):** a line `[quantize] layer k/N started ...` per decoder layer (layer 0 is `(2/41)`: subgraph 1 is the embedding) and every 100 s a `layers started ... | projected full quantize: X h`; at the end `per-layer finite check: {layers_checked: 40, ... bad_layers: []}`, `variant b: OK`, `pre-registered rule says: DONE`, `quantized checkpoint check: True ok: N shards, ~9-10 GB`.
   **The fallback, exactly as pre-registered:** if variant b overflows (a non-finite value in the live log or in any layer of the saved model) or the watchdog kills it (no new layer for 25 minutes, or a projection over 3.5 h), the cell prints `variant b: OVERFLOW / KILLED` and `pre-registered rule says: RERUN c` and runs **variant c (GPTQ, same everything else) ONCE**. If c also fails it raises **`STOP (pre-registered)`**, uploads nothing and writes `requant_runs.json`: send me the two log tails. No third try.
6. **Cell 7:** `provenance written: variant b | fallback used: False | dataset sha ... | adapter ...`, **`model uploaded in ONE commit: prospAprospA007/africa-giants-v18-w4a16 <40-hex> <- the 40-hex revision to put in the stage-2 notebook (MERGED_REVISION)`**, then `uploaded N files in ONE commit -> ...-smoke reports/requant_v18/<timestamp>`.
   **Write that 40-hex revision down: stage 2 needs it** (and I fetch the report too).

## Estimate (not a measurement)
envs 10-15 min, base download 5-10, merge 10-20 (disk bound), model load 10, **quantize 1.85 h projected from the 2-layer slice (layers 0-1 only: the full run is unmeasured)**, the finite check and save 10-15, upload 15 = **about 3.5 h**; the fallback adds about 0.8 h plus a model load. The notebook stops waiting at 5.5 h.

## After the run: you do nothing, I fetch it
`python scripts/qwen17/fetch_run_report.py requant_v18`; I commit it unchanged first (R18) and read `requant_runs.json` and `requant_provenance.json`.
