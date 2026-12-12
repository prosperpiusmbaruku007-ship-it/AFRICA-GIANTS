# Step 3 (merge + re-quantize the v18 adapter): pre-registration, fallback and stop rule (founder, 2026-12-12). Written BEFORE any run of this notebook.

## What the decision stands on
`requant_check2` (report `reports/requant_check2/20261212T132316Z`, committed unchanged in `eval/results/runs/requant_check2_20261212T132316Z/`), decided by the pre-registered rule of `2026-12-12_requant_check2_preregistration.md`: **AWQ, variant b (fp16, activations offloaded to cuda)**, 166.5 s per decoder layer, **1.85 h projected** for 40 layers, 11.8 GB GPU peak on one T4, no inf / nan flags on the 2-layer slice. The same check proved a tiny W4A16 checkpoint loads and generates in vLLM 0.33.0 on a T4 with `MarlinLinearKernel`. The numbers for the other variants: GPTQ (c) 70.6 s per layer, 0.78 h; AWQ bf16 / cpu offload (a) 16.17 h (this explains the 6.8 h of the old requant2 run); RTN (d) 0.01 h.
**What that check did NOT show:** it ran layers 0-1 of the real model only. An fp16 overflow deeper in the 40 layers, the RAM needed to load the full 14B, and the time of the full run are PROJECTIONS until this notebook runs.

## The settings (recorded in the notebook, in `scripts/qwen17/requant_step3.py` and pinned by a test; nothing else may change)
| | variant b (the run) | variant c (the ONE allowed rerun) |
|---|---|---|
| modifier | `AWQModifier` (from `llmcompressor.modifiers.transform.awq`) + `QuantizationModifier` | `GPTQModifier` |
| scheme / ignore / targets | `W4A16_ASYM` / `["lm_head"]` / `["Linear"]` | the same |
| model dtype | float16 (the merge writes fp16 shards and says so in `config.json`; a T4 has no bf16) | float16 |
| activations offloaded to | `cuda` | `cuda` |
| pipeline | `sequential` | `sequential` |
| calibration | 256 texts of the v18 TRAIN split (128 frames over every safety class, 128 answers over the rule families; `requant_calibration.select`, sha256(id) order), the chat template with the assistant turn, thinking off, `max_seq_length` 2048, no shuffle | the same texts |
| visible GPU | ONE T4 (`CUDA_VISIBLE_DEVICES=0`) | the same |
| measured | 166.5 s per layer, 1.85 h projected | 70.6 s per layer, 0.78 h projected |
The calibration is "pinned" by construction rather than by a pasted id list (the v18 dataset is not approved yet): the notebook derives the 256 ids deterministically from the bundle's `train.jsonl`, refuses a bundle whose train + valid bytes are not the ones the cleared receipt names, refuses a selection that touches valid, the probe sets, the 400-question gate, the hold-outs, the conversation suites or the retest set, and writes the ids' sha256 into `requant_provenance.json`.

## Checks during and after the quantize (all of them kill or refuse; none is advisory)
- **Per-layer inf / nan, live:** every streamed quantizer line is read for a non-finite `best_error` or loss; the first one ends the run (`requant_timing.flags`). **Per-layer inf / nan, after the save:** every floating tensor of every decoder layer, the embedding and the head of the saved checkpoint is tested (`requant_step3.finite_report`); a non-finite layer is an overflow. The merge itself counts any value that becomes inf when cast to fp16 and refuses to go on.
- **Watchdog (the one of the checks, unchanged):** no new layer for **25 minutes**, or a projection over **3.5 h** (from layers 1-2), or no layer marker at all for 40 minutes: the quantizer is killed. The layer counter counts subgraphs (subgraph 1 is the embedding), which is why layer 0 shows as `(2/41)`.
- The resources, GPU and recipe pre-flights of the earlier notebook run first, before any download.

## THE FALLBACK AND THE STOP RULE (final; no third try, no other variant, no change of calibration)
1. Run variant **b**.
2. **An overflow (live or post-save) or a watchdog kill of b** -> rerun **ONCE** with variant **c** (GPTQ, fp16, cuda offload, same calibration). A kill of b is CANNOT EVALUATE for b, not a verdict on AWQ as a method.
3. **If c also overflows, is killed, or fails** -> the notebook **STOPS** (`SystemExit`, nothing uploaded) and the run is reported with both logs' tails (`requant_runs.json`). No third variant, no RTN, no retry of b. A merge whose fp16 cast overflows stops before any quantize (the fallback does not cover it).
4. A variant that finishes is checked (`requant_quantize.check_output`: 4-bit weights, a plausible size) and the model goes to a PRIVATE repo in ONE commit with `requant_provenance.json` (adapter repo / subdir / 40-hex revision, base revision, dataset sha256, the variant and its settings, the calibration ids' sha256, versions, per-run outcomes, the per-layer finite check). Whether the fallback was used is in that file.
5. The stage-2 notebook (`STACK = "vllm_merged"`) refuses a model whose provenance does not name the same adapter revision and the same dataset sha256 as the pins and the attached bundle.

## What this step does not decide
Whether the merged W4A16 model is good: that is stage 2, with its own rules, bars and judge, unchanged. No bar of the old ckpt-1400 diagnostic is tested (the diagnostic was dropped). Nothing is deployed on any outcome.
